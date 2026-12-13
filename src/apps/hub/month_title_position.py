"""D-500: posição de títulos gerada pela CICA mês a mês e conciliação de clientes e fornecedores.

Abertura (a posição final que a CICA gravou no mês anterior; no primeiro mês, a do Domínio) + notas
emitidas no mês (lidas pelo agente) - baixas que o cruzamento do mês identificou = posição final,
gravada em `TitlePositionMonth` e comparada título a título com a posição do Domínio do fim do mês.
Nada vai para o Domínio por esta regra.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from datetime import date, timedelta
from typing import Any

from apps.hub.models import ClientCompany, ReconciliationSourceFile, TitlePositionMonth
from apps.hub.multisource.common import money
from apps.hub.multisource.title_position import (
    PAYABLE,
    RECEIVABLE,
    PositionInstallment,
    TitlePosition,
)

Opening = TitlePositionMonth.Opening
# (lado, posição de abertura, posição do Domínio do fim do mês, rótulo, rótulo da parte)
KINDS = (
    (RECEIVABLE, "receivables", "reference_receivables", "A receber", "Cliente"),
    (PAYABLE, "payables", "reference_payables", "A pagar", "Fornecedor"),
)
OUTCOMES = {
    "baixado na simulação, aberto na referência": "baixado só na CICA",
    "aberto na simulação, baixado na referência": "baixado só no Domínio",
    "saldo diferente": "saldo diferente",
    "título novo na referência (fora da abertura)": "só no Domínio",
}
MAX_PARTIES = 200
OPENING_TEXT = {
    Opening.CICA: "posição gerada pela CICA no mês anterior",
    Opening.DOMINIO: "posição do Domínio no início do mês",
    Opening.FILE: "posição enviada em arquivo",
    Opening.NONE: "sem posição de abertura",
}
DATE_FIELDS = ("issued_on", "moved_on", "due_on")


@dataclass
class TitlePlan:
    """De onde veio a abertura de cada lado e se as notas do mês foram lidas."""

    opening: dict[str, str]
    previous_month: date | None
    issued_read: bool
    issued_notes: int


def _previous(month: date) -> date:
    return (month.replace(day=1) - timedelta(days=1)).replace(day=1)


def _stored(item: dict[str, Any]) -> PositionInstallment:
    values = dict(item)
    for name in DATE_FIELDS:
        values[name] = date.fromisoformat(values[name]) if values.get(name) else None
    return PositionInstallment(**values)


def _shell(kind: str, company: ClientCompany, cut: date) -> TitlePosition:
    from apps.hub.month_sources_step import _tax_id

    return TitlePosition(
        kind=kind,
        company_name=company.name,
        company_cnpj=_tax_id(company),
        emitted_on=cut - timedelta(days=1),
        installments=(),
        reported_amount_cents=0,
        reported_paid_cents=0,
        reported_balance_cents=0,
        warnings=(),
    )


def _with_items(position: TitlePosition, items: list[PositionInstallment]) -> TitlePosition:
    return replace(
        position,
        installments=tuple(items),
        reported_amount_cents=sum(i.amount_cents for i in items),
        reported_paid_cents=sum(i.paid_cents for i in items),
        reported_balance_cents=sum(i.balance_cents for i in items),
    )


def with_issued(position: TitlePosition, issued: list[PositionInstallment]) -> TitlePosition:
    """Soma à abertura as parcelas das notas do mês que ainda não estão nela."""
    present = {(i.party_code, i.document, i.due_on, i.amount_cents) for i in position.installments}
    last = max((i.row for i in position.installments), default=0)
    added = [
        replace(item, row=last + item.row)
        for item in issued
        if (item.party_code, item.document, item.due_on, item.amount_cents) not in present
    ]
    return _with_items(position, [*position.installments, *added])


def issued_notes(
    company: ClientCompany, month: date
) -> dict[str, list[PositionInstallment]] | None:
    """Parcelas das notas do mês lidas pelo agente, por lado; None sem leitura recebida."""
    from apps.hub.dominio_source_requests import (
        SourceRequestError,
        load_snapshot,
        month_issued_notes,
    )
    from apps.hub.multisource.dominio_sources import issued_from_snapshot

    job = month_issued_notes(company, month)
    if job is None or job.state != "captured":
        return None
    try:
        snapshot = load_snapshot(job)
    except SourceRequestError:
        return None
    return {kind: issued_from_snapshot(snapshot, kind) for kind, *_rest in KINDS}


def month_positions(
    company: ClientCompany, month: date, uploaded: set[str]
) -> tuple[dict[str, Any], TitlePlan]:
    """Posições do passo 3: abertura gerada pela CICA (ou a do Domínio no primeiro mês) com as
    notas do mês, e a posição do Domínio do fim do mês para a conciliação."""
    from apps.hub.month_sources_step import dominio_positions

    positions, _missing = dominio_positions(company, month, uploaded)
    previous_month = _previous(month)
    previous = TitlePositionMonth.objects.filter(
        organization=company.organization, company=company, month=previous_month
    ).first()
    issued = issued_notes(company, month)
    opening: dict[str, str] = {}
    for kind, name, *_rest in KINDS:
        if name in uploaded:
            opening[kind] = Opening.FILE  # o .xls é lido depois; as notas do mês não entram nele
            continue
        if previous is not None:
            items = [_stored(item) for item in previous.installments if item["kind"] == kind]
            positions[name] = _with_items(_shell(kind, company, month), items)
            opening[kind] = Opening.CICA
        elif positions.get(name) is not None:
            opening[kind] = Opening.DOMINIO
        else:
            opening[kind] = Opening.NONE
        if issued and issued[kind]:
            base = positions.get(name) or _shell(kind, company, month)
            positions[name] = with_issued(base, issued[kind])
    count = sum(
        len({(i.party_code, i.document) for i in items}) for items in (issued or {}).values()
    )
    return positions, TitlePlan(
        opening=opening,
        previous_month=previous_month if previous is not None else None,
        issued_read=issued is not None,
        issued_notes=count,
    )


def _serialized(item: PositionInstallment) -> dict[str, Any]:
    values = asdict(item)
    for name in DATE_FIELDS:
        values[name] = values[name].isoformat() if values[name] else None
    return values


def _closing_items(result: Any) -> list[PositionInstallment]:
    items = []
    for key, item in result.installments.items():
        balance = result.closing.get(key, item.balance_cents)
        if balance > 0:
            items.append(replace(item, balance_cents=balance))
    return items


def _cents(text: Any) -> int:
    digits = str(text or "").replace(".", "").replace(",", "")
    try:
        return int(digits)
    except ValueError:
        return 0


def _by_difference(party: dict[str, Any]) -> tuple[int, str]:
    return (-abs(_cents(party.get("difference") or party.get("cica"))), str(party.get("name")))


def sorted_titles(data: dict[str, Any] | None) -> dict[str, Any] | None:
    """D-502 item 6: maior diferença primeiro, também nos resumos gravados antes da regra."""
    titles = (data or {}).get("titles")
    if not isinstance(titles, dict) or not isinstance(titles.get("kinds"), list):
        return data
    kinds = [
        {**side, "parties": sorted(side.get("parties") or [], key=_by_difference)}
        for side in titles["kinds"]
        if isinstance(side, dict)
    ]
    return {**(data or {}), "titles": {**titles, "kinds": kinds}}


def conciliation(output: Any, plan: TitlePlan) -> dict[str, Any]:
    """Posição gerada contra a posição do Domínio do fim do mês, por cliente e fornecedor."""
    result = output.result
    closing = _closing_items(result)
    party_of: dict[str, tuple[str, str]] = {}
    kinds = []
    for kind, _name, reference_name, label, party_label in KINDS:
        reference = output.positions.get(reference_name)
        cica: dict[str, int] = defaultdict(int)
        names: dict[str, str] = {}
        for item in closing:
            if item.kind == kind:
                cica[item.party_code] += item.balance_cents
                names.setdefault(item.party_code, item.party_name)
        for item in result.installments.values():
            if item.kind == kind:
                party_of[item.label] = (kind, item.party_code)
                names.setdefault(item.party_code, item.party_name)
        dominio: dict[str, int] = defaultdict(int)
        if reference is not None:
            for item in reference.installments:
                dominio[item.party_code] += item.balance_cents
                names.setdefault(item.party_code, item.party_name)
                party_of.setdefault(item.label, (kind, item.party_code))
        titles: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for difference in result.differences:
            if difference.kind != kind:
                continue
            code = party_of.get(difference.label, (kind, ""))[1]
            titles[code].append(
                {
                    "label": difference.label,
                    "outcome": OUTCOMES.get(difference.outcome, difference.outcome),
                    "cica": money(difference.simulated_cents),
                    "dominio": money(difference.reference_cents),
                }
            )
        parties = []
        for code in sorted(set(cica) | set(dominio) | set(titles), key=lambda c: names.get(c, c)):
            ours, theirs = cica.get(code, 0), dominio.get(code, 0)
            if reference is not None and ours == theirs and not titles.get(code):
                continue
            if reference is None and not ours:
                continue
            parties.append(
                {
                    "code": code,
                    "name": names.get(code) or (f"código {code}" if code else "sem cadastro"),
                    "cica": money(ours),
                    "dominio": money(theirs) if reference is not None else "",
                    "difference": money(ours - theirs) if reference is not None else "",
                    "titles": titles.get(code, [])[:20],
                }
            )
        parties.sort(key=_by_difference)  # D-502 item 6
        total_cica = sum(cica.values())
        total_dominio = sum(dominio.values()) if reference is not None else None
        kinds.append(
            {
                "kind": kind,
                "label": label,
                "party_label": party_label,
                "opening": OPENING_TEXT[Opening(plan.opening.get(kind, Opening.NONE))],
                "cica": money(total_cica),
                "dominio": money(total_dominio) if total_dominio is not None else "",
                "difference": money(total_cica - total_dominio)
                if total_dominio is not None
                else "",
                "matches": total_dominio is not None and not parties,
                "parties": parties[:MAX_PARTIES],
                "more": max(len(parties) - MAX_PARTIES, 0),
            }
        )
    return {
        "has_reference": any(output.positions.get(k[2]) is not None for k in KINDS),
        "issued_read": plan.issued_read,
        "issued_notes": plan.issued_notes,
        "previous_month": plan.previous_month.isoformat() if plan.previous_month else "",
        "kinds": kinds,
    }


def record_month_position(
    *,
    source: ReconciliationSourceFile,
    month: date,
    actor: Any,
    output: Any,
    plan: TitlePlan,
) -> dict[str, Any] | None:
    """Grava a posição final gerada (substitui a do mesmo mês) e devolve o quadro da conciliação.

    Sem nenhuma posição (nem abertura, nem notas do mês) não grava nada e devolve None."""
    if not output.result.installments and all(
        value == Opening.NONE for value in plan.opening.values()
    ):
        return None
    company = source.company
    opening = plan.opening.get(RECEIVABLE, Opening.NONE)
    if Opening.CICA in plan.opening.values():
        opening = Opening.CICA
    elif Opening.DOMINIO in plan.opening.values():
        opening = Opening.DOMINIO
    TitlePositionMonth.objects.update_or_create(
        organization=company.organization,
        company=company,
        month=date(month.year, month.month, 1),
        defaults={
            "source_file_id": getattr(source, "pk", None),
            "opening": opening,
            "issued_read": plan.issued_read,
            "installments": [_serialized(item) for item in _closing_items(output.result)],
            "created_by": actor if getattr(actor, "pk", None) else None,
        },
    )
    return conciliation(output, plan)


__all__ = [
    "TitlePlan",
    "conciliation",
    "issued_notes",
    "month_positions",
    "record_month_position",
    "with_issued",
]

"""Fase C (D-443/D-445): o fechamento do mês lançado na empresa real a partir da data de corte.

Só vale para a empresa com data de corte em `CICA_MONTH_CLOSE_CUTOVER` (vazia por padrão). Entra
o arquivo do mês do multifontes (D-443), sem as baixas que a contadora já fez à mão, com três
travas contra lançamento em dobro:

1. **Razão:** movimento do banco que já está no Razão lido (mesma data, direção e valor) não é
   lançado; o Razão do mês precisa ter sido lido ao menos uma vez.
2. **Uso direto (D-393):** movimento que o uso direto já lançou não é lançado de novo; o que ainda
   não foi lançado ganha o lançamento do fechamento ligado ao movimento, e o uso direto passa a
   ignorá-lo.
3. **Um fechamento por mês:** para lançar de novo, desfaz-se o anterior (só antes de exportar).

A posição de títulos do CICA no fim do mês fica guardada e é a abertura do mês seguinte (R-07).
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from django.conf import settings
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone

from apps.audit.services import record_event
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    JournalEntry,
    JournalLine,
    MonthCloseRun,
    MonthCloseSource,
    NormalizedMovement,
)

PURPOSE = "month_close"
POSTED_ACTION = "hub.reconciliation.month_close_posted"
UNDONE_ACTION = "hub.reconciliation.month_close_undone"
Key = tuple[str, str, str, int]


class MonthCloseError(ValueError):
    pass


def _first(day: date) -> date:
    return date(day.year, day.month, 1)


def cutover(company: ClientCompany) -> date | None:
    """Competência de corte da empresa (`<uuid>=AAAA-MM`); None sem data (D-445 item 3)."""
    for item in getattr(settings, "CICA_MONTH_CLOSE_CUTOVER", []) or []:
        key, _, value = str(item).partition("=")
        if key.strip() != str(company.pk):
            continue
        try:
            year, month = (int(part) for part in value.strip().split("-"))
            return date(year, month, 1)
        except ValueError:
            return None
    return None


def active(company: ClientCompany, month: date) -> bool:
    start = cutover(company)
    return start is not None and _first(month) >= start


def _previous(month: date) -> date:
    return date(month.year - (month.month == 1), (month.month - 2) % 12 + 1, 1)


def posted_run(company: ClientCompany, month: date) -> MonthCloseRun | None:
    return MonthCloseRun.objects.filter(
        organization=company.organization,
        company=company,
        month=_first(month),
        state=MonthCloseRun.State.POSTED,
    ).first()


def carried_position(company: ClientCompany, month: date) -> dict[Key, int] | None:
    """Posição de fechamento do CICA no mês anterior, se ele foi lançado pela fase C."""
    run = posted_run(company, _previous(_first(month)))
    if run is None:
        return None
    return {(row[0], row[1], row[2], int(row[3])): int(row[4]) for row in run.closing_position}


def retain_until(month: date) -> date:
    """Fim do 5º ano depois do exercício da competência (CTN arts. 173/174, D-445 item 4)."""
    return date(month.year + 5, 12, 31)


IN_OTHER_SHAPE = "no Razão pela nota ou no rendimento do mês"
SKIPPED_WITH_BANK = "o movimento do banco ficou fora"


@dataclass
class PostingPlan:
    entries: list[tuple[date, str, list[tuple[str, str, int]], NormalizedMovement | None]]
    skipped: list[tuple[str, str]] = field(default_factory=list)  # (origem, motivo)
    # D-471: lançamentos de outra conta do mês (caixa, outro banco), sem Razão para conferir:
    # (data, histórico, valor, conta).
    held: list[tuple[date, str, int, str]] = field(default_factory=list)
    # D-493 item 3: o que o Razão já tem, com os lançamentos, para a contadora decidir se importa.
    already: list[tuple[date, str, list[tuple[str, str, int]], NormalizedMovement | None]] = field(
        default_factory=list
    )
    # D-493 item 2: movimento de outra conta com extrato importado; entra pelo passo 3 do extrato
    # dela: (data, histórico, valor, nome da conta).
    elsewhere: list[tuple[date, str, int, str]] = field(default_factory=list)


def _bank_financial_account(company: ClientCompany, bank_account: int) -> FinancialAccount:
    accounts = list(
        FinancialAccount.objects.filter(
            organization=company.organization, company=company, ledger_code=str(bank_account)
        )
    )
    if len(accounts) != 1:
        raise MonthCloseError(
            "Vincule ao Razão uma única conta bancária da empresa com a conta contábil "
            f"{bank_account} antes de lançar o mês."
        )
    return accounts[0]


def plan_posting(
    company: ClientCompany,
    month: date,
    month_file: Any,
    *,
    bank_account: int,
    account: FinancialAccount | None = None,
    keep_settlements: bool = False,
    hold_other_accounts: bool = False,
    require_ledger: bool = True,
    keep_already: bool = False,
    own_pages: frozenset[str] = frozenset(),
) -> PostingPlan:
    """Agrupa o arquivo do mês em lançamentos e aplica as travas 1 e 2.

    `keep_settlements` (D-471): a baixa do título fica mesmo quando o movimento do banco já está
    no Razão; o Razão tem o banco, a baixa por NF é o que falta no Domínio.
    `keep_already` (D-493 item 3): o que o Razão já tem continua fora de `entries`, mas os
    lançamentos ficam em `already`, marcados, para a contadora decidir se vão ao arquivo.
    `own_pages` (D-493 item 2): contas com extrato importado no mês; o que é delas fica em
    `elsewhere` e vai ao arquivo pelo passo 3 do extrato de cada uma, nunca por duas páginas.
    `hold_other_accounts` (D-471): o movimento de outra conta (caixa, outro banco) não tem o Razão
    dela para conferir; fica de fora, com o que depende dele, em `held`."""
    from apps.hub.direct_use import _ledger_months
    from apps.hub.double_booking import SIMILAR_DAYS, booked_in_other_shape, ledger_index
    from apps.hub.multisource.month_file import BANK, SETTLEMENT
    from apps.hub.reconciliation_bridge import movement_has_ledger_match

    if account is None:
        account = _bank_financial_account(company, bank_account)
    # D-493: o arquivo do mês sai antes do Razão (a conferência vem depois da importação);
    # sem o Razão nada é tirado como “já no Domínio”.
    if require_ledger and (month.year, month.month) not in _ledger_months(account):
        raise MonthCloseError(
            "Busque o Razão do mês antes de lançar: sem ele não dá para conferir o que a "
            "contadora já lançou."
        )
    index = ledger_index(account)

    free = {key: [occurred for occurred, _used in found] for key, found in index.items()}

    def in_ledger(day: date, direction: str, amount: int) -> bool:
        """Cada registro do Razão cobre um movimento só (D-471: dois iguais no mesmo dia)."""
        days = free.get((direction, amount), [])
        near = [occurred for occurred in days if abs((occurred - day).days) <= SIMILAR_DAYS]
        if not near:
            return False
        days.remove(min(near, key=lambda occurred: abs((occurred - day).days)))
        return True

    def key(row: Any) -> Any:
        line = getattr(row, "line", ("", -1))
        return line if line[1] >= 0 else row.origin

    groups: dict[Any, list[Any]] = {}
    others = []
    for row in month_file.rows:
        if row.kind == BANK:
            groups.setdefault(key(row), []).append(row)
        else:
            others.append(row)
    plan = PostingPlan(entries=[])
    skipped_origins: set[Any] = set()
    in_razao: set[Any] = set()  # grupos fora só porque o Razão já os tem (D-493 item 3)
    taken: set[Any] = set()
    for group, rows in groups.items():
        origin = rows[0].origin
        page = getattr(rows[0], "line", ("", -1))[0]
        if page in own_pages:
            total = sum(r.amount_cents for r in rows)
            plan.elsewhere.append((rows[0].occurred_on, rows[0].history, total, page))
            continue
        own = str(bank_account)
        inflow = all(str(r.debit) == own for r in rows)
        outflow = all(str(r.credit) == own for r in rows)
        total = sum(r.amount_cents for r in rows)
        day = rows[0].occurred_on
        movement = None
        if not (inflow or outflow) and hold_other_accounts:
            common = set.intersection(*({str(r.debit), str(r.credit)} for r in rows))
            plan.held.append((day, rows[0].history, total, min(common) if common else ""))
            skipped_origins.add(group)
            continue
        if inflow or outflow:
            direction = "inflow" if inflow else "outflow"
            if in_ledger(day, direction, total):
                plan.skipped.append((origin, "parecido com um lançamento do Razão"))
                skipped_origins.add(group)
                if keep_already:
                    found = _movement(account, day, total, direction, taken=taken)
                    if found is not None:
                        taken.add(found.pk)
                    in_razao.add(group)
                    plan.already.append((day, rows[0].history, [_line(r) for r in rows], found))
                continue
            movement = _movement(account, day, total, direction, taken=taken)
            if movement is not None:
                taken.add(movement.pk)
            reason = ""
            if movement is not None and movement_has_ledger_match(movement):
                reason = "conferido com o Razão"
            elif (
                movement is not None
                and movement.journal_entries.exclude(state=JournalEntry.State.INVALID).exists()
            ):
                reason = "já lançado pelo uso direto"
            elif movement is not None and booked_in_other_shape(index, movement):
                reason = IN_OTHER_SHAPE  # D-515
            if reason:
                plan.skipped.append((origin, reason))
                skipped_origins.add(group)
                if keep_already and reason in {"conferido com o Razão", IN_OTHER_SHAPE}:
                    in_razao.add(group)
                    plan.already.append((day, rows[0].history, [_line(r) for r in rows], movement))
                continue
        lines = [_line(r) for r in rows]
        plan.entries.append((day, rows[0].history, lines, movement))
    for row in others:
        if getattr(row, "line", ("", -1))[0] in own_pages:
            continue  # vai com o movimento da outra conta, no passo 3 do extrato dela
        if key(row) in skipped_origins and not (keep_settlements and row.kind == SETTLEMENT):
            plan.skipped.append((row.origin, SKIPPED_WITH_BANK))
            if key(row) in in_razao:
                plan.already.append((row.occurred_on, row.history, [_line(row)], None))
            continue
        plan.entries.append(
            (
                row.occurred_on,
                row.history,
                [(str(row.debit), str(row.credit), row.amount_cents)],
                None,
            )
        )
    return plan


def _line(row: Any) -> tuple[str, str, int]:
    return (str(row.debit), str(row.credit), row.amount_cents)


def _movement(
    account: FinancialAccount,
    day: date,
    amount: int,
    direction: str,
    *,
    taken: set[Any] | None = None,
) -> NormalizedMovement | None:
    """O movimento do extrato com este dia, valor e direção. Com `taken` (D-471), dois movimentos
    iguais no mesmo dia são o mesmo caso: cada grupo do arquivo fica com um ainda livre."""
    found = [
        movement
        for movement in NormalizedMovement.objects.filter(
            organization_id=account.organization_id,
            financial_account=account,
            occurred_on=day,
            direction=direction,
        ).exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        if abs(movement.amount_cents) == amount
    ]
    if taken is not None:
        found = sorted((m for m in found if m.pk not in taken), key=lambda m: str(m.pk))
        return found[0] if found else None
    return found[0] if len(found) == 1 else None


@transaction.atomic
def post_month_close(
    *,
    company: ClientCompany,
    month: date,
    output: Any,
    month_file: Any,
    bank_account: int,
    actor: Any,
    sources: Sequence[tuple[str, str, bytes]] = (),
    request: Any = None,
) -> MonthCloseRun:
    """Lança o fechamento na empresa real (tudo ou nada) e guarda posição e fontes do mês."""
    from apps.hub.reconciliation_service import ReconciliationError, approve_journal_entry

    month = _first(month)
    company = ClientCompany.objects.select_for_update().get(pk=company.pk)
    if not active(company, month):
        raise MonthCloseError(
            "Esta empresa ainda não tem data de corte para gerar o arquivo do mês."
        )
    if posted_run(company, month) is not None:
        raise MonthCloseError("O arquivo deste mês já foi gerado; desfaça o anterior para refazer.")
    start = cutover(company)
    if start is not None and month > start and posted_run(company, _previous(month)) is None:
        raise MonthCloseError(
            "Lance antes o mês anterior: a posição de títulos do CICA continua de um mês "
            "para o outro."
        )
    plan = plan_posting(company, month, month_file, bank_account=bank_account)
    entry_ids: list[str] = []
    for day, history, lines, movement in plan.entries:
        entry = JournalEntry.objects.create(
            organization=company.organization,
            company=company,
            movement=movement,
            source_movement_revision=movement.revision if movement is not None else None,
            occurred_on=day,
            history=history[:1000],
            purpose=PURPOSE,
        )
        JournalLine.objects.bulk_create(
            [
                JournalLine(
                    organization=company.organization,
                    entry=entry,
                    account_code=code,
                    side=side,
                    amount_cents=amount,
                )
                for debit, credit, amount in lines
                for code, side in (
                    (debit, JournalLine.Side.DEBIT),
                    (credit, JournalLine.Side.CREDIT),
                )
            ]
        )
        try:
            approve_journal_entry(entry=entry, actor=actor, request=request)
        except ReconciliationError as exc:
            raise MonthCloseError(f"{history[:80]}: {exc}") from exc
        entry_ids.append(str(entry.pk))
    result = output.result
    run = MonthCloseRun.objects.create(
        organization=company.organization,
        company=company,
        month=month,
        created_by=actor if getattr(actor, "pk", None) else None,
        entry_ids=entry_ids,
        closing_position=[[*key, balance] for key, balance in sorted(result.closing.items())],
        summary={
            "entries": len(entry_ids),
            "skipped": [[origin, reason] for origin, reason in plan.skipped],
            "left_out": len(month_file.left_out),
            "automatic_share": round(result.automatic_share, 4),
        },
    )
    keep = retain_until(month)
    for kind, name, content in sources:
        source = MonthCloseSource(
            organization=company.organization,
            run=run,
            kind=kind,
            name=name[:255],
            sha256=hashlib.sha256(content).hexdigest(),
            size_bytes=len(content),
            retain_until=keep,
        )
        source.content.save(name, ContentFile(content), save=False)
        source.save()
    record_event(
        action=POSTED_ACTION,
        actor=actor,
        organization=company.organization,
        target=run,
        request=request,
        metadata={
            "decision": "D-445",
            "month": month.isoformat(),
            "entries": len(entry_ids),
            "skipped": len(plan.skipped),
            "sources": len(sources),
        },
    )
    return run


@transaction.atomic
def undo_month_close(*, run: MonthCloseRun, actor: Any, request: Any = None) -> MonthCloseRun:
    """Desfaz um fechamento ainda não exportado: os lançamentos ficam inválidos."""
    run = MonthCloseRun.objects.select_for_update().get(pk=run.pk)
    if run.state != MonthCloseRun.State.POSTED:
        raise MonthCloseError("Este fechamento já foi desfeito.")
    entries = JournalEntry.objects.select_for_update().filter(
        organization=run.organization, company=run.company, pk__in=run.entry_ids
    )
    if entries.filter(state=JournalEntry.State.EXPORTED).exists():
        raise MonthCloseError(
            "Parte dos lançamentos já foi exportada; estorne no Domínio antes de desfazer."
        )
    later = MonthCloseRun.objects.filter(
        company=run.company, month__gt=run.month, state=MonthCloseRun.State.POSTED
    ).exists()
    if later:
        raise MonthCloseError("Desfaça antes os meses seguintes, que partem desta posição.")
    entries.update(state=JournalEntry.State.INVALID)
    run.state = MonthCloseRun.State.UNDONE
    run.undone_at = timezone.now()
    run.save(update_fields=["state", "undone_at", "updated_at"])
    record_event(
        action=UNDONE_ACTION,
        actor=actor,
        organization=run.organization,
        target=run,
        request=request,
        metadata={"decision": "D-445", "month": run.month.isoformat()},
    )
    return run


def covers_movement(movement: NormalizedMovement) -> bool:
    """O fechamento do mês (fase C) já lançou este movimento do banco, mesmo sem ligação a ele:
    mesma empresa e data, e uma partida na conta do banco pelo mesmo valor no lado certo. O uso
    direto (D-393) não lança de novo."""
    account = movement.financial_account
    code = str(getattr(account, "ledger_code", "") or "").strip()
    if not code or movement.occurred_on is None:
        return False
    side = JournalLine.Side.DEBIT if movement.direction == "inflow" else JournalLine.Side.CREDIT
    return JournalLine.objects.filter(
        organization_id=movement.organization_id,
        entry__company_id=movement.company_id,
        entry__purpose=PURPOSE,
        entry__occurred_on=movement.occurred_on,
        entry__state__in=[JournalEntry.State.APPROVED, JournalEntry.State.EXPORTED],
        account_code=code,
        side=side,
        amount_cents=abs(movement.amount_cents),
    ).exists()


def purge_expired_sources(today: date | None = None) -> int:
    """Apaga os arquivos do mês vencidos (D-445 item 4); o registro fica, sem o conteúdo."""
    today = today or timezone.localdate()
    removed = 0
    for source in MonthCloseSource.objects.filter(retain_until__lt=today).exclude(content=""):
        source.content.delete(save=False)
        source.content = ""
        source.save(update_fields=["content", "updated_at"])
        removed += 1
    return removed


def summary_text(run: MonthCloseRun) -> str:
    data = run.summary or {}
    return (
        f"{data.get('entries', 0)} lançamento(s) para o arquivo do Domínio; "
        f"{len(data.get('skipped', []))} fora pelas travas; "
        f"{data.get('left_out', 0)} item(ns) para a contadora"
    )


__all__ = [
    "MonthCloseError",
    "active",
    "carried_position",
    "cutover",
    "post_month_close",
    "purge_expired_sources",
    "retain_until",
    "summary_text",
    "undo_month_close",
]

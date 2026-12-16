"""D-471: “O que falta no Domínio” no passo 3 e os lançamentos para o arquivo do mês.

A lista nasce quando os outros arquivos do mês são lidos (D-462): o motor da fase C (D-443/D-445)
monta o arquivo do mês sem as baixas que o Domínio já registra e aplica as travas contra lançamento
em dobro. A geração do mês (D-512, `month_autofile`) transforma a lista em lançamentos aprovados
(`purpose="month_close"`), que entram no arquivo do Domínio. A CICA não grava nada lá (D-468).
"""

from __future__ import annotations

import re
from collections import Counter
from datetime import date
from typing import Any, cast

from django.db import transaction
from django.utils import timezone

from apps.audit.services import record_event
from apps.hub.models import (
    AccountingExport,
    JournalEntry,
    JournalLine,
    MonthSourcesSummary,
    NormalizedMovement,
    ReconciliationSourceFile,
)

PURPOSE = "month_close"
POSTED_ACTION = "hub.reconciliation.month_missing_posted"
UNDONE_ACTION = "hub.reconciliation.month_missing_undone"
NO_REFERENCE = (
    "sem a posição de títulos do Domínio do fim do mês não dá para saber se a baixa já existe"
)
ISSUED_MARK = "(emitido no mês)"
# D-477: a linha guardada de baixa de título emitido no mês (planned_entries.plan_settlements).
ISSUED_ROW = re.compile(
    r"^Baixa (?P<document>.+?) \(emitido no mês\) — (?P<party>.+) — (?P<source>.+)$"
)
FLAGGED_REASON = "movimento sinalizado para a contadora"  # month_file.build_month_file
INTEREST_ROW = "Juros/multa recebidos — "
OTHER_ACCOUNT = (
    "conta {} (caixa ou outro banco): a CICA não tem o Razão dela para ver se já foi lançado"
)


class MissingError(ValueError):
    pass


def _money(cents: int) -> str:
    from apps.hub.multisource.common import money

    return money(cents)


def _ledger_code(source: ReconciliationSourceFile) -> int | None:
    account = source.financial_account
    code = str(getattr(account, "ledger_code", "") or "").strip()
    return int(code) if code.isdigit() else None


def _in_domain(movement: NormalizedMovement | None, index: Any) -> bool:
    from apps.hub.double_booking import is_similar
    from apps.hub.reconciliation_bridge import movement_has_ledger_match

    return movement is not None and (
        movement_has_ledger_match(movement) or is_similar(index, movement)
    )


def build_missing(
    output: Any, source: ReconciliationSourceFile, *, has_reference: bool
) -> dict[str, Any]:
    """A lista do que falta no Domínio para este extrato, guardada no resumo do passo 3."""
    from apps.hub.double_booking import ledger_index, yield_gap
    from apps.hub.month_close import SKIPPED_WITH_BANK, MonthCloseError, _movement, plan_posting
    from apps.hub.month_settlements import (
        ABSENT,
        NOT_READ,
        NOT_SETTLED,
        PROVEN,
        UNDECIDED,
        document_number,
        month_index,
        needed_by_document,
    )
    from apps.hub.multisource.month_file import BANK, build_month_file
    from apps.hub.multisource.planned_entries import ALREADY, READY
    from apps.hub.multisource.suggested_accounts import chart_for_company

    code = _ledger_code(source)
    account = source.financial_account
    if code is None or account is None:
        return {
            "error": "Ligue a conta do banco a uma conta contábil do Domínio para a CICA montar a "
            "lista do que falta."
        }
    chart = chart_for_company(source.company)
    if chart is None or output.suggestions is None:
        return {
            "error": "A empresa ainda não tem o plano de contas do Domínio na CICA; sem ele não dá "
            "para saber as contas dos lançamentos."
        }
    held: list[dict[str, Any]] = []
    planned = []
    items = list(output.planned or [])
    settled = month_index(source.company, output.period_start)
    needed = needed_by_document(items)
    checks = {
        id(item): settled.check(
            item.issued[0],
            item.issued[1],
            item.issued[2],
            needed[(item.issued[0], document_number(item.issued[1]))],
        )
        for item in items
        if item.issued and settled is not None
    }
    # D-476: baixa de título emitido no mês que o Domínio já registra sai da lista; os juros da
    # mesma cobrança a acompanham (D-421).
    proven_sources = {
        item.source for item in items if checks.get(id(item)) == PROVEN and item.source
    }
    issued_already = 0
    for item in items:
        if checks.get(id(item)) == PROVEN or (
            not item.issued and item.source in proven_sources and item.history.startswith("Juros")
        ):
            issued_already += 1
            continue
        reason = ""
        issued = item.issued or ISSUED_MARK in item.history
        if item.situation == READY and issued and id(item) in checks:
            reason = NOT_SETTLED if checks[id(item)] == ABSENT else UNDECIDED
        elif item.situation == READY and not has_reference:
            reason = NO_REFERENCE
        elif item.situation == READY and issued:
            reason = NOT_READ
        if reason:
            row = _left(item.occurred_on, item.history, item.amount_cents, reason)
            row.update(debit=item.debit, credit=item.credit)  # D-516: contas já achadas
            if item.issued:
                row["side"] = item.issued[0]  # D-477: para conferir de novo quando as baixas chegam
            held.append(row)
        else:
            planned.append(item)
    others = list(getattr(output, "other_accounts", None) or ())  # D-493 item 2
    own_accounts = {other.name: (other.ledger_code, other.is_cash) for other in others}
    month_file = build_month_file(
        output.result,
        output.suggestions,
        chart,
        planned,
        bank_account=code,
        include_already=False,
        **({"own_accounts": own_accounts} if own_accounts else {}),
    )
    try:
        plan = plan_posting(
            source.company,
            output.period_start,
            month_file,
            bank_account=code,
            account=account,
            keep_settlements=True,
            hold_other_accounts=True,
            require_ledger=False,
            keep_already=True,
            own_pages=frozenset(own_accounts),
        )
    except MonthCloseError as exc:
        return {"error": str(exc)}
    from apps.hub.direct_use import _ledger_months

    without_ledger = (output.period_start.year, output.period_start.month) not in _ledger_months(
        account
    )
    index = ledger_index(account)
    already = issued_already + len(  # um por movimento do extrato já no Razão ou já lançado
        {origin for origin, reason in plan.skipped if reason != SKIPPED_WITH_BANK}
    )
    left: list[dict[str, Any]] = []
    taken = {item[3].pk for item in [*plan.entries, *plan.already] if item[3] is not None}
    for day, history, cents, code in plan.held:
        name = getattr(chart.by_code.get(code), "name", "") if hasattr(chart, "by_code") else ""
        left.append(_left(day, history, cents, OTHER_ACCOUNT.format(f"{code} {name}".strip())))
    elsewhere = len(plan.elsewhere)
    for item in month_file.left_out:
        if any(item.origin.startswith(f"{name} ") for name in own_accounts):
            elsewhere += 1  # vai pelo passo 3 do extrato da outra conta
            continue
        if item.reason == ALREADY:
            already += 1
            continue
        if item.kind == BANK and item.origin.startswith("extrato "):
            direction = "outflow" if item.origin.split(" ")[-1].startswith("-") else "inflow"
            found = (account, item.occurred_on, item.amount_cents, direction)
            # D-511 item 3: dois iguais no mesmo dia, cada item fica com um ainda livre.
            movement = _movement(*found, taken=taken) or _movement(*found)
            if movement is not None:
                taken.add(movement.pk)
            gap = movement is not None and yield_gap(index, movement)  # D-515: fica para decidir
            if not gap and _in_domain(movement, index):
                already += 1  # sinalizado aqui, mas a contadora já lançou
                continue
        left.append(_left(item.occurred_on, item.history, item.amount_cents, item.reason))
    left.extend(held)
    left.sort(key=lambda row: (row["date"], row["history"]))
    entries = [_entry(*item) for item in plan.entries]
    already_entries = [_entry(*item) for item in plan.already]  # D-493 item 3
    listed = {item[3].pk for item in plan.already if item[3] is not None}
    from_ledger, unlisted = ledger_entries(
        account, output.period_start, index, listed=listed, other_codes=own_accounts.values()
    )
    already_entries += from_ledger  # D-511 item 2
    already_entries.sort(key=lambda entry: entry["date"])
    total = sum(int(cents) for entry in entries for _d, _c, cents in entry["lines"])
    bank_left = sum(1 for row in left if not row.get("side"))
    return {
        "error": "",
        # D-493: cobertura do mês, para nunca dizer “nada a importar” com movimento sem par.
        "coverage": {
            "covered": len(entries) + already,
            "total": len(entries) + already + len(left),
            "pending": len(left),
            "bank_pending": bank_left,
        },
        "without_ledger": without_ledger,
        "entries": entries,
        "total": _money(total),
        "already_entries": already_entries,
        # D-493 item 2: movimentos das outras contas com extrato no mês, cruzados nesta rodada.
        "other_accounts": sorted(own_accounts),
        "elsewhere": elsewhere,
        "already_total": _money(
            sum(int(c) for entry in already_entries for _d, _c, c in entry["lines"])
        ),
        "left_out": left,
        "already": already,
        "already_unlisted": unlisted,  # D-511: no Razão, sem o lançamento ligado
        "has_reference": has_reference,
        "posted": None,
        "settlements_read": settled_read(source.company, output.period_start),
    }


def ledger_entries(
    account: Any,
    month: date,
    index: Any,
    *,
    listed: set[Any],
    other_codes: Any = (),
) -> tuple[list[dict[str, Any]], int]:
    """D-511 item 2: o que o Razão já tem e os documentos não explicaram, com as contas do próprio
    lançamento do Razão. Devolve também quantos estão no Razão sem um lançamento ligado."""
    from apps.hub.direct_use import _ledger_months
    from apps.hub.models import FinancialAccount

    codes = {str(code) for code, _cash in other_codes if code is not None}
    # Transferência entre contas com o Razão do mês: entra só pela conta que paga.
    paying = {
        str(other.ledger_code).strip()
        for other in FinancialAccount.objects.filter(
            organization_id=account.organization_id,
            company_id=account.company_id,
            active=True,
            ledger_code__in=codes,
        ).exclude(pk=account.pk)
        if (month.year, month.month) in _ledger_months(other)
    }
    movements = (
        NormalizedMovement.objects.filter(
            organization_id=account.organization_id,
            financial_account=account,
            occurred_on__year=month.year,
            occurred_on__month=month.month,
        )
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exclude(amount_cents=0)
        .exclude(pk__in=listed)
        .prefetch_related("reconciliations__entry__lines", "journal_entries")
        .order_by("occurred_on", "created_at", "pk")
    )
    rows: list[dict[str, Any]] = []
    unlisted = 0
    used: set[Any] = set()
    for movement in movements:
        if any(
            entry.state != JournalEntry.State.INVALID for entry in movement.journal_entries.all()
        ):
            continue  # a CICA já lançou
        linked = [
            item.entry
            for item in movement.reconciliations.all()
            if item.state == "confirmed" and item.entry.purpose == "source_ledger"
        ]
        found = False
        for entry in linked:
            lines = _pairs(entry)
            if not lines:
                continue
            found = True
            if entry.pk in used or {credit for _debit, credit, _cents in lines} & paying:
                continue
            used.add(entry.pk)
            history = entry.history.strip() or movement.description
            rows.append(_entry(cast(date, movement.occurred_on), history, lines, movement))
        if not found and _in_domain(movement, index):
            unlisted += 1
    return rows, unlisted


def _pairs(entry: JournalEntry) -> list[tuple[str, str, int]]:
    """As partidas do lançamento em pares débito/crédito; vazio se ele não fecha."""
    debits = [
        [line.account_code, line.amount_cents] for line in entry.lines.all() if line.side == "debit"
    ]
    credits = [
        [line.account_code, line.amount_cents]
        for line in entry.lines.all()
        if line.side == "credit"
    ]
    if not debits or sum(item[1] for item in debits) != sum(item[1] for item in credits):
        return []
    pairs: list[tuple[str, str, int]] = []
    while debits and credits:
        cents = min(debits[0][1], credits[0][1])
        if cents:
            pairs.append((debits[0][0], credits[0][0], cents))
        debits[0][1] -= cents
        credits[0][1] -= cents
        if not debits[0][1]:
            debits.pop(0)
        if not credits[0][1]:
            credits.pop(0)
    return pairs


def _entry(
    day: date, history: str, lines: list[tuple[str, str, int]], movement: Any
) -> dict[str, Any]:
    return {
        "date": day.isoformat(),
        "history": history[:1000],
        "lines": [[str(debit), str(credit), int(cents)] for debit, credit, cents in lines],
        "movement": str(movement.pk) if movement is not None else "",
        "amount": _money(sum(int(cents) for _d, _c, cents in lines)),
    }


def settled_read(company: Any, month: date) -> str:
    """A leitura de baixas do mês que a lista usou ("" sem leitura recebida)."""
    from apps.hub.dominio_source_requests import month_settlements

    job = month_settlements(company, month)
    return str(job.pk) if job is not None and job.state == "captured" else ""


def recheck_issued(missing: dict[str, Any], index: Any) -> dict[str, Any]:
    """D-477: a regra da D-476 aplicada à lista guardada, com as baixas do mês que chegaram."""
    from apps.hub.month_settlements import (
        ABSENT,
        NOT_SETTLED,
        PROVEN,
        SIDES,
        UNDECIDED,
        document_number,
    )

    rows = list(missing.get("left_out") or [])
    parsed = {i: ISSUED_ROW.match(str(row.get("history") or "")) for i, row in enumerate(rows)}
    needed = Counter(document_number(m["document"]) for m in parsed.values() if m)
    proven_sources: set[str] = set()
    keep: list[dict[str, Any]] = []
    already = int(missing.get("already") or 0)
    for i, row in enumerate(rows):
        match = parsed[i]
        if match is None:
            keep.append(row)
            continue
        number = document_number(match["document"])
        sides = [row["side"]] if row.get("side") in SIDES else list(SIDES)
        results = {
            side: index.check(side, match["document"], match["party"].strip(), needed[number])
            for side in sides
        }
        if [result for result in results.values() if result == PROVEN] == [PROVEN]:
            already += 1
            proven_sources.add(match["source"].strip())
            continue
        reason = NOT_SETTLED if set(results.values()) == {ABSENT} else UNDECIDED
        keep.append({**row, "reason": reason})
    interest = {INTEREST_ROW + source for source in proven_sources}
    left = [row for row in keep if row.get("history") not in interest]
    entries = [entry for entry in missing.get("entries") or [] if entry["history"] not in interest]
    already += len(keep) - len(left) + len(missing.get("entries") or []) - len(entries)
    total = sum(int(cents) for entry in entries for _d, _c, cents in entry["lines"])
    return {
        **missing,
        "left_out": left,
        "entries": entries,
        "total": _money(total),
        "already": already,
    }


def refresh_with_settlements(summary: MonthSourcesSummary) -> None:
    """D-477: a lista guardada usa a leitura de baixas do mês que chegou depois dela."""
    from apps.hub.month_settlements import month_index

    missing = (summary.summary or {}).get("missing")
    if not missing or missing.get("error") or missing.get("posted"):
        return
    read = settled_read(summary.company, summary.month)
    if not read or missing.get("settlements_read") == read:
        return
    index = month_index(summary.company, summary.month)
    if index is None:
        return
    updated = {**recheck_issued(missing, index), "settlements_read": read}
    with transaction.atomic():
        locked = MonthSourcesSummary.objects.select_for_update().get(pk=summary.pk)
        if (locked.summary or {}).get("missing") != missing:
            return  # mudou ao mesmo tempo; a próxima abertura confere de novo
        locked.summary = {**(locked.summary or {}), "missing": updated}
        locked.save(update_fields=["summary", "updated_at"])
    summary.summary = locked.summary


def without_booked(
    source: ReconciliationSourceFile, missing: dict[str, Any] | None
) -> dict[str, Any] | None:
    """D-513: “Ficaram de fora” sem o movimento sinalizado que o Razão (da conta ou de outra conta
    da empresa) já tem. Calculado ao mostrar, sem gravar. D-516: também sem o que a pessoa já
    resolveu, e com a chave, o movimento e a diferença de rendimentos de cada linha."""
    from apps.hub.double_booking import LedgerMatcher
    from apps.hub.month_left import is_settlement, open_rows
    from apps.hub.month_rules import _cents, gap_view

    if not missing or missing.get("error"):
        return missing
    missing = open_rows(source, missing)
    rows = list(missing["left_out"])
    if source.financial_account is None:
        return missing
    wanted = [i for i, row in enumerate(rows) if not is_settlement(row)]
    if not wanted:
        return missing
    pool: dict[tuple[str, int, str], list[NormalizedMovement]] = {}
    for movement in (
        NormalizedMovement.objects.filter(
            organization_id=source.organization_id,
            financial_account=source.financial_account,
            occurred_on__in={rows[i]["date"] for i in wanted},
        )
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .select_related("financial_account")
        .order_by("created_at", "pk")
    ):
        day = cast(date, movement.occurred_on).isoformat()
        for text in {movement.original_description, movement.description}:
            key = (day, abs(movement.amount_cents), (text or "").strip())
            pool.setdefault(key, []).append(movement)
    matcher = LedgerMatcher()
    launched = set(  # D-522 item 6: uma regra aprovada já lançou
        JournalEntry.objects.filter(
            movement_id__in={item.pk for options in pool.values() for item in options}
        )
        .exclude(state=JournalEntry.State.INVALID)
        .exclude(purpose="source_ledger")
        .values_list("movement_id", flat=True)
    )
    used: set[Any] = set()
    booked: set[int] = set()
    by_rule: set[int] = set()
    for i in wanted:
        row = rows[i]
        options = pool.get(
            (row["date"], abs(_cents(row["amount"]) or 0), str(row["history"]).strip()), []
        )
        found = next((item for item in options if item.pk not in used), None)
        if found is None:
            continue
        used.add(found.pk)
        row.update(movement=str(found.pk), direction=str(found.direction))
        if found.pk in launched:
            by_rule.add(i)
            continue
        if row.get("reason") != FLAGGED_REASON:
            continue
        if matcher.covers(found):
            booked.add(i)
        elif (gap := matcher.gap(found)) is not None:
            row["gap"] = gap_view(gap)
    gone = booked | by_rule
    if not gone:
        return missing
    result = {
        **missing,
        "left_out": [row for i, row in enumerate(rows) if i not in gone],
        "already": int(missing.get("already") or 0) + len(booked),
    }
    coverage = missing.get("coverage")
    if coverage:
        result["coverage"] = {
            **coverage,
            "covered": int(coverage.get("covered") or 0) + len(gone),
            "pending": max(int(coverage.get("pending") or 0) - len(gone), 0),
            "bank_pending": max(int(coverage.get("bank_pending") or 0) - len(gone), 0),
        }
    return result


def _left(day: date, history: str, cents: int, reason: str) -> dict[str, Any]:
    return {
        "date": day.isoformat(),
        "history": history,
        "amount": _money(abs(cents)),
        "reason": reason,
    }


def posted_state(data: dict[str, Any] | None) -> dict[str, Any] | None:
    """Os lançamentos do passo 3 ainda valendo (aprovados ou exportados); None se não há."""
    posted = (data or {}).get("posted") or {}
    ids = list(posted.get("entry_ids") or [])
    if not ids:
        return None
    states = list(
        JournalEntry.objects.filter(pk__in=ids)
        .exclude(state=JournalEntry.State.INVALID)
        .values_list("state", flat=True)
    )
    if not states:
        return None
    exported = sum(1 for state in states if state == JournalEntry.State.EXPORTED)
    return {
        **posted,
        "count": len(states),
        "approved": len(states) - exported,
        "exported": exported,
    }


def _locked_summary(source: ReconciliationSourceFile) -> tuple[MonthSourcesSummary, dict[str, Any]]:
    summary = MonthSourcesSummary.objects.select_for_update().filter(source_file=source).first()
    data = dict((summary.summary or {}).get("missing") or {}) if summary else {}
    if summary is None or not data or data.get("error"):
        raise MissingError("Leia os outros arquivos do mês antes de pôr algo no arquivo.")
    return summary, data


def _still_missing(
    movement_id: str, source: ReconciliationSourceFile, index: Any, *, income: bool = False
) -> bool:
    """Trava refeita na hora: o movimento ainda não está no Razão nem foi lançado.

    D-522: no rendimento do mês (`income`), o Razão ainda tem de mostrar outro total."""
    from apps.hub.double_booking import yield_gap

    if not movement_id:
        return True
    movement = (
        NormalizedMovement.objects.select_related("financial_account")
        .filter(
            pk=movement_id,
            organization_id=source.organization_id,
            financial_account_id=source.financial_account_id,
        )
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .first()
    )
    if movement is None:
        return False
    if not yield_gap(index, movement) if income else _in_domain(movement, index):
        return False
    return not movement.journal_entries.exclude(state=JournalEntry.State.INVALID).exists()


@transaction.atomic
def move_booked(source: ReconciliationSourceFile) -> int:
    """D-512 item 2: confere a lista de novo na hora de gerar. O que o Razão passou a ter vai para
    “já no Domínio”; o que uma regra já lançou sai da lista, porque entra no arquivo por ela."""
    from apps.hub.double_booking import ledger_index

    summary = MonthSourcesSummary.objects.select_for_update().filter(source_file=source).first()
    data = dict((summary.summary or {}).get("missing") or {}) if summary else {}
    rows = list(data.get("entries") or [])
    if summary is None or data.get("error") or not rows or source.financial_account is None:
        return 0
    index = ledger_index(source.financial_account)
    movements = {
        str(movement.pk): movement
        for movement in NormalizedMovement.objects.filter(
            pk__in=[row["movement"] for row in rows if row.get("movement")],
            organization_id=source.organization_id,
        )
    }
    launched: set[str] = set()
    if posted_state(data) is None:
        launched = {
            str(pk)
            for pk in JournalEntry.objects.filter(movement_id__in=list(movements))
            .exclude(state=JournalEntry.State.INVALID)
            .values_list("movement_id", flat=True)
        }
    keep, booked, dropped = [], [], 0
    for row in rows:
        movement = movements.get(row.get("movement") or "")
        if _in_domain(movement, index):
            booked.append(row)
        elif row.get("movement") in launched:
            dropped += 1
        else:
            keep.append(row)
    if not booked and not dropped:
        return 0
    already_entries = sorted(
        [*(data.get("already_entries") or []), *booked], key=lambda row: str(row["date"])
    )
    data.update(
        entries=keep,
        total=_rows_total(keep),
        already_entries=already_entries,
        already_total=_rows_total(already_entries),
        already=int(data.get("already") or 0) + len(booked) + dropped,
    )
    summary.summary = {**(summary.summary or {}), "missing": data}
    summary.save(update_fields=["summary", "updated_at"])
    return len(booked) + dropped


def _rows_total(rows: list[dict[str, Any]]) -> str:
    return _money(sum(int(cents) for row in rows for _d, _c, cents in row["lines"]))


@transaction.atomic
def post_missing(
    *,
    source: ReconciliationSourceFile,
    actor: Any,
    request: Any = None,
    include_already: bool = False,
) -> dict[str, int]:
    """Cria os lançamentos da lista (tudo ou nada) para o arquivo do Domínio.

    `include_already` (D-493 item 3): a contadora escolheu levar também o que o Razão já tem,
    marcado “já no Domínio”; só não entra o que a própria CICA já lançou."""
    from apps.hub.double_booking import ledger_index
    from apps.hub.reconciliation_service import ReconciliationError, approve_journal_entry

    summary, data = _locked_summary(source)
    if posted_state(data) is not None:
        raise MissingError(
            "Estes lançamentos já estão no arquivo do Domínio; desfaça para refazer."
        )
    already_rows = list(data.get("already_entries") or []) if include_already else []
    if not data.get("entries") and not already_rows:
        raise MissingError("Não há nada a pôr no arquivo do Domínio.")
    if source.financial_account is None:
        raise MissingError("Ligue a conta do banco antes de pôr algo no arquivo.")
    index = ledger_index(source.financial_account)
    movements = {
        str(m.pk): m
        for m in NormalizedMovement.objects.filter(
            pk__in=[
                e["movement"]
                for e in [*(data.get("entries") or []), *already_rows]
                if e.get("movement")
            ],
            organization_id=source.organization_id,
        )
    }
    # Antes de criar: um movimento pode ter mais de um lançamento no Razão (D-511).
    launched = {
        str(pk)
        for pk in JournalEntry.objects.filter(movement_id__in=list(movements))
        .exclude(state=JournalEntry.State.INVALID)
        .values_list("movement_id", flat=True)
    }
    ids: list[str] = []
    skipped = 0
    included = 0
    rows = [(item, False) for item in data.get("entries") or []]
    rows += [(item, True) for item in already_rows]
    for item, already in rows:
        if already:
            if item.get("movement") in launched:
                skipped += 1  # a CICA já lançou este movimento
                continue
            included += 1
        elif not _still_missing(item.get("movement") or "", source, index):
            skipped += 1
            continue
        movement = movements.get(item.get("movement") or "")
        entry = JournalEntry.objects.create(
            organization=source.organization,
            company=source.company,
            movement=movement,
            source_movement_revision=movement.revision if movement is not None else None,
            occurred_on=date.fromisoformat(item["date"]),
            history=str(item["history"])[:1000],
            purpose=PURPOSE,
            already_in_dominio=already,  # D-509
        )
        JournalLine.objects.bulk_create(
            [
                JournalLine(
                    organization=source.organization,
                    entry=entry,
                    account_code=code,
                    side=side,
                    amount_cents=int(cents),
                )
                for debit, credit, cents in item["lines"]
                for code, side in (
                    (debit, JournalLine.Side.DEBIT),
                    (credit, JournalLine.Side.CREDIT),
                )
            ]
        )
        try:
            approve_journal_entry(entry=entry, actor=actor, request=request)
        except ReconciliationError as exc:
            raise MissingError(f"{str(item['history'])[:80]}: {exc}") from exc
        ids.append(str(entry.pk))
    if not ids:
        raise MissingError(
            "Nada a pôr no arquivo: o que estava na lista já entrou no Razão ou foi lançado. "
            "Leia os arquivos de novo para atualizar."
        )
    name = getattr(actor, "get_full_name", lambda: "")() or getattr(actor, "email", "")
    data["posted"] = {
        "entry_ids": ids,
        "at": timezone.now().isoformat(),
        "by": name,
        "skipped": skipped,
        "already_included": included,
    }
    summary.summary = {**(summary.summary or {}), "missing": data}
    summary.save(update_fields=["summary", "updated_at"])
    record_event(
        action=POSTED_ACTION,
        actor=actor,
        organization=source.organization,
        target=summary,
        request=request,
        metadata={
            "decision": "D-471",
            "month": summary.month.isoformat(),
            "entries": len(ids),
            "skipped": skipped,
            "already_included": included,
        },
    )
    return {"posted": len(ids), "skipped": skipped, "already_included": included}


@transaction.atomic
def undo_missing(*, source: ReconciliationSourceFile, actor: Any, request: Any = None) -> int:
    """Desfaz os lançamentos do passo 3 ainda não exportados: ficam inválidos."""
    summary, data = _locked_summary(source)
    ids = list(((data.get("posted") or {}).get("entry_ids")) or [])
    if posted_state(data) is None:
        raise MissingError("Não há lançamentos dos outros arquivos para desfazer.")
    entries = JournalEntry.objects.select_for_update().filter(
        organization_id=source.organization_id, company_id=source.company_id, pk__in=ids
    )
    exported = entries.filter(state=JournalEntry.State.EXPORTED).exists() or any(
        set(ids) & {str(i) for i in export_ids}
        for export_ids in AccountingExport.objects.filter(
            organization_id=source.organization_id,
            company_id=source.company_id,
            state__in=[AccountingExport.State.READY, AccountingExport.State.CONFIRMED],
        ).values_list("entry_ids", flat=True)
    )
    if exported:
        raise MissingError(
            "Parte destes lançamentos já foi para um arquivo do Domínio. Se ele não foi importado, "
            "descarte o arquivo no passo 3; se foi, estorne no Domínio antes de desfazer."
        )
    count = entries.exclude(state=JournalEntry.State.INVALID).update(
        state=JournalEntry.State.INVALID
    )
    data["posted"] = None
    summary.summary = {**(summary.summary or {}), "missing": data}
    summary.save(update_fields=["summary", "updated_at"])
    record_event(
        action=UNDONE_ACTION,
        actor=actor,
        organization=source.organization,
        target=summary,
        request=request,
        metadata={"decision": "D-471", "month": summary.month.isoformat(), "entries": count},
    )
    return count


def approved_count(source: ReconciliationSourceFile) -> int:
    """Lançamentos do passo 3 aprovados, ainda não exportados e sem movimento do extrato (os
    ligados a um movimento já contam como “Lançado pela CICA”) — passo 4, D-471 item 7."""
    summary = MonthSourcesSummary.objects.filter(source_file=source).first()
    missing = ((summary.summary or {}).get("missing") or {}) if summary else {}
    ids = list((missing.get("posted") or {}).get("entry_ids") or [])
    ids += [item["entry"] for item in missing.get("decisions") or [] if item.get("entry")]  # D-516
    if not ids:
        return 0
    return JournalEntry.objects.filter(
        pk__in=ids, state=JournalEntry.State.APPROVED, movement__isnull=True
    ).count()


__all__ = [
    "MissingError",
    "approved_count",
    "build_missing",
    "move_booked",
    "post_missing",
    "posted_state",
    "undo_missing",
]

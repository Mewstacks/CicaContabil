"""D-520: o DE-PARA completo de uma empresa numa competência.

Todos os movimentos de todas as contas do mês, com a conta contábil de cada um. A conta vem do
Razão; na falta dele, do lançamento aprovado na CICA, da regra ativa, dos documentos do mês ou da
linha a aprovar. Lançamento dividido mostra todas as contas, com o valor de cada uma.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any

from apps.hub.depara_ai_auto import contradicted, pattern_key
from apps.hub.depara_approval import STEP3_PREFIXES, is_pending
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    IndependentLedgerRecord,
    JournalEntry,
    NormalizedMovement,
    ReconciliationRule,
)

LEDGER, POSTED, RULE, FILES, DRAFT, NONE, LEDGER_ONLY = (
    "ledger",
    "posted",
    "rule",
    "files",
    "draft",
    "none",
    "ledger_only",
)
LABELS = {
    LEDGER: ("No Razão", "is-active"),
    POSTED: ("Lançado na CICA", "is-active"),
    RULE: ("Regra ativa", "is-active"),
    FILES: ("Pelos documentos", "is-active"),
    DRAFT: ("A aprovar", "is-warning"),
    NONE: ("Sem conta", "is-warning"),
    LEDGER_ONLY: ("Só no Razão", "is-muted"),
}
# O que pede uma decisão vem primeiro.
ORDER = {NONE: 0, DRAFT: 1, LEDGER_ONLY: 3}
DIRECTIONS = {"inflow": "Entrada", "outflow": "Saída"}
Lines = dict[tuple[str, str], int]  # (lado, conta) → centavos


@dataclass
class Row:
    description: str
    direction: str
    source: str
    count: int = 0
    total: int = 0
    lines: Lines = field(default_factory=lambda: defaultdict(int))
    rule: ReconciliationRule | None = None
    movement_id: Any = None

    def add(self, cents: int, lines: Lines) -> None:
        self.count += 1
        self.total += cents
        for key, value in lines.items():
            self.lines[key] += value


def _entry_lines(entries: list[JournalEntry]) -> Lines:
    lines: Lines = defaultdict(int)
    for entry in entries:
        for line in entry.lines.all():
            lines[(line.side, str(line.account_code))] += int(line.amount_cents)
    return lines


def _simple(debit: Any, credit: Any, cents: int) -> Lines:
    return {("debit", str(debit or "")): cents, ("credit", str(credit or "")): cents}


def _free_record(
    movement: NormalizedMovement, free: list[IndependentLedgerRecord]
) -> IndependentLedgerRecord | None:
    """Registro livre do Razão com a mesma direção e valor e a data mais próxima (D-397)."""
    from apps.hub.double_booking import SIMILAR_DAYS

    day = movement.occurred_on
    if day is None:
        return None
    near = [
        record
        for record in free
        if record.accounting_entry.direction == movement.direction
        and abs(int(record.accounting_entry.amount_cents)) == abs(int(movement.amount_cents))
        and abs((record.accounting_entry.occurred_on - day).days) <= SIMILAR_DAYS
    ]
    near.sort(key=lambda r: (abs((r.accounting_entry.occurred_on - day).days), str(r.pk)))
    return near[0] if near else None


def _account_rows(account: FinancialAccount, month: date, end: date) -> list[Row]:
    from apps.hub.depara_ai_complete import account_rules
    from apps.hub.depara_ledger import _matches
    from apps.hub.double_booking import SIMILAR_DAYS
    from apps.hub.month_files_depara import stored_file_contras

    movements = list(
        NormalizedMovement.objects.filter(
            organization_id=account.organization_id,
            financial_account=account,
            source_file__origin="bank_statement",
            occurred_on__range=(month, end),
        )
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exclude(amount_cents=0)
        .select_related("financial_account")
        .prefetch_related("reconciliations__entry__lines", "journal_entries__lines")
        .order_by("occurred_on", "created_at", "pk")
    )
    window = timedelta(days=SIMILAR_DAYS)
    records = list(
        IndependentLedgerRecord.objects.filter(
            organization_id=account.organization_id,
            financial_account=account,
            accounting_entry__occurred_on__range=(month - window, end + window),
        )
        .select_related("accounting_entry", "entry")
        .prefetch_related("entry__lines", "entry__movement_reconciliations")
        .order_by("accounting_entry__occurred_on", "pk")
    )
    if not movements and not any(
        month <= record.accounting_entry.occurred_on <= end for record in records
    ):
        return []
    free = [
        record
        for record in records
        if not any(r.state == "confirmed" for r in record.entry.movement_reconciliations.all())
    ]
    rules = account_rules(account)
    active = [rule for rule in rules if rule.state == ReconciliationRule.State.ACTIVE]
    drafts = [rule for rule in rules if rule.state == ReconciliationRule.State.DRAFT]
    refused = contradicted(account, drafts)
    drafts = [rule for rule in drafts if rule.pk not in refused]
    files = stored_file_contras(account)
    bank = str(account.ledger_code or "")
    rows: dict[Any, Row] = {}

    def put(text: str, direction: str, source: str, cents: int, lines: Lines, **extra: Any) -> None:
        kind = extra.pop("kind", None) or text.casefold()
        key = (kind, direction, source, tuple(sorted(lines)))
        row = rows.setdefault(key, Row(text, direction, source, **extra))
        row.add(cents, lines)

    for movement in movements:
        cents = abs(int(movement.amount_cents))
        kind = pattern_key(movement)
        rule = None
        linked = [
            item.entry
            for item in movement.reconciliations.all()
            if item.state == "confirmed" and item.entry.purpose == "source_ledger"
        ]
        posted = [
            entry
            for entry in movement.journal_entries.all()
            if entry.state in (JournalEntry.State.APPROVED, JournalEntry.State.EXPORTED)
        ]
        if not linked and (record := _free_record(movement, free)) is not None:
            free.remove(record)
            linked = [record.entry]
        if linked:
            source, lines = LEDGER, _entry_lines(linked)
        elif posted:
            source, lines = POSTED, _entry_lines(posted)
        else:
            source, lines = NONE, {}
            rule = next((r for r in active if _matches(r.all_conditions, movement)), None)
            contra = files.get(str(movement.pk))
            if rule is not None:
                source = RULE
            elif contra:
                source = FILES
                lines = (
                    _simple(contra, bank, cents)
                    if movement.direction == "outflow"
                    else _simple(bank, contra, cents)
                )
            else:
                rule = next((r for r in drafts if _matches(r.all_conditions, movement)), None)
                source = DRAFT if rule is not None else NONE
            if rule is not None:
                actions = rule.actions
                lines = _simple(
                    actions.get("debit_account_code"), actions.get("credit_account_code"), cents
                )
        put(
            movement.description or "Sem histórico",
            movement.direction,
            source,
            cents,
            lines,
            kind=kind,
            rule=rule if source == DRAFT else None,
            movement_id=movement.pk,
        )
    for record in free:
        booked = record.accounting_entry
        if month <= booked.occurred_on <= end:
            put(
                record.entry.history.strip() or "Sem histórico",
                booked.direction,
                LEDGER_ONLY,
                abs(int(booked.amount_cents)),
                _entry_lines([record.entry]),
            )
    return sorted(
        _same_totals(list(rows.values())),
        key=lambda r: (ORDER.get(r.source, 2), -r.count, r.description.casefold()),
    )


def _same_totals(rows: list[Row]) -> list[Row]:
    """O Razão lançou em outra quantidade (resgate por resgate, por exemplo), mas nas mesmas contas
    e com o mesmo total do mês: é o mesmo fato, e fica só a linha do extrato, como “No Razão”."""

    def groups(sources: tuple[str, ...]) -> dict[Any, list[Row]]:
        found: dict[Any, list[Row]] = defaultdict(list)
        for row in rows:
            if row.source in sources:
                found[(row.direction, tuple(sorted(row.lines)))].append(row)
        return found

    booked = groups((LEDGER_ONLY,))
    merged: set[int] = set()
    for key, waiting in groups((RULE, FILES, DRAFT)).items():
        same = booked.get(key, [])
        if same and sum(r.total for r in same) == sum(r.total for r in waiting):
            merged |= {id(row) for row in same}
            for row in waiting:
                row.source, row.rule = LEDGER, None
    return [row for row in rows if id(row) not in merged]


def _money(cents: int) -> str:
    return f"{cents / 100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def build(company: ClientCompany, month: date) -> dict[str, Any]:
    """As contas da empresa com a tabela do mês, e os totais da página."""
    from apps.hub.month_company import month_end
    from apps.hub.postable_accounts import account_names

    end = month_end(month)
    found = [
        (account, rows)
        for account in FinancialAccount.objects.filter(
            organization_id=company.organization_id, company=company, active=True
        )
        .select_related("company")
        .order_by("name", "pk")
        if (rows := _account_rows(account, month, end))
    ]
    # D-521: a conta com mais movimentos abre a página.
    found.sort(key=lambda item: -sum(r.count for r in item[1] if r.source != LEDGER_ONLY))
    codes = {code for _a, rows in found for row in rows for _side, code in row.lines if code}
    names = account_names(company, codes)
    drafts: dict[Any, ReconciliationRule] = {}
    totals: dict[str, int] = defaultdict(int)
    used: set[str] = set()
    sections = []
    for account, rows in found:
        shown = []
        contras: set[str] = set()
        bank = str(account.ledger_code or "")
        for row in rows:
            totals[row.source] += row.count
            if row.rule is not None and is_pending(row.rule, STEP3_PREFIXES):
                drafts.setdefault(row.rule.pk, row.rule)
            contras |= {code for _side, code in row.lines if code and code != bank}
            split = len(row.lines) > 2
            label, tone = LABELS[row.source]
            shown.append(
                {
                    "description": row.description,
                    "direction": DIRECTIONS.get(row.direction, "—"),
                    "count": row.count,
                    "total": _money(row.total),
                    "source": row.source,
                    "label": label,
                    "tone": tone,
                    "rule_id": row.rule.pk if row.rule and row.rule.pk in drafts else None,
                    "movement_id": row.movement_id if row.source == NONE else None,
                    **{
                        side: [
                            {
                                "code": code,
                                "name": names.get(code, ""),
                                "amount": _money(cents) if split else "",
                            }
                            for (line_side, code), cents in sorted(
                                row.lines.items(), key=lambda item: -item[1]
                            )
                            if line_side == side and code
                        ]
                        for side in ("debit", "credit")
                    },
                }
            )
        used |= contras
        sections.append(
            {
                "account": account,
                "rows": shown,
                "movements": sum(r.count for r in rows if r.source != LEDGER_ONLY),
                "contras": len(contras),
            }
        )
    movements = sum(count for source, count in totals.items() if source != LEDGER_ONLY)
    return {
        "sections": sections,
        "movements": movements,
        "defined": movements - totals[DRAFT] - totals[NONE],
        "draft": totals[DRAFT],
        "missing": totals[NONE],
        "contras": len(used),
        "drafts": list(drafts.values()),
    }

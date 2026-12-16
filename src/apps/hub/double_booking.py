"""D-397: keep direct-use automatic entries (D-393) from booking twice what the office booked.

* A bank movement is "similar" to the Razão when a record of the same bank account, direction and
  amount exists within ``SIMILAR_DAYS`` calendar days and that record is not already confirmed with
  another movement. Similar movements are never posted automatically.
* D-454: it is also "similar" when free Razão records of the same day and direction add up
  exactly to its amount (the office booked it split, e.g. payroll per employee).
* An automatic entry only goes into the Domínio file once a Razão of its account and month arrived
  *after* the entry was approved; at file generation, an automatic entry that became similar (or
  was confirmed against the Razão) is withdrawn instead of exported.
* D-513: while the account's own Razão of a month has not arrived, the entries of the company's
  other accounts that book against this account (transfer, investment, withdrawal) stand in for it.
* D-515: the same note number in both histories stretches the window to ``NOTE_DAYS``; investment
  income booked once a month is compared by the month's total (``month_yields``).
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any

from apps.audit.models import AuditEvent
from apps.audit.services import record_event
from apps.hub.models import (
    FinancialAccount,
    IndependentLedgerRecord,
    JournalEntry,
    JournalLine,
    MovementReconciliation,
    NormalizedMovement,
    ReconciliationLedgerMapping,
    ReconciliationSourceFile,
)
from apps.hub.month_yields import MonthYield, is_yield, month_yields

DECISION = "D-397"
SIMILAR_DAYS = 5
NOTE_DAYS = 15  # D-515 item 1: same account, direction, amount and note number
POSTED_ACTION = "hub.reconciliation.direct_use_posted"
WITHDRAWN_ACTION = "hub.reconciliation.direct_use_withdrawn"

SUM_EXACT_LIMIT_CENTS = 100_000_000  # D-454 item 3: above R$ 1.000.000,00, a conservative check


class LedgerIndex(dict[tuple[str, int], list[tuple[date, frozenset[Any]]]]):
    """Razão records by (direction, amount); ``free_by_day`` keeps, per (direction, day), the
    amounts of records not confirmed with any movement (D-454)."""

    def __init__(self) -> None:
        super().__init__()
        self.free_by_day: dict[tuple[str, date], list[int]] = defaultdict(list)
        self._covered: dict[tuple[str, date, int], bool] = {}
        # D-515: history of each record, in the same order as the lists above
        self.histories: dict[tuple[str, int], list[str]] = defaultdict(list)
        self.yields: dict[Any, MonthYield] = {}


def ledger_index(account: FinancialAccount) -> LedgerIndex:
    """Razão records of the account by (direction, amount), with the movements they confirm."""
    confirmed: dict[Any, set[Any]] = defaultdict(set)
    for entry_id, movement_id in MovementReconciliation.objects.filter(
        organization_id=account.organization_id,
        state=MovementReconciliation.State.CONFIRMED,
        entry__independent_source__financial_account=account,
    ).values_list("entry_id", "movement_id"):
        confirmed[entry_id].add(movement_id)
    index = LedgerIndex()
    yields: list[tuple[date, str, int, Any]] = []
    for entry_id, occurred, direction, amount, history in IndependentLedgerRecord.objects.filter(
        organization_id=account.organization_id, financial_account=account
    ).values_list(
        "entry_id",
        "accounting_entry__occurred_on",
        "accounting_entry__direction",
        "accounting_entry__amount_cents",
        "entry__history",
    ):
        if occurred:
            cents = abs(int(amount or 0))
            index.setdefault((str(direction), cents), []).append(
                (occurred, frozenset(confirmed.get(entry_id, ())))
            )
            index.histories[(str(direction), cents)].append(history or "")
            if entry_id not in confirmed and cents > 0:
                index.free_by_day[(str(direction), occurred)].append(cents)
                if is_yield(history):
                    yields.append((occurred, str(direction), cents, entry_id))
    for occurred, direction, cents in _other_side(account):  # D-513
        index.setdefault((direction, cents), []).append((occurred, frozenset()))
        index.histories[(direction, cents)].append("")
        index.free_by_day[(direction, occurred)].append(cents)
    index.yields = month_yields(account, yields)  # D-515 item 2
    return index


def _other_side(account: FinancialAccount) -> list[tuple[date, str, int]]:
    """D-513 item 2: lines on this account in the Razão of the company's other accounts, only for
    months whose own Razão has not arrived (with it, each booking would count twice)."""
    from apps.hub.direct_use import _ledger_months

    code = str(account.ledger_code or "").strip()
    if not code:
        return []
    mapping = ReconciliationLedgerMapping.objects.filter(financial_account=account).first()
    scope = mapping.scope if mapping is not None and isinstance(mapping.scope, dict) else {}
    inflow_side = scope.get("bank_inflow_side") or JournalLine.Side.DEBIT
    own_months = _ledger_months(account)
    lines = (
        JournalLine.objects.filter(
            organization_id=account.organization_id,
            account_code=code,
            entry__company_id=account.company_id,
            entry__purpose="source_ledger",
            entry__independent_source__isnull=False,
        )
        .exclude(entry__independent_source__financial_account=account)
        .exclude(amount_cents=0)
        .order_by("entry__occurred_on", "pk")
        .values_list(
            "entry__occurred_on",
            "side",
            "amount_cents",
            "entry__independent_source__external_key",
            "entry__independent_source__financial_account_id",
        )
    )
    # The same journal may come in the Razão of two other accounts: one of them is enough.
    owner: dict[str, Any] = {}
    found = []
    for occurred, side, cents, key, owner_id in lines:
        if occurred is None or (occurred.year, occurred.month) in own_months:
            continue
        if owner.setdefault(key, owner_id) != owner_id:
            continue
        direction = "inflow" if side == inflow_side else "outflow"
        found.append((occurred, direction, abs(int(cents))))
    return found


def covered_by_same_day_sum(index: LedgerIndex, movement: NormalizedMovement) -> bool:
    """D-454: free Razão records of the same day and direction add up exactly to the movement."""
    if movement.occurred_on is None or not isinstance(index, LedgerIndex):
        return False
    target = abs(movement.amount_cents)
    key = (movement.direction, movement.occurred_on, target)
    if target <= 0:
        return False
    if key not in index._covered:
        amounts = [
            cents
            for cents in index.free_by_day.get((movement.direction, movement.occurred_on), ())
            if cents <= target
        ]
        if len(amounts) < 2:
            covered = False
        elif target > SUM_EXACT_LIMIT_CENTS:
            covered = sum(amounts) >= target
        else:
            mask = (1 << (target + 1)) - 1
            reach = 1
            for cents in amounts:
                reach |= (reach << cents) & mask
            covered = bool((reach >> target) & 1)
        index._covered[key] = covered
    return index._covered[key]


def _same_note(first: str, second: str) -> bool:
    """Both histories name the same note (and not two different instalments of it)."""
    from apps.hub.multisource.client_cashbook import extract_refs

    def notes(text: str) -> set[tuple[str, str]]:
        return {
            (number.lstrip("0"), ref.installment.lstrip("0"))
            for ref in extract_refs(text)
            if ref.kind == "nf"
            for number in ref.number.split("/")
        }

    return any(
        number == other and (not part or not other_part or part == other_part)
        for number, part in notes(first)
        for other, other_part in notes(second)
    )


def _texts(movement: NormalizedMovement) -> str:
    return f"{movement.description or ''} \n {movement.original_description or ''}"


def same_note_record(
    index: LedgerIndex, movement: NormalizedMovement, position: int, occurred: date
) -> bool:
    """D-515 item 1: the record ``position`` is this movement's booking, by the note number.

    Equal instalments of one note are never guessed: another open movement with the same note and
    amount around the record leaves the decision to a person."""
    key = (movement.direction, abs(int(movement.amount_cents)))
    histories = index.histories.get(key, []) if isinstance(index, LedgerIndex) else []
    if (
        movement.occurred_on is None
        or position >= len(histories)
        or abs((occurred - movement.occurred_on).days) > NOTE_DAYS
        or not _same_note(_texts(movement), histories[position])
    ):
        return False
    window = timedelta(days=NOTE_DAYS)
    others = (
        NormalizedMovement.objects.filter(
            organization_id=movement.organization_id,
            financial_account_id=movement.financial_account_id,
            source_file__origin="bank_statement",
            occurred_on__range=(occurred - window, occurred + window),
            direction=movement.direction,
            amount_cents=movement.amount_cents,
        )
        .exclude(pk=movement.pk)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exclude(reconciliations__state=MovementReconciliation.State.CONFIRMED)
    )
    return not any(_same_note(_texts(other), histories[position]) for other in others)


def yield_gap(index: LedgerIndex, movement: NormalizedMovement) -> MonthYield | None:
    """D-515 item 2: the month's income is booked in the Razão with another total."""
    found = index.yields.get(movement.pk) if isinstance(index, LedgerIndex) else None
    return found if found is not None and found.difference else None


def booked_in_other_shape(index: LedgerIndex, movement: NormalizedMovement) -> bool:
    """D-515 item 3: in the Razão by the note number or inside the month's income."""
    if movement.pk in index.yields:
        return True
    key = (movement.direction, abs(int(movement.amount_cents)))
    return any(
        not (used_by - {movement.pk}) and same_note_record(index, movement, position, occurred)
        for position, (occurred, used_by) in enumerate(index.get(key, ()))
    )


def is_similar(index: LedgerIndex, movement: NormalizedMovement) -> bool:
    """A free Razão record close enough in date may be this very booking: never post it."""
    if movement.occurred_on is None:
        return False
    if isinstance(index, LedgerIndex) and movement.pk in index.yields:  # D-515 item 3
        return True
    for position, (occurred, used_by) in enumerate(
        index.get((movement.direction, abs(movement.amount_cents)), ())
    ):
        if not (used_by - {movement.pk}) and (
            abs((occurred - movement.occurred_on).days) <= SIMILAR_DAYS
            or same_note_record(index, movement, position, occurred)
        ):
            return True
    return covered_by_same_day_sum(index, movement)  # D-454


class LedgerMatcher:
    """D-490/D-513: says whether each movement is already booked, using each Razão record once.

    Confirmed with the Razão, a free record of the same direction and amount within
    ``SIMILAR_DAYS`` (or with the same note, D-515), the exact sum of the day, or the month's
    income booked once with the same total, always in the movement's own account."""

    def __init__(self) -> None:
        self._indexes: dict[Any, LedgerIndex] = {}
        self._taken: set[tuple[Any, tuple[str, int], int]] = set()

    def _index(self, account: FinancialAccount) -> LedgerIndex:
        if account.pk not in self._indexes:
            self._indexes[account.pk] = ledger_index(account)
        return self._indexes[account.pk]

    def gap(self, movement: NormalizedMovement) -> MonthYield | None:
        account = movement.financial_account
        return yield_gap(self._index(account), movement) if account is not None else None

    def covers(self, movement: NormalizedMovement) -> bool:
        from apps.hub.reconciliation_bridge import movement_has_ledger_match

        account = movement.financial_account
        if account is None or movement.occurred_on is None:
            return False
        if movement_has_ledger_match(movement):
            return True
        index = self._index(account)
        if movement.pk in index.yields:
            return not index.yields[movement.pk].difference
        key = (movement.direction, abs(int(movement.amount_cents)))
        for position, (occurred, used_by) in enumerate(index.get(key, ())):
            if (
                (account.pk, key, position) not in self._taken
                and not (used_by - {movement.pk})
                and (
                    abs((occurred - movement.occurred_on).days) <= SIMILAR_DAYS
                    or same_note_record(index, movement, position, occurred)
                )
            ):
                self._taken.add((account.pk, key, position))
                return True
        return covered_by_same_day_sum(index, movement)


def razao_read_after(account: FinancialAccount, month: date, moment: datetime | None) -> bool:
    """A Razão of this account and month arrived after ``moment`` (agent or CSV import)."""
    from apps.intelligence.models import NativeLedgerCollection

    if moment is None:
        return False
    for scope in NativeLedgerCollection.objects.filter(
        financial_account=account,
        state=NativeLedgerCollection.State.IMPORTED,
        completed_at__gt=moment,
    ).values_list("scope", flat=True):
        try:
            start = date.fromisoformat(str((scope or {}).get("period_start")))
        except (TypeError, ValueError):
            continue
        if (start.year, start.month) == (month.year, month.month):
            return True
    return ReconciliationSourceFile.objects.filter(
        organization_id=account.organization_id,
        financial_account=account,
        origin=ReconciliationSourceFile.Origin.ACCOUNTING,
        created_at__gt=moment,
    ).exists()


def automatic_entry_ids(entry_ids: list[Any]) -> set[str]:
    return set(
        AuditEvent.objects.filter(
            action=POSTED_ACTION, target_id__in=[str(pk) for pk in entry_ids]
        ).values_list("target_id", flat=True)
    )


@dataclass
class ExportCheck:
    held: dict[tuple[Any, date], int] = field(default_factory=dict)
    held_ids: set[str] = field(default_factory=set)
    withdrawn: int = 0
    accounts: dict[Any, FinancialAccount] = field(default_factory=dict)

    def held_months(self) -> list[dict[str, Any]]:
        rows = []
        for (account_id, month), count in sorted(
            self.held.items(), key=lambda item: (str(item[0][0]), item[0][1])
        ):
            account = self.accounts[account_id]
            rows.append(
                {
                    "account": account,
                    "company_id": account.company_id,
                    "month": month,
                    "count": count,
                }
            )
        return rows

    def message(self) -> str:
        months = ", ".join(
            f"{row['account'].name} {row['month']:%m/%Y}" for row in self.held_months()
        )
        return (
            f"{len(self.held_ids)} lançamento(s) da CICA aguardam o Razão atualizado de {months}. "
            "Atualize o Razão em Extrato e Razão e gere o arquivo de novo."
        )


def check_export(
    *, organization: Any, company: Any, start: date, end: date, withdraw: bool
) -> ExportCheck:
    """Hold automatic entries without a newer Razão; withdraw the ones the Razão now covers."""
    from apps.hub.direct_use import direct_use_enabled
    from apps.hub.reconciliation_bridge import movement_has_ledger_match

    result = ExportCheck()
    if not direct_use_enabled(organization):
        return result
    entries = list(
        JournalEntry.objects.filter(
            organization=organization,
            company=company,
            state=JournalEntry.State.APPROVED,
            occurred_on__range=(start, end),
            movement__isnull=False,
        )
        .exclude(purpose="source_ledger")
        .select_related("movement", "movement__financial_account")
        .order_by("occurred_on", "id")
    )
    automatic = automatic_entry_ids([entry.pk for entry in entries])
    indexes: dict[Any, LedgerIndex] = {}
    for entry in entries:
        if str(entry.pk) not in automatic:
            continue
        movement = entry.movement
        account = movement.financial_account if movement else None
        if movement is None or account is None:
            continue
        result.accounts[account.pk] = account
        if account.pk not in indexes:
            indexes[account.pk] = ledger_index(account)
        reason = ""
        if movement_has_ledger_match(movement):
            reason = "conferido_com_o_razao"
        elif is_similar(indexes[account.pk], movement):
            reason = "parecido_com_o_razao"
        if reason:
            if withdraw:
                JournalEntry.objects.filter(pk=entry.pk, state=JournalEntry.State.APPROVED).update(
                    state=JournalEntry.State.INVALID
                )
                record_event(
                    action=WITHDRAWN_ACTION,
                    actor=None,
                    organization=organization,
                    target=entry,
                    metadata={"decision": DECISION, "reason": reason},
                )
            result.withdrawn += 1
            result.held_ids.add(str(entry.pk))
            continue
        # D-408 supersedes the D-397 hold in direct use: the Razão already read is enough
        # (entries only exist after it arrived, D-393); covered entries were withdrawn above.
    return result


def statement_complement(history: str, description: str) -> str:
    """Rule history followed by the bank text, so the office recognises the document."""
    history, description = (history or "").strip(), (description or "").strip()
    if not description or description.casefold() in history.casefold():
        return history[:500]
    if not history:
        return description[:500]
    return f"{history} · {description}"[:500]


def withdraw_covered(account: FinancialAccount) -> int:
    """After a Razão arrives, automatic entries it now covers (confirmed/similar) are withdrawn."""
    from apps.hub.reconciliation_bridge import movement_has_ledger_match

    entries = list(
        JournalEntry.objects.filter(
            organization_id=account.organization_id,
            state=JournalEntry.State.APPROVED,
            movement__financial_account=account,
        ).select_related("movement", "organization")
    )
    automatic = automatic_entry_ids([entry.pk for entry in entries])
    index = None
    count = 0
    for entry in entries:
        if str(entry.pk) not in automatic or entry.movement is None:
            continue
        if index is None:
            index = ledger_index(account)
        if movement_has_ledger_match(entry.movement):
            reason = "conferido_com_o_razao"
        elif is_similar(index, entry.movement):
            reason = "parecido_com_o_razao"
        else:
            continue
        JournalEntry.objects.filter(pk=entry.pk, state=JournalEntry.State.APPROVED).update(
            state=JournalEntry.State.INVALID
        )
        record_event(
            action=WITHDRAWN_ACTION,
            actor=None,
            organization=entry.organization,
            target=entry,
            metadata={"decision": DECISION, "reason": reason},
        )
        count += 1
    return count


def pending_export_summary(office: Any, companies: Any) -> list[dict[str, Any]]:
    """Per company: approved entries ready for the Domínio file and the ones awaiting the Razão."""
    from django.db.models import Max, Min

    from apps.hub.direct_use import direct_use_enabled

    if not direct_use_enabled(office):
        return []
    rows = []
    approved = (
        JournalEntry.objects.filter(
            organization=office, company__in=companies, state=JournalEntry.State.APPROVED
        )
        .exclude(purpose="source_ledger")
        .values("company_id")
        .annotate(first=Min("occurred_on"), last=Max("occurred_on"))
    )
    for item in approved:
        company = companies.get(pk=item["company_id"])
        check = check_export(
            organization=office,
            company=company,
            start=item["first"],
            end=item["last"],
            withdraw=False,
        )
        total = (
            JournalEntry.objects.filter(
                organization=office,
                company=company,
                state=JournalEntry.State.APPROVED,
            )
            .exclude(purpose="source_ledger")
            .count()
        )
        rows.append(
            {
                "company": company,
                "ready": max(total - len(check.held_ids), 0),
                "held": check.held_months(),
                "first": item["first"],
                "last": item["last"],
            }
        )
    return sorted(rows, key=lambda row: row["company"].name)

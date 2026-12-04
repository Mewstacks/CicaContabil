"""A read-only bank/ledger workbench, independent of posting-account setup."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from typing import Any
from urllib.parse import unquote, urlencode, urlsplit

from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpRequest, QueryDict
from django.urls import reverse

from apps.hub.models import IndependentLedgerRecord, ReconciliationSourceFile
from apps.hub.reconciliation_bridge import compatible_record
from apps.hub.reconciliation_report import build_source_report, report_period_params
from apps.hub.reconciliation_service import ReconciliationError


def _local_return(candidate: str, expected_path: str) -> bool:
    try:
        parts = urlsplit(candidate)
    except ValueError:
        return False
    decoded = unquote(candidate)
    return bool(
        candidate.startswith("/")
        and not candidate.startswith("//")
        and not parts.scheme
        and not parts.netloc
        and parts.path == expected_path
        and not parts.fragment
        and "\\" not in decoded
        and not any(ord(c) < 32 or ord(c) == 127 for c in decoded)
    )


def portfolio_return_url(request: HttpRequest) -> str:
    """Keep the portfolio filter context without accepting an arbitrary return URL."""
    values = request.GET.getlist("portfolio_return")
    if len(values) != 1:
        return ""
    candidate = values[0]
    return candidate if _local_return(candidate, reverse("hub:reconciliation-portfolio")) else ""


def conference_return_url(request: HttpRequest, source_id: object) -> str:
    """Only return to this movement's own source, never another tenant or host."""
    values = request.GET.getlist("return_to")
    if len(values) != 1:
        return ""
    candidate = values[0]
    fallback = reverse("hub:reconciliation-source-review", kwargs={"source_id": source_id})
    if not _local_return(candidate, fallback):
        return ""
    try:
        report_period_params(QueryDict(urlsplit(candidate).query))
    except ReconciliationError:
        return ""
    return candidate


def exact_conference_pairs(
    source: ReconciliationSourceFile,
    period: dict[str, Any],
    report: dict[str, Any] | None = None,
    *,
    repeated: bool = False,
) -> list[tuple[Any, IndependentLedgerRecord]]:
    """Unallocated movements whose date, direction and amount match exactly one free record.

    Ambiguous days/amounts, partial allocations and records already used stay for the
    individual review; this only shortens the obvious cases the operator chooses to confirm.
    With ``repeated`` (D-400, direct use) it returns instead the pairs of repeated-value groups.
    """
    from apps.hub.models import MovementReconciliation

    if report is None:
        report = build_source_report(source, **period)
    free = {
        row["reference"]
        for row in report["bank_rows"]
        if row["amount_cents"] > 0 and row["allocated_cents"] == 0
    }
    movements = list(
        source.movements.filter(pk__in=free).select_related("source_file", "financial_account")
    )
    if not movements:
        return []
    keys: dict[tuple[Any, str, int], list[Any]] = defaultdict(list)
    for movement in movements:
        keys[(movement.occurred_on, movement.direction, abs(movement.amount_cents))].append(
            movement
        )
    used = set(
        MovementReconciliation.objects.filter(
            organization_id=source.organization_id,
            state=MovementReconciliation.State.CONFIRMED,
            entry__company_id=source.company_id,
        ).values_list("entry_id", flat=True)
    )
    records: dict[tuple[Any, str, int], list[IndependentLedgerRecord]] = defaultdict(list)
    for record in IndependentLedgerRecord.objects.filter(
        organization_id=source.organization_id,
        financial_account_id=source.financial_account_id,
        source_file__company_id=source.company_id,
        source_file__organization_id=source.organization_id,
        source_file__origin="accounting",
        entry__organization_id=source.organization_id,
        entry__company_id=source.company_id,
        entry__movement__isnull=True,
        entry__occurred_on__in={key[0] for key in keys},
        accounting_entry__company_id=source.company_id,
        accounting_entry__organization_id=source.organization_id,
        accounting_entry__data_source__organization_id=source.organization_id,
    ).select_related(
        "entry", "accounting_entry__data_source", "source_file", "financial_account", "bank_line"
    ):
        entry = record.accounting_entry
        records[(entry.occurred_on, entry.direction, entry.amount_cents)].append(record)
    pairs = []
    for key, group in keys.items():
        if repeated:
            if len(group) >= 2:
                pairs.extend(_repeated_group_pairs(group, records.get(key, []), used))
            continue
        if len(group) != 1:
            continue
        movement = group[0]
        matches = [
            record
            for record in records.get(key, [])
            if record.entry_id not in used and compatible_record(movement, record)
        ]
        if len(matches) == 1 and len(records.get(key, [])) == 1:
            pairs.append((movement, matches[0]))
    return sorted(pairs, key=lambda pair: (pair[0].occurred_on, pair[0].source_key, pair[0].pk))


def _history_key(text: str) -> str:
    import unicodedata

    plain = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()
    return " ".join(plain.upper().split())


def _free_ledger_records(source: ReconciliationSourceFile, days: set[Any]) -> list[Any]:
    """Razão records of the statement's account on `days`, under the exact-pair filters."""
    return list(
        IndependentLedgerRecord.objects.filter(
            organization_id=source.organization_id,
            financial_account_id=source.financial_account_id,
            source_file__company_id=source.company_id,
            source_file__organization_id=source.organization_id,
            source_file__origin="accounting",
            entry__organization_id=source.organization_id,
            entry__company_id=source.company_id,
            entry__movement__isnull=True,
            entry__occurred_on__in=days,
            accounting_entry__company_id=source.company_id,
            accounting_entry__organization_id=source.organization_id,
            accounting_entry__data_source__organization_id=source.organization_id,
        ).select_related(
            "entry",
            "accounting_entry__data_source",
            "source_file",
            "financial_account",
            "bank_line",
        )
    )


def same_day_groups(
    source: ReconciliationSourceFile, period: dict[str, Any]
) -> list[tuple[list[Any], list[IndependentLedgerRecord]]]:
    """D-451: one bank item against several Razão records of the same day, or the reverse.

    Takes, per day and direction, every unreconciled movement of the account and every free
    Razão record. A group is returned only when the sums are equal to the cent, one side has a
    single item and the other two or more, every pair is compatible, nothing of that day and
    direction is partly reconciled and nobody undid a reconciliation of its movements (D-396).
    """
    from apps.hub.models import MovementReconciliation, NormalizedMovement

    if not source.financial_account_id:
        return []
    movements = list(
        NormalizedMovement.objects.filter(
            organization_id=source.organization_id,
            company_id=source.company_id,
            financial_account_id=source.financial_account_id,
            source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
            occurred_on__gte=period["start"],
            occurred_on__lte=period["end"],
        )
        .exclude(amount_cents=0)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .select_related("source_file", "financial_account")
    )
    if not movements:
        return []
    allocations = MovementReconciliation.objects.filter(
        organization_id=source.organization_id, entry__company_id=source.company_id
    )
    movement_used: dict[Any, int] = defaultdict(int)
    entry_used: dict[Any, int] = defaultdict(int)
    for movement_id, entry_id, amount in allocations.filter(
        state=MovementReconciliation.State.CONFIRMED
    ).values_list("movement_id", "entry_id", "amount_cents"):
        movement_used[movement_id] += amount
        entry_used[entry_id] += amount
    undone = set(
        allocations.filter(state=MovementReconciliation.State.UNDONE).values_list(
            "movement_id", flat=True
        )
    )
    blocked: set[tuple[Any, str]] = set()
    bank: dict[tuple[Any, str], list[Any]] = defaultdict(list)
    for movement in movements:
        key = (movement.occurred_on, movement.direction)
        used = movement_used.get(movement.pk, 0)
        if used == 0:
            bank[key].append(movement)
        elif used < abs(movement.amount_cents):
            blocked.add(key)
    if not bank:
        return []
    ledger: dict[tuple[Any, str], list[IndependentLedgerRecord]] = defaultdict(list)
    for record in _free_ledger_records(source, {key[0] for key in bank}):
        entry = record.accounting_entry
        key = (entry.occurred_on, entry.direction)
        used = entry_used.get(record.entry_id, 0)
        if used == 0:
            ledger[key].append(record)
        elif used < abs(entry.amount_cents):
            blocked.add(key)
    groups = []
    for key in sorted(bank, key=lambda item: (item[0], item[1])):
        group, free = bank[key], ledger.get(key, [])
        if key in blocked or not free or min(len(group), len(free)) != 1:
            continue
        if max(len(group), len(free)) < 2:
            continue  # one against one is the exact pair's job (D-388)
        if sum(abs(m.amount_cents) for m in group) != sum(
            abs(r.accounting_entry.amount_cents) for r in free
        ):
            continue
        if any(movement.pk in undone for movement in group):
            continue
        if not all(compatible_record(m, r) for m in group for r in free):
            continue
        groups.append(
            (
                sorted(group, key=lambda m: (m.source_key, str(m.pk))),
                sorted(free, key=lambda r: str(r.entry_id)),
            )
        )
    return groups


def _repeated_group_pairs(
    group: list[Any], records: list[IndependentLedgerRecord], used: set[Any]
) -> list[tuple[Any, IndependentLedgerRecord]]:
    """D-400: n equal bank movements and exactly n free equal Razão records are paired.

    Same history first (when unique on both sides), then statement order with Razão order.
    Any pairing gives the same reconciliation; a group of different sizes is left alone.
    """
    free = [record for record in records if record.entry_id not in used]
    if len(free) != len(group):
        return []
    movements = sorted(group, key=lambda m: (m.source_key, str(m.pk)))
    free.sort(key=lambda r: (r.entry.occurred_on, str(r.entry_id)))
    if not all(compatible_record(m, r) for m in movements for r in free):
        return []
    bank_keys = [_history_key(m.original_description or m.description) for m in movements]
    ledger_keys = [_history_key(r.entry.history) for r in free]
    pairs: list[tuple[Any, IndependentLedgerRecord]] = []
    left_m, left_r = list(movements), list(free)
    for movement, bank_key in zip(movements, bank_keys, strict=True):
        if not bank_key or bank_keys.count(bank_key) != 1 or ledger_keys.count(bank_key) != 1:
            continue
        record = free[ledger_keys.index(bank_key)]
        pairs.append((movement, record))
        left_m.remove(movement)
        left_r.remove(record)
    pairs.extend(zip(left_m, left_r, strict=True))
    return pairs


def source_review_context(source: ReconciliationSourceFile, request: HttpRequest) -> dict[str, Any]:
    period = report_period_params(request.GET)
    report = build_source_report(source, **period)
    portfolio_return = portfolio_return_url(request)
    state = request.GET.get("state", "pending")
    if state not in {"all", "pending", "confirmed"}:
        state = "pending"
    query = request.GET.get("q", "").strip()[:100]
    bank_rows = {row["reference"]: row for row in report["bank_rows"]}
    ids = set(bank_rows)
    if state == "pending":
        ids = {
            key
            for key, row in bank_rows.items()
            if row["remaining_cents"] != 0 or row["amount_cents"] == 0
        }
    elif state == "confirmed":
        ids = {
            key
            for key, row in bank_rows.items()
            if row["remaining_cents"] == 0 and row["amount_cents"] > 0
        }
    movements = source.movements.filter(pk__in=ids).select_related(
        "source_file", "financial_account"
    )
    if query:
        movements = movements.filter(
            Q(original_description__icontains=query) | Q(description__icontains=query)
        )
    page = Paginator(movements.order_by("occurred_on", "source_key", "pk"), 50).get_page(
        request.GET.get("page")
    )
    visible = list(page.object_list)
    candidates: dict[tuple[Any, str, int], list[IndependentLedgerRecord]] = defaultdict(list)
    if visible:
        dates = {movement.occurred_on for movement in visible}
        for record in IndependentLedgerRecord.objects.filter(
            organization_id=source.organization_id,
            financial_account_id=source.financial_account_id,
            source_file__company_id=source.company_id,
            source_file__organization_id=source.organization_id,
            source_file__origin="accounting",
            entry__organization_id=source.organization_id,
            entry__company_id=source.company_id,
            entry__movement__isnull=True,
            entry__occurred_on__in=dates,
            accounting_entry__company_id=source.company_id,
            accounting_entry__organization_id=source.organization_id,
            accounting_entry__data_source__organization_id=source.organization_id,
        ).select_related(
            "entry",
            "accounting_entry__data_source",
            "source_file",
            "financial_account",
            "bank_line",
        ):
            entry = record.accounting_entry
            candidates[(entry.occurred_on, entry.direction, entry.amount_cents)].append(record)
    report_params = {key: value.isoformat() for key, value in period.items() if value is not None}
    if portfolio_return:
        report_params["portfolio_return"] = portfolio_return
    params = {"state": state, "q": query, **report_params}
    list_path = reverse("hub:reconciliation-source-review", kwargs={"source_id": source.pk})
    return_path = list_path + "?" + urlencode({**params, "page": page.number})
    items = []
    for movement in visible:
        row = bank_rows[str(movement.pk)]
        matches = [
            record
            for record in candidates.get(
                (movement.occurred_on, movement.direction, abs(movement.amount_cents)), []
            )
            if compatible_record(movement, record)
        ]
        confirmed = row["amount_cents"] > 0 and row["remaining_cents"] == 0
        partial = not confirmed and row["allocated_cents"] > 0
        items.append(
            {
                "movement": movement,
                "amount_brl": Decimal(row["amount_cents"]) / 100,
                "allocated_brl": Decimal(row["allocated_cents"]) / 100,
                "remaining_brl": Decimal(row["remaining_cents"]) / 100,
                "state": "confirmed" if confirmed else "partial" if partial else "pending",
                "state_label": "Conferido" if confirmed else "Parcial" if partial else "A conferir",
                "candidate_count": len(matches),
                "candidate_history": matches[0].entry.history if len(matches) == 1 else "",
                "detail_url": reverse(
                    "hub:reconciliation-movement", kwargs={"movement_id": movement.pk}
                )
                + "?"
                + urlencode({"return_to": return_path}),
            }
        )
    return {
        "conference_source": source,
        "conference_report": report,
        "conference_rows": items,
        "conference_page": page,
        "conference_query": query,
        "conference_state": state,
        "conference_querystring": urlencode(params),
        "conference_report_querystring": urlencode(report_params),
        "conference_portfolio_return_url": portfolio_return,
        "conference_period_start": period["start"].isoformat() if period["start"] else "",
        "conference_period_end": period["end"].isoformat() if period["end"] else "",
        "conference_confirmed_count": sum(
            row["amount_cents"] > 0 and row["remaining_cents"] == 0 for row in bank_rows.values()
        ),
        "conference_bank_net_brl": Decimal(report["bank_net_cents"]) / 100,
        "conference_ledger_net_brl": Decimal(report["ledger_net_cents"]) / 100,
        "conference_difference_brl": Decimal(report["period_difference_cents"]) / 100,
        "conference_exact_count": len(exact_conference_pairs(source, period, report)),
        "conference_period_label": (
            f"{period_label(report.get('period_start'))} a {period_label(report.get('period_end'))}"
        ),
    }


def period_label(value: Any) -> str:
    """Show ISO report dates as the customer reads them (dd/mm/aaaa)."""
    text = str(value or "")
    if len(text) == 10 and text[4] == "-" and text[7] == "-":
        return f"{text[8:10]}/{text[5:7]}/{text[:4]}"
    return text

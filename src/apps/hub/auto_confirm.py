"""D-388: unique exact bank/Razão pairs are confirmed by the system, not by an extra click."""

from __future__ import annotations

import calendar
import logging
from datetime import date
from typing import Any

from django.db import transaction

from apps.audit.services import record_event

logger = logging.getLogger(__name__)
AUTO_NOTE = (
    "Confirmação automática (D-388): data, valor, direção e conta iguais a um único "
    "registro do Razão."
)
REPEATED_NOTE = (
    "Confirmação automática (D-400): valor repetido — data, valor, direção e conta iguais, com o "
    "mesmo número de movimentos no extrato e de registros no Razão."
)


GROUP_NOTE = (
    "Confirmação automática (D-451): grupo do mesmo dia — conta, data e direção iguais, um item de "
    "um lado e vários do outro, com a mesma soma ao centavo."
)


def _confirm(source: Any, movement: Any, entry: Any, amount: int, note: str, actor: Any) -> Any:
    from apps.hub.reconciliation_service import confirm_reconciliation

    reconciliation = confirm_reconciliation(
        movement=movement,
        entry=entry,
        amount_cents=amount,
        evidence={
            "note": note,
            "source": movement.source_reference,
            "batch": True,
            "automatic": True,
        },
        actor=actor,
    )
    record_event(
        action="hub.reconciliation.reconciliation_confirmed",
        actor=actor,
        organization=source.organization,
        target=reconciliation,
        metadata={
            "movement_id": str(movement.id),
            "entry_id": str(reconciliation.entry_id),
            "amount_cents": reconciliation.amount_cents,
            "batch": True,
            "automatic": True,
        },
    )
    return reconciliation


def _confirm_same_day_groups(source: Any, period: dict[str, date], actor: Any) -> int:
    """D-451: confirm each same-day group whole or not at all; returns the movements confirmed."""
    from apps.hub.reconciliation_workbench import same_day_groups

    confirmed = 0
    for movements, records in same_day_groups(source, period):
        try:
            with transaction.atomic():
                if len(records) == 1:  # N bank items against 1 Razão record
                    for movement in movements:
                        _confirm(
                            source,
                            movement,
                            records[0].entry,
                            abs(movement.amount_cents),
                            GROUP_NOTE,
                            actor,
                        )
                else:  # 1 bank item against N Razão records
                    for record in records:
                        _confirm(
                            source,
                            movements[0],
                            record.entry,
                            abs(record.accounting_entry.amount_cents),
                            GROUP_NOTE,
                            actor,
                        )
        except Exception:
            logger.exception("Grupo do mesmo dia pulado no extrato %s", source.pk)
            continue
        confirmed += len(movements)
    return confirmed


def _month_period(month: date) -> dict[str, date]:
    last = calendar.monthrange(month.year, month.month)[1]
    return {"start": month.replace(day=1), "end": month.replace(day=last)}


def _group_key(movement: Any) -> tuple[Any, str, int]:
    return (movement.occurred_on, movement.direction, abs(movement.amount_cents))


def auto_confirm_exact(*, source: Any, month: date, actor: Any) -> int:
    """Confirm every unique exact pair of one bank statement in one month; never raises."""

    from apps.hub.direct_use import direct_use_enabled
    from apps.hub.models import ClientCompany, MovementReconciliation, ReconciliationSourceFile
    from apps.hub.reconciliation_workbench import exact_conference_pairs

    if (
        source is None
        or actor is None
        or source.origin != ReconciliationSourceFile.Origin.BANK_STATEMENT
        or not source.financial_account_id
    ):
        return 0
    period = _month_period(month)
    try:
        with transaction.atomic():
            ClientCompany.objects.select_for_update().get(pk=source.company_id)
            candidates = [
                (movement, record, AUTO_NOTE)
                for movement, record in exact_conference_pairs(source, period)[:1000]
            ]
            if direct_use_enabled(source.organization):  # D-400: repeated-value groups
                candidates += [
                    (movement, record, REPEATED_NOTE)
                    for movement, record in exact_conference_pairs(source, period, repeated=True)
                ][:1000]
            undone_rows = list(
                MovementReconciliation.objects.filter(
                    movement_id__in=[movement.pk for movement, _record, _note in candidates],
                    state=MovementReconciliation.State.UNDONE,
                ).values_list("movement_id", flat=True)
            )
            undone = set(undone_rows)
            undone_keys = {  # D-400: a group where someone undid a pair is left to the person
                _group_key(movement)
                for movement, _record, note in candidates
                if note == REPEATED_NOTE and movement.pk in undone
            }
            pairs = []
            for movement, record, note in candidates:
                if movement.pk in undone:
                    continue  # D-396: a person undid it; the routine never redoes it
                if note == REPEATED_NOTE and _group_key(movement) in undone_keys:
                    continue
                try:
                    with transaction.atomic():  # D-396: one failing pair never voids the others
                        _confirm(
                            source, movement, record.entry, abs(movement.amount_cents), note, actor
                        )
                except Exception:
                    logger.exception(
                        "Confirmação automática pulada para o movimento %s", movement.pk
                    )
                    continue
                pairs.append((movement, record))
            grouped = (
                _confirm_same_day_groups(source, period, actor)
                if direct_use_enabled(source.organization)
                else 0
            )
            if pairs:
                record_event(
                    action="hub.reconciliation.exact_matches_confirmed",
                    actor=actor,
                    organization=source.organization,
                    target=source,
                    metadata={
                        "count": len(pairs),
                        "automatic": True,
                        "period": {key: str(value) for key, value in period.items()},
                    },
                )
            # D-393: in direct use, a Razão month with no exact pair still posts what is missing.
            if pairs or grouped or direct_use_enabled(source.organization):
                from apps.hub.depara_ledger import refresh_ledger_suggestions

                refresh_ledger_suggestions(source.financial_account_id)
            return len(pairs) + grouped
    except Exception:
        logger.exception("Confirmação automática não executada para o extrato %s", source.pk)
        return 0


def auto_confirm_for_job(job: Any) -> int:
    """After a Razão arrives, confirm exact pairs of the statement it was requested for."""

    from apps.hub.models import ReconciliationSourceFile

    try:
        month = date.fromisoformat(str(job.scope.get("period_start")))
    except (TypeError, ValueError):
        return 0
    sources = []
    if job.bank_source_id:
        sources.append(job.bank_source)
    else:
        sources.extend(
            ReconciliationSourceFile.objects.filter(
                financial_account_id=job.financial_account_id,
                origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
            )
        )
    return sum(
        auto_confirm_exact(source=source, month=month, actor=job.requested_by) for source in sources
    )


def auto_confirm_after_run(run_id: str) -> int:
    """When a statement finishes processing after its Razão already arrived (D-388)."""

    from apps.hub.models import ReconciliationRun, ReconciliationSourceFile
    from apps.intelligence.models import NativeLedgerCollection

    run = ReconciliationRun.objects.select_related("source_file").filter(pk=run_id).first()
    source = run.source_file if run else None
    if (
        source is None
        or source.origin != ReconciliationSourceFile.Origin.BANK_STATEMENT
        or not source.financial_account_id
    ):
        return 0
    total = 0
    jobs = NativeLedgerCollection.objects.filter(
        financial_account_id=source.financial_account_id,
        state=NativeLedgerCollection.State.IMPORTED,
    ).select_related("requested_by")
    for job in jobs:
        try:
            month = date.fromisoformat(str(job.scope.get("period_start")))
        except (TypeError, ValueError):
            continue
        total += auto_confirm_exact(source=source, month=month, actor=job.requested_by)
    return total

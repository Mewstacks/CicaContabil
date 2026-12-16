"""Asynchronous, metered Integra Contador work."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import timedelta
from functools import partial
from typing import Any

from celery import shared_task
from celery.exceptions import SoftTimeLimitExceeded
from celery.signals import worker_ready
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import DatabaseError, transaction
from django.db.models import Q, QuerySet
from django.utils import timezone

from apps.common.cnpj import normalize_cnpj
from apps.hub.dte_payload import DtePayloadError, list_rows, source_date, subject, value
from apps.hub.models import (
    ClientCompany,
    DctfWebDocument,
    DteMessage,
    DteMessageObservation,
    DteMessageState,
    DteRun,
    DteRunItem,
    FiscalGuide,
    NfseSync,
    ParcelamentoOperation,
    ProductModule,
)
from apps.hub.nfse_adn import AdnClient, AdnError
from apps.hub.nfse_sync import certificate_ssl_context, process_sync_pages, refresh_nfse_facts
from apps.hub.reconciliation_recovery import (
    TASK_HARD_LIMIT_SECONDS,
    TASK_SOFT_LIMIT_SECONDS,
    RecoveryDeliveryError,
    recover_run,
    resume_active_runs,
    schedule_recovery,
)
from apps.hub.reconciliation_service import process_run
from apps.hub.recurrence import generate_due_assignments
from apps.hub.reform import refresh_reform_sources
from apps.hub.reporting_exports import process_export
from apps.integra.client import IntegraClient
from apps.integra.dctfweb import extract_pdf, monthly_request_data
from apps.integra.errors import IntegraError, IntegraServiceError
from apps.integra.parcelamento import (
    ParcelamentoPayloadError,
    detalhe,
    parcelas_disponiveis,
    pdf_das,
    pedidos,
)
from apps.integra.parties import author_cnpj_for
from apps.organizations.models import Organization
from apps.platform.billing import settle_usage
from apps.platform.models import OperationalRun, TokenUsageEvent
from apps.platform.operations import track_scheduled_operation
from apps.platform.token_billing import settle_tokens

logger = logging.getLogger(__name__)

NFSE_SYNC_PAGES_PER_SLICE = 1
NFSE_SYNC_QUEUE_DELAY_SECONDS = 30


@shared_task(name="hub.generate_recurring_activities")  # type: ignore[untyped-decorator]
def generate_recurring_activities() -> dict[str, int]:
    """Materialize expected work locally; never call providers or approve an operation."""
    return generate_due_assignments()


@shared_task(name="hub.notify_due_activities")  # type: ignore[untyped-decorator]
def notify_due_activities_task() -> dict[str, int]:
    """In-product notices for due today, due tomorrow and first day overdue (D-277)."""

    from apps.hub.notifications import notify_due_activities

    return notify_due_activities()


@shared_task(name="hub.notify_expiring_certificates")  # type: ignore[untyped-decorator]
def notify_expiring_certificates_task() -> int:
    from apps.hub.notifications import notify_expiring_certificates

    return notify_expiring_certificates()


@shared_task(name="hub.purge_read_notifications")  # type: ignore[untyped-decorator]
def purge_read_notifications_task() -> int:
    from apps.hub.notifications import purge_read_notifications

    return purge_read_notifications()


@shared_task(name="hub.purge_expired_month_close_sources")  # type: ignore[untyped-decorator]
def purge_expired_month_close_sources_task() -> int:
    """D-445 item 4: apaga o conteúdo das fontes do fechamento depois do prazo de guarda."""
    from apps.hub.month_close import purge_expired_sources

    return purge_expired_sources()


@shared_task(name="hub.dominio_statement_cycle")  # type: ignore[untyped-decorator]
def dominio_statement_cycle_task() -> int:
    """D-448: uma mensagem por conta vinculada pelo extrato do Domínio."""
    from apps.hub.dominio_statement_cycle import cycle_accounts
    from apps.hub.manual_statement_cycle import manual_accounts
    from apps.hub.month_positions_cycle import position_companies
    from apps.hub.plan_ledger_link import link_accounts

    accounts = [str(account.pk) for account in cycle_accounts()]
    for account_id in accounts:
        dominio_statement_cycle_account_task.delay(account_id)
    link_accounts()  # D-513: Caixa e Aplicação entram na busca do Razão
    manual = [str(account.pk) for account in manual_accounts()]  # D-456: extrato enviado à mão
    for account_id in manual:
        manual_statement_ledger_account_task.delay(account_id)
    for company in position_companies():  # D-530: posição de títulos, baixas e notas do mês
        month_positions_company_task.delay(str(company.pk))
    return len(accounts) + len(manual)


@shared_task(name="hub.month_positions_company")  # type: ignore[untyped-decorator]
def month_positions_company_task(company_id: str) -> dict[str, Any]:
    """D-530: posição de títulos do Domínio pedida sozinha para os meses encerrados."""
    from apps.hub.month_positions_cycle import run_company_safely

    return run_company_safely(company_id)


@shared_task(name="hub.dominio_statement_cycle_account")  # type: ignore[untyped-decorator]
def dominio_statement_cycle_account_task(account_id: str) -> dict[str, Any]:
    from apps.hub.dominio_statement_cycle import run_account_cycle_safely

    return run_account_cycle_safely(account_id)


@shared_task(name="hub.manual_statement_ledger_account")  # type: ignore[untyped-decorator]
def manual_statement_ledger_account_task(account_id: str) -> dict[str, Any]:
    """D-456: Razão relido sozinho na conta com extrato enviado à mão (OFX ou PDF)."""
    from apps.hub.manual_statement_cycle import run_manual_account_safely

    return run_manual_account_safely(account_id)


@shared_task(name="hub.dominio_statement_discovery")  # type: ignore[untyped-decorator]
def dominio_statement_discovery_task() -> list[dict[str, Any]]:
    """D-453: empresas novas com extrato importado no Domínio entram no ciclo."""
    from apps.hub.dominio_statement_discovery import run_all

    return run_all()


@shared_task(name="hub.refresh_demo_operations")  # type: ignore[untyped-decorator]
def refresh_demo_operations() -> dict[str, int]:
    """Roll the synthetic demonstration window so its dates stay coherent every day."""

    from apps.hub.demo_scenario import populate_operations, refresh_demo_guides

    counts = {"offices": 0, "created": 0, "guides_retired": 0}
    for office in Organization.objects.filter(is_demo=True, is_active=True):
        if not ClientCompany.objects.filter(organization=office, active=True).exists():
            continue
        counts["offices"] += 1
        counts["created"] += populate_operations(office)["created"]
        counts["guides_retired"] += refresh_demo_guides(office)
    return counts


def _eligible_nfse_syncs() -> QuerySet[NfseSync]:
    return NfseSync.objects.filter(
        enabled=True,
        organization__is_active=True,
        organization__is_demo=False,
        company__active=True,
        certificate__isnull=False,
        certificate__revoked_at__isnull=True,
        certificate__valid_until__gt=timezone.now(),
    )


@shared_task(name="hub.refresh_nfse_facts")  # type: ignore[untyped-decorator]
def refresh_nfse_facts_task(limit: int = 3000) -> dict[str, int]:
    """Fill the fiscal facts of stored NFS-e in bounded batches until none is left behind."""

    return refresh_nfse_facts(limit=limit)


@shared_task(name="hub.dispatch_active_nfse_syncs")  # type: ignore[untyped-decorator]
def dispatch_active_nfse_syncs() -> int:
    """Queue only company feeds explicitly activated by an office administrator."""

    if not settings.NFSE_ADN_SYNC_ENABLED:
        return 0
    now = timezone.now()
    # D-319: the recovery sweeps below say "a coleta foi retomada" in the row they touch.
    # An inactive company is never dispatched, so saying that about it would describe work
    # that cannot happen. Both sweeps keep to the portfolio the office still serves; a
    # company that comes back active is swept normally on the next run.
    NfseSync.objects.filter(
        enabled=True,
        company__active=True,
        status=NfseSync.Status.RUNNING,
    ).filter(Q(lease_until__isnull=True) | Q(lease_until__lt=now)).update(
        status=NfseSync.Status.RETRY,
        lease_token=None,
        lease_until=None,
        next_run_at=now,
        last_error_code="stale_lease",
        last_error_message="A coleta foi retomada automaticamente após uma interrupção.",
        last_error_at=now,
    )
    NfseSync.objects.filter(
        enabled=True,
        company__active=True,
        status=NfseSync.Status.QUEUED,
        updated_at__lt=now - timedelta(minutes=5),
    ).update(
        status=NfseSync.Status.RETRY,
        next_run_at=now,
        last_error_code="stale_queue",
        last_error_message="A empresa voltou para a fila após uma interrupção.",
        last_error_at=now,
        updated_at=now,
    )
    if (
        _eligible_nfse_syncs()
        .filter(status__in=[NfseSync.Status.QUEUED, NfseSync.Status.RUNNING])
        .exists()
    ):
        return 0
    sync_id = (
        _eligible_nfse_syncs()
        .filter(status__in=[NfseSync.Status.IDLE, NfseSync.Status.RETRY])
        .filter(Q(next_run_at__isnull=True) | Q(next_run_at__lte=now))
        .filter(Q(lease_until__isnull=True) | Q(lease_until__lt=now))
        .order_by("next_run_at", "last_success_at", "pk")
        .values_list("pk", flat=True)
        .first()
    )
    if sync_id is None:
        return 0
    reserved = NfseSync.objects.filter(
        pk=sync_id,
        status__in=[NfseSync.Status.IDLE, NfseSync.Status.RETRY],
    ).update(status=NfseSync.Status.QUEUED, updated_at=now)
    if not reserved:
        return 0
    try:
        poll_nfse_sync.delay(str(sync_id))
    except Exception:
        logger.exception("Could not enqueue NFS-e sync %s", sync_id)
        NfseSync.objects.filter(pk=sync_id, status=NfseSync.Status.QUEUED).update(
            status=NfseSync.Status.RETRY,
            next_run_at=now + timedelta(minutes=1),
            last_error_code="queue_delivery",
            last_error_message="A fila ficou indisponível; uma nova tentativa foi agendada.",
            last_error_at=now,
            updated_at=now,
        )
        return 0
    return 1


@shared_task(name="hub.poll_nfse_sync", rate_limit="6/m")  # type: ignore[untyped-decorator]
def poll_nfse_sync(sync_id: str) -> dict[str, int | str]:
    if not settings.NFSE_ADN_SYNC_ENABLED:
        return {"state": "disabled"}
    try:
        parsed_id = uuid.UUID(sync_id)
    except (ValueError, AttributeError):
        return {"state": "invalid_id"}
    now = timezone.now()
    token = uuid.uuid4()
    continue_same_company = False
    lease_seconds = max(600, int(settings.CELERY_TASK_TIME_LIMIT) + 60)
    acquired = (
        _eligible_nfse_syncs()
        .filter(pk=parsed_id)
        .filter(status__in=[NfseSync.Status.IDLE, NfseSync.Status.RETRY, NfseSync.Status.QUEUED])
        .filter(Q(next_run_at__isnull=True) | Q(next_run_at__lte=now))
        .filter(Q(lease_until__isnull=True) | Q(lease_until__lt=now))
        .update(
            lease_token=token,
            lease_until=now + timedelta(seconds=lease_seconds),
            status=NfseSync.Status.RUNNING,
            last_run_at=now,
        )
    )
    if not acquired:
        return {"state": "inactive_or_busy"}
    try:
        sync = NfseSync.objects.select_related("company", "certificate", "organization").get(
            pk=parsed_id
        )
        if sync.certificate is None:
            raise ValidationError("A sincronização não possui certificado A1.")
        context = certificate_ssl_context(sync.certificate)
        client = AdnClient(environment=settings.NFSE_ADN_ENVIRONMENT, ssl_context=context)
        # Keep provider downloads moving without turning an ADN backlog into a
        # sustained PostgreSQL write burst. A page is at most 50 documents;
        # the durable NSU checkpoint makes every slice resumable.
        result = process_sync_pages(
            sync=sync,
            client=client,
            max_pages=NFSE_SYNC_PAGES_PER_SLICE,
        )
        continue_same_company = bool(
            NfseSync.objects.filter(
                pk=parsed_id,
                enabled=True,
                status=NfseSync.Status.IDLE,
                next_run_at__lte=timezone.now(),
            ).update(status=NfseSync.Status.QUEUED, updated_at=timezone.now())
        )
        if continue_same_company:
            try:
                poll_nfse_sync.apply_async(args=[sync_id], countdown=NFSE_SYNC_QUEUE_DELAY_SECONDS)
            except Exception:
                logger.exception("Could not continue NFS-e sync %s", sync_id)
                continue_same_company = False
                NfseSync.objects.filter(pk=parsed_id, status=NfseSync.Status.QUEUED).update(
                    status=NfseSync.Status.RETRY,
                    next_run_at=timezone.now() + timedelta(minutes=1),
                    last_error_code="queue_delivery",
                    last_error_message=(
                        "A fila ficou indisponível; a mesma empresa será retomada."
                    ),
                    last_error_at=timezone.now(),
                    updated_at=timezone.now(),
                )
        return result
    except (AdnError, ValidationError, ValueError) as exc:
        transient = isinstance(exc, AdnError) and exc.transient
        current = NfseSync.objects.filter(pk=parsed_id).first()
        failure_count = min((current.failure_count if current else 0) + 1, 15)
        delay_minutes = min(15 * (2 ** (failure_count - 1)), 360)
        NfseSync.objects.filter(pk=parsed_id).update(
            status=NfseSync.Status.RETRY if transient else NfseSync.Status.ERROR,
            last_error_code=getattr(exc, "code", "configuration")[:80],
            last_error_message=str(exc)[:500],
            last_error_at=timezone.now(),
            failure_count=failure_count,
            next_run_at=(timezone.now() + timedelta(minutes=delay_minutes)) if transient else None,
        )
        return {"state": "retry" if transient else "error"}
    except Exception:
        NfseSync.objects.filter(pk=parsed_id).update(
            status=NfseSync.Status.ERROR,
            last_error_code="unexpected",
            last_error_message="Falha inesperada na coleta ADN. Solicite suporte.",
            last_error_at=timezone.now(),
            next_run_at=None,
        )
        return {"state": "error"}
    finally:
        NfseSync.objects.filter(pk=parsed_id, lease_token=token).update(
            lease_token=None, lease_until=None
        )
        if settings.NFSE_ADN_SYNC_ENABLED and not continue_same_company:
            dispatch_active_nfse_syncs.apply_async(countdown=NFSE_SYNC_QUEUE_DELAY_SECONDS)


@shared_task(name="hub.refresh_reform_sources")  # type: ignore[untyped-decorator]
@track_scheduled_operation(OperationalRun.Task.REFRESH_REFORM)
def refresh_reform_sources_task() -> dict[str, int]:
    """Collect official Radar updates; each source failure remains isolated."""

    created, updated, failed = refresh_reform_sources()
    return {"created": created, "updated": updated, "failed": failed}


@shared_task(  # type: ignore[untyped-decorator]
    bind=True,
    name="hub.process_reconciliation_run",
    time_limit=TASK_HARD_LIMIT_SECONDS,
    soft_time_limit=TASK_SOFT_LIMIT_SECONDS,
    autoretry_for=(RecoveryDeliveryError, DatabaseError, SoftTimeLimitExceeded),
    retry_kwargs={"max_retries": 12, "countdown": 30},
)
def process_reconciliation_run(self: Any, run_id: str) -> dict[str, int | str]:
    """Process one durable reconciliation run. Re-delivery is safe by source keys."""
    # Synchronous/eager test and management calls have no future broker consumer.
    arm = None if self.request.is_eager else partial(schedule_recovery, run_id)
    result = process_run(run_id, on_acquired=arm)
    if result["state"] == "not_ready" and arm is not None:
        recover_run(run_id)
    elif result["state"] in {"review", "completed", "completed_alerts"}:
        from apps.hub.auto_confirm import auto_confirm_after_run

        auto_confirm_after_run(run_id)
        from apps.hub.month_positions_cycle import request_after_run

        request_after_run(run_id)  # D-530
    return result


@shared_task(  # type: ignore[untyped-decorator]
    name="hub.recover_reconciliation_run",
    autoretry_for=(RecoveryDeliveryError, DatabaseError),
    retry_kwargs={"max_retries": 12, "countdown": 30},
)
def recover_reconciliation_run(run_id: str, token: str) -> str:
    """One watchdog for active work; an old token cannot reopen a newer attempt."""
    return recover_run(run_id, token)


@shared_task(  # type: ignore[untyped-decorator]
    name="hub.resume_active_reconciliation_runs",
    autoretry_for=(RecoveryDeliveryError, DatabaseError),
    retry_kwargs={"max_retries": 12, "countdown": 30},
)
def resume_active_reconciliation_runs() -> dict[str, int]:
    return resume_active_runs()


@worker_ready.connect(weak=False)
def resume_reconciliation_after_worker_start(**_kwargs: Any) -> None:
    """Rebuild active watchdogs lost with a worker/broker, once the consumer is ready."""
    try:
        resume_active_reconciliation_runs.delay()
    except Exception as exc:
        # A broker outage remains an operational dependency. The unchanged
        # periodic sweep is the fallback; never advertise an RPO from this hook.
        logger.warning(
            "Reconciliation startup recovery unavailable",
            extra={"failure_type": type(exc).__name__},
        )


@shared_task(name="hub.dispatch_waiting_reconciliation_runs")  # type: ignore[untyped-decorator]
def dispatch_waiting_reconciliation_runs() -> int:
    """Recover database-backed work that was committed before a broker delivery failed."""

    from apps.hub.models import ReconciliationRun

    run_ids = list(
        ReconciliationRun.objects.filter(state=ReconciliationRun.State.WAITING)
        .order_by("created_at")
        .values_list("id", flat=True)[:100]
    )
    for run_id in run_ids:
        process_reconciliation_run.delay(str(run_id))
    return len(run_ids)


@shared_task(name="hub.process_financial_report_export")  # type: ignore[untyped-decorator]
def process_financial_report_export(export_id: str) -> str:
    """Render one immutable report request; lease ownership makes redelivery safe."""

    return process_export(export_id)


@shared_task(name="hub.dispatch_waiting_financial_report_exports")  # type: ignore[untyped-decorator]
def dispatch_waiting_financial_report_exports() -> int:
    """Recover committed requests when broker delivery happened after the DB transaction."""

    from apps.hub.models import FinancialReportExport

    export_ids = list(
        FinancialReportExport.objects.filter(state=FinancialReportExport.State.WAITING)
        .order_by("created_at")
        .values_list("id", flat=True)[:100]
    )
    for export_id in export_ids:
        process_financial_report_export.delay(str(export_id))
    return len(export_ids)


@shared_task(name="hub.recover_financial_report_exports")  # type: ignore[untyped-decorator]
def recover_financial_report_exports() -> int:
    """Return abandoned renderer leases to the durable waiting queue."""

    from apps.hub.models import FinancialReportExport

    now = timezone.now()
    with transaction.atomic():
        export_ids = list(
            FinancialReportExport.objects.filter(
                state=FinancialReportExport.State.RENDERING, lease_until__lt=now
            ).values_list("id", flat=True)
        )
        FinancialReportExport.objects.filter(id__in=export_ids).update(
            state=FinancialReportExport.State.WAITING,
            lease_token=None,
            lease_until=None,
        )
        for export_id in export_ids:
            transaction.on_commit(partial(process_financial_report_export.delay, str(export_id)))
    return len(export_ids)


@shared_task(name="hub.recover_reconciliation_runs")  # type: ignore[untyped-decorator]
def recover_reconciliation_runs() -> int:
    """Requeue expired work after a worker restart without mutating completed work."""
    now = timezone.now()
    from apps.hub.models import ReconciliationRun

    expired = list(
        ReconciliationRun.objects.filter(
            state=ReconciliationRun.State.PROCESSING, lease_until__lt=now
        ).values_list("id", "lease_token")
    )
    return sum(
        recover_run(str(run_id), str(token) if token is not None else None) == "recovered"
        for run_id, token in expired
    )


def _value(row: dict[str, Any], *keys: str) -> str:
    return value(row, *keys)


@transaction.atomic
def _save_messages(*, item: DteRunItem, payload: dict[str, Any]) -> int:
    from apps.hub.dte_activities import sync_dte_activity

    saved = 0
    rows, _more_available = list_rows(payload)
    for row in rows:
        source_id = _value(row, "isn", "id", "identificador", "numero")
        if not source_id:
            continue
        sent_at = source_date(_value(row, "dataEnvio", "data", "sentAt"), _value(row, "horaEnvio"))
        read_at = source_date(_value(row, "dataLeitura", "readAt"), _value(row, "horaLeitura"))
        science_at = source_date(_value(row, "dataCiencia"))
        message, _created = DteMessage.objects.get_or_create(
            organization=item.organization,
            company=item.company,
            source_isn=source_id[:120],
            defaults={
                "subject": subject(row)[:500],
                "sender": _value(row, "descricaoOrigem", "remetente", "sender")[:240],
                "sent_at": sent_at,
                "read_at": read_at,
                "source_science_at": science_at,
                "raw_payload": json.dumps(row, ensure_ascii=False, sort_keys=True),
            },
        )
        observation, observation_created = DteMessageObservation.objects.get_or_create(
            organization=item.organization,
            run_item=item,
            message=message,
            defaults={
                "read_at": read_at,
                "science_at": science_at,
                "raw_payload": json.dumps(row, ensure_ascii=False, sort_keys=True),
            },
        )
        state, state_created = DteMessageState.objects.get_or_create(
            organization=item.organization,
            message=message,
            defaults={
                "read_at": read_at,
                "science_at": science_at,
                "last_observation": observation,
                "last_seen_at": observation.observed_at,
            },
        )
        if observation_created and not state_created:
            state.read_at = read_at or state.read_at
            state.science_at = science_at or state.science_at
            state.last_observation = observation
            state.last_seen_at = observation.observed_at
            state.save(update_fields=["read_at", "science_at", "last_observation", "last_seen_at"])
        sync_dte_activity(message.pk)
        saved += 1
    return saved


@shared_task(name="hub.dispatch_dte_run")  # type: ignore[untyped-decorator]
def dispatch_dte_run(run_id: str) -> None:
    """Run one approved Caixa Postal batch against the centrally contracted API."""

    from apps.hub.integra_access import can_execute_company_operation

    with transaction.atomic():
        run = DteRun.objects.select_for_update().filter(id=run_id).first()
        if run is None or run.status != DteRun.Status.QUEUED:
            return
        if run.organization.is_demo:
            _complete_demo_dte_run(run)
            return
        run.status = DteRun.Status.RUNNING
        run.started_at = timezone.now()
        run.save(update_fields=["status", "started_at", "updated_at"])

    try:
        client: IntegraClient | None = IntegraClient()
    except IntegraError:
        client = None
    completed = 0
    failed = 0
    total_messages = 0
    for item in DteRunItem.objects.select_related(
        "company", "token_usage_event", "usage_event"
    ).filter(run=run, status=DteRunItem.Status.PENDING):
        usage = item.token_usage_event or item.usage_event
        if usage is None:
            from apps.platform.models import UsageEvent

            usage = UsageEvent.objects.filter(
                idempotency_key=f"dte-run-item:{item.id}:caixapostal"
            ).first()
        if usage is None:
            failed += 1
            continue
        if not can_execute_company_operation(
            organization_id=run.organization_id,
            company_id=item.company_id,
            actor_id=run.requested_by_id,
            module_code=ProductModule.Code.INTEGRA,
        ):
            _settle_provider_usage(event=usage, provider_http_status=403, billable=False)
            item.status = DteRunItem.Status.FAILED
            item.error_code = "authorization_revoked"
            item.error_message = (
                "A autorização atual não permite consultar esta empresa pela Integra."
            )
            item.completed_at = timezone.now()
            item.save(
                update_fields=[
                    "status",
                    "error_code",
                    "error_message",
                    "completed_at",
                    "updated_at",
                ]
            )
            failed += 1
            continue
        if client is None:
            _settle_provider_usage(event=usage, provider_http_status=503, billable=False)
            item.status = DteRunItem.Status.FAILED
            item.error_code = "configuration"
            item.error_message = "A central Integra Contador não está configurada."
            item.completed_at = timezone.now()
            item.save(
                update_fields=[
                    "status",
                    "error_code",
                    "error_message",
                    "completed_at",
                    "updated_at",
                ]
            )
            failed += 1
            continue
        try:
            cnpj = normalize_cnpj(item.company.cnpj_masked)
        except ValidationError:
            _settle_provider_usage(event=usage, provider_http_status=400, billable=False)
            item.status = DteRunItem.Status.FAILED
            item.error_code = "invalid_cnpj"
            item.error_message = "A empresa precisa de um CNPJ válido para a consulta."
            item.completed_at = timezone.now()
            item.save(
                update_fields=[
                    "status",
                    "error_code",
                    "error_message",
                    "completed_at",
                    "updated_at",
                ]
            )
            failed += 1
            continue
        try:
            page_data = {"statusLeitura": "0", "indicadorPagina": "0"}
            if item.requested_page_pointer:
                page_data = {
                    "statusLeitura": "0",
                    "indicadorPagina": "1",
                    "ponteiroPagina": item.requested_page_pointer,
                }
            payload = client.call(
                "caixapostal.mensagens",
                contribuinte=cnpj,
                autor_pedido=author_cnpj_for(item.organization),
                dados=page_data,
            )
        except IntegraServiceError as exc:
            _settle_provider_usage(
                event=usage,
                provider_http_status=exc.status,
                billable=False,
            )
            item.status = DteRunItem.Status.FAILED
            item.error_code = exc.code[:80]
            item.error_message = str(exc)[:240]
            item.completed_at = timezone.now()
            item.save(
                update_fields=[
                    "status",
                    "error_code",
                    "error_message",
                    "completed_at",
                    "updated_at",
                ]
            )
            failed += 1
            continue
        except IntegraError as exc:
            _settle_provider_usage(event=usage, provider_http_status=503, billable=False)
            item.status = DteRunItem.Status.FAILED
            item.error_code = "transport"
            item.error_message = str(exc)[:240]
            item.completed_at = timezone.now()
            item.save(
                update_fields=[
                    "status",
                    "error_code",
                    "error_message",
                    "completed_at",
                    "updated_at",
                ]
            )
            failed += 1
            continue
        _settle_provider_usage(
            event=usage,
            provider_http_status=int(payload.get("status", 200)),
            provider_request_id=_value(payload, "idRequisicao", "requestId"),
            billable=True,
        )
        try:
            from apps.hub.dte_payload import list_page

            _rows, more_available, next_pointer = list_page(payload)
            if next_pointer and next_pointer == item.requested_page_pointer:
                raise DtePayloadError("O Serpro repetiu o ponteiro da página atual.")
            found = _save_messages(item=item, payload=payload)
        except DtePayloadError as exc:
            item.status = DteRunItem.Status.FAILED
            item.error_code = "provider_payload"
            item.error_message = str(exc)[:240]
            item.completed_at = timezone.now()
            item.save(
                update_fields=[
                    "status",
                    "error_code",
                    "error_message",
                    "completed_at",
                    "updated_at",
                ]
            )
            failed += 1
            continue
        item.status = DteRunItem.Status.COMPLETED
        item.messages_found = found
        item.more_available = more_available
        item.next_page_pointer = next_pointer
        item.service_response_id = _value(payload, "idRequisicao", "requestId")[:120]
        item.completed_at = timezone.now()
        item.save(
            update_fields=[
                "status",
                "messages_found",
                "more_available",
                "next_page_pointer",
                "service_response_id",
                "completed_at",
                "updated_at",
            ]
        )
        completed += 1
        total_messages += found

    with transaction.atomic():
        run = DteRun.objects.select_for_update().get(id=run_id)
        run.completed_companies = completed
        run.messages_found = total_messages
        run.completed_at = timezone.now()
        if failed and completed:
            run.status = DteRun.Status.PARTIAL
        elif failed:
            run.status = DteRun.Status.FAILED
        else:
            run.status = DteRun.Status.COMPLETED
        run.save(
            update_fields=[
                "status",
                "completed_companies",
                "messages_found",
                "completed_at",
                "updated_at",
            ]
        )


def _complete_demo_dte_run(run: DteRun) -> None:
    """Complete a fabricated office's list locally without Serpro or billable usage."""

    now = timezone.now()
    completed = 0
    messages_found = 0
    for item in DteRunItem.objects.filter(run=run, status=DteRunItem.Status.PENDING):
        usage = item.token_usage_event or item.usage_event
        if usage is not None:
            _settle_provider_usage(event=usage, provider_http_status=200, billable=False)
        found = DteMessage.objects.filter(
            organization=run.organization, company_id=item.company_id
        ).count()
        item.status = DteRunItem.Status.COMPLETED
        item.messages_found = found
        item.more_available = False
        item.next_page_pointer = ""
        item.service_response_id = f"DEMO-{str(item.id)[:12]}"
        item.completed_at = now
        item.save(
            update_fields=[
                "status",
                "messages_found",
                "more_available",
                "next_page_pointer",
                "service_response_id",
                "completed_at",
                "updated_at",
            ]
        )
        completed += 1
        messages_found += found
    run.status = DteRun.Status.COMPLETED
    run.started_at = now
    run.completed_at = now
    run.completed_companies = completed
    run.messages_found = messages_found
    run.save(
        update_fields=[
            "status",
            "started_at",
            "completed_at",
            "completed_companies",
            "messages_found",
            "updated_at",
        ]
    )


def _fail_fiscal_guide(
    *, guide: FiscalGuide, usage: Any, code: str, message: str, http_status: int
) -> None:
    from apps.hub.guide_history import save_guide_attempt

    _settle_provider_usage(event=usage, provider_http_status=http_status, billable=False)
    guide.status = FiscalGuide.Status.FAILED
    guide.error_code = code[:80]
    guide.error_message = message[:240]
    save_guide_attempt(guide, update_fields=["status", "error_code", "error_message", "updated_at"])


def _settle_provider_usage(
    *, event: Any, provider_http_status: int, provider_request_id: str = "", billable: bool
) -> None:
    """Settle new token events while preserving queued legacy consultations."""

    if isinstance(event, TokenUsageEvent):
        settle_tokens(
            event=event,
            provider_http_status=provider_http_status,
            provider_request_id=provider_request_id,
            billable=billable,
        )
    else:
        settle_usage(
            event=event,
            provider_http_status=provider_http_status,
            provider_request_id=provider_request_id,
            billable=billable,
        )


def _dispatch_dctfweb_document(document_id: str) -> None:
    """Collect one approved DCTFWeb PDF and keep uncertain calls reconcilable."""

    from apps.hub.integra_access import can_consult_dctfweb

    with transaction.atomic():
        document = (
            DctfWebDocument.objects.select_for_update(of=("self",))
            .select_related("company", "usage_event", "token_usage_event")
            .filter(id=document_id)
            .first()
        )
        if document is None or document.status != DctfWebDocument.Status.QUEUED:
            return
        document.status = DctfWebDocument.Status.FETCHING
        document.save(update_fields=["status", "updated_at"])

    if document.organization.is_demo:
        sample_pdf = b"%PDF-1.4\n%CICA demo DCTFWeb document\n%%EOF"
        import base64

        document.provider_request_id = f"DEMO-{str(document.id)[:12]}"
        document.provider_payload = json.dumps(
            {
                "simulated": True,
                "dados": json.dumps({"PDFByteArrayBase64": base64.b64encode(sample_pdf).decode()}),
            },
            ensure_ascii=False,
        )
        document.status = DctfWebDocument.Status.AVAILABLE
        document.completed_at = timezone.now()
        document.save(
            update_fields=[
                "status",
                "provider_request_id",
                "provider_payload",
                "completed_at",
                "updated_at",
            ]
        )
        return

    usage = document.token_usage_event or document.usage_event
    if usage is None:
        document.status = DctfWebDocument.Status.FAILED
        document.error_code = "usage_missing"
        document.error_message = "A reserva de consumo não foi encontrada."
        document.save(update_fields=["status", "error_code", "error_message", "updated_at"])
        return
    if not can_consult_dctfweb(
        organization_id=document.organization_id,
        company_id=document.company_id,
        actor_id=document.requested_by_id,
    ):
        _settle_provider_usage(event=usage, provider_http_status=403, billable=False)
        document.status = DctfWebDocument.Status.FAILED
        document.error_code = "authorization_revoked"
        document.error_message = (
            "Acesso do solicitante revogado ou ausente; nenhuma consulta enviada."
        )
        document.completed_at = timezone.now()
        document.save(
            update_fields=[
                "status",
                "error_code",
                "error_message",
                "completed_at",
                "updated_at",
            ]
        )
        return
    try:
        cnpj = normalize_cnpj(document.company.cnpj_masked)
        payload = IntegraClient().call(
            document.service_key,
            contribuinte=cnpj,
            autor_pedido=author_cnpj_for(document.organization),
            dados=monthly_request_data(document.competence),
        )
    except IntegraServiceError as exc:
        _settle_provider_usage(event=usage, provider_http_status=exc.status, billable=False)
        document.status = DctfWebDocument.Status.FAILED
        document.error_code = (exc.code or "service")[:80]
        document.error_message = str(exc)[:240]
        document.completed_at = timezone.now()
        document.save(
            update_fields=[
                "status",
                "error_code",
                "error_message",
                "completed_at",
                "updated_at",
            ]
        )
        return
    except (ValidationError, ValueError) as exc:
        _settle_provider_usage(event=usage, provider_http_status=400, billable=False)
        document.status = DctfWebDocument.Status.FAILED
        document.error_code = "invalid_request"
        document.error_message = str(exc)[:240]
        document.completed_at = timezone.now()
        document.save(
            update_fields=[
                "status",
                "error_code",
                "error_message",
                "completed_at",
                "updated_at",
            ]
        )
        return
    except IntegraError as exc:
        # A transport failure may happen after the gateway accepted the request.
        # Keep the reservation and require reconciliation instead of retrying and
        # risking a duplicate charge.
        document.status = DctfWebDocument.Status.UNKNOWN
        document.error_code = "uncertain_result"
        document.error_message = str(exc)[:240]
        document.save(update_fields=["status", "error_code", "error_message", "updated_at"])
        return

    try:
        extract_pdf(payload)
    except IntegraError as exc:
        _settle_provider_usage(
            event=usage,
            provider_http_status=int(payload.get("status", 200)),
            provider_request_id=_value(payload, "idRequisicao", "requestId"),
            billable=True,
        )
        document.status = DctfWebDocument.Status.FAILED
        document.error_code = "invalid_document"
        document.error_message = str(exc)[:240]
        document.provider_payload = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        document.completed_at = timezone.now()
        document.save()
        return

    request_id = _value(payload, "idRequisicao", "requestId")[:160]
    _settle_provider_usage(
        event=usage,
        provider_http_status=int(payload.get("status", 200)),
        provider_request_id=request_id,
        billable=True,
    )
    document.status = DctfWebDocument.Status.AVAILABLE
    document.provider_request_id = request_id
    document.provider_payload = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    document.completed_at = timezone.now()
    document.save(
        update_fields=[
            "status",
            "provider_request_id",
            "provider_payload",
            "completed_at",
            "updated_at",
        ]
    )


def _dispatch_parcelamento_operation(operation_id: str) -> None:
    """Execute one approved PARCSN request without unsafe automatic replay."""

    from apps.hub.integra_access import can_execute_company_operation

    with transaction.atomic():
        operation = (
            ParcelamentoOperation.objects.select_for_update(of=("self",))
            .select_related("company", "token_usage_event", "organization")
            .filter(id=operation_id)
            .first()
        )
        if operation is None or operation.status != ParcelamentoOperation.Status.QUEUED:
            return
        operation.status = ParcelamentoOperation.Status.FETCHING
        operation.save(update_fields=["status", "updated_at"])

    if operation.organization.is_demo:
        operation.status = ParcelamentoOperation.Status.EMPTY
        operation.provider_request_id = f"DEMO-{str(operation.id)[:12]}"
        operation.provider_payload = json.dumps({"simulated": True}, ensure_ascii=False)
        operation.completed_at = timezone.now()
        operation.save()
        return

    usage = operation.token_usage_event
    if usage is None:
        operation.status = ParcelamentoOperation.Status.FAILED
        operation.error_code = "usage_missing"
        operation.error_message = "A reserva de tokens não foi encontrada."
        operation.completed_at = timezone.now()
        operation.save()
        return

    if not can_execute_company_operation(
        organization_id=operation.organization_id,
        company_id=operation.company_id,
        actor_id=operation.requested_by_id,
        module_code=ProductModule.Code.INTEGRA,
    ):
        _settle_provider_usage(event=usage, provider_http_status=403, billable=False)
        operation.status = ParcelamentoOperation.Status.FAILED
        operation.error_code = "authorization_revoked"
        operation.error_message = "Acesso revogado ou ausente; nenhuma consulta enviada."
        operation.completed_at = timezone.now()
        operation.save(
            update_fields=[
                "status",
                "error_code",
                "error_message",
                "completed_at",
                "updated_at",
            ]
        )
        return
    if operation.kind == ParcelamentoOperation.Kind.DETAIL:
        dados: dict[str, Any] = {"numeroParcelamento": operation.agreement_number}
    elif operation.kind == ParcelamentoOperation.Kind.DAS:
        dados = {"parcelaParaEmitir": int(operation.competence)}
    else:
        dados = {}
    try:
        payload = IntegraClient().call(
            operation.service_key,
            contribuinte=normalize_cnpj(operation.company.cnpj_masked),
            autor_pedido=author_cnpj_for(operation.organization),
            dados=dados,
        )
    except IntegraServiceError as exc:
        _settle_provider_usage(event=usage, provider_http_status=exc.status, billable=False)
        operation.status = ParcelamentoOperation.Status.FAILED
        operation.error_code = (exc.code or "service")[:80]
        operation.error_message = str(exc)[:240]
        operation.completed_at = timezone.now()
        operation.save()
        return
    except ValidationError as exc:
        _settle_provider_usage(event=usage, provider_http_status=400, billable=False)
        operation.status = ParcelamentoOperation.Status.FAILED
        operation.error_code = "invalid_request"
        operation.error_message = str(exc)[:240]
        operation.completed_at = timezone.now()
        operation.save()
        return
    except IntegraError as exc:
        operation.status = ParcelamentoOperation.Status.UNKNOWN
        operation.error_code = "uncertain_result"
        operation.error_message = str(exc)[:240]
        operation.save(update_fields=["status", "error_code", "error_message", "updated_at"])
        return

    try:
        if operation.kind == ParcelamentoOperation.Kind.ORDERS:
            empty = not pedidos(payload)
        elif operation.kind == ParcelamentoOperation.Kind.DETAIL:
            detalhe(payload, numero_esperado=int(operation.agreement_number or 0))
            empty = False
        elif operation.kind == ParcelamentoOperation.Kind.INSTALLMENTS:
            empty = not parcelas_disponiveis(payload)
        else:
            pdf_das(payload)
            empty = False
    except ParcelamentoPayloadError as exc:
        request_id = _value(payload, "idRequisicao", "requestId")[:160]
        _settle_provider_usage(
            event=usage,
            provider_http_status=int(payload.get("status", 200)),
            provider_request_id=request_id,
            billable=True,
        )
        operation.status = ParcelamentoOperation.Status.FAILED
        operation.error_code = "invalid_provider_payload"
        operation.error_message = str(exc)[:240]
        operation.provider_request_id = request_id
        operation.provider_payload = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        operation.completed_at = timezone.now()
        operation.save()
        return

    request_id = _value(payload, "idRequisicao", "requestId")[:160]
    _settle_provider_usage(
        event=usage,
        provider_http_status=int(payload.get("status", 200)),
        provider_request_id=request_id,
        billable=True,
    )
    operation.status = (
        ParcelamentoOperation.Status.EMPTY if empty else ParcelamentoOperation.Status.AVAILABLE
    )
    operation.provider_request_id = request_id
    operation.provider_payload = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    operation.completed_at = timezone.now()
    operation.save()


def _dispatch_fiscal_guide(guide_id: str) -> None:
    """Issue one ready Domínio obligation with central Serpro credentials."""

    from apps.hub.guide_history import save_guide_attempt
    from apps.hub.integra_access import can_execute_company_operation
    from apps.platform.models import TokenUsageEvent, UsageEvent

    with transaction.atomic():
        guide = (
            FiscalGuide.objects.select_for_update()
            .select_related("company")
            .filter(id=guide_id)
            .first()
        )
        if guide is None or guide.status != FiscalGuide.Status.QUEUED:
            return
        if guide.organization.is_demo:
            token_usage = TokenUsageEvent.objects.filter(
                idempotency_key=f"fiscal-guide:{guide.id}:{guide.issue_attempt}"
            ).first()
            if token_usage is None:
                legacy_usage = UsageEvent.objects.filter(
                    idempotency_key=f"fiscal-guide:{guide.id}:{guide.issue_attempt}"
                ).first()
                if legacy_usage is not None:
                    _settle_provider_usage(
                        event=legacy_usage, provider_http_status=200, billable=False
                    )
            else:
                _settle_provider_usage(event=token_usage, provider_http_status=200, billable=False)
            guide.status = FiscalGuide.Status.ISSUED
            guide.provider_request_id = f"DEMO-{str(guide.id)[:12]}"
            guide.provider_payload = json.dumps(
                {"simulated": True, "source": "CICA demonstração fictícia"},
                ensure_ascii=False,
            )
            guide.issued_at = timezone.now()
            save_guide_attempt(
                guide,
                update_fields=[
                    "status",
                    "provider_request_id",
                    "provider_payload",
                    "issued_at",
                    "updated_at",
                ],
            )
            return
        guide.status = FiscalGuide.Status.ISSUING
        save_guide_attempt(guide, update_fields=["status", "updated_at"])
    token_usage = TokenUsageEvent.objects.filter(
        idempotency_key=f"fiscal-guide:{guide.id}:{guide.issue_attempt}"
    ).first()
    usage: TokenUsageEvent | UsageEvent | None = token_usage
    if token_usage is None:
        usage = UsageEvent.objects.filter(
            idempotency_key=f"fiscal-guide:{guide.id}:{guide.issue_attempt}"
        ).first()
    if usage is None:
        guide.status = FiscalGuide.Status.FAILED
        guide.error_code = "usage_missing"
        guide.error_message = "A reserva de consumo não foi encontrada."
        save_guide_attempt(
            guide, update_fields=["status", "error_code", "error_message", "updated_at"]
        )
        return
    if not can_execute_company_operation(
        organization_id=guide.organization_id,
        company_id=guide.company_id,
        actor_id=guide.issue_requested_by_id,
        module_code=ProductModule.Code.GUIDES,
    ):
        _fail_fiscal_guide(
            guide=guide,
            usage=usage,
            code="authorization_revoked",
            message="Acesso revogado ou ausente; nenhuma emissão enviada.",
            http_status=403,
        )
        return
    try:
        cnpj = normalize_cnpj(guide.company.cnpj_masked)
    except ValidationError:
        _fail_fiscal_guide(
            guide=guide,
            usage=usage,
            code="invalid_cnpj",
            message="A empresa precisa de um CNPJ válido para emitir a guia.",
            http_status=400,
        )
        return
    payload = None
    try:
        client = IntegraClient()
        payload = client.call(
            guide.integra_service_key,
            contribuinte=cnpj,
            autor_pedido=author_cnpj_for(guide.organization),
            dados=monthly_request_data(guide.competence),
        )
        extract_pdf(payload)
    except IntegraServiceError as exc:
        _fail_fiscal_guide(
            guide=guide,
            usage=usage,
            code=exc.code or "service",
            message=str(exc),
            http_status=exc.status,
        )
        return
    except IntegraError as exc:
        guide.status = FiscalGuide.Status.UNKNOWN
        guide.error_code = "uncertain_result"
        guide.error_message = str(exc)[:240]
        if payload is not None:
            guide.provider_request_id = _value(payload, "idRequisicao", "requestId")[:160]
            guide.provider_payload = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        save_guide_attempt(
            guide,
            update_fields=[
                "status",
                "error_code",
                "error_message",
                "provider_request_id",
                "provider_payload",
                "updated_at",
            ],
        )
        return
    _settle_provider_usage(
        event=usage,
        provider_http_status=int(payload.get("status", 200)),
        provider_request_id=_value(payload, "idRequisicao", "requestId"),
        billable=True,
    )
    guide.status = FiscalGuide.Status.ISSUED
    guide.provider_request_id = _value(payload, "idRequisicao", "requestId")[:160]
    guide.provider_payload = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    guide.issued_at = timezone.now()
    save_guide_attempt(
        guide,
        update_fields=[
            "status",
            "provider_request_id",
            "provider_payload",
            "issued_at",
            "updated_at",
        ],
    )


def _sync_after_provider_work(kind: str, object_id: str) -> None:
    """A failed local projection must never cause a charged provider operation to repeat."""
    try:
        from apps.hub.module_activities import (
            sync_dctfweb_document_activity,
            sync_fiscal_guide_activity,
            sync_parcelamento_operation_activity,
        )

        sync = {
            "dctfweb": sync_dctfweb_document_activity,
            "parcelamento": sync_parcelamento_operation_activity,
            "guide": sync_fiscal_guide_activity,
        }[kind]
        sync(uuid.UUID(object_id))
    except Exception:
        logger.exception(
            "Could not project persisted %s result %s into activity centre", kind, object_id
        )


@shared_task(name="hub.dispatch_dctfweb_document")  # type: ignore[untyped-decorator]
def dispatch_dctfweb_document(document_id: str) -> None:
    try:
        _dispatch_dctfweb_document(document_id)
    finally:
        _sync_after_provider_work("dctfweb", document_id)


@shared_task(name="hub.dispatch_parcelamento_operation")  # type: ignore[untyped-decorator]
def dispatch_parcelamento_operation(operation_id: str) -> None:
    try:
        _dispatch_parcelamento_operation(operation_id)
    finally:
        _sync_after_provider_work("parcelamento", operation_id)


@shared_task(name="hub.dispatch_fiscal_guide")  # type: ignore[untyped-decorator]
def dispatch_fiscal_guide(guide_id: str) -> None:
    try:
        _dispatch_fiscal_guide(guide_id)
    finally:
        _sync_after_provider_work("guide", guide_id)


@shared_task(name="hub.interpret_company_titles")  # type: ignore[untyped-decorator]
def interpret_company_titles(company_id: str) -> list[dict[str, object]]:
    """D-394: automatic title interpretation for a direct-use office (no-op elsewhere)."""
    from apps.hub.models import ClientCompany
    from apps.hub.title_auto import interpret_company

    company = ClientCompany.objects.select_related("organization").filter(pk=company_id).first()
    return interpret_company(company) if company else []


@shared_task(name="hub.refresh_account_automation", bind=True)  # type: ignore[untyped-decorator]
def refresh_account_automation(self: Any, account_id: str) -> str:
    """D-392/D-393/D-395 after confirmations or a Razão arrival, outside the web request (D-397).

    One run per bank account at a time: a concurrent trigger waits and runs afterwards, so the AI
    is never asked twice for the same pattern and the person's click never waits for the provider.
    """
    from django.core.cache import cache

    from apps.hub.depara_ledger import refresh_now

    lock = f"hub:account-automation:{account_id}"
    if not cache.add(lock, "1", timeout=900):
        raise self.retry(countdown=60, max_retries=30)
    try:
        refresh_now(account_id)
    finally:
        cache.delete(lock)
    return "ok"

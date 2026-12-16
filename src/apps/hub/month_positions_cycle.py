"""D-530: posição de títulos, baixas e notas do mês buscadas sozinhas no Domínio.

Quando entra extrato de um mês já encerrado, e a cada passagem do ciclo (D-448), pede ao agente só o
que falta ou envelheceu: no máximo uma vez a cada 20 horas enquanto o mês está na janela ou tem item
em aberto; fora disso, uma vez depois que o mês termina. Só leitura; nada é escrito no Domínio.
"""

from __future__ import annotations

import logging
from datetime import date, datetime, time
from typing import Any

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from apps.hub.dominio_statement_cycle import (
    FIRST_MONTH,
    STATEMENT_REFRESH,
    open_item_months,
    window_months,
)
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    NormalizedMovement,
    ReconciliationLedgerMapping,
    ReconciliationSourceFile,
)

logger = logging.getLogger(__name__)


def _movements() -> Any:
    return (
        NormalizedMovement.objects.filter(
            source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
            occurred_on__gte=FIRST_MONTH,
        )
        .exclude(amount_cents=0)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
    )


def position_companies() -> list[ClientCompany]:
    """Empresas ativas em uso direto, com código no Domínio e extrato na CICA."""
    from apps.hub.direct_use import direct_use_enabled

    companies = (
        ClientCompany.objects.filter(
            active=True, pk__in=_movements().values("source_file__company_id")
        )
        .exclude(dominio_code="")
        .select_related("organization")
        .order_by("dominio_code")
    )
    return [company for company in companies if direct_use_enabled(company.organization)]


def closed_months(company: ClientCompany, today: date) -> list[date]:
    """Competências com extrato que já terminaram."""
    months = _movements().filter(source_file__company=company).dates("occurred_on", "month")
    return sorted(month for month in months if month < date(today.year, today.month, 1))


def _requester(company: ClientCompany, month: date) -> Any:
    """Quem enviou um extrato do mês; sem ele, quem revisou um vínculo de conta da empresa."""
    from apps.hub.dominio_source_requests import _next_month, requester_allowed

    people = [
        source.uploaded_by
        for source in ReconciliationSourceFile.objects.filter(
            company=company,
            uploaded_by__isnull=False,
            pk__in=_movements()
            .filter(occurred_on__gte=month, occurred_on__lt=_next_month(month))
            .values("source_file_id"),
        )
        .select_related("uploaded_by")
        .order_by("-created_at")
    ]
    people += [
        mapping.reviewed_by
        for mapping in ReconciliationLedgerMapping.objects.filter(
            financial_account__company=company, reviewed_by__isnull=False
        )
        .select_related("reviewed_by")
        .order_by("-reviewed_at")
    ]
    seen = set()
    for person in people:
        if person.pk not in seen and requester_allowed(company, person):
            return person
        seen.add(person.pk)
    return None


def due_sources(
    company: ClientCompany, month: date, now: datetime, *, refresh: bool
) -> set[tuple[str, date]]:
    """As leituras do mês a pedir agora: as que faltam, as antigas e as que não deram certo."""
    from apps.hub.dominio_source_requests import Kind, State, _next_month, planned_jobs
    from apps.intelligence.models import DominioSourceCollection

    recent = now - STATEMENT_REFRESH
    due = set()
    for kind, reference, _scope_month in planned_jobs(month):
        if kind == Kind.STATEMENT:
            continue
        latest = (
            DominioSourceCollection.objects.filter(
                organization=company.organization,
                company=company,
                kind=kind,
                reference_month=reference,
            )
            .order_by("-created_at")
            .first()
        )
        if latest is not None:
            if latest.state == State.QUEUED:
                continue
            if latest.state != State.CAPTURED:
                if latest.created_at > recent:
                    continue  # não deu certo há pouco: tenta de novo depois de 20 horas
            else:
                # a leitura feita antes de o período acabar não serve como a do fim do mês
                ended = reference if kind == Kind.TITLE_POSITION else _next_month(reference)
                valid_from = timezone.make_aware(datetime.combine(ended, time.min))
                if refresh:
                    valid_from = max(valid_from, recent)
                if (latest.completed_at or latest.created_at) > valid_from:
                    continue
        due.add((str(kind), reference))
    return due


def _promote(company: ClientCompany, month: date) -> None:
    from apps.hub.dominio_source_requests import Kind, State, planned_jobs
    from apps.intelligence.models import DominioSourceCollection

    for kind, reference, _scope_month in planned_jobs(month):
        if kind != Kind.STATEMENT:
            DominioSourceCollection.objects.filter(
                organization=company.organization,
                company=company,
                kind=kind,
                reference_month=reference,
                state=State.QUEUED,
                background=True,
            ).update(background=False)


def run_company(
    company: ClientCompany, *, now: datetime | None = None, months: list[date] | None = None
) -> dict[str, str]:
    """Uma passagem na empresa; devolve o que foi feito em cada competência.

    Com `months`, o extrato acabou de entrar e há alguém esperando: o pedido vai na frente dos da
    passagem automática, e o que já estava na fila de fundo é promovido (D-531)."""
    from apps.hub.dominio_source_requests import SourceRequestError, request_month_sources

    now = now or timezone.now()
    today = timezone.localdate(now)
    in_progress = set(window_months(today))
    for account in FinancialAccount.objects.filter(company=company, active=True):
        in_progress.update(open_item_months(account, today))
    report = {}
    for month in closed_months(company, today):
        if months is not None and month not in months:
            continue
        label = f"{month:%Y-%m}"
        actor = _requester(company, month)
        if actor is None:
            report[label] = "sem responsável com acesso"
            continue
        try:
            with transaction.atomic():
                # a trava da empresa evita dois pedidos iguais (envio do extrato e ciclo juntos)
                ClientCompany.objects.select_for_update().get(pk=company.pk)
                due = due_sources(company, month, now, refresh=month in in_progress)
                if due:
                    request_month_sources(
                        company=company,
                        actor=actor,
                        month=month,
                        refresh=True,
                        only=due,
                        background=months is None,
                    )
                if months is not None:
                    _promote(company, month)
        except (SourceRequestError, PermissionDenied) as exc:
            report[label] = f"não pedido ({exc})"
            continue
        report[label] = f"{len(due)} pedido(s)" if due else "em dia"
    return report


def run_company_safely(company_id: Any) -> dict[str, Any]:
    """Nunca levanta: a falha de uma empresa fica no log e não para as outras."""
    try:
        company = ClientCompany.objects.select_related("organization").get(
            pk=company_id, active=True
        )
        report: dict[str, Any] = dict(run_company(company))
    except Exception:
        logger.exception("Posição de títulos (D-530) falhou na empresa %s", company_id)
        return {"erro": True}
    logger.info("Posição de títulos (D-530) na empresa %s: %s", company_id, report)
    return report


def request_after_run(run_id: str) -> dict[str, Any]:
    """O extrato acabou de entrar: pede a posição dos meses encerrados dele. Nunca levanta."""
    from apps.hub.models import ReconciliationRun

    try:
        run = ReconciliationRun.objects.select_related("source_file__company__organization").get(
            pk=run_id
        )
        source = run.source_file
        if (
            source.origin != ReconciliationSourceFile.Origin.BANK_STATEMENT
            or source.company is None
        ):
            return {}
        from apps.hub.direct_use import direct_use_enabled

        if not direct_use_enabled(source.company.organization) or not source.company.dominio_code:
            return {}
        months = list(_movements().filter(source_file=source).dates("occurred_on", "month"))
        report: dict[str, Any] = dict(run_company(source.company, months=months))
    except Exception:
        logger.exception("Posição de títulos (D-530) não pedida depois do extrato %s", run_id)
        return {"erro": True}
    return report

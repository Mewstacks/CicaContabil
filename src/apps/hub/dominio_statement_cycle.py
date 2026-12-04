"""D-448: ciclo mensal automático do extrato do Domínio nas contas vinculadas pela D-446.

Também entram as contas vinculadas pelo OFX que a D-450 ligou ao extrato do Domínio, só nas
competências a partir da inicial.

A cada passagem, para cada competência da janela, faz só o que falta: confirmar o vínculo do mês,
pedir o extrato (no máximo a cada 20 horas), pedir o Razão (no máximo uma vez por dia) e importar
no uso direto os itens novos do extrato (D-447). Nada é escrito no Domínio.
"""

from __future__ import annotations

import logging
from datetime import date, datetime, timedelta
from typing import Any
from uuid import NAMESPACE_URL, uuid5

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from apps.hub.models import ClientCompany, FinancialAccount, ReconciliationLedgerMapping

logger = logging.getLogger(__name__)

REFERENCE_PREFIX = "dominio-extrato:"
FIRST_MONTH = date(2026, 9, 1)
LATE_MONTH_UNTIL_DAY = 15
STATEMENT_REFRESH = timedelta(hours=20)


def window_months(today: date) -> list[date]:
    """Competência anterior; até o dia 15, também a retrasada (D-448 item 2)."""
    previous = (date(today.year, today.month, 1) - timedelta(days=1)).replace(day=1)
    months = [previous]
    if today.day <= LATE_MONTH_UNTIL_DAY:
        months.append((previous - timedelta(days=1)).replace(day=1))
    return [month for month in months if month >= FIRST_MONTH]


def _months_after(month: date, count: int) -> date:
    index = month.year * 12 + month.month - 1 + count
    return date(index // 12, index % 12 + 1, 1)


def open_item_months(account: FinancialAccount, today: date) -> list[date]:
    """D-451 item 2: past the window, the Razão keeps being read while the month has movements
    without reconciliation, until the last day of the second following month."""
    from apps.hub.models import MovementReconciliation, NormalizedMovement

    window = set(window_months(today))
    oldest = _months_after(date(today.year, today.month, 1), -2)
    start = account.dominio_statement_from
    months = []
    month = max(oldest, FIRST_MONTH)
    current = date(today.year, today.month, 1)
    while month < current:
        if month not in window and (start is None or month >= _first(start)):
            pending = (
                NormalizedMovement.objects.filter(
                    financial_account=account,
                    source_file__origin="bank_statement",
                    occurred_on__gte=month,
                    occurred_on__lt=_months_after(month, 1),
                )
                .exclude(amount_cents=0)
                .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
                .exclude(reconciliations__state=MovementReconciliation.State.CONFIRMED)
            )
            if pending.exists():
                months.append(month)
        month = _months_after(month, 1)
    return months


def _first(day: date) -> date:
    return date(day.year, day.month, 1)


def _in_cycle() -> Q:
    """Contas da D-446 e contas por OFX ligadas ao extrato do Domínio (D-450)."""
    return Q(account_reference__startswith=REFERENCE_PREFIX) | Q(
        dominio_statement_from__isnull=False
    )


def cycle_accounts() -> list[FinancialAccount]:
    from apps.hub.direct_use import direct_use_enabled

    return [
        account
        for account in FinancialAccount.objects.filter(_in_cycle(), active=True)
        .select_related("company", "organization")
        .order_by("company__dominio_code", "ledger_code")
        if direct_use_enabled(account.organization)
    ]


def _actor(account: FinancialAccount) -> Any:
    """Quem revisou o vínculo da conta responde pelos pedidos automáticos dela."""
    mapping = (
        ReconciliationLedgerMapping.objects.filter(financial_account=account)
        .select_related("reviewed_by")
        .first()
    )
    return mapping.reviewed_by if mapping is not None else None


def _link_month(account: FinancialAccount, actor: Any, label: str) -> str | None:
    from apps.hub.account_auto_link import AutoLinkError
    from apps.hub.dominio_statement_link import link_from_dominio_statement
    from apps.hub.ledger_requests import _mapping_month_allowed

    if _mapping_month_allowed(account, label):
        return None
    try:
        link_from_dominio_statement(
            office=account.organization,
            company=account.company,
            account_code=int(account.ledger_code),
            months=[label],
            actor=actor,
            authorized_companies=ClientCompany.objects.filter(organization=account.organization),
        )
    except AutoLinkError as exc:
        return f"vínculo do mês pendente ({exc})"
    return "vinculado"


def _stale(job: Any, now: datetime) -> bool:
    received = job.completed_at or job.created_at
    return received is None or now - received >= STATEMENT_REFRESH


def _request_statement(account: FinancialAccount, actor: Any, month: date, now: datetime) -> str:
    from apps.hub.dominio_source_requests import (
        SourceRequestError,
        month_sources,
        request_month_sources,
    )
    from apps.intelligence.models import DominioSourceCollection

    State = DominioSourceCollection.State
    current = month_sources(account.company, month)["statement"]
    if current is not None and current.state == State.QUEUED:
        return "extrato aguardando o agente"
    if current is not None and current.state == State.CAPTURED and not _stale(current, now):
        return "extrato recente"
    try:
        request_month_sources(
            company=account.company,
            actor=actor,
            month=month,
            refresh=current is not None,
            kinds=frozenset({DominioSourceCollection.Kind.STATEMENT}),
        )
    except (SourceRequestError, PermissionDenied) as exc:
        return f"extrato não pedido ({exc})"
    return "extrato pedido"


def _request_ledger(account: FinancialAccount, actor: Any, month: date, today: date) -> str:
    from apps.hub.ledger_requests import LedgerRequestError, _mapping, request_ledger
    from apps.intelligence.models import NativeLedgerCollection

    jobs = NativeLedgerCollection.objects.filter(
        financial_account=account, scope__period_start=month.isoformat()
    )
    if jobs.filter(state=NativeLedgerCollection.State.QUEUED).exists():
        return "Razão aguardando o agente"
    key = uuid5(NAMESPACE_URL, f"cica:d448:{account.pk}:{month.isoformat()}:{today.isoformat()}")
    if jobs.filter(request_key=key).exists():
        return "Razão já pedido hoje"
    try:
        request_ledger(
            account=account,
            actor=actor,
            month=month,
            request_key=key,
            expected_mapping_revision=_mapping(account)["revision"],
        )
    except (LedgerRequestError, PermissionDenied) as exc:
        return f"Razão não pedido ({exc})"
    return "Razão pedido"


def _import(account: FinancialAccount, actor: Any, month: date) -> dict[str, Any] | str:
    from apps.hub.direct_use import _ledger_months
    from apps.hub.dominio_source_requests import latest_captured_statement
    from apps.hub.dominio_statement_import import import_dominio_statement
    from apps.hub.multisource.common import MultisourceError

    if (month.year, month.month) not in _ledger_months(account):
        return "aguardando o Razão do mês"
    job = latest_captured_statement(account.company, month)
    if job is None:
        return "aguardando o extrato do mês"
    try:
        return import_dominio_statement(job=job, account=account, actor=actor)
    except MultisourceError as exc:
        return str(exc)


def run_account_cycle(account: FinancialAccount, *, now: datetime | None = None) -> dict[str, Any]:
    """Uma passagem do ciclo numa conta; devolve o que foi feito em cada competência."""
    now = now or timezone.now()
    today = timezone.localdate(now)
    actor = _actor(account)
    if actor is None:
        return {"conta": "sem responsável pelo vínculo"}
    report: dict[str, Any] = {}
    start = account.dominio_statement_from
    for month in window_months(today):
        label = month.strftime("%Y-%m")
        if start is not None and month < date(start.year, start.month, 1):
            continue  # D-450: antes da competência inicial, a conta segue com o OFX
        steps: dict[str, Any] = {}
        with transaction.atomic():
            linked = _link_month(account, actor, label)
        if linked is not None:
            steps["vínculo"] = linked
            if linked != "vinculado":
                report[label] = steps
                continue
        with transaction.atomic():
            steps["extrato"] = _request_statement(account, actor, month, now)
        with transaction.atomic():
            steps["Razão"] = _request_ledger(account, actor, month, today)
        steps["importação"] = _import(account, actor, month)
        report[label] = steps
    for month in open_item_months(account, today):  # D-451: só o Razão, enquanto houver aberto
        with transaction.atomic():
            report[month.strftime("%Y-%m")] = {
                "Razão": _request_ledger(account, actor, month, today),
                "motivo": "itens em aberto",
            }
    return report


def run_account_cycle_safely(account_id: Any) -> dict[str, Any]:
    """Nunca levanta: a falha de uma conta fica no log e não para as outras (D-448 item 5)."""
    try:
        account = FinancialAccount.objects.select_related("company", "organization").get(
            _in_cycle(), pk=account_id, active=True
        )
        report = run_account_cycle(account)
    except Exception:
        logger.exception("Ciclo do extrato do Domínio (D-448) falhou na conta %s", account_id)
        return {"erro": True}
    logger.info("Ciclo do extrato do Domínio (D-448) na conta %s: %s", account_id, report)
    return report

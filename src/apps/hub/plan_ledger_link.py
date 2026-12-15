"""D-513: contas com chave ``plano:`` (Caixa, Aplicação, banco sem identificação) ligadas ao Razão.

A D-505 as cadastrava sem vínculo, então a CICA nunca conferia o que o escritório já tinha lançado
nelas. O vínculo usa a mesma conferência da D-385/D-504 (``link_from_statement``): a conta contábil
precisa ser única no plano da empresa e quem responde precisa ter acesso a ela. Uma recusa nunca
impede a importação: a conta continua como estava. Nada é escrito no Domínio.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from typing import Any

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import QuerySet

from apps.hub.account_auto_link import (
    FIRST_MONTH,
    PLAN_BANK_LABEL,
    PLAN_PREFIX,
    AutoLinkError,
    StatementIdentity,
    confirm_statement_months,
    link_from_statement,
    plan_reference,
)
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    ReconciliationDiscoveredChartAccount,
    ReconciliationLedgerMapping,
    ReconciliationSourceFile,
)

logger = logging.getLogger(__name__)


def side_account(account: FinancialAccount) -> bool:
    """Caixa ou aplicação do plano (D-505 item 4): nunca a conta corrente de um banco."""
    from apps.hub.upload_routing import _is_cash, _is_investment

    return account.account_reference.startswith(PLAN_PREFIX) and (
        _is_cash(account.name) or _is_investment(account.name)
    )


def is_plan_account(account: FinancialAccount) -> bool:
    """A chave foi montada pela CICA com esta empresa e esta conta contábil (D-504)."""
    return bool(
        account.bank_code == PLAN_BANK_LABEL
        and account.ledger_code
        and account.account_reference == plan_reference(account.company, account.ledger_code)
    )


def _chart(account: FinancialAccount) -> ReconciliationDiscoveredChartAccount:
    from apps.hub.upload_routing import _company_chart

    discovery, plans = _company_chart(account.company)
    found: list[ReconciliationDiscoveredChartAccount] = (
        list(
            ReconciliationDiscoveredChartAccount.objects.filter(
                discovery=discovery,
                organization_id=account.organization_id,
                chart_company_code__in=plans,
                account_code=int(account.ledger_code),
            )[:2]
        )
        if discovery is not None and account.ledger_code.isdigit()
        else []
    )
    if len(found) != 1:
        raise AutoLinkError("A conta contábil não é única no plano desta empresa.")
    return found[0]


def ensure_link(
    account: FinancialAccount,
    *,
    months: Iterable[str],
    actor: Any,
    authorized_companies: QuerySet[ClientCompany],
    request: Any = None,
) -> str:
    """Liga a conta ao Razão e confirma os meses do extrato; devolve o motivo se não deu."""
    from apps.hub.account_discovery_review import DiscoveryReviewConflict, DiscoveryReviewError
    from apps.hub.direct_use import direct_use_enabled

    wanted = tuple(sorted({month for month in months if month >= FIRST_MONTH}))
    if not wanted or not is_plan_account(account) or not direct_use_enabled(account.organization):
        return ""
    identity = StatementIdentity(
        bank_id=PLAN_BANK_LABEL,
        branch_id="",
        account_id="",
        account_reference="",
        source="plan",
        months=wanted,
        last_month=wanted[-1],
    )
    try:
        with transaction.atomic():
            if not ReconciliationLedgerMapping.objects.filter(financial_account=account).exists():
                link_from_statement(
                    office=account.organization,
                    company=account.company,
                    chart_account_id=str(_chart(account).pk),
                    identity=identity,
                    actor=actor,
                    authorized_companies=authorized_companies,
                    request=request,
                )
            confirm_statement_months(
                office=account.organization,
                account=account,
                identity=identity,
                actor=actor,
                authorized_companies=authorized_companies,
                request=request,
            )
    except PermissionDenied:
        reason = "quem enviou o extrato não tem mais acesso à empresa"
    except (AutoLinkError, DiscoveryReviewConflict, DiscoveryReviewError) as exc:
        reason = str(exc) or "a conta precisa de revisão"
    else:
        return ""
    logger.warning("Conta %s sem ligar ao Razão (D-513): %s", account.pk, reason)
    return reason


def _actors(account: FinancialAccount) -> list[Any]:
    """Quem enviou o extrato e, na falta, quem revisou outro vínculo da empresa (D-513 item 3)."""
    people: dict[Any, Any] = {}
    for source in (
        ReconciliationSourceFile.objects.filter(
            financial_account=account, origin="bank_statement", uploaded_by__isnull=False
        )
        .select_related("uploaded_by")
        .order_by("-created_at")
    ):
        people.setdefault(source.uploaded_by_id, source.uploaded_by)
    for mapping in (
        ReconciliationLedgerMapping.objects.filter(
            financial_account__company_id=account.company_id,
            organization_id=account.organization_id,
        )
        .select_related("reviewed_by")
        .order_by("-reviewed_at")
    ):
        people.setdefault(mapping.reviewed_by_id, mapping.reviewed_by)
    return [person for person in people.values() if person is not None]


def link_accounts() -> dict[str, str]:
    """Uma passagem da busca automática: liga as contas ``plano:`` e confirma meses novos."""
    from apps.hub.direct_use import direct_use_enabled
    from apps.hub.ledger_requests import _mapping_month_allowed
    from apps.hub.manual_statement_cycle import statement_months

    report: dict[str, str] = {}
    for account in (
        FinancialAccount.objects.filter(active=True, account_reference__startswith=PLAN_PREFIX)
        .exclude(ledger_code="")
        .select_related("company", "organization")
        .order_by("company__dominio_code", "ledger_code")
    ):
        try:
            if not direct_use_enabled(account.organization) or not is_plan_account(account):
                continue
            months = [month.strftime("%Y-%m") for month in statement_months(account)]
            linked = ReconciliationLedgerMapping.objects.filter(financial_account=account).exists()
            pending = [
                month
                for month in months
                if not linked or not _mapping_month_allowed(account, month)
            ]
            if not pending:
                continue
            reason = "sem responsável pelo extrato"
            for actor in _actors(account):
                reason = ensure_link(
                    account,
                    months=pending,
                    actor=actor,
                    authorized_companies=ClientCompany.objects.filter(
                        organization=account.organization
                    ),
                )
                if not reason:
                    break
            report[str(account.pk)] = reason or "ligada"
        except Exception:  # uma conta nunca para as outras
            logger.exception("Vínculo D-513 falhou na conta %s", account.pk)
            report[str(account.pk)] = "erro"
    if report:
        logger.info("Contas do plano ligadas ao Razão (D-513): %s", report)
    return report

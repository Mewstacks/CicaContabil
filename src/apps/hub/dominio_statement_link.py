"""D-446: vínculo da conta bancária pelo extrato importado no Domínio, sem OFX.

O extrato importado no Domínio declara a conta contábil do banco (`CODI_CTA`). Com ela, o CICA
cria a conta bancária e o vínculo ao Razão pelo mesmo caminho da conferência da descoberta
(D-373/D-385), mês a mês, para que o Razão de cada mês possa ser pedido ao agente. A identificação
bancária, que no OFX vem do banco, aqui é uma referência própria e estável:
`dominio-extrato:<empresa>:<conta>`.
"""

from __future__ import annotations

import re
from typing import Any

from django.db.models import QuerySet

from apps.hub.account_auto_link import AutoLinkError, _owners
from apps.hub.account_discovery_suggest import suggested_inflow_side
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    ReconciliationCompanyDiscovery,
    ReconciliationDiscoveredChartAccount,
    ReconciliationLedgerMapping,
)

EVIDENCE = "Vínculo pelo extrato importado no Domínio (D-446)."
BANK_LABEL = "dominio"


def statement_reference(company: ClientCompany, account_code: int) -> str:
    return f"dominio-extrato:{company.dominio_code}:{int(account_code)}"


def link_from_dominio_statement(
    *,
    office: Any,
    company: ClientCompany,
    account_code: int,
    months: list[str],
    actor: Any,
    authorized_companies: QuerySet[ClientCompany],
    request: Any = None,
) -> tuple[FinancialAccount, list[str]]:
    """Vincula (ou confirma mais meses de) a conta `account_code`; devolve a conta e os meses
    confirmados agora."""
    from apps.hub.account_discovery import (
        _consistent_company,
        latest_consistent_discovery,
        prepared_account_facts,
    )
    from apps.hub.account_discovery_review import confirm_discovered_account

    discovery = latest_consistent_discovery(office)
    record = (
        ReconciliationCompanyDiscovery.objects.filter(
            discovery=discovery, organization=office, company=company
        )
        .select_related("company", "discovery")
        .first()
    )
    if discovery is None or record is None or not _consistent_company(record):
        raise AutoLinkError("O plano de contas desta empresa não está disponível para vincular.")
    chart = ReconciliationDiscoveredChartAccount.objects.filter(
        discovery=discovery,
        organization=office,
        chart_company_code__in=_owners(record),
        account_code=int(account_code),
    ).first()
    if chart is None:
        raise AutoLinkError(f"A conta {account_code} não está no plano desta empresa.")
    own = int(company.dominio_code) if re.fullmatch(r"[0-9]+", company.dominio_code or "") else 0
    account: FinancialAccount | None = None
    confirmed: list[str] = []
    for month in sorted(set(months)):
        prepared = prepared_account_facts(record, chart, month=month)
        if not prepared.get("valid") or prepared.get("blocking_reason"):
            raise AutoLinkError(
                f"A conta {account_code} precisa de revisão em {month}; nada foi vinculado."
            )
        existing = prepared.get("existing_financial_account_id")
        if prepared.get("collection_ready") and existing:
            account = FinancialAccount.objects.get(pk=existing, company=company)
            continue
        current = (
            FinancialAccount.objects.filter(
                organization=office, company=company, ledger_code=str(chart.account_code)
            ).first()
            if existing
            else None
        )
        mapping = (
            ReconciliationLedgerMapping.objects.filter(financial_account=current).first()
            if current is not None
            else None
        )
        scope = mapping.scope if mapping is not None and isinstance(mapping.scope, dict) else {}
        branches = [int(code) for code in prepared.get("branches") or []]
        values: dict[str, Any] = {
            # Conta já vinculada (inclusive pelo OFX) mantém a sua identificação e o seu escopo.
            "bank_code": current.bank_code if current is not None else BANK_LABEL,
            "account_reference": (
                current.account_reference
                if current is not None
                else statement_reference(company, chart.account_code)
            ),
            "bank_inflow_side": scope.get("bank_inflow_side")
            or suggested_inflow_side(chart.row or {})
            or "debit",
            "branch_code": int(
                scope.get("branch_code")
                or (own if own in branches or not branches else branches[0])
            ),
            "chart_owner_confirmed": True,
            "branch_scope_confirmed": True,
            "bank_association_confirmed": True,
            "account_active_and_postable": True,
        }
        data = {name: values[name] for name in prepared.get("pending_fields", [])}
        data["evidence_reference"] = EVIDENCE
        result = confirm_discovered_account(
            company_discovery=record,
            chart_account=chart,
            month=month,
            actor=actor,
            authorized_companies=authorized_companies,
            expected_revision=str(prepared.get("revision") or ""),
            confirmed_data=data,
            request=request,
        )
        account = result["financial_account"]
        confirmed.append(month)
    if account is None:
        raise AutoLinkError("Informe ao menos um mês com extrato importado.")
    return account, confirmed

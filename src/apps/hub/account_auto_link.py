"""D-385: Domínio bank accounts listed in the import form and linked from the statement.

D-473: the statement may be OFX, PDF, CSV or XLSX. The bank identity comes from the OFX, from a
Sicredi PDF of the validated layout or, failing both, from what the person typed in the import.
D-504: a Domínio chart account whose file does not identify the bank account gets the key
``plano:<empresa>:<conta>``; nothing is typed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from typing import Any

from django.db.models import Q, QuerySet

from apps.hub.account_discovery_suggest import NOT_CHECKING, plain, suggested_inflow_side
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    ReconciliationCompanyDiscovery,
    ReconciliationDiscoveredChartAccount,
    ReconciliationLedgerMapping,
)

AUTO_PREFIX = "dominio:"
AUTO_EVIDENCE = "Vínculo automático na importação pelo OFX (D-385)."
STATEMENT_EVIDENCE = "Vínculo automático na importação pelo extrato (D-473)."
AUTOMATIC_EVIDENCE = frozenset({AUTO_EVIDENCE, STATEMENT_EVIDENCE})
FIRST_MONTH = "2026-09"
PLAN_PREFIX = "plano:"  # D-504
PLAN_BANK_LABEL = "plano"


class AutoLinkError(ValueError):
    pass


@dataclass(frozen=True)
class StatementIdentity:
    """Bank identity of the statement sent in the import, and the months it covers (D-473)."""

    bank_id: str
    branch_id: str
    account_id: str
    account_reference: str
    source: str  # "ofx" | "pdf" | "informed" | "plan" (D-504)
    months: tuple[str, ...] = field(default=())
    last_month: str = ""

    @property
    def link_month(self) -> str:
        return max(self.last_month or FIRST_MONTH, FIRST_MONTH)


def _months(first: date, last: date) -> tuple[str, ...]:
    months, current = [], first.replace(day=1)
    while current <= last:
        if current.strftime("%Y-%m") >= FIRST_MONTH:
            months.append(current.strftime("%Y-%m"))
        current = (current.replace(day=28) + timedelta(days=4)).replace(day=1)
        if len(months) > 24:
            break
    return tuple(months)


def ofx_identity(content: bytes) -> StatementIdentity:
    from apps.hub.reconciliation import read_ofx_account_identity

    identity = read_ofx_account_identity(content)
    return StatementIdentity(
        bank_id=identity.bank_id,
        branch_id=identity.branch_id,
        account_id=identity.account_id,
        account_reference=identity.account_reference,
        source="ofx",
        months=_months(identity.first_date, identity.last_date),
        last_month=identity.last_date.strftime("%Y-%m"),
    )


SICREDI_BANK = "748"


def sicredi_pdf_identity(content: bytes) -> StatementIdentity | None:
    """Cooperative and account exactly as the validated Sicredi layout prints them."""

    from apps.hub.bank_evidence import read_sicredi_pdf

    try:
        evidence = read_sicredi_pdf(content)
    except Exception:  # an unreadable PDF simply does not identify the account
        return None
    if evidence is None or not evidence.cooperative or not evidence.account:
        return None
    return StatementIdentity(
        bank_id=SICREDI_BANK,
        branch_id=evidence.cooperative,
        account_id=evidence.account,
        account_reference=f"{SICREDI_BANK}:{evidence.cooperative}:{evidence.account}",
        source="pdf",
        months=_months(evidence.period_start, evidence.period_end),
        last_month=evidence.period_end.strftime("%Y-%m"),
    )


def read_statement_identity(files: list[Any]) -> StatementIdentity | None:
    """OFX first, then a Sicredi PDF of the validated layout; ``None`` when no file tells.

    A malformed OFX raises ``OfxParseError``: the person sent an OFX, so its error is shown.
    """

    def content(item: Any) -> bytes:
        data = item.read()
        item.seek(0)
        return bytes(data)

    names = [(str(item.name or "").lower(), item) for item in files]
    for name, item in names:
        if name.endswith((".ofx", ".qfx")):
            return ofx_identity(content(item))
    for name, item in names:
        if name.endswith(".pdf"):
            found = sicredi_pdf_identity(content(item))
            if found is not None:
                return found
    return None


def informed_identity(*, bank_code: str, account_reference: str, month: str) -> StatementIdentity:
    bank_code, account_reference = bank_code.strip(), account_reference.strip()
    if not bank_code or not account_reference:
        raise AutoLinkError(
            "Este arquivo não informa o banco e a conta. Preencha código do banco e agência e "
            "conta no passo 2; nada foi importado."
        )
    if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month or ""):
        raise AutoLinkError("Informe o mês do extrato no passo 2; nada foi importado.")
    return StatementIdentity(
        bank_id=bank_code[:20],
        branch_id="",
        account_id=account_reference,
        account_reference=account_reference[:160],
        source="informed",
        months=(month,) if month >= FIRST_MONTH else (),
        last_month=month,
    )


def plan_identity(*, month: str) -> StatementIdentity:
    """D-504: chart account whose file does not identify the bank account; the key is built
    from the company and the chart account in ``link_from_statement``."""

    if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month or ""):
        raise AutoLinkError("Informe o mês do extrato no passo 2; nada foi importado.")
    return StatementIdentity(
        bank_id=PLAN_BANK_LABEL,  # like the D-446 "dominio": the bank is not in the file
        branch_id="",
        account_id="",
        account_reference="",
        source="plan",
        months=(month,) if month >= FIRST_MONTH else (),
        last_month=month,
    )


def plan_reference(company: ClientCompany, account_code: Any) -> str:
    return f"{PLAN_PREFIX}{company.dominio_code}:{account_code}"


def _owners(record: ReconciliationCompanyDiscovery) -> list[int]:
    return [int(item["chart_company_code"]) for item in record.facts.get("chart_links", [])]


def _bank_accounts(discovery: Any, office: Any, plans: set[int]) -> dict[int, list[Any]]:
    if not plans:
        return {}
    groups = ReconciliationDiscoveredChartAccount.objects.filter(
        discovery=discovery,
        organization=office,
        chart_company_code__in=plans,
        row__account_type_raw="S",
        row__account_name_raw__icontains="banc",
    )
    lookup = Q()
    found = False
    for group in groups:
        name = plain(group.row.get("account_name_raw"))
        prefix = str(group.row.get("classification_raw") or "").strip()
        if prefix and not any(word in name for word in NOT_CHECKING):
            lookup |= Q(chart_company_code=group.chart_company_code) & Q(
                row__classification_raw__startswith=prefix
            )
            found = True
    if not found:
        return {}
    result: dict[int, list[Any]] = {}
    accounts = (
        ReconciliationDiscoveredChartAccount.objects.filter(
            lookup, discovery=discovery, organization=office
        )
        .exclude(row__account_type_raw="S")
        .order_by("chart_company_code", "row__classification_raw", "account_code")
    )
    for account in accounts:
        row = account.row or {}
        if str(row.get("account_status_raw") or "").strip() == "I":
            continue
        if any(word in plain(row.get("account_name_raw")) for word in NOT_CHECKING):
            continue
        result.setdefault(account.chart_company_code, []).append(account)
    return result


def bank_chart_options(companies: QuerySet[ClientCompany]) -> list[dict[str, str]]:
    """Unlinked bank accounts of each company's Domínio chart, as extra select options."""

    from apps.hub.account_discovery import _consistent_company, latest_consistent_discovery

    company = companies.select_related("organization").first()
    if company is None:
        return []
    office = company.organization
    discovery = latest_consistent_discovery(office)
    if discovery is None:
        return []
    records = list(
        ReconciliationCompanyDiscovery.objects.filter(
            discovery=discovery, organization=office, company__in=companies
        )
        .select_related("company")
        .order_by("company__name")
    )
    plans = {plan for record in records for plan in _owners(record)}
    accounts = _bank_accounts(discovery, office, plans)
    linked = {
        (
            str(mapping.scope.get("company_code")),
            int(mapping.scope.get("chart_company_code") or 0),
            int(mapping.scope.get("bank_account_code") or 0),
        )
        for mapping in ReconciliationLedgerMapping.objects.filter(
            organization=office, financial_account__active=True
        ).only("scope")
    }
    options = []
    for record in records:
        if not any(accounts.get(plan) for plan in _owners(record)):
            continue
        record.discovery = discovery
        if not _consistent_company(record):
            continue
        code = str(record.company.dominio_code or "")
        for plan in _owners(record):
            for account in accounts.get(plan, []):
                if (code, plan, account.account_code) in linked:
                    continue
                name = str(account.row.get("account_name_raw") or "Conta do Domínio").strip()
                options.append(
                    {
                        "value": f"{AUTO_PREFIX}{account.pk}",
                        "label": f"{name} · conta {account.account_code} (cadastra pelo extrato)",
                        "company_id": str(record.company_id),
                        "new_account": "chart",
                        "inflow_side": suggested_inflow_side(account.row or {}) or "debit",
                    }
                )
    return options


def link_from_ofx(
    *,
    office: Any,
    company: ClientCompany,
    chart_account_id: str,
    content: bytes,
    actor: Any,
    authorized_companies: QuerySet[ClientCompany],
    request: Any = None,
    month: str | None = None,
    linked_scope: dict[str, Any] | None = None,
) -> FinancialAccount:
    """Create the bank link of one chart account from the OFX identity (D-385)."""

    return link_from_statement(
        office=office,
        company=company,
        chart_account_id=chart_account_id,
        identity=ofx_identity(content),
        actor=actor,
        authorized_companies=authorized_companies,
        request=request,
        month=month,
        linked_scope=linked_scope,
    )


def link_from_statement(
    *,
    office: Any,
    company: ClientCompany,
    chart_account_id: str,
    identity: StatementIdentity,
    actor: Any,
    authorized_companies: QuerySet[ClientCompany],
    request: Any = None,
    month: str | None = None,
    linked_scope: dict[str, Any] | None = None,
    inflow_side: str = "",
) -> FinancialAccount:
    """Create the bank link of one chart account from the statement identity (D-385/D-473).

    ``month``/``linked_scope`` (D-396) confirm one more month of an existing link with the
    branch and bank side that link already uses. ``inflow_side`` is the side the person kept
    in the import (D-473); without it the D-385 suggestion applies.
    """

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
    account = ReconciliationDiscoveredChartAccount.objects.filter(
        pk=chart_account_id,
        discovery=discovery,
        organization=office,
        chart_company_code__in=_owners(record),
    ).first()
    if account is None:
        raise AutoLinkError("Escolha uma conta do plano desta empresa.")
    if identity.source == "plan":
        identity = replace(
            identity, account_reference=plan_reference(company, account.account_code)
        )
    refuse_foreign_account(office, company, identity.account_reference)  # D-397
    month = month or identity.link_month
    prepared = prepared_account_facts(record, account, month=month)
    if not prepared.get("valid") or prepared.get("blocking_reason"):
        raise AutoLinkError("Esta conta precisa de revisão antes do vínculo; nada foi importado.")
    existing = prepared.get("existing_financial_account_id")
    if prepared.get("collection_ready") and existing:
        return FinancialAccount.objects.get(pk=existing, company=company)
    branches = [int(code) for code in prepared.get("branches") or []]
    own = int(company.dominio_code) if re.fullmatch(r"[0-9]+", company.dominio_code or "") else 0
    branch = own if own in branches or not branches else branches[0]
    side = inflow_side if inflow_side in {"debit", "credit"} else ""
    side = side or suggested_inflow_side(account.row or {}) or "debit"
    if linked_scope is not None:
        branch = int(linked_scope["branch_code"])
        side = str(linked_scope["bank_inflow_side"])
    values: dict[str, Any] = {
        "bank_code": identity.bank_id,
        "account_reference": identity.account_reference,
        "bank_inflow_side": side,
        "branch_code": branch,
        "chart_owner_confirmed": True,
        "branch_scope_confirmed": True,
        "bank_association_confirmed": True,
        "account_active_and_postable": True,
    }
    confirmed = {name: values[name] for name in prepared.get("pending_fields", [])}
    confirmed["evidence_reference"] = (
        AUTO_EVIDENCE if identity.source == "ofx" else STATEMENT_EVIDENCE
    )
    result = confirm_discovered_account(
        company_discovery=record,
        chart_account=account,
        month=month,
        actor=actor,
        authorized_companies=authorized_companies,
        expected_revision=str(prepared.get("revision") or ""),
        confirmed_data=confirmed,
        request=request,
    )
    return result["financial_account"]


def ofx_months(content: bytes) -> list[str]:
    """Every month the OFX covers, from September/2026 on (D-396)."""

    return list(ofx_identity(content).months)


def confirm_ofx_months(
    *,
    office: Any,
    account: FinancialAccount,
    content: bytes,
    actor: Any,
    authorized_companies: QuerySet[ClientCompany],
    request: Any = None,
) -> list[str]:
    """D-396: confirm the months of this OFX for a link made by the import itself (D-385) or of
    a direct-use office, so the Razão of every covered month can be requested."""

    return confirm_statement_months(
        office=office,
        account=account,
        identity=ofx_identity(content),
        actor=actor,
        authorized_companies=authorized_companies,
        request=request,
    )


def confirm_statement_months(
    *,
    office: Any,
    account: FinancialAccount,
    identity: StatementIdentity,
    actor: Any,
    authorized_companies: QuerySet[ClientCompany],
    request: Any = None,
) -> list[str]:
    """D-396/D-473: the same, for every month the statement covers, in any format."""
    from apps.hub.account_discovery import latest_consistent_discovery
    from apps.hub.account_discovery_review import KIND
    from apps.hub.direct_use import direct_use_enabled
    from apps.hub.ledger_requests import discovery_mapping_month_allowed

    mapping = ReconciliationLedgerMapping.objects.filter(financial_account=account).first()
    if mapping is None:
        return []
    provenance = mapping.provenance
    if not isinstance(provenance, dict) or provenance.get("kind") != KIND:
        return []
    automatic = any(
        isinstance(item, dict) and item.get("note") in AUTOMATIC_EVIDENCE
        for item in provenance.get("confirmations", [])
    )
    if not (automatic or direct_use_enabled(office)):
        return []
    if identity.source == "plan":
        identity = replace(identity, account_reference=account.account_reference)
    elif (
        account.account_reference.startswith(PLAN_PREFIX)
        and identity.account_reference
        and identity.account_reference == account.ofx_account_reference
    ):
        # D-504: the OFX adopted by a ``plano:`` account confirms months under the account key.
        identity = replace(
            identity, bank_id=account.bank_code, account_reference=account.account_reference
        )
    if identity.account_reference != account.account_reference:
        return []
    discovery = latest_consistent_discovery(office)
    chart = ReconciliationDiscoveredChartAccount.objects.filter(
        discovery=discovery,
        organization=office,
        chart_company_code=mapping.scope.get("chart_company_code"),
        account_code=mapping.scope.get("bank_account_code"),
    ).first()
    if discovery is None or chart is None:
        return []
    confirmed = []
    for month in identity.months:
        mapping.refresh_from_db()
        if discovery_mapping_month_allowed(account, mapping, month):
            continue
        link_from_statement(
            office=office,
            company=account.company,
            chart_account_id=str(chart.pk),
            identity=identity,
            actor=actor,
            authorized_companies=authorized_companies,
            request=request,
            month=month,
            linked_scope=mapping.scope,
        )
        confirmed.append(month)
    return confirmed


STATEMENT_PREFIX = "extrato:"


def statement_only_options(
    companies: QuerySet[ClientCompany], chart_options: list[dict[str, str]]
) -> list[dict[str, str]]:
    """D-393: companies without a bank account in the Domínio chart (or without a chart)."""

    from apps.hub.direct_use import direct_use_enabled

    company = companies.select_related("organization").first()
    if company is None or not direct_use_enabled(company.organization):
        return []
    with_chart = {item["company_id"] for item in chart_options}
    # D-397 item 7: a company already linked to the Razão keeps using its bank account.
    with_chart |= {
        str(pk)
        for pk in FinancialAccount.objects.filter(company__in=companies, active=True)
        .exclude(ledger_code="")
        .values_list("company_id", flat=True)
    }
    return [
        {
            "value": f"{STATEMENT_PREFIX}{item.pk}",
            "label": "Conta do extrato (sem Razão)",
            "company_id": str(item.pk),
            "new_account": "statement",
        }
        for item in companies.order_by("name")
        if str(item.pk) not in with_chart
    ]


def link_statement_only(
    *,
    office: Any,
    company: ClientCompany,
    actor: Any,
    content: bytes | None = None,
    identity: StatementIdentity | None = None,
    request: Any = None,
) -> FinancialAccount:
    """D-393: bank account identified only by the statement, with no ledger code nor Razão
    mapping. D-473: the identity may come from any statement format, or be typed."""

    from apps.audit.services import record_event
    from apps.hub.direct_use import direct_use_enabled

    if not direct_use_enabled(office) or company.organization_id != office.pk:
        raise AutoLinkError("Escolha uma conta da lista.")
    if identity is None:
        if content is None:
            raise AutoLinkError("Envie o extrato desta conta; nada foi importado.")
        identity = ofx_identity(content)
    if not identity.account_reference:
        raise AutoLinkError("O extrato não informa a conta bancária; nada foi importado.")
    refuse_foreign_account(office, company, identity.account_reference)  # D-397
    existing = FinancialAccount.objects.filter(
        organization=office, company=company, account_reference=identity.account_reference
    ).first()
    if existing is not None:
        if not existing.active:
            raise AutoLinkError("Esta conta está inativa nesta empresa; nada foi importado.")
        return existing
    label = " ".join(
        part
        for part in (
            f"Banco {identity.bank_id}" if identity.bank_id else "Banco",
            identity.branch_id,
            identity.account_id,
        )
        if part
    )
    account = FinancialAccount.objects.create(
        organization=office,
        company=company,
        name=f"{label} (extrato)"[:160],
        bank_code=identity.bank_id[:20],
        account_reference=identity.account_reference,
        ledger_code="",
    )
    record_event(
        action="hub.reconciliation.statement_account_created",
        actor=actor,
        organization=office,
        target=account,
        request=request,
        metadata={
            "decision": "D-393",
            "company_id": str(company.pk),
            "identity_source": identity.source,
        },
    )
    return account


def refuse_foreign_account(office: Any, company: ClientCompany, account_reference: str) -> None:
    """D-397: an OFX whose bank account belongs to another company of the office is refused."""
    if not account_reference:
        return
    other = (
        FinancialAccount.objects.filter(
            Q(account_reference=account_reference) | Q(ofx_account_reference=account_reference),
            organization=office,
        )
        .exclude(company=company)
        .select_related("company")
        .first()
    )
    if other is not None:
        raise AutoLinkError(
            f"Este extrato é da conta bancária já cadastrada na empresa {other.company.name}. "
            "Confira a empresa escolhida; nada foi importado."
        )

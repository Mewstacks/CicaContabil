"""D-505: vários extratos num envio; a CICA identifica a conta de cada arquivo.

Só leitura: nada é importado nem cadastrado aqui. ``analyze`` lê os arquivos com os leitores que
já existem (OFX, PDF do Sicredi, PDF da CEF, extrato de aplicação, aba CAIXA da planilha) e sugere
uma conta só quando há uma única possível. ``resolve`` confere as escolhas da pessoa no envio
final e cadastra as contas novas; quem importa os arquivos é a view.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from django.db.models import Q

from apps.hub.account_auto_link import (
    AUTO_PREFIX,
    PLAN_BANK_LABEL,
    PLAN_PREFIX,
    STATEMENT_PREFIX,
    AutoLinkError,
    StatementIdentity,
    bank_chart_options,
    ofx_identity,
    plan_identity,
    plan_reference,
    sicredi_pdf_identity,
    statement_only_options,
)
from apps.hub.account_discovery_suggest import bank_keywords, plain, suggest_accounts
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    ReconciliationCompanyDiscovery,
    ReconciliationDiscoveredChartAccount,
)

PLAN_ACCOUNT_PREFIX = "disponivel:"  # D-505 item 4: caixa ou aplicação do plano
CEF_BANK = "104"
SICREDI_BANK = "748"
INVESTMENT_WORDS = ("APLICAC", "INVEST")
MAX_FILES = 20


class RoutingError(ValueError):
    pass


@dataclass
class FileRoute:
    """O que a CICA leu de um arquivo e a conta que sugere (vazia quando não sabe)."""

    index: int
    name: str
    recognized: str
    account: str = ""
    reason: str = ""
    month: str = ""
    asks_month: bool = False  # arquivo sem banco e conta: a conta nova do plano usa o mês
    error: str = ""
    identity: StatementIdentity | None = field(default=None, repr=False)
    candidates: tuple[str, ...] = ()

    def as_json(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "name": self.name,
            "recognized": self.recognized,
            "account": self.account,
            "reason": self.reason,
            "month": self.month,
            "asks_month": self.asks_month,
            "error": self.error,
            "candidates": list(self.candidates),
        }


@dataclass
class Choices:
    """Contas que a pessoa pode escolher para os arquivos desta empresa."""

    existing: list[FinancialAccount]
    bank_chart: list[dict[str, str]]  # D-385/D-504: contas de banco do plano
    plan_chart: list[dict[str, str]]  # D-505 item 4: caixa e aplicação do plano
    statement_only: list[dict[str, str]]  # D-393
    chart_rows: dict[str, Any] = field(default_factory=dict)  # valor → conta do plano

    def options(self) -> list[dict[str, str]]:
        # O grupo da lista já diz se a conta é cadastrada ou nova; o rótulo fica curto.
        found = [
            {"value": str(item.pk), "label": item.name, "group": "existing"}
            for item in self.existing
        ]
        for group, items in (("chart", self.bank_chart), ("plan", self.plan_chart)):
            for item in items:
                row = self.chart_rows.get(item["value"])
                name = str((row.row or {}).get("account_name_raw") or "").strip() if row else ""
                label = f"{name} · conta {row.account_code}" if row and name else item["label"]
                found.append({"value": item["value"], "label": label, "group": group})
        found += [{**item, "group": "statement"} for item in self.statement_only]
        return [
            {key: item[key] for key in ("value", "label", "group") if key in item} for item in found
        ]

    def values(self) -> set[str]:
        return {item["value"] for item in self.options()}


def _content(item: Any) -> bytes:
    data = item.read()
    item.seek(0)
    return bytes(data)


def _company_chart(company: ClientCompany) -> tuple[Any, list[int]]:
    from apps.hub.account_discovery import _consistent_company, latest_consistent_discovery

    discovery = latest_consistent_discovery(company.organization)
    if discovery is None:
        return None, []
    record = (
        ReconciliationCompanyDiscovery.objects.filter(
            discovery=discovery, organization=company.organization, company=company
        )
        .select_related("company")
        .first()
    )
    if record is None:
        return None, []
    record.discovery = discovery
    if not _consistent_company(record):
        return None, []
    plans = [int(item["chart_company_code"]) for item in record.facts.get("chart_links", [])]
    return discovery, plans


def _is_cash(name: str) -> bool:
    words = plain(name).split()
    return bool(words) and words[0] == "CAIXA" and not {"ECONOMICA", "FEDERAL", "CEF"} & set(words)


def _is_investment(name: str) -> bool:
    folded = plain(name)
    return any(word in folded for word in INVESTMENT_WORDS)


def plan_chart_options(
    company: ClientCompany, existing: list[FinancialAccount]
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    """D-505 item 4: contas de caixa e de aplicação do plano do Domínio ainda não cadastradas."""

    discovery, plans = _company_chart(company)
    if discovery is None or not plans:
        return [], {}
    used = {item.ledger_code for item in existing if item.ledger_code}
    options, rows = [], {}
    accounts = (
        ReconciliationDiscoveredChartAccount.objects.filter(
            discovery=discovery, organization=company.organization, chart_company_code__in=plans
        )
        .exclude(row__account_type_raw="S")
        .order_by("chart_company_code", "row__classification_raw", "account_code")
    )
    for account in accounts:
        row = account.row or {}
        if str(row.get("account_status_raw") or "").strip() == "I":
            continue
        # Ativo circulante: o caixa e as aplicações de liquidez ficam no grupo 1.1.
        if not re.sub(r"\D", "", str(row.get("classification_raw") or "")).startswith("11"):
            continue
        name = str(row.get("account_name_raw") or "").strip()
        if not (_is_cash(name) or _is_investment(name)) or str(account.account_code) in used:
            continue
        value = f"{PLAN_ACCOUNT_PREFIX}{account.pk}"
        rows[value] = account
        options.append(
            {
                "value": value,
                "label": f"{name} · conta {account.account_code} (cadastra pelo extrato)",
                "name": name,
            }
        )
    return options, rows


def choices_for(company: ClientCompany) -> Choices:
    companies = ClientCompany.objects.filter(pk=company.pk)
    existing = list(
        FinancialAccount.objects.filter(
            organization=company.organization, company=company, active=True
        ).order_by("name")
    )
    bank = bank_chart_options(companies)
    plan, rows = plan_chart_options(company, existing)
    discovery, _plans = _company_chart(company)
    if discovery is not None:
        ids = [item["value"][len(AUTO_PREFIX) :] for item in bank]
        for account in ReconciliationDiscoveredChartAccount.objects.filter(
            discovery=discovery, organization=company.organization, pk__in=ids
        ):
            rows[f"{AUTO_PREFIX}{account.pk}"] = account
    return Choices(
        existing=existing,
        bank_chart=bank,
        plan_chart=plan,
        statement_only=statement_only_options(companies, bank),
        chart_rows=rows,
    )


def _name_of(choices: Choices, value: str) -> str:
    row = choices.chart_rows.get(value)
    return str((row.row or {}).get("account_name_raw") or "") if row is not None else ""


def _names_bank(name: str, bank_id: str) -> bool:
    padded = " " + " ".join(re.sub(r"[^A-Z0-9]", " ", plain(name)).split()) + " "
    return any(f" {word} " in padded for word in bank_keywords(bank_id))


def _same_bank(account: FinancialAccount, bank_id: str) -> bool:
    code = (account.bank_code or "").lstrip("0")
    return code == bank_id.lstrip("0") or (
        account.bank_code == PLAN_BANK_LABEL and _names_bank(account.name, bank_id)
    )


def _pick(route: FileRoute, candidates: list[tuple[str, str]]) -> None:
    """Uma candidata só: a conta fica preenchida; várias: a pessoa escolhe entre elas."""
    if len(candidates) == 1:
        route.account, route.reason = candidates[0]
    route.candidates = tuple(value for value, _reason in candidates)


def _route_identified(route: FileRoute, choices: Choices, company: ClientCompany) -> None:
    """OFX e PDF do Sicredi: banco e conta lidos do arquivo (D-303/D-397/D-504)."""
    from apps.hub.account_auto_link import refuse_foreign_account

    identity = route.identity
    assert identity is not None
    reference = identity.account_reference
    for account in choices.existing:
        if reference and reference in {account.account_reference, account.ofx_account_reference}:
            route.account = str(account.pk)
            route.reason = "Conta cadastrada com esta identificação"
            return
    try:
        refuse_foreign_account(company.organization, company, reference)
    except AutoLinkError as exc:
        route.error = str(exc)
        return
    adopting = [
        (str(account.pk), "Conta cadastrada pelo plano; a identificação do OFX fica guardada nela")
        for account in choices.existing
        if account.account_reference.startswith(PLAN_PREFIX)
        and not account.ofx_account_reference
        and _same_bank(account, identity.bank_id)
    ]
    if adopting:
        _pick(route, adopting)
        return
    rows = [choices.chart_rows[item["value"]] for item in choices.bank_chart]
    ranked = suggest_accounts(rows, bank_id=identity.bank_id, account_id=identity.account_id)
    named = [item for item in ranked if "O nome corresponde ao banco do extrato" in item.reasons]
    if named:
        best = [item for item in named if item.score == named[0].score]
        _pick(
            route,
            [
                (f"{AUTO_PREFIX}{item.account.pk}", "Conta do plano com o nome do banco do extrato")
                for item in best
            ],
        )
        return
    if choices.statement_only and not choices.bank_chart:
        _pick(
            route,
            [
                (
                    choices.statement_only[0]["value"],
                    "Empresa sem conta de banco no plano: conta do extrato, sem Razão",
                )
            ],
        )


def _route_by_name(
    route: FileRoute, choices: Choices, *, matches: Any, exact: Any = None, what: str
) -> None:
    """Conta já cadastrada primeiro; senão, conta do plano (banco ou caixa/aplicação)."""
    existing = [str(item.pk) for item in choices.existing if matches(item.name, item)]
    if existing:
        if len(existing) > 1 and exact is not None:
            narrowed = [
                str(i.pk) for i in choices.existing if str(i.pk) in existing and exact(i.name)
            ]
            existing = narrowed or existing
        _pick(route, [(value, f"Conta cadastrada {what}") for value in existing])
        return
    new = [
        item["value"]
        for item in (*choices.bank_chart, *choices.plan_chart)
        if matches(_name_of(choices, item["value"]), None)
    ]
    if len(new) > 1 and exact is not None:
        new = [value for value in new if exact(_name_of(choices, value))] or new
    _pick(route, [(value, f"Conta do plano {what}") for value in new])


def _month_of(days: list[date]) -> str:
    if not days:
        return ""
    return Counter(day.strftime("%Y-%m") for day in days).most_common(1)[0][0]


def _route_one(index: int, upload: Any, choices: Choices, company: ClientCompany) -> FileRoute:
    from apps.hub.reconciliation import OfxParseError, ofx_period_mismatch
    from apps.hub.reconciliation_service import ReconciliationError, detect_kind

    name = str(upload.name or "")
    route = FileRoute(index=index, name=name, recognized="Arquivo sem banco e conta")
    content = _content(upload)
    try:
        kind = detect_kind(name, content)
    except ReconciliationError as exc:
        route.error = str(exc)
        return route
    if kind == "ofx":
        try:
            route.identity = ofx_identity(content)
        except OfxParseError as exc:
            route.recognized, route.error = "OFX", str(exc)
            return route
        problem = ofx_period_mismatch(content)
        identity = route.identity
        route.recognized = f"OFX · banco {identity.bank_id} · conta {identity.account_id}"
        route.month = identity.last_month
        if problem:
            route.error = problem
            return route
        _route_identified(route, choices, company)
        return route
    if kind == "pdf":
        sicredi = sicredi_pdf_identity(content)
        if sicredi is not None:
            route.identity = sicredi
            route.recognized = f"PDF do Sicredi · conta {sicredi.account_id}"
            route.month = sicredi.last_month
            _route_identified(route, choices, company)
            return route
        route.asks_month = True
        try:
            from apps.hub.bank_evidence import read_caixa_app_pdf

            cef = read_caixa_app_pdf(content)
        except Exception:  # PDF de outro layout ou com a cadeia de saldos aberta
            cef = None
        if cef is not None:
            route.recognized = "PDF da Caixa Econômica (app)"
            route.month = cef.period_end.strftime("%Y-%m")
            _route_by_name(
                route,
                choices,
                matches=lambda text, account: (
                    _names_bank(text, CEF_BANK)
                    or (account is not None and (account.bank_code or "").lstrip("0") == CEF_BANK)
                ),
                what="da Caixa Econômica",
            )
            return route
        try:
            from apps.hub.multisource.investment import read_investment_pdf

            investment = read_investment_pdf(content)
        except Exception:  # não é o Extrato de Aplicação do Sicredi
            investment = None
        if investment is not None:
            route.recognized = "Extrato de aplicação do Sicredi"
            route.month = _month_of([item.occurred_on for item in investment.movements])
            _route_by_name(
                route, choices, matches=lambda text, _a: _is_investment(text), what="de aplicação"
            )
        return route
    route.asks_month = True
    if kind == "xlsx":
        try:
            from apps.hub.multisource.client_cashbook import read_client_cashbook_xlsx

            cashbook = read_client_cashbook_xlsx(content)
        except Exception:  # planilha fora do formato da D-409
            cashbook = None
        sheet = None
        if cashbook is not None:
            sheet = next(
                (
                    item
                    for item in cashbook.sheets
                    if " ".join(item.name.upper().split()) == "CAIXA"
                ),
                None,
            )
        if sheet is not None:
            route.recognized = "Planilha com aba CAIXA"
            route.month = _month_of([line.occurred_on for line in sheet.lines])
            _route_by_name(
                route,
                choices,
                matches=lambda text, _a: _is_cash(text),
                exact=lambda text: plain(text) == "CAIXA",
                what="do caixa",
            )
    return route


def analyze(company: ClientCompany, uploads: list[Any]) -> tuple[list[FileRoute], Choices]:
    if not uploads:
        raise RoutingError("Selecione ao menos um arquivo.")
    if len(uploads) > MAX_FILES:
        raise RoutingError(f"Envie no máximo {MAX_FILES} arquivos por vez.")
    choices = choices_for(company)
    return [_route_one(i, item, choices, company) for i, item in enumerate(uploads)], choices


def needs_month(route: FileRoute, value: str) -> bool:
    """A conta de banco nova do plano usa o mês quando o arquivo não traz banco e conta."""
    return value.startswith(AUTO_PREFIX) and route.identity is None


def apply_choices(routes: list[FileRoute], choices: Choices, raw: str) -> list[FileRoute]:
    """Confere as escolhas do envio final; o arquivo sem escolha fica com a sugestão."""
    if not raw:  # sem a tabela (sem JavaScript): vale a sugestão de cada arquivo
        raw = json.dumps([{"name": route.name} for route in routes])
    try:
        sent = json.loads(raw)
    except ValueError as exc:
        raise RoutingError("As contas dos arquivos chegaram incompletas; envie de novo.") from exc
    if not isinstance(sent, list) or len(sent) != len(routes):
        raise RoutingError("As contas dos arquivos chegaram incompletas; envie de novo.")
    allowed = choices.values()
    for route, item in zip(routes, sent, strict=True):
        if not isinstance(item, dict) or str(item.get("name") or "") != route.name:
            raise RoutingError("Os arquivos mudaram depois da leitura; envie de novo.")
        value = str(item.get("account") or route.account)
        month = str(item.get("month") or route.month)
        if route.error:
            continue
        if not value:
            route.error = "Escolha a conta deste arquivo."
        elif value not in allowed:
            route.error = "Escolha uma conta da lista."
        elif value.startswith(STATEMENT_PREFIX) and route.identity is None:
            route.error = "A conta do extrato (sem Razão) precisa de um OFX ou PDF do Sicredi."
        elif needs_month(route, value) and not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month):
            route.error = "Informe o mês deste extrato."
        if not route.error:
            route.account, route.month = value, month
    return routes


def preflight(routes: list[FileRoute], uploads: list[Any], company: ClientCompany) -> None:
    """D-303: o OFX vai para uma conta já cadastrada só se for dela; confere antes de tudo."""
    from apps.hub.reconciliation import OfxParseError, parse_ofx, validate_ofx_account

    accounts = {
        str(item.pk): item for item in FinancialAccount.objects.filter(company=company, active=True)
    }
    for route, upload in zip(routes, uploads, strict=True):
        account = accounts.get(route.account)
        if route.error or account is None or route.identity is None:
            continue
        if route.identity.source != "ofx":
            continue
        try:
            validate_ofx_account(
                parse_ofx(_content(upload)),
                organization=company.organization,
                company=company,
                financial_account=account,
            )
        except OfxParseError as exc:
            route.error = str(exc)


def create_plan_account(
    *, company: ClientCompany, chart: Any, actor: Any, request: Any = None
) -> FinancialAccount:
    """D-505 item 4: conta de caixa ou aplicação do plano, chave ``plano:``.

    D-513: quem chama liga a conta ao Razão (``plan_ledger_link.ensure_link``).
    """
    from apps.audit.services import record_event
    from apps.hub.account_auto_link import refuse_foreign_account

    reference = plan_reference(company, chart.account_code)
    refuse_foreign_account(company.organization, company, reference)
    existing = FinancialAccount.objects.filter(
        Q(account_reference=reference)
        | Q(ledger_code=str(chart.account_code), bank_code=PLAN_BANK_LABEL),
        organization=company.organization,
        company=company,
    ).first()
    if existing is not None:
        if not existing.active:
            raise AutoLinkError("Esta conta está inativa nesta empresa; nada foi importado.")
        return existing
    name = str((chart.row or {}).get("account_name_raw") or "Conta do plano").strip()
    account = FinancialAccount.objects.create(
        organization=company.organization,
        company=company,
        name=name[:160],
        bank_code=PLAN_BANK_LABEL,
        account_reference=reference,
        ledger_code=str(chart.account_code),
    )
    record_event(
        action="hub.reconciliation.plan_account_created",
        actor=actor,
        organization=company.organization,
        target=account,
        request=request,
        metadata={
            "decision": "D-505",
            "company_id": str(company.pk),
            "ledger_code": account.ledger_code,
        },
    )
    return account


def identity_for(route: FileRoute) -> StatementIdentity:
    return route.identity if route.identity is not None else plan_identity(month=route.month)

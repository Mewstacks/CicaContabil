"""D-505: leitura dos arquivos antes do envio e envio em lote com a conta de cada arquivo."""

from __future__ import annotations

from typing import Any, cast

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from apps.hub.account_auto_link import (
    AUTO_PREFIX,
    STATEMENT_PREFIX,
    AutoLinkError,
    confirm_statement_months,
    link_from_statement,
    link_statement_only,
)
from apps.hub.forms import ReconciliationUploadForm
from apps.hub.models import ClientCompany, FinancialAccount, ProductModule, ReconciliationSourceFile
from apps.hub.month_company import month_url, parse_month
from apps.hub.plan_ledger_link import ensure_link
from apps.hub.upload_routing import (
    PLAN_ACCOUNT_PREFIX,
    Choices,
    FileRoute,
    RoutingError,
    analyze,
    apply_choices,
    create_plan_account,
    identity_for,
    preflight,
)
from apps.hub.views import office_required
from apps.organizations.models import Organization


class _Refused(Exception):
    pass


def _company(request: HttpRequest, companies: QuerySet[ClientCompany]) -> ClientCompany | None:
    raw = str(request.POST.get("company") or "")
    try:
        return companies.filter(pk=raw).first() if raw else None
    except (ValueError, TypeError):
        return None


def _allowed(request: HttpRequest) -> tuple[dict[str, Any] | None, HttpResponse | None]:
    from apps.hub.direct_use import direct_use_enabled
    from apps.hub.views import _can_manage_reconciliation, _module_page_context, definition

    context, blocked = _module_page_context(request, definition(ProductModule.Code.RECONCILIATION))
    if blocked:
        return None, JsonResponse({"detail": "Acesso negado."}, status=403)
    office = cast(Organization, context["office"])
    if (
        not context["support_can_mutate"]
        or not _can_manage_reconciliation(context)
        or office.is_demo
        or not direct_use_enabled(office)
    ):
        return None, JsonResponse({"detail": "Seu perfil não importa arquivos."}, status=403)
    return context, None


def _payload(routes: list[FileRoute], choices: Choices) -> dict[str, Any]:
    return {
        "files": [route.as_json() for route in routes],
        "options": choices.options(),
        "ready": all(route.account and not route.error for route in routes),
    }


@office_required
@require_http_methods(["POST"])
def reconciliation_upload_identify(request: HttpRequest) -> HttpResponse:
    """Lê os arquivos e devolve a conta sugerida de cada um; nada é gravado (D-505)."""
    context, refused = _allowed(request)
    if refused is not None:
        return refused
    assert context is not None
    company = _company(request, context["companies"])
    if company is None:
        return JsonResponse({"detail": "Escolha a empresa."}, status=400)
    try:
        routes, choices = analyze(company, request.FILES.getlist("files"))
    except RoutingError as exc:
        return JsonResponse({"detail": str(exc)}, status=400)
    return JsonResponse(_payload(routes, choices))


def _route_months(route: FileRoute) -> tuple[str, ...]:
    if route.identity is not None and route.identity.months:
        return route.identity.months
    return (route.month,) if route.month else ()


def _link(
    request: HttpRequest,
    company: ClientCompany,
    companies: QuerySet[ClientCompany],
    routes: list[FileRoute],
    choices: Choices,
) -> tuple[list[FinancialAccount], list[str]]:
    """Cadastra as contas novas escolhidas na tabela; uma falha desfaz tudo (D-505 item 5)."""
    from apps.hub.account_discovery_review import DiscoveryReviewConflict, DiscoveryReviewError
    from apps.hub.reconciliation import OfxParseError

    office = company.organization
    made: dict[str, FinancialAccount] = {}
    created: list[str] = []
    accounts: list[FinancialAccount] = []
    existing = {
        str(item.pk): item for item in FinancialAccount.objects.filter(company=company, active=True)
    }
    for route in routes:
        value = route.account
        try:
            if value in existing:
                account = existing[value]
                ensure_link(  # D-513: conta do plano cadastrada antes, ou mês novo do extrato
                    account,
                    months=_route_months(route),
                    actor=request.user,
                    authorized_companies=companies,
                    request=request,
                )
            elif value in made:
                account = made[value]
                identity = identity_for(route)
                if identity.source != "ofx" and value.startswith(AUTO_PREFIX):
                    confirm_statement_months(
                        office=office,
                        account=account,
                        identity=identity,
                        actor=request.user,
                        authorized_companies=companies,
                        request=request,
                    )
            elif value.startswith(AUTO_PREFIX):
                identity = identity_for(route)
                account = link_from_statement(
                    office=office,
                    company=company,
                    chart_account_id=value[len(AUTO_PREFIX) :],
                    identity=identity,
                    actor=request.user,
                    authorized_companies=companies,
                    request=request,
                )
                if identity.source != "ofx":
                    confirm_statement_months(
                        office=office,
                        account=account,
                        identity=identity,
                        actor=request.user,
                        authorized_companies=companies,
                        request=request,
                    )
                made[value] = account
                created.append(account.name)
            elif value.startswith(PLAN_ACCOUNT_PREFIX):
                chart = choices.chart_rows.get(value)
                if chart is None:
                    raise AutoLinkError("Escolha uma conta da lista.")
                account = create_plan_account(
                    company=company, chart=chart, actor=request.user, request=request
                )
                ensure_link(  # D-513: o Caixa e a aplicação também têm o Razão conferido
                    account,
                    months=_route_months(route),
                    actor=request.user,
                    authorized_companies=companies,
                    request=request,
                )
                made[value] = account
                created.append(account.name)
            elif value.startswith(STATEMENT_PREFIX):
                assert route.identity is not None
                account = link_statement_only(
                    office=office,
                    company=company,
                    identity=route.identity,
                    actor=request.user,
                    request=request,
                )
                made[value] = account
                created.append(account.name)
            else:
                raise AutoLinkError("Escolha uma conta da lista.")
        except PermissionDenied:
            route.error = "Seu acesso mudou. Solicite revisão ao responsável."
            raise _Refused from None
        except (
            AutoLinkError,
            DiscoveryReviewConflict,
            DiscoveryReviewError,
            OfxParseError,
        ) as exc:
            route.error = str(exc) or "Esta conta precisa de revisão antes do vínculo."
            raise _Refused from exc
        accounts.append(account)
    return accounts, created


def _refuse(
    request: HttpRequest,
    context: dict[str, Any],
    office: Organization,
    companies: QuerySet[ClientCompany],
    form: ReconciliationUploadForm,
    routes: list[FileRoute],
) -> HttpResponse:
    from apps.hub.views import _upload_error_page

    for route in routes:
        if route.error:
            form.add_error("files", f"{route.name}: {route.error}")
    form.add_error(None, "Nada foi importado nem cadastrado. Corrija e envie de novo.")
    return _upload_error_page(request, context, office, companies, form)


def batch_upload(
    request: HttpRequest,
    context: dict[str, Any],
    office: Organization,
    companies: QuerySet[ClientCompany],
    form: ReconciliationUploadForm,
    files: list[Any],
) -> HttpResponse:
    """D-505: cada arquivo vai para a conta da tabela; o servidor lê tudo de novo e confere."""
    from apps.hub.views import (
        _import_uploads,
        _ledger_after_upload,
        _report_imports,
        _upload_error_page,
    )

    if not form.is_valid() or not files:
        if not files:
            form.add_error("files", "Selecione ao menos um arquivo.")
        return _upload_error_page(request, context, office, companies, form)
    company = cast(ClientCompany, form.cleaned_data["company"])
    try:
        routes, choices = analyze(company, files)
        apply_choices(routes, choices, str(request.POST.get("file_accounts") or ""))
    except RoutingError as exc:
        form.add_error("files", str(exc))
        return _upload_error_page(request, context, office, companies, form)
    preflight(routes, files, company)
    if any(route.error for route in routes):
        return _refuse(request, context, office, companies, form, routes)
    try:
        with transaction.atomic():
            accounts, created_accounts = _link(request, company, companies, routes, choices)
    except _Refused:
        return _refuse(request, context, office, companies, form, routes)
    if created_accounts:
        from apps.hub.title_auto import schedule_company

        schedule_company(company.pk)  # D-394: títulos das contas novas
        messages.success(
            request,
            "Conta(s) cadastrada(s) pelos extratos: "
            + ", ".join(dict.fromkeys(created_accounts))
            + ".",
        )
    created, duplicates, failures, ofx_sources, manual = _import_uploads(
        request,
        office,
        company,
        files,
        account_for=lambda index, _name, _content: accounts[index],
        origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
    )
    _report_imports(request, created, duplicates, failures, manual)
    seen: set[Any] = set()
    first_url = ""
    for source, content in ofx_sources:
        if source.financial_account_id in seen:
            continue
        seen.add(source.financial_account_id)
        url = _ledger_after_upload(request, source, content, companies)
        first_url = first_url or url
    if len(files) == 1 and first_url:
        return redirect(first_url)
    months = {route.month for route in routes}
    if created and len(months) == 1 and (month := parse_month(months.pop())) is not None:
        return redirect(month_url(company, month))  # D-506 item 6: o lote abre o mês
    if created or duplicates:
        return redirect(f"{reverse('hub:reconciliation')}#processamentos")
    return redirect("hub:reconciliation")

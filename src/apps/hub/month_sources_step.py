"""D-462: passo 3 da linha do tempo do mês — “Outros arquivos do mês”, na página do resultado.

O extrato é o da própria página (os movimentos importados); empresa e competência vêm dele. Os
arquivos são lidos e descartados; fica só o resumo do último envio. Só mostra: não muda a
conferência nem o arquivo do Domínio (D-452).
"""

from __future__ import annotations

import logging
from datetime import date
from typing import Any, cast

from django import forms
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.http import require_http_methods

from apps.accounts.models import User
from apps.audit.services import record_event
from apps.hub.dominio_source_requests import (
    Kind,
    SourceRequestError,
    load_snapshot,
    month_sources,
    request_month_sources,
)
from apps.hub.models import (
    ClientCompany,
    MonthSourcesSummary,
    NormalizedMovement,
    ProductModule,
    ReconciliationSourceFile,
)
from apps.hub.module_catalog import definition
from apps.hub.month_files_depara import (
    RULE_PREFIX,
    create_suggestions,
    discard,
    month_movements,
)
from apps.hub.month_files_depara import rows as depara_rows
from apps.hub.multisource.browser_ocr import parse_scans
from apps.hub.multisource.common import MAX_SOURCE_BYTES, MultisourceError
from apps.hub.multisource.matching import BankLine
from apps.hub.multisource.service import SimulationSources, run_simulation
from apps.hub.multisource.suggested_accounts import chart_for_company
from apps.hub.multisource_views import (
    DOMINIO_POSITIONS,
    FILE_FIELDS,
    _read,
    _sheets,
    _tax_id,
    _view_model,
)
from apps.hub.views import (
    _can_manage_reconciliation,
    _module_page_context,
    office_required,
    refuse,
)
from apps.organizations.models import Organization

logger = logging.getLogger(__name__)
SUMMARY_ACTION = "hub.reconciliation.month_sources_summary"
STEP_FIELDS = tuple(name for name in FILE_FIELDS if name not in {"statement", "ledger"})
ANCHOR = "#outros-arquivos"


class MonthStepForm(forms.Form):
    month = forms.DateField(input_formats=["%Y-%m"], widget=forms.HiddenInput)
    collection = forms.FileField(label=FILE_FIELDS["collection"][1], required=False)
    investment = forms.FileField(label=FILE_FIELDS["investment"][1], required=False)
    loan = forms.FileField(label=FILE_FIELDS["loan"][1], required=False)
    card = forms.FileField(label=FILE_FIELDS["card"][1], required=False)
    receivables = forms.FileField(label=FILE_FIELDS["receivables"][1], required=False)
    payables = forms.FileField(label=FILE_FIELDS["payables"][1], required=False)
    reference_receivables = forms.FileField(
        label=FILE_FIELDS["reference_receivables"][1], required=False
    )
    reference_payables = forms.FileField(label=FILE_FIELDS["reference_payables"][1], required=False)
    cashbook = forms.FileField(label=FILE_FIELDS["cashbook"][1], required=False)
    cashbook_sheet = forms.CharField(
        label="Aba do caixa que corresponde ao extrato",
        initial="SICREDI",
        max_length=60,
        required=False,
    )
    cash_sheets = forms.CharField(
        label="Abas do caixa sem extrato (separe por vírgula)",
        help_text="Ex.: CAIXA, CEF — dinheiro em espécie e contas sem extrato enviado.",
        max_length=200,
        required=False,
    )
    scanned_ocr = forms.CharField(required=False, strip=False, widget=forms.HiddenInput)

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        kwargs.setdefault("label_suffix", "")
        kwargs.setdefault("auto_id", "month-files-%s")
        super().__init__(*args, **kwargs)
        for name in STEP_FIELDS:
            self.fields[name].widget.attrs["accept"] = FILE_FIELDS[name][0]

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        for name in STEP_FIELDS:
            upload = cleaned.get(name)
            if not upload:
                continue
            accept, label = FILE_FIELDS[name]
            if not str(upload.name).lower().endswith(tuple(accept.split(","))):
                self.add_error(name, f"Envie {label.lower()} no formato {accept}.")
            elif upload.size > MAX_SOURCE_BYTES:
                self.add_error(name, f"{label}: arquivo maior que 25 MiB.")
        if cleaned.get("cash_sheets") and not cleaned.get("cashbook"):
            self.add_error("cash_sheets", "Envie o caixa do cliente para usar as abas sem extrato.")
        try:
            cleaned["scans"] = parse_scans(cleaned.get("scanned_ocr") or "")
        except MultisourceError as exc:
            self.add_error(None, str(exc))
        if (
            not self.errors
            and not cleaned["scans"]
            and not any(cleaned.get(name) for name in STEP_FIELDS)
        ):
            self.add_error(None, "Selecione ao menos um arquivo do mês.")
        return cleaned

    def error_text(self) -> str:
        texts = [str(error) for errors in self.errors.values() for error in errors]
        return " ".join(texts) or "Confira os arquivos enviados."


def month_of(context: dict[str, Any]) -> date | None:
    """Competência da página: o início do período da conferência."""
    report = context.get("conference_report") or {}
    start = str(report.get("period_start") or context.get("conference_period_start") or "")
    if len(start) < 7:
        return None
    return date(int(start[:4]), int(start[5:7]), 1)


def _month_end(month: date) -> date:
    following = date(month.year + month.month // 12, month.month % 12 + 1, 1)
    return date.fromordinal(following.toordinal() - 1)


def bank_lines(source: ReconciliationSourceFile, month: date) -> list[BankLine]:
    """Os movimentos importados do extrato, no mês, como linhas do banco da conciliação."""
    movements = (
        source.movements.filter(occurred_on__gte=month, occurred_on__lte=_month_end(month))
        .exclude(amount_cents=0)
        .order_by("occurred_on", "created_at", "pk")
    )
    lines = []
    for index, movement in enumerate(movements, 1):
        sign = -1 if movement.direction == NormalizedMovement.Direction.OUTFLOW else 1
        lines.append(
            BankLine(
                index,
                cast(date, movement.occurred_on),
                sign * abs(movement.amount_cents),
                movement.original_description or movement.description,
                movement.document_number,
            )
        )
    if not lines:
        raise MultisourceError("O extrato desta página não tem movimentos neste mês.")
    return lines


def dominio_positions(
    company: ClientCompany, month: date, skip: set[str]
) -> tuple[dict[str, Any], list[str]]:
    """Posições de títulos que o agente já trouxe do Domínio; devolve também o que falta."""
    from apps.hub.multisource.dominio_sources import position_from_snapshot
    from apps.hub.multisource.title_position import PAYABLE, RECEIVABLE

    jobs = month_sources(company, month)
    positions: dict[str, Any] = {}
    missing = []
    for label, (receivable_name, payable_name) in DOMINIO_POSITIONS.items():
        job = jobs[label]
        names = [
            (name, kind)
            for name, kind in ((receivable_name, RECEIVABLE), (payable_name, PAYABLE))
            if name not in skip
        ]
        if not names:
            continue
        if job is None or job.state != "captured":
            missing.append(label)
            continue
        try:
            snapshot = load_snapshot(job)
        except SourceRequestError:
            missing.append(label)
            continue
        for name, kind in names:
            positions[name] = position_from_snapshot(
                snapshot,
                kind,
                company_name=company.name,
                company_cnpj=_tax_id(company),
                cut=job.reference_month,
            )
    return positions, missing


def position_status(company: ClientCompany, month: date) -> dict[str, Any]:
    jobs = month_sources(company, month)
    states = [jobs[label] for label in DOMINIO_POSITIONS]
    if all(job is not None and job.state == "captured" for job in states):
        return {"state": "ready", "text": "A posição de títulos do Domínio já está aqui."}
    if any(job is not None and job.state == "queued" for job in states):
        return {
            "state": "waiting",
            "text": "O agente está buscando a posição de títulos do Domínio. Atualize em alguns "
            "minutos, ou envie os .xls de contas a receber e a pagar.",
        }
    return {
        "state": "missing",
        "text": "A posição de títulos do Domínio ainda não foi buscada. Sem ela, ou sem os .xls, "
        "as baixas de títulos não aparecem.",
    }


def _sources(
    form: MonthStepForm, source: ReconciliationSourceFile, month: date
) -> SimulationSources:
    data = form.cleaned_data
    company = source.company
    uploaded = {name for name in STEP_FIELDS if data.get(name)}
    positions, _missing = dominio_positions(company, month, uploaded)
    return SimulationSources(
        statement=b"",
        bank_lines=bank_lines(source, month),
        period_start=month,
        positions=positions,
        collection=_read(data.get("collection")),
        receivables=_read(data.get("receivables")),
        payables=_read(data.get("payables")),
        reference_receivables=_read(data.get("reference_receivables")),
        reference_payables=_read(data.get("reference_payables")),
        cashbook=_read(data.get("cashbook")),
        cashbook_sheet=(data.get("cashbook_sheet") or "SICREDI").strip(),
        cash_sheets=_sheets(data.get("cash_sheets", "")),
        investment=_read(data.get("investment")),
        loans=[content for content in [_read(data.get("loan"))] if content],
        cards=[content for content in [_read(data.get("card"))] if content],
        tax_id=_tax_id(company),
        chart=chart_for_company(company),
        scanned_pages=data.get("scans", []),
        image_reader=_image_reader(source),
    )


def _image_reader(source: ReconciliationSourceFile) -> Any:
    """D-463 item 8: a IA só lê as páginas quando o DE-PARA com IA (D-395) está ligado."""
    from functools import partial

    from apps.hub.depara_ai_auto import ai_enabled
    from apps.hub.multisource.scanned_ai import read_page

    if not ai_enabled(source.organization):
        return None
    return partial(read_page, organization=source.organization, own_tax_id=_tax_id(source.company))


def _files(form: MonthStepForm) -> list[dict[str, str]]:
    files = [
        {"label": FILE_FIELDS[name][1], "name": str(form.cleaned_data[name].name)}
        for name in STEP_FIELDS
        if form.cleaned_data.get(name)
    ]
    pages = sum(scan.pages for scan in form.cleaned_data.get("scans") or [])
    if pages:
        files.append(
            {
                "label": "Escaneados lidos neste computador",
                "name": f"{pages} página{'s' if pages != 1 else ''}",
            }
        )
    return files


def ai_enabled(organization: Any) -> bool:
    from apps.hub.depara_ai_auto import ai_enabled as enabled

    return enabled(organization)


def step_context(
    source: ReconciliationSourceFile, context: dict[str, Any], *, can_write: bool
) -> dict[str, Any]:
    month = month_of(context)
    summary = MonthSourcesSummary.objects.filter(source_file=source).first()
    form = MonthStepForm() if can_write and month else None
    return {
        "month_files_month": f"{month:%Y-%m}" if month else "",
        "multisource_classify_url": reverse("hub:reconciliation-multisource-classify"),
        "multisource_reread_url": reverse("hub:reconciliation-multisource-reread"),
        "month_files_summary": summary,
        "month_files": summary.summary if summary else None,
        "month_files_form": form,
        "month_files_ai": ai_enabled(source.organization),
        "month_files_depara": depara_rows(
            source, list((summary.summary or {}).get("depara_rule_ids") or [])
        )
        if summary
        else [],
        "month_files_can_write": can_write,
        "month_files_url": reverse("hub:reconciliation-source-month-files", args=[source.pk]),
        "month_files_positions": (
            position_status(source.company, month) if form is not None and month else None
        ),
    }


def step_detail(summary: MonthSourcesSummary | None) -> tuple[str, bool]:
    """Texto e situação do passo 3 da linha do tempo."""
    if summary is None:
        return "Falta anexar: francesinha, planilhas, escaneados", False
    data = summary.summary or {}
    statuses = data.get("statuses") or []
    total = int(data.get("total") or 0)
    explained = sum(int(item.get("count") or 0) for item in statuses[:2])
    flagged = int(statuses[2].get("count") or 0) if len(statuses) > 2 else 0
    text = f"{explained} de {total} explicados"
    if flagged:
        text += f" · {flagged} para decidir"
    return text, True


def _back(request: HttpRequest, source: ReconciliationSourceFile) -> str:
    params = {
        key: value
        for key in ("start", "end", "portfolio_return")
        if (value := request.POST.get(key, ""))
    }
    url = reverse("hub:reconciliation-source-review", kwargs={"source_id": source.pk})
    return url + (("?" + urlencode(params)) if params else "") + ANCHOR


@office_required
@require_http_methods(["POST"])
def reconciliation_source_month_files(request: HttpRequest, source_id: str) -> HttpResponse:
    """D-462: lê os outros arquivos do mês contra o extrato desta página e guarda o resumo."""
    from apps.hub.direct_use import direct_use_enabled

    context, blocked = _module_page_context(request, definition(ProductModule.Code.RECONCILIATION))
    if blocked:
        raise Http404
    source = get_object_or_404(
        ReconciliationSourceFile.objects.select_related("company", "financial_account"),
        pk=source_id,
        organization=context["office"],
        company__in=context["companies"],
        origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
    )
    office = cast(Organization, context["office"])
    if (
        not context["support_can_mutate"]
        or not _can_manage_reconciliation(context)
        or office.is_demo
        or not direct_use_enabled(office)
    ):
        return refuse(request, "Seu acesso atual não permite enviar arquivos da conciliação.")
    back = _back(request, source)
    if request.POST.get("action") in {"activate_rule", "discard_rule"}:
        _rule_action(request, source)
        return redirect(back)
    form = MonthStepForm(request.POST, request.FILES)
    if request.POST.get("action") == "request_positions":
        try:
            month = form.fields["month"].clean(request.POST.get("month", ""))
            request_month_sources(
                company=source.company,
                actor=cast(User, request.user),
                month=month,
                request=request,
                kinds=frozenset({Kind.TITLE_POSITION}),
            )
        except (SourceRequestError, forms.ValidationError) as exc:
            messages.error(request, _message(exc))
        else:
            messages.success(
                request,
                "Pedido enviado ao agente: a posição de títulos do Domínio chega em alguns "
                "minutos. Atualize esta página para ver.",
            )
        return redirect(back)
    if not form.is_valid():
        messages.error(request, form.error_text())
        return redirect(back)
    month = form.cleaned_data["month"]
    try:
        output = run_simulation(_sources(form, source, month))
    except MultisourceError as exc:
        messages.error(request, str(exc))
        return redirect(back)
    view = _view_model(output)
    view.pop("suggestions", None)
    try:  # D-463 item 7: o que os arquivos explicam vira sugestão DE-PARA a aprovar
        view["depara_rule_ids"] = create_suggestions(
            source=source,
            movements=month_movements(source, month),
            output=output,
            actor=request.user,
            request=request,
        )
    except Exception:
        logger.exception("Sugestões DE-PARA dos outros arquivos não criadas (%s)", source.pk)
        view["depara_rule_ids"] = []
    files = _files(form)
    summary, _created = MonthSourcesSummary.objects.update_or_create(
        source_file=source,
        defaults={
            "organization": source.organization,
            "company": source.company,
            "month": month,
            "created_by": request.user,
            "files": files,
            "summary": view,
        },
    )
    record_event(
        action=SUMMARY_ACTION,
        actor=request.user,
        organization=source.organization,
        target=summary,
        request=request,
        metadata={
            "decision": "D-462",
            "month": month.isoformat(),
            "files": len(files),
            "movements": view["total"],
        },
    )
    detail, _done = step_detail(summary)
    suggested = len(view["depara_rule_ids"])
    if suggested:
        detail += f"; {suggested} sugest{'ões' if suggested != 1 else 'ão'} para o DE-PARA"
    messages.success(request, f"Outros arquivos de {view['period']} lidos: {detail}.")
    return redirect(back)


def _rule_action(request: HttpRequest, source: ReconciliationSourceFile) -> None:
    """D-463 item 7: ativar (aprovar) ou descartar uma sugestão DE-PARA deste extrato."""
    from apps.hub.depara_rule_activation import set_reconciliation_rule_state
    from apps.hub.models import ReconciliationRule

    summary = MonthSourcesSummary.objects.filter(source_file=source).first()
    allowed = set((summary.summary or {}).get("depara_rule_ids") or []) if summary else set()
    rule_id = str(request.POST.get("rule_id", ""))
    rule = (
        ReconciliationRule.objects.filter(
            pk=rule_id,
            organization=source.organization,
            company=source.company,
            name__startswith=RULE_PREFIX,
        ).first()
        if rule_id in allowed
        else None
    )
    if rule is None:
        messages.error(request, "Sugestão não encontrada. Recarregue a página.")
        return
    try:
        with transaction.atomic():
            if request.POST["action"] == "discard_rule":
                discard(rule=rule, actor=request.user, request=request)
                messages.success(request, "Sugestão descartada.")
                return
            set_reconciliation_rule_state(
                rule=rule,
                actor=cast(User, request.user),
                expected_state=ReconciliationRule.State.DRAFT,
                request=request,
            )
    except (ValueError, PermissionDenied) as exc:
        messages.error(request, str(exc))
        return
    posted = 0
    if source.financial_account is not None:
        from apps.hub.direct_use import post_unbooked

        try:
            posted = post_unbooked(source.financial_account)["posted"]
        except Exception:
            logger.exception("Lançamento após ativar a regra %s não gerado", rule.pk)
    messages.success(
        request,
        "Regra ativada."
        + (
            f" {posted} lançamento{'s' if posted != 1 else ''} pronto"
            f"{'s' if posted != 1 else ''} para o arquivo do Domínio."
            if posted
            else ""
        ),
    )


def _message(exc: Exception) -> str:
    if isinstance(exc, forms.ValidationError):
        return "Competência inválida. Recarregue a página e tente de novo."
    return str(exc)

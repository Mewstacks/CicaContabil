"""D-520: página do DE-PARA completo da empresa na competência."""

from __future__ import annotations

import logging
from typing import Any, cast

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.text import slugify
from django.views.decorators.http import require_http_methods

from apps.accounts.models import User
from apps.hub.models import ClientCompany
from apps.hub.month_company import _context, month_label, month_url
from apps.hub.month_depara import build
from apps.hub.views import office_required

logger = logging.getLogger(__name__)


@office_required
@require_http_methods(["GET", "POST"])
def reconciliation_month_depara(request: HttpRequest, company_id: str, month: str) -> HttpResponse:
    context, _office = _context(request, company_id, month)
    company, start = context["company"], context["month"]
    back = reverse("hub:reconciliation-month-depara", args=[company.pk, f"{start:%Y-%m}"])
    table = build(company, start)
    if request.method == "POST":
        if not context["can_write"]:
            messages.error(request, "Seu acesso atual não permite alterar as regras.")
            return redirect(back)
        _approve(request, company, table)
        return redirect(back)
    if request.GET.get("format") == "pdf" and table["sections"]:  # D-527
        from apps.hub.month_depara_pdf import depara_pdf

        pdf = HttpResponse(
            depara_pdf(company.name, month_label(start), table), content_type="application/pdf"
        )
        name = slugify(company.name)[:60] or "empresa"
        pdf["Content-Disposition"] = f'attachment; filename="de-para-{name}-{start:%Y-%m}.pdf"'
        pdf["Cache-Control"] = "no-store, private"
        pdf["X-Content-Type-Options"] = "nosniff"
        return pdf
    context.update(
        page_title=f"DE-PARA · {company.name}",
        month_label=month_label(start),
        month_page_url=month_url(company, start),
        depara=table,
    )
    response = render(request, "hub/reconciliation_month_depara.html", context)
    response["Cache-Control"] = "no-store, private"
    return response


def _approve(request: HttpRequest, company: ClientCompany, table: dict[str, Any]) -> None:
    """Aprova uma linha da página, ou todas; só vale a regra que a página mostra a aprovar."""
    from apps.hub.depara_approval import approve_draft
    from apps.hub.direct_use import post_unbooked

    wanted = request.POST.get("rule_id", "")
    everything = request.POST.get("action") == "approve_all"
    rules = [rule for rule in table["drafts"] if everything or str(rule.pk) == wanted]
    if not rules:
        messages.error(request, "Esta linha já foi aprovada ou mudou. Confira a tabela.")
        return
    approved, refused = 0, []
    for rule in rules:
        try:
            with transaction.atomic():
                approve_draft(rule=rule, actor=cast(User, request.user), request=request)
            approved += 1
        except (ValueError, PermissionDenied) as exc:
            refused.append(str(exc))
    if approved:
        for section in table["sections"]:  # D-463 item 7: o que falta no Razão já sai lançado
            try:
                post_unbooked(section["account"])
            except Exception:
                logger.exception("Lançamento após aprovar o DE-PARA do mês (%s)", company.pk)
        messages.success(
            request, "Linha aprovada." if approved == 1 else f"Linhas aprovadas: {approved}."
        )
    if refused:
        messages.error(
            request,
            refused[0]
            if len(refused) == 1
            else f"Não aprovadas: {len(refused)}. Confira a conta de cada linha.",
        )

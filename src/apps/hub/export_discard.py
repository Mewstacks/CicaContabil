"""D-511 item 4: descartar um arquivo do Domínio gerado e ainda não importado.

Os lançamentos voltam a “aprovado”: entram no próximo arquivo ou podem ser desfeitos. O arquivo e o
registro continuam guardados, sem download. A CICA não grava nada no Domínio."""

from __future__ import annotations

from typing import Any, cast

from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from apps.audit.services import record_event
from apps.hub.models import (
    AccountingExport,
    AccountingImportReceipt,
    ClientCompany,
    JournalEntry,
    ProductModule,
)
from apps.hub.module_catalog import definition
from apps.hub.views import (
    _can_manage_reconciliation,
    _module_page_context,
    _result_page_target,
    office_required,
    refuse,
)
from apps.organizations.models import Organization

DISCARDED_ACTION = "hub.reconciliation.export_discarded"
LIVE = (AccountingExport.State.READY, AccountingExport.State.CONFIRMED)


class DiscardError(ValueError):
    pass


@transaction.atomic
def discard_export(*, export: AccountingExport, actor: Any, request: Any = None) -> int:
    """Descarta o arquivo e devolve os lançamentos a “aprovado”. Trava na ordem do create_export."""
    Organization.objects.select_for_update(no_key=True).get(pk=export.organization_id)
    ClientCompany.objects.select_for_update().get(
        pk=export.company_id, organization_id=export.organization_id
    )
    export = AccountingExport.objects.select_for_update().get(
        pk=export.pk, organization_id=export.organization_id
    )
    if export.state == AccountingExport.State.CONFIRMED:
        raise DiscardError("Este arquivo já foi importado no Domínio; não dá para descartar.")
    if export.state != AccountingExport.State.READY:
        raise DiscardError("Este arquivo não está mais disponível para descartar.")
    if AccountingImportReceipt.objects.filter(
        Q(export=export) | Q(submitted_export=export)
    ).exists():
        raise DiscardError("Este arquivo tem conferência de importação registrada; não descarte.")
    if export.reexport_of_id or export.reexports.filter(state__in=LIVE).exists():
        raise DiscardError("Este arquivo tem uma cópia gerada; não dá para descartar.")
    count = JournalEntry.objects.filter(
        organization_id=export.organization_id,
        company_id=export.company_id,
        pk__in=export.entry_ids or [],
        state=JournalEntry.State.EXPORTED,
    ).update(state=JournalEntry.State.APPROVED)
    export.state = AccountingExport.State.DISCARDED
    export.save(update_fields=["state", "updated_at"])
    record_event(
        action=DISCARDED_ACTION,
        actor=actor,
        organization=export.organization,
        target=export,
        request=request,
        metadata={
            "decision": "D-511",
            "entries": count,
            "content_hash": export.content_hash[:12],
        },
    )
    return count


@office_required
@require_http_methods(["POST"])
def reconciliation_export_discard(request: HttpRequest, export_id: str) -> HttpResponse:
    context, blocked = _module_page_context(request, definition(ProductModule.Code.RECONCILIATION))
    if blocked:
        return blocked
    export = get_object_or_404(
        AccountingExport.objects.select_related("organization", "company"),
        pk=export_id,
        organization=context["office"],
        company__in=context["companies"],
        target=AccountingExport.Target.DOMINIO,
    )
    office = cast(Organization, context["office"])
    if (
        not context["support_can_mutate"]
        or not _can_manage_reconciliation(context)
        or office.is_demo
    ):
        return refuse(request, "Seu perfil pode consultar, mas não descartar arquivos.")
    try:
        count = discard_export(export=export, actor=request.user, request=request)
    except DiscardError as exc:
        messages.error(request, str(exc))
    else:
        from apps.hub.month_autofile import after_discard

        dropped = after_discard(
            export.company,
            export.period_start.replace(day=1),
            export.period_end,
            request.user,
        )
        back = count - dropped
        text = "Arquivo descartado."
        if dropped:
            text += (
                f" {dropped} que já {'estavam' if dropped != 1 else 'estava'} no Domínio "
                f"{'saíram' if dropped != 1 else 'saiu'}."
            )
        if back > 0:
            text += (
                f" {back} lançamento{'s' if back != 1 else ''} "
                f"volt{'aram' if back != 1 else 'ou'} a ficar sem arquivo. Gere o arquivo de novo "
                "ou envie outros documentos."
            )
        messages.success(request, text)
    if target := _result_page_target(request, request.POST.get("next", "")):
        return redirect(target + "#arquivo-dominio")
    return redirect(f"{reverse('hub:reconciliation')}#exportacoes")

"""D-506: a importação é uma só por empresa e mês.

A página do mês junta os extratos de todas as contas da empresa: os documentos são anexados uma vez
e lidos com cada extrato (a regra da D-493 continua: cada movimento entra pelo extrato da sua
conta), o que falta vai ao arquivo de uma vez e o arquivo do Domínio sai do período do mês, com as
contas todas. A página de cada extrato continua para conferir e decidir item a item.
"""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass, field
from datetime import date
from typing import Any, cast

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Max, Q
from django.db.models.functions import TruncMonth
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from apps.accounts.models import User
from apps.hub.models import (
    AccountingExport,
    ClientCompany,
    MonthSourcesSummary,
    NormalizedMovement,
    ProductModule,
    ReconciliationRun,
    ReconciliationSourceFile,
)
from apps.hub.module_catalog import definition
from apps.hub.views import (
    _can_manage_reconciliation,
    _module_page_context,
    _result_page_target,
    office_required,
)
from apps.organizations.models import Organization

logger = logging.getLogger(__name__)
MONTH_NAMES = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)
GROUPS_PER_PAGE = 10
HELD_TEXT = (
    "O arquivo do Domínio deste mês já foi baixado. Se ele não foi importado no Domínio, "
    "descarte-o no passo 3 e envie os documentos de novo."
)


def month_label(month: date) -> str:
    return f"{MONTH_NAMES[month.month - 1]} de {month.year}"


def parse_month(value: str) -> date | None:
    try:
        year, number = (int(part) for part in str(value).split("-"))
        return date(year, number, 1)
    except (TypeError, ValueError):
        return None


def month_end(month: date) -> date:
    following = date(month.year + month.month // 12, month.month % 12 + 1, 1)
    return date.fromordinal(following.toordinal() - 1)


def month_url(company: Any, month: date) -> str:
    company_id = getattr(company, "pk", company)
    return reverse("hub:reconciliation-month", args=[company_id, f"{month:%Y-%m}"])


def is_dominio(source: ReconciliationSourceFile) -> bool:
    from apps.hub.month_statements import _is_dominio

    return _is_dominio(source)


def statement_files(
    office: Organization, company: ClientCompany, month: date
) -> list[ReconciliationSourceFile]:
    """Os extratos da empresa com movimento válido no mês (de todas as contas), sem os lidos do
    Domínio: são estes que cruzam os documentos do mês (D-493 item 2)."""
    ids = (
        NormalizedMovement.objects.filter(
            organization=office,
            company=company,
            occurred_on__gte=month,
            occurred_on__lte=month_end(month),
            source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
            source_file__financial_account__isnull=False,
            source_file__financial_account__active=True,
        )
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exclude(amount_cents=0)
        .values_list("source_file_id", flat=True)
        .distinct()
    )
    files = (
        ReconciliationSourceFile.objects.filter(pk__in=list(ids))
        .select_related("company", "financial_account", "organization")
        .order_by("financial_account__name", "created_at", "pk")
    )
    return [item for item in files if not is_dominio(item)]


def any_file(office: Organization, company: ClientCompany, month: date) -> Any:
    """Qualquer extrato da empresa com movimento no mês (o do Domínio também)."""
    movement = (
        NormalizedMovement.objects.filter(
            organization=office,
            company=company,
            occurred_on__gte=month,
            occurred_on__lte=month_end(month),
            source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
        )
        .select_related("source_file", "source_file__company")
        .order_by("source_file__created_at")
        .first()
    )
    return movement.source_file if movement is not None else None


@dataclass
class Group:
    company: Any
    month: date | None
    runs: list[Any] = field(default_factory=list)

    def add(self, run: Any) -> None:
        """Cada arquivo uma vez, com o processamento mais recente (a lista vem do mais novo)."""
        if all(item.source_file_id != run.source_file_id for item in self.runs):
            self.runs.append(run)

    @property
    def label(self) -> str:
        return month_label(self.month) if self.month else "Aguardando leitura"

    @property
    def href(self) -> str:
        return month_url(self.company, self.month) if self.month else ""

    @property
    def statements(self) -> int:
        return len({run.source_file_id for run in self.runs if not is_dominio(run.source_file)})

    @property
    def from_dominio(self) -> int:
        return len({run.source_file_id for run in self.runs if is_dominio(run.source_file)})

    @property
    def working(self) -> bool:
        return any(run.state in {"waiting", "processing"} for run in self.runs)


def import_groups(
    *, office: Organization, companies: Any, page_number: Any
) -> tuple[list[Group], Any]:
    """D-506 item 1: a aba Importações por empresa e mês; o que ainda não tem movimento fica em
    “Aguardando leitura”, no topo da primeira página."""
    from django.core.paginator import Paginator

    runs = ReconciliationRun.objects.filter(
        organization=office,
        source_file__company__in=companies,
        source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
    )
    keys = (
        NormalizedMovement.objects.filter(
            organization=office,
            company__in=companies,
            source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
        )
        .annotate(month=TruncMonth("occurred_on"))
        .values("company_id", "month")
        .annotate(last=Max("source_file__created_at"))
        .order_by("-month", "-last", "company_id")
    )
    page = Paginator(keys, GROUPS_PER_PAGE).get_page(page_number)
    wanted = [(row["company_id"], row["month"]) for row in page.object_list]
    groups = {key: None for key in wanted}
    if wanted:
        months = (
            NormalizedMovement.objects.filter(
                organization=office,
                company__in=companies,
                source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
            )
            .filter(
                _any_month(wanted),
            )
            .annotate(month=TruncMonth("occurred_on"))
            .values("source_file_id", "company_id", "month")
            .distinct()
        )
        by_file: dict[Any, list[tuple[Any, date]]] = {}
        for row in months:
            by_file.setdefault(row["source_file_id"], []).append((row["company_id"], row["month"]))
        built: dict[tuple[Any, date], Group] = {}
        for run in (
            runs.filter(source_file_id__in=list(by_file))
            .select_related("source_file", "source_file__company")
            .order_by("-created_at")
        ):
            for key in by_file.get(run.source_file_id, []):
                if key in groups:
                    group = built.setdefault(key, Group(run.source_file.company, _day(key[1])))
                    group.add(run)
        result = [built[key] for key in wanted if key in built]
    else:
        result = []
    if page.number == 1:
        waiting = list(
            runs.annotate(read=Count("source_file__movements"))
            .filter(read=0)
            .select_related("source_file", "source_file__company")
            .order_by("-created_at")[:50]
        )
        pending: dict[Any, Group] = {}
        for run in waiting:
            pending.setdefault(
                run.source_file.company_id, Group(run.source_file.company, None)
            ).add(run)
        result = list(pending.values()) + result
    return result, page


def _day(value: Any) -> date:
    return value.date() if hasattr(value, "date") and callable(value.date) else value


def _any_month(keys: list[tuple[Any, Any]]) -> Q:
    query = Q()
    for company_id, month in keys:
        start = _day(month)
        query |= Q(company_id=company_id, occurred_on__gte=start, occurred_on__lte=month_end(start))
    return query


def shared_reader(organization: Organization, company: ClientCompany) -> Any:
    """D-506 item 3: o leitor de páginas da IA, uma vez por página no envio do mês."""
    from apps.hub.month_sources_step import _image_reader

    probe = type("Probe", (), {"organization": organization, "company": company})()
    reader = _image_reader(cast(ReconciliationSourceFile, probe))
    if reader is None:
        return None
    read: dict[str, Any] = {}

    def once(image: Any, **kwargs: Any) -> Any:
        raw = image if isinstance(image, bytes | bytearray) else repr(image).encode()
        key = hashlib.sha256(bytes(raw)).hexdigest() + repr(sorted(kwargs.items()))
        if key not in read:
            read[key] = reader(image, **kwargs)
        return read[key]

    return once


def _summaries(files: list[ReconciliationSourceFile]) -> dict[Any, MonthSourcesSummary]:
    return {
        summary.source_file_id: summary
        for summary in MonthSourcesSummary.objects.filter(source_file__in=files)
    }


def rows(files: list[ReconciliationSourceFile], month: date) -> list[dict[str, Any]]:
    """D-507: só o que os totais e os avisos do mês usam; a tabela por conta saiu da página."""
    from apps.hub.month_missing import posted_state, without_booked
    from apps.hub.month_sources_step import left_view

    summaries = _summaries(files)
    result = []
    for item in files:
        summary = summaries.get(item.pk)
        current = summary is not None and summary.month == month
        missing = ((summary.summary or {}).get("missing") or {}) if current and summary else {}
        missing = without_booked(item, missing) or {}  # D-513
        left = left_view(item, missing, (summary.summary or {}) if summary else {})  # D-516
        result.append(
            {
                "source": item,
                "account": getattr(item.financial_account, "name", ""),
                "read": current,
                "files": list(summary.files or []) if current and summary else [],
                "error": str(missing.get("error") or ""),
                "pending": len(missing.get("entries") or []),
                "already": len(missing.get("already_entries") or []),
                "left": left["left_count"],
                "missing": left,
                "left_url": reverse("hub:reconciliation-source-month-files", args=[item.pk]),
                "posted": posted_state(missing),
            }
        )
    return result


def attached_files(month_rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    """D-510: os arquivos lidos no mês, uma vez cada (o mesmo envio vale para vários extratos)."""
    unique = {
        (str(item.get("name") or ""), str(item.get("label") or "")): None
        for row in month_rows
        for item in row["files"]
    }
    return [{"name": name, "label": label} for name, label in unique if name]


def file_context(
    office: Organization, company: ClientCompany, month: date, *, can_write: bool
) -> dict[str, Any]:
    """D-512: o passo “Arquivo do Domínio”, igual na página do mês e na de cada extrato."""
    from apps.hub.month_autofile import (
        mark_repeated,
        month_exports,
        unchecked_accounts,
        unfiled_count,
        waiting_accounts,
        was_downloaded,
    )

    files = statement_files(office, company, month)
    month_rows = rows(files, month)
    read = [row["source"] for row in month_rows if row["read"]]
    pending = sum(row["pending"] for row in month_rows if not row["posted"] and not row["error"])
    left = [row for row in month_rows if row["left"] or row["missing"]["decided"]]
    exports: list[dict[str, Any]] = [
        {
            "export": item,
            "count": len(item.entry_ids or []),
            "url": reverse("hub:reconciliation-export-download", args=[item.pk]),
            "discard_url": discard_url(item) if can_write else "",
            "downloaded": was_downloaded(item),
        }
        for item in month_exports(company, month)[:10]
    ]
    mark_repeated(exports)  # D-529
    ready = pending + unfiled_count(company, month)
    latest = exports[0] if exports else None
    in_file = [row["source"] for row in month_rows if row["posted"] or row["pending"]]
    return {
        "month_rows": month_rows,
        "month_file_exports": exports,
        "month_file_ready": ready,
        # O passo só fica feito depois que alguém baixa o arquivo mais novo.
        "month_file_to_download": latest is not None
        and latest["export"].state == AccountingExport.State.READY
        and not latest["downloaded"],
        "month_file_repeated": latest["repeated"] if latest is not None else 0,
        "month_file_waiting": waiting_accounts(read, month) if pending else [],
        "month_file_unchecked": unchecked_accounts(in_file, month),
        "month_file_already": sum(row["already"] for row in month_rows),
        "month_file_left": left,
        "month_file_left_count": sum(row["left"] for row in left),
        "month_file_read": len(read),
        "month_file_errors": sum(1 for row in month_rows if row["read"] and row["error"]),
        "month_file_label": month_label(month),
        "month_file_url": reverse(
            "hub:reconciliation-month-action", args=[company.pk, f"{month:%Y-%m}"]
        ),
        "month_file_can_generate": can_write and _export_allowed(office),
    }


def generate_and_tell(
    request: HttpRequest,
    company: ClientCompany,
    month: date,
    *,
    quiet: bool = False,
    **options: Any,
) -> None:
    """D-512: gera o arquivo do mês e conta o resultado; `quiet` só fala quando algo mudou."""
    from apps.hub.month_autofile import AutoFileError, generate_month_file, result_text

    try:
        result = generate_month_file(
            company=company, month=month, actor=request.user, request=request, **options
        )
    except AutoFileError as exc:
        messages.error(request, f"O arquivo do Domínio não foi gerado. {exc}")
        return
    except Exception:
        logger.exception("Arquivo do mês não gerado (%s, %s)", company.pk, month)
        messages.error(request, "O arquivo do Domínio não foi gerado. Tente de novo no passo 3.")
        return
    if quiet and not result.changed:
        return
    month_rows = rows(statement_files(company.organization, company, month), month)
    level = messages.success if result.state == "file" else messages.info
    level(request, result_text(result, left=sum(row["left"] for row in month_rows)))


def _context(request: HttpRequest, company_id: str, month_text: str) -> tuple[dict[str, Any], Any]:
    context, blocked = _module_page_context(request, definition(ProductModule.Code.RECONCILIATION))
    if blocked:
        raise Http404
    from apps.hub.direct_use import direct_use_enabled

    office = cast(Organization, context["office"])
    month = parse_month(month_text)
    if month is None or not direct_use_enabled(office):
        raise Http404
    company = get_object_or_404(context["companies"], pk=company_id)
    can_write = (
        bool(context["support_can_mutate"])
        and _can_manage_reconciliation(context)
        and not office.is_demo
    )
    context.update(month=month, company=company, can_write=can_write)
    return context, office


@office_required
@require_http_methods(["GET"])
def reconciliation_month(request: HttpRequest, company_id: str, month: str) -> HttpResponse:
    from apps.hub.depara_ai_auto import ai_stopped
    from apps.hub.month_left import account_options
    from apps.hub.month_sources_step import MonthStepForm, ai_enabled, position_status
    from apps.hub.month_statements import month_statements

    context, office = _context(request, company_id, month)
    start = context["month"]
    company = context["company"]
    files = statement_files(office, company, start)
    anchor = files[0] if files else any_file(office, company, start)
    if anchor is None:
        raise Http404
    can_write = context["can_write"]
    url = month_url(company, start)
    context.update(file_context(office, company, start, can_write=can_write))
    month_rows = context["month_rows"]
    exports = context["month_file_exports"]
    wanted = request.GET.get("baixar", "")
    context.update(
        {
            "page_title": f"{company.name} · {month_label(start)}",
            "month_label": month_label(start),
            "month_read": sum(1 for row in month_rows if row["read"]),
            "month_attached": attached_files(month_rows),
            "month_errors": sum(1 for row in month_rows if row["read"] and row["error"]),
            "month_file_page": url,
            "month_auto_download": next(
                (row["url"] for row in exports if str(row["export"].pk) == wanted), ""
            ),
            # partials do passo 1 e do formulário dos documentos (D-493, D-498)
            "conference_source": anchor,
            "month_statements": [
                {**row, "current": False} for row in month_statements(anchor, start)
            ],
            "month_files_can_write": can_write,
            "month_files_url": reverse(
                "hub:reconciliation-month-action", args=[company.pk, f"{start:%Y-%m}"]
            ),
            "month_files_month": f"{start:%Y-%m}",
            "month_files_form": MonthStepForm() if can_write and files else None,
            "month_files": None,
            "month_files_ai": ai_enabled(office),
            "ai_stopped": ai_stopped(office),
            "left_options": account_options(company)
            if can_write and any(row["left"] for row in month_rows)
            else [],
            "month_files_positions": position_status(company, start, request.user)
            if can_write
            else None,
            "multisource_classify_url": reverse("hub:reconciliation-multisource-classify"),
            "multisource_reread_url": reverse("hub:reconciliation-multisource-reread"),
        }
    )
    response = render(request, "hub/reconciliation_month.html", context)
    response["Cache-Control"] = "no-store, private"
    return response


def discard_url(export: AccountingExport) -> str:
    """D-511 item 4: só o arquivo gerado e não importado, sem ser cópia."""
    if export.state != AccountingExport.State.READY or export.reexport_of_id:
        return ""
    return reverse("hub:reconciliation-export-discard", args=[export.pk])


def _export_allowed(office: Organization) -> bool:
    from apps.hub.accounting_import import export_allowed
    from apps.hub.reconciliation_service import get_accounting_export_adapter

    return export_allowed(
        office,
        AccountingExport.Target.DOMINIO,
        get_accounting_export_adapter(AccountingExport.Target.DOMINIO).version,
    )


@office_required
@require_http_methods(["POST"])
def reconciliation_month_action(request: HttpRequest, company_id: str, month: str) -> HttpResponse:
    from apps.hub.month_sources_step import STATEMENT_ACTIONS, _statement_action

    context, office = _context(request, company_id, month)
    start = context["month"]
    company = context["company"]
    back = month_url(company, start)
    if not context["can_write"]:
        messages.error(request, "Seu acesso atual não permite enviar arquivos da conciliação.")
        return redirect(back)
    action = request.POST.get("action", "")
    files = statement_files(office, company, start)
    if action in STATEMENT_ACTIONS:
        item = next(
            (f for f in files if str(f.pk) == request.POST.get("statement_id")), None
        ) or any_file(office, company, start)
        if item is None:
            raise Http404
        return _statement_action(request, item, back)
    if action in {"position_status", "request_positions"}:
        return _positions(request, company, start, back, action)
    if action == "generate":
        from apps.hub.reconciliation_service import DOMINIO_LAYOUTS

        layout = request.POST.get("layout", "")
        generate_and_tell(
            request,
            company,
            start,
            wait=request.POST.get("no_wait") != "1",
            include_already=request.POST.get("include_already") == "1",
            layout=layout if layout in DOMINIO_LAYOUTS else "",
        )
        return redirect(
            (_result_page_target(request, request.POST.get("next", "")) or back)
            + "#arquivo-dominio"
        )
    if _read_all(request, files, office, company, start):
        return redirect(back + "#arquivo-dominio")
    return redirect(back + "#documentos-do-mes")


def _positions(
    request: HttpRequest, company: ClientCompany, start: date, back: str, action: str
) -> HttpResponse:
    from apps.hub.dominio_source_requests import Kind, SourceRequestError, request_month_sources
    from apps.hub.month_sources_step import NOT_FROM_OFFICE, POSITIONS_REQUESTED, position_status

    background = request.headers.get("X-CICA-Background") == "1"
    if action == "position_status":
        return JsonResponse(position_status(company, start, request.user))
    try:
        request_month_sources(
            company=company,
            actor=cast(User, request.user),
            month=start,
            request=request,
            refresh=True,  # D-530: “Atualizar” pede uma leitura nova
            kinds=frozenset({Kind.TITLE_POSITION, Kind.SETTLEMENTS, Kind.ISSUED_NOTES}),
        )
    except (SourceRequestError, PermissionDenied) as exc:
        detail = NOT_FROM_OFFICE if isinstance(exc, PermissionDenied) else str(exc)
        if background:
            return JsonResponse({"detail": detail}, status=400)
        messages.error(request, detail)
        return redirect(back)
    if background:
        return JsonResponse(
            {**position_status(company, start, request.user), "text": POSITIONS_REQUESTED}
        )
    messages.success(request, POSITIONS_REQUESTED)
    return redirect(back)


def _read_all(
    request: HttpRequest,
    files: list[ReconciliationSourceFile],
    office: Organization,
    company: ClientCompany,
    month: date,
) -> bool:
    """D-506 item 3: os documentos do mês lidos com cada extrato, no mesmo envio. D-512: depois da
    leitura, o arquivo do Domínio sai sozinho. Devolve se algum extrato foi lido."""
    from apps.hub.month_autofile import release_for_reading
    from apps.hub.month_sources_step import MonthStepForm, read_month_files
    from apps.hub.multisource.common import MultisourceError

    if not files:
        messages.error(request, "Nenhum extrato do mês para cruzar com os documentos.")
        return False
    form = MonthStepForm(request.POST, request.FILES)
    if not form.is_valid():
        messages.error(request, form.error_text())
        return False
    held = release_for_reading(
        company=company, month=month, files=files, actor=request.user, request=request
    )
    if len(held) == len(files):
        messages.error(request, HELD_TEXT)
        return False
    if held:  # um extrato novo do mês é lido; os do arquivo baixado ficam como estão
        files = [item for item in files if item not in held]
        messages.warning(
            request,
            "Não lidos de novo, porque o arquivo deles já foi baixado: "
            + ", ".join(getattr(item.financial_account, "name", "") for item in held)
            + ".",
        )
    reader = shared_reader(office, company)
    done, failed = [], []
    for item in files:
        name = getattr(item.financial_account, "name", "") or item.original_filename
        try:
            read_month_files(request, item, form, image_reader=reader)
        except MultisourceError as exc:
            failed.append(f"{name}: {exc}")
            continue
        except Exception:
            logger.exception("Documentos do mês não lidos com o extrato %s", item.pk)
            failed.append(f"{name}: não foi possível ler os documentos com este extrato.")
            continue
        done.append(name)
    if done:
        messages.success(
            request,
            f"Documentos do mês lidos com {len(done)} extrato{'s' if len(done) != 1 else ''}: "
            + ", ".join(done)
            + ".",
        )
    for text in failed:
        messages.error(request, text)
    generate_and_tell(request, company, month)
    return bool(done)


__all__ = [
    "import_groups",
    "month_label",
    "month_url",
    "reconciliation_month",
    "reconciliation_month_action",
    "statement_files",
]

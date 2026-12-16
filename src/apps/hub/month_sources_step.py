"""D-462: “Documentos do mês”, o passo 2 da linha do tempo, na página do resultado.

O extrato é o da própria página (os movimentos importados); empresa e competência vêm dele. Os
arquivos são lidos e descartados; fica só o resumo do último envio. D-512: depois da leitura, a
CICA confere com o Domínio e gera o arquivo do mês (`month_autofile`).
"""

from __future__ import annotations

import logging
from datetime import date
from typing import Any, cast

from django import forms
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.http import urlencode
from django.views.decorators.http import require_http_methods

from apps.accounts.models import User
from apps.audit.services import record_event
from apps.hub.dominio_source_requests import (
    Kind,
    SourceRequestError,
    load_snapshot,
    month_issued_notes,
    month_settlements,
    month_sources,
    request_month_sources,
)
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    MonthSourcesSummary,
    NormalizedMovement,
    ProductModule,
    ReconciliationSourceFile,
)
from apps.hub.module_catalog import definition
from apps.hub.month_files_depara import (
    FILE_CONTRA_KEY,
    RULE_PREFIX,
    create_suggestions,
    discard,
    file_contras,
    month_movements,
)
from apps.hub.month_files_depara import rows as depara_rows
from apps.hub.multisource.browser_ocr import parse_scans
from apps.hub.multisource.common import MAX_SOURCE_BYTES, MultisourceError
from apps.hub.multisource.matching import BankLine
from apps.hub.multisource.service import OtherAccount, SimulationSources, run_simulation
from apps.hub.multisource.suggested_accounts import chart_for_company
from apps.hub.multisource_views import (
    DOMINIO_POSITIONS,
    FILE_FIELDS,
    _read,
    _tax_id,
    _view_model,
    cashbook_layout_reader,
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


def is_cash_account(name: str) -> bool:
    """Caixa físico (D-495): o nome começa por “Caixa” e não é a Caixa Econômica."""
    from apps.hub.multisource.client_cashbook import plain

    words = plain(name).upper().split()
    return words[:1] == ["CAIXA"] and "ECONOMICA" not in words


def other_account_movements(
    source: ReconciliationSourceFile, month: date
) -> list[tuple[str, FinancialAccount, list[NormalizedMovement]]]:
    """Os movimentos válidos das outras contas da empresa no mês, com o nome que identifica cada
    conta na rodada e no resumo guardado (D-493 item 2, D-513)."""
    if source.financial_account_id is None:
        return []
    movements = (
        NormalizedMovement.objects.filter(
            organization_id=source.organization_id,
            company_id=source.company_id,
            source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
            financial_account__isnull=False,
            financial_account__active=True,
            occurred_on__gte=month,
            occurred_on__lte=_month_end(month),
        )
        .exclude(financial_account_id=source.financial_account_id)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exclude(amount_cents=0)
        .select_related("financial_account")
        .order_by(
            "financial_account__name", "financial_account_id", "occurred_on", "created_at", "pk"
        )
    )
    grouped: dict[Any, list[NormalizedMovement]] = {}
    for movement in movements:
        grouped.setdefault(movement.financial_account, []).append(movement)
    result = []
    used = {"EXTRATO"}
    for account, items in grouped.items():
        name = " ".join(account.name.split()) or f"Conta {account.pk}"
        if name.upper() in used:
            name = f"{name} ({str(account.pk)[:6]})"
        used.add(name.upper())
        result.append((name, account, items))
    return result


def other_accounts(source: ReconciliationSourceFile, month: date) -> list[OtherAccount]:
    """D-493 item 2: os extratos importados das outras contas da empresa no mês, por conta.

    Valem os movimentos ainda válidos (os substituídos pelo arquivo do banco e os repetidos ficam
    de fora), com o nome da conta como identificação na rodada."""
    result: list[OtherAccount] = []
    for name, account, items in other_account_movements(source, month):
        code = str(account.ledger_code or "").strip()
        lines = [
            BankLine(
                index,
                cast(date, movement.occurred_on),
                (-1 if movement.direction == NormalizedMovement.Direction.OUTFLOW else 1)
                * abs(movement.amount_cents),
                movement.original_description or movement.description,
                movement.document_number,
                account=name,
            )
            for index, movement in enumerate(items, 1)
        ]
        result.append(
            OtherAccount(name, int(code) if code.isdigit() else None, lines, is_cash_account(name))
        )
    return result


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


POSITIONS_REQUESTED = (
    "Pedido enviado. A posição chega em alguns minutos e esta página avisa; os anexos continuam "
    "liberados."
)


NOT_FROM_OFFICE = (
    "Só um usuário do escritório pode pedir agora. A CICA busca a posição sozinha, a cada 2 horas."
)


def position_status(company: ClientCompany, month: date, user: Any) -> dict[str, Any]:
    """D-530: a situação da posição de títulos do Domínio e o botão que cabe nela ("" = nenhum).

    O acesso de suporte não tem vínculo com o escritório e não pode pedir: fica sem o botão."""
    from apps.hub.dominio_source_requests import requester_allowed

    status = _position_status(company, month)
    if status["button"] and not requester_allowed(company, user):
        status["button"] = ""
    return status


def _position_status(company: ClientCompany, month: date) -> dict[str, Any]:
    from apps.hub.direct_use import direct_use_enabled
    from apps.hub.dominio_source_requests import positions_pending

    jobs = month_sources(company, month)
    # D-477: as baixas do mês (D-476) também
    needed = [jobs[label] for label in DOMINIO_POSITIONS] + [month_settlements(company, month)]
    pending = positions_pending(company, month)
    if all(job is not None and job.state == "captured" for job in needed):
        received = min(
            job.completed_at or job.created_at
            for job in (jobs["closing_position"], needed[-1])
            if job is not None
        )
        text = f"Posição de títulos do Domínio de {timezone.localtime(received):%d/%m/%Y, %H:%M}."
        if (
            pending != "queued"
            and month < _month_of(timezone.localdate())
            and (_month_of(timezone.localdate(received)) <= month)
        ):
            text += " Ela foi lida antes de o mês acabar: atualize antes de enviar os documentos."
        notes = month_issued_notes(company, month)  # D-500
        if notes is None or notes.state != "captured":
            text += " As notas emitidas no mês ainda não chegaram."
        if _read_without_position(company, month):
            text += (
                " Os documentos foram lidos antes de ela chegar: envie-os de novo, para a CICA "
                "conferir as baixas."
            )
        if pending == "queued":
            return {
                "state": "updating",
                "text": text + " Uma mais recente está a caminho.",
                "button": "",
            }
        return {"state": "ready", "text": text, "button": "Atualizar"}
    if pending == "queued":
        return {
            "state": "waiting",
            "text": "A CICA está buscando a posição de títulos no Domínio. Espere ela chegar para "
            "enviar os documentos.",
            "button": "",
        }
    automatic = direct_use_enabled(company.organization)
    if automatic and month >= _month_of(timezone.localdate()):
        text = "A posição de títulos do Domínio é buscada sozinha quando o mês terminar."
    elif pending == "failed":
        text = "A posição de títulos do Domínio não pôde ser lida." + (
            " A CICA tenta de novo sozinha." if automatic else ""
        )
    else:
        text = "A posição de títulos do Domínio ainda não foi buscada." + (
            " A CICA busca sozinha nas próximas horas." if automatic else ""
        )
    return {"state": "missing", "text": text, "button": "Buscar agora"}


def _month_of(day: date) -> date:
    return day.replace(day=1)


def _read_without_position(company: ClientCompany, month: date) -> bool:
    """D-530 item 5: algum extrato do mês teve os documentos lidos sem a posição do fim do mês."""
    return any(
        ((summary or {}).get("missing") or {}).get("has_reference") is False
        for summary in MonthSourcesSummary.objects.filter(
            organization=company.organization, company=company, month=month
        ).values_list("summary", flat=True)
    )


def _sources(
    form: MonthStepForm, source: ReconciliationSourceFile, month: date, *, image_reader: Any = None
) -> tuple[SimulationSources, Any]:
    from apps.hub.month_title_position import month_positions

    data = form.cleaned_data
    company = source.company
    uploaded = {name for name in STEP_FIELDS if data.get(name)}
    # D-500: abertura gerada pela CICA (no primeiro mês, a do Domínio) + notas do mês.
    positions, plan = month_positions(company, month, uploaded)
    sources = SimulationSources(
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
        layout_reader=cashbook_layout_reader(source.organization),
        investment=_read(data.get("investment")),
        loans=[content for content in [_read(data.get("loan"))] if content],
        cards=[content for content in [_read(data.get("card"))] if content],
        tax_id=_tax_id(company),
        chart=chart_for_company(company),
        scanned_pages=data.get("scans", []),
        image_reader=image_reader if image_reader is not None else _image_reader(source),
        other_accounts=other_accounts(source, month),  # D-493 item 2
    )
    return sources, plan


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
    for scan in form.cleaned_data.get("scans") or []:  # D-510 item 2: só o nome, sem o PDF
        pages = f"{scan.pages} página{'s' if scan.pages != 1 else ''}"
        files.append({"label": f"Escaneado lido neste computador · {pages}", "name": scan.name})
    return files


def ai_enabled(organization: Any) -> bool:
    from apps.hub.depara_ai_auto import ai_enabled as enabled

    return enabled(organization)


def step_context(
    source: ReconciliationSourceFile, context: dict[str, Any], *, can_write: bool, user: Any
) -> dict[str, Any]:
    month = month_of(context)
    from apps.hub.month_missing import posted_state

    summary = MonthSourcesSummary.objects.filter(source_file=source).first()
    if summary is not None:
        from apps.hub.month_missing import refresh_with_settlements

        try:  # D-477: baixas do mês que chegaram depois da lista guardada
            refresh_with_settlements(summary)
        except Exception:
            logger.exception("Lista do passo 3 não conferida com as baixas (%s)", source.pk)
    form = MonthStepForm() if can_write and month else None
    from apps.hub.depara_ai_auto import ai_stopped
    from apps.hub.flagged_groups import with_groups
    from apps.hub.month_missing import without_booked

    missing = ((summary.summary or {}).get("missing") or None) if summary else None
    missing = without_booked(source, missing)  # D-513
    missing_view = _missing_view(source, missing, (summary.summary or {}) if summary else {})
    from apps.hub.month_left import account_options

    # D-524: a mesma lista traz as outras contas do mês, com o que falta e o que já foi resolvido
    others = [row for row in context.get("month_file_left") or [] if row["source"].pk != source.pk]
    left_count = (missing_view or {}).get("left_count", 0) + sum(row["left"] for row in others)
    views = [missing_view or {}, *(row["missing"] for row in others)]
    listed = frozenset(
        movement
        for view in views
        for row in [*(view.get("left_out") or []), *(view.get("left_income") or [])]
        for movement in row["movements"]
    )
    month_files = (
        with_groups(_with_actions(source, summary_with_rules(summary)), listed) if summary else None
    )
    undecided = left_count + len((month_files or {}).get("flagged") or [])
    from apps.hub.month_company import attached_files

    return {
        "month_files_missing": missing_view,
        "month_files_undecided": undecided,
        "month_files_attached": attached_files(context.get("month_rows") or []),  # D-526
        "month_files_detail": _detail_text(month_files, undecided) if month_files else "",
        "month_files_others": others,
        "month_files_account": getattr(source.financial_account, "name", ""),
        "left_options": account_options(source.company) if can_write and left_count else [],
        "month_files_posted": posted_state(missing),
        "month_files_month": f"{month:%Y-%m}" if month else "",
        "multisource_classify_url": reverse("hub:reconciliation-multisource-classify"),
        "multisource_reread_url": reverse("hub:reconciliation-multisource-reread"),
        "month_files_summary": summary,
        "month_files": month_files,
        "month_files_form": form,
        "month_files_ai": ai_enabled(source.organization),
        "ai_stopped": ai_stopped(source.organization),
        "month_files_depara": depara_rows(
            source, list((summary.summary or {}).get("depara_rule_ids") or [])
        )
        if summary
        else [],
        "month_files_can_write": can_write,
        "month_files_url": reverse("hub:reconciliation-source-month-files", args=[source.pk]),
        "month_files_positions": (
            position_status(source.company, month, user) if form is not None and month else None
        ),
    }


def account_names(source: ReconciliationSourceFile, codes: set[str]) -> dict[str, str]:
    """Nome de cada conta: plano guardado na CICA e, para as demais, o plano do Domínio (D-373)."""
    from apps.hub.models import LedgerAccount

    names = dict(
        LedgerAccount.objects.filter(
            organization_id=source.organization_id, company_id=source.company_id, code__in=codes
        ).values_list("code", "name")
    )
    chart = chart_for_company(source.company) if codes - set(names) else None
    for code in codes - set(names):
        account = chart.by_code.get(code) if chart is not None else None
        if account is not None:
            names[code] = account.name
    return names


def _missing_view(
    source: ReconciliationSourceFile,
    missing: dict[str, Any] | None,
    summary: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """D-471: a lista guardada, com datas e o nome de cada conta do plano."""
    if not missing:
        return None

    entries = list(missing.get("entries") or [])
    already = list(missing.get("already_entries") or [])
    codes = {
        str(code) for entry in entries + already for line in entry["lines"] for code in line[:2]
    }
    names = account_names(source, codes)

    def label(code: Any) -> str:
        name = names.get(str(code), "")
        return f"{code} {name}".strip()

    def shown(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [
            {
                **entry,
                "date": date.fromisoformat(entry["date"]),
                "lines": [
                    {"debit": label(d), "credit": label(c), "amount": _money(int(cents))}
                    for d, c, cents in entry["lines"]
                ],
            }
            for entry in rows
        ]

    return {
        **missing,
        "entries": shown(entries),
        "already_entries": shown(already),
        "with_already": len(entries) + len(already),
        **left_view(source, missing, summary or {}),
    }


def left_view(
    source: ReconciliationSourceFile, missing: dict[str, Any], summary: dict[str, Any]
) -> dict[str, Any]:
    """D-516: “Ficaram de fora” com as contas, e o que a pessoa já resolveu."""
    from apps.hub.models import JournalLine
    from apps.hub.month_left import left_groups

    rows = [] if missing.get("error") else left_groups(source, summary, missing)
    decided = list(missing.get("decided") or [])
    codes: dict[str, dict[str, list[str]]] = {}
    for entry_id, side, code in (
        JournalLine.objects.filter(
            entry_id__in=[item["entry"] for item in decided if item["entry"]]
        )
        .order_by("-amount_cents", "pk")
        .values_list("entry_id", "side", "account_code")
    ):
        codes.setdefault(str(entry_id), {}).setdefault(str(side), []).append(code)
    lines = [line for row in rows for line in (row, *row.get("parts", ()))]
    wanted = {code for line in lines for code in (line["debit"], line["credit"]) if code}
    wanted |= {code for item in codes.values() for side in item.values() for code in side}
    names = account_names(source, wanted) if wanted else {}

    def label(code: str) -> str:
        return f"{code} {names.get(code, '')}".strip()

    def booked(item: dict[str, Any], side: str) -> str:
        return " · ".join(label(code) for code in codes.get(item["entry"], {}).get(side, ()))

    def shown(row: dict[str, Any], day: Any) -> dict[str, Any]:
        return {
            **row,
            "date": date.fromisoformat(str(day)),
            "debit_label": label(row["debit"]),
            "credit_label": label(row["credit"]),
            "parts": [shown(part, day) for part in row.get("parts", ())],
        }

    items = [shown(row, row["date"]) for row in rows]
    return {
        "left_out": [row for row in items if not row["parts"]],
        "left_income": [row for row in items if row["parts"]],  # D-523
        "left_count": len(items),
        "decided": [
            {
                **item,
                "date": date.fromisoformat(item["date"]),
                "debit_label": booked(item, "debit"),
                "credit_label": booked(item, "credit"),
            }
            for item in decided
        ],
    }


def _money(cents: int) -> str:
    from apps.hub.multisource.common import money

    return money(cents)


def summary_with_rules(summary: MonthSourcesSummary) -> dict[str, Any]:
    """D-480: o resumo guardado com as regras DE-PARA ativas aplicadas, sem gravar."""
    from apps.hub.month_rules import with_rules

    data = summary.summary or {}
    try:
        return with_rules(summary.source_file, data) or data
    except Exception:
        logger.exception("Passo 3 sem conferir as regras DE-PARA (%s)", summary.source_file_id)
        return data


def _with_actions(source: ReconciliationSourceFile, data: dict[str, Any]) -> dict[str, Any]:
    """D-489: cada linha de “Para você decidir” com a regra a aprovar e o link para a ficha."""
    from apps.hub.month_rules import with_actions

    return_to = reverse("hub:reconciliation-source-review", kwargs={"source_id": source.pk})
    try:
        return with_actions(source, data, return_to=return_to) or data
    except Exception:
        logger.exception("Passo 3 sem as ações de “Para você decidir” (%s)", source.pk)
        return data


def step_detail(
    summary: MonthSourcesSummary | None, undecided: int | None = None
) -> tuple[str, bool]:
    """Texto e situação do passo 3 da linha do tempo."""
    if summary is None:
        return "Falta anexar: francesinha, planilhas, escaneados", False
    return _detail_text(summary_with_rules(summary), undecided), True


def _detail_text(data: dict[str, Any], undecided: int | None = None) -> str:
    """D-526: com `undecided`, o “para decidir” é o da lista, não o dos movimentos sinalizados."""
    statuses = data.get("statuses") or []
    total = int(data.get("total") or 0)
    # D-480: o último grupo é sempre o sinalizado; antes dele, os explicados (arquivos e regra)
    explained = sum(int(item.get("count") or 0) for item in statuses[:-1])
    flagged = int(statuses[-1].get("count") or 0) if statuses else 0
    if undecided is not None:
        flagged = undecided
    text = f"{explained} de {total} explicados"
    if flagged:
        text += f" · {flagged} para decidir"
    from apps.hub.month_missing import posted_state

    missing = data.get("missing") or {}
    posted = posted_state(missing)
    pending = len(missing.get("entries") or [])
    if posted:
        text += f" · {posted['count']} no arquivo do Domínio"
    elif pending:
        text += f" · {pending} falta{'m' if pending != 1 else ''} no Domínio"
    return text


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
        _follow_file(request, source)
        return redirect(back)
    if request.POST.get("action") == "approve_pending_rule":
        _pending_rule_action(request, source, str(request.POST.get("rule_id", "")))
        _follow_file(request, source)
        return redirect(back.replace(ANCHOR, "#para-voce-decidir"))  # D-514
    if request.POST.get("action", "").startswith("left:"):
        return _left_action(request, source)
    if request.POST.get("action") in STATEMENT_ACTIONS:
        return _statement_action(request, source, back)
    form = MonthStepForm(request.POST, request.FILES)
    background = request.headers.get("X-CICA-Background") == "1"  # D-498: sem recarregar
    if request.POST.get("action") == "position_status":
        try:
            month = form.fields["month"].clean(request.POST.get("month", ""))
        except forms.ValidationError:
            return JsonResponse({"detail": "Competência inválida."}, status=400)
        return JsonResponse(position_status(source.company, month, request.user))
    if request.POST.get("action") == "request_positions":
        try:
            month = form.fields["month"].clean(request.POST.get("month", ""))
            request_month_sources(
                company=source.company,
                actor=cast(User, request.user),
                month=month,
                request=request,
                refresh=True,  # D-530: “Atualizar” pede uma leitura nova
                # D-476 e D-500: as baixas e as notas do mês vêm com a posição
                kinds=frozenset({Kind.TITLE_POSITION, Kind.SETTLEMENTS, Kind.ISSUED_NOTES}),
            )
        except (SourceRequestError, forms.ValidationError, PermissionDenied) as exc:
            detail = NOT_FROM_OFFICE if isinstance(exc, PermissionDenied) else _message(exc)
            if background:
                return JsonResponse({"detail": detail}, status=400)
            messages.error(request, detail)
        else:
            if background:
                return JsonResponse(
                    {
                        **position_status(source.company, month, request.user),
                        "text": POSITIONS_REQUESTED,
                    }
                )
            messages.success(request, POSITIONS_REQUESTED)
        return redirect(back)
    if not form.is_valid():
        messages.error(request, form.error_text())
        return redirect(back)
    from apps.hub.month_autofile import release_for_reading
    from apps.hub.month_company import HELD_TEXT, generate_and_tell

    month = form.cleaned_data["month"]
    previous = MonthSourcesSummary.objects.filter(source_file=source).first()
    if release_for_reading(  # D-512 item 4
        company=source.company,
        month=previous.month if previous is not None else month,
        files=[source],
        actor=request.user,
        request=request,
    ):
        messages.error(request, HELD_TEXT)
        return redirect(back)
    try:
        summary = read_month_files(request, source, form)
    except MultisourceError as exc:
        messages.error(request, str(exc))
        if previous is not None:
            generate_and_tell(request, source.company, previous.month, quiet=True)
        return redirect(back)
    view = summary.summary
    detail, _done = step_detail(summary, undecided=0)  # D-526: a lista diz quantos faltam
    suggested = len(view["depara_rule_ids"])
    if suggested:
        detail += f"; {suggested} sugest{'ões' if suggested != 1 else 'ão'} para o DE-PARA"
    messages.success(request, f"Documentos de {view['period']} lidos: {detail}.")
    generate_and_tell(request, source.company, month)
    return redirect(back.replace(ANCHOR, "#arquivo-dominio"))


def read_month_files(
    request: HttpRequest,
    source: ReconciliationSourceFile,
    form: MonthStepForm,
    *,
    image_reader: Any = None,
) -> MonthSourcesSummary:
    """D-462: lê os outros arquivos do mês contra um extrato e guarda o resumo do passo 3.

    D-506: a página do mês chama esta função para cada extrato, com o mesmo formulário e um
    leitor de páginas compartilhado (a IA lê cada página uma vez só)."""
    from apps.hub.month_missing import build_missing

    month = form.cleaned_data["month"]
    sources, title_plan = _sources(form, source, month, image_reader=image_reader)
    output = run_simulation(sources)
    view = _view_model(output)
    view.pop("suggestions", None)
    movements = month_movements(source, month)
    try:  # D-463 item 7: o que os arquivos explicam vira sugestão DE-PARA a aprovar
        view["depara_rule_ids"] = create_suggestions(
            source=source,
            movements=movements,
            output=output,
            actor=request.user,
            request=request,
        )
    except Exception:
        logger.exception("Sugestões DE-PARA dos outros arquivos não criadas (%s)", source.pk)
        view["depara_rule_ids"] = []
    try:  # D-483: a conta dos arquivos confirma o Razão e confere as regras ativas
        view[FILE_CONTRA_KEY] = file_contras(source=source, movements=movements, output=output)
    except Exception:
        logger.exception("Contas dos outros arquivos não guardadas (%s)", source.pk)
        view[FILE_CONTRA_KEY] = {}
    try:  # D-471: o que falta no Domínio, com as travas contra lançamento em dobro
        view["missing"] = build_missing(output, source, has_reference=_has_reference(sources))
    except Exception:
        logger.exception("Lista do que falta no Domínio não montada (%s)", source.pk)
        view["missing"] = {"error": "Não foi possível montar a lista do que falta no Domínio."}
    from apps.hub.month_left import carry

    carry(source, month, view["missing"])  # D-516
    try:  # D-500: posição gerada pela CICA e conciliação de clientes e fornecedores
        from apps.hub.month_title_position import record_month_position

        view["titles"] = record_month_position(
            source=source, month=month, actor=request.user, output=output, plan=title_plan
        )
    except Exception:
        logger.exception("Posição de títulos do mês não gravada (%s)", source.pk)
        view["titles"] = {"error": "Não foi possível gerar a posição de títulos do mês."}
    view["auto_file"] = True  # D-512: a CICA gera e atualiza o arquivo deste mês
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
    if view[FILE_CONTRA_KEY] and source.financial_account_id:
        from apps.hub.depara_ledger import refresh_ledger_suggestions

        # D-483: o aprendizado do Razão roda de novo no worker com as contas dos arquivos.
        refresh_ledger_suggestions(source.financial_account_id)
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
    return summary


def _left_action(request: HttpRequest, source: ReconciliationSourceFile) -> HttpResponse:
    """D-516: lançar, não lançar ou desfazer uma linha de “Ficaram de fora”."""
    from apps.hub.month_left import LAUNCH, SKIP, LeftOutError, decide, undo
    from apps.hub.views import _result_page_target

    target = _result_page_target(request, request.POST.get("next", "")) or _back(request, source)
    page = target.split("#", 1)[0]
    own = reverse("hub:reconciliation-source-review", args=[source.pk])
    back = page + ("#para-voce-decidir" if page.startswith(own) else f"#ficaram-{source.pk}")
    _prefix, kind, key = [*request.POST["action"].split(":", 2), "", ""][:3]

    def accounts(row_key: str) -> tuple[str, str]:
        return (
            request.POST.get(f"debit-{row_key}", ""),
            request.POST.get(f"credit-{row_key}", ""),
        )

    try:
        if kind == "undo":
            undo(source=source, decision_id=key, actor=request.user, request=request)
            messages.success(request, "Desfeito: a linha voltou para a lista.")
        elif kind == "rule":
            _pending_rule_action(request, source, key)
        elif kind == "all":
            keys = [item for item in request.POST.getlist("row") if all(accounts(item))]
            if not keys:
                raise LeftOutError("Nenhuma linha tem débito e crédito preenchidos.")
            count = decide(
                source=source,
                choices={item: accounts(item) for item in keys},
                kind=LAUNCH,
                actor=request.user,
                request=request,
            )
            messages.success(
                request, f"{count} lançamento{'s' if count != 1 else ''} para o arquivo."
            )
        elif kind in {LAUNCH, SKIP}:
            decide(
                source=source,
                choices={key: accounts(key)},
                parts={item: accounts(item) for item in (f"{key}-income", f"{key}-tax")},
                kind=kind,
                actor=request.user,
                request=request,
            )
            messages.success(
                request,
                "Lançado: vai no arquivo do Domínio." if kind == LAUNCH else "Saiu da lista.",
            )
        else:
            messages.error(request, "Use os botões da linha para lançar ou tirar da lista.")
            return redirect(back)
    except LeftOutError as exc:
        messages.error(request, str(exc))
        return redirect(back)
    _follow_file(request, source)
    return redirect(back)


STATEMENT_ACTIONS = {"remove_statement", "restore_statement", "replace_statement"}


def _statement_action(
    request: HttpRequest, source: ReconciliationSourceFile, back: str
) -> HttpResponse:
    """D-498: retirar, voltar ou substituir um extrato do quadro “Extratos importados no mês”."""
    from apps.hub.month_statements import (
        StatementActionError,
        remove_from_month,
        restore_to_month,
    )

    action = request.POST["action"]
    back = back.replace(ANCHOR, "#month-statements-title")
    try:
        month = forms.DateField(input_formats=["%Y-%m"]).clean(request.POST.get("month", ""))
        if action == "restore_statement":
            item, count = restore_to_month(source, request.POST.get("statement_id", ""), month)
        else:
            item, count = remove_from_month(source, request.POST.get("statement_id", ""), month)
    except (StatementActionError, forms.ValidationError, ValueError) as exc:
        messages.error(request, _message(exc))
        return redirect(back)
    record_event(
        action=f"hub.reconciliation.month_statement_{action.split('_')[0]}",
        actor=request.user,
        organization=source.organization,
        target=item,
        request=request,
        metadata={"decision": "D-498", "month": month.isoformat(), "movements": count},
    )
    label = f"{count} movimento{'s' if count != 1 else ''}"
    if action == "restore_statement":
        messages.success(request, f"{item.original_filename} voltou ao mês: {label}.")
        return redirect(back)
    if action == "replace_statement":
        messages.success(
            request,
            f"{item.original_filename} saiu do mês ({label}). Envie o arquivo novo desta conta.",
        )
        params = {"open_upload": "1", "upload_company": str(item.company_id)}
        if item.financial_account_id:
            params["upload_account"] = str(item.financial_account_id)
        return redirect(reverse("hub:reconciliation") + "?" + urlencode(params))
    messages.success(
        request,
        f"{item.original_filename} saiu do mês: {label} ignorado"
        f"{'s' if count != 1 else ''}. Dá para voltar pelo mesmo quadro.",
    )
    return redirect(back)


def _has_reference(sources: SimulationSources) -> bool:
    """D-471 item 2: há posição de títulos do Domínio do fim do mês (agente ou .xls)."""
    return all(
        sources.positions.get(f"reference_{kind}") is not None
        or bool(getattr(sources, f"reference_{kind}", None))
        for kind in ("receivables", "payables")
    )


def _follow_file(request: HttpRequest, source: ReconciliationSourceFile) -> None:
    """D-512: com a regra aprovada, o que ela lança entra no arquivo do mês que a CICA já gera."""
    from apps.hub.month_autofile import AUTO_KEY
    from apps.hub.month_company import generate_and_tell

    summary = MonthSourcesSummary.objects.filter(source_file=source).first()
    if summary is not None and (summary.summary or {}).get(AUTO_KEY):
        generate_and_tell(request, source.company, summary.month, quiet=True)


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


def _listed_rule_ids(source: ReconciliationSourceFile, summary: MonthSourcesSummary) -> set[str]:
    """D-522: as regras em rascunho que a tabela de “Para você decidir” oferece aprovar."""
    from apps.hub.month_left import left_groups
    from apps.hub.month_missing import without_booked

    data = summary.summary or {}
    missing = without_booked(source, data.get("missing") or None) or {}
    if not missing or missing.get("error"):
        return set()
    return {row["rule_id"] for row in left_groups(source, data, missing) if row.get("rule_id")}


def _pending_rule_action(
    request: HttpRequest, source: ReconciliationSourceFile, rule_id: str
) -> None:
    """D-489 item 1: aprovar, na linha de “Para você decidir”, a regra em rascunho que a resolve."""
    from apps.hub.depara_approval import approve_draft
    from apps.hub.models import ReconciliationRule
    from apps.hub.month_rules import pending_rule_ids

    summary = MonthSourcesSummary.objects.filter(source_file=source).first()
    allowed = (
        pending_rule_ids(source, summary_with_rules(summary)) | _listed_rule_ids(source, summary)
        if summary
        else set()
    )
    rule = (
        ReconciliationRule.objects.filter(
            pk=rule_id, organization=source.organization, company=source.company
        ).first()
        if rule_id in allowed
        else None
    )
    if rule is None:
        messages.error(request, "Esta regra já foi aprovada ou mudou. Recarregue a página.")
        return
    try:
        with transaction.atomic():
            approve_draft(rule=rule, actor=cast(User, request.user), request=request)
    except (ValueError, PermissionDenied) as exc:
        messages.error(request, str(exc))
        return
    posted = 0
    if source.financial_account is not None:
        from apps.hub.direct_use import post_unbooked

        # D-513: a linha aprovada pode ser de outra conta da empresa com extrato no mês
        others = other_account_movements(source, summary.month) if summary is not None else []
        try:  # D-463 item 7: o que falta no Razão já sai lançado pela regra aprovada
            for account in [source.financial_account, *(item[1] for item in others)]:
                posted += post_unbooked(account)["posted"]
        except Exception:
            logger.exception("Lançamento após aprovar a regra %s não gerado", rule.pk)
    messages.success(
        request,
        "Regra aprovada."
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

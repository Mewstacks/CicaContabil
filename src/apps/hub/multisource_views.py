"""Tela “Fechamento do mês” — D-413 (nome sem “simulação” pela D-461), PC-33.

Recebe as fontes do mês, roda a simulação multifontes na própria requisição e mostra o resultado.
Nada é gravado: os arquivos são lidos e descartados; não há lançamento, regra nem exportação.
"""

from __future__ import annotations

import io
import re
import zipfile
from collections import Counter
from datetime import date
from typing import Any, cast

from django import forms
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import UploadedFile
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.accounts.models import User
from apps.hub.dominio_source_requests import (
    SourceRequestError,
    load_snapshot,
    month_sources,
    request_month_sources,
)
from apps.hub.models import ClientCompany, FinancialAccount, ProductModule
from apps.hub.module_catalog import definition
from apps.hub.multisource.browser_ocr import parse_first_pass, parse_scans
from apps.hub.multisource.classify import MAX_FILES as MAX_BULK_FILES
from apps.hub.multisource.classify import Entry, classify
from apps.hub.multisource.common import MAX_SOURCE_BYTES, MultisourceError, money
from apps.hub.multisource.matching import AUTOMATIC, FLAGGED, IDENTIFIED, STATUS_LABELS
from apps.hub.multisource.scanned_documents import pages_to_reread
from apps.hub.multisource.service import SimulationOutput, SimulationSources, run_simulation
from apps.hub.multisource.suggested_accounts import chart_for_company
from apps.hub.title_ui import private_response
from apps.hub.views import _can_manage_reconciliation, _module_page_context, office_required
from apps.organizations.models import Organization

FILE_FIELDS = {
    "statement": (".pdf", "Extrato bancário Sicredi (PDF)"),
    "collection": (".pdf", "Francesinha Sicredi (PDF)"),
    "investment": (".pdf", "Extrato da aplicação Sicredi (PDF)"),
    "loan": (".pdf", "Parcelas do empréstimo Sicredi (PDF)"),
    "card": (".pdf", "Fatura do cartão Sicredi (PDF)"),
    "receivables": (".xls", "Contas a receber do mês anterior (.xls do Domínio)"),
    "payables": (".xls", "Contas a pagar do mês anterior (.xls do Domínio)"),
    "reference_receivables": (".xls", "Contas a receber do próprio mês (para comparar)"),
    "reference_payables": (".xls", "Contas a pagar do próprio mês (para comparar)"),
    "cashbook": (".xlsx", "Caixa do cliente (.xlsx)"),
    "ledger": (".pdf,.csv", "Razão do Domínio (PDF ou CSV)"),
}


class MultisourceCloseForm(forms.Form):
    company = forms.ModelChoiceField(
        queryset=ClientCompany.objects.none(), label="Empresa", empty_label="Escolha a empresa"
    )
    month = forms.DateField(
        label="Competência",
        input_formats=["%Y-%m"],
        required=False,
        widget=forms.DateInput(attrs={"type": "month"}, format="%Y-%m"),
    )
    use_dominio = forms.BooleanField(
        label="Usar o extrato e a posição de títulos trazidos do Domínio", required=False
    )
    statement = forms.FileField(label=FILE_FIELDS["statement"][1], required=False)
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
    ledger = forms.FileField(label=FILE_FIELDS["ledger"][1], required=False)
    # D-443/D-445: arquivo lote 19 do mês para uma empresa de TESTE do Domínio (nunca a real).
    test_company = forms.IntegerField(
        label="Código da empresa de teste no Domínio",
        required=False,
        min_value=1,
        max_value=2_147_483_647,
        help_text="Opcional. O .zip traz os lançamentos do mês para importar só numa empresa de "
        "teste com o mesmo plano de contas. Nunca informe a empresa real.",
    )
    bank_account = forms.IntegerField(
        label="Conta contábil do banco do extrato",
        required=False,
        min_value=1,
        max_value=9_999_999,
        help_text="Em branco, usa a conta vinculada à conta bancária da empresa. Também escolhe a "
        "conta do banco quando o Razão enviado tem todas as contas.",
    )
    confirm_post = forms.BooleanField(
        label="Confirmo que a contadora não lançou nem baixou à mão as contas deste mês",
        required=False,
    )
    # D-434: leitura dos escaneados feita no navegador (TSV por página); o PDF não é enviado.
    scanned_ocr = forms.CharField(required=False, strip=False, widget=forms.HiddenInput)

    def __init__(self, *args: Any, companies: Any, **kwargs: Any) -> None:
        kwargs.setdefault("label_suffix", "")
        super().__init__(*args, **kwargs)
        field = cast(forms.ModelChoiceField, self.fields["company"])  # type: ignore[type-arg]
        field.queryset = companies
        for name, (accept, _label) in FILE_FIELDS.items():
            self.fields[name].widget.attrs["accept"] = accept

    def file_errors(self) -> bool:
        """D-458: abre “Anexar um por um” quando algum campo de arquivo tem erro."""
        return any(name in self.errors for name in FILE_FIELDS)

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        for name, (accept, label) in FILE_FIELDS.items():
            upload = cleaned.get(name)
            if not upload:
                continue
            suffixes = tuple(accept.split(","))
            if not str(upload.name).lower().endswith(suffixes):
                self.add_error(name, f"Envie {label.lower()} no formato {accept}.")
            elif upload.size > MAX_SOURCE_BYTES:
                self.add_error(name, "Arquivo maior que 25 MiB.")
        if cleaned.get("use_dominio"):
            if not cleaned.get("month"):
                self.add_error("month", "Informe a competência para usar as fontes do Domínio.")
        elif not cleaned.get("statement"):
            self.add_error("statement", "Envie o extrato ou use o extrato trazido do Domínio.")
        company, test_company = cleaned.get("company"), cleaned.get("test_company")
        if (
            test_company
            and company
            and str(company.dominio_code or "").strip() == str(test_company)
        ):
            self.add_error("test_company", "Esta é a empresa real. Informe a empresa de teste.")
        if cleaned.get("cash_sheets") and not cleaned.get("cashbook"):
            self.add_error("cash_sheets", "Envie o caixa do cliente para usar as abas sem extrato.")
        try:
            cleaned["scans"] = parse_scans(cleaned.get("scanned_ocr") or "")
        except MultisourceError as exc:
            self.add_error(None, str(exc))
        return cleaned


def _workspace(request: HttpRequest, *, write: bool) -> dict[str, Any]:
    context, blocked = _module_page_context(request, definition(ProductModule.Code.RECONCILIATION))
    if blocked:
        raise Http404
    writable = bool(
        context["support_can_mutate"]
        and _can_manage_reconciliation(context)
        and not cast(Organization, context["office"]).is_demo
    )
    if write and not writable:
        raise PermissionDenied("Seu acesso atual não permite enviar arquivos da conciliação.")
    context.update(
        page_title="Fechamento do mês",
        multisource_can_write=writable,
        multisource_url=reverse("hub:reconciliation-multisource"),
        multisource_reread_url=reverse("hub:reconciliation-multisource-reread"),
        multisource_classify_url=reverse("hub:reconciliation-multisource-classify"),
        multisource_back_url=reverse("hub:reconciliation"),
    )
    return context


def _read(upload: UploadedFile | None) -> bytes | None:
    if not upload:
        return None
    return b"".join(upload.chunks())


def _sheets(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"[,;]", text or "") if part.strip()]


def _tax_id(company: ClientCompany) -> str:
    digits = re.sub(r"\D", "", company.cnpj_masked or "")
    return digits if len(digits) == 14 else ""


DOMINIO_LABELS = {
    "statement": "Extrato importado no Domínio",
    "opening_position": "Posição de títulos na abertura",
    "closing_position": "Posição de títulos no fim do mês",
}
DOMINIO_POSITIONS = {
    "opening_position": ("receivables", "payables"),
    "closing_position": ("reference_receivables", "reference_payables"),
}


def _dominio_inputs(
    company: ClientCompany, month: Any, account: int | None = None
) -> dict[str, Any]:
    """D-432: converte as fontes recebidas do agente; falta de qualquer uma é erro legível."""
    from apps.hub.multisource.dominio_sources import (
        bank_lines_from_statement,
        position_from_snapshot,
    )
    from apps.hub.multisource.title_position import PAYABLE, RECEIVABLE

    jobs = month_sources(company, month)
    snapshots = {}
    for label, job in jobs.items():
        if job is None or job.state != "captured":
            raise MultisourceError(
                f"{DOMINIO_LABELS[label]}: ainda não recebido. "
                "Use “Buscar do Domínio” e aguarde o agente."
            )
        try:
            snapshots[label] = load_snapshot(job)
        except SourceRequestError as exc:
            raise MultisourceError(f"{DOMINIO_LABELS[label]}: {exc}") from exc
    period, lines = bank_lines_from_statement(snapshots["statement"], account=account)
    positions = {}
    for label, (receivable_name, payable_name) in DOMINIO_POSITIONS.items():
        job = jobs[label]
        assert job is not None
        for name, kind in ((receivable_name, RECEIVABLE), (payable_name, PAYABLE)):
            positions[name] = position_from_snapshot(
                snapshots[label],
                kind,
                company_name=company.name,
                company_cnpj=_tax_id(company),
                cut=job.reference_month,
            )
    return {"bank_lines": lines, "period_start": period, "positions": positions}


def _dominio_status(company: ClientCompany | None, month: Any) -> list[dict[str, str]]:
    if company is None or not month:
        return []
    rows = []
    for label, job in month_sources(company, month).items():
        detail = ""
        if job is None:
            state, tone = "Não pedido", "is-muted"
        elif job.state == "captured":
            state, tone = (
                f"Recebido em {timezone.localtime(job.completed_at):%d/%m %H:%M}",
                "is-active",
            )
            result = job.result or {}
            if result.get("kind") == "statement":
                detail = f"{result.get('items', 0)} itens"
            elif result.get("kind") == "title_position":
                detail = (
                    f"{result.get('receivable', {}).get('installments', 0)} parcelas a receber e "
                    f"{result.get('payable', {}).get('installments', 0)} a pagar lidas"
                )
        elif job.state == "queued":
            state = "Em leitura pelo agente" if job.claimed_at else "Aguardando o agente"
            tone = "is-warning"
        elif job.state == "failed":
            state, tone = "Não lido; peça de novo", "is-danger"
        else:
            state, tone = "Fonte fora do contrato; fale com a CICA", "is-danger"
        rows.append(
            {"label": DOMINIO_LABELS[label], "state": state, "tone": tone, "detail": detail}
        )
    return rows


def _bank_account(company: ClientCompany) -> int | None:
    """Conta contábil do banco pela conta bancária vinculada da empresa, se houver uma só."""
    codes = {
        code.strip()
        for code in FinancialAccount.objects.filter(
            organization=company.organization, company=company
        ).values_list("ledger_code", flat=True)
        if code and code.strip().isdigit()
    }
    return int(codes.pop()) if len(codes) == 1 else None


def _month_file_inputs(data: dict[str, Any]) -> dict[str, Any]:
    test_company = data.get("test_company")
    if not test_company:
        return {}
    company = data["company"]
    code = str(company.dominio_code or "").strip()
    return {
        "test_company": test_company,
        "plan_company": int(code) if code.isdigit() else 0,
        "bank_account": data.get("bank_account") or _bank_account(company),
    }


def _carried(data: dict[str, Any]) -> Any:
    """D-445 fase C: a abertura vem do fechamento do CICA no mês anterior (carteira própria)."""
    from apps.hub.month_close import active, carried_position

    company, month = data.get("company"), data.get("month")
    if company is None or month is None or not active(company, month):
        return None
    return carried_position(company, month)


SOURCE_KINDS = {
    "statement": "extrato",
    "collection": "francesinha",
    "investment": "aplicacao",
    "loan": "emprestimo",
    "card": "cartao",
    "receivables": "posicao-receber",
    "payables": "posicao-pagar",
    "reference_receivables": "posicao-receber-mes",
    "reference_payables": "posicao-pagar-mes",
    "cashbook": "caixa",
    "ledger": "razao",
}


def _kept_sources(form: MultisourceCloseForm) -> list[tuple[str, str, bytes]]:
    """D-445 item 4: arquivos do mês guardados com o lançamento; dos escaneados, só a leitura."""
    kept = []
    for field, kind in SOURCE_KINDS.items():
        upload = form.cleaned_data.get(field)
        content = _read(upload)
        if upload is not None and content:
            kept.append((kind, str(upload.name), content))
    scans = form.cleaned_data.get("scanned_ocr") or ""
    if scans:
        kept.append(("escaneados-leitura", "escaneados-leitura.txt", scans.encode("utf-8")))
    return kept


def _post_month(
    request: HttpRequest, context: dict[str, Any], form: MultisourceCloseForm, output: Any
) -> None:
    """D-445 fase C: lança o mês simulado na empresa real (só com data de corte)."""
    from apps.hub.month_close import MonthCloseError, post_month_close, summary_text
    from apps.hub.multisource.month_file import build_month_file

    data = form.cleaned_data
    if not data.get("confirm_post"):
        form.add_error("confirm_post", "Confirme antes de lançar na empresa real.")
        return
    company, month = data["company"], data["month"]
    bank_account = data.get("bank_account") or _bank_account(company)
    if output.suggestions is None or bank_account is None or month is None:
        form.add_error(
            None, "Para lançar o mês, a empresa precisa do plano de contas e da conta do banco."
        )
        return
    from apps.hub.multisource.suggested_accounts import chart_for_company

    month_file = build_month_file(
        output.result,
        output.suggestions,
        chart_for_company(company),
        output.planned or [],
        bank_account=bank_account,
        include_already=False,
    )
    try:
        run = post_month_close(
            company=company,
            month=month,
            output=output,
            month_file=month_file,
            bank_account=bank_account,
            actor=request.user,
            sources=_kept_sources(form),
            request=request,
        )
    except MonthCloseError as exc:
        form.add_error(None, str(exc))
        return
    context["month_close_message"] = f"Mês lançado na empresa real: {summary_text(run)}."


def _month_close_context(company: Any, month: Any) -> dict[str, Any]:
    from apps.hub.month_close import active, cutover, posted_run, summary_text

    if company is None or month is None or not active(company, month):
        return {}
    run = posted_run(company, month)
    return {
        "month_close": {
            "cutover": cutover(company),
            "run": run,
            "summary": summary_text(run) if run else "",
        }
    }


def _sources(form: MultisourceCloseForm) -> SimulationSources:
    data = form.cleaned_data
    ledger = data.get("ledger")
    ledger_bytes = _read(ledger)
    is_csv = bool(ledger) and str(ledger.name).lower().endswith(".csv")
    dominio = (
        _dominio_inputs(
            data["company"],
            data["month"],
            data.get("bank_account") or _bank_account(data["company"]),
        )
        if data.get("use_dominio")
        else {}
    )
    statement = b"" if dominio else _read(data["statement"])
    assert statement is not None
    return SimulationSources(
        **dominio,
        statement=statement,
        collection=_read(data.get("collection")),
        receivables=_read(data.get("receivables")),
        payables=_read(data.get("payables")),
        cashbook=_read(data.get("cashbook")),
        cashbook_sheet=(data.get("cashbook_sheet") or "SICREDI").strip(),
        cash_sheets=_sheets(data.get("cash_sheets", "")),
        reference_receivables=_read(data.get("reference_receivables")),
        reference_payables=_read(data.get("reference_payables")),
        investment=_read(data.get("investment")),
        loans=[content for content in [_read(data.get("loan"))] if content],
        cards=[content for content in [_read(data.get("card"))] if content],
        ledger_pdf=None if is_csv else ledger_bytes,
        ledger_account=(
            data.get("bank_account") or _bank_account(data["company"]) if ledger_bytes else None
        ),
        ledger_csv=ledger_bytes if is_csv else None,
        tax_id=_tax_id(data["company"]),
        chart=chart_for_company(data["company"]),  # D-420: contas sugeridas, a confirmar
        scanned_pages=data.get("scans", []),
        carried=_carried(data),
        **_month_file_inputs(data),
    )


PART_LABELS = {
    "receivable": "Recebimento",
    "payable": "Pagamento",
    "interest": "Juros/multa (a classificar)",
    "nature": "Natureza pelo caixa",
    "document": "Nota/documento",
    "investment": "Aplicação",
    "transfer": "Transferência",
    "loan": "Empréstimo",
    "card": "Fatura do cartão",
}
STATUS_FILTERS = {AUTOMATIC: "automatic", IDENTIFIED: "identified", FLAGGED: "flagged"}
FILTER_LABELS = {AUTOMATIC: "Automáticos", IDENTIFIED: "Identificados", FLAGGED: "Sinalizados"}
ROW_LABELS = {AUTOMATIC: "Automático", IDENTIFIED: "Identificado pelo caixa", FLAGGED: "Sinalizado"}


def _movements(result: Any, suggestions: Any = None) -> list[dict[str, Any]]:
    """D-417: cada movimento com a explicação de como foi baixado, identificado ou sinalizado."""
    rows = []
    for line in sorted(result.lines, key=lambda r: (r.bank.occurred_on, r.bank.account)):
        parts = [
            {
                "kind": PART_LABELS.get(part.kind, part.kind),
                "label": part.label,
                "amount": money(part.amount_cents),
                "source": part.source,
                "suggestion": suggestions.text(part) if suggestions is not None else "",
            }
            for part in line.parts
        ]
        links = []
        if line.collection_items:
            links.append(f"{len(line.collection_items)} título(s) da francesinha")
        if line.cashbook_rows:
            rows_text = ", ".join(str(r) for r in sorted(set(line.cashbook_rows)))
            links.append(f"caixa do cliente, linha(s) {rows_text}")
        rows.append(
            {
                "date": line.bank.occurred_on,
                "date_label": f"{line.bank.occurred_on:%d/%m/%Y}",
                "account": line.bank.account,
                "amount": money(line.bank.amount_cents),
                "description": line.bank.description,
                "status": ROW_LABELS[line.status],
                "filter": STATUS_FILTERS[line.status],
                "tone": {"automatic": "is-active", "identified": "is-muted"}.get(
                    STATUS_FILTERS[line.status], "is-warning"
                ),
                "parts": parts,
                "links": links,
                "reasons": line.reasons,
            }
        )
    return rows


def _view_model(output: SimulationOutput) -> dict[str, Any]:
    result = output.result
    total = len(result.lines)
    statuses = []
    for status, tone in (
        (AUTOMATIC, "is-active"),
        (IDENTIFIED, "is-muted"),
        (FLAGGED, "is-warning"),
    ):
        chosen = [r for r in result.lines if r.status == status]
        statuses.append(
            {
                "label": STATUS_LABELS[status],
                "count": len(chosen),
                "share": f"{(len(chosen) / total * 100 if total else 0):.1f}".replace(".", ","),
                "amount": money(sum(abs(r.bank.amount_cents) for r in chosen)),
                "tone": tone,
            }
        )
    flagged = [
        {
            "account": r.bank.account,
            "date": r.bank.occurred_on,
            "date_label": f"{r.bank.occurred_on:%d/%m/%Y}",
            "amount": money(r.bank.amount_cents),
            "description": r.bank.description,
            "reasons": r.reasons,
        }
        for r in result.lines
        if r.status == FLAGGED
    ]
    parts = Counter(p.kind for r in result.lines for p in r.parts)
    positions = []
    for kind, label in (("receivable", "A receber"), ("payable", "A pagar")):
        keys = [k for k in result.installments if k[0] == kind]
        if keys:
            opening = sum(result.installments[k].balance_cents for k in keys)
            closing = sum(result.closing[k] for k in keys)
            positions.append(
                {
                    "label": label,
                    "opening": money(opening),
                    "settled": money(opening - closing),
                    "closing": money(closing),
                }
            )
    differences = Counter((d.kind, d.outcome) for d in result.differences)
    investment = None
    if result.investment:
        statement = result.investment
        investment = {
            "opening": money(statement.opening_cents),
            "closing": money(statement.closing_cents),
            "income": money(statement.total("income")),
            "income_tax": money(statement.total("income_tax")),
            "matched": sum(1 for r in result.lines for p in r.parts if p.kind == "investment"),
            "unmatched": [
                f"{m.occurred_on:%d/%m/%Y} {'aplicação' if m.kind == 'application' else 'resgate'} "
                f"{money(m.amount_cents)}"
                for m in result.investment_unmatched
            ],
        }
    comparison = None
    if output.comparison:
        from apps.hub.multisource.ledger_comparison import MISSING, OTHER_SPLIT, SAME_SPLIT

        comparison = {
            "rows": [
                (label, output.comparison.count(label))
                for label in (SAME_SPLIT, OTHER_SPLIT, MISSING)
            ],
            "only_ledger": len(output.comparison.only_ledger),
            "accounts": [
                (group, ", ".join(f"{code} ({n})" for code, n in counter.most_common(5)))
                for group, counter in sorted(output.comparison.accounts.items())
            ],
        }
    return {
        "period": output.period_label,
        "total": total,
        "statuses": statuses,
        "flagged": flagged,
        "parts": {
            "receivable": parts.get("receivable", 0),
            "payable": parts.get("payable", 0),
            "interest": parts.get("interest", 0),
            "document": parts.get("document", 0),
            "nature": parts.get("nature", 0),
            "investment": parts.get("investment", 0),
            "transfer": parts.get("transfer", 0),
            "credit": parts.get("loan", 0) + parts.get("card", 0),
        },
        "unmatched_cashbook": len(result.unmatched_cashbook),
        "positions": positions,
        "differences": [
            {"kind": "A receber" if kind == "receivable" else "A pagar", "outcome": o, "count": n}
            for (kind, o), n in sorted(differences.items())
        ],
        "investment": investment,
        "movements": _movements(result, output.suggestions),
        "suggestions": (
            {
                "covered": output.suggestions.covered,
                "parts": output.suggestions.parts,
                "missing_party": output.suggestions.missing_party,
            }
            if output.suggestions is not None
            else None
        ),
        "filters": [
            {"key": STATUS_FILTERS[status], "label": FILTER_LABELS[status], "count": item["count"]}
            for status, item in zip((AUTOMATIC, IDENTIFIED, FLAGGED), statuses, strict=True)
        ],
        "comparison": comparison,
        "warnings": result.warnings,
        "documents": _documents_summary(result) if result.documents else None,
    }


def _documents_summary(result: Any) -> dict[str, int]:
    """D-434: quantos documentos escaneados foram lidos e ligados a um pagamento."""
    payments = [m for m in result.documents if m.document.is_payment]
    return {
        "read": len(result.documents),
        "payments": len(payments),
        "with_amount": sum(1 for m in payments if m.document.amount_cents),
        "matched": sum(1 for m in payments if m.line is not None),
    }


def _zip(output: SimulationOutput) -> HttpResponse:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in output.reports.items():
            archive.writestr(
                name, content if isinstance(content, bytes) else content.encode("utf-8")
            )
    period = output.period_start.strftime("%Y-%m")
    response = HttpResponse(buffer.getvalue(), content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename="simulacao-multifontes-{period}.zip"'
    return private_response(response)


@office_required
@require_http_methods(["GET", "POST"])
def multisource_close(request: HttpRequest) -> HttpResponse:
    context = _workspace(request, write=request.method == "POST")
    form = MultisourceCloseForm(
        request.POST or None, request.FILES or None, companies=context["companies"]
    )
    context["multisource_form"] = form
    from apps.hub.month_close import cutover

    context["month_close_available"] = any(cutover(c) for c in context["companies"])
    status = 200
    if request.method == "POST" and request.POST.get("action") in (
        "request_dominio",
        "refresh_dominio",
    ):
        refresh = request.POST.get("action") == "refresh_dominio"
        return _request_dominio(request, context, form, refresh=refresh)
    if request.method == "POST" and request.POST.get("action") == "undo_month":
        form.is_valid()  # só empresa e competência importam; os arquivos são ignorados
        form.errors.clear()
        status = 200 if _undo_month(request, context, form) else 400
        context.update(
            _month_close_context(form.cleaned_data.get("company"), form.cleaned_data.get("month"))
        )
        return private_response(
            render(request, "hub/reconciliation_multisource.html", context, status=status)
        )
    if request.method == "POST":
        if form.is_valid():
            try:
                output = run_simulation(_sources(form))
            except MultisourceError as exc:
                form.add_error(None, str(exc))
                status = 400
            else:
                if request.POST.get("action") == "zip":
                    return _zip(output)
                if request.POST.get("action") == "post_month":
                    _post_month(request, context, form, output)
                    if form.errors:
                        status = 400
                context["multisource"] = _view_model(output)
                context["multisource_test_company"] = (
                    form.cleaned_data.get("test_company")
                    if "lancamentos-empresa-teste.txt" in output.reports
                    else None
                )
                context["multisource_company"] = form.cleaned_data["company"]
        else:
            status = 400
    if form.is_bound and hasattr(form, "cleaned_data"):
        context.update(
            _month_close_context(form.cleaned_data.get("company"), form.cleaned_data.get("month"))
        )
    if form.is_bound:
        context["dominio_status"] = _dominio_status(
            form.cleaned_data.get("company") if hasattr(form, "cleaned_data") else None,
            form.cleaned_data.get("month") if hasattr(form, "cleaned_data") else None,
        )
    return private_response(
        render(request, "hub/reconciliation_multisource.html", context, status=status)
    )


def _undo_month(request: HttpRequest, context: dict[str, Any], form: MultisourceCloseForm) -> bool:
    from apps.hub.month_close import MonthCloseError, posted_run, undo_month_close

    data = getattr(form, "cleaned_data", {}) or {}
    company, month = data.get("company"), data.get("month")
    run = posted_run(company, month) if company is not None and month is not None else None
    if run is None:
        form.add_error(None, "Não há lançamento do mês para desfazer.")
        return False
    try:
        undo_month_close(run=run, actor=request.user, request=request)
    except MonthCloseError as exc:
        form.add_error(None, str(exc))
        return False
    context["month_close_message"] = "Lançamento do mês desfeito; os lançamentos ficaram inválidos."
    return True


@office_required
@require_http_methods(["POST"])
def multisource_scan_reread(request: HttpRequest) -> HttpResponse:
    """D-434: devolve só as páginas que pedem a segunda leitura (psm 6). Nada é guardado."""
    context = _workspace(request, write=True)
    try:
        if request.GET.get("stage") == "ai":
            # D-463 item 8: páginas que nem a segunda leitura entendeu vão à IA, se ligada.
            from apps.hub.depara_ai_auto import ai_enabled
            from apps.hub.multisource.browser_ocr import MAX_AI_PAGES, parse_both_passes
            from apps.hub.multisource.scanned_documents import pages_for_ai

            first, second = parse_both_passes(request.body)
            pages = pages_for_ai(first, second) if ai_enabled(context["office"]) else []
            return private_response(JsonResponse({"pages": pages[:MAX_AI_PAGES]}))
        first = parse_first_pass(request.body)
    except MultisourceError as exc:
        return private_response(JsonResponse({"detail": str(exc)}, status=400))
    return private_response(JsonResponse({"pages": sorted(pages_to_reread(first))}))


@office_required
@require_http_methods(["POST"])
def multisource_classify(request: HttpRequest) -> HttpResponse:
    """D-458: diz a qual campo vai cada arquivo enviado de uma vez. Nada é guardado.

    Do PDF chega só o texto das primeiras páginas, lido no navegador; o `.xls` chega inteiro.
    """
    _workspace(request, write=True)
    try:
        count = int(request.POST.get("count", ""))
    except ValueError:
        count = -1
    if not 0 < count <= MAX_BULK_FILES:
        return private_response(
            JsonResponse({"detail": f"Envie de 1 a {MAX_BULK_FILES} arquivos."}, status=400)
        )
    month = None
    raw_month = request.POST.get("month", "")
    if re.fullmatch(r"\d{4}-\d{2}", raw_month):
        year, number = (int(part) for part in raw_month.split("-"))
        if 1 <= number <= 12:
            month = date(year, number, 1)
    entries = []
    for index in range(count):
        upload = request.FILES.get(f"file_{index}")
        entries.append(
            Entry(
                index,
                request.POST.get(f"ext_{index}", ""),
                text=request.POST.get(f"text_{index}"),
                content=_read(upload) if upload is not None else None,
            )
        )
    try:
        files = classify(entries, month)
    except MultisourceError as exc:
        return private_response(JsonResponse({"detail": str(exc)}, status=400))
    return private_response(JsonResponse({"files": files}))


def _request_dominio(
    request: HttpRequest,
    context: dict[str, Any],
    form: MultisourceCloseForm,
    *,
    refresh: bool = False,
) -> HttpResponse:
    """D-432: pede ao agente o extrato do mês e as posições de abertura e de fim do mês.

    D-444/D-445: “Buscar de novo” (`refresh`) pede de novo o que já chegou, por exemplo depois
    que a contadora importou o extrato ou fez as baixas do mês."""
    form.is_valid()  # só empresa e competência importam aqui; os arquivos são ignorados
    company = form.cleaned_data.get("company")
    month = form.cleaned_data.get("month")
    status = 200
    if company is None or month is None:
        form.errors.clear()
        if company is None:
            form.add_error("company", "Escolha a empresa.")
        if month is None:
            form.add_error("month", "Informe a competência.")
        status = 400
    else:
        form.errors.clear()
        try:
            jobs = request_month_sources(
                company=company,
                actor=cast(User, request.user),
                month=month,
                request=request,
                refresh=refresh,
            )
        except (SourceRequestError, PermissionDenied) as exc:
            form.add_error(None, str(exc))
            status = 400
        else:
            waiting = sum(1 for job in jobs if job.state == "queued")
            context["dominio_message"] = (
                f"Pedido enviado ao agente: {waiting} fonte{'s' if waiting != 1 else ''} na fila. "
                "O agente busca em até alguns minutos; atualize esta página para ver a situação."
                if waiting
                else "As fontes deste mês já foram recebidas."
            )
        context["dominio_status"] = _dominio_status(company, month)
    return private_response(
        render(request, "hub/reconciliation_multisource.html", context, status=status)
    )

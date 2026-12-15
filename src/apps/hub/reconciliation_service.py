"""Durable, explainable reconciliation intake and accounting services.

This module deliberately keeps parsing, classification and posting separate.  It is
safe for a job to execute more than once: source keys and database constraints are
the final idempotency boundary, not a Celery delivery guarantee.
"""

from __future__ import annotations

import csv
import hashlib
import io
import os
import re
import shutil
import subprocess
import tempfile
import uuid
import zipfile
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from itertools import islice
from pathlib import Path, PurePath
from typing import Any, cast

from celery.exceptions import SoftTimeLimitExceeded
from django.conf import settings
from django.core.files.base import ContentFile
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone

from apps.accounts.models import User
from apps.audit.services import record_event
from apps.hub.models import (
    AccountingExport,
    AccountingPeriod,
    ClientCompany,
    JournalEntry,
    JournalLine,
    MovementReconciliation,
    NormalizedMovement,
    ProductModule,
    ReconciliationDecision,
    ReconciliationLayout,
    ReconciliationRule,
    ReconciliationRun,
    ReconciliationSourceFile,
)
from apps.hub.reconciliation_activities import sync_reconciliation_activity
from apps.hub.reconciliation_bridge import movement_has_ledger_match
from apps.hub.reconciliation_recovery import LEASE_SECONDS
from apps.organizations.models import Organization

MAX_BYTES = 25 * 1024 * 1024
MAX_ROWS = 100_000
MAX_PAGES = 500
OCR_REVIEW_THRESHOLD = 90
SAFE_SUFFIXES = {".ofx": "ofx", ".qfx": "ofx", ".csv": "csv", ".xlsx": "xlsx", ".pdf": "pdf"}
DATE_FORMATS = ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d", "%d/%m/%y")


class ReconciliationError(ValueError):
    pass


@dataclass(frozen=True)
class ExtractedRecord:
    source_key: str
    occurred_on: date | None
    original_date: str
    amount_cents: int
    original_amount: str
    description: str
    document_number: str = ""
    counterparty: str = ""
    source_reference: dict[str, Any] | None = None
    confidence: int = 100
    confidence_details: dict[str, Any] | None = None


def detect_kind(filename: str, content: bytes) -> str:
    suffix = PurePath(filename).suffix.casefold()
    kind = SAFE_SUFFIXES.get(suffix)
    if kind is None:
        raise ReconciliationError("Use OFX, CSV, XLSX ou PDF.")
    if not content or len(content) > MAX_BYTES:
        raise ReconciliationError("Arquivo vazio ou maior que 25 MiB.")
    if kind == "pdf" and not content.startswith(b"%PDF-"):
        raise ReconciliationError("O conteúdo não corresponde a um PDF.")
    if kind == "pdf":
        _validate_pdf(content)
    if kind == "xlsx" and not content.startswith(b"PK"):
        raise ReconciliationError("O conteúdo não corresponde a uma planilha XLSX.")
    if kind == "xlsx":
        _load_xlsx_workbook(content)
    if kind == "ofx" and b"OFX" not in content[:4096].upper():
        raise ReconciliationError("O conteúdo não corresponde a um OFX.")
    if kind == "csv" and b"\x00" in content:
        raise ReconciliationError("CSV contém dados binários inesperados.")
    return kind


def _tesseract_executable() -> str | None:
    """Resolve an explicitly configured binary or the standard local installer path."""
    configured = str(getattr(settings, "RECONCILIATION_TESSERACT_PATH", "") or "").strip()
    candidates = (
        configured,
        shutil.which("tesseract") or "",
        str(Path(os.environ.get("PROGRAMFILES", "")) / "Tesseract-OCR" / "tesseract.exe"),
    )
    return next(
        (candidate for candidate in candidates if candidate and Path(candidate).is_file()), None
    )


def _tesseract_environment() -> dict[str, str]:
    """Pass a private language-data directory to Tesseract when configured."""
    configured = str(getattr(settings, "RECONCILIATION_TESSDATA_PATH", "") or "").strip()
    local_default = Path(os.environ.get("LOCALAPPDATA", "")) / "CICA" / "tessdata"
    language_data = Path(configured) if configured else local_default
    environment = os.environ.copy()
    if language_data.is_dir():
        environment["TESSDATA_PREFIX"] = str(language_data)
    return environment


def local_ocr_available() -> bool:
    """Require both the local executable and Portuguese model before offering OCR."""
    tesseract_path = _tesseract_executable()
    if tesseract_path is None:
        return False
    try:
        result = subprocess.run(  # noqa: S603 - resolved local binary, fixed arguments
            [tesseract_path, "--list-langs"],
            capture_output=True,
            check=False,
            text=True,
            timeout=5,
            env=_tesseract_environment(),
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0 and "por" in {line.strip() for line in result.stdout.splitlines()}


@transaction.atomic
def create_source_file(
    *,
    organization: Organization,
    company: Any,
    filename: str,
    content: bytes,
    origin: str,
    actor: object = None,
    physical_batch: str = "",
    financial_account: Any = None,
    request: object = None,
) -> tuple[ReconciliationSourceFile, ReconciliationRun, bool]:
    if company.organization_id != organization.id:
        raise ReconciliationError("A empresa não pertence ao escritório atual.")
    if financial_account is not None and (
        financial_account.organization_id != organization.id
        or financial_account.company_id != company.id
        or not financial_account.active
    ):
        raise ReconciliationError("A conta financeira não pertence à empresa ou está inativa.")
    kind = detect_kind(filename, content)
    digest = hashlib.sha256(content).hexdigest()
    existing = ReconciliationSourceFile.objects.filter(
        organization=organization, company=company, content_hash=digest
    ).first()
    if existing is not None:
        if financial_account is not None and existing.financial_account_id != financial_account.id:
            raise ReconciliationError(
                "Este arquivo já foi importado para outra conta financeira da empresa."
            )
        run = existing.runs.order_by("-created_at").first()
        if run is None:
            run = ReconciliationRun.objects.create(
                organization=organization,
                source_file=existing,
                created_by=actor if isinstance(actor, User) else None,
            )
        sync_reconciliation_activity(existing.pk)
        return existing, run, False
    if kind == ReconciliationSourceFile.Kind.OFX:
        from apps.hub.reconciliation import (
            OfxParseError,
            claim_ofx_transactions,
            parse_ofx,
            validate_ofx_account,
        )

        try:
            statement = parse_ofx(content)
            validate_ofx_account(
                statement,
                organization=organization,
                company=company,
                financial_account=financial_account,
            )
            claim_ofx_transactions(
                organization=organization, company=company, statement=statement, digest=digest
            )
        except OfxParseError as exc:
            raise ReconciliationError(str(exc)) from exc
    source = ReconciliationSourceFile(
        organization=organization,
        company=company,
        financial_account=financial_account,
        kind=kind,
        origin=origin,
        original_filename=PurePath(filename).name[:255],
        content_hash=digest,
        content_type={
            "ofx": "application/x-ofx",
            "csv": "text/csv",
            "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "pdf": "application/pdf",
        }[kind],
        size_bytes=len(content),
        uploaded_by=actor if isinstance(actor, User) else None,
    )
    source.content.save(source.original_filename, ContentFile(content), save=False)
    try:
        # Keep the uniqueness boundary in PostgreSQL.  The inner transaction is
        # required so an IntegrityError from a simultaneous upload does not mark
        # the outer upload transaction unusable before we can reuse its source.
        with transaction.atomic():
            source.save()
    except IntegrityError:
        # The bytes are staged before the database row so private storage has a
        # deterministic name.  A concurrent request may win the unique hash
        # constraint; remove this losing staged object before reusing its row.
        source.content.delete(save=False)
        existing = ReconciliationSourceFile.objects.filter(
            organization=organization, company=company, content_hash=digest
        ).first()
        if existing is None:
            raise
        run = existing.runs.order_by("-created_at").first()
        if run is None:
            run = ReconciliationRun.objects.create(
                organization=organization,
                source_file=existing,
                created_by=actor if isinstance(actor, User) else None,
            )
        sync_reconciliation_activity(existing.pk)
        return existing, run, False
    layout = _compatible_layout_for_source(source)
    checkpoint: dict[str, Any] = {"physical_batch": physical_batch[:120]}
    if layout is not None:
        checkpoint["layout_selected_automatically"] = True
        checkpoint["layout_name"] = layout.name
        checkpoint["layout_version"] = layout.version
    run = ReconciliationRun.objects.create(
        organization=organization,
        source_file=source,
        layout_version=layout,
        checkpoint=checkpoint,
        created_by=actor if isinstance(actor, User) else None,
    )
    record_event(
        action="hub.reconciliation.source_uploaded",
        actor=actor,
        organization=organization,
        target=source,
        request=request,
        metadata={"kind": kind, "origin": origin, "size_bytes": len(content)},
    )
    sync_reconciliation_activity(source.pk)
    return source, run, True


def _decode_csv(content: bytes) -> str:
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ReconciliationError("Não foi possível identificar o texto do CSV.")


def _parse_date(value: object) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value or "").strip()
    if not text:
        return None
    for pattern in DATE_FORMATS:
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    raise ReconciliationError(f"Data inválida: {text[:40]}")


def _parse_cents(value: object) -> int:
    text = str(value or "").strip().replace("R$", "").replace(" ", "")
    if not text:
        raise ReconciliationError("Valor ausente.")
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".")
    elif "," in text:
        text = text.replace(",", ".")
    try:
        return int((Decimal(text) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except InvalidOperation as exc:
        raise ReconciliationError(f"Valor inválido: {str(value)[:40]}") from exc


def _normalized_header(value: object) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value or "").casefold())


def _auto_mapping(headers: list[str]) -> dict[str, str]:
    aliases = {
        "date": {"data", "date", "dt", "datamovimento", "datapostagem"},
        "amount": {"valor", "amount", "value", "valormovimento"},
        "debit": {"debito", "debitos", "saida", "saidas"},
        "credit": {"credito", "creditos", "entrada", "entradas"},
        "description": {"descricao", "historico", "memo", "description", "narrativa"},
        "document": {"documento", "doc", "numero", "numerodocumento", "referencia"},
        "counterparty": {"contraparte", "favorecido", "fornecedor", "cliente", "beneficiario"},
    }
    normalized = {_normalized_header(header): header for header in headers}
    result: dict[str, str] = {}
    for field, choices in aliases.items():
        for choice in choices:
            if choice in normalized:
                result[field] = normalized[choice]
                break
    return result


def _csv_dialect(text: str) -> type[csv.Dialect]:
    """Detect a dialect, with a deterministic fallback for short bank exports."""
    sample = text[:8192]
    try:
        return csv.Sniffer().sniff(sample, delimiters=";,\t|")
    except csv.Error:
        first_line = next((line for line in text.splitlines() if line.strip()), "")
        delimiter = max((";", ",", "\t", "|"), key=first_line.count)

        class FallbackDialect(csv.excel):
            pass

        FallbackDialect.delimiter = delimiter if first_line.count(delimiter) else ";"
        return FallbackDialect


def _source_bytes(source: ReconciliationSourceFile) -> bytes:
    source.content.open("rb")
    try:
        source.content.seek(0)
        return cast(bytes, source.content.read())
    finally:
        source.content.close()


def _load_xlsx_workbook(content: bytes) -> Any:
    """Open a workbook without exposing archive/parser errors to an operator."""
    from openpyxl import load_workbook  # type: ignore[import-untyped]
    from openpyxl.utils.exceptions import InvalidFileException  # type: ignore[import-untyped]

    try:
        return load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    except (InvalidFileException, KeyError, OSError, ValueError, zipfile.BadZipFile) as exc:
        raise ReconciliationError(
            "Não foi possível abrir a planilha XLSX. Verifique se o arquivo não está corrompido."
        ) from exc


def _validate_pdf(content: bytes) -> None:
    """Reject a malformed or oversized PDF before it becomes a persisted run."""
    try:
        import pdfplumber
    except ImportError:
        # OCR-only installations still need to accept PDFs for their local worker.
        return
    try:
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            if len(pdf.pages) > MAX_PAGES:
                raise ReconciliationError("PDF excede 500 páginas.")
    except ReconciliationError:
        raise
    except Exception as exc:
        raise ReconciliationError(
            "Não foi possível abrir o PDF. Verifique se o arquivo não está corrompido."
        ) from exc


def preview_tabular(source: ReconciliationSourceFile) -> dict[str, Any]:
    content = _source_bytes(source)
    if source.kind == ReconciliationSourceFile.Kind.CSV:
        text = _decode_csv(content)
        dialect = _csv_dialect(text)
        reader = csv.reader(io.StringIO(text), dialect)
        rows = list(islice(reader, 51))
        headers = [str(item).strip() for item in rows[0]] if rows else []
        return {
            "headers": headers,
            "rows": rows[1:],
            "mapping": _auto_mapping(headers),
            "signature": _signature(headers),
        }
    if source.kind == ReconciliationSourceFile.Kind.XLSX:
        workbook = _load_xlsx_workbook(content)
        worksheet = workbook.active
        rows = list(worksheet.iter_rows(values_only=True, max_row=51))
        headers = [str(item or "").strip() for item in rows[0]] if rows else []
        return {
            "headers": headers,
            "rows": [["" if item is None else str(item) for item in row] for row in rows[1:]],
            "mapping": _auto_mapping(headers),
            "signature": _signature(headers),
            "sheet": worksheet.title,
        }
    raise ReconciliationError("Prévia de mapeamento está disponível para CSV e XLSX.")


def _signature(headers: Iterable[str]) -> str:
    return hashlib.sha256(
        "\x1f".join(_normalized_header(item) for item in headers).encode()
    ).hexdigest()


def _compatible_layout_for_source(
    source: ReconciliationSourceFile,
) -> ReconciliationLayout | None:
    """Return the sole active layout with the same tabular structure.

    Layouts are a convenience, never an implicit decision between competing
    interpretations.  A malformed tabular file is still accepted as a source
    so the operator can inspect and map it, but it cannot inherit a layout.
    """
    if source.kind not in {
        ReconciliationSourceFile.Kind.CSV,
        ReconciliationSourceFile.Kind.XLSX,
    }:
        return None
    try:
        signature = preview_tabular(source)["signature"]
    except ReconciliationError:
        return None
    candidates = list(
        ReconciliationLayout.objects.filter(
            organization=source.organization,
            company=source.company,
            kind=source.kind,
            active=True,
            header_signature=signature,
        ).order_by("name", "-version", "-created_at")
    )
    return candidates[0] if len(candidates) == 1 else None


def save_layout(
    *,
    source: ReconciliationSourceFile,
    name: str,
    configuration: dict[str, Any],
    actor: object = None,
) -> ReconciliationLayout:
    preview = preview_tabular(source)
    _validate_tabular_mapping(configuration.get("mapping"), headers=preview["headers"])
    with transaction.atomic():
        previous = (
            ReconciliationLayout.objects.filter(
                organization=source.organization,
                company=source.company,
                kind=source.kind,
                name=name,
            )
            .order_by("-version")
            .first()
        )
        layout = ReconciliationLayout.objects.create(
            organization=source.organization,
            company=source.company,
            kind=source.kind,
            name=name[:120],
            version=(previous.version + 1) if previous else 1,
            header_signature=preview["signature"],
            configuration=configuration,
            created_by=actor if isinstance(actor, User) else None,
        )
        ReconciliationLayout.objects.filter(
            organization=source.organization,
            company=source.company,
            kind=source.kind,
            name=name[:120],
            active=True,
        ).exclude(id=layout.id).update(active=False)
    return layout


def _validate_tabular_mapping(mapping: object, *, headers: Iterable[str]) -> None:
    if not isinstance(mapping, dict):
        raise ReconciliationError("Informe o mapeamento das colunas antes de salvar o layout.")
    allowed_fields = {
        "date",
        "amount",
        "debit",
        "credit",
        "description",
        "document",
        "counterparty",
    }
    unexpected = set(mapping) - allowed_fields
    if unexpected:
        raise ReconciliationError("O mapeamento contém um campo que não é aceito.")
    selected = {
        field: value.strip()
        for field, value in mapping.items()
        if isinstance(value, str) and value.strip()
    }
    if any(not isinstance(value, str) for value in mapping.values()):
        raise ReconciliationError("Cada campo mapeado deve apontar para uma coluna de texto.")
    available_headers = {str(header) for header in headers}
    if any(header not in available_headers for header in selected.values()):
        raise ReconciliationError("O mapeamento contém uma coluna que não existe neste arquivo.")
    if len(set(selected.values())) != len(selected):
        raise ReconciliationError("Uma coluna não pode preencher mais de um campo normalizado.")
    if not selected.get("date") or not selected.get("description"):
        raise ReconciliationError("Mapeie ao menos data e histórico antes de salvar o layout.")
    if not any(selected.get(field) for field in ("amount", "debit", "credit")):
        raise ReconciliationError("Mapeie valor com sinal ou uma coluna de débito/crédito.")


@transaction.atomic
def prepare_run_for_layout(
    *, source: ReconciliationSourceFile, layout: ReconciliationLayout
) -> list[ReconciliationRun]:
    """Attach a validated layout to runs waiting specifically for mapping."""
    if layout.organization_id != source.organization_id or layout.company_id != source.company_id:
        raise ReconciliationError("O layout não pertence à empresa do arquivo.")
    if layout.kind != source.kind:
        raise ReconciliationError("O formato do layout não corresponde ao arquivo.")
    if layout.header_signature != preview_tabular(source)["signature"]:
        raise ReconciliationError("A estrutura do arquivo mudou; revise o mapeamento.")
    runs = list(
        ReconciliationRun.objects.select_for_update()
        .filter(source_file=source)
        .filter(
            Q(state__in=[ReconciliationRun.State.WAITING, ReconciliationRun.State.FAILED])
            | Q(state=ReconciliationRun.State.REVIEW, stage="mapping")
        )
        .order_by("created_at")
    )
    for run in runs:
        run.layout_version = layout
        run.state = ReconciliationRun.State.WAITING
        run.stage = "queued"
        run.errors = []
        run.save(update_fields=["layout_version", "state", "stage", "errors", "updated_at"])
    return runs


def _records_from_tabular(
    source: ReconciliationSourceFile, layout: ReconciliationLayout | None
) -> list[ExtractedRecord]:
    preview = preview_tabular(source)
    mapping = (layout.configuration.get("mapping") if layout else None) or preview["mapping"]
    if not isinstance(mapping, dict) or not mapping.get("date") or not mapping.get("description"):
        raise ReconciliationError("Mapeie ao menos data e histórico antes de processar o arquivo.")
    if layout and layout.header_signature != preview["signature"]:
        raise ReconciliationError("A estrutura do arquivo mudou; revise o mapeamento.")
    rows: Iterable[dict[str, Any]]
    content = _source_bytes(source)
    if source.kind == ReconciliationSourceFile.Kind.CSV:
        text = _decode_csv(content)
        dialect = _csv_dialect(text)
        rows = csv.DictReader(io.StringIO(text), dialect=dialect)
    else:
        workbook = _load_xlsx_workbook(content)
        sheet_name = str(
            (layout.configuration if layout else {}).get("sheet") or workbook.active.title
        )
        worksheet = workbook[sheet_name]
        iterator = worksheet.iter_rows(values_only=True)
        headers = [str(value or "").strip() for value in next(iterator)]
        rows = (dict(zip(headers, row, strict=False)) for row in iterator)
    records: list[ExtractedRecord] = []
    for row_number, row in enumerate(rows, start=2):
        if row_number > MAX_ROWS + 1:
            raise ReconciliationError("Arquivo excede 100.000 linhas.")
        try:
            raw_date = row.get(str(mapping["date"]), "")
            amount_value = (
                row.get(str(mapping.get("amount", "")), "") if mapping.get("amount") else ""
            )
            if not amount_value:
                debit = (
                    _parse_cents(row.get(str(mapping.get("debit", "")), "0"))
                    if mapping.get("debit")
                    else 0
                )
                credit = (
                    _parse_cents(row.get(str(mapping.get("credit", "")), "0"))
                    if mapping.get("credit")
                    else 0
                )
                if debit and credit:
                    raise ReconciliationError("A linha tem débito e crédito simultâneos.")
                amount = credit or -debit
                raw_amount = str(row.get(str(mapping.get("credit" if credit else "debit", "")), ""))
            else:
                amount = _parse_cents(amount_value)
                raw_amount = str(amount_value)
            description = str(row.get(str(mapping["description"]), "")).strip()
            if not description:
                raise ReconciliationError("Histórico ausente.")
            records.append(
                ExtractedRecord(
                    source_key=f"row:{row_number}",
                    occurred_on=_parse_date(raw_date),
                    original_date=str(raw_date),
                    amount_cents=amount,
                    original_amount=raw_amount,
                    description=description,
                    document_number=str(row.get(str(mapping.get("document", "")), "")).strip(),
                    counterparty=str(row.get(str(mapping.get("counterparty", "")), "")).strip(),
                    source_reference={"row": row_number, "sheet": preview.get("sheet", "")},
                )
            )
        except ReconciliationError:
            raise
    return records


CASHBOOK_TAB_LAYOUT = "planilha-caixa-aba-v1"


def cashbook_tab_for(account_name: str, sheet_names: Iterable[str]) -> str:
    """D-495: a aba da planilha da cliente que é o extrato desta conta; vazio se não for única.

    Vale o nome igual (aba CAIXA, conta Caixa) ou o banco da aba (CEF → Caixa Econômica
    Federal, SICREDI → Banco Sicredi). “Caixa” sozinho nunca casa com a Caixa Econômica."""
    from apps.hub.multisource.client_cashbook import plain
    from apps.hub.multisource.suggested_accounts import TAB_ACCOUNTS

    name = " ".join(plain(account_name).upper().split())
    found = []
    for sheet in sheet_names:
        tab = " ".join(plain(sheet).upper().split())
        bank = TAB_ACCOUNTS.get(tab, "")
        if (
            name == tab
            or (bank and (name == bank or bank in name or tab in name.split()))
            or (tab == "CAIXA" and name.split()[:1] == ["CAIXA"] and "ECONOMICA" not in name)
        ):
            found.append(sheet)
    return found[0] if len(found) == 1 else ""


def _records_from_cashbook_tab(
    source: ReconciliationSourceFile,
) -> tuple[list[ExtractedRecord], list[str]] | None:
    """Planilha no formato DATA, HISTÓRICO, ENTRADA e SAÍDA (D-409) com uma aba da conta.

    Devolve também a conferência do saldo linha a linha (D-495 item 1): cada linha em que o
    saldo da planilha difere do saldo anterior mais entradas menos saídas."""
    from apps.hub.multisource.client_cashbook import read_client_cashbook_xlsx
    from apps.hub.multisource.common import MultisourceError

    account = source.financial_account
    if account is None:
        return None
    try:
        cashbook = read_client_cashbook_xlsx(_source_bytes(source))
    except (MultisourceError, ValueError, KeyError, TypeError):
        return None
    tab = cashbook_tab_for(account.name, [sheet.name for sheet in cashbook.sheets])
    # Só o caixa físico: conta de banco tem o extrato do banco, que prevalece (D-494).
    if " ".join(tab.upper().split()) != "CAIXA":
        return None
    sheet = cashbook.sheet(tab)
    alerts = [warning for warning in sheet.warnings if "saldo" in warning.lower()]
    return [
        ExtractedRecord(
            source_key=f"{CASHBOOK_TAB_LAYOUT}:{sheet.name}:{line.row}",
            occurred_on=line.occurred_on,
            original_date=line.occurred_on.isoformat(),
            amount_cents=line.amount_cents,
            original_amount=f"{line.amount_cents / 100:.2f}",
            description=line.history,
            document_number=str(line.refs[0]) if line.refs else "",
            counterparty="",
            source_reference={"row": line.row, "sheet": sheet.name, "layout": CASHBOOK_TAB_LAYOUT},
        )
        for line in sheet.lines
        if line.amount_cents
    ], alerts


def _records_from_ofx(source: ReconciliationSourceFile) -> list[ExtractedRecord]:
    from apps.hub.reconciliation import parse_ofx

    parsed = parse_ofx(_source_bytes(source))
    return [
        ExtractedRecord(
            source_key=f"ofx:{item.external_id}",
            occurred_on=item.occurred_on,
            original_date=item.occurred_on.isoformat(),
            amount_cents=item.amount_cents,
            original_amount=str(Decimal(item.amount_cents) / 100),
            description=item.description,
            source_reference={"fitid": item.external_id, "account": parsed.account_reference},
        )
        for item in parsed.transactions
    ]


INVESTMENT_HISTORY = {
    "application": "APLICACAO",
    "redemption": "RESGATE",
    "income": "RENDIMENTOS",
    "income_tax": "IRRF SOBRE RENDIMENTOS",
    "iof": "IOF SOBRE RESGATE",
}


def _records_from_investment_pdf(content: bytes) -> list[ExtractedRecord] | None:
    """D-498 item 4: Extrato de Aplicação do Sicredi (D-411) enviado como extrato da conta da
    aplicação. A aplicação entra positiva e o resgate negativo, vistos pela aplicação; a cadeia
    de saldos do leitor já foi conferida. None quando o PDF não é esse extrato."""
    from apps.hub.multisource.common import MultisourceError
    from apps.hub.multisource.investment import LAYOUT, SIGN, read_investment_pdf

    try:
        statement = read_investment_pdf(content)
    except MultisourceError as exc:
        if "não é o Extrato de Aplicação" in str(exc) or "ilegível" in str(exc):
            return None
        raise ReconciliationError(str(exc)) from exc
    balance = statement.opening_cents
    records: list[ExtractedRecord] = []
    for item in statement.movements:
        amount = SIGN[item.kind] * item.amount_cents
        balance += amount
        records.append(
            ExtractedRecord(
                source_key=f"{LAYOUT}:{item.line}",
                occurred_on=item.occurred_on,
                original_date=item.occurred_on.isoformat(),
                amount_cents=amount,
                original_amount=str(Decimal(amount) / 100),
                description=INVESTMENT_HISTORY[item.kind],
                source_reference={
                    "line": item.line,
                    "layout": LAYOUT,
                    "kind": item.kind,
                    "reported_balance_cents": balance,
                },
                confidence=100,
                confidence_details={
                    "method": "native_pdf_text",
                    "layout": LAYOUT,
                    "running_balances_valid": True,
                },
            )
        )
    return records


def _records_from_pdf(source: ReconciliationSourceFile) -> list[ExtractedRecord]:
    content = _source_bytes(source)
    if source.origin == ReconciliationSourceFile.Origin.BANK_STATEMENT:
        from apps.hub.bank_evidence import CAIXA_LAYOUT, read_caixa_app_pdf, read_sicredi_pdf

        # D-497: layouts com saldo conferido antes da leitura genérica, linha a linha.
        for layout, reader in (
            ("sicredi-text-v1", read_sicredi_pdf),
            (CAIXA_LAYOUT, read_caixa_app_pdf),
        ):
            statement = reader(content)
            if statement is None:
                continue
            return [
                ExtractedRecord(
                    source_key=f"pdf:{line.reference['page']}:{line.reference['line']}",
                    occurred_on=line.occurred_on,
                    original_date=line.occurred_on.isoformat(),
                    amount_cents=line.amount_cents,
                    original_amount=str(Decimal(line.amount_cents) / 100),
                    description=line.description,
                    document_number=line.document,
                    source_reference=line.reference,
                    confidence=100,
                    confidence_details={
                        "method": "native_pdf_text",
                        "layout": layout,
                        "running_balances_valid": True,
                    },
                )
                for line in statement.lines
            ]
        investment = _records_from_investment_pdf(content)
        if investment is not None:
            return investment
    try:
        import pdfplumber

        with pdfplumber.open(io.BytesIO(content)) as pdf:
            if len(pdf.pages) > MAX_PAGES:
                raise ReconciliationError("PDF excede 500 páginas.")
            records: list[ExtractedRecord] = []
            line_number = 0
            date_pattern = re.compile(r"(\d{2}[/-]\d{2}[/-]\d{2,4})")
            value_pattern = re.compile(
                r"(?<!\d)(-?\s*\d{1,3}(?:\.\d{3})*,\d{2}|-?\s*\d+\.\d{2})(?!\d)"
            )
            for page_number, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                words = page.extract_words() or []
                quality = 100 if text else 0
                for raw_line in text.splitlines():
                    line_number += 1
                    date_match = date_pattern.search(raw_line)
                    amount_match = value_pattern.search(raw_line)
                    if not date_match or not amount_match:
                        continue
                    try:
                        occurred_on = _parse_date(date_match.group(1))
                        amount_cents = _parse_cents(amount_match.group(1))
                    except ReconciliationError:
                        continue
                    description = (
                        raw_line[date_match.end() : amount_match.start()].strip(" -")
                        or raw_line[:180]
                    )
                    matched_words = [
                        word
                        for word in words
                        if str(word.get("text", "")).strip()
                        in {date_match.group(1), amount_match.group(1).strip()}
                    ]
                    source_reference: dict[str, Any] = {
                        "page": page_number,
                        "line": line_number,
                        "word_count": len(words),
                    }
                    if matched_words:
                        source_reference["bbox"] = {
                            "x0": min(float(word["x0"]) for word in matched_words),
                            "top": min(float(word["top"]) for word in matched_words),
                            "x1": max(float(word["x1"]) for word in matched_words),
                            "bottom": max(float(word["bottom"]) for word in matched_words),
                            "unit": "pdf_points",
                        }
                    records.append(
                        ExtractedRecord(
                            source_key=f"pdf:{page_number}:{line_number}",
                            occurred_on=occurred_on,
                            original_date=date_match.group(1),
                            amount_cents=amount_cents,
                            original_amount=amount_match.group(1),
                            description=description[:1000],
                            source_reference=source_reference,
                            confidence=quality,
                            confidence_details={"method": "native_pdf_text", "page": page_number},
                        )
                    )
            if records:
                return records
    except ImportError:
        pass
    return _records_from_scanned_pdf(content)


def _records_from_scanned_pdf(content: bytes) -> list[ExtractedRecord]:
    """Use a locally installed Tesseract only; unavailable OCR remains a review state."""
    tesseract_path = _tesseract_executable()
    if tesseract_path is None or not local_ocr_available():
        return []
    try:
        import pypdfium2  # type: ignore[import-untyped]

        document = pypdfium2.PdfDocument(content)
        if len(document) > MAX_PAGES:
            raise ReconciliationError("PDF excede 500 páginas.")
        records: list[ExtractedRecord] = []
        date_pattern = re.compile(r"(\d{2}[/-]\d{2}[/-]\d{2,4})")
        value_pattern = re.compile(r"(?<!\d)(-?\s*\d{1,3}(?:\.\d{3})*,\d{2}|-?\s*\d+\.\d{2})(?!\d)")
        with tempfile.TemporaryDirectory(prefix="cica-reconciliation-ocr-") as temporary_directory:
            for page_number in range(1, len(document) + 1):
                image_path = PurePath(temporary_directory, f"page-{page_number}.png")
                page = document[page_number - 1]
                page.render(scale=2).to_pil().save(image_path)
                result = subprocess.run(  # noqa: S603 - fixed local binary and private temp file
                    [
                        tesseract_path,
                        str(image_path),
                        "stdout",
                        "-l",
                        "por",
                        "--psm",
                        "6",
                        "-c",
                        "tessedit_create_tsv=1",
                    ],
                    capture_output=True,
                    check=False,
                    text=True,
                    timeout=90,
                    env=_tesseract_environment(),
                )
                if result.returncode:
                    continue
                # TSV columns 2-4 identify block, paragraph and line. Column 5 is
                # the word ordinal, so including it would incorrectly turn every
                # word into an independent OCR "line".
                words: dict[tuple[str, str, str], list[tuple[str, int, int, int, int, int]]] = {}
                for row in result.stdout.splitlines()[1:]:
                    parts = row.split("\t")
                    if len(parts) != 12 or not parts[11].strip():
                        continue
                    try:
                        confidence = max(0, min(100, int(float(parts[10]))))
                        left, top, width, height = (int(value) for value in parts[6:10])
                    except ValueError:
                        continue
                    line_key = (parts[2], parts[3], parts[4])
                    words.setdefault(line_key, []).append(
                        (parts[11], confidence, left, top, width, height)
                    )
                for line_number, values in enumerate(words.values(), start=1):
                    raw_line = " ".join(word for word, *_ in values)
                    date_match = date_pattern.search(raw_line)
                    amount_match = value_pattern.search(raw_line)
                    if not date_match or not amount_match:
                        continue
                    try:
                        occurred_on = _parse_date(date_match.group(1))
                        amount_cents = _parse_cents(amount_match.group(1))
                    except ReconciliationError:
                        continue
                    description = (
                        raw_line[date_match.end() : amount_match.start()].strip(" -")
                        or raw_line[:180]
                    )
                    confidence = round(sum(value[1] for value in values) / len(values))
                    source_reference = {
                        "page": page_number,
                        "ocr_line": line_number,
                        "bbox": {
                            "x0": min(value[2] for value in values),
                            "top": min(value[3] for value in values),
                            "x1": max(value[2] + value[4] for value in values),
                            "bottom": max(value[3] + value[5] for value in values),
                            "unit": "pixels@2x",
                        },
                    }
                    records.append(
                        ExtractedRecord(
                            source_key=f"ocr:{page_number}:{line_number}",
                            occurred_on=occurred_on,
                            original_date=date_match.group(1),
                            amount_cents=amount_cents,
                            original_amount=amount_match.group(1),
                            description=description[:1000],
                            source_reference=source_reference,
                            confidence=confidence,
                            confidence_details={
                                "method": "tesseract-local",
                                "page": page_number,
                                "reading_quality": confidence,
                            },
                        )
                    )
        return records
    except (ImportError, OSError, subprocess.TimeoutExpired):
        return []


def _record_direction(amount_cents: int) -> str:
    return (
        NormalizedMovement.Direction.INFLOW
        if amount_cents >= 0
        else NormalizedMovement.Direction.OUTFLOW
    )


def _matches_condition(condition: dict[str, Any], movement: NormalizedMovement) -> bool:
    field = str(condition.get("field", ""))
    operator = str(condition.get("operator", ""))
    expected = condition.get("value", "")
    financial_account = movement.financial_account
    values = {
        "financial_account": (
            financial_account.account_reference if financial_account is not None else ""
        ),
        "description": movement.description,
        "counterparty": movement.counterparty,
        "document": movement.document_number,
        "direction": movement.direction,
        "amount_cents": movement.amount_cents,
    }
    actual = values.get(field)
    if operator == "equals":
        return str(actual).casefold() == str(expected).casefold()
    if operator == "contains":
        return str(expected).casefold() in str(actual).casefold()
    if operator == "range" and isinstance(expected, dict):
        minimum = expected.get("min", -(10**18))
        maximum = expected.get("max", 10**18)
        if (
            not isinstance(minimum, (int, str))
            or not isinstance(actual, (int, str))
            or not isinstance(maximum, (int, str))
        ):
            return False
        try:
            return int(minimum) <= int(actual) <= int(maximum)
        except ValueError:
            return False
    if operator == "regex":
        pattern = str(expected)
        if len(pattern) > 160 or re.search(r"\(\?[:=!<].*[+*].*\)[+*]", pattern):
            return False
        text = str(actual or "")
        if field == "description" and "_" not in pattern:
            # D-517: "PIX_DEB" are two words, as in the rules built from the statement's words.
            text = text.replace("_", " ")
        try:
            return re.search(pattern, text, flags=re.IGNORECASE) is not None
        except re.error:
            return False
    return False


RULE_ACTION_KEYS = (
    "debit_account_code",
    "credit_account_code",
    "cost_center_code",
    "accounting_history",
    "review",
    "ignore",
)


def matching_rules(
    movement: NormalizedMovement, rules: Iterable[ReconciliationRule]
) -> list[ReconciliationRule]:
    """Regras cujas condições o movimento atende, na ordem recebida (prioridade)."""
    matching: list[ReconciliationRule] = []
    for rule in rules:
        all_conditions = [item for item in rule.all_conditions if isinstance(item, dict)]
        any_conditions = [item for item in rule.any_conditions if isinstance(item, dict)]
        if all(_matches_condition(item, movement) for item in all_conditions) and (
            not any_conditions or any(_matches_condition(item, movement) for item in any_conditions)
        ):
            matching.append(rule)
    return matching


def rule_conflicts(actions: list[dict[str, Any]]) -> set[str]:
    """Campos em que as regras que casaram discordam (o movimento vai para conflito)."""
    conflicts = {
        key
        for key in RULE_ACTION_KEYS
        if len({str(action.get(key, "")) for action in actions if action.get(key, "")}) > 1
    }
    if any(action.get("ignore") for action in actions) and any(
        not action.get("ignore") for action in actions
    ):
        conflicts.add("ignore")
    return conflicts


@transaction.atomic
def apply_rules(movement: NormalizedMovement, *, actor: object = None) -> NormalizedMovement:
    ClientCompany.objects.select_for_update().get(
        pk=movement.company_id, organization_id=movement.organization_id
    )
    movement.refresh_from_db(from_queryset=NormalizedMovement.objects.select_for_update())
    if (
        movement.classification_source == NormalizedMovement.ClassificationSource.MANUAL
        or movement.edited_by_id is not None
        or movement_has_ledger_match(movement)
        or movement.journal_entries.exclude(state=JournalEntry.State.INVALID).exists()
    ):
        return movement
    rules = ReconciliationRule.objects.filter(
        organization=movement.organization,
        company=movement.company,
        state=ReconciliationRule.State.ACTIVE,
    ).order_by("priority", "created_at", "id")
    matching = matching_rules(movement, rules)
    if not matching:
        return movement
    actions = [rule.actions for rule in matching]
    conflicts = rule_conflicts(actions)
    if conflicts:
        movement.review_state = NormalizedMovement.ReviewState.CONFLICT
        movement.confidence_details = {
            **movement.confidence_details,
            "rule_conflicts": sorted(conflicts),
            "rules": [str(rule.id) for rule in matching],
        }
        movement.save(update_fields=["review_state", "confidence_details", "updated_at"])
        return movement
    action = actions[0]
    movement.debit_account_code = str(
        action.get("debit_account_code", movement.debit_account_code)
    )[:64]
    movement.credit_account_code = str(
        action.get("credit_account_code", movement.credit_account_code)
    )[:64]
    movement.cost_center_code = str(action.get("cost_center_code", movement.cost_center_code))[:64]
    movement.accounting_history = str(
        action.get("accounting_history", movement.accounting_history)
    )[:500]
    movement.applied_rule = matching[0]
    movement.classification_source = NormalizedMovement.ClassificationSource.RULE
    movement.review_state = (
        NormalizedMovement.ReviewState.IGNORED
        if action.get("ignore")
        else NormalizedMovement.ReviewState.PENDING
        if action.get("review") or action.get("require_review")
        else NormalizedMovement.ReviewState.READY
    )
    movement.save()
    return movement


def require_review_for_low_quality_extraction(movement: NormalizedMovement) -> NormalizedMovement:
    """Never let a weak OCR reading become an unattended accounting decision."""

    if (
        movement.confidence_details.get("method") != "tesseract-local"
        or movement.confidence >= OCR_REVIEW_THRESHOLD
    ):
        return movement
    movement.review_state = NormalizedMovement.ReviewState.PENDING
    movement.confidence_details = {
        **movement.confidence_details,
        "requires_review": "low_ocr_quality",
        "review_threshold": OCR_REVIEW_THRESHOLD,
    }
    movement.save(update_fields=["review_state", "confidence_details", "updated_at"])
    return movement


def _match_token(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def auto_reconcile_unique_movement(movement: NormalizedMovement) -> MovementReconciliation | None:
    """Confirm only an exact, independent 1:1 match with documentary evidence."""
    if (
        movement.review_state != NormalizedMovement.ReviewState.READY
        or not movement.occurred_on
        or not movement.document_number.strip()
        or movement.amount_cents == 0
    ):
        return None
    document_token = _match_token(movement.document_number)
    if not document_token:
        return None
    candidates: list[JournalEntry] = []
    for entry in (
        JournalEntry.objects.filter(
            organization=movement.organization,
            company=movement.company,
            occurred_on=movement.occurred_on,
            state=JournalEntry.State.APPROVED,
        )
        .exclude(movement=movement)
        .prefetch_related("lines")
    ):
        if document_token not in _match_token(entry.history):
            continue
        if _entry_capacity(entry) != abs(movement.amount_cents):
            continue
        if MovementReconciliation.objects.filter(
            entry=entry, state=MovementReconciliation.State.CONFIRMED
        ).exists():
            continue
        candidates.append(entry)
    competing_movements = (
        NormalizedMovement.objects.filter(
            organization=movement.organization,
            company=movement.company,
            occurred_on=movement.occurred_on,
            amount_cents=movement.amount_cents,
        )
        .exclude(id=movement.id)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
    )
    if len(candidates) != 1 or competing_movements.exists():
        return None
    reconciliation = confirm_reconciliation(
        movement=movement,
        entry=candidates[0],
        amount_cents=abs(movement.amount_cents),
        evidence={
            "method": "deterministic_exact_1to1",
            "document": movement.document_number,
            "date": movement.occurred_on.isoformat(),
        },
    )
    record_event(
        action="hub.reconciliation.auto_confirmed",
        organization=movement.organization,
        target=reconciliation,
        metadata={"movement_id": str(movement.id), "entry_id": str(candidates[0].id)},
    )
    return reconciliation


@transaction.atomic
def save_rule_from_movement(
    *, movement: NormalizedMovement, actor: User | None = None
) -> ReconciliationRule:
    """Turn an explicit correction into a narrow, auditable company rule."""
    movement = NormalizedMovement.objects.select_for_update().get(pk=movement.pk)
    if movement.review_state == NormalizedMovement.ReviewState.IGNORED:
        raise ReconciliationError("Desfaça o ignorar antes de transformar o movimento em regra.")
    if not movement.description.strip():
        raise ReconciliationError("O movimento precisa de histórico para virar uma regra.")
    if not movement.debit_account_code or not movement.credit_account_code:
        raise ReconciliationError("Informe as duas contas antes de salvar uma regra.")
    conditions = [
        {"field": "description", "operator": "equals", "value": movement.description},
        {"field": "direction", "operator": "equals", "value": movement.direction},
    ]
    financial_account = movement.financial_account
    if financial_account is not None and financial_account.account_reference:
        conditions.insert(
            0,
            {
                "field": "financial_account",
                "operator": "equals",
                "value": financial_account.account_reference,
            },
        )
    rule = ReconciliationRule.objects.create(
        organization=movement.organization,
        company=movement.company,
        name=f"{movement.description[:100]} ({movement.direction})",
        priority=100,
        state=ReconciliationRule.State.ACTIVE,
        all_conditions=conditions,
        actions={
            "debit_account_code": movement.debit_account_code,
            "credit_account_code": movement.credit_account_code,
            "cost_center_code": movement.cost_center_code,
            "accounting_history": movement.accounting_history,
        },
        created_by=actor,
    )
    movement.applied_rule = rule
    movement.save(update_fields=["applied_rule", "updated_at"])
    return rule


def _entry_capacity(entry: JournalEntry) -> int:
    debit = sum(line.amount_cents for line in entry.lines.filter(side=JournalLine.Side.DEBIT))
    credit = sum(line.amount_cents for line in entry.lines.filter(side=JournalLine.Side.CREDIT))
    if debit <= 0 or debit != credit:
        raise ReconciliationError("O lançamento de comparação não está equilibrado.")
    from apps.hub.reconciliation_bridge import independent_record

    record = independent_record(entry)
    return record.bank_line.amount_cents if record is not None else debit


@transaction.atomic
def confirm_reconciliation(
    *,
    movement: NormalizedMovement,
    entry: JournalEntry,
    amount_cents: int,
    evidence: dict[str, Any],
    actor: User | None = None,
) -> MovementReconciliation:
    """Confirm an evidence-backed allocation without consuming either side twice."""
    from apps.hub.models import ClientCompany
    from apps.hub.reconciliation_bridge import (
        compatible_record,
        independent_record,
        project_confirmed_allocation,
    )

    ClientCompany.objects.select_for_update().get(
        pk=movement.company_id, organization_id=movement.organization_id
    )
    movement = NormalizedMovement.objects.select_for_update().get(pk=movement.pk)
    entry = JournalEntry.objects.select_for_update().get(pk=entry.pk)
    if movement.organization_id != entry.organization_id or movement.company_id != entry.company_id:
        raise ReconciliationError("Movimento e lançamento precisam pertencer à mesma empresa.")
    if entry.movement_id == movement.id:
        raise ReconciliationError(
            "O lançamento gerado pelo próprio movimento não é evidência independente."
        )
    record = independent_record(entry)
    if (entry.purpose == "source_ledger" or record is not None) and (
        record is None or not compatible_record(movement, record)
    ):
        raise ReconciliationError("Confira conta, data, direção e evidência independente do Razão.")
    if amount_cents <= 0:
        raise ReconciliationError("Informe uma alocação positiva.")
    if not evidence:
        raise ReconciliationError("Informe a evidência que justifica a conciliação.")
    entry_capacity = _entry_capacity(entry)
    if movement.journal_entries.filter(state=JournalEntry.State.EXPORTED).exists():
        raise ReconciliationError(
            "O movimento já foi exportado; confira a importação e a retificação antes de conciliar."
        )
    movement_used = sum(
        MovementReconciliation.objects.select_for_update()
        .filter(movement=movement, state=MovementReconciliation.State.CONFIRMED)
        .values_list("amount_cents", flat=True)
    )
    entry_used = sum(
        MovementReconciliation.objects.select_for_update()
        .filter(entry=entry, state=MovementReconciliation.State.CONFIRMED)
        .values_list("amount_cents", flat=True)
    )
    if movement_used + amount_cents > abs(movement.amount_cents):
        raise ReconciliationError("A alocação excede o valor disponível do movimento.")
    if entry_used + amount_cents > entry_capacity:
        raise ReconciliationError("A alocação excede o valor disponível do lançamento.")
    reconciliation, created = MovementReconciliation.objects.get_or_create(
        organization=movement.organization,
        movement=movement,
        entry=entry,
        defaults={
            "amount_cents": amount_cents,
            "state": MovementReconciliation.State.CONFIRMED,
            "evidence": evidence,
            "confirmed_at": timezone.now(),
            "confirmed_by": actor,
        },
    )
    if not created and reconciliation.state == MovementReconciliation.State.CONFIRMED:
        raise ReconciliationError("Essa relação já existe; desfaça-a antes de alterar a alocação.")
    if not created:
        _preserve_legacy_reconciliation(reconciliation)
        reconciliation.amount_cents = amount_cents
        reconciliation.evidence = evidence
        reconciliation.state = MovementReconciliation.State.CONFIRMED
        reconciliation.confirmed_at = timezone.now()
        reconciliation.confirmed_by = actor
        reconciliation.save(
            update_fields=[
                "amount_cents",
                "evidence",
                "state",
                "confirmed_at",
                "confirmed_by",
                "updated_at",
            ]
        )
    _record_reconciliation_decision(reconciliation, actor=actor)
    # Company lock also serializes generation, approval and export. A match proves
    # that this amount already exists in the ledger; derived drafts cannot post it again.
    movement.journal_entries.filter(
        state__in=[JournalEntry.State.DRAFT, JournalEntry.State.APPROVED]
    ).update(state=JournalEntry.State.INVALID, updated_at=timezone.now())
    if record is not None:
        project_confirmed_allocation(movement)
    sync_reconciliation_activity(movement.source_file_id)
    return reconciliation


def _preserve_legacy_reconciliation(reconciliation: MovementReconciliation) -> None:
    if not reconciliation.decisions.exists():
        ReconciliationDecision.objects.create(
            organization_id=reconciliation.organization_id,
            reconciliation=reconciliation,
            state=reconciliation.state,
            amount_cents=reconciliation.amount_cents,
            evidence=reconciliation.evidence,
            actor=reconciliation.confirmed_by,
            occurred_at=reconciliation.confirmed_at,
            is_legacy_snapshot=True,
        )


def _record_reconciliation_decision(
    reconciliation: MovementReconciliation, *, actor: User | None
) -> None:
    ReconciliationDecision.objects.create(
        organization_id=reconciliation.organization_id,
        reconciliation=reconciliation,
        state=reconciliation.state,
        amount_cents=reconciliation.amount_cents,
        evidence=reconciliation.evidence,
        actor=actor,
        occurred_at=timezone.now(),
    )


@transaction.atomic
def undo_reconciliation(
    *, reconciliation: MovementReconciliation, actor: User | None = None
) -> None:
    from apps.hub.models import ClientCompany
    from apps.hub.reconciliation_bridge import clear_legacy_projection

    ClientCompany.objects.select_for_update().get(
        pk=reconciliation.movement.company_id, organization_id=reconciliation.organization_id
    )
    NormalizedMovement.objects.select_for_update().get(pk=reconciliation.movement_id)
    JournalEntry.objects.select_for_update().get(pk=reconciliation.entry_id)
    locked = MovementReconciliation.objects.select_for_update().get(pk=reconciliation.pk)
    if locked.state != MovementReconciliation.State.CONFIRMED:
        return
    _preserve_legacy_reconciliation(locked)
    locked.state = MovementReconciliation.State.UNDONE
    locked.confirmed_at = None
    locked.confirmed_by = actor
    locked.save(update_fields=["state", "confirmed_at", "confirmed_by", "updated_at"])
    _record_reconciliation_decision(locked, actor=actor)
    clear_legacy_projection(locked)
    sync_reconciliation_activity(locked.movement.source_file_id)


class ReconciliationLeaseLost(Exception):
    """This attempt can no longer write or finish the durable run."""


@contextmanager
def _owned_run_write(run: ReconciliationRun, token: uuid.UUID) -> Iterator[None]:
    """Serialize financial writes with human company work and lease recovery."""
    with transaction.atomic():
        ClientCompany.objects.select_for_update().get(
            pk=run.source_file.company_id, organization_id=run.organization_id
        )
        owned = (
            ReconciliationRun.objects.select_for_update()
            .filter(
                pk=run.pk,
                state=ReconciliationRun.State.PROCESSING,
                lease_token=token,
                lease_until__gt=timezone.now(),
            )
            .first()
        )
        if owned is None:
            raise ReconciliationLeaseLost
        yield


def process_run(
    run_id: str,
    *,
    on_acquired: Callable[[uuid.UUID, datetime], None] | None = None,
) -> dict[str, int | str]:
    try:
        parsed_id = uuid.UUID(str(run_id))
    except ValueError:
        return {"state": "invalid_id"}
    token = uuid.uuid4()
    now = timezone.now()
    deadline = now + timedelta(seconds=LEASE_SECONDS)
    acquired = (
        ReconciliationRun.objects.filter(
            id=parsed_id,
            state__in=[ReconciliationRun.State.WAITING, ReconciliationRun.State.FAILED],
        )
        .filter(models_Q_lease(now))
        .update(
            state=ReconciliationRun.State.PROCESSING,
            stage="extracting",
            lease_token=token,
            lease_until=deadline,
            started_at=now,
        )
    )
    if not acquired:
        return {"state": "not_ready"}
    if on_acquired is not None:
        try:
            # Publish before parsing or financial writes. A broker failure leaves
            # durable WAITING work for retry/startup/the unchanged periodic sweep.
            on_acquired(token, deadline)
        except Exception:
            ReconciliationRun.objects.filter(
                pk=parsed_id,
                state=ReconciliationRun.State.PROCESSING,
                lease_token=token,
                lease_until=deadline,
            ).update(
                state=ReconciliationRun.State.WAITING,
                stage="queued",
                lease_token=None,
                lease_until=None,
            )
            raise
    try:
        run = ReconciliationRun.objects.select_related(
            "source_file", "source_file__company", "source_file__financial_account"
        ).get(id=parsed_id)
        source = run.source_file
        if run.cancel_requested_at:
            _finish_run(run, token, ReconciliationRun.State.CANCELED, "canceled")
            return {"state": "canceled"}
        if run.checkpoint.get("mode") == "rules":
            return _reapply_rules_for_source(run, token)
        from apps.hub.ledger_import import import_ledger_source, is_ledger_csv

        if is_ledger_csv(source):
            with _owned_run_write(run, token):
                result = import_ledger_source(source)
            _finish_run(
                run,
                token,
                ReconciliationRun.State.REVIEW,
                "ledger_review",
                processed=result["processed"],
                created=result["created"],
                ignored=result["ignored"],
            )
            return {"state": "review", **result}
        balance_alerts: list[str] = []
        if source.kind == ReconciliationSourceFile.Kind.OFX:
            records = _records_from_ofx(source)
            financial_account = source.financial_account
            if financial_account is not None:
                reported_accounts = {
                    str(record.source_reference.get("account", "")).strip()
                    for record in records
                    if record.source_reference
                }
                selected_account = financial_account.account_reference.strip()
                if reported_accounts != {selected_account}:
                    _finish_run(
                        run,
                        token,
                        ReconciliationRun.State.REVIEW,
                        "financial_account_review",
                        errors=[
                            {
                                "code": "financial_account_mismatch",
                                "message": (
                                    "A conta informada pelo OFX não corresponde à conta financeira "
                                    "selecionada. Revise a associação antes de normalizar "
                                    "o arquivo."
                                ),
                            }
                        ],
                    )
                    return {"state": "review", "created": 0}
            # Revalidate historical files too; an interrupted worker may resume
            # a source uploaded before the shared identity boundary existed.
            from apps.hub.reconciliation import claim_ofx_transactions, parse_ofx

            with _owned_run_write(run, token):
                claim_ofx_transactions(
                    organization=run.organization,
                    company=source.company,
                    statement=parse_ofx(_source_bytes(source)),
                    digest=source.content_hash,
                )
        elif (
            source.kind == ReconciliationSourceFile.Kind.XLSX
            and run.layout_version_id is None
            and (cash_read := _records_from_cashbook_tab(source)) is not None
        ):
            records, balance_alerts = cash_read  # D-495: aba da planilha como extrato da conta
        elif source.kind in {ReconciliationSourceFile.Kind.CSV, ReconciliationSourceFile.Kind.XLSX}:
            if run.layout_version_id is None:
                _finish_run(
                    run,
                    token,
                    ReconciliationRun.State.REVIEW,
                    "mapping",
                    errors=[
                        {
                            "code": "mapping_required",
                            "message": (
                                "Confirme o mapeamento das colunas antes de "
                                "normalizar este arquivo."
                            ),
                        }
                    ],
                )
                return {"state": "review", "created": 0}
            records = _records_from_tabular(source, run.layout_version)
        else:
            records = _records_from_pdf(source)
            if not records:
                _finish_run(
                    run,
                    token,
                    ReconciliationRun.State.REVIEW,
                    "ocr_review",
                    errors=[
                        {
                            "code": "ocr_required",
                            "message": (
                                "PDF sem texto extraível; configure OCR local "
                                "ou revise o documento."
                            ),
                        }
                    ],
                )
                return {"state": "review", "created": 0}
        with _owned_run_write(run, token):
            posted = _replace_dominio_items(source, records)
        if posted:
            _finish_run(
                run,
                token,
                ReconciliationRun.State.REVIEW,
                "dominio_items_posted",
                errors=[{"code": "dominio_items_posted", "message": posted}],
            )
            return {"state": "review", "created": 0}
        created = 0
        ignored = 0
        errors: list[dict[str, str]] = [
            {"code": "balance_mismatch", "message": alert[:240]} for alert in balance_alerts
        ]
        auto_reconciliation_candidates: list[uuid.UUID] = []
        already_imported = _movements_from_other_files(source)
        for index, record in enumerate(records, start=1):
            if ReconciliationRun.objects.filter(
                id=run.id, lease_token=token, cancel_requested_at__isnull=False
            ).exists():
                _finish_run(
                    run,
                    token,
                    ReconciliationRun.State.CANCELED,
                    "canceled",
                    processed=index - 1,
                    created=created,
                    ignored=ignored,
                    errors=errors,
                )
                return {"state": "canceled", "created": created}
            try:
                with _owned_run_write(run, token):
                    movement, was_created = NormalizedMovement.objects.get_or_create(
                        organization=run.organization,
                        source_file=source,
                        source_key=record.source_key,
                        defaults={
                            "run": run,
                            "company": source.company,
                            "financial_account": source.financial_account,
                            "source_reference": record.source_reference or {},
                            "original_date": record.original_date,
                            "occurred_on": record.occurred_on,
                            "original_amount": record.original_amount,
                            "amount_cents": record.amount_cents,
                            "direction": _record_direction(record.amount_cents),
                            "original_description": record.description,
                            "description": record.description,
                            "document_number": record.document_number,
                            "counterparty": record.counterparty,
                            "confidence": record.confidence,
                            "confidence_details": record.confidence_details or {},
                        },
                    )
                    repeated = already_imported.get((record.occurred_on, record.amount_cents))
                    if was_created and repeated:
                        # D-416: same account, date and signed amount came from another file.
                        created += 1
                        ignored += 1
                        _mark_repeated_from_other_file(movement, repeated.pop(0))
                    elif was_created:
                        created += 1
                        apply_rules(movement)
                        require_review_for_low_quality_extraction(movement)
                        # Only evaluate matches once every record was persisted.
                        # A later duplicate must still make a candidate ambiguous.
                        if movement.review_state == NormalizedMovement.ReviewState.READY:
                            auto_reconciliation_candidates.append(movement.id)
                        if movement.review_state == NormalizedMovement.ReviewState.IGNORED:
                            ignored += 1
            except (IntegrityError, ReconciliationError) as exc:
                errors.append(
                    {"line": str(index), "code": "record_invalid", "message": str(exc)[:240]}
                )
        for movement_id in auto_reconciliation_candidates:
            try:
                with _owned_run_write(run, token):
                    auto_reconcile_unique_movement(NormalizedMovement.objects.get(id=movement_id))
            except ReconciliationError:
                # A concurrent review may have consumed the candidate after this
                # run's deterministic check. Leave it pending for manual review.
                continue
        state = (
            ReconciliationRun.State.REVIEW
            if created or errors
            else ReconciliationRun.State.COMPLETED
        )
        if errors and created == 0:
            state = ReconciliationRun.State.FAILED
        elif errors:
            state = ReconciliationRun.State.COMPLETED_ALERTS
        _finish_run(
            run,
            token,
            state,
            "review" if state == ReconciliationRun.State.REVIEW else "completed",
            processed=len(records),
            created=created,
            ignored=ignored,
            errors=errors,
        )
        return {"state": state, "created": created, "errors": len(errors)}
    except ReconciliationLeaseLost:
        return {"state": "not_ready"}
    except SoftTimeLimitExceeded:
        # The per-record transaction has rolled back. Retain PROCESSING and its
        # lease for the watchdog; treating interruption as FAILED would turn the
        # watchdog into a no-op and strand an otherwise recoverable run.
        raise
    except Exception as exc:
        failed_run = ReconciliationRun.objects.filter(id=parsed_id).first()
        if failed_run:
            _finish_run(
                failed_run,
                token,
                ReconciliationRun.State.FAILED,
                "failed",
                errors=[{"code": "processing_failed", "message": str(exc)[:240]}],
            )
        return {"state": "failed"}


REPEATED_FROM_OTHER_FILE = "repeated_from_other_file"


def _movements_from_other_files(
    source: ReconciliationSourceFile,
) -> dict[tuple[date | None, int], list[NormalizedMovement]]:
    """D-416: movements of the same account already imported from other statement files.

    Keyed by date and signed amount (descriptions differ between OFX and PDF); each list is consumed
    once per repeated record, so k copies in the new file match at most m existing movements."""
    if (
        source.financial_account_id is None
        or source.origin != ReconciliationSourceFile.Origin.BANK_STATEMENT
    ):
        return {}
    existing: dict[tuple[date | None, int], list[NormalizedMovement]] = defaultdict(list)
    for movement in (
        NormalizedMovement.objects.filter(
            organization_id=source.organization_id,
            financial_account_id=source.financial_account_id,
            source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
        )
        .exclude(source_file=source)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exclude(amount_cents=0)
        .select_related("source_file")
        .order_by("occurred_on", "created_at", "id")
    ):
        existing[(movement.occurred_on, movement.amount_cents)].append(movement)
    return existing


REPLACED_BY_BANK_FILE = "replaced_by_bank_file"


def _is_dominio_item(reference: dict[str, Any] | None) -> bool:
    return str((reference or {}).get("fitid", "")).startswith("dominio:")


def _replace_dominio_items(source: ReconciliationSourceFile, records: list[ExtractedRecord]) -> str:
    """D-494: o extrato do banco prevalece sobre o extrato do Domínio no mesmo período.

    Os movimentos da conta vindos do extrato do Domínio entre a primeira e a última data do
    arquivo ficam ignorados (reversível, nada é apagado). Se algum já tem lançamento da CICA, nada
    muda e a mensagem devolvida explica; "" quando seguiu."""
    if (
        source.financial_account_id is None
        or source.origin != ReconciliationSourceFile.Origin.BANK_STATEMENT
        or not records
        or all(_is_dominio_item(record.source_reference) for record in records)
    ):
        return ""
    days = [record.occurred_on for record in records if record.occurred_on is not None]
    if not days:
        return ""
    start, end = min(days), max(days)
    candidates = [
        movement
        for movement in NormalizedMovement.objects.select_for_update()
        .filter(
            organization_id=source.organization_id,
            financial_account_id=source.financial_account_id,
            source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
            occurred_on__range=(start, end),
        )
        .exclude(source_file=source)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        if _is_dominio_item(movement.source_reference)
    ]
    if not candidates:
        return ""
    posted = (
        JournalEntry.objects.filter(movement__in=candidates)
        .exclude(state=JournalEntry.State.INVALID)
        .count()
    )
    if posted:
        return (
            f"{posted} movimento(s) do extrato do Domínio entre {start:%d/%m/%Y} e {end:%d/%m/%Y} "
            "já têm lançamento da CICA. Desfaça esses lançamentos antes de trocar pelo extrato do "
            "banco; nada foi importado."
        )
    for movement in candidates:
        movement.confidence_details = {
            **(movement.confidence_details or {}),
            "ignored_reason": REPLACED_BY_BANK_FILE,
            "replaced_by_file": source.original_filename,
            "previous_review_state": movement.review_state,
        }
        movement.review_state = NormalizedMovement.ReviewState.IGNORED
        movement.save(update_fields=["review_state", "confidence_details", "updated_at"])
    record_event(
        action="hub.reconciliation.dominio_items_replaced",
        actor=None,
        organization=source.organization,
        target=source,
        metadata={
            "decision": "D-494",
            "replaced": len(candidates),
            "start": start.isoformat(),
            "end": end.isoformat(),
        },
    )
    return ""


def _mark_repeated_from_other_file(
    movement: NormalizedMovement, original: NormalizedMovement
) -> None:
    movement.review_state = NormalizedMovement.ReviewState.IGNORED
    movement.confidence_details = {
        **(movement.confidence_details or {}),
        "ignored_reason": REPEATED_FROM_OTHER_FILE,
        "repeated_movement": str(original.pk),
        "repeated_file": original.source_file.original_filename,
    }
    movement.save(update_fields=["review_state", "confidence_details", "updated_at"])


def _reapply_rules_for_source(run: ReconciliationRun, token: uuid.UUID) -> dict[str, int | str]:
    """Apply current rules only where no protected accounting decision exists."""

    source = run.source_file
    all_movements = NormalizedMovement.objects.filter(source_file=source)
    eligible = (
        all_movements.exclude(classification_source=NormalizedMovement.ClassificationSource.MANUAL)
        .filter(edited_by__isnull=True)
        .exclude(
            journal_entries__state__in=[
                JournalEntry.State.DRAFT,
                JournalEntry.State.APPROVED,
                JournalEntry.State.EXPORTED,
            ]
        )
        .exclude(reconciliations__state=MovementReconciliation.State.CONFIRMED)
        .order_by("id")
        .distinct()
    )
    total = all_movements.count()
    eligible_count = eligible.count()
    protected_count = total - eligible_count
    changed = 0
    for index, movement_id in enumerate(
        eligible.values_list("id", flat=True).iterator(100), start=1
    ):
        if ReconciliationRun.objects.filter(
            id=run.id, lease_token=token, cancel_requested_at__isnull=False
        ).exists():
            _finish_run(
                run,
                token,
                ReconciliationRun.State.CANCELED,
                "canceled",
                processed=index - 1,
                updated=changed,
            )
            return {"state": "canceled", "updated": changed}
        with _owned_run_write(run, token):
            movement = NormalizedMovement.objects.select_for_update().get(id=movement_id)
            # The initial query is only a work list. A human may have reviewed or
            # reconciled the movement while this worker waited for the company.
            if (
                movement.classification_source == NormalizedMovement.ClassificationSource.MANUAL
                or movement.edited_by_id is not None
                or movement_has_ledger_match(movement)
                or movement.journal_entries.filter(
                    state__in=[
                        JournalEntry.State.DRAFT,
                        JournalEntry.State.APPROVED,
                        JournalEntry.State.EXPORTED,
                    ]
                ).exists()
            ):
                protected_count += 1
                eligible_count -= 1
                continue
            before = (
                movement.debit_account_code,
                movement.credit_account_code,
                movement.cost_center_code,
                movement.accounting_history,
                movement.review_state,
                movement.classification_source,
                movement.applied_rule_id,
                movement.confidence_details,
            )
            details = {
                key: value
                for key, value in movement.confidence_details.items()
                if key not in {"rule_conflicts", "rules"}
            }
            movement.debit_account_code = ""
            movement.credit_account_code = ""
            movement.cost_center_code = ""
            movement.accounting_history = ""
            movement.applied_rule = None
            movement.classification_source = NormalizedMovement.ClassificationSource.NONE
            movement.review_state = NormalizedMovement.ReviewState.PENDING
            movement.confidence_details = details
            movement.save()
            apply_rules(movement)
            require_review_for_low_quality_extraction(movement)
            after = (
                movement.debit_account_code,
                movement.credit_account_code,
                movement.cost_center_code,
                movement.accounting_history,
                movement.review_state,
                movement.classification_source,
                movement.applied_rule_id,
                movement.confidence_details,
            )
            if after != before:
                movement.revision += 1
                movement.save(update_fields=["revision", "updated_at"])
                changed += 1
    awaiting_review = eligible.filter(
        review_state__in=[
            NormalizedMovement.ReviewState.PENDING,
            NormalizedMovement.ReviewState.CONFLICT,
        ]
    ).exists()
    errors = (
        [
            {
                "code": "protected_movements",
                "message": (
                    f"{protected_count} movimento(s) com revisão manual, conciliação ou "
                    "lançamento foram preservados."
                ),
            }
        ]
        if protected_count
        else []
    )
    state = (
        ReconciliationRun.State.REVIEW
        if awaiting_review
        else ReconciliationRun.State.COMPLETED_ALERTS
        if errors
        else ReconciliationRun.State.COMPLETED
    )
    _finish_run(
        run,
        token,
        state,
        "rules_reapplied",
        processed=eligible_count,
        updated=changed,
        errors=errors,
    )
    return {"state": state, "updated": changed, "protected": protected_count}


def models_Q_lease(now: Any) -> Any:
    from django.db.models import Q

    return Q(lease_until__isnull=True) | Q(lease_until__lt=now)


@transaction.atomic
def _finish_run(
    run: ReconciliationRun,
    token: uuid.UUID,
    state: str,
    stage: str,
    *,
    processed: int = 0,
    created: int = 0,
    updated: int = 0,
    ignored: int = 0,
    errors: list[dict[str, str]] | None = None,
) -> None:
    errors = errors or []
    updated_rows = ReconciliationRun.objects.filter(
        id=run.id,
        state=ReconciliationRun.State.PROCESSING,
        lease_token=token,
        lease_until__gt=timezone.now(),
    ).update(
        state=state,
        stage=stage,
        processed_count=processed,
        total_count=max(processed, run.total_count),
        created_count=created,
        updated_count=updated,
        ignored_count=ignored,
        error_count=len(errors),
        errors=errors,
        completed_at=timezone.now(),
        lease_token=None,
        lease_until=None,
    )
    if updated_rows:
        sync_reconciliation_activity(run.source_file_id)


def validate_journal_entry(entry: JournalEntry) -> list[str]:
    errors: list[str] = []
    if entry.purpose == "source_ledger":
        errors.append("O Razão recebido é fonte de comparação; não deve ser escriturado novamente.")
    if entry.movement_id:
        movement = entry.movement
        # D-509: só o que a pessoa escolheu levar como “já no Domínio” no arquivo do mês passa.
        chosen = entry.purpose == "month_close" and entry.already_in_dominio
        if movement is not None and not chosen and movement_has_ledger_match(movement):
            errors.append("O movimento já possui conciliação; não pode gerar nova escrituração.")
        if entry.source_movement_revision is None:
            errors.append("O lançamento não possui a revisão de origem para validação.")
        elif movement is None or movement.revision != entry.source_movement_revision:
            errors.append("O movimento de origem mudou; gere e aprove um novo lançamento.")
    if not entry.history.strip():
        errors.append("Informe o histórico contábil.")
    lines = list(entry.lines.all())
    if len(lines) < 2:
        errors.append("O lançamento precisa de ao menos duas partidas.")
    debit = sum(line.amount_cents for line in lines if line.side == JournalLine.Side.DEBIT)
    credit = sum(line.amount_cents for line in lines if line.side == JournalLine.Side.CREDIT)
    if debit != credit or debit <= 0:
        errors.append("Débitos e créditos devem ser iguais e maiores que zero.")
    from apps.hub.postable_accounts import invalid_account_codes

    invalid_accounts = invalid_account_codes(entry.company, [line.account_code for line in lines])
    for line in lines:
        if str(line.account_code or "").strip() in invalid_accounts or not line.account_code:
            errors.append(f"Conta inválida ou inativa: {line.account_code}.")
    if AccountingPeriod.objects.filter(
        organization=entry.organization,
        company=entry.company,
        starts_on__lte=entry.occurred_on,
        ends_on__gte=entry.occurred_on,
        locked_at__isnull=False,
    ).exists():
        errors.append("O período contábil está bloqueado.")
    return errors


@transaction.atomic
def create_journal_entry_from_movement(
    *, movement: NormalizedMovement, actor: User | None = None
) -> JournalEntry:
    """Create one balanced draft from an explicitly classified movement."""
    ClientCompany.objects.select_for_update().get(
        pk=movement.company_id, organization_id=movement.organization_id
    )
    movement = NormalizedMovement.objects.select_for_update().get(pk=movement.pk)
    if movement_has_ledger_match(movement):
        raise ReconciliationError(
            "O movimento já possui conciliação; confira a evidência antes de gerar lançamento."
        )
    if movement.review_state == NormalizedMovement.ReviewState.IGNORED:
        raise ReconciliationError("Desfaça o ignorar antes de gerar um lançamento.")
    if (
        not movement.occurred_on
        or not movement.debit_account_code
        or not movement.credit_account_code
    ):
        raise ReconciliationError(
            "Informe data, contas de débito e crédito antes de gerar o lançamento."
        )
    if movement.amount_cents == 0:
        raise ReconciliationError("Um movimento de valor zero não gera lançamento.")
    existing = movement.journal_entries.exclude(state=JournalEntry.State.INVALID).first()
    if existing:
        return existing
    entry = JournalEntry.objects.create(
        organization=movement.organization,
        company=movement.company,
        movement=movement,
        source_movement_revision=movement.revision,
        occurred_on=movement.occurred_on,
        history=movement.accounting_history or movement.description,
        purpose="record",
    )
    amount_cents = abs(movement.amount_cents)
    JournalLine.objects.bulk_create(
        [
            JournalLine(
                organization=movement.organization,
                entry=entry,
                account_code=movement.debit_account_code,
                side=JournalLine.Side.DEBIT,
                amount_cents=amount_cents,
                cost_center_code=movement.cost_center_code,
            ),
            JournalLine(
                organization=movement.organization,
                entry=entry,
                account_code=movement.credit_account_code,
                side=JournalLine.Side.CREDIT,
                amount_cents=amount_cents,
                cost_center_code=movement.cost_center_code,
            ),
        ]
    )
    return entry


def approve_journal_entry(
    *, entry: JournalEntry, actor: object = None, request: object = None
) -> JournalEntry:
    """Approve a validated snapshot and persist an invalid state on failure."""

    failure = ""
    with transaction.atomic():
        ClientCompany.objects.select_for_update().get(
            pk=entry.company_id, organization_id=entry.organization_id
        )
        locked = (
            # ``movement`` is optional.  PostgreSQL rejects a blanket ``FOR UPDATE``
            # when ``select_related`` introduces that outer join, so lock only the
            # journal entry whose approval is being decided.
            JournalEntry.objects.select_for_update(of=("self",))
            .select_related("company", "movement")
            .get(id=entry.id)
        )
        prior_ids = AccountingExport.objects.filter(
            organization_id=locked.organization_id,
            company_id=locked.company_id,
            state__in=[AccountingExport.State.READY, AccountingExport.State.CONFIRMED],
        ).values_list("entry_ids", flat=True)
        if locked.state == JournalEntry.State.EXPORTED or any(
            str(locked.pk) in ids for ids in prior_ids.iterator()
        ):
            raise ReconciliationError(
                "Lançamento já exportado; confira o arquivo original ou use reexportação explícita."
            )
        errors = validate_journal_entry(locked)
        if errors:
            locked.state = JournalEntry.State.INVALID
            locked.save(update_fields=["state", "updated_at"])
            failure = " ".join(errors)
        else:
            locked.state = JournalEntry.State.APPROVED
            locked.approved_at = timezone.now()
            locked.approved_by = actor if isinstance(actor, User) else None
            locked.save(update_fields=["state", "approved_at", "approved_by", "updated_at"])
            record_event(
                action="hub.reconciliation.journal_approved",
                actor=actor,
                organization=locked.organization,
                target=locked,
                request=request,
                metadata={"line_count": locked.lines.count()},
            )
        linked_movement = locked.movement
        if linked_movement is not None:
            sync_reconciliation_activity(linked_movement.source_file_id)
    if failure:
        raise ReconciliationError(failure)
    return locked


def render_dominio_csv(entries: Iterable[JournalEntry]) -> bytes:
    """Produces the documented ten-column model; importer confirmation remains pending."""
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter=";", lineterminator="\r\n")
    writer.writerow(
        [
            "Data",
            "Cód. Conta Debito",
            "Cód. Conta Credito",
            "Valor",
            "Cód. Histórico",
            "Complemento Histórico",
            "Inicia Lote",
            "Código Matriz/Filial",
            "Centro de Custo Débito",
            "Centro de Custo Crédito",
        ]
    )
    for entry in entries:
        debits = [line for line in entry.lines.all() if line.side == JournalLine.Side.DEBIT]
        credits = [line for line in entry.lines.all() if line.side == JournalLine.Side.CREDIT]
        # The official model accepts simple and multiple entries; expand an entry by
        # pairing its debit and credit parts while preserving their total amounts.
        if len(debits) != len(credits):
            raise ReconciliationError(
                "Partidas compostas com quantidades diferentes exigem agrupamento homologado "
                "para o Domínio."
            )
        for index, (debit, credit) in enumerate(zip(debits, credits, strict=False)):
            if debit.amount_cents != credit.amount_cents:
                raise ReconciliationError(
                    "Partidas múltiplas exigem um agrupamento homologado para o Domínio."
                )
            writer.writerow(
                [
                    entry.occurred_on.strftime("%d/%m/%Y"),
                    debit.account_code,
                    credit.account_code,
                    f"{Decimal(debit.amount_cents) / 100:.2f}",
                    "",
                    entry.history,
                    "1" if index == 0 else "",
                    "",
                    debit.cost_center_code,
                    credit.cost_center_code,
                ]
            )
    return output.getvalue().encode("utf-8-sig")


# Official Domínio importer dataset "Leiaute Domínio Sistemas" (code 19, Lançamentos
# Contábeis em Lote), published for the Importador in solution 7584 (D-380). Fixed
# width, no field separator; numeric fields are zero-filled on the left, character
# fields space-filled on the right, values carry two implied decimals.
DOMINIO_LOTE19_WIDTHS = {"01": 54, "02": 150, "03": 664, "99": 100}
_HISTORY_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]+")


def _fixed_number(value: int | str, width: int, label: str) -> str:
    text = str(value).strip()
    if not text.isascii() or not text.isdecimal() or len(text.lstrip("0") or "0") > width:
        raise ReconciliationError(f"{label} não cabe no leiaute Domínio: {value}.")
    return text.zfill(width)[-width:]


def _fixed_text(value: str, width: int) -> str:
    text = _HISTORY_CONTROL.sub(" ", str(value or "")).strip()
    text = text.encode("cp1252", errors="replace").decode("cp1252")
    return text[:width].ljust(width)


def _dominio_record(kind: str, body: str) -> str:
    record = (kind + body).ljust(DOMINIO_LOTE19_WIDTHS[kind])
    if len(record) != DOMINIO_LOTE19_WIDTHS[kind]:
        raise ReconciliationError("Registro fora do tamanho oficial do leiaute Domínio.")
    return record


def _lote19_line_pairs(
    parts: list[JournalLine],
) -> list[tuple[JournalLine, JournalLine, int]]:
    """Pares (partida a débito, partida a crédito, valor) do tipo "X", o único emitido até a
    importação real (V-428).

    Pares iguais viram um lote X cada. D-421: um lado único contra várias partidas do outro (ex.:
    principal + juros contra o banco) vira um par X por partida, repetindo a conta do lado único;
    totais e contas não mudam. Vários débitos contra vários créditos de valores diferentes são
    recusados."""
    debits = [line for line in parts if line.side == JournalLine.Side.DEBIT]
    credits = [line for line in parts if line.side == JournalLine.Side.CREDIT]
    if len(debits) == len(credits) and all(
        debit.amount_cents == credit.amount_cents
        for debit, credit in zip(debits, credits, strict=True)
    ):
        return [(d, c, d.amount_cents) for d, c in zip(debits, credits, strict=True)]
    debit_total = sum(d.amount_cents for d in debits)
    credit_total = sum(c.amount_cents for c in credits)
    if len(debits) == 1 and credits and credit_total == debit_total:
        return [(debits[0], c, c.amount_cents) for c in credits]
    if len(credits) == 1 and debits and debit_total == credit_total:
        return [(d, credits[0], d.amount_cents) for d in debits]
    raise ReconciliationError(
        "Partidas compostas com vários débitos e vários créditos de valores diferentes ainda não "
        "são aceitas no arquivo Domínio; divida o lançamento em pares de débito e crédito."
    )


def _lote19_pairs(parts: list[JournalLine]) -> list[tuple[str, str, int]]:
    """Pares (débito, crédito, valor) do tipo "X"; ver `_lote19_line_pairs`."""
    return [(d.account_code, c.account_code, amount) for d, c, amount in _lote19_line_pairs(parts)]


def render_lote19_rows(
    company_code: int | str,
    cnpj: str,
    rows: Iterable[tuple[date, str, str, str, int]],
) -> bytes:
    """Núcleo do leiaute 19: linhas (data, histórico, débito, crédito, valor) em pares X, na ordem
    do arquivo. Usado pelo uso direto e pelo arquivo de teste do fechamento (D-443)."""
    rows = list(rows)
    if not rows:
        raise ReconciliationError("Não há lançamentos para o arquivo Domínio.")
    code = _fixed_number(company_code, 7, "Código da empresa")
    start = min(row[0] for row in rows)
    end = max(row[0] for row in rows)
    lines = [
        _dominio_record(
            "01",
            code
            + cnpj.ljust(14)
            + start.strftime("%d/%m/%Y")
            + end.strftime("%d/%m/%Y")
            + "N"
            + "05"
            + "00000"
            + "1"
            + "17",
        )
    ]
    sequence = 0
    for occurred_on, history, debit_code, credit_code, amount in rows:
        if amount <= 0:
            raise ReconciliationError("O valor do lançamento deve ser maior que zero.")
        sequence += 1
        lines.append(
            _dominio_record(
                "02",
                _fixed_number(sequence, 7, "Sequencial")
                + "X"
                + occurred_on.strftime("%d/%m/%Y")
                + _fixed_text("CICA", 30),
            )
        )
        sequence += 1
        lines.append(
            _dominio_record(
                "03",
                _fixed_number(sequence, 7, "Sequencial")
                + _fixed_number(debit_code, 7, "Conta débito")
                + _fixed_number(credit_code, 7, "Conta crédito")
                + _fixed_number(amount, 15, "Valor")
                + "0" * 7
                + _fixed_text(history, 512)
                + code,
            )
        )
    lines.append(_dominio_record("99", "9" * 98))
    return ("\r\n".join(lines) + "\r\n").encode("cp1252")


def _dominio_rows(
    entries: Iterable[JournalEntry],
) -> tuple[Any, str, list[tuple[date, str, str, str, int]]]:
    """Empresa, CNPJ e pares X (data, histórico, débito, crédito, valor) dos lançamentos aprovados
    de uma empresa, na ordem do arquivo — comum aos dois leiautes do Domínio."""
    company, cnpj, rows, _centers = _dominio_pairs(entries)
    return company, cnpj, rows


def _bank_ledger_code(entry: JournalEntry) -> str:
    movement = getattr(entry, "movement", None)
    account = getattr(movement, "financial_account", None) if movement is not None else None
    return str(getattr(account, "ledger_code", "") or "").strip()


def _dominio_pairs(
    entries: Iterable[JournalEntry],
) -> tuple[Any, str, list[tuple[date, str, str, str, int]], list[tuple[str, str]]]:
    """Como `_dominio_rows`, e o centro de custo (débito, crédito) de cada par (D-499). O lado da
    conta do banco do movimento fica sem centro de custo: só a contrapartida o recebe."""
    entries = list(entries)
    if not entries:
        raise ReconciliationError("Não há lançamentos para o arquivo Domínio.")
    companies = {entry.company_id for entry in entries}
    if len(companies) != 1:
        raise ReconciliationError("O arquivo Domínio deve conter uma única empresa.")
    company = entries[0].company
    registration = "".join(ch for ch in str(company.dominio_registration_raw or "") if ch.isdigit())
    cnpj = registration if len(registration) == 14 else ""
    rows: list[tuple[date, str, str, str, int]] = []
    centers: list[tuple[str, str]] = []
    for entry in sorted(entries, key=lambda item: (item.occurred_on, str(item.pk))):
        # Ordem do banco não é contrato: sem ORDER BY o Postgres devolve as linhas na ordem
        # física, que muda com o estado da tabela. Ordenar pelo valor e pela conta faz pares
        # iguais sempre coincidirem e torna a ordem do arquivo estável.
        parts = sorted(
            entry.lines.all(),
            key=lambda line: (line.amount_cents, line.account_code, str(line.pk)),
        )
        bank = _bank_ledger_code(entry)
        for debit, credit, amount in _lote19_line_pairs(parts):
            rows.append(
                (entry.occurred_on, entry.history, debit.account_code, credit.account_code, amount)
            )
            centers.append(
                tuple(  # type: ignore[arg-type]
                    ""
                    if bank and line.account_code.strip() == bank
                    else (line.cost_center_code or "").strip()
                    for line in (debit, credit)
                )
            )
    return company, cnpj, rows, centers


def render_dominio_lote19(entries: Iterable[JournalEntry]) -> bytes:
    """Render approved entries of one company as the official fixed-width lote file."""
    company, cnpj, rows = _dominio_rows(entries)
    if not company.dominio_code:
        raise ReconciliationError("A empresa precisa do código Domínio para exportar.")
    _fixed_number(company.dominio_code, 7, "Código da empresa")
    return render_lote19_rows(company.dominio_code, cnpj, rows)


# D-496: leiaute de lote com separador "|", igual ao modelo que a contadora importa no Domínio
# (`Tarifas_EXTRATTA_11.2026.txt`): |0000|CNPJ| uma vez; para cada par X, |6000|X|||| e
# |6100|data|débito|crédito|valor||histórico||||. ASCII sem acento, CRLF, valor com vírgula.
_SEPARATOR_UNSAFE = re.compile(r"[|\x00-\x1f\x7f-\x9f]+")


def _separator_text(value: str) -> str:
    import unicodedata

    text = unicodedata.normalize("NFKD", str(value or ""))
    text = text.encode("ascii", errors="ignore").decode("ascii")
    return " ".join(_SEPARATOR_UNSAFE.sub(" ", text).split())


def _separator_code(value: int | str, label: str) -> str:
    text = str(value).strip()
    if not text.isascii() or not text.isdecimal() or not text.lstrip("0"):
        raise ReconciliationError(f"{label} inválida para o arquivo do Domínio: {value}.")
    return text.lstrip("0")


def render_separator_rows(
    cnpj: str,
    rows: Iterable[tuple[date, str, str, str, int]],
    centers: list[tuple[str, str]] | None = None,
) -> bytes:
    """Núcleo do leiaute com separador: linhas (data, histórico, débito, crédito, valor).

    D-499: com `centers` (centro de custo a débito e a crédito de cada linha), o par que tem
    centro de custo ganha o registro filho |6110|<c.c. débito>|<c.c. crédito>|<valor>| do leiaute
    oficial do Domínio, com o valor inteiro do par como rateio."""
    rows = list(rows)
    if centers is not None and len(centers) != len(rows):
        raise ReconciliationError("Centros de custo não correspondem aos lançamentos.")
    if not rows:
        raise ReconciliationError("Não há lançamentos para o arquivo Domínio.")
    if len(cnpj) != 14 or not cnpj.isdecimal():
        raise ReconciliationError(
            "A empresa precisa do CNPJ no cadastro para o arquivo do Domínio."
        )
    lines = [f"|0000|{cnpj}|"]
    for index, (occurred_on, history, debit_code, credit_code, amount) in enumerate(rows):
        if amount <= 0:
            raise ReconciliationError("O valor do lançamento deve ser maior que zero.")
        text = _separator_text(history)
        if not text:
            raise ReconciliationError("Lançamento sem histórico não entra no arquivo do Domínio.")
        lines.append("|6000|X||||")
        lines.append(
            "|6100|"
            + occurred_on.strftime("%d/%m/%Y")
            + f"|{_separator_code(debit_code, 'Conta débito')}"
            + f"|{_separator_code(credit_code, 'Conta crédito')}"
            + f"|{amount // 100},{amount % 100:02d}"
            + f"||{text}||||"
        )
        debit_center, credit_center = centers[index] if centers is not None else ("", "")
        if debit_center or credit_center:
            lines.append(
                "|6110|"
                + (_separator_code(debit_center, "Centro de custo") if debit_center else "")
                + "|"
                + (_separator_code(credit_center, "Centro de custo") if credit_center else "")
                + f"|{amount // 100},{amount % 100:02d}|"
            )
    return ("\r\n".join(lines) + "\r\n").encode("ascii")


def render_dominio_separator(entries: Iterable[JournalEntry]) -> bytes:
    """Lançamentos aprovados de uma empresa no leiaute de lote com separador (D-496), com o
    centro de custo no registro 6110 (D-499)."""
    _company, cnpj, rows, centers = _dominio_pairs(entries)
    return render_separator_rows(cnpj, rows, centers)


@dataclass(frozen=True)
class AccountingExportAdapter:
    """A reviewed target contract; no target falls back to another system."""

    target: str
    version: str
    render: Callable[[Iterable[JournalEntry]], bytes]
    extension: str = "csv"
    content_type: str = "text/csv"


# D-496: o Domínio tem dois leiautes; o de lote com separador é o padrão e o 19 (D-380) segue
# como opção na geração do arquivo.
DOMINIO_LAYOUTS: dict[str, AccountingExportAdapter] = {
    "separador": AccountingExportAdapter(
        target=AccountingExport.Target.DOMINIO,
        version="dominio-lote-separador-v1",
        render=render_dominio_separator,
        extension="txt",
        content_type="text/plain",
    ),
    "lote19": AccountingExportAdapter(
        target=AccountingExport.Target.DOMINIO,
        version="dominio-lote19-v1",
        render=render_dominio_lote19,
        extension="txt",
        content_type="text/plain",
    ),
}
DOMINIO_LAYOUT_LABELS = {
    "separador": "Lote com separador (padrão)",
    "lote19": "Leiaute 19 (largura fixa)",
}

ACCOUNTING_EXPORT_ADAPTERS: dict[str, AccountingExportAdapter] = {
    # D-496: chamadas sem leiaute (homologação, prévia, comprovantes) seguem no lote 19; a tela
    # de geração envia o leiaute escolhido, com o separador marcado de início.
    AccountingExport.Target.DOMINIO: DOMINIO_LAYOUTS["lote19"],
}


def get_accounting_export_adapter(target: str, layout: str = "") -> AccountingExportAdapter:
    """Return only an explicitly registered, reviewed export target."""
    if layout and target == AccountingExport.Target.DOMINIO:
        if layout not in DOMINIO_LAYOUTS:
            raise ReconciliationError("Leiaute do Domínio inválido.")
        return DOMINIO_LAYOUTS[layout]
    adapter = ACCOUNTING_EXPORT_ADAPTERS.get(target)
    if adapter is None:
        if target == AccountingExport.Target.SIESCON:
            raise ReconciliationError(
                "Exportação Siescon está bloqueada até registrar layout e adaptador revisados."
            )
        raise ReconciliationError("Destino de exportação contábil inválido.")
    return adapter


@transaction.atomic
def create_export(
    *,
    organization: Organization,
    company: Any,
    start: date,
    end: date,
    actor: object = None,
    reexport_of: AccountingExport | None = None,
    reexport_reason: str = "",
    target: str = AccountingExport.Target.DOMINIO,
    request: object = None,
    layout: str = "",
) -> AccountingExport:
    organization = Organization.objects.select_for_update(no_key=True).get(pk=organization.pk)
    ClientCompany.objects.select_for_update().get(pk=company.pk, organization=organization)
    if start > end:
        raise ReconciliationError("O início do período deve ser anterior ou igual ao fim.")
    adapter = get_accounting_export_adapter(target, layout)
    from apps.hub.accounting_import import export_allowed
    from apps.platform.operation_access import require_operation_access

    approved_version = reexport_of.adapter_version if reexport_of else adapter.version
    if not export_allowed(organization, target, approved_version):
        raise ReconciliationError(
            "Exportação está bloqueada até a homologação real do adaptador neste escritório."
        )
    try:
        require_operation_access(organization, ProductModule.Code.RECONCILIATION)
    except ValueError as exc:
        raise ReconciliationError(str(exc)) from exc
    query = (
        # ``movement`` is optional, therefore this join is outer.  Locking the
        # entry alone keeps export serialization valid on PostgreSQL.
        JournalEntry.objects.select_for_update(of=("self",))
        .select_related("movement")
        .filter(
            organization=organization,
            company=company,
            occurred_on__range=(start, end),
        )
        .exclude(purpose="source_ledger")
    )
    held = None
    if reexport_of is None:
        from apps.hub.double_booking import check_export

        # D-397: automatic entries wait for a newer Razão; the ones it now covers are withdrawn.
        held = check_export(
            organization=organization, company=company, start=start, end=end, withdraw=True
        )
        query = query.filter(state=JournalEntry.State.APPROVED).exclude(id__in=held.held_ids)
    else:
        reexport_of = AccountingExport.objects.select_for_update().get(pk=reexport_of.pk)
        if not export_allowed(organization, target, reexport_of.adapter_version):
            raise ReconciliationError("A versão original não está homologada neste escritório.")
        if (
            reexport_of.organization_id != organization.id
            or reexport_of.company_id != company.id
            or not reexport_reason.strip()
            or len(reexport_reason.strip()) > 240
            or reexport_of.target != target
            or reexport_of.period_start != start
            or reexport_of.period_end != end
            or reexport_of.state
            not in {AccountingExport.State.READY, AccountingExport.State.CONFIRMED}
        ):
            raise ReconciliationError(
                "Reexportação exige original íntegro da empresa, mesmo destino/período e motivo."
            )
        if not reexport_of.entry_ids or len(set(reexport_of.entry_ids)) != len(
            reexport_of.entry_ids
        ):
            raise ReconciliationError("Reexportação: lista original de lançamentos inválida.")
        query = query.filter(id__in=reexport_of.entry_ids)
    entries = list(query.prefetch_related("lines").order_by("occurred_on", "id"))
    if not entries:
        if held is not None and held.held:
            raise ReconciliationError(held.message())
        raise ReconciliationError("Não há lançamentos aprovados novos para exportar.")
    if reexport_of is None:
        selected_ids = {str(entry.pk) for entry in entries}
        prior_ids = AccountingExport.objects.filter(
            organization=organization,
            company=company,
            state__in=[AccountingExport.State.READY, AccountingExport.State.CONFIRMED],
        ).values_list("entry_ids", flat=True)
        if any(selected_ids.intersection(ids) for ids in prior_ids.iterator()):
            raise ReconciliationError("Há lançamentos já exportados; use reexportação explícita.")
        for entry in entries:
            errors = validate_journal_entry(entry)
            if errors:
                raise ReconciliationError(" ".join(errors))
        rendered = adapter.render(entries)
    else:
        if {str(entry.pk) for entry in entries} != set(reexport_of.entry_ids):
            raise ReconciliationError("Reexportação: conjunto original de lançamentos incompleto.")
        try:
            with reexport_of.content.open("rb") as original:
                rendered = original.read()
        except (OSError, ValueError) as exc:
            raise ReconciliationError("Arquivo original indisponível para reexportação.") from exc
        if hashlib.sha256(rendered).hexdigest() != reexport_of.content_hash:
            raise ReconciliationError("O arquivo original diverge do hash; nada foi reexportado.")
    digest = hashlib.sha256(rendered).hexdigest()
    export = AccountingExport(
        organization=organization,
        company=company,
        period_start=start,
        period_end=end,
        target=adapter.target,
        adapter_version=reexport_of.adapter_version if reexport_of else adapter.version,
        state=AccountingExport.State.READY,
        content_hash=digest,
        entry_ids=(
            list(reexport_of.entry_ids) if reexport_of else [str(entry.id) for entry in entries]
        ),
        reexport_of=reexport_of,
        reexport_reason=reexport_reason[:240],
        created_by=actor if isinstance(actor, User) else None,
    )
    # A reexport keeps the original bytes, therefore also the original file type.
    original_suffix = PurePath(reexport_of.content.name or "").suffix if reexport_of else ""
    extension = original_suffix.lstrip(".") or adapter.extension
    export.content.save(
        f"lancamentos-{start.isoformat()}-{end.isoformat()}.{extension}",
        ContentFile(rendered),
        save=False,
    )
    export.save()
    if reexport_of is None:
        JournalEntry.objects.filter(id__in=[entry.id for entry in entries]).update(
            state=JournalEntry.State.EXPORTED
        )
    record_event(
        action="hub.reconciliation.export_created",
        actor=actor,
        organization=organization,
        target=export,
        request=request,
        metadata={"entries": len(entries), "content_hash": digest},
    )
    return export

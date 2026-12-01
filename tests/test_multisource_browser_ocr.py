"""D-434: documentos escaneados lidos no navegador da tela de fechamento. Dados sintéticos."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from django.urls import reverse

from apps.hub.models import ReconciliationSourceFile
from apps.hub.multisource import scanned_documents
from apps.hub.multisource.browser_ocr import (
    MAX_FILES,
    MAX_PAGE_TSV,
    TSV_HEADER,
    parse_first_pass,
    parse_scans,
)
from apps.hub.multisource.common import MultisourceError
from apps.hub.multisource.scanned_documents import (
    _tsv_text,
    documents_from_pages,
    pages_to_reread,
    read_scanned_pdf,
)
from apps.organizations.models import Membership
from test_multisource_documents import OWN, boleto_line
from test_multisource_screen import URL, payload, screen  # noqa: F401 - fixture

HEADER = TSV_HEADER + "\tleft\ttop\twidth\theight\tconf\ttext"
REREAD = "hub:reconciliation-multisource-reread"


def tsv(text: str, confidence: int = 90) -> str:
    """TSV no formato do Tesseract: uma linha por palavra, agrupadas por bloco/parágrafo/linha."""
    rows = [HEADER, "1\t1\t0\t0\t0\t0\t0\t0\t100\t100\t-1\t"]
    for line_number, line in enumerate(text.splitlines(), start=1):
        for word_number, word in enumerate(line.split(), start=1):
            rows.append(
                f"5\t1\t1\t1\t{line_number}\t{word_number}\t0\t0\t10\t10\t{confidence}\t{word}"
            )
    return "\n".join(rows)


BOLETO = (
    "Banco Ficticio 999-9 Recibo do Pagador\n"
    "Beneficiário FORNECEDOR ALFA LTDA\n"
    "CNPJ 22.222.222/0001-22 Nº do Documento 0051845/01\n"
    f"{boleto_line(cents=18300)}"
)
RECEIPT_FIRST = "Recibo de aluguel\nRecebi(emos) de EMPRESA FICTICIA"
RECEIPT_SECOND = "Aluguel 650,00\nSoma 650,00\nLíquido 650,00"


def test_tsv_text_reads_back_the_lines_and_confidence():
    text, confidence = _tsv_text(tsv("Recibo de aluguel\nSoma 650,00", 87))
    assert (text, confidence) == ("Recibo de aluguel\nSoma 650,00", 87)


def test_pages_read_in_the_browser_give_the_same_documents_as_the_command(monkeypatch):
    first = {
        1: _tsv_text(tsv(BOLETO)),
        2: _tsv_text(tsv(BOLETO)),  # ficha repetida do mesmo boleto: conta uma vez
        3: _tsv_text(tsv(RECEIPT_FIRST)),
        4: ("", 0),
    }
    second = {3: _tsv_text(tsv(RECEIPT_SECOND))}
    assert pages_to_reread(first) == {3}

    def fake_ocr(content, *, psm=4, pages=None):
        assert content == b"pdf"
        if psm == 4:
            return first
        assert pages == {3}
        return second

    monkeypatch.setattr(scanned_documents, "ocr_pdf_pages", fake_ocr)
    command = read_scanned_pdf(b"pdf", source="scan.pdf", own_tax_id=OWN)
    browser = documents_from_pages(first, second, source="scan.pdf", own_tax_id=OWN)
    assert browser == command
    assert [(d.page, d.kind, d.amount_cents) for d in browser] == [
        (1, "boleto", 18300),
        (3, "recibo", 65000),
    ]


def scans(*files) -> str:
    return json.dumps({"version": 1, "files": list(files)})


def test_payload_is_validated_before_reading():
    assert parse_scans("") == []
    parsed = parse_scans(
        scans(
            {
                "name": "../scan\x00.pdf",
                "pages": [{"page": 1, "tsv": tsv(BOLETO), "retry_tsv": tsv(RECEIPT_SECOND)}],
            }
        )
    )
    assert parsed[0].name == "..scan.pdf" and parsed[0].pages == 1
    assert parsed[0].second[1][0] == RECEIPT_SECOND
    bad = [
        "{",
        json.dumps({"version": 2, "files": []}),
        scans(*[{"name": "a.pdf", "pages": []}] * (MAX_FILES + 1)),
        scans({"name": "a.pdf", "pages": [{"page": 0, "tsv": ""}]}),
        scans({"name": "a.pdf", "pages": [{"page": True, "tsv": ""}]}),
        scans({"name": "a.pdf", "pages": [{"page": 1, "tsv": ""}, {"page": 1, "tsv": ""}]}),
        scans({"name": "a.pdf", "pages": [{"page": 1, "tsv": "texto livre"}]}),
        scans({"name": "a.pdf", "pages": [{"page": 1, "tsv": HEADER + "x" * MAX_PAGE_TSV}]}),
        scans({"name": 7, "pages": []}),
    ]
    for payload_text in bad:
        with pytest.raises(MultisourceError):
            parse_scans(payload_text)
    with pytest.raises(MultisourceError):
        parse_first_pass(json.dumps({"pages": [{"page": 1, "tsv": "", "retry_tsv": ""}]}).encode())


def test_screen_simulates_with_pages_read_in_the_browser_and_keeps_nothing(screen):  # noqa: F811
    files_before = ReconciliationSourceFile.objects.count()
    ocr = scans(
        {
            "name": "scan.pdf",
            "pages": [
                {"page": 1, "tsv": tsv(BOLETO)},
                {"page": 2, "tsv": tsv(RECEIPT_FIRST), "retry_tsv": tsv(RECEIPT_SECOND)},
            ],
        }
    )
    response = screen["client"].post(reverse(URL), payload(screen["company"], scanned_ocr=ocr))
    page = response.content.decode()
    assert response.status_code == 200
    assert "Documentos escaneados" in page and "2 lidos; 2 de 2 pagamentos com valor" in page
    assert "FORNECEDOR ALFA" not in page.split("Movimentos do mês")[0]  # o TSV não volta à página
    assert ReconciliationSourceFile.objects.count() == files_before
    broken = payload(screen["company"], scanned_ocr="{")
    response = screen["client"].post(reverse(URL), broken)
    assert response.status_code == 400 and "leitura ilegível" in response.content.decode()


def test_page_serves_the_ocr_libraries_from_the_cica_itself(screen):  # noqa: F811
    response = screen["client"].get(reverse(URL))
    page = response.content.decode()
    policy = response["Content-Security-Policy"]
    assert "script-src 'self';" in policy and "unsafe-eval" not in policy  # CSP sem exceção
    assert "hub/vendor/tesseract/tesseract.min.js" in page and "hub/multisource-scans.js" in page
    assert 'data-pdfium-worker-url="/static/hub/multisource-pdfium-worker.js' in page
    assert 'data-pdfium-wasm-url="/static/hub/vendor/pdfium/pdfium.wasm' in page
    assert "pdfjs" not in page  # D-436: o pdf.js saiu
    assert 'name="scanned_ocr" value=""' in page and "o PDF não é enviado" in page
    assert "cdn.jsdelivr" not in page and "unpkg" not in page
    vendor = Path(__file__).resolve().parents[1] / "src/apps/hub/static/hub/vendor"
    for name in (
        "tesseract/tesseract.min.js",
        "tesseract/worker.min.js",
        "tesseract/core/tesseract-core-simd-lstm.wasm.js",
        "tesseract/core/tesseract-core-relaxedsimd-lstm.wasm.js",
        "tesseract/lang/por.traineddata",
        "pdfium/index.browser.js",
        "pdfium/pdfium.wasm",
    ):
        content = (vendor / name).read_bytes()
        assert content and b"sourceMappingURL" not in content[-300:], name
    assert not (vendor / "pdfjs").exists()
    assert (vendor / "pdfium/LICENSE.pdfium").is_file()


def test_reread_returns_only_page_numbers(screen):  # noqa: F811
    client = screen["client"]
    body = {"pages": [{"page": 1, "tsv": tsv(BOLETO)}, {"page": 2, "tsv": tsv(RECEIPT_FIRST)}]}
    response = client.post(reverse(REREAD), json.dumps(body), content_type="application/json")
    assert response.status_code == 200 and response.json() == {"pages": [2]}
    assert response["Cache-Control"] == "no-store, private"
    response = client.post(reverse(REREAD), "{", content_type="application/json")
    assert response.status_code == 400 and "ilegível" in response.json()["detail"]
    assert client.get(reverse(REREAD)).status_code == 405
    membership = screen["membership"]
    membership.role = Membership.Role.AUDITOR
    membership.save(update_fields=["role"])
    response = client.post(reverse(REREAD), json.dumps(body), content_type="application/json")
    assert response.status_code == 403

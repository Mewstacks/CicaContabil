"""D-458: todos os arquivos do fechamento do mês de uma vez. Dados sintéticos."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.hub.multisource import title_position
from apps.hub.multisource.classify import (
    MAX_FILES,
    SCANS,
    Entry,
    Position,
    assign_positions,
    classify,
    classify_pdf_text,
)
from apps.hub.multisource.common import MultisourceError
from apps.organizations.models import Membership
from test_multisource_screen import URL, screen  # noqa: F401 - fixture

CLASSIFY = "hub:reconciliation-multisource-classify"

STATEMENT = (
    "Associado: EMPRESA FICTICIA LTDA\nCooperativa: 0001\nConta: 12345-6\n"
    "Extrato (Período de 01/10/2026 a 31/10/2026)\nData Descrição Documento Valor (R$) Saldo (R$)\n"
    "01/10/2026 PAGAMENTO FATURA CARTAO -10,00 90,00\n"
)
COLLECTION = "Total de Créditos\nRelatório Financeiro Francesinha\nEmpresa Ficticia\n"
INVESTMENT = "Associado: EMPRESA FICTICIA LTDA\nExtrato de Aplicação - Depósito a Prazo\n"
LOAN = "Consulta de Empréstimos\nParcelas do Título\nNro do Título: X1\n"
CARD = "Empresa Ficticia\nVisa Empresas final 0001\nTotal fatura de outubro R$ 10,00\n"
LEDGER = (
    "Data Número Histórico Cta.C.Part.\r\nRAZÃO\r\nEmpresa: EMPRESA FICTICIA LTDA\r\n"
    "PAGTO FATURA CARTAO EXTRATO DE APLICAÇÃO FRANCESINHA\r\n"
)


@pytest.mark.parametrize(
    ("text", "field"),
    [
        (STATEMENT, "statement"),
        (COLLECTION, "collection"),
        (INVESTMENT, "investment"),
        (LOAN, "loan"),
        (CARD, "card"),
        (LEDGER, "ledger"),
        ("", SCANS),
        ("  \n ", SCANS),
        ("Nota fiscal de serviço eletrônica", ""),
    ],
)
def test_pdf_is_recognized_by_its_content(text, field):
    assert classify_pdf_text(text) == field


def test_ledger_and_statement_win_over_words_in_their_history():
    # O Razão e o extrato citam fatura, aplicação e francesinha nos históricos.
    assert classify_pdf_text(LEDGER) == "ledger"
    assert classify_pdf_text(STATEMENT + "APLICACAO Extrato de Aplicação") == "statement"


def test_positions_follow_the_emission_date_against_the_month():
    positions = [
        Position(0, "receivable", date(2026, 11, 23)),
        Position(1, "receivable", date(2026, 10, 19)),
        Position(2, "payable", date(2026, 10, 31)),
    ]
    result = assign_positions(positions, date(2026, 10, 1))
    assert result[1][0] == "receivables" and "abertura" in result[1][1]
    assert result[0][0] == "reference_receivables" and "emitido em 23/11/2026" in result[0][1]
    assert result[2][0] == "payables"  # emitido no último dia do mês ainda é a abertura


def test_without_month_the_older_position_is_the_opening():
    positions = [
        Position(0, "payable", date(2026, 11, 23)),
        Position(1, "payable", date(2026, 10, 19)),
        Position(2, "receivable", None),
    ]
    result = assign_positions(positions, None)
    assert result[1][0] == "payables" and result[0][0] == "reference_payables"
    assert result[2][0] == "receivables"


def test_classify_places_each_file_once_and_flags_the_rest(monkeypatch):
    parsed = {
        b"r1": SimpleNamespace(kind="receivable", emitted_on=date(2026, 10, 19)),
        b"r2": SimpleNamespace(kind="receivable", emitted_on=date(2026, 11, 23)),
    }

    def fake(content):
        if content not in parsed:
            raise MultisourceError("Arquivo não é uma planilha .xls legível.")
        return parsed[content]

    monkeypatch.setattr(title_position, "read_title_position_xls", fake)
    entries = [
        Entry(0, "pdf", text=STATEMENT),
        Entry(1, "PDF", text=STATEMENT),
        Entry(2, "xls", content=b"r2"),
        Entry(3, "xls", content=b"r1"),
        Entry(4, "xls", content=b"outra"),
        Entry(5, "xlsx"),
        Entry(6, "csv"),
        Entry(7, "pdf", text=""),
        Entry(8, "pdf", text=""),
        Entry(9, "docx"),
    ]
    result = {
        row["index"]: (row["field"], row["note"]) for row in classify(entries, date(2026, 10, 1))
    }
    assert result[0][0] == "statement"
    assert result[1][0] == "" and "já há outro arquivo" in result[1][1]
    assert result[2][0] == "reference_receivables" and result[3][0] == "receivables"
    # D-467: a .xls que não é posição vai para o caixa do cliente; a .xlsx chega depois dela.
    assert result[4] == ("cashbook", "Caixa do cliente (planilha)")
    assert result[5][0] == "" and "já há outro arquivo" in result[5][1]
    assert result[6][0] == "ledger"
    assert result[7][0] == SCANS and result[8][0] == SCANS  # vários escaneados juntos
    assert result[9] == ("", "Formato não aceito")


def test_classify_limits_files_and_text():
    with pytest.raises(MultisourceError):
        classify([Entry(i, "csv") for i in range(MAX_FILES + 1)], None)
    with pytest.raises(MultisourceError):
        classify([Entry(0, "pdf", text="x" * (64 * 1024 + 1))], None)


@pytest.mark.django_db
def test_page_offers_all_files_at_once(screen):  # noqa: F811
    page = screen["client"].get(reverse(URL)).content.decode()
    assert 'id="multisource-bulk"' in page and "hub/multisource-bulk.js" in page
    assert f'data-classify-url="{reverse(CLASSIFY)}"' in page
    assert "os escaneados não saem deste computador" in page
    # o campo único não tem nome: os arquivos só vão pelos campos de cada fonte
    bulk = page.split('id="multisource-bulk"', 1)[1].split(">", 1)[0]
    assert "name=" not in bulk


@pytest.mark.django_db
def test_endpoint_answers_the_destination_and_keeps_nothing(screen, monkeypatch):  # noqa: F811
    monkeypatch.setattr(
        title_position,
        "read_title_position_xls",
        lambda content: SimpleNamespace(kind="payable", emitted_on=date(2026, 11, 2)),
    )
    client = screen["client"]
    body = {
        "count": "4",
        "month": "2026-10",
        "ext_0": "pdf",
        "text_0": COLLECTION,
        "ext_1": "pdf",
        "text_1": "",
        "ext_2": "xls",
        "file_2": SimpleUploadedFile("qualquer-nome.xls", b"xls"),
        "ext_3": "xlsx",
    }
    response = client.post(reverse(CLASSIFY), body)
    assert response.status_code == 200
    assert response["Cache-Control"] == "no-store, private"
    fields = [row["field"] for row in response.json()["files"]]
    assert fields == ["collection", SCANS, "reference_payables", "cashbook"]
    assert client.post(reverse(CLASSIFY), {"count": "0"}).status_code == 400
    assert client.post(reverse(CLASSIFY), {"count": "x"}).status_code == 400
    assert client.get(reverse(CLASSIFY)).status_code == 405
    membership = screen["membership"]
    membership.role = Membership.Role.AUDITOR
    membership.save(update_fields=["role"])
    assert client.post(reverse(CLASSIFY), body).status_code == 403


@pytest.mark.django_db
def test_per_file_fields_stay_folded_until_one_has_an_error(screen):  # noqa: F811
    client = screen["client"]
    page = client.get(reverse(URL)).content.decode()
    folded = page.split('<details class="multisource-manual" data-manual', 1)[1]
    assert folded.startswith(">") and "Anexar um por um" in folded
    manual = folded.split("</details>", 1)[0]
    for name in ("statement", "collection", "receivables", "cashbook", "ledger"):
        assert f'name="{name}"' in manual
    # as abas do caixa não são arquivo e ficam à vista
    assert 'name="cashbook_sheet"' not in page and 'name="cash_sheets"' not in page  # D-467
    response = client.post(
        reverse(URL), {"company": str(screen["company"].pk), "action": "simulate"}
    )
    assert '<details class="multisource-manual" data-manual open>' in response.content.decode()

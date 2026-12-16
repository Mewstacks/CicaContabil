"""D-462: outros arquivos do mês como passo 3 da página do resultado. Dados sintéticos."""

from __future__ import annotations

import io
from datetime import date

import pytest
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from openpyxl import Workbook
from tests.test_depara_ledger import BASE, _load, setup  # noqa: F401
from tests.test_direct_use import OCTOBER_BANK, OCTOBER_LEDGER, _october, enabled  # noqa: F401

from apps.audit.models import AuditEvent
from apps.hub.models import AccountingEntry, MonthSourcesSummary

pytestmark = pytest.mark.django_db


def _source(enabled, callbacks):  # noqa: F811
    with callbacks(execute=True):
        _load(enabled, BASE)
        return _october(enabled, OCTOBER_BANK, OCTOBER_LEDGER)


def _cashbook() -> bytes:
    book = Workbook()
    sheet = book.active
    sheet.title = "SICREDI"
    sheet.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    sheet.append([date(2026, 10, 15), "PAGAMENTO FORNECEDOR FICTICIO", None, 43.21])
    sheet.append([date(2026, 10, 15), "DEPOSITO CLIENTE FICTICIO", 90, None])
    stream = io.BytesIO()
    book.save(stream)
    return stream.getvalue()


def _review(client, source):
    response = client.get(reverse("hub:reconciliation-source-review", args=[source.pk]))
    assert response.status_code == 200
    return response.content.decode()


def _post(client, source, **data):
    payload = {"month": "2026-10", "action": "simulate", **data}
    return client.post(reverse("hub:reconciliation-source-month-files", args=[source.pk]), payload)


def test_result_page_has_the_step_with_the_form(enabled, django_capture_on_commit_callbacks):  # noqa: F811
    source = _source(enabled, django_capture_on_commit_callbacks)
    html = _review(enabled["client"], source)
    assert ">Documentos do mês</h2>" in html and 'id="outros-arquivos"' in html
    assert "Anexar um por um" not in html
    assert 'name="month" value="2026-10"' in html
    assert reverse("hub:reconciliation-source-month-files", args=[source.pk]) in html
    assert "data-bulk-input" in html and "data-scans-input" in html
    assert 'name="statement"' not in html and 'name="ledger"' not in html
    assert "Falta anexar: francesinha, planilhas, escaneados" in html


def test_files_are_read_against_this_statement_and_only_the_summary_is_kept(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    source = _source(enabled, django_capture_on_commit_callbacks)
    client = enabled["client"]
    entries = AccountingEntry.objects.count()
    response = _post(
        client,
        source,
        cashbook=SimpleUploadedFile("caixa-ficticio.xlsx", _cashbook()),
        cashbook_sheet="SICREDI",
    )
    assert response.status_code == 302
    assert response["Location"].endswith(
        reverse("hub:reconciliation-source-review", args=[source.pk]) + "#arquivo-dominio"
    )
    summary = MonthSourcesSummary.objects.get(source_file=source)
    assert summary.month == date(2026, 10, 1) and summary.company_id == source.company_id
    assert summary.summary["total"] == len(OCTOBER_BANK)
    assert summary.files == [
        {"label": "Caixa do cliente (planilha .xlsx ou .xls)", "name": "caixa-ficticio.xlsx"}
    ]
    assert "suggestions" not in summary.summary
    # Só mostrar (D-452): nenhum lançamento novo.
    assert AccountingEntry.objects.count() == entries
    assert AuditEvent.objects.filter(action="hub.reconciliation.month_sources_summary").exists()
    html = _review(client, source)
    # D-475: sem a frase do último envio; D-526: com o nome do arquivo e o que ele é.
    assert "Último envio em" not in html
    assert "Arquivos anexados (1)" in html and "<strong>caixa-ficticio.xlsx</strong>" in html
    assert f"de {len(OCTOBER_BANK)} explicados" in html
    assert "Enviar os arquivos de novo" in html
    # D-525: sem “O que os documentos explicaram” nem o conteúdo dela
    assert "documentos explicaram" not in html and "data-multisource-movements" not in html


def test_sending_again_replaces_the_summary(enabled, django_capture_on_commit_callbacks):  # noqa: F811
    source = _source(enabled, django_capture_on_commit_callbacks)
    client = enabled["client"]
    for name in ("primeiro.xlsx", "segundo.xlsx"):
        _post(client, source, cashbook=SimpleUploadedFile(name, _cashbook()))
    summary = MonthSourcesSummary.objects.get(source_file=source)
    assert summary.files[0]["name"] == "segundo.xlsx"


def test_nothing_sent_is_refused_with_a_message(enabled, django_capture_on_commit_callbacks):  # noqa: F811
    source = _source(enabled, django_capture_on_commit_callbacks)
    response = _post(enabled["client"], source)
    assert response.status_code == 302
    texts = [str(m) for m in get_messages(response.wsgi_request)]
    assert texts == ["Selecione ao menos um arquivo do mês."]
    assert not MonthSourcesSummary.objects.exists()


def test_wrong_format_is_refused(enabled, django_capture_on_commit_callbacks):  # noqa: F811
    source = _source(enabled, django_capture_on_commit_callbacks)
    response = _post(
        enabled["client"], source, cashbook=SimpleUploadedFile("caixa.pdf", b"%PDF-1.4")
    )
    texts = [str(m) for m in get_messages(response.wsgi_request)]
    assert texts and "formato .xlsx" in texts[0]
    assert not MonthSourcesSummary.objects.exists()


def test_summary_goes_away_with_the_statement(enabled, django_capture_on_commit_callbacks):  # noqa: F811
    source = _source(enabled, django_capture_on_commit_callbacks)
    _post(enabled["client"], source, cashbook=SimpleUploadedFile("c.xlsx", _cashbook()))
    assert MonthSourcesSummary.objects.filter(source_file=source).exists()
    field = MonthSourcesSummary._meta.get_field("source_file")
    assert field.remote_field.on_delete.__name__ == "CASCADE"


def test_step_three_chains_the_cica_title_position(enabled, django_capture_on_commit_callbacks):  # noqa: F811
    """D-500: a posição gravada em setembro abre outubro; outubro grava a sua e mostra o quadro."""
    from apps.hub.models import TitlePositionMonth

    source = _source(enabled, django_capture_on_commit_callbacks)
    client = enabled["client"]
    TitlePositionMonth.objects.create(
        organization=source.organization,
        company=source.company,
        month=date(2026, 9, 1),
        opening="dominio",
        installments=[
            {
                "kind": "receivable",
                "party_code": "501",
                "party_name": "CLIENTE FICTICIO",
                "document": "9001",
                "ordinal": 1,
                "count": 1,
                "issued_on": "2026-09-02",
                "moved_on": "2026-09-02",
                "due_on": "2026-10-30",
                "amount_cents": 12345,
                "paid_cents": 0,
                "interest_cents": 0,
                "penalty_cents": 0,
                "other_cents": 0,
                "discount_cents": 0,
                "returned_cents": 0,
                "balance_cents": 12345,
                "status": "Aberta",
                "row": 1,
                "gross_cents": 0,
            }
        ],
    )
    response = _post(
        client,
        source,
        cashbook=SimpleUploadedFile("caixa-ficticio.xlsx", _cashbook()),
        cashbook_sheet="SICREDI",
    )
    assert response.status_code == 302
    october = TitlePositionMonth.objects.get(company=source.company, month=date(2026, 10, 1))
    assert october.opening == "cica" and october.source_file_id == source.pk
    assert [item["document"] for item in october.installments] == ["9001"]
    titles = MonthSourcesSummary.objects.get(source_file=source).summary["titles"]
    assert titles["kinds"][0]["cica"] == "123,45" and not titles["has_reference"]
    assert titles["kinds"][0]["opening"] == "posição gerada pela CICA no mês anterior"
    assert [item["name"] for item in titles["kinds"][0]["parties"]] == ["CLIENTE FICTICIO"]
    # D-525: a posição continua calculada e guardada, sem aparecer na página do extrato
    assert "Clientes e fornecedores no fim do mês" not in _review(client, source)

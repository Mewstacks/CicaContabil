"""D-505: vários extratos num envio; a CICA identifica a conta de cada arquivo. Dados sintéticos."""

from __future__ import annotations

import io
import json
from datetime import date

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from openpyxl import Workbook

from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    ReconciliationLedgerMapping,
    ReconciliationSourceFile,
)
from test_account_discovery import discovered as discovered_fixture
from test_account_discovery import discovery_profile, run_import
from test_account_discovery import sources as sources_fixture
from test_account_discovery_navigation import web as web_fixture
from test_discovery_ofx_prefill import synthetic_ofx
from test_discovery_ofx_suggest import BANK_ROWS
from test_upload_any_format import sicredi

sources = sources_fixture
discovered = discovered_fixture
web = web_fixture
pytestmark = pytest.mark.django_db

EXTRA_ROWS = [
    (950, "CAIXA", "1101001001", "A"),
    (951, "CAIXA - FILIAL", "1101001002", "A"),
    (952, "APLICACAO SICREDINVEST", "1101003001", "A"),
    (953, "CAIXA ECONOMICA FEDERAL", "1101002005", "A"),
    (954, "INVESTIMENTOS EM COLIGADAS", "1201001001", "A"),
]


@pytest.fixture
def discovered_profile(organization, sources):
    run_import(organization, sources, apply=True)
    data = discovery_profile(sources)
    for code, name, classification, kind in [*BANK_ROWS, *EXTRA_ROWS]:
        data["snapshot"]["chart_accounts"].append(
            dict(
                chart_company_code=212,
                account_code=code,
                account_name_raw=name,
                classification_raw=classification,
                account_type_raw=kind,
                account_status_raw="A",
                inactive_on_raw=None,
            )
        )
    return data


@pytest.fixture
def direct(settings, organization, web):
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(organization.pk)]
    return web


def chart(discovered, code):
    return discovered.chart_accounts.get(chart_company_code=212, account_code=code)


def ofx(name="sicredi.ofx", **kwargs):
    return SimpleUploadedFile(name, synthetic_ofx(**kwargs), content_type="application/x-ofx")


def cashbook(name="Caixa NOVEMBRO 2026.xlsx"):
    book = Workbook()
    sheet = book.active
    sheet.title = "CAIXA"
    sheet.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    sheet.append([None, "SALDO ANTERIOR", None, None, 1000.0])
    sheet.append([date(2026, 11, 3), "RECEBIDO SICREDI", 300.0, None, None])
    sheet.append([date(2026, 11, 5), "PGTO NF 123 FORNECEDOR", None, 120.5, None])
    buffer = io.BytesIO()
    book.save(buffer)
    return SimpleUploadedFile(name, buffer.getvalue())


def csv(name="extrato.csv"):
    return SimpleUploadedFile(name, b"data,historico,valor\n2026-10-02,TARIFA,-10\n")


def identify(client, company_id, files):
    return client.post(
        reverse("hub:reconciliation-upload-identify"),
        {"company": str(company_id), "files": files},
    )


def send(client, company_id, files, choices=None):
    return client.post(
        reverse("hub:reconciliation-upload"),
        {
            "purpose": "general",
            "company": str(company_id),
            "financial_account": "",
            "origin": "bank_statement",
            "file_accounts": json.dumps(choices) if choices is not None else "",
            "files": files,
        },
    )


def test_reads_every_file_and_fills_only_what_it_knows(direct, discovered):
    response = identify(
        direct["client"],
        direct["coverage"].company_id,
        [ofx(), cashbook(), csv(), SimpleUploadedFile("sicredi.pdf", sicredi())],
    )
    assert response.status_code == 200
    data = response.json()
    rows = {row["name"]: row for row in data["files"]}
    assert rows["sicredi.ofx"]["account"] == f"dominio:{chart(discovered, 901).pk}"
    assert rows["sicredi.ofx"]["recognized"].startswith("OFX · banco 748")
    assert rows["sicredi.ofx"]["month"] == "2026-09"
    caixa = rows["Caixa NOVEMBRO 2026.xlsx"]
    assert caixa["account"] == f"disponivel:{chart(discovered, 950).pk}"  # não a CAIXA - FILIAL
    assert caixa["month"] == "2026-11" and caixa["recognized"] == "Planilha com aba CAIXA"
    assert rows["extrato.csv"]["account"] == "" and rows["extrato.csv"]["asks_month"]
    assert rows["sicredi.pdf"]["account"] == f"dominio:{chart(discovered, 901).pk}"
    assert data["ready"] is False
    values = {item["value"] for item in data["options"]}
    labels = {item["value"]: item["label"] for item in data["options"]}
    assert labels[f"dominio:{chart(discovered, 901).pk}"] == "BANCO SICREDI · conta 901"
    assert f"disponivel:{chart(discovered, 952).pk}" in values  # aplicação do circulante
    assert f"disponivel:{chart(discovered, 954).pk}" not in values  # investimento de longo prazo
    assert f"disponivel:{chart(discovered, 953).pk}" not in values  # Caixa Econômica não é caixa
    assert not FinancialAccount.objects.exists()
    assert not ReconciliationSourceFile.objects.exists()


def test_batch_registers_each_account_and_imports_every_file(direct, discovered):
    company = direct["coverage"].company_id
    itau = f"dominio:{chart(discovered, 902).pk}"
    response = send(
        direct["client"],
        company,
        [ofx(), cashbook(), csv()],
        [
            {"name": "sicredi.ofx", "account": "", "month": ""},
            {"name": "Caixa NOVEMBRO 2026.xlsx", "account": "", "month": ""},
            {"name": "extrato.csv", "account": itau, "month": "2026-10"},
        ],
    )
    assert response.status_code == 302, response.content.decode()[:2000]
    accounts = {item.ledger_code: item for item in FinancialAccount.objects.filter(company=company)}
    assert set(accounts) == {"901", "902", "950"}
    assert accounts["901"].account_reference == "748:0101:00012345-6"
    caixa = accounts["950"]
    assert caixa.account_reference.startswith("plano:") and caixa.name == "CAIXA"
    # D-513: o Caixa também é ligado ao Razão, no mês da planilha.
    razao = ReconciliationLedgerMapping.objects.get(financial_account=caixa)
    assert razao.scope["bank_account_code"] == 950
    assert razao.scope["bank_inflow_side"] == "debit"
    assert razao.provenance["period_scope"]["allowed_months"] == ["2026-11"]
    mapping = ReconciliationLedgerMapping.objects.get(financial_account=accounts["902"])
    assert "2026-10" in mapping.provenance["period_scope"]["allowed_months"]
    by_name = {
        item.original_filename: item.financial_account.ledger_code
        for item in ReconciliationSourceFile.objects.select_related("financial_account")
    }
    assert by_name == {
        "sicredi.ofx": "901",
        "Caixa NOVEMBRO 2026.xlsx": "950",
        "extrato.csv": "902",
    }
    assert set(ReconciliationSourceFile.objects.values_list("origin", flat=True)) == {
        ReconciliationSourceFile.Origin.BANK_STATEMENT
    }


def test_a_file_without_an_account_blocks_the_whole_batch(direct, discovered):
    response = send(direct["client"], direct["coverage"].company_id, [ofx(), csv()])
    assert response.status_code == 400
    html = response.content.decode()
    assert "extrato.csv: Escolha a conta deste arquivo." in html
    assert "Nada foi importado nem cadastrado" in html
    assert not FinancialAccount.objects.exists()
    assert not ReconciliationSourceFile.objects.exists()


def test_new_bank_account_from_a_file_without_identity_needs_the_month(direct, discovered):
    itau = f"dominio:{chart(discovered, 902).pk}"
    response = send(
        direct["client"],
        direct["coverage"].company_id,
        [csv()],
        [{"name": "extrato.csv", "account": itau, "month": ""}],
    )
    assert response.status_code == 400
    assert "Informe o mês deste extrato." in response.content.decode()
    assert not FinancialAccount.objects.exists()


def test_registered_account_is_found_by_the_ofx_identity(direct, discovered):
    company = direct["coverage"].company_id
    first = send(direct["client"], company, [ofx()])
    assert first.status_code == 302
    account = FinancialAccount.objects.get()
    data = identify(direct["client"], company, [ofx("outubro.ofx", rows=3)]).json()
    assert data["files"][0]["account"] == str(account.pk)
    assert data["files"][0]["reason"] == "Conta cadastrada com esta identificação"
    assert data["ready"] is True


def test_ofx_of_another_company_is_refused_before_anything(direct, discovered, organization):
    other = ClientCompany.objects.exclude(pk=direct["coverage"].company_id).first() or (
        ClientCompany.objects.create(organization=organization, name="Outra sintética")
    )
    FinancialAccount.objects.create(
        organization=organization,
        company=other,
        name="Sicredi da outra",
        bank_code="748",
        account_reference="748:0101:00012345-6",
    )
    data = identify(direct["client"], direct["coverage"].company_id, [ofx()]).json()
    assert "já cadastrada na empresa" in data["files"][0]["error"]
    response = send(direct["client"], direct["coverage"].company_id, [ofx(), cashbook()])
    assert response.status_code == 400
    assert FinancialAccount.objects.count() == 1
    assert not ReconciliationSourceFile.objects.exists()


def test_choice_outside_the_list_is_refused(direct, discovered):
    response = send(
        direct["client"],
        direct["coverage"].company_id,
        [csv()],
        [{"name": "extrato.csv", "account": "disponivel:00000000-0000-0000-0000-000000000000"}],
    )
    assert response.status_code == 400
    assert "Escolha uma conta da lista." in response.content.decode()


def test_changed_files_after_reading_are_refused(direct, discovered):
    response = send(
        direct["client"],
        direct["coverage"].company_id,
        [csv()],
        [{"name": "outro.csv", "account": ""}],
    )
    assert response.status_code == 400
    assert "Os arquivos mudaram depois da leitura" in response.content.decode()


def test_without_direct_use_the_reading_is_refused(web, discovered):
    response = identify(web["client"], web["coverage"].company_id, [ofx()])
    assert response.status_code == 403


def test_direct_use_dialog_shows_the_new_steps(direct, discovered):
    html = direct["client"].get(reverse("hub:reconciliation")).content.decode()
    assert "Conta de cada arquivo" in html and "Extratos do mês" in html
    assert 'name="file_accounts"' in html
    assert reverse("hub:reconciliation-upload-identify") in html
    assert "Importar todos" in html


def _pdf(name):
    from test_month_statements_actions import _blank_pdf

    return SimpleUploadedFile(name, _blank_pdf(), content_type="application/pdf")


def test_cef_and_investment_pdfs_find_their_accounts(direct, discovered, monkeypatch):
    from apps.hub.bank_evidence import StatementEvidence
    from apps.hub.multisource.investment import parse_investment_text
    from test_month_statements_actions import PAGE_1, PAGE_2

    calls = {"cef": 0}

    def cef(content):
        calls["cef"] += 1
        if calls["cef"] % 2:  # o primeiro PDF de cada leitura é o da CEF
            return StatementEvidence(date(2026, 11, 1), date(2026, 11, 30), "", "", 0, 0, ())
        return None

    monkeypatch.setattr("apps.hub.bank_evidence.read_caixa_app_pdf", cef)
    monkeypatch.setattr(
        "apps.hub.multisource.investment.read_investment_pdf",
        lambda content: parse_investment_text([PAGE_1, PAGE_2]),
    )
    data = identify(
        direct["client"],
        direct["coverage"].company_id,
        [_pdf("extrato caixa.pdf"), _pdf("extrato aplicação.pdf")],
    ).json()
    cef_row, investment = data["files"]
    assert cef_row["recognized"] == "PDF da Caixa Econômica (app)"
    assert cef_row["account"] == f"dominio:{chart(discovered, 953).pk}"
    assert cef_row["month"] == "2026-11" and cef_row["asks_month"] is True
    assert investment["recognized"] == "Extrato de aplicação do Sicredi"
    assert investment["account"] == f"disponivel:{chart(discovered, 952).pk}"


def test_batch_of_one_month_opens_the_month_page(direct, discovered):
    """D-506 item 6: extratos de um mês só abrem a importação desse mês."""
    company = direct["coverage"].company_id
    response = send(
        direct["client"],
        company,
        [ofx(), ofx("itau.ofx", bank="341", branch="0202", account="55555-1")],
        [
            {"name": "sicredi.ofx", "account": "", "month": ""},
            {"name": "itau.ofx", "account": f"dominio:{chart(discovered, 902).pk}", "month": ""},
        ],
    )
    assert response.status_code == 302, response.content.decode()[:2000]
    assert response["Location"] == reverse("hub:reconciliation-month", args=[company, "2026-09"])

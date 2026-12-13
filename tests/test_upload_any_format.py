"""D-473: the statement in any format registers the account inside the import. Synthetic data."""

from __future__ import annotations

import re
from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from reportlab.pdfgen.canvas import Canvas

from apps.hub.account_auto_link import (
    STATEMENT_EVIDENCE,
    read_statement_identity,
    sicredi_pdf_identity,
)
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    ReconciliationLedgerMapping,
    ReconciliationSourceFile,
)
from test_account_discovery import discovered as discovered_fixture
from test_account_discovery import sources as sources_fixture
from test_account_discovery_navigation import web as web_fixture
from test_discovery_ofx_prefill import synthetic_ofx
from test_discovery_ofx_suggest import discovered_profile as profile_fixture
from test_statement_repeated_files import money

sources = sources_fixture
discovered_profile = profile_fixture
discovered = discovered_fixture
web = web_fixture
pytestmark = pytest.mark.django_db


def sicredi(start="01/10/2026", end="31/10/2026", rows=(("05/10/2026", "PIX RECEBIDO", 1500),)):
    """Validated Sicredi layout with the cooperative/account printed as in the real statement."""
    stream = BytesIO()
    canvas = Canvas(stream, pagesize=(612, 792))
    canvas.setFont("Helvetica", 9)
    canvas.drawString(40, 760, "Cooperativa: 0101")
    canvas.drawString(40, 745, "Conta: 98765-4")
    canvas.drawString(40, 725, f"Extrato (Período de {start} a {end})")
    for x, title in ((40, "Data"), (120, "Descrição"), (350, "Documento")):
        canvas.drawString(x, 700, title)
    canvas.drawString(450, 700, "Valor (R$)")
    canvas.drawString(520, 700, "Saldo (R$)")
    canvas.drawString(120, 680, "SALDO ANTERIOR")
    balance = 1_000_000
    canvas.drawRightString(590, 680, money(balance))
    for i, (day, text, cents) in enumerate(rows):
        balance += cents
        y = 660 - i * 20
        canvas.drawString(40, y, day)
        canvas.drawString(120, y, text)
        canvas.drawRightString(500, y, money(cents))
        canvas.drawRightString(590, y, money(balance))
    canvas.showPage()
    canvas.save()
    return stream.getvalue()


def bank(discovered, code=901):
    return discovered.chart_accounts.get(chart_company_code=212, account_code=code)


def file(content: bytes, name: str) -> SimpleUploadedFile:
    return SimpleUploadedFile(name, content)


def send(client, company_id, value, files, **extra):
    return client.post(
        reverse("hub:reconciliation-upload"),
        {
            "purpose": "general",
            "company": str(company_id),
            "financial_account": value,
            "origin": "bank_statement",
            "files": files,
            **extra,
        },
    )


def test_sicredi_pdf_identity_is_read_as_printed():
    identity = sicredi_pdf_identity(sicredi())
    assert identity is not None
    assert identity.account_reference == "748:0101:98765-4"
    assert identity.source == "pdf"
    assert identity.months == ("2026-10",)
    assert sicredi_pdf_identity(b"%PDF-1.4 not a statement") is None


def test_ofx_in_the_same_upload_wins_over_the_pdf():
    files = [file(sicredi(), "outubro.pdf"), file(synthetic_ofx(), "setembro.ofx")]
    identity = read_statement_identity(files)
    assert identity is not None and identity.source == "ofx"
    assert identity.account_reference == "748:0101:00012345-6"
    assert all(item.read() for item in files)  # every file can still be read afterwards


def test_chart_account_is_linked_by_a_sicredi_pdf_only(web, discovered):
    coverage = web["coverage"]
    response = send(
        web["client"],
        coverage.company_id,
        f"dominio:{bank(discovered).pk}",
        [file(sicredi(), "extrato sicredi 10.2026.pdf")],
    )
    assert response.status_code == 302
    account = FinancialAccount.objects.get()
    assert account.account_reference == "748:0101:98765-4"
    assert account.bank_code == "748"
    mapping = ReconciliationLedgerMapping.objects.get(financial_account=account)
    assert mapping.scope["bank_account_code"] == 901
    assert mapping.provenance["period_scope"]["allowed_months"] == ["2026-10"]
    notes = [item.get("note") for item in mapping.provenance["confirmations"]]
    assert STATEMENT_EVIDENCE in notes
    source = ReconciliationSourceFile.objects.get()
    assert source.kind == ReconciliationSourceFile.Kind.PDF
    assert source.financial_account_id == account.pk
    assert source.origin == ReconciliationSourceFile.Origin.BANK_STATEMENT
    page = web["client"].get(response["Location"], follow=True).content.decode()
    assert "748:0101:98765-4" in page and "lida do PDF do Sicredi" in page


def test_pdf_crossing_months_releases_every_month(web, discovered):
    rows = (("28/09/2026", "TARIFA", -1000), ("02/10/2026", "PIX", 2500))
    response = send(
        web["client"],
        web["coverage"].company_id,
        f"dominio:{bank(discovered).pk}",
        [file(sicredi("01/09/2026", "31/10/2026", rows), "set-out.pdf")],
    )
    assert response.status_code == 302
    mapping = ReconciliationLedgerMapping.objects.get()
    assert mapping.provenance["period_scope"]["allowed_months"] == ["2026-09", "2026-10"]


def test_csv_on_a_chart_account_needs_no_bank_nor_branch(web, discovered):
    """D-504: the key comes from the company and the chart account; typed values are ignored."""
    company = ClientCompany.objects.get(pk=web["coverage"].company_id)
    response = send(
        web["client"],
        company.pk,
        f"dominio:{bank(discovered).pk}",
        [file(b"data;historico;valor\n2026-10-05;PIX;15,00\n", "extrato.csv")],
        new_bank_code="104",
        new_account_reference="0001 000123-4",
        statement_month="2026-10",
        new_inflow_side="credit",
    )
    assert response.status_code == 302
    account = FinancialAccount.objects.get()
    assert account.account_reference == f"plano:{company.dominio_code}:901"
    assert account.bank_code == "plano"
    mapping = ReconciliationLedgerMapping.objects.get(financial_account=account)
    assert mapping.scope["bank_inflow_side"] == "credit"
    assert mapping.provenance["period_scope"]["allowed_months"] == ["2026-10"]
    assert ReconciliationSourceFile.objects.get().kind == ReconciliationSourceFile.Kind.CSV
    page = web["client"].get(response["Location"]).content.decode()
    assert "cadastrada pela conta 901 do plano" in page


def test_a_later_ofx_is_adopted_by_the_chart_key_account(web, discovered):
    """D-504: the first OFX is accepted and kept; another bank account is refused afterwards."""
    company = ClientCompany.objects.get(pk=web["coverage"].company_id)
    send(
        web["client"],
        company.pk,
        f"dominio:{bank(discovered).pk}",
        [file(b"data;historico;valor\n2026-09-05;PIX;15,00\n", "extrato.csv")],
        statement_month="2026-09",
    )
    account = FinancialAccount.objects.get()
    response = send(
        web["client"], company.pk, str(account.pk), [file(synthetic_ofx(), "setembro.ofx")]
    )
    assert response.status_code == 302, response.content.decode()[:2000]
    account.refresh_from_db()
    assert account.account_reference == f"plano:{company.dominio_code}:901"
    assert account.ofx_account_reference == "748:0101:00012345-6"
    assert ReconciliationSourceFile.objects.filter(kind="ofx", financial_account=account).exists()
    other = send(
        web["client"],
        company.pk,
        str(account.pk),
        [file(synthetic_ofx(account="99999-9"), "outra.ofx")],
    )
    assert other.status_code in {200, 302, 400}
    assert not ReconciliationSourceFile.objects.filter(original_filename="outra.ofx").exists()
    account.refresh_from_db()
    assert account.ofx_account_reference == "748:0101:00012345-6"


def test_typed_fields_are_ignored_when_the_file_identifies_the_account(web, discovered):
    response = send(
        web["client"],
        web["coverage"].company_id,
        f"dominio:{bank(discovered).pk}",
        [file(sicredi(), "outubro.pdf")],
        new_bank_code="001",
        new_account_reference="outra conta",
        statement_month="2026-12",
    )
    assert response.status_code == 302
    assert FinancialAccount.objects.get().account_reference == "748:0101:98765-4"


def test_without_month_nothing_is_imported_and_step_two_stays_open(web, discovered):
    value = f"dominio:{bank(discovered).pk}"
    response = send(
        web["client"],
        web["coverage"].company_id,
        value,
        [file(b"data;valor\n2026-10-01;10\n", "extrato.csv")],
    )
    assert response.status_code == 400
    html = response.content.decode()
    assert "Informe o mês do extrato no passo 2" in html
    assert "Preencha código do banco" not in html
    option = re.search(rf'<option value="{value}"[^>]*>', html)
    assert option is not None, "new-account option missing"
    assert " selected" in option.group(0), option.group(0)
    assert "data-new-account-fields hidden" not in html
    assert "data-new-account-bank hidden" in html
    assert not FinancialAccount.objects.exists()
    assert not ReconciliationSourceFile.objects.exists()


def test_statement_only_account_still_asks_for_bank_and_account(
    web, discovered, organization, settings
):
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(organization.pk)]
    company = ClientCompany.objects.create(
        organization=organization, name="Sem banco no plano", dominio_code="55"
    )
    response = send(
        web["client"],
        company.pk,
        f"extrato:{company.pk}",
        [file(b"data;valor\n2026-10-01;10\n", "extrato.csv")],
        statement_month="2026-10",
    )
    assert response.status_code == 400
    assert "Preencha código do banco e agência e conta no passo 2" in response.content.decode()
    assert not FinancialAccount.objects.filter(company=company).exists()


def test_statement_only_account_from_a_pdf(web, discovered, organization, settings):
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(organization.pk)]
    company = ClientCompany.objects.create(
        organization=organization, name="Sem banco no plano", dominio_code="55"
    )
    response = send(web["client"], company.pk, f"extrato:{company.pk}", [file(sicredi(), "a.pdf")])
    assert response.status_code == 302
    account = FinancialAccount.objects.get(company=company)
    assert account.account_reference == "748:0101:98765-4"
    assert account.ledger_code == ""
    assert not ReconciliationLedgerMapping.objects.filter(financial_account=account).exists()
    assert ReconciliationSourceFile.objects.get().financial_account_id == account.pk


def test_import_dialog_is_a_timeline_with_the_account_form_in_step_two(web, discovered):
    html = web["client"].get(reverse("hub:reconciliation")).content.decode()
    assert "data-upload-timeline" in html
    for title in ("Empresa", "Conta do banco", "Arquivos"):
        assert f">{title}</span>" in html
    option = f'value="dominio:{bank(discovered).pk}"'
    assert option in html
    tail = html.split(option)[1][:200]
    assert 'data-new-account="chart"' in tail and 'data-inflow-side="debit"' in tail
    assert 'name="new_bank_code"' in html and 'name="statement_month"' in html
    assert "data-new-account-fields hidden" in html


def test_a_later_ofx_of_an_account_already_registered_is_refused(web, discovered, organization):
    """D-504 keeps D-397: the OFX of a bank account already registered is not adopted."""
    company = ClientCompany.objects.get(pk=web["coverage"].company_id)
    send(
        web["client"],
        company.pk,
        f"dominio:{bank(discovered).pk}",
        [file(b"data;historico;valor\n2026-09-05;PIX;15,00\n", "extrato.csv")],
        statement_month="2026-09",
    )
    account = FinancialAccount.objects.get()
    other_company = ClientCompany.objects.create(
        organization=organization, name="Outra empresa", dominio_code="77"
    )
    FinancialAccount.objects.create(
        organization=organization,
        company=other_company,
        name="Sicredi da outra",
        bank_code="748",
        account_reference="748:0101:00012345-6",
    )
    send(web["client"], company.pk, str(account.pk), [file(synthetic_ofx(), "setembro.ofx")])
    account.refresh_from_db()
    assert account.ofx_account_reference == ""
    assert not ReconciliationSourceFile.objects.filter(original_filename="setembro.ofx").exists()

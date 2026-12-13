"""D-385: Domínio bank accounts appear in the import form and are linked from the OFX."""

from __future__ import annotations

import pytest
from django.urls import reverse

from apps.hub.models import FinancialAccount, ReconciliationLedgerMapping, ReconciliationSourceFile
from test_account_discovery import discovered as discovered_fixture
from test_account_discovery import sources as sources_fixture
from test_account_discovery_navigation import web as web_fixture
from test_discovery_ofx_prefill import synthetic_ofx, upload
from test_discovery_ofx_suggest import discovered_profile as profile_fixture

sources = sources_fixture
discovered_profile = profile_fixture
discovered = discovered_fixture
web = web_fixture
pytestmark = pytest.mark.django_db


def bank(discovered, code=901):
    return discovered.chart_accounts.get(chart_company_code=212, account_code=code)


def send(client, coverage, value, files, origin="accounting"):
    return client.post(
        reverse("hub:reconciliation-upload"),
        {
            "purpose": "general",
            "company": str(coverage.company_id),
            "financial_account": value,
            "origin": origin,
            "files": files,
        },
    )


def test_bank_accounts_of_the_chart_are_listed_for_the_company(web, discovered):
    html = web["client"].get(reverse("hub:reconciliation")).content.decode()
    assert f'value="dominio:{bank(discovered).pk}"' in html
    assert "BANCO SICREDI · conta 901 (cadastra pelo extrato)" in html
    assert f'data-company-id="{web["coverage"].company_id}"' in html
    assert f'value="dominio:{bank(discovered, 903).pk}"' not in html  # cota capital


def test_choosing_the_account_with_an_ofx_links_and_imports(web, discovered):
    coverage = web["coverage"]
    response = send(
        web["client"], coverage, f"dominio:{bank(discovered).pk}", [upload(synthetic_ofx())]
    )
    assert response.status_code == 302
    account = FinancialAccount.objects.get()
    assert account.company_id == coverage.company_id
    assert account.account_reference == "748:0101:00012345-6"
    mapping = ReconciliationLedgerMapping.objects.get(financial_account=account)
    assert mapping.scope["bank_account_code"] == 901
    assert mapping.scope["bank_inflow_side"] == "debit"
    source = ReconciliationSourceFile.objects.get()
    assert source.financial_account_id == account.pk
    assert source.origin == ReconciliationSourceFile.Origin.BANK_STATEMENT
    html = web["client"].get(reverse("hub:reconciliation")).content.decode()
    assert f'value="dominio:{bank(discovered).pk}"' not in html
    again = send(web["client"], coverage, str(account.pk), [upload(synthetic_ofx(rows=3), "b.ofx")])
    assert again.status_code == 302
    assert FinancialAccount.objects.count() == 1


def test_without_identity_nothing_is_linked(web, discovered):
    """D-504: a CSV on a chart account needs no bank nor branch, only the month of the statement."""
    csv = upload(b"data,valor\n2026-09-01,10\n", "extrato.csv")
    response = send(web["client"], web["coverage"], f"dominio:{bank(discovered).pk}", [csv])
    assert response.status_code == 400
    html = response.content.decode()
    assert "Informe o mês do extrato no passo 2" in html
    assert "Preencha código do banco e agência e conta" not in html
    assert not FinancialAccount.objects.exists()
    assert not ReconciliationSourceFile.objects.exists()


def test_invalid_or_foreign_value_is_refused(web, discovered):
    for value in ("dominio:nao-uuid", "dominio:00000000-0000-0000-0000-000000000000"):
        response = send(web["client"], web["coverage"], value, [upload(synthetic_ofx())])
        assert response.status_code == 400
    assert not FinancialAccount.objects.exists()


def test_import_requests_the_razao_and_follows_it_on_one_page(web, discovered, organization):
    from django.utils import timezone

    from apps.intelligence.models import EdgeAgent, NativeLedgerCollection

    EdgeAgent.objects.create(
        organization=organization,
        label="Conexão sintética",
        fingerprint="synthetic-auto-ledger",
        shared_secret="synthetic-only",
        status="active",
        is_official=True,
        last_seen_at=timezone.now(),
    )
    coverage = web["coverage"]
    response = send(
        web["client"], coverage, f"dominio:{bank(discovered).pk}", [upload(synthetic_ofx())]
    )
    assert response.status_code == 302
    assert response["Location"].startswith(reverse("hub:reconciliation-ledger-request"))
    assert "month=2026-09" in response["Location"] and "auto=1" in response["Location"]
    job = NativeLedgerCollection.objects.get()
    account = FinancialAccount.objects.get()
    assert job.financial_account_id == account.pk
    assert job.scope["period_start"] == "2026-09-01"
    assert job.bank_source_id == ReconciliationSourceFile.objects.get().pk
    page = web["client"].get(response["Location"])
    assert page.status_code == 200
    again = send(web["client"], coverage, str(account.pk), [upload(synthetic_ofx(rows=3), "c.ofx")])
    assert again.status_code == 302
    assert NativeLedgerCollection.objects.count() == 1


def test_without_agent_import_still_lands_on_the_razao_page(web, discovered):
    response = send(
        web["client"], web["coverage"], f"dominio:{bank(discovered).pk}", [upload(synthetic_ofx())]
    )
    assert response.status_code == 302
    assert response["Location"].startswith(reverse("hub:reconciliation-ledger-request"))
    assert FinancialAccount.objects.count() == 1


def test_imports_list_offers_the_conference(web, discovered):
    send(
        web["client"], web["coverage"], f"dominio:{bank(discovered).pk}", [upload(synthetic_ofx())]
    )
    from apps.hub.models import ReconciliationRun

    ReconciliationRun.objects.update(state="review")
    source = ReconciliationSourceFile.objects.get()
    html = web["client"].get(reverse("hub:reconciliation")).content.decode()
    assert reverse("hub:reconciliation-source-review", args=[source.pk]) in html
    assert "Abrir conferência" in html


def _ofx_dates(dates, prefix="D396"):
    transactions = "".join(
        f"<STMTTRN><TRNTYPE>DEBIT<DTPOSTED>{day}<TRNAMT>-1{index}.50"
        f"<FITID>{prefix}-{index}<MEMO>Movimento sintetico {index}</STMTTRN>"
        for index, day in enumerate(dates)
    )
    return (
        "OFXHEADER:100\nDATA:OFXSGML\n<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS>"
        "<BANKACCTFROM><BANKID>748<BRANCHID>0101<ACCTID>00012345-6"
        f"<ACCTTYPE>CHECKING</BANKACCTFROM><BANKTRANLIST>{transactions}</BANKTRANLIST>"
        "</STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>"
    ).encode()


def test_second_month_and_crossing_months_request_every_razao(web, discovered, organization):
    """D-396: an import-made link (D-385) extends itself to each month the OFX covers."""
    from django.utils import timezone

    from apps.intelligence.models import EdgeAgent, NativeLedgerCollection

    EdgeAgent.objects.create(
        organization=organization,
        label="Conexão sintética",
        fingerprint="synthetic-auto-ledger",
        shared_secret="synthetic-only",
        status="active",
        is_official=True,
        last_seen_at=timezone.now(),
    )
    coverage = web["coverage"]
    send(web["client"], coverage, f"dominio:{bank(discovered).pk}", [upload(synthetic_ofx())])
    account = FinancialAccount.objects.get()
    response = send(
        web["client"],
        coverage,
        str(account.pk),
        [upload(_ofx_dates(["20260928", "20261002"]), "cruza.ofx")],
        origin="bank_statement",
    )
    assert response.status_code == 302
    months = sorted(NativeLedgerCollection.objects.values_list("scope__period_start", flat=True))
    assert months == ["2026-09-01", "2026-10-01"]
    mapping = ReconciliationLedgerMapping.objects.get(financial_account=account)
    assert mapping.provenance["period_scope"]["allowed_months"] == ["2026-09", "2026-10"]
    assert mapping.scope["bank_account_code"] == 901
    response = send(
        web["client"],
        coverage,
        str(account.pk),
        [upload(_ofx_dates(["20261105", "20261110"], "NOV"), "nov.ofx")],
        origin="bank_statement",
    )
    assert response.status_code == 302
    assert "month=2026-11" in response["Location"]
    assert NativeLedgerCollection.objects.filter(scope__period_start="2026-11-01").exists()

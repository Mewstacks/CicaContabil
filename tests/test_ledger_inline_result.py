"""D-474: the Razão is asked and followed in step 2 of the statement result. Synthetic data."""

from __future__ import annotations

import re

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.hub.models import FinancialAccount, ReconciliationSourceFile
from apps.intelligence.models import EdgeAgent, NativeLedgerCollection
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


@pytest.fixture
def direct(web, discovered, organization, settings):
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(organization.pk)]
    return web


def agent(organization):
    return EdgeAgent.objects.create(
        organization=organization,
        label="Conexão sintética",
        fingerprint="synthetic-inline-ledger",
        shared_secret="synthetic-only",
        status="active",
        is_official=True,
        last_seen_at=timezone.now(),
    )


def import_ofx(direct, discovered):
    chart = discovered.chart_accounts.get(chart_company_code=212, account_code=901)
    return direct["client"].post(
        reverse("hub:reconciliation-upload"),
        {
            "purpose": "general",
            "company": str(direct["coverage"].company_id),
            "financial_account": f"dominio:{chart.pk}",
            "origin": "bank_statement",
            "files": [upload(synthetic_ofx())],
        },
    )


def test_ofx_import_opens_the_result_with_the_search_in_step_two(direct, discovered, organization):
    agent(organization)
    response = import_ofx(direct, discovered)
    assert response.status_code == 302
    source = ReconciliationSourceFile.objects.get()
    location = response["Location"]
    assert location.startswith(reverse("hub:reconciliation-source-review", args=[source.pk]))
    assert location.endswith("#passo-razao")
    assert NativeLedgerCollection.objects.count() == 1
    html = direct["client"].get(location.split("#")[0]).content.decode()
    assert 'id="passo-razao"' in html
    assert "Razão de 09/2026" in html and "data-ledger-progress" in html
    assert "data-ledger-status-url=" in html
    assert 'name="return_to"' not in html  # one search per account and month (D-403)
    assert "Lendo o extrato" in html  # the file is still being read: same page, no redirect


def test_step_two_asks_the_razao_again_and_comes_back(
    direct, discovered, organization, django_capture_on_commit_callbacks
):
    agent(organization)
    with django_capture_on_commit_callbacks(execute=True):
        import_ofx(direct, discovered)
    NativeLedgerCollection.objects.update(state=NativeLedgerCollection.State.FAILED)
    source = ReconciliationSourceFile.objects.get()
    page = reverse("hub:reconciliation-source-review", args=[source.pk])
    html = direct["client"].get(page + "?start=2026-09-01&end=2026-09-30").content.decode()
    form = re.search(
        r'<form method="post" action="[^"]+" class="conference-ledger-form".*?</form>', html, re.S
    )
    assert form is not None
    fields = dict(re.findall(r'name="([a-z_]+)" value="([^"]*)"', form.group(0)))
    assert fields["return_to"] == "result" and fields["month"] == "2026-09"
    response = direct["client"].post(reverse("hub:reconciliation-ledger-request"), fields)
    assert response.status_code == 302
    assert response["Location"].startswith(page) and response["Location"].endswith("#passo-razao")
    assert NativeLedgerCollection.objects.count() == 2
    again = direct["client"].get(response["Location"].split("#")[0]).content.decode()
    assert "Razão de 09/2026" in again and "data-ledger-progress" in again
    assert "Lendo o extrato" not in again


def test_without_connection_step_two_says_why_and_offers_no_button(
    direct, discovered, django_capture_on_commit_callbacks
):
    with django_capture_on_commit_callbacks(execute=True):
        import_ofx(direct, discovered)
    source = ReconciliationSourceFile.objects.get()
    assert FinancialAccount.objects.count() == 1
    html = direct["client"].get(
        reverse("hub:reconciliation-source-review", args=[source.pk])
    ).content.decode()
    assert 'class="ledger-inline-message"' in html
    assert 'class="conference-ledger-form"' not in html
    assert reverse("hub:reconciliation-ledger-request") + "?" not in html


def test_other_offices_keep_the_ledger_page(web, discovered, organization):
    agent(organization)
    response = import_ofx(web, discovered)
    assert response["Location"].startswith(reverse("hub:reconciliation-ledger-request"))

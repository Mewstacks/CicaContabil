"""D-453: empresas novas entram no ciclo quando o Domínio tiver extrato importado. Sintético."""

from __future__ import annotations

import io
import json
from datetime import date

import pytest
from django.core.management import call_command
from tests.test_dominio_sources import complete, source_office, statement_snapshot  # noqa: F401

from apps.hub import dominio_statement_discovery as discovery
from apps.hub.models import ClientCompany, FinancialAccount
from apps.intelligence.models import DominioSourceCollection

pytestmark = pytest.mark.django_db
NOVEMBER = date(2026, 11, 1)


@pytest.fixture
def office(source_office, settings, monkeypatch):  # noqa: F811
    agent, company, user = source_office
    org = company.organization
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(org.pk)]
    for code in ("38", "39"):
        ClientCompany.objects.create(organization=org, name=f"Sintética {code}", dominio_code=code)
    links = []

    def fake_link(**kwargs):
        links.append((kwargs["company"].dominio_code, kwargs["account_code"], kwargs["months"]))
        return None, kwargs["months"]

    monkeypatch.setattr("apps.hub.dominio_statement_link.link_from_dominio_statement", fake_link)
    return agent, org, user, links


def _statements(code):
    return DominioSourceCollection.objects.filter(
        company__dominio_code=code, kind=DominioSourceCollection.Kind.STATEMENT
    )


def test_month_is_the_previous_one_from_day_16():
    assert discovery.discovery_month(date(2026, 12, 15)) is None
    assert discovery.discovery_month(date(2026, 12, 16)) == NOVEMBER
    assert discovery.discovery_month(date(2027, 1, 20)) == date(2026, 12, 1)


def test_candidates_leave_out_cycle_linked_inactive_and_codeless_companies(office):
    _agent, org, _user, _links = office
    cycle = ClientCompany.objects.get(dominio_code="38")
    FinancialAccount.objects.create(
        organization=org,
        company=cycle,
        name="Banco",
        account_reference="dominio-extrato:38:5",
        ledger_code="5",
    )
    ClientCompany.objects.filter(dominio_code="39").update(active=False)
    ClientCompany.objects.create(organization=org, name="Sem código", dominio_code="")
    assert [c.dominio_code for c in discovery.candidates(org)] == ["37"]


def test_pass_asks_once_per_company_within_the_limit_and_links_what_has_items(office):
    agent, org, user, links = office
    first = discovery.run_discovery(org, NOVEMBER, actor=user, limit=2)
    assert first["pedidos"] == 2
    assert [c for c in ("37", "38", "39") if _statements(c).exists()] == ["37", "38"]
    second = discovery.run_discovery(org, NOVEMBER, actor=user, limit=2)
    assert second["pedidos"] == 1 and second["aguardando"] == 2  # 39 now; 37 and 38 not again
    # 37: statement of account 8 with items and account 9 without; 38: empty statement.
    job = _statements("37").get()
    snapshot = statement_snapshot(job.scope, accounts=(8, 9))
    assert complete(agent, job, snapshot).status_code == 200
    empty = _statements("38").get()
    assert complete(agent, empty, statement_snapshot(empty.scope, items=[])).status_code == 200
    third = discovery.run_discovery(org, NOVEMBER, actor=user, limit=2)
    assert third["vinculadas"] == ["37/8"] and third["sem_extrato"] == 1
    assert links == [("37", 8, ["2026-11"])]
    assert third["pedidos"] == 0
    assert _statements("38").count() == 1  # an empty statement is not asked again


def test_scheduled_pass_needs_day_16_direct_use_and_a_reviewer(office, settings, monkeypatch):
    _agent, _org, user, _links = office
    assert discovery.run_all(date(2026, 12, 4)) == []
    assert discovery.run_all(date(2026, 12, 16)) == []  # no reviewed cycle link yet
    monkeypatch.setattr(discovery, "office_actor", lambda _office: user)
    reports = discovery.run_all(date(2026, 12, 16))
    assert [r["pedidos"] for r in reports] == [3]
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    assert discovery.run_all(date(2026, 12, 17)) == []


def test_command_runs_one_pass(office, monkeypatch):
    _agent, org, user, _links = office
    monkeypatch.setattr(discovery, "office_actor", lambda _office: user)
    out = io.StringIO()
    call_command(
        "descobrir_extratos_dominio",
        escritorio=str(org.pk),
        competencia="2026-11",
        limite=1,
        stdout=out,
    )
    assert json.loads(out.getvalue())["pedidos"] == 1

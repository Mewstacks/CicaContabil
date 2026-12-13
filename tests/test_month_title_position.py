"""D-500: notas do mês pelo agente, posição de títulos gerada pela CICA e conciliação."""

# ruff: noqa: F811
from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pytest
from tests.test_dominio_sources import (  # noqa: F401
    complete,
    notes_snapshot,
    post,
    snapshot_for,
    source_office,
)

from apps.hub.dominio_source_requests import (
    load_snapshot,
    month_issued_notes,
    request_month_sources,
)
from apps.hub.models import TitlePositionMonth
from apps.hub.month_title_position import (
    conciliation,
    month_positions,
    record_month_position,
    with_issued,
)
from apps.hub.multisource.dominio_sources import issued_from_snapshot
from apps.hub.multisource.matching import PositionDifference
from apps.hub.multisource.title_position import (
    PAYABLE,
    RECEIVABLE,
    PositionInstallment,
    TitlePosition,
)
from apps.intelligence import dominio_notes_contract as notes
from apps.intelligence.models import DominioSourceCollection

pytestmark = pytest.mark.django_db
OCTOBER = date(2026, 10, 1)


def item(document, party="7", balance=10000, *, kind=RECEIVABLE, due=date(2026, 10, 20), row=1):
    return PositionInstallment(
        kind=kind,
        party_code=party,
        party_name=f"PARTE {party}",
        document=document,
        ordinal=1,
        count=1,
        issued_on=date(2026, 9, 1),
        moved_on=date(2026, 9, 1),
        due_on=due,
        amount_cents=10000,
        paid_cents=10000 - balance,
        interest_cents=0,
        penalty_cents=0,
        other_cents=0,
        discount_cents=0,
        returned_cents=0,
        balance_cents=balance,
        status="Aberta",
        row=row,
    )


def position(kind, *items):
    return TitlePosition(kind, "Sintética", "", None, tuple(items), 0, 0, 0, ())


def notes_job(source_office):
    _agent, company, user = source_office
    (job,) = request_month_sources(
        company=company, actor=user, month=OCTOBER, kinds=frozenset({"issued_notes"})
    )
    return job


def test_notes_contract_and_queue_by_agent_version(source_office):
    agent, company, _user = source_office
    job = notes_job(source_office)
    assert job.kind == "issued_notes" and job.contract_hash == notes.contract_hash()
    for version in ("1.0.14", "1.0.15"):  # versões antigas nunca recebem as notas
        response = post(agent, "agent-v2-sources-next", {"version": version})
        assert response.json()["job"] is None
    response = post(agent, "agent-v2-sources-next", {"version": "1.0.16"})
    assert response.json()["job"]["version"] == notes.VERSION
    wrong = notes_snapshot(job.scope)
    wrong["queries"]["receivable_issued"][0]["posted_on"] = "2026-11-02"
    assert complete(agent, job, wrong).status_code == 400  # fora do mês
    two = notes_snapshot(
        job.scope,
        [
            ("payable", 9, 1, "77", "FORNECEDOR A", "100.00", "10"),
            ("payable", 9, 2, "78", "FORNECEDOR A", "100.00", "20"),
        ],
    )
    assert complete(agent, job, two).status_code == 400  # mesma nota, dois números
    response = complete(agent, job, notes_snapshot(job.scope))
    assert response.status_code == 200, response.content
    assert response.json()["result"]["receivable"] == {"installments": 1, "notes": 1}
    assert month_issued_notes(company, OCTOBER).pk == job.pk


def test_issued_installments_are_open_and_numbered_by_due_date(source_office):
    agent, _company, _user = source_office
    job = notes_job(source_office)
    data = notes_snapshot(
        job.scope,
        [
            ("receivable", 40, 2, "31001", "CLIENTE NOVO", "300.00", "28"),
            ("receivable", 40, 1, "31001", "CLIENTE NOVO", "200.00", "14"),
            ("payable", 9, 1, "77", "FORNECEDOR A", "0.00", "10"),
        ],
    )
    assert complete(agent, job, data).status_code == 200
    job.refresh_from_db()
    received = issued_from_snapshot(load_snapshot(job), RECEIVABLE)
    assert [(i.document, i.ordinal, i.count, i.balance_cents) for i in received] == [
        ("31001", 2, 2, 30000),
        ("31001", 1, 2, 20000),
    ]
    assert issued_from_snapshot(load_snapshot(job), PAYABLE) == []  # sem valor não é título


def test_issued_notes_are_added_once():
    opening = position(RECEIVABLE, item("10", row=3))
    merged = with_issued(opening, [item("10", row=1), item("11", row=1)])
    assert [(i.document, i.row) for i in merged.installments] == [("10", 3), ("11", 4)]
    assert merged.reported_balance_cents == 20000


def test_first_month_uses_dominio_then_the_cica_position_chains(source_office, monkeypatch):
    agent, company, _user = source_office
    job = notes_job(source_office)
    assert complete(agent, job, notes_snapshot(job.scope)).status_code == 200
    opening = position(RECEIVABLE, item("10"))
    monkeypatch.setattr(
        "apps.hub.month_sources_step.dominio_positions",
        lambda company, month, skip: ({"receivables": opening}, []),
    )
    positions, plan = month_positions(company, OCTOBER, set())
    assert plan.opening == {RECEIVABLE: "dominio", PAYABLE: "none"}
    assert plan.issued_read and plan.issued_notes == 1
    assert [i.document for i in positions["receivables"].installments] == ["10", "31001"]
    TitlePositionMonth.objects.create(
        organization=company.organization,
        company=company,
        month=date(2026, 9, 1),
        opening="dominio",
        installments=[
            {
                **item("55", balance=4000).__dict__,
                "issued_on": "2026-08-01",
                "moved_on": None,
                "due_on": "2026-09-30",
            }
        ],
    )
    positions, plan = month_positions(company, OCTOBER, {"payables"})
    assert plan.opening == {RECEIVABLE: "cica", PAYABLE: "file"}
    assert plan.previous_month == date(2026, 9, 1)
    chained = positions["receivables"].installments
    assert [(i.document, i.balance_cents) for i in chained] == [("55", 4000), ("31001", 50000)]
    assert chained[0].due_on == date(2026, 9, 30)


def test_record_saves_the_closing_position_and_reconciles_by_party(source_office):
    _agent, company, user = source_office
    paid, open_title, issued = item("10", "7"), item("11", "7"), item("12", "8", row=2)
    result = SimpleNamespace(
        installments={i.key: i for i in (paid, open_title, issued)},
        closing={paid.key: 0, open_title.key: 10000, issued.key: 10000},
        differences=[
            PositionDifference(
                RECEIVABLE, "baixado na simulação, aberto na referência", paid.label, 0, 10000
            )
        ],
    )
    reference = position(RECEIVABLE, paid, open_title, issued)
    output = SimpleNamespace(result=result, positions={"reference_receivables": reference})
    plan = SimpleNamespace(
        opening={RECEIVABLE: "dominio", PAYABLE: "none"},
        issued_read=True,
        issued_notes=1,
        previous_month=None,
    )
    source = SimpleNamespace(company=company)
    view = record_month_position(source=source, month=OCTOBER, actor=user, output=output, plan=plan)
    stored = TitlePositionMonth.objects.get(company=company, month=OCTOBER)
    assert stored.opening == "dominio" and stored.issued_read
    assert sorted(i["document"] for i in stored.installments) == ["11", "12"]
    receivable = view["kinds"][0]
    assert (receivable["cica"], receivable["dominio"], receivable["difference"]) == (
        "200,00",
        "300,00",
        "-100,00",
    )
    assert [p["name"] for p in receivable["parties"]] == ["PARTE 7"]  # a parte 8 confere
    assert receivable["parties"][0]["titles"][0]["outcome"] == "baixado só na CICA"
    assert view["kinds"][1]["parties"] == [] and view["has_reference"]


def test_without_any_position_nothing_is_saved(source_office):
    _agent, company, user = source_office
    output = SimpleNamespace(
        result=SimpleNamespace(installments={}, closing={}, differences=[]), positions={}
    )
    plan = SimpleNamespace(
        opening={RECEIVABLE: "none", PAYABLE: "none"},
        issued_read=False,
        issued_notes=0,
        previous_month=None,
    )
    source = SimpleNamespace(company=company)
    assert (
        record_month_position(source=source, month=OCTOBER, actor=user, output=output, plan=plan)
        is None
    )
    assert not TitlePositionMonth.objects.exists()
    view = conciliation(output, plan)
    assert view["has_reference"] is False and not view["issued_read"]


def test_request_positions_also_asks_for_the_notes(source_office):
    _agent, company, user = source_office
    request_month_sources(
        company=company,
        actor=user,
        month=OCTOBER,
        kinds=frozenset({"title_position", "settlements", "issued_notes"}),
    )
    kinds = set(DominioSourceCollection.objects.values_list("kind", flat=True))
    assert kinds == {"title_position", "settlements", "issued_notes"}


def test_d502_parties_sorted_by_largest_difference_in_stored_summaries():
    from apps.hub.month_title_position import sorted_titles

    data = {
        "titles": {
            "kinds": [
                {
                    "parties": [
                        {"name": "A", "difference": "-10,00"},
                        {"name": "B", "difference": "7.564,22"},
                        {"name": "C", "difference": "-73.470,45"},
                    ]
                }
            ]
        }
    }
    names = [p["name"] for p in sorted_titles(data)["titles"]["kinds"][0]["parties"]]
    assert names == ["C", "B", "A"]
    assert sorted_titles({"other": 1}) == {"other": 1}


def test_d502_negative_money_shows_sign_before_currency():
    from apps.hub.templatetags.nfse_format import reais

    assert reais("-73.470,45") == "-R$ 73.470,45"
    assert reais("1.752,50") == "R$ 1.752,50"

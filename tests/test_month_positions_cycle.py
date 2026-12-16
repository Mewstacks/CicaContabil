"""D-530: posição de títulos do Domínio buscada sozinha. Dados sintéticos."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from tests.test_dominio_sources import source_office  # noqa: F401  (fixture reuse)

from apps.hub import month_positions_cycle as cycle
from apps.hub.dominio_source_requests import (
    month_settlements,
    month_sources,
    positions_pending,
    request_month_sources,
)
from apps.hub.models import (
    FinancialAccount,
    MonthSourcesSummary,
    NormalizedMovement,
    ReconciliationRun,
    ReconciliationSourceFile,
)
from apps.hub.month_sources_step import position_status
from apps.intelligence.models import DominioSourceCollection

pytestmark = pytest.mark.django_db
BRT = ZoneInfo("America/Sao_Paulo")
NOV = date(2026, 11, 1)
NOW = datetime(2026, 12, 16, 10, 10, tzinfo=BRT)
ALL = {
    ("title_position", date(2026, 11, 1)),
    ("title_position", date(2026, 12, 1)),
    ("settlements", date(2026, 11, 1)),
    ("issued_notes", date(2026, 11, 1)),
}


def _statement(company, user, *days):
    account, _ = FinancialAccount.objects.get_or_create(
        organization=company.organization,
        company=company,
        account_reference="748:1",
        defaults={"name": "Banco"},
    )
    source = ReconciliationSourceFile.objects.create(
        organization=company.organization,
        company=company,
        financial_account=account,
        origin="bank_statement",
        original_filename=f"extrato-{days[0]}.ofx",
        content_hash=f"{days[0]}".ljust(64, "0"),
        size_bytes=1,
        uploaded_by=user,
    )
    run = ReconciliationRun.objects.create(organization=company.organization, source_file=source)
    for index, day in enumerate(days):
        NormalizedMovement.objects.create(
            organization=company.organization,
            company=company,
            financial_account=account,
            source_file=source,
            run=run,
            occurred_on=day,
            description="PIX",
            amount_cents=1000,
            direction="inflow",
            source_key=f"{day}-{index}",
        )
    return source


@pytest.fixture
def office(source_office, settings):  # noqa: F811
    _agent, company, user = source_office
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(company.organization_id)]
    return company, user


def _asked():
    return set(
        DominioSourceCollection.objects.filter(state="queued").values_list(
            "kind", "reference_month"
        )
    )


def _receive(at):
    DominioSourceCollection.objects.filter(state="queued").update(state="captured", completed_at=at)


def test_a_closed_month_is_asked_once_and_only_what_is_missing(office):
    company, user = office
    _statement(company, user, date(2026, 11, 10), date(2026, 12, 3))
    assert cycle.position_companies() == [company]
    assert cycle.run_company(company, now=NOW) == {"2026-11": "4 pedido(s)"}
    assert _asked() == ALL
    assert {job.requested_by for job in DominioSourceCollection.objects.all()} == {user}
    # a fila não duplica; dezembro, em andamento, espera terminar
    assert cycle.run_company(company, now=NOW) == {"2026-11": "em dia"}
    assert DominioSourceCollection.objects.count() == 4


def test_an_open_month_is_read_again_after_twenty_hours_and_an_old_one_is_not(office):
    company, user = office
    _statement(company, user, date(2026, 11, 10))
    cycle.run_company(company, now=NOW)
    _receive(NOW)
    assert cycle.run_company(company, now=NOW + timedelta(hours=19)) == {"2026-11": "em dia"}
    assert cycle.run_company(company, now=NOW + timedelta(hours=21)) == {"2026-11": "4 pedido(s)"}
    _receive(NOW + timedelta(hours=21))
    # março: fora da janela e da releitura de itens em aberto
    later = datetime(2027, 3, 20, 10, 10, tzinfo=BRT)
    assert cycle.run_company(company, now=later) == {"2026-11": "em dia"}


def test_a_photo_taken_before_the_month_ended_is_read_again(office):
    company, user = office
    _statement(company, user, date(2026, 11, 10))
    cycle.run_company(company, now=NOW)
    _receive(datetime(2026, 11, 20, 10, 0, tzinfo=BRT))
    later = datetime(2027, 3, 20, 10, 10, tzinfo=BRT)
    cycle.run_company(company, now=later)
    # a abertura (posição de 31/10) já estava fechada em 20/11
    assert _asked() == ALL - {("title_position", date(2026, 11, 1))}


def test_a_failed_reading_waits_before_trying_again(office):
    company, user = office
    _statement(company, user, date(2026, 11, 10))
    cycle.run_company(company, now=NOW)
    DominioSourceCollection.objects.update(state="failed", created_at=NOW)
    assert cycle.run_company(company, now=NOW + timedelta(hours=2)) == {"2026-11": "em dia"}
    cycle.run_company(company, now=NOW + timedelta(hours=21))
    assert _asked() == ALL


def test_the_last_position_is_used_while_a_newer_one_is_on_the_way(office):
    company, user = office
    _statement(company, user, date(2026, 11, 10))
    cycle.run_company(company, now=NOW)
    _receive(NOW)
    first = month_sources(company, NOV)["closing_position"]
    settled = month_settlements(company, NOV)
    cycle.run_company(company, now=NOW + timedelta(hours=21))
    assert positions_pending(company, NOV) == "queued"
    assert month_sources(company, NOV)["closing_position"] == first
    assert month_settlements(company, NOV) == settled
    status = position_status(company, NOV, user)
    assert status["state"] == "updating" and status["button"] == ""
    assert "de 16/12/2026, 10:10." in status["text"]


def test_without_anyone_with_access_nothing_is_asked(office, membership):
    company, user = office
    _statement(company, user, date(2026, 11, 10))
    membership.is_active = False
    membership.save()
    assert cycle.run_company(company, now=NOW) == {"2026-11": "sem responsável com acesso"}
    assert not DominioSourceCollection.objects.exists()


def test_offices_without_direct_use_are_left_out(office, settings):
    company, user = office
    source = _statement(company, user, date(2026, 11, 10))
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    run = ReconciliationRun.objects.get(source_file=source)
    assert cycle.position_companies() == []
    assert cycle.request_after_run(str(run.pk)) == {}


def test_a_statement_that_comes_in_asks_for_its_own_months(office, monkeypatch):
    from apps.hub import tasks

    company, user = office
    _statement(company, user, date(2026, 10, 10))
    source = _statement(company, user, date(2026, 11, 10))
    run = ReconciliationRun.objects.get(source_file=source)
    monkeypatch.setattr(tasks, "process_run", lambda *_a, **_k: {"state": "review"})
    monkeypatch.setattr("apps.hub.auto_confirm.auto_confirm_after_run", lambda _run: 0)
    monkeypatch.setattr("django.utils.timezone.now", lambda: NOW)
    tasks.process_reconciliation_run(str(run.pk))
    assert _asked() == ALL


def test_the_cycle_asks_for_each_company_and_a_failure_is_contained(office, monkeypatch):
    from apps.hub import tasks

    company, user = office
    _statement(company, user, date(2026, 11, 10))
    asked = []
    monkeypatch.setattr(tasks.month_positions_company_task, "delay", asked.append)
    tasks.dominio_statement_cycle_task()
    assert asked == [str(company.pk)]

    def explode(*_args, **_kwargs):
        raise RuntimeError("falha sintética")

    monkeypatch.setattr(cycle, "run_company", explode)
    assert cycle.run_company_safely(company.pk) == {"erro": True}


def test_the_status_says_the_date_and_what_to_do(office, monkeypatch):
    company, user = office
    source = _statement(company, user, date(2026, 11, 10))
    monkeypatch.setattr("django.utils.timezone.now", lambda: NOW)
    assert position_status(company, date(2026, 12, 1), user)["text"] == (
        "A posição de títulos do Domínio é buscada sozinha quando o mês terminar."
    )
    missing = position_status(company, NOV, user)
    assert missing["state"] == "missing" and missing["button"] == "Buscar agora"
    cycle.run_company(company, now=NOW)
    assert position_status(company, NOV, user)["state"] == "waiting"
    _receive(NOW)
    assert position_status(company, NOV, user) == {
        "state": "ready",
        "text": "Posição de títulos do Domínio de 16/12/2026, 10:10.",
        "button": "Atualizar",
    }
    summary = MonthSourcesSummary.objects.create(
        organization=company.organization,
        source_file=source,
        company=company,
        month=NOV,
        summary={"missing": {"has_reference": False}},
    )
    assert "envie-os de novo" in position_status(company, NOV, user)["text"]
    summary.summary = {"missing": {"has_reference": True}}
    summary.save()
    assert "envie-os de novo" not in position_status(company, NOV, user)["text"]
    DominioSourceCollection.objects.update(completed_at=datetime(2026, 11, 20, 9, 0, tzinfo=BRT))
    assert "antes de o mês acabar" in position_status(company, NOV, user)["text"]


def test_the_manual_request_reads_again_what_already_came(office):
    company, user = office
    kinds = frozenset({"title_position", "settlements", "issued_notes"})
    request_month_sources(company=company, actor=user, month=NOV, kinds=kinds)
    _receive(NOW)
    request_month_sources(company=company, actor=user, month=NOV, kinds=kinds, refresh=True)
    assert _asked() == ALL


def test_the_page_sends_the_request_to_the_form_address():
    """O formulário tem um botão name="action": `form.action` seria o botão, não o endereço."""
    script = Path("src/apps/hub/static/hub/month-positions.js").read_text()
    assert 'fetch(form.getAttribute("action")' in script and "fetch(form.action" not in script


def test_someone_outside_the_office_has_no_button(office, membership):
    company, user = office
    assert position_status(company, NOV, user)["button"] == "Buscar agora"
    membership.is_active = False
    membership.save()
    assert position_status(company, NOV, user)["button"] == ""


def _next(agent):
    from tests.test_dominio_sources import post

    return post(agent, "agent-v2-sources-next", {"version": "1.0.16"}).json()["job"]["id"]


def test_whoever_is_waiting_goes_before_the_automatic_round(source_office, office):  # noqa: F811
    """D-531: a passagem automática pede primeiro, mas o pedido de uma pessoa sai na frente."""
    agent, company, user = source_office
    _statement(company, user, date(2026, 10, 10), date(2026, 11, 10))
    cycle.run_company(company, now=NOW)
    jobs = DominioSourceCollection.objects
    assert jobs.filter(background=True).count() == jobs.count() == 7
    first = jobs.order_by("created_at", "id").first()
    assert _next(agent) == str(first.pk)
    kinds = frozenset({"title_position", "settlements", "issued_notes"})
    request_month_sources(company=company, actor=user, month=NOV, kinds=kinds, refresh=True)
    assert jobs.count() == 7  # promovidos, sem pedir de novo
    ahead = jobs.filter(background=False)
    assert set(ahead.values_list("kind", "reference_month")) == ALL
    assert _next(agent) == str(ahead.order_by("created_at", "id").first().pk)


def test_a_statement_that_comes_in_goes_before_the_automatic_round(office):
    company, user = office
    source = _statement(company, user, date(2026, 11, 10))
    cycle.run_company(company, now=NOW)
    assert not DominioSourceCollection.objects.filter(background=False).exists()
    cycle.run_company(company, now=NOW, months=[NOV])
    assert not DominioSourceCollection.objects.filter(background=True).exists()
    assert source.company == company

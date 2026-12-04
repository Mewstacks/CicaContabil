"""D-448: ciclo mensal automático do extrato do Domínio. Dados sintéticos."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from tests.test_dominio_sources import complete, source_office, statement_snapshot  # noqa: F401

from apps.hub import dominio_statement_cycle as cycle
from apps.hub.models import FinancialAccount, NormalizedMovement
from apps.intelligence.models import DominioSourceCollection

pytestmark = pytest.mark.django_db
BRT = ZoneInfo("America/Sao_Paulo")


def test_window_keeps_the_previous_month_and_the_one_before_until_day_15():
    assert cycle.window_months(date(2026, 12, 3)) == [date(2026, 11, 1), date(2026, 10, 1)]
    assert cycle.window_months(date(2026, 12, 16)) == [date(2026, 11, 1)]
    assert cycle.window_months(date(2027, 1, 15)) == [date(2026, 12, 1), date(2026, 11, 1)]
    # Nada antes de setembro de 2026.
    assert cycle.window_months(date(2026, 10, 5)) == [date(2026, 9, 1)]


@pytest.fixture
def cycled(source_office, settings, monkeypatch):  # noqa: F811
    agent, company, user = source_office
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(company.organization_id)]
    account = FinancialAccount.objects.create(
        organization=company.organization,
        company=company,
        name="Banco (extrato do Domínio)",
        bank_code="dominio",
        account_reference="dominio-extrato:37:8",
        ledger_code="8",
    )
    FinancialAccount.objects.create(  # conta por OFX: fora do ciclo
        organization=company.organization,
        company=company,
        name="Banco por OFX",
        bank_code="748",
        account_reference="748:0101:123",
        ledger_code="9",
    )
    ledger_calls = []
    razao_months = set()
    monkeypatch.setattr(cycle, "_actor", lambda _account: user)
    monkeypatch.setattr(cycle, "_link_month", lambda *_args: None)
    monkeypatch.setattr(
        "apps.hub.ledger_requests.request_ledger",
        lambda **kwargs: ledger_calls.append((kwargs["month"], kwargs["request_key"])),
    )
    monkeypatch.setattr("apps.hub.ledger_requests._mapping", lambda _account: {"revision": "r"})
    monkeypatch.setattr("apps.hub.direct_use._ledger_months", lambda _account: razao_months)
    return agent, account, ledger_calls, razao_months


def _statements(account):
    return DominioSourceCollection.objects.filter(
        company=account.company, kind=DominioSourceCollection.Kind.STATEMENT
    ).order_by("created_at")


def test_cycle_requests_only_the_statement_and_the_razao_then_imports(cycled):
    agent, account, ledger_calls, razao_months = cycled
    assert cycle.cycle_accounts() == [account]
    now = datetime(2026, 11, 20, 10, 10, tzinfo=BRT)
    first = cycle.run_account_cycle(account, now=now)
    assert first == {
        "2026-10": {
            "extrato": "extrato pedido",
            "Razão": "Razão pedido",
            "importação": "aguardando o Razão do mês",
        }
    }
    # Só o extrato vai para a fila: as posições de títulos não se repetem no ciclo.
    assert DominioSourceCollection.objects.filter(company=account.company).count() == 1
    again = cycle.run_account_cycle(account, now=now + timedelta(hours=2))
    assert again["2026-10"]["extrato"] == "extrato aguardando o agente"
    # O pedido do Razão usa a mesma chave no mesmo dia; o próprio pedido não se repete.
    assert ledger_calls[0] == ledger_calls[1]
    job = _statements(account).get()
    assert complete(agent, job, statement_snapshot(job.scope)).status_code == 200
    received = now + timedelta(hours=3)
    DominioSourceCollection.objects.filter(pk=job.pk).update(completed_at=received)
    razao_months.add((2026, 10))
    done = cycle.run_account_cycle(account, now=now + timedelta(hours=4))
    assert done["2026-10"]["extrato"] == "extrato recente"
    assert done["2026-10"]["importação"]["new"] == 2
    assert NormalizedMovement.objects.filter(financial_account=account).count() == 2
    # Depois de 20 horas o extrato é pedido de novo; o que já entrou não entra outra vez.
    later = cycle.run_account_cycle(account, now=received + timedelta(hours=20, minutes=1))
    assert later["2026-10"]["extrato"] == "extrato pedido"
    assert _statements(account).count() == 2
    assert NormalizedMovement.objects.filter(financial_account=account).count() == 2


def test_cycle_task_fans_out_and_one_failure_does_not_stop_the_others(cycled, monkeypatch):
    from apps.hub.tasks import dominio_statement_cycle_task

    _agent, account, _calls, _months = cycled

    def explode(_account, **_kwargs):
        raise RuntimeError("falha sintética")

    monkeypatch.setattr(cycle, "run_account_cycle", explode)
    assert dominio_statement_cycle_task() == 1
    assert cycle.run_account_cycle_safely(account.pk) == {"erro": True}


def test_cycle_skips_offices_without_direct_use(cycled, settings):
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    assert cycle.cycle_accounts() == []


def test_ofx_account_switched_by_d450_enters_the_cycle_only_from_its_start(cycled):
    _agent, account, _calls, _months = cycled
    ofx = FinancialAccount.objects.get(account_reference="748:0101:123")
    FinancialAccount.objects.filter(pk=ofx.pk).update(dominio_statement_from=date(2026, 11, 1))
    assert {a.pk for a in cycle.cycle_accounts()} == {account.pk, ofx.pk}
    ofx.refresh_from_db()
    report = cycle.run_account_cycle(ofx, now=datetime(2026, 12, 3, 10, 10, tzinfo=BRT))
    # Outubro fica com o OFX; só novembro segue o extrato do Domínio.
    assert list(report) == ["2026-11"]
    assert cycle.run_account_cycle_safely(ofx.pk) != {"erro": True}


def test_razao_keeps_being_read_while_the_month_has_open_items(cycled):
    """D-451 item 2: past day 15, October's Razão is still asked until 31/12 if items are open."""
    agent, account, ledger_calls, razao_months = cycled
    now = datetime(2026, 11, 20, 10, 10, tzinfo=BRT)
    cycle.run_account_cycle(account, now=now)
    job = _statements(account).get()
    assert complete(agent, job, statement_snapshot(job.scope)).status_code == 200
    razao_months.add((2026, 10))
    imported = cycle.run_account_cycle(account, now=now + timedelta(hours=1))
    assert imported["2026-10"]["importação"]["new"] == 2  # nothing in the Razão: both stay open
    december = cycle.run_account_cycle(account, now=datetime(2026, 12, 20, 10, 10, tzinfo=BRT))
    assert december["2026-10"] == {"Razão": "Razão pedido", "motivo": "itens em aberto"}
    assert ledger_calls[-1][0] == date(2026, 10, 1)
    january = cycle.run_account_cycle(account, now=datetime(2027, 1, 2, 10, 10, tzinfo=BRT))
    assert "2026-10" not in january
    assert cycle.open_item_months(account, date(2026, 12, 31)) == [date(2026, 10, 1)]
    assert cycle.open_item_months(account, date(2027, 1, 1)) == []

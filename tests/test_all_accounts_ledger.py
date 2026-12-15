"""D-513: “Para você decidir” confere todas as contas; Caixa e Aplicação têm Razão. Fictício."""

from __future__ import annotations

from datetime import date

import pytest
from tests.test_depara_ledger import _load, setup  # noqa: F401  (fixture reuse)

from apps.hub import plan_ledger_link as plan
from apps.hub.direct_use import post_unbooked
from apps.hub.direct_use_ui import movement_outcomes
from apps.hub.double_booking import is_similar, ledger_index
from apps.hub.models import (
    FinancialAccount,
    JournalEntry,
    LedgerAccount,
    NormalizedMovement,
    ReconciliationLedgerMapping,
    ReconciliationRule,
    ReconciliationRun,
    ReconciliationSourceFile,
)
from apps.hub.month_missing import FLAGGED_REASON, without_booked
from apps.hub.month_rules import with_actions, with_rules
from apps.hub.title_auto import account_for_company
from test_account_discovery import discovered as discovered_fixture
from test_account_discovery import sources as sources_fixture
from test_account_discovery_navigation import web as web_fixture
from test_upload_batch_routing import chart
from test_upload_batch_routing import direct as direct_fixture
from test_upload_batch_routing import discovered_profile as profile_fixture

sources = sources_fixture
discovered_profile = profile_fixture
discovered = discovered_fixture
web = web_fixture
direct = direct_fixture
pytestmark = pytest.mark.django_db
INVESTMENT = "9.1"


def _account(base, name, code, reference):
    LedgerAccount.objects.get_or_create(
        organization=base["org"], company=base["company"], code=code, defaults={"name": name}
    )
    return FinancialAccount.objects.create(
        organization=base["org"],
        company=base["company"],
        name=name,
        bank_code="plano",
        account_reference=reference,
        ledger_code=code,
    )


def _statement(base, account, rows, *, name="aplicacao.csv"):
    """rows: (dia ISO, histórico, centavos com sinal)."""
    source = ReconciliationSourceFile.objects.create(
        organization=base["org"],
        company=base["company"],
        financial_account=account,
        original_filename=name,
        origin="bank_statement",
        kind="csv",
        content_hash=name.ljust(64, "0")[:64],
        size_bytes=1,
        uploaded_by=base["user"],
    )
    run = ReconciliationRun.objects.create(organization=base["org"], source_file=source)
    for index, (day, text, cents) in enumerate(rows):
        NormalizedMovement.objects.create(
            organization=base["org"],
            company=base["company"],
            source_file=source,
            financial_account=account,
            occurred_on=date.fromisoformat(day),
            description=text,
            original_description=text,
            direction="inflow" if cents > 0 else "outflow",
            amount_cents=abs(cents),
            run=run,
            source_key=f"{name}-{index}",
            source_reference={"row": index},
        )
    return source


@pytest.fixture
def booked(setup, settings):  # noqa: F811
    """O banco aplicou 100,00 + 50,00 e resgatou 30,00; está no Razão do banco, contra a 9.1."""
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(setup["org"].pk)]
    account = _account(setup, "APLICACAO AUTOMATICA", INVESTMENT, "plano:T1:9.1")
    bank_source = _load(
        setup,
        [
            ("APLIC AUTOMATICA A", -10000, INVESTMENT),
            ("APLIC AUTOMATICA B", -5000, INVESTMENT),
            ("RESG AUTOMATICO", 3000, INVESTMENT),
        ],
    )
    source = _statement(
        setup,
        account,
        [
            ("2026-09-12", "APLICACAO", 15000),  # soma do dia
            ("2026-09-12", "RESGATE", -3000),
            ("2026-09-12", "RENDIMENTOS", 777),  # ninguém lançou
        ],
    )
    return {**setup, "investment": account, "source": source, "bank_source": bank_source}


def _movement(booked, text):
    return NormalizedMovement.objects.get(source_file=booked["source"], description=text)


def test_the_other_side_of_the_booking_stands_in_for_a_missing_razao(booked):
    index = ledger_index(booked["investment"])
    assert is_similar(index, _movement(booked, "APLICACAO"))
    assert is_similar(index, _movement(booked, "RESGATE"))
    assert not is_similar(index, _movement(booked, "RENDIMENTOS"))
    keys = movement_outcomes(list(NormalizedMovement.objects.filter(source_file=booked["source"])))
    assert {keys[str(_movement(booked, t).pk)]["key"] for t in ("APLICACAO", "RESGATE")} == {
        "similar"
    }
    assert keys[str(_movement(booked, "RENDIMENTOS").pk)]["key"] == "no_razao"


def test_with_its_own_razao_only_that_one_counts(booked, monkeypatch):
    monkeypatch.setattr("apps.hub.direct_use._ledger_months", lambda _account: {(2026, 9)})
    assert not ledger_index(booked["investment"])
    assert ledger_index(booked["account"])  # o Razão do próprio banco não muda


def _row(account, day, text, amount):
    return {
        "account": account,
        "date": f"2026-09-{day}",
        "date_label": f"{day}/09/2026",
        "amount": amount,
        "description": text,
        "reasons": ["x"],
    }


def _data(rows):
    return {
        "total": len(rows),
        "statuses": [
            {"label": "Automático", "count": 0, "share": "0,0", "amount": "0,00"},
            {"label": "Sinalizado", "count": len(rows), "share": "100,0", "amount": "999,00"},
        ],
        "flagged": [dict(row) for row in rows],
        "movements": [
            {**row, "status": "Sinalizado", "filter": "flagged", "parts": []} for row in rows
        ],
        "filters": [{"key": "flagged", "label": "Sinalizados", "count": len(rows)}],
    }


def test_rows_of_every_account_leave_the_list_when_already_booked(booked):
    rows = [
        _row("APLICACAO AUTOMATICA", "12", "APLICACAO", "150,00"),
        _row("APLICACAO AUTOMATICA", "12", "RESGATE", "-30,00"),
        _row("APLICACAO AUTOMATICA", "12", "RENDIMENTOS", "7,77"),
        _row("extrato", "12", "RESG AUTOMATICO", "30,00"),
    ]
    data = with_rules(booked["bank_source"], _data(rows))
    assert [row["description"] for row in data["flagged"]] == ["RENDIMENTOS"]
    assert data["statuses"][-1]["count"] == 1 and data["ledger_covered"] == 3
    # A que sobra abre a ficha do movimento da própria conta.
    shown = with_actions(booked["bank_source"], data, return_to="/x/")
    assert str(_movement(booked, "RENDIMENTOS").pk) in shown["flagged"][0]["action"]["movement_url"]


def test_two_equal_rows_and_one_booking_leave_one_to_decide(booked):
    _statement(booked, booked["investment"], [("2026-09-12", "RESGATE", -3000)], name="b.csv")
    row = _row("APLICACAO AUTOMATICA", "12", "RESGATE", "-30,00")
    data = with_rules(booked["bank_source"], _data([row, row]))
    assert len(data["flagged"]) == 1 and data["statuses"][-1]["count"] == 1
    assert [item["filter"] for item in data["movements"]] == ["ledger", "flagged"]


def test_left_out_drops_what_the_other_side_already_booked(booked):
    def left(text, amount, reason=FLAGGED_REASON):
        return {"date": "2026-09-12", "history": text, "amount": amount, "reason": reason}

    missing = {
        "left_out": [
            left("APLICACAO", "150,00"),
            left("RENDIMENTOS", "7,77"),
            left("RESGATE", "30,00", "outro motivo"),
        ],
        "already": 2,
        "coverage": {"covered": 2, "total": 5, "pending": 3, "bank_pending": 3},
    }
    result = without_booked(booked["source"], missing)
    assert [row["history"] for row in result["left_out"]] == ["RENDIMENTOS", "RESGATE"]
    assert result["already"] == 3
    assert result["coverage"] == {"covered": 3, "total": 5, "pending": 2, "bank_pending": 2}
    assert len(missing["left_out"]) == 3  # nada gravado


def test_transfer_is_posted_only_by_the_bank_statement(booked, monkeypatch):
    """Sem isto, a regra lançaria a mesma aplicação pelos dois extratos."""
    _statement(
        booked,
        booked["investment"],
        [("2026-10-20", "APLICACAO", 8000), ("2026-10-20", "RENDIMENTOS", 500)],
        name="out.csv",
    )
    for text, credit in (("APLICACAO", "1.1"), ("RENDIMENTOS", "3.1")):
        ReconciliationRule.objects.create(
            organization=booked["org"],
            company=booked["company"],
            name=text,
            state="active",
            all_conditions=[{"field": "description", "operator": "equals", "value": text}],
            actions={
                "debit_account_code": INVESTMENT,
                "credit_account_code": credit,
                "require_review": False,
            },
        )
    monkeypatch.setattr("apps.hub.direct_use._ledger_months", lambda _account: {(2026, 10)})
    assert post_unbooked(booked["investment"])["posted"] == 1
    entry = JournalEntry.objects.exclude(purpose="source_ledger").get()
    assert entry.movement.description == "RENDIMENTOS"


def test_titles_keep_using_the_bank_account(booked):
    ReconciliationLedgerMapping.objects.create(
        organization=booked["org"],
        financial_account=booked["investment"],
        scope={},
        account_identity={},
        revision="r",
        evidence_reference="sintético",
        reviewed_by=booked["user"],
        reviewed_at="2026-09-01T00:00:00Z",
    )
    assert account_for_company(booked["company"]) == booked["account"]


# Vínculo das contas do plano que já existiam (item 3)


@pytest.fixture
def existing(direct, discovered, organization):
    company = direct["coverage"].company
    user = direct["client"].session["_auth_user_id"]
    base = {"org": organization, "company": company, "user": None}
    account = _account(base, "APLICACAO SICREDINVEST", "952", f"plano:{company.dominio_code}:952")
    source = _statement(base, account, [("2026-11-03", "RENDIMENTOS", 100)])
    ReconciliationSourceFile.objects.filter(pk=source.pk).update(uploaded_by_id=user)
    return {**base, "account": account, "source": source}


def test_existing_account_with_movements_is_linked_and_follows_new_months(existing):
    account = existing["account"]
    assert plan.link_accounts() == {str(account.pk): "ligada"}
    mapping = ReconciliationLedgerMapping.objects.get(financial_account=account)
    assert mapping.scope["bank_account_code"] == 952
    assert mapping.provenance["period_scope"]["allowed_months"] == ["2026-11"]
    assert mapping.reviewed_by_id == ReconciliationSourceFile.objects.get().uploaded_by_id
    account.refresh_from_db()
    assert account.account_reference.startswith("plano:")
    assert NormalizedMovement.objects.filter(financial_account=account).count() == 1
    assert plan.link_accounts() == {}  # nada a fazer de novo
    _statement(existing, account, [("2026-12-01", "RENDIMENTOS", 100)], name="dez.csv")
    ReconciliationSourceFile.objects.update(uploaded_by=mapping.reviewed_by)
    assert plan.link_accounts() == {str(account.pk): "ligada"}
    mapping.refresh_from_db()
    assert mapping.provenance["period_scope"]["allowed_months"] == ["2026-11", "2026-12"]


def test_without_a_responsible_person_or_office_nothing_is_linked(existing, settings):
    ReconciliationSourceFile.objects.update(uploaded_by=None)
    assert list(plan.link_accounts().values()) == ["sem responsável pelo extrato"]
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    assert plan.link_accounts() == {}
    assert not ReconciliationLedgerMapping.objects.exists()


def test_account_outside_the_chart_stays_as_it_is(existing, discovered):
    account = existing["account"]
    FinancialAccount.objects.filter(pk=account.pk).update(
        ledger_code="99999", account_reference=f"plano:{account.company.dominio_code}:99999"
    )
    assert chart(discovered, 952)
    assert "não é única" in plan.link_accounts()[str(account.pk)]
    assert not ReconciliationLedgerMapping.objects.exists()


def test_the_cycle_links_before_listing_the_accounts(existing, monkeypatch):
    from apps.hub import tasks

    asked = []
    monkeypatch.setattr(tasks.manual_statement_ledger_account_task, "delay", asked.append)
    tasks.dominio_statement_cycle_task()
    assert asked == [str(existing["account"].pk)]

"""D-515: lançamento pela nota, rendimento lançado uma vez no mês e aviso de IA parada. Fictício."""

from __future__ import annotations

from datetime import date, timedelta
from types import SimpleNamespace

import pytest
from django.urls import reverse
from django.utils import timezone
from tests.test_all_accounts_ledger import (  # noqa: F401  (fixture reuse)
    INVESTMENT,
    _data,
    _movement,
    _row,
    _statement,
    booked,
)
from tests.test_depara_ledger import setup  # noqa: F401
from tests.test_double_booking import _month, office  # noqa: F401

from apps.hub.depara_ai_auto import PURPOSE, ai_stopped
from apps.hub.direct_use import post_unbooked
from apps.hub.direct_use_ui import movement_outcomes
from apps.hub.double_booking import LedgerMatcher, is_similar, ledger_index, yield_gap
from apps.hub.flagged_groups import flagged_groups
from apps.hub.ledger_import import LEDGER_COLUMNS
from apps.hub.models import NormalizedMovement, ReconciliationRule
from apps.hub.month_close import plan_posting
from apps.hub.month_rules import with_actions, with_rules
from apps.hub.multisource.month_file import BANK
from apps.hub.reconciliation_service import create_source_file, process_run
from apps.intelligence.models import EgressAudit

pytestmark = pytest.mark.django_db


def _covered(office, key="alfa"):  # noqa: F811
    account = office[key]["account"]
    index, matcher = ledger_index(account), LedgerMatcher()
    movements = NormalizedMovement.objects.filter(
        financial_account=account, source_file__origin="bank_statement"
    ).order_by("occurred_on", "pk")
    return [(is_similar(index, m), matcher.covers(m)) for m in movements]


@pytest.mark.parametrize(
    ("bank", "ledger", "expected"),
    [
        # a mesma nota, 8 dias depois
        (
            ("PAGTO PAPELARIA NF 4321", -321450, 11),
            ("PAGTO CFE NF 4321 Papelaria", -321450, "4", 19),
            True,
        ),
        # sem nota, continuam os 5 dias
        (
            ("PAGTO PAPELARIA", -321450, 11),
            ("PAGTO CFE NF 4321 Papelaria", -321450, "4", 19),
            False,
        ),
        (
            ("PAGTO PAPELARIA NF 4322", -321450, 11),
            ("PAGTO NF 4321 Papelaria", -321450, "4", 19),
            False,
        ),
        (
            ("PAGTO PAPELARIA NF 4321", -321449, 11),
            ("PAGTO NF 4321 Papelaria", -321450, "4", 19),
            False,
        ),
        (
            ("PAGTO PAPELARIA NF 4321", 321450, 11),
            ("PAGTO NF 4321 Papelaria", -321450, "4", 19),
            False,
        ),
        (
            ("PAGTO PAPELARIA NF 4321", -321450, 2),
            ("PAGTO NF 4321 Papelaria", -321450, "4", 19),
            False,
        ),
        # parcelas diferentes da mesma nota
        (("PAGTO NF 4321/01", -321450, 11), ("PAGTO NF 4321/02", -321450, "4", 19), False),
    ],
)
def test_note_number_stretches_the_window(office, bank, ledger, expected):  # noqa: F811
    _month(office, "alfa", [bank], [ledger], month=11, tag="n")
    assert _covered(office) == [(expected, expected)]


def test_equal_instalments_of_one_note_are_left_to_a_person(office):  # noqa: F811
    _month(
        office,
        "alfa",
        [("PAGTO NF 4321", -5000, 5), ("PAGTO NF 4321", -5000, 12)],
        [("PAGTO NF 4321", -5000, "4", 20)],
        month=11,
        tag="p",
    )
    assert _covered(office) == [(False, False), (False, False)]


def test_payment_booked_by_the_note_stays_out_of_the_month_file(office):  # noqa: F811
    _month(
        office,
        "alfa",
        [("PAGTO PAPELARIA NF 4321", -321450, 11), ("PAGTO PAPELARIA NF 4322", -5000, 11)],
        [("PAGTO CFE NF 4321 Papelaria", -321450, "4", 19)],
        month=11,
        tag="m",
    )
    rows = [
        SimpleNamespace(
            kind=BANK,
            origin=f"extrato {cents}",
            occurred_on=date(2026, 11, 11),
            history=f"NF {note}",
            debit=4,
            credit=8,
            amount_cents=cents,
        )
        for note, cents in ((4321, 321450), (4322, 5000))
    ]
    plan = plan_posting(
        office["alfa"]["company"],
        date(2026, 11, 1),
        SimpleNamespace(rows=rows),
        bank_account=8,
        account=office["alfa"]["account"],
        keep_already=True,
    )
    assert [item[1] for item in plan.entries] == ["NF 4322"]
    assert [item[1] for item in plan.already] == ["NF 4321"]


def test_build_now_does_not_promise_while_the_ai_is_stopped(ai_on):
    url = reverse("hub:reconciliation-depara-ledger", args=[ai_on["account"].pk])
    _call(ai_on, 1, 401)
    html = ai_on["client"].post(url, {"action": "build"}, follow=True).content.decode()
    assert "a IA está parada" in html and "A IA vai montar" not in html


def _razao(booked, rows, tag="inv"):  # noqa: F811
    """rows: (dia, histórico, centavos com sinal) no Razão da própria aplicação."""
    lines = [";".join(LEDGER_COLUMNS)]
    for i, (day, text, cents) in enumerate(rows):
        side, other, direction = (
            ("debit", "credit", "inflow") if cents > 0 else ("credit", "debit", "outflow")
        )
        head = f"{tag}-{i};{{}};{day};{text}"
        lines.append(f"{head.format('bank')};{INVESTMENT};{side};{abs(cents)};{direction};")
        lines.append(f"{head.format('other')};3.1;{other};{abs(cents)};;")
    _source, run, _ = create_source_file(
        organization=booked["org"],
        company=booked["company"],
        financial_account=booked["investment"],
        filename=f"razao-{tag}.csv",
        content="\n".join(lines).encode(),
        origin="accounting",
    )
    process_run(str(run.pk))


@pytest.fixture
def yields(booked):  # noqa: F811
    """Outubro: rendeu 10,00 + 5,00, com 2,00 e 1,00 de imposto; líquido de 12,00."""
    booked["source"] = _statement(
        booked,
        booked["investment"],
        [
            ("2026-10-05", "RENDIMENTOS", 1000),
            ("2026-10-05", "IRRF SOBRE RENDIMENTOS", -200),
            ("2026-10-20", "RENDIMENTOS", 500),
            ("2026-10-20", "IRRF SOBRE RENDIMENTOS", -100),
            ("2026-10-21", "RESGATE", -7000),
        ],
        name="out.csv",
    )
    return booked


def _list(yields):
    def row(day, text, amount):
        return {
            **_row("APLICACAO AUTOMATICA", day, text, amount),
            "date": f"2026-10-{day}",
            "date_label": f"{day}/10/2026",
        }

    return _data(
        [
            row("05", "RENDIMENTOS", "10,00"),
            row("05", "IRRF SOBRE RENDIMENTOS", "-2,00"),
            row("20", "RENDIMENTOS", "5,00"),
            row("20", "IRRF SOBRE RENDIMENTOS", "-1,00"),
            row("21", "RESGATE", "-70,00"),
        ]
    )


def _active_rule(yields, state="active"):
    return ReconciliationRule.objects.create(
        organization=yields["org"],
        company=yields["company"],
        name="DE-PARA IA rendimento",
        state=state,
        all_conditions=[{"field": "description", "operator": "contains", "value": "REND"}],
        actions={
            "debit_account_code": INVESTMENT,
            "credit_account_code": "3.1",
            "require_review": False,
        },
    )


def test_month_income_with_the_same_total_leaves_the_list(yields):
    _razao(yields, [("2026-10-31", "VLR REF RENDIMENTO S/RESGATE APLICAÇÃO", 1200)])
    data = with_rules(yields["bank_source"], _list(yields))
    assert [row["description"] for row in data["flagged"]] == ["RESGATE"]
    assert data["ledger_covered"] == 4


def test_month_income_with_another_total_is_one_line_and_never_posted(yields):
    _razao(yields, [("2026-10-31", "VLR REF RENDIMENTO S/RESGATE APLICAÇÃO", 700)])
    _active_rule(yields)
    data = with_rules(yields["bank_source"], _list(yields))
    assert len(data["flagged"]) == 5  # a regra não esconde a diferença
    shown = with_actions(yields["bank_source"], data, return_to="/x/")
    groups = {group["description"]: group for group in flagged_groups(shown["flagged"])}
    assert set(groups) == {"Rendimentos de 10/2026", "RESGATE"}
    income = groups["Rendimentos de 10/2026"]
    assert income["count"] == 4 and income["difference"] == "5,00"
    assert "R$ 7,00" in income["reasons"][0] and "R$ 12,00" in income["reasons"][0]
    assert "rule_id" not in income["action"]
    movements = list(NormalizedMovement.objects.filter(source_file=yields["source"]))
    keys = {m.description: movement_outcomes(movements)[str(m.pk)]["key"] for m in movements}
    assert keys["RENDIMENTOS"] == keys["IRRF SOBRE RENDIMENTOS"] == "month_yield"
    assert post_unbooked(yields["investment"])["posted"] == 0


def test_daily_income_already_booked_does_not_hide_a_missing_day(yields):
    """Quem lança dia a dia continua vendo o dia que falta."""
    _razao(
        yields,
        [
            ("2026-10-05", "RENDIMENTO APLICAÇÃO", 1000),
            ("2026-10-05", "IRRF APLICAÇÃO", -200),
            ("2026-10-20", "IRRF APLICAÇÃO", -100),
        ],
    )
    index = ledger_index(yields["investment"])
    assert not index.yields
    missing = NormalizedMovement.objects.get(source_file=yields["source"], amount_cents=500)
    assert not is_similar(index, missing) and yield_gap(index, missing) is None


def test_only_investment_accounts_compare_the_month(yields):
    yields["investment"].name = "Banco"
    yields["investment"].save(update_fields=["name"])
    _razao(yields, [("2026-10-31", "RENDIMENTO", 700)])
    assert not ledger_index(yields["investment"]).yields


# IA parada


@pytest.fixture
def ai_on(setup, settings):  # noqa: F811
    ids = [str(setup["org"].pk)]
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = ids
    settings.CICA_DEPARA_AI_ORGANIZATION_IDS = ids
    settings.CICA_CLAUDE_API_KEY = "chave-ficticia"
    return setup


def _call(setup, days_ago, status, state="unknown"):  # noqa: F811
    call = EgressAudit.objects.create(
        organization=setup["org"],
        provider="anthropic",
        purpose=PURPOSE,
        payload_hash="0" * 64,
        role="sistema",
        allowed=True,
        call_state=state,
        provider_http_status=status,
    )
    moment = timezone.now() - timedelta(days=days_ago)
    EgressAudit.objects.filter(pk=call.pk).update(created_at=moment)
    return moment


def test_refused_key_is_told_since_the_first_refusal(ai_on):
    assert ai_stopped(ai_on["org"]) is None
    _call(ai_on, 9, 401)
    _call(ai_on, 5, 200, "succeeded")
    first = _call(ai_on, 3, 401)
    _call(ai_on, 1, 401)
    stopped = ai_stopped(ai_on["org"])
    assert stopped["since"] == first and "chave de acesso foi recusada" in stopped["reason"]
    url = reverse("hub:reconciliation-depara-ledger", args=[ai_on["account"].pk])
    html = ai_on["client"].get(url).content.decode()
    assert "IA parada" in html and "chave-ficticia" not in html
    _call(ai_on, 0, 200, "succeeded")
    assert ai_stopped(ai_on["org"]) is None
    assert "IA parada" not in ai_on["client"].get(url).content.decode()


@pytest.mark.parametrize("status", [None, 429, 500, 529])
def test_passing_failures_are_not_told(ai_on, status):
    _call(ai_on, 1, status)
    assert ai_stopped(ai_on["org"]) is None


def test_office_without_ai_sees_nothing(ai_on, settings):
    _call(ai_on, 1, 401)
    settings.CICA_DEPARA_AI_ORGANIZATION_IDS = []
    assert ai_stopped(ai_on["org"]) is None

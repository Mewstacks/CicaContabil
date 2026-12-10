"""D-481: última palavra pelo começo e regra geral com exceções, em rascunho. Dados fictícios."""

from __future__ import annotations

import pytest
from tests.test_depara_ledger import _load, setup  # noqa: F401  (fixture reuse)

from apps.hub.depara_ledger import GENERAL, create_drafts, ledger_rules, propose
from apps.hub.direct_use import activate_ledger_rules
from apps.hub.models import NormalizedMovement
from apps.hub.reconciliation_service import _matches_condition

pytestmark = pytest.mark.django_db
NAMES = ("ALFA", "BRAVO", "CHARLIE", "DELTA", "ECHO", "FOXTROT", "GOLF", "HOTEL", "INDIA")
PIX = [
    *[
        (f"PAGAMENTO PIX 1234567{i} FORNECEDOR {name}", -(1000 + i), "4.1")
        for i, name in enumerate(NAMES)
    ],
    ("PAGAMENTO PIX 00360305000104 CEF MATRIZ", -500, "5.1"),
]


def _movement(setup, description, direction="outflow"):  # noqa: F811
    movement = NormalizedMovement(description=description, direction=direction)
    movement.financial_account = setup["account"]
    return movement


def _hits(suggestion, movement):
    return all(_matches_condition(c, movement) for c in suggestion.conditions)


def test_truncated_last_word_matches_the_full_name(setup):  # noqa: F811
    _load(
        setup,
        [
            ("PAGAMENTO PIX MAREE INSTITUICAO D", -300, "4.1"),
            ("PAGAMENTO PIX MAREE INSTITUICAO D", -450, "4.1"),
        ],
    )
    (suggestion,) = [s for s in propose(setup["account"])["suggestions"] if s.level == "palavras"]
    full = "PAGAMENTO PIX-PIX_DEB 38372267000182 MAREE INSTITUICAO DE PA"
    assert _hits(suggestion, _movement(setup, full))
    assert not _hits(suggestion, _movement(setup, "PAGAMENTO PIX MAREE OUTRA INSTITUICAO"))


def test_general_rule_excludes_the_payee_booked_elsewhere(setup):  # noqa: F811
    _load(setup, PIX)
    result = propose(setup["account"])
    (general,) = [s for s in result["suggestions"] if s.level == GENERAL]
    assert (general.label, general.debit, general.support) == (
        "PAGAMENTO PIX, exceto CEF MATRIZ",
        "4.1",
        9,
    )
    assert _hits(general, _movement(setup, "PAGAMENTO PIX-PIX_DEB 98765432 NOVO FORNECEDOR"))
    assert not _hits(general, _movement(setup, "PAGAMENTO PIX-PIX_DEB 00360305000104 CEF MATRIZ"))
    assert not _hits(general, _movement(setup, "PAGAMENTO PIX NOVO", direction="inflow"))


def test_general_rule_needs_a_dominant_account(setup):  # noqa: F811
    rows = [
        *PIX[:6],
        *[
            (f"PAGAMENTO PIX 55{i} OUTRO {n}", -(2000 + i), "5.2")
            for i, n in enumerate(("X", "Y", "Z"))
        ],
    ]
    _load(setup, rows)
    assert not [s for s in propose(setup["account"])["suggestions"] if s.level == GENERAL]


def test_general_rule_stays_draft_while_the_others_activate(setup, settings):  # noqa: F811
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(setup["org"].pk)]
    _load(setup, [*PIX, ("TARIFA BANCARIA", -300, "5.2"), ("TARIFA BANCARIA", -301, "5.2")])
    create_drafts(setup["account"])
    activate_ledger_rules(setup["account"])
    states = {
        (evidence or {}).get("level"): rule.state
        for rule, evidence in ledger_rules(setup["account"])
    }
    assert states == {GENERAL: "draft", "palavras": "active"}


# D-486: a regra geral em rascunho não derruba as regras por favorecido que cobre.
MAREE = [
    ("PAGAMENTO PIX MAREE INSTITUICAO D", -300, "4.1"),
    ("PAGAMENTO PIX MAREE INSTITUICAO D", -450, "4.1"),
]


def _states(account):
    return {(evidence or {}).get("level"): rule.state for rule, evidence in ledger_rules(account)}


def test_payee_rules_live_while_the_general_rule_is_a_draft(setup, settings):  # noqa: F811
    from apps.audit.services import record_event
    from apps.hub.models import ReconciliationRule

    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(setup["org"].pk)]
    account = setup["account"]
    _load(setup, [*PIX, *MAREE])
    create_drafts(account)
    activate_ledger_rules(account)
    assert _states(account) == {GENERAL: "draft", "palavras": "active"}

    # A contadora ativa a regra geral: a passagem seguinte retira a regra coberta (D-392).
    general = next(r for r, e in ledger_rules(account) if e.get("level") == GENERAL)
    ReconciliationRule.objects.filter(pk=general.pk).update(state="active")
    assert create_drafts(account)["retired"] == 1
    assert _states(account) == {GENERAL: "active", "palavras": "disabled"}

    # A regra geral sai de uso: a regra retirada pela rotina volta e é ativada de novo.
    ReconciliationRule.objects.filter(pk=general.pk).update(state="disabled")
    create_drafts(account)
    assert _states(account) == {GENERAL: "disabled", "palavras": "draft"}
    activate_ledger_rules(account)
    assert _states(account)["palavras"] == "active"

    # Desativada por uma pessoa, não volta sozinha.
    payee = next(r for r, e in ledger_rules(account) if e.get("level") == "palavras")
    ReconciliationRule.objects.filter(pk=payee.pk).update(state="disabled")
    record_event(
        action="hub.reconciliation.rule.state_changed",
        actor=setup["user"],
        organization=setup["org"],
        target=payee,
        metadata={"state": "disabled", "decision": "D-406"},
    )
    create_drafts(account)
    assert _states(account)["palavras"] == "disabled"

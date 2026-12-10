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

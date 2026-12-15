"""D-517: o sublinhado do extrato ("PIX_DEB") separa palavras na comparação da regra."""

from __future__ import annotations

import json

import pytest
from django.urls import reverse
from tests.test_depara_ai_auto import GOOD, _fake, ai_on  # noqa: F401
from tests.test_depara_ledger import BASE, _load, setup  # noqa: F401

import apps.hub.depara_ai_auto as ai
from apps.hub import depara_ai_complete as complete
from apps.hub import depara_ledger
from apps.hub.direct_use import run_for_account
from apps.hub.models import NormalizedMovement, ReconciliationRule
from apps.hub.reconciliation_service import _matches_condition

pytestmark = pytest.mark.django_db
PIX = "PAGAMENTO PIX-PIX_DEB 00000000000 LOJA FICTICIA"


@pytest.mark.parametrize(
    ("operator", "value", "expected"),
    [
        ("regex", r"\bPIX\b.*\bPIX\b.*\bDEB\b.*\bLOJA\b", True),
        ("regex", r"^\W*PAGAMENTO\W+PIX\b", True),
        ("regex", r"^(?!.*\bDEB\b.*\bLOJA)", False),  # exceção da regra geral (D-481)
        ("regex", r"\bPIX\b.*\bDEBITO\b", False),
        ("regex", r"PIX_DEB", True),  # regra escrita com o sublinhado
        ("regex", r"PIX_CRED", False),
        ("equals", PIX, True),
        ("equals", PIX.replace("_", " "), False),
        ("contains", "PIX_DEB", True),
    ],
)
def test_underscore_separates_words(operator, value, expected):
    movement = NormalizedMovement(description=PIX)
    condition = {"field": "description", "operator": operator, "value": value}
    assert _matches_condition(condition, movement) is expected
    assert movement.description == PIX


def test_line_made_from_an_underscore_history_covers_it_and_works_once_approved(
    ai_on,  # noqa: F811
    monkeypatch,
    django_capture_on_commit_callbacks,
):
    calls = []
    monkeypatch.setattr(ai, "_post", _fake(GOOD, calls))
    with django_capture_on_commit_callbacks(execute=True):
        _load(ai_on, [*BASE, (PIX, -500, "6.1")])
    rule = ReconciliationRule.objects.get(
        name__startswith=ai.RULE_PREFIX,
        actions__accounting_history="IA — PAGAMENTO PIX PIX DEB LOJA FICTICIA",
    )
    summary = complete.coverage(ai_on["account"])
    assert summary["draft"] == 1
    assert PIX not in {row["description"] for row in summary["missing_rows"]}
    asked = [i["historico"] for call in calls for i in json.loads(call["messages"][0]["content"])]
    assert not any("FICTICIA" in text for text in asked)

    url = reverse("hub:reconciliation-depara-ledger", args=[ai_on["account"].pk])
    ai_on["client"].post(url, {"action": "approve_ai"})
    rule.refresh_from_db()
    assert rule.state == "active"
    assert complete.coverage(ai_on["account"])["draft"] == 0


def test_active_exact_rule_gives_way_to_the_word_rule_with_the_same_accounts(
    setup,  # noqa: F811
    settings,
    monkeypatch,
):
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(setup["org"].pk)]

    def before(condition, movement):
        if condition["operator"] == "regex" and "_" in movement.description:
            return False
        return _matches_condition(condition, movement)

    def active():
        depara_ledger.create_drafts(setup["account"])
        run_for_account(setup["account"])
        return {
            (rule.all_conditions[0]["operator"], *rule.actions.values())
            for rule in ReconciliationRule.objects.filter(
                name__startswith=depara_ledger.RULE_PREFIX, state="active"
            )
            if "FICTICIA" in rule.all_conditions[0]["value"]
        }

    monkeypatch.setattr(depara_ledger, "_matches_condition", before)
    _load(setup, [*BASE, (PIX, -500, "6.1"), (PIX, -501, "6.1")])
    [old] = active()
    monkeypatch.setattr(depara_ledger, "_matches_condition", _matches_condition)
    [new] = active()
    assert (old[0], new[0]) == ("equals", "regex")
    assert {"6.1", "1.1"} <= set(old) and set(old[1:]) == set(new[1:])

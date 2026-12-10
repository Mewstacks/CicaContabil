"""D-395/D-487: a IA monta o DE-PARA completo e a contadora aprova (provedor simulado)."""

from __future__ import annotations

import json

import pytest
from django.urls import reverse
from tests.test_depara_ledger import BASE, _load, setup  # noqa: F401
from tests.test_direct_use import OCTOBER_BANK, OCTOBER_LEDGER, _october

import apps.hub.depara_ai_auto as ai
from apps.hub import depara_ai_complete as complete
from apps.hub.models import JournalEntry, NormalizedMovement, ReconciliationRule
from apps.intelligence.models import EgressAudit

pytestmark = pytest.mark.django_db


def _fake(answers_by_word, calls):
    def post(payload):
        calls.append(payload)
        items = json.loads(payload["messages"][0]["content"])
        rows = []
        for item in items:
            code = next(
                (c for word, c in answers_by_word.items() if word in item["historico"].upper()),
                ai.NONE,
            )
            rows.append({"id": item["id"], "conta": code, "motivo": f"palavra {code}"})
        return (
            {
                "stop_reason": "end_turn",
                "content": [{"type": "text", "text": json.dumps({"itens": rows})}],
                "usage": {"input_tokens": 900, "output_tokens": 60},
            },
            200,
            "req_test",
        )

    return post


@pytest.fixture
def ai_on(setup, settings, monkeypatch):  # noqa: F811
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(setup["org"].pk)]
    settings.CICA_DEPARA_AI_ORGANIZATION_IDS = [str(setup["org"].pk)]
    settings.CICA_CLAUDE_API_KEY = "test-key-not-real"
    return setup


def _run(setup, monkeypatch, answers, capture):  # noqa: F811
    calls = []
    monkeypatch.setattr(ai, "_post", _fake(answers, calls))
    with capture(execute=True):
        _load(setup, BASE)
        _october(setup, OCTOBER_BANK, OCTOBER_LEDGER)
    return calls


GOOD = {"BOLETO": "4.1", "PIX": "3.1", "DEPOSITO": "3.1"}


def _deposit_rule():
    return ReconciliationRule.objects.get(
        name__startswith=ai.RULE_PREFIX, actions__accounting_history="IA — DEPOSITO QUALQUER"
    )


def test_ai_builds_the_missing_lines_as_drafts(
    ai_on, monkeypatch, django_capture_on_commit_callbacks
):
    calls = _run(ai_on, monkeypatch, GOOD, django_capture_on_commit_callbacks)
    assert calls and all(call["model"] == "claude-haiku-5-5" for call in calls)
    body = json.dumps(calls[-1], ensure_ascii=False)
    # Plano de contas inteiro (6.1 nunca foi usada no Razão), menos o próprio banco.
    assert "6.1: Conta 6.1" in body and "1.1: Conta" not in body
    items = {i["historico"]: i for i in json.loads(calls[-1]["messages"][0]["content"])}
    deposit = items["DEPOSITO QUALQUER"]
    assert (deposit["valor"], deposit["data"], deposit["vezes"]) == ("90,00", "2026-10-15", 1)
    assert items["TARIFA BANCARIA"]["conta_no_razao"] == ["5.1", "5.2"]
    rule = _deposit_rule()
    assert rule.state == "draft" and rule.actions["require_review"] is True
    assert (rule.actions["debit_account_code"], rule.actions["credit_account_code"]) == (
        "1.1",
        "3.1",
    )
    assert complete.ai_evidence(rule)["reason"] == "palavra 3.1"
    movement = NormalizedMovement.objects.get(description="DEPOSITO QUALQUER")
    assert not movement.journal_entries.exists()  # nada lança sem a contadora
    egress = EgressAudit.objects.filter(purpose=ai.PURPOSE)
    assert egress.count() == len(calls)
    assert all(e.call_state == "succeeded" for e in egress)


def test_razao_with_two_accounts_gets_no_ai_line(
    ai_on, monkeypatch, django_capture_on_commit_callbacks
):
    _run(ai_on, monkeypatch, {**GOOD, "TARIFA": "5.1"}, django_capture_on_commit_callbacks)
    labels = {
        complete.ai_evidence(rule).get("label")
        for rule in ReconciliationRule.objects.filter(name__startswith=ai.RULE_PREFIX)
    }
    assert "TARIFA BANCARIA" not in labels
    summary = complete.coverage(ai_on["account"])
    assert [row["description"] for row in summary["missing_rows"]] == ["TARIFA BANCARIA"]


def test_accountant_approves_the_table_and_it_posts(
    ai_on, monkeypatch, django_capture_on_commit_callbacks
):
    _run(ai_on, monkeypatch, GOOD, django_capture_on_commit_callbacks)
    url = reverse("hub:reconciliation-depara-ledger", args=[ai_on["account"].pk])
    html = ai_on["client"].get(url).content.decode()
    assert "DE-PARA da conta" in html and "Linhas novas" in html
    assert "Aprovar tudo o que está a aprovar (1)" in html and "palavra 3.1" in html
    assert "Sem linha ainda" in html and "TARIFA BANCARIA" in html
    ai_on["client"].post(url, {"action": "approve_ai"})
    rule = _deposit_rule()
    assert rule.state == "active" and rule.actions["require_review"] is False
    from apps.hub.direct_use import run_for_account

    run_for_account(ai_on["account"])
    movement = NormalizedMovement.objects.get(description="DEPOSITO QUALQUER")
    assert movement.journal_entries.filter(state=JournalEntry.State.APPROVED).exists()


def test_accountant_discards_an_ai_line(ai_on, monkeypatch, django_capture_on_commit_callbacks):
    _run(ai_on, monkeypatch, GOOD, django_capture_on_commit_callbacks)
    rule = _deposit_rule()
    url = reverse("hub:reconciliation-depara-ledger", args=[ai_on["account"].pk])
    ai_on["client"].post(url, {"action": "ai_discard", "rule_id": str(rule.pk)})
    rule.refresh_from_db()
    assert rule.state == "disabled"
    assert complete.ai_rule_rows(ai_on["account"]) == []


def test_each_pattern_is_asked_once(ai_on, monkeypatch, django_capture_on_commit_callbacks):
    _run(ai_on, monkeypatch, GOOD, django_capture_on_commit_callbacks)
    before = EgressAudit.objects.filter(purpose=ai.PURPOSE).count()
    from apps.hub.direct_use import run_for_account

    run_for_account(ai_on["account"])
    assert EgressAudit.objects.filter(purpose=ai.PURPOSE).count() == before


def test_spend_cap_blocks_the_call_but_not_posting(
    ai_on, settings, monkeypatch, django_capture_on_commit_callbacks
):
    settings.CICA_DEPARA_AI_DAILY_CENTS = 0
    calls = _run(ai_on, monkeypatch, GOOD, django_capture_on_commit_callbacks)
    assert calls == []
    assert not ReconciliationRule.objects.filter(name__startswith=ai.RULE_PREFIX).exists()
    # Razão-based posting (D-393) still happened.
    assert JournalEntry.objects.filter(movement__description="LIQUIDACAO BOLETO 777").exists()


def test_offices_without_authorization_never_call(
    setup,  # noqa: F811
    settings,
    monkeypatch,
    django_capture_on_commit_callbacks,
):
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(setup["org"].pk)]
    settings.CICA_CLAUDE_API_KEY = "test-key-not-real"
    calls = _run(setup, monkeypatch, GOOD, django_capture_on_commit_callbacks)
    assert calls == []
    assert not EgressAudit.objects.exists()


def test_razao_contradiction_retires_the_ai_rule(
    ai_on, monkeypatch, django_capture_on_commit_callbacks
):
    _run(ai_on, monkeypatch, GOOD, django_capture_on_commit_callbacks)
    rule = _deposit_rule()
    assert rule.state == "draft"
    with django_capture_on_commit_callbacks(execute=True):
        _load(ai_on, [("DEPOSITO QUALQUER", 7000, "5.1")], month="11", tag="n")
    rule.refresh_from_db()
    assert rule.state == ReconciliationRule.State.DISABLED


def test_payload_masks_documents_and_never_sends_the_company(ai_on):
    payload = complete._payload(
        ai_on["account"],
        [{"code": "3.1", "name": "Receitas"}, {"code": "4.1", "name": "Fornecedores"}],
        [
            {
                "id": "p1",
                "description": "PIX 123.456.789-00 JOSE",
                "direction": "inflow",
                "value": "10,00",
                "date": "2026-10-01",
                "count": 1,
                "razao": [],
                "files": [],
            }
        ],
    )
    body = json.dumps(payload, ensure_ascii=False)
    assert "123.456.789-00" not in body  # CPF mascarado
    assert "Empresa" not in body and "748:123" not in body
    assert payload["thinking"] == {"type": "disabled"}
    assert payload["output_config"]["effort"] == "low"


def test_large_chart_keeps_the_accounts_already_used_and_asks_again_when_it_changes(
    ai_on, monkeypatch, django_capture_on_commit_callbacks
):
    from apps.hub.models import LedgerAccount

    # Contas que, na ordem do código, viriam antes das usadas no Razão.
    for code in ("0.1", "0.2", "0.3"):
        LedgerAccount.objects.create(
            organization=ai_on["org"], company=ai_on["company"], code=code, name=f"Conta {code}"
        )
    monkeypatch.setattr(complete, "MAX_CHART", 3)
    calls = _run(ai_on, monkeypatch, GOOD, django_capture_on_commit_callbacks)
    codes = [row["code"] for row in complete.chart_accounts(ai_on["account"], {"3.1", "4.1"})]
    assert codes[:2] == ["3.1", "4.1"] and "1.1" not in codes
    assert "3.1: Conta 3.1" in json.dumps(calls[-1], ensure_ascii=False)
    asked = len(calls)
    # Mesmo plano: não pergunta de novo; plano diferente: pergunta uma vez.
    from apps.hub.direct_use import run_for_account

    run_for_account(ai_on["account"])
    assert len(calls) == asked
    monkeypatch.setattr(complete, "MAX_CHART", 4)
    run_for_account(ai_on["account"])
    assert len(calls) == asked + 1


def test_one_razao_account_makes_the_line_without_asking_the_ai(
    ai_on, monkeypatch, django_capture_on_commit_callbacks
):
    calls = []
    monkeypatch.setattr(ai, "_post", _fake(GOOD, calls))
    with django_capture_on_commit_callbacks(execute=True):
        _load(ai_on, [*BASE, ("SAQUE UNICO NO CAIXA", -500, "6.1")])
    rule = ReconciliationRule.objects.get(
        name__startswith=ai.RULE_PREFIX,
        actions__accounting_history="IA — SAQUE UNICO NO CAIXA",
    )
    assert rule.state == "draft" and rule.actions["debit_account_code"] == "6.1"
    assert complete.ai_evidence(rule)["reason"] == "Lançado assim no Razão (1 vez)."
    asked = [i["historico"] for call in calls for i in json.loads(call["messages"][0]["content"])]
    assert "SAQUE UNICO NO CAIXA" not in asked
    [row] = [r for r in complete.ai_rule_rows(ai_on["account"]) if r["rule"].pk == rule.pk]
    assert row["origin"] == "Razão"

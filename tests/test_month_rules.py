"""D-480: o passo 3 conta as regras DE-PARA ativas, sem gravar nada. Dados fictícios."""

from __future__ import annotations

import pytest
from django.urls import reverse
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_month_close import OCT, office  # noqa: F401
from tests.test_month_missing import ready  # noqa: F401

import apps.hub.month_sources_step  # noqa: F401
from apps.hub.models import MonthSourcesSummary, NormalizedMovement, ReconciliationRule
from apps.hub.month_rules import with_rules
from apps.hub.month_sources_step import step_detail

pytestmark = pytest.mark.django_db
FEE = {
    "account": "extrato",
    "date": "2026-10-15",
    "date_label": "15/10/2026",
    "amount": "-43,22",
    "description": "TARIFA",
    "reasons": ["sem caixa do cliente e sem título de valor exato para identificar o movimento"],
}
RECEIPT = {**FEE, "amount": "50,00", "description": "LIQ COBRANCA"}


def _row(flagged, status="Sinalizado", key="flagged"):
    return {
        **flagged,
        "status": status,
        "filter": key,
        "tone": "is-warning",
        "parts": [],
        "links": [],
    }


def _summary(ready):  # noqa: F811
    return MonthSourcesSummary.objects.create(
        organization=ready["org"],
        source_file=ready["source"],
        company=ready["company"],
        month=OCT,
        summary={
            "period": "10/2026",
            "total": 2,
            "statuses": [
                {"label": "Automático", "count": 0, "share": "0,0", "amount": "0,00"},
                {"label": "Identificado pelo caixa", "count": 0, "share": "0,0", "amount": "0,00"},
                {
                    "label": "Sinalizado para a contadora",
                    "count": 2,
                    "share": "100,0",
                    "amount": "93,22",
                },
            ],
            "flagged": [FEE, RECEIPT],
            "movements": [_row(FEE), _row(RECEIPT)],
            "filters": [
                {"key": "automatic", "label": "Automáticos", "count": 0},
                {"key": "identified", "label": "Identificados", "count": 0},
                {"key": "flagged", "label": "Sinalizados", "count": 2},
            ],
            "parts": {},
        },
    )


def _rule(ready, name, description, debit="227", credit="8", state="active", **extra):  # noqa: F811
    return ReconciliationRule.objects.create(
        organization=ready["org"],
        company=ready["company"],
        name=name,
        state=state,
        all_conditions=[
            {"field": "description", "operator": "regex", "value": description},
            {"field": "direction", "operator": "equals", "value": "outflow"},
        ],
        actions={"debit_account_code": debit, "credit_account_code": credit, **extra},
    )


@pytest.fixture
def with_ledger(ready):  # noqa: F811
    """A TARIFA do extrato já está no Razão da conta (fixture de origem)."""
    ReconciliationRule.objects.filter(company=ready["company"]).delete()
    return ready


@pytest.fixture
def no_rules(with_ledger):
    """Sem regras e sem Razão: tudo o que os arquivos não explicam fica para decidir (D-490)."""
    from apps.hub.models import IndependentLedgerRecord, MovementReconciliation

    MovementReconciliation.objects.filter(organization=with_ledger["org"]).delete()
    IndependentLedgerRecord.objects.filter(organization=with_ledger["org"]).delete()
    return with_ledger


def test_active_rule_takes_the_movement_out_of_to_decide(no_rules):
    ready = no_rules  # noqa: F811
    summary = _summary(ready)
    _rule(ready, "Tarifas", r"^\W*TARIFA\b")
    before = NormalizedMovement.objects.filter(source_file=ready["source"]).values_list(
        "applied_rule_id", "review_state", "revision"
    )
    before = sorted(before, key=str)

    data = with_rules(ready["source"], summary.summary)
    assert [row["description"] for row in data["flagged"]] == ["LIQ COBRANCA"]
    assert [(s["label"], s["count"], s["share"], s["amount"]) for s in data["statuses"][2:]] == [
        ("Pela regra DE-PARA", 1, "50,0", "43,22"),
        ("Sinalizado para a contadora", 1, "50,0", "50,00"),
    ]
    row = next(r for r in data["movements"] if r["description"] == "TARIFA")
    assert row["filter"] == "rule" and row["status"] == "Pela regra DE-PARA"
    assert "débito 227 Conta 227 · crédito 8 Conta 8" in row["parts"][0]["label"]
    assert {f["key"]: f["count"] for f in data["filters"]} == {
        "automatic": 0,
        "identified": 0,
        "rule": 1,
        "flagged": 1,
    }
    assert step_detail(summary)[0] == "1 de 2 explicados · 1 para decidir"
    # nada foi gravado: nem o resumo guardado nem o movimento
    summary.refresh_from_db()
    assert len(summary.summary["flagged"]) == 2 and len(summary.summary["statuses"]) == 3
    after = NormalizedMovement.objects.filter(source_file=ready["source"]).values_list(
        "applied_rule_id", "review_state", "revision"
    )
    assert sorted(after, key=str) == before


@pytest.mark.parametrize(
    "variant",
    ["draft", "conflict", "ignore", "inflow"],
)
def test_rule_that_cannot_post_keeps_the_movement_to_decide(no_rules, variant):
    ready = no_rules  # noqa: F811
    summary = _summary(ready)
    if variant == "draft":
        _rule(ready, "Tarifas", r"TARIFA", state="draft")
    elif variant == "conflict":
        _rule(ready, "Tarifas", r"TARIFA")
        _rule(ready, "Outra", r"TARIFA", debit="1")
    elif variant == "ignore":
        _rule(ready, "Ignorar", r"TARIFA", ignore=True)
    else:
        _rule(ready, "Recebimentos", r"LIQ COBRANCA")  # exige saída; o recebimento é entrada
    assert with_rules(ready["source"], summary.summary) == summary.summary


def test_step_shows_the_rule(no_rules):
    ready = no_rules  # noqa: F811
    _summary(ready)
    _rule(ready, "Tarifas", r"^\W*TARIFA\b")
    client, source = ready["client"], ready["source"]
    html = client.get(
        reverse("hub:reconciliation-source-review", args=[source.pk])
    ).content.decode()
    assert "Para você decidir (1)" in html
    assert "Pela regra DE-PARA" not in html  # D-525: os cartões saíram da página
    assert "1 já resolvido pelas regras DE-PARA" in html


# D-483: explicado pelos arquivos com uma conta, lançado pela regra em outra → para decidir.
def _explained(ready, file_code):  # noqa: F811
    summary = _summary(ready)
    data = summary.summary
    fee = NormalizedMovement.objects.get(source_file=ready["source"], description="TARIFA")
    data["movements"][0] = _row(FEE, status="Identificado pelo caixa", key="identified")
    data["flagged"] = [RECEIPT]
    data["statuses"][1].update(count=1, share="50,0", amount="43,22")
    data["statuses"][2].update(count=1, share="50,0", amount="50,00")
    data["filters"][1]["count"] = 1
    data["filters"][2]["count"] = 1
    data["file_contra"] = {str(fee.pk): file_code}
    summary.save(update_fields=["summary"])
    return summary


def test_rule_posting_to_another_account_than_the_files_goes_back_to_decide(no_rules):
    ready = no_rules  # noqa: F811
    summary = _explained(ready, "99")
    _rule(ready, "Tarifas", r"^\W*TARIFA\b")

    data = with_rules(ready["source"], summary.summary)
    fee = next(r for r in data["movements"] if r["description"] == "TARIFA")
    assert fee["filter"] == "flagged" and fee["rule_conflict"] is True
    assert "os arquivos do mês indicam a conta 99" in fee["reasons"][-1]
    assert "lança na conta 227" in fee["reasons"][-1]
    assert [row["description"] for row in data["flagged"]] == ["LIQ COBRANCA", "TARIFA"]
    # a regra não tira de novo o movimento de “Para você decidir”
    assert [(s["count"], s["amount"]) for s in data["statuses"]] == [
        (0, "0,00"),
        (0, "0,00"),
        (2, "93,22"),
    ]
    assert {f["key"]: f["count"] for f in data["filters"]} == {
        "automatic": 0,
        "identified": 0,
        "flagged": 2,
    }
    assert data["rule_conflicts"] == 1
    assert step_detail(summary)[0] == "0 de 2 explicados · 2 para decidir"
    client, source = ready["client"], ready["source"]
    html = client.get(
        reverse("hub:reconciliation-source-review", args=[source.pk])
    ).content.decode()
    assert "Para você decidir (2)" in html and "os arquivos do mês indicam a conta 99" in html


def test_rule_with_the_same_account_as_the_files_keeps_the_movement_explained(no_rules):
    ready = no_rules  # noqa: F811
    summary = _explained(ready, "227")
    _rule(ready, "Tarifas", r"^\W*TARIFA\b")
    assert with_rules(ready["source"], summary.summary) == summary.summary


# D-489: o que fazer em cada linha de “Para você decidir”.
def test_draft_rule_and_movement_link_on_each_row(no_rules):
    from apps.hub.month_rules import pending_rule_ids, with_actions

    ready = no_rules  # noqa: F811
    summary = _summary(ready)
    draft = _rule(ready, "DE-PARA Razão tarifa", r"^\W*TARIFA\b", state="draft")
    _rule(ready, "Manual em rascunho", r"LIQ", state="draft")  # outra origem: não oferecida

    data = with_actions(
        ready["source"], with_rules(ready["source"], summary.summary), return_to="/x"
    )
    fee, receipt = data["flagged"]
    assert fee["action"]["rule_id"] == str(draft.pk)
    assert fee["action"]["accounts"] == "débito 227 Conta 227 · crédito 8 Conta 8"
    assert "rule_id" not in receipt["action"]
    for row in (fee, receipt):
        movement = NormalizedMovement.objects.get(
            source_file=ready["source"], description=row["description"]
        )
        assert row["action"]["movement_url"] == (
            reverse("hub:reconciliation-movement", args=[movement.pk]) + "?return_to=%2Fx"
        )
    assert pending_rule_ids(ready["source"], summary.summary) == {str(draft.pk)}
    # nada gravado
    summary.refresh_from_db()
    assert "action" not in summary.summary["flagged"][0]


def test_conflicting_row_gets_no_rule_to_approve(no_rules):
    from apps.hub.month_rules import with_actions

    ready = no_rules  # noqa: F811
    summary = _explained(ready, "99")
    _rule(ready, "Tarifas", r"^\W*TARIFA\b")
    _rule(ready, "DE-PARA Razão tarifa", r"^\W*TARIFA\b", state="draft")
    data = with_actions(
        ready["source"], with_rules(ready["source"], summary.summary), return_to="/"
    )
    fee = next(r for r in data["flagged"] if r["description"] == "TARIFA")
    assert "rule_id" not in fee["action"] and fee["action"]["movement_url"]


def test_step_approves_the_rule_from_the_row(no_rules):
    ready = no_rules  # noqa: F811
    _summary(ready)
    draft = _rule(ready, "DE-PARA Razão tarifa", r"^\W*TARIFA\b", state="draft")
    client, source = ready["client"], ready["source"]
    review = reverse("hub:reconciliation-source-review", args=[source.pk])
    html = client.get(review).content.decode()
    assert "Aprovar regra" in html and "movimento TARIFA de 15/10/2026" in html

    url = reverse("hub:reconciliation-source-month-files", args=[source.pk])
    other = _rule(ready, "DE-PARA Razão outra", r"NADA", state="draft")
    client.post(url, {"action": "approve_pending_rule", "rule_id": str(other.pk)})
    other.refresh_from_db()
    assert other.state == "draft"  # só a regra que a linha oferece

    response = client.post(url, {"action": "approve_pending_rule", "rule_id": str(draft.pk)})
    assert response.status_code == 302 and response.url.endswith("#para-voce-decidir")
    draft.refresh_from_db()
    assert draft.state == "active"
    html = client.get(review).content.decode()
    assert "Para você decidir (1)" in html and "Aprovar regra" not in html


# D-490: o que já está no Razão não volta para a cliente validar.
def test_movement_already_in_the_ledger_leaves_to_decide(with_ledger):
    ready = with_ledger  # noqa: F811
    summary = _summary(ready)
    _rule(ready, "DE-PARA Razão tarifa", r"^\W*TARIFA\b", state="draft")

    data = with_rules(ready["source"], summary.summary)
    assert [row["description"] for row in data["flagged"]] == ["LIQ COBRANCA"]
    assert data["ledger_covered"] == 1
    assert [(s["label"], s["count"], s["amount"]) for s in data["statuses"][2:]] == [
        ("Já no Razão", 1, "43,22"),
        ("Sinalizado para a contadora", 1, "50,00"),
    ]
    fee = next(r for r in data["movements"] if r["description"] == "TARIFA")
    assert fee["filter"] == "ledger" and fee["reasons"] == []
    assert step_detail(summary)[0] == "1 de 2 explicados · 1 para decidir"
    client, source = ready["client"], ready["source"]
    html = client.get(
        reverse("hub:reconciliation-source-review", args=[source.pk])
    ).content.decode()
    assert "Para você decidir (1)" in html and "1 já lançado no Razão" in html
    assert "Aprovar regra" not in html  # a regra para os próximos meses fica no DE-PARA


def test_one_ledger_record_explains_only_one_of_two_equal_movements(with_ledger):
    ready = with_ledger  # noqa: F811
    fee = NormalizedMovement.objects.get(source_file=ready["source"], description="TARIFA")
    twin = NormalizedMovement.objects.get(pk=fee.pk)
    twin.pk = None
    twin.id = None
    twin.source_key = f"{fee.source_key}-gemeo"
    twin.save()
    from apps.hub.month_rules import in_ledger

    rows = [FEE, {**FEE, "description": "TARIFA "}]
    assert len(in_ledger(ready["source"], rows)) == 1

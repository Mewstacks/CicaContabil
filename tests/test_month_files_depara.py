"""D-463 item 7: outros arquivos do mês viram sugestões DE-PARA a aprovar. Dados sintéticos."""

from __future__ import annotations

import re
from datetime import date
from types import SimpleNamespace

import pytest
from django.urls import reverse
from tests.test_depara_ledger import BASE, _load, setup  # noqa: F401
from tests.test_direct_use import OCTOBER_BANK, OCTOBER_LEDGER, _october, enabled  # noqa: F401

from apps.audit.models import AuditEvent
from apps.hub.direct_use import run_for_account
from apps.hub.models import JournalEntry, MonthSourcesSummary, ReconciliationRule
from apps.hub.month_files_depara import (
    RULE_PREFIX,
    SUGGESTED_ACTION,
    create_suggestions,
    month_movements,
)

pytestmark = pytest.mark.django_db
MONTH = date(2026, 10, 1)


def _output(movements, accounts_by_text):
    """Simulação falsa: uma parte por linha, com a conta “banco” sugerida pelo texto."""
    lines, by_part = [], {}
    for index, movement in movements.items():
        code = accounts_by_text.get(movement.description)
        if code is None:
            continue
        part = SimpleNamespace(label=f"Explicado: {movement.description}")
        by_part[id(part)] = [SimpleNamespace(role="banco", accounts=(SimpleNamespace(code=code),))]
        lines.append(
            SimpleNamespace(bank=SimpleNamespace(index=index, account="extrato"), parts=[part])
        )
    suggestions = SimpleNamespace(for_part=lambda part: by_part.get(id(part), []))
    return SimpleNamespace(result=SimpleNamespace(lines=lines), suggestions=suggestions)


def _source(enabled, callbacks):  # noqa: F811
    with callbacks(execute=True):
        _load(enabled, BASE)
        source = _october(enabled, OCTOBER_BANK, OCTOBER_LEDGER)
    run_for_account(enabled["account"])
    return source


def test_only_open_movements_become_draft_rules(enabled, django_capture_on_commit_callbacks):  # noqa: F811
    source = _source(enabled, django_capture_on_commit_callbacks)
    movements = month_movements(source, MONTH)
    output = _output(
        movements,
        {"DEPOSITO QUALQUER": 4101, "LIQUIDACAO BOLETO 778": 4101},  # 778 já está no Razão
    )
    ids = create_suggestions(
        source=source, movements=movements, output=output, actor=enabled["user"]
    )
    assert len(ids) == 1
    rule = ReconciliationRule.objects.get(pk=ids[0])
    assert rule.name.startswith(RULE_PREFIX) and rule.state == "draft"
    assert rule.actions["debit_account_code"] == "1.1"  # entrada: banco a débito
    assert rule.actions["credit_account_code"] == "4101"
    assert rule.actions["require_review"] is False
    assert AuditEvent.objects.filter(action=SUGGESTED_ACTION, target_id=str(rule.pk)).exists()
    # Sem duplicar no reenvio; a rotina do uso direto não ativa nem retira a sugestão.
    again = create_suggestions(
        source=source, movements=movements, output=output, actor=enabled["user"]
    )
    assert again == ids
    run_for_account(enabled["account"])
    rule.refresh_from_db()
    assert rule.state == "draft"


def test_activating_on_the_page_posts_and_discarding_disables(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    source = _source(enabled, django_capture_on_commit_callbacks)
    movements = month_movements(source, MONTH)
    ids = create_suggestions(
        source=source,
        movements=movements,
        output=_output(movements, {"DEPOSITO QUALQUER": "4.1"}),
        actor=enabled["user"],
    )
    MonthSourcesSummary.objects.create(
        organization=source.organization,
        company=source.company,
        source_file=source,
        month=MONTH,
        summary={"statuses": [], "total": 0, "depara_rule_ids": ids},
        files=[],
    )
    client = enabled["client"]
    review = reverse("hub:reconciliation-source-review", args=[source.pk])
    html = client.get(review).content.decode()
    assert "Sugestões para o DE-PARA (1)" in html and "DEPOSITO QUALQUER" in html
    assert 'value="activate_rule"' in html
    url = reverse("hub:reconciliation-source-month-files", args=[source.pk])
    deposit = next(m for m in movements.values() if m.description == "DEPOSITO QUALQUER")
    assert not deposit.journal_entries.exists()
    response = client.post(url, {"action": "activate_rule", "rule_id": ids[0]})
    assert response.status_code == 302
    assert ReconciliationRule.objects.get(pk=ids[0]).state == "active"
    entry = deposit.journal_entries.get()
    assert entry.state == JournalEntry.State.APPROVED
    # Regra de outro extrato (fora do resumo) não é aceita.
    other = ReconciliationRule.objects.create(
        organization=source.organization,
        company=source.company,
        name=f"{RULE_PREFIX} outro",
        actions={"debit_account_code": "1.1", "credit_account_code": "4.1"},
    )
    client.post(url, {"action": "discard_rule", "rule_id": str(other.pk)})
    other.refresh_from_db()
    assert other.state == "draft"
    assert "Ativa" in client.get(review).content.decode()


# D-483: a conta dos arquivos do mês confirma o exemplo do Razão.
CLARO = ("PAGAMENTO PIX CLARO", -501, "6.1")  # um só exemplo no Razão: sozinho, não vira regra


def _claro_rule(account):
    from apps.hub.depara_ledger import ledger_rules

    return [
        (rule, evidence)
        for rule, evidence in ledger_rules(account)
        if "CLARO" in str(rule.all_conditions)
    ]


def _confirm(movement, code):
    return MonthSourcesSummary.objects.create(
        organization=movement.organization,
        company=movement.company,
        source_file=movement.source_file,
        month=date(2026, 9, 1),
        summary={"statuses": [], "total": 0, "file_contra": {str(movement.pk): code}},
        files=[],
    )


def test_file_contras_cover_booked_movements_and_skip_the_bank(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    from apps.hub.month_files_depara import file_contras

    source = _source(enabled, django_capture_on_commit_callbacks)
    movements = month_movements(source, MONTH)
    output = _output(
        movements,
        {"LIQUIDACAO BOLETO 778": "4.1", "DEPOSITO QUALQUER": "1.1"},  # 1.1 é o próprio banco
    )
    booked = next(m for m in movements.values() if m.description == "LIQUIDACAO BOLETO 778")
    assert file_contras(source=source, movements=movements, output=output) == {
        str(booked.pk): "4.1"
    }


def test_one_razao_example_confirmed_by_the_files_becomes_an_active_rule(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    from apps.hub.depara_ledger import refresh_now
    from apps.hub.models import NormalizedMovement

    with django_capture_on_commit_callbacks(execute=True):
        _load(enabled, [*BASE, CLARO])
    account = enabled["account"]
    assert _claro_rule(account) == []
    claro = NormalizedMovement.objects.get(description="PAGAMENTO PIX CLARO")

    _confirm(claro, "5.1")  # os arquivos deram outra conta: não confirma
    refresh_now(account.pk)
    assert _claro_rule(account) == []

    MonthSourcesSummary.objects.filter(source_file=claro.source_file).update(
        summary={"statuses": [], "total": 0, "file_contra": {str(claro.pk): "6.1"}}
    )
    refresh_now(account.pk)
    [(rule, evidence)] = _claro_rule(account)
    assert rule.state == "active"  # D-393: ativa como as demais regras do Razão
    assert (rule.actions["debit_account_code"], rule.actions["credit_account_code"]) == (
        "6.1",
        "1.1",
    )
    assert evidence["support"] == 1 and evidence["confirmed_by_files"] is True
    assert evidence["source"] == "razao_e_arquivos"


def test_files_do_not_lower_the_minimum_of_the_beginning_rule(setup):  # noqa: F811
    """Só as regras pelo favorecido (histórico igual ou palavras) aceitam um exemplo."""
    from apps.hub.depara_ledger import ledger_examples, propose_from

    _load(setup, [("TED ENVIADA FULANO", -700, "6.1"), ("TED ENVIADA BELTRANO", -701, "6.1")])
    examples, others = ledger_examples(setup["account"])
    confirmed = frozenset(e.movement.pk for e in examples)
    result = propose_from(examples, others, setup["account"].account_reference, confirmed)
    assert {s.level for s in result["suggestions"]} <= {"exato", "palavras"}
    assert all(s.confirmed_by_files for s in result["suggestions"])
    assert propose_from(examples, others, setup["account"].account_reference)["suggestions"] == []


# D-485: o painel de regras mostra a origem, as sugestões dos arquivos e não repete as trocadas.
def test_panel_shows_the_origin_and_the_month_file_suggestions(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    from apps.hub.depara_ledger_views import ledger_rule_rows, month_file_rule_rows

    source = _source(enabled, django_capture_on_commit_callbacks)
    movements = month_movements(source, MONTH)
    [rule_id] = create_suggestions(
        source=source,
        movements=movements,
        output=_output(movements, {"DEPOSITO QUALQUER": "4.1"}),
        actor=enabled["user"],
    )
    [row] = month_file_rule_rows(enabled["account"])
    assert (row["pattern"], row["direction"], row["debit"], row["credit"]) == (
        "Histórico com as palavras “DEPOSITO QUALQUER”",
        "Entrada",
        "1.1",
        "4.1",
    )
    assert row["origin"] == "Outros arquivos do mês" and row["support"] == 1
    assert {r["origin"] for r in ledger_rule_rows(enabled["account"])} == {"Razão"}
    html = (
        enabled["client"]
        .get(reverse("hub:reconciliation-source-review", args=[source.pk]))
        .content.decode()
    )
    assert "Aprendidas do Razão do Domínio" not in html  # a origem vai em cada regra (D-277)
    assert "Outros arquivos do mês · 1 movimento · ative ou descarte no passo 3" in html
    assert re.search(r"<small>Razão · \d+ movimentos", html)
    # Descartada no passo 3, a sugestão sai do painel.
    ReconciliationRule.objects.filter(pk=rule_id).update(state="disabled")
    assert month_file_rule_rows(enabled["account"]) == []


def test_panel_marks_rules_confirmed_by_the_files(
    enabled,  # noqa: F811
    django_capture_on_commit_callbacks,
):
    from apps.hub.depara_ledger import refresh_now
    from apps.hub.depara_ledger_views import ledger_rule_rows
    from apps.hub.models import NormalizedMovement

    with django_capture_on_commit_callbacks(execute=True):
        _load(enabled, [*BASE, CLARO])
    claro = NormalizedMovement.objects.get(description="PAGAMENTO PIX CLARO")
    _confirm(claro, "6.1")
    refresh_now(enabled["account"].pk)
    rows = {row["pattern"]: row["origin"] for row in ledger_rule_rows(enabled["account"])}
    assert rows["Histórico com as palavras “PAGAMENTO PIX CLARO”"] == "Razão e arquivos do mês"
    assert rows["Histórico começa com “LIQUIDACAO BOLETO”"] == "Razão"


def test_disabled_rule_replaced_by_an_equal_one_is_hidden():
    from apps.hub.depara_ledger_views import _without_replaced

    def row(state, pattern="Histórico com as palavras “PIX MAREE”", credit="8"):
        return {
            "rule": SimpleNamespace(state=state),
            "pattern": pattern,
            "direction": "Saída",
            "debit": "4",
            "credit": credit,
        }

    old, new = row("disabled"), row("active")
    alone = row("disabled", pattern="Histórico com as palavras “PIX OUTRO”")
    alone_again = row("disabled", pattern="Histórico com as palavras “PIX OUTRO”")
    other_account = row("disabled", credit="3")
    rows = [old, new, alone, alone_again, other_account]
    assert _without_replaced(rows) == [new, alone, other_account]

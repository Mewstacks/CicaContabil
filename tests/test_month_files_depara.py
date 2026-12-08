"""D-463 item 7: outros arquivos do mês viram sugestões DE-PARA a aprovar. Dados sintéticos."""

from __future__ import annotations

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

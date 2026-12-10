"""D-489: aprovar regras DE-PARA em rascunho pelo mesmo caminho na tela do DE-PARA e no passo 3.

Cada origem aprova pelo seu ato de sempre: linha da IA (e do Razão sem IA) pela D-487; regra
aprendida do Razão e sugestão dos arquivos do mês pela ativação de sempre (D-391/D-463).
"""

from __future__ import annotations

from typing import Any

from django.core.exceptions import PermissionDenied
from django.db import transaction

from apps.hub.depara_ai_auto import RULE_PREFIX as AI_PREFIX
from apps.hub.depara_ledger import RULE_PREFIX as LEDGER_PREFIX
from apps.hub.models import FinancialAccount, ReconciliationRule
from apps.hub.month_files_depara import RULE_PREFIX as FILES_PREFIX

# As regras que a tela “DE-PARA da conta” mostra (D-487 linhas novas e D-391 aprendidas do Razão).
TABLE_PREFIXES = (AI_PREFIX, LEDGER_PREFIX)
# No passo 3 a linha mostra a regra e as contas, então vale também a sugestão dos arquivos (D-463).
STEP3_PREFIXES = (AI_PREFIX, LEDGER_PREFIX, FILES_PREFIX)


def is_pending(rule: ReconciliationRule | None, prefixes: tuple[str, ...]) -> bool:
    return (
        rule is not None
        and rule.state == ReconciliationRule.State.DRAFT
        and rule.name.startswith(prefixes)
    )


def approve_draft(*, rule: ReconciliationRule, actor: Any, request: Any = None) -> None:
    """Aprova uma regra em rascunho; erro de conferência ou de acesso sobe para quem chamou."""
    from apps.hub import depara_ai_complete as ai_complete
    from apps.hub.depara_rule_activation import set_reconciliation_rule_state

    if rule.name.startswith(AI_PREFIX):
        ai_complete.approve(rule=rule, actor=actor, request=request)
        return
    if not rule.name.startswith((LEDGER_PREFIX, FILES_PREFIX)):
        raise ValueError("Esta regra não é aprovada por aqui.")
    set_reconciliation_rule_state(
        rule=rule,
        actor=actor,
        expected_state=ReconciliationRule.State.DRAFT,
        request=request,
    )


def pending_table_rules(account: FinancialAccount) -> tuple[list[ReconciliationRule], int]:
    """Regras em rascunho da tela do DE-PARA que cobrem algum tipo de histórico, e quantos tipos."""
    from apps.hub.depara_ai_complete import patterns

    rules: dict[Any, ReconciliationRule] = {}
    types = 0
    for pattern in patterns(account):
        if is_pending(pattern.rule, TABLE_PREFIXES):
            rules.setdefault(pattern.rule.pk, pattern.rule)  # type: ignore[union-attr]
            types += 1
    return list(rules.values()), types


def approve_table(account: FinancialAccount, *, actor: Any, request: Any = None) -> tuple[int, int]:
    """Aprova tudo o que a tela do DE-PARA mostra a aprovar; o que não passa fica e é contado."""
    rules, _types = pending_table_rules(account)
    approved = refused = 0
    for rule in rules:
        try:
            with transaction.atomic():
                approve_draft(rule=rule, actor=actor, request=request)
            approved += 1
        except (ValueError, PermissionDenied):
            refused += 1
    return approved, refused

"""D-480 (R-19): o passo 3 conta as regras DE-PARA ativas, sem gravar nada.

O resultado guardado do passo 3 só olha os arquivos do mês. Cada movimento do extrato que ficou
para decidir passa pelas regras DE-PARA ativas da empresa, com a mesma condição do lançamento
automático (`apply_rules`). Com uma única ação, sem conflito e sem "ignorar", ele aparece como
"Pela regra DE-PARA", com a regra e as contas. É calculado ao mostrar: ativar ou desativar uma
regra muda o resultado sem ler os arquivos de novo.
"""

from __future__ import annotations

import copy
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from typing import Any

from apps.hub.models import NormalizedMovement, ReconciliationRule, ReconciliationSourceFile

RULE_KEY = "rule"
RULE_STATUS = "Pela regra DE-PARA"
RULE_FILTER = "Pela regra"
RULE_PART = "Regra DE-PARA"
BANK = "extrato"


def _cents(text: Any) -> int | None:
    raw = str(text or "").replace("R$", "").replace(".", "").replace(",", ".").strip()
    try:
        return int((Decimal(raw) * 100).to_integral_value())
    except InvalidOperation:
        return None


def _money(cents: int) -> str:
    from apps.hub.multisource.common import money

    return money(cents)


def _signed(movement: NormalizedMovement) -> int:
    amount = abs(movement.amount_cents)
    return amount if movement.direction == NormalizedMovement.Direction.INFLOW else -amount


def _single_action(
    movement: NormalizedMovement, rules: list[ReconciliationRule]
) -> tuple[ReconciliationRule, dict[str, Any]] | None:
    from apps.hub.reconciliation_service import matching_rules, rule_conflicts

    matching = matching_rules(movement, rules)
    if not matching:
        return None
    actions = [rule.actions if isinstance(rule.actions, dict) else {} for rule in matching]
    if rule_conflicts(actions) or actions[0].get("ignore"):
        return None
    action = actions[0]
    if not (action.get("debit_account_code") and action.get("credit_account_code")):
        return None
    return matching[0], action


def _row_key(row: dict[str, Any]) -> tuple[str, str, str, str]:
    return (
        str(row.get("account", "")),
        str(row.get("date_label", "")),
        str(row.get("amount", "")),
        str(row.get("description", "")),
    )


def covered_by_rules(
    source: ReconciliationSourceFile, flagged: list[dict[str, Any]]
) -> dict[tuple[str, str, str, str], dict[str, Any]]:
    """Para cada movimento sinalizado do extrato coberto por uma regra ativa: regra e contas."""
    from datetime import datetime

    candidates = [row for row in flagged if row.get("account") == BANK]
    if not candidates:
        return {}
    rules = list(
        ReconciliationRule.objects.filter(
            organization_id=source.organization_id,
            company_id=source.company_id,
            state=ReconciliationRule.State.ACTIVE,
        ).order_by("priority", "created_at", "id")
    )
    if not rules:
        return {}
    pool: dict[tuple[Any, int], list[NormalizedMovement]] = defaultdict(list)
    for movement in NormalizedMovement.objects.filter(source_file=source).select_related(
        "financial_account"
    ):
        pool[(movement.occurred_on, _signed(movement))].append(movement)
    covered: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for row in candidates:
        cents = _cents(row.get("amount"))
        try:
            day = datetime.strptime(str(row.get("date_label", "")), "%d/%m/%Y").date()
        except ValueError:
            continue
        options = pool.get((day, cents)) if cents is not None else None
        if not options:
            continue
        description = str(row.get("description", "")).strip().casefold()
        movement = next(
            (m for m in options if (m.description or "").strip().casefold() == description),
            options[0],
        )
        options.remove(movement)  # dois movimentos iguais no mesmo dia: um para cada linha
        found = _single_action(movement, rules)
        if found is None:
            continue
        rule, action = found
        covered[_row_key(row)] = {
            "rule": rule,
            "debit": str(action["debit_account_code"]),
            "credit": str(action["credit_account_code"]),
            "cents": abs(cents or 0),
        }
    return covered


def with_rules(
    source: ReconciliationSourceFile, data: dict[str, Any] | None
) -> dict[str, Any] | None:
    """O resumo do passo 3 com os movimentos cobertos por regra fora de “Para você decidir”."""
    if not data or not data.get("statuses") or not data.get("flagged"):
        return data
    covered = covered_by_rules(source, list(data.get("flagged") or []))
    if not covered:
        return data
    from apps.hub.direct_use_ui import rule_label
    from apps.hub.month_sources_step import account_names

    names = account_names(
        source, {code for item in covered.values() for code in (item["debit"], item["credit"])}
    )

    def account(code: str) -> str:
        return f"{code} {names.get(code, '')}".strip()

    result = copy.deepcopy(data)
    result["flagged"] = [row for row in data["flagged"] if _row_key(row) not in covered]
    for row in result.get("movements") or []:
        item = covered.get(_row_key(row))
        if item is None or row.get("filter") != "flagged":
            continue
        row.update(
            {
                "status": RULE_STATUS,
                "filter": RULE_KEY,
                "tone": "is-active",
                "reasons": [],
                "parts": [
                    {
                        "kind": RULE_PART,
                        "label": (
                            f"{rule_label(item['rule'])} · débito {account(item['debit'])}"
                            f" · crédito {account(item['credit'])}"
                        ),
                        "amount": _money(item["cents"]),
                        "source": "",
                        "suggestion": "",
                    }
                ],
            }
        )
    count = len(covered)
    cents = sum(item["cents"] for item in covered.values())
    total = int(data.get("total") or 0)

    def share(value: int) -> str:
        return f"{(value / total * 100 if total else 0):.1f}".replace(".", ",")

    statuses = result["statuses"]
    flagged_status = statuses[-1]
    left = max(int(flagged_status.get("count") or 0) - count, 0)
    flagged_status.update(
        {
            "count": left,
            "share": share(left),
            "amount": _money(max((_cents(flagged_status.get("amount")) or 0) - cents, 0)),
        }
    )
    statuses.insert(
        len(statuses) - 1,
        {
            "label": RULE_STATUS,
            "count": count,
            "share": share(count),
            "amount": _money(cents),
            "tone": "is-active",
            "key": RULE_KEY,
        },
    )
    filters = result.get("filters") or []
    for item in filters:
        if item.get("key") == "flagged":
            item["count"] = left
    position = next(
        (i for i, item in enumerate(filters) if item.get("key") == "flagged"), len(filters)
    )
    filters.insert(position, {"key": RULE_KEY, "label": RULE_FILTER, "count": count})
    result["filters"] = filters
    result["rules_covered"] = count
    return result

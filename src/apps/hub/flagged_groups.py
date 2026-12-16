"""D-514, D-522: o que a tabela de “Para você decidir” não alcança (movimento de outra conta sem
lista própria, conflito entre documento e regra), uma linha por histórico, com quantidade e total.

Só apresentação: a lista, as regras e os totais do passo 2 continuam vindo de `month_rules`."""

from __future__ import annotations

from typing import Any

from apps.hub.month_rules import BANK, YIELD_KEY, _cents, _money

# Motivos que só dizem que nada explicou o movimento: uma frase no topo da lista vale por todos.
PLAIN_REASONS = frozenset(
    {
        "sem caixa do cliente e sem título de valor exato para identificar o movimento",
        "movimento sem linha correspondente no caixa do cliente",
    }
)


def _period(rows: list[dict[str, Any]]) -> str:
    labels = [
        str(row.get("date_label") or "")
        for row in sorted(rows, key=lambda row: str(row.get("date") or ""))
    ]
    first, last = labels[0], labels[-1]
    return first if first == last else f"{first} a {last}"


def flagged_groups(flagged: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Junta as linhas de mesma conta, histórico, sentido, motivo e regra a aprovar.

    Os grupos com regra para aprovar vêm primeiro; no resto, vale a ordem da lista."""
    groups: dict[tuple[Any, ...], dict[str, Any]] = {}
    for row in flagged:
        action = row.get("action") or {}
        reasons = [str(item) for item in row.get("reasons") or [] if item not in PLAIN_REASONS]
        cents = _cents(row.get("amount")) or 0
        description = " ".join(str(row.get("description") or "").split())
        account = str(row.get("account") or "")
        key = (
            account,
            description.casefold(),
            cents < 0,
            tuple(reasons),
            action.get("rule_id", ""),
            action.get("accounts", ""),
        )
        gap = row.get(YIELD_KEY)
        if gap:  # D-515: rendimentos e impostos do mês numa linha só, com a diferença
            key = (account, YIELD_KEY, gap["month"])
            description = f"Rendimentos de {gap['month']}"
            reasons = [
                f"Já lançado no Domínio com outro total: R$ {gap['ledger']} líquidos; "
                f"o extrato soma R$ {gap['statement']}. Confira com a contadora."
            ]
        group = groups.setdefault(
            key,
            {
                "description": description,
                "account": "" if account == BANK else account,
                "reasons": reasons,
                "action": action,
                "difference": gap["difference"] if gap else "",
                "cents": 0,
                "rows": [],
            },
        )
        group["cents"] += cents
        group["rows"].append(row)
    result = [
        {
            **group,
            "count": len(group["rows"]),
            "total": _money(group["cents"]),
            "period": _period(group["rows"]),
        }
        for group in groups.values()
    ]
    return sorted(result, key=lambda group: not group["action"].get("rule_id"))


def with_groups(data: dict[str, Any], listed: frozenset[str] = frozenset()) -> dict[str, Any]:
    """O resumo do passo 2 com os grupos e quantas regras esperam aprovação, sem gravar.

    D-522: `listed` são os movimentos que já têm linha na tabela de alguma conta do mês."""
    everything = list(data.get("flagged") or [])
    flagged = [
        row for row in everything if (row.get("action") or {}).get("movement_id") not in listed
    ]
    if len(flagged) != len(everything):
        data = {**data, "flagged": flagged}
    if not flagged:
        return data
    groups = flagged_groups(flagged)
    rules = {group["action"]["rule_id"] for group in groups if group["action"].get("rule_id")}
    return {
        **data,
        "flagged_groups": groups,
        "flagged_rules": len(rules),
        "flagged_unknown": any(not group["difference"] for group in groups),
    }

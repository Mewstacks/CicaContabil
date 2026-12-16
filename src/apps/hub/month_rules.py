"""D-480 (R-19): o passo 3 conta as regras DE-PARA ativas, sem gravar nada.

O resultado guardado do passo 3 só olha os arquivos do mês. Cada movimento do extrato que ficou
para decidir passa pelas regras DE-PARA ativas da empresa, com a mesma condição do lançamento
automático (`apply_rules`). Com uma única ação, sem conflito e sem "ignorar", ele aparece como
"Pela regra DE-PARA", com a regra e as contas. É calculado ao mostrar: ativar ou desativar uma
regra muda o resultado sem ler os arquivos de novo.

D-483: o movimento que os arquivos explicaram com uma conta e que uma regra ativa lança em outra
volta para "Para você decidir", com as duas contas no motivo.

D-513: as linhas das outras contas da empresa passam pelas mesmas conferências, cada uma com os
movimentos e o Razão da própria conta.
"""

from __future__ import annotations

import copy
from collections import Counter, defaultdict
from collections.abc import Iterator
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from apps.hub.models import NormalizedMovement, ReconciliationRule, ReconciliationSourceFile

RULE_KEY = "rule"
RULE_STATUS = "Pela regra DE-PARA"
RULE_FILTER = "Pela regra"
RULE_PART = "Regra DE-PARA"
BANK = "extrato"
# D-483: grupos do que os arquivos explicaram e marca da linha em conflito com uma regra ativa.
EXPLAINED = ("automatic", "identified")
CONFLICT_KEY = "rule_conflict"
YIELD_KEY = "yield_gap"  # D-515: rendimento do mês lançado no Razão com outro total
# D-516: resolvido pela pessoa na lista do que ficou fora do arquivo
DECIDED_KEY = "decided"
DECIDED_STATUS = "Resolvido por você"
DECIDED_FILTER = "Resolvidos"
# D-490: já lançado pela contadora no Razão
LEDGER_KEY = "ledger"
LEDGER_STATUS = "Já no Razão"
LEDGER_FILTER = "Já no Razão"
LEDGER_PART = "Razão"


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


# A linha e a vez dela: dois movimentos iguais no mesmo dia são duas linhas (D-513).
RowKey = tuple[tuple[str, str, str, str], int]


def _numbered(rows: list[dict[str, Any]]) -> Iterator[tuple[RowKey, dict[str, Any]]]:
    seen: Counter[tuple[str, str, str, str]] = Counter()
    for row in rows:
        key = _row_key(row)
        yield (key, seen[key]), row
        seen[key] += 1


def _active_rules(source: ReconciliationSourceFile) -> list[ReconciliationRule]:
    return list(
        ReconciliationRule.objects.filter(
            organization_id=source.organization_id,
            company_id=source.company_id,
            state=ReconciliationRule.State.ACTIVE,
        ).order_by("priority", "created_at", "id")
    )


Pool = dict[tuple[Any, int], list[NormalizedMovement]]


def _pool(source: ReconciliationSourceFile) -> Pool:
    pool: Pool = defaultdict(list)
    for movement in NormalizedMovement.objects.filter(source_file=source).select_related(
        "financial_account"
    ):
        pool[(movement.occurred_on, _signed(movement))].append(movement)
    return pool


def _day(row: dict[str, Any]) -> date | None:
    try:
        return datetime.strptime(str(row.get("date_label", "")), "%d/%m/%Y").date()
    except ValueError:
        return None


def _pools(source: ReconciliationSourceFile, rows: list[dict[str, Any]]) -> dict[str, Pool]:
    """D-513: os movimentos de cada conta das linhas, pelo nome da conta no resumo."""
    from apps.hub.month_sources_step import other_account_movements

    pools: dict[str, Pool] = {}
    if any(row.get("account") == BANK for row in rows):
        pools[BANK] = _pool(source)
    months = {
        day.replace(day=1)
        for row in rows
        if row.get("account") != BANK and (day := _day(row)) is not None
    }
    for month in sorted(months):
        for name, _account, movements in other_account_movements(source, month):
            pool = pools.setdefault(name, defaultdict(list))
            for movement in movements:
                pool[(movement.occurred_on, _signed(movement))].append(movement)
    return pools


def _take(pools: dict[str, Pool], row: dict[str, Any]) -> NormalizedMovement | None:
    """O movimento importado da linha do resumo (mesmo dia, valor e, se houver, histórico)."""
    cents, day = _cents(row.get("amount")), _day(row)
    pool = pools.get(str(row.get("account", "")))
    options = pool.get((day, cents)) if pool is not None and cents is not None else None
    if not options:
        return None
    description = str(row.get("description", "")).strip().casefold()
    movement = next(
        (m for m in options if (m.description or "").strip().casefold() == description),
        options[0],
    )
    options.remove(movement)  # dois movimentos iguais no mesmo dia: um para cada linha
    return movement


def covered_by_rules(
    source: ReconciliationSourceFile, flagged: list[dict[str, Any]]
) -> dict[RowKey, dict[str, Any]]:
    """Para cada movimento sinalizado coberto por uma regra ativa: regra e contas."""
    # D-483: o que os arquivos dizem que vai para outra conta continua para decidir.
    # D-515: o rendimento que o Razão já tem no mês, com outro total, também.
    candidates = [row for row in flagged if not (row.get(CONFLICT_KEY) or row.get(YIELD_KEY))]
    if not candidates:
        return {}
    rules = _active_rules(source)
    if not rules:
        return {}
    pools = _pools(source, candidates)
    covered: dict[RowKey, dict[str, Any]] = {}
    for key, row in _numbered(flagged):
        if row.get(CONFLICT_KEY) or row.get(YIELD_KEY):
            continue
        cents = _cents(row.get("amount"))
        movement = _take(pools, row)
        if movement is None:
            continue
        found = _single_action(movement, rules)
        if found is None:
            continue
        rule, action = found
        covered[key] = {
            "rule": rule,
            "debit": str(action["debit_account_code"]),
            "credit": str(action["credit_account_code"]),
            "cents": abs(cents or 0),
        }
    return covered


def _draft_rules(source: ReconciliationSourceFile) -> list[ReconciliationRule]:
    from apps.hub.depara_approval import STEP3_PREFIXES

    return [
        rule
        for rule in ReconciliationRule.objects.filter(
            organization_id=source.organization_id,
            company_id=source.company_id,
            state=ReconciliationRule.State.DRAFT,
        ).order_by("priority", "created_at", "id")
        if rule.name.startswith(STEP3_PREFIXES)
    ]


def flagged_actions(
    source: ReconciliationSourceFile, flagged: list[dict[str, Any]]
) -> dict[RowKey, dict[str, Any]]:
    """D-489: o que a contadora pode fazer em cada linha de “Para você decidir”.

    Chave da linha → movimento (para a ficha) e a regra em rascunho que o resolveria (mesma
    condição da D-480: uma única ação, sem conflito e sem “ignorar”)."""
    rows = list(flagged)
    if not rows:
        return {}
    drafts = _draft_rules(source)
    pools = _pools(source, rows)
    actions: dict[RowKey, dict[str, Any]] = {}
    for key, row in _numbered(rows):
        movement = _take(pools, row)
        if movement is None:
            continue
        item: dict[str, Any] = {"movement": movement}
        blocked = row.get(CONFLICT_KEY) or row.get(YIELD_KEY) or not drafts
        found = None if blocked else _single_action(movement, drafts)
        if found is not None:
            rule, action = found
            item.update(
                rule=rule,
                debit=str(action["debit_account_code"]),
                credit=str(action["credit_account_code"]),
            )
        actions[key] = item
    return actions


def with_actions(
    source: ReconciliationSourceFile, data: dict[str, Any] | None, *, return_to: str
) -> dict[str, Any] | None:
    """D-489: “Para você decidir” com a ação de cada linha (regra a aprovar e ficha)."""
    if not data or not data.get("flagged"):
        return data
    from django.urls import reverse

    actions = flagged_actions(source, list(data.get("flagged") or []))
    if not actions:
        return data
    from urllib.parse import urlencode

    from apps.hub.direct_use_ui import rule_label
    from apps.hub.month_sources_step import account_names

    codes = {
        code
        for item in actions.values()
        if "rule" in item
        for code in (item["debit"], item["credit"])
    }
    names = account_names(source, codes) if codes else {}

    def account(code: str) -> str:
        return f"{code} {names.get(code, '')}".strip()

    result = dict(data)
    rows = []
    for key, row in _numbered(data["flagged"]):
        item = actions.get(key)
        if item is None:
            rows.append(row)
            continue
        url = reverse("hub:reconciliation-movement", args=[item["movement"].pk])
        action: dict[str, Any] = {
            "movement_url": f"{url}?{urlencode({'return_to': return_to})}",
            "movement_id": str(item["movement"].pk),  # D-522
        }
        if "rule" in item:
            action.update(
                rule_id=str(item["rule"].pk),
                rule_label=rule_label(item["rule"]),
                accounts=f"débito {account(item['debit'])} · crédito {account(item['credit'])}",
            )
        rows.append({**row, "action": action})
    result["flagged"] = rows
    return result


def pending_rule_ids(source: ReconciliationSourceFile, data: dict[str, Any] | None) -> set[str]:
    """D-489: as regras que o passo 3 oferece aprovar agora (para validar o pedido)."""
    if not data or not data.get("flagged"):
        return set()
    return {
        str(item["rule"].pk)
        for item in flagged_actions(source, list(data["flagged"])).values()
        if "rule" in item
    }


def _share(value: int, total: int) -> str:
    return f"{(value / total * 100 if total else 0):.1f}".replace(".", ",")


def rule_conflicts(source: ReconciliationSourceFile, data: dict[str, Any]) -> dict[Any, Any]:
    """D-483: movimentos que os arquivos explicaram com uma conta e uma regra ativa lança em outra.

    Chave da linha do resumo → (regra, conta dos arquivos, conta da regra, centavos)."""
    from apps.hub.month_files_depara import FILE_CONTRA_KEY

    contras = data.get(FILE_CONTRA_KEY) or {}
    account = source.financial_account
    if not isinstance(contras, dict) or not contras or account is None or not account.ledger_code:
        return {}
    explained = [
        row
        for row in data.get("movements") or []
        if row.get("account") == BANK and row.get("filter") in EXPLAINED
    ]
    rules = _active_rules(source) if explained else []
    if not rules:
        return {}
    bank = str(account.ledger_code)
    pools = _pools(source, explained)
    conflicts: dict[Any, Any] = {}
    for row in explained:
        movement = _take(pools, row)
        file_code = str(contras.get(str(movement.pk)) or "") if movement is not None else ""
        found = _single_action(movement, rules) if movement is not None and file_code else None
        if found is None:
            continue
        rule, action = found
        debit, credit = str(action["debit_account_code"]), str(action["credit_account_code"])
        rule_code = credit if debit == bank else debit
        if rule_code != file_code:
            conflicts[_row_key(row)] = (rule, file_code, rule_code, abs(_cents(row["amount"]) or 0))
    return conflicts


def with_conflicts(source: ReconciliationSourceFile, data: dict[str, Any]) -> dict[str, Any]:
    """D-483 (R-12, R-13): o explicado pelos arquivos que uma regra ativa lança em outra conta
    volta para “Para você decidir”, com as duas contas no motivo."""
    conflicts = rule_conflicts(source, data)
    if not conflicts:
        return data
    from apps.hub.direct_use_ui import rule_label
    from apps.hub.month_sources_step import account_names

    names = account_names(
        source, {code for item in conflicts.values() for code in (item[1], item[2])}
    )

    def account(code: str) -> str:
        return f"{code} {names.get(code, '')}".strip()

    result = copy.deepcopy(data)
    statuses = result["statuses"]
    index = {key: position for position, key in enumerate(EXPLAINED)}
    total = int(data.get("total") or 0)
    moved: dict[str, list[int]] = defaultdict(list)
    for row in result.get("movements") or []:
        item = conflicts.get(_row_key(row))
        if item is None or row.get("filter") not in EXPLAINED:
            continue
        rule, file_code, rule_code, cents = item
        reason = (
            f"os arquivos do mês indicam a conta {account(file_code)}, mas a regra "
            f"“{rule_label(rule)}” lança na conta {account(rule_code)}: confira antes de enviar"
        )
        moved[row["filter"]].append(cents)
        row.update(
            {
                "status": "Sinalizado",
                "filter": "flagged",
                "tone": "is-warning",
                "reasons": [*(row.get("reasons") or []), reason],
                CONFLICT_KEY: True,
            }
        )
        result.setdefault("flagged", []).append(
            {
                "account": row.get("account"),
                "date": row.get("date"),
                "date_label": row.get("date_label"),
                "amount": row.get("amount"),
                "description": row.get("description"),
                "reasons": [reason],
                CONFLICT_KEY: True,
            }
        )
    count = sum(len(items) for items in moved.values())
    for key, items in moved.items():
        status = statuses[index[key]]
        left = max(int(status.get("count") or 0) - len(items), 0)
        status.update(
            {
                "count": left,
                "share": _share(left, total),
                "amount": _money(max((_cents(status.get("amount")) or 0) - sum(items), 0)),
            }
        )
    flagged_status = statuses[-1]
    now = int(flagged_status.get("count") or 0) + count
    flagged_status.update(
        {
            "count": now,
            "share": _share(now, total),
            "amount": _money(
                (_cents(flagged_status.get("amount")) or 0)
                + sum(cents for items in moved.values() for cents in items)
            ),
        }
    )
    for item in result.get("filters") or []:
        if item.get("key") in moved:
            item["count"] = max(int(item.get("count") or 0) - len(moved[item["key"]]), 0)
        elif item.get("key") == "flagged":
            item["count"] = int(item.get("count") or 0) + count
    result["rule_conflicts"] = count
    return result


def in_ledger(
    source: ReconciliationSourceFile,
    flagged: list[dict[str, Any]],
    gaps: dict[RowKey, dict[str, str]] | None = None,
) -> dict[RowKey, int]:
    """D-490: linhas de “Para você decidir” que a contadora já lançou no Razão.

    Par confirmado com o Razão, ou registro livre da mesma direção e valor a até os dias da trava
    contra lançamento em dobro; cada registro livre explica um movimento só. D-513: cada linha usa
    o Razão da própria conta, ou a outra ponta dos lançamentos das outras contas. D-515: `gaps`
    recebe as linhas de rendimento que o Razão tem no mês com outro total."""
    if not flagged:
        return {}
    from apps.hub.double_booking import LedgerMatcher

    matcher = LedgerMatcher()
    pools = _pools(source, flagged)
    found: dict[RowKey, int] = {}
    for key, row in _numbered(flagged):
        movement = _take(pools, row)
        if movement is None:
            continue
        if matcher.covers(movement):
            found[key] = abs(int(movement.amount_cents))
        elif gaps is not None and (gap := matcher.gap(movement)) is not None:
            gaps[key] = gap_view(gap)
    return found


def gap_view(gap: Any) -> dict[str, Any]:
    return {
        "month": f"{gap.month:%m/%Y}",
        "statement": _money(gap.statement_cents),
        "ledger": _money(gap.ledger_cents),
        "difference": _money(gap.difference),
        "gross": _money(gap.gross_cents),
        "discount": _money(gap.discount_cents),
        "booked": [f"{day:%d/%m/%Y}" for day in gap.booked_days],
        # D-523: para separar o que falta em receita e imposto
        "cents": [gap.gross_cents, gap.discount_cents, gap.ledger_cents, gap.difference],
        "entries": [str(pk) for pk in gap.entries],
    }


def _regroup(
    data: dict[str, Any],
    covered: dict[RowKey, int],
    *,
    key: str,
    status: str,
    filter_label: str,
    parts: Any,
) -> dict[str, Any]:
    """Tira as linhas cobertas de “Para você decidir” e as conta num grupo explicado novo."""
    result = copy.deepcopy(data)
    result["flagged"] = [
        row for row_key, row in _numbered(data["flagged"]) if row_key not in covered
    ]
    flagged = [row for row in result.get("movements") or [] if row.get("filter") == "flagged"]
    for row_key, row in _numbered(flagged):
        if row_key not in covered:
            continue
        row.update(
            {
                "status": status,
                "filter": key,
                "tone": "is-active",
                "reasons": [],
                "parts": parts(row_key),
            }
        )
    count = len(covered)
    cents = sum(covered.values())
    total = int(data.get("total") or 0)
    statuses = result["statuses"]
    flagged_status = statuses[-1]
    left = max(int(flagged_status.get("count") or 0) - count, 0)
    flagged_status.update(
        {
            "count": left,
            "share": _share(left, total),
            "amount": _money(max((_cents(flagged_status.get("amount")) or 0) - cents, 0)),
        }
    )
    statuses.insert(
        len(statuses) - 1,
        {
            "label": status,
            "count": count,
            "share": _share(count, total),
            "amount": _money(cents),
            "tone": "is-active",
            "key": key,
        },
    )
    filters = result.get("filters") or []
    for item in filters:
        if item.get("key") == "flagged":
            item["count"] = left
    position = next(
        (i for i, item in enumerate(filters) if item.get("key") == "flagged"), len(filters)
    )
    filters.insert(position, {"key": key, "label": filter_label, "count": count})
    result["filters"] = filters
    return result


def with_decided(source: ReconciliationSourceFile, data: dict[str, Any]) -> dict[str, Any]:
    """D-516 item 5: o que a pessoa resolveu no passo 3 sai de “Para você decidir”."""
    from apps.hub.month_left import decided_movements

    days = [day for row in data.get("flagged") or [] if (day := _day(row)) is not None]
    decided = decided_movements(source.company_id, min(days).replace(day=1)) if days else set()
    if not decided:
        return data
    pools = _pools(source, data["flagged"])
    covered: dict[RowKey, int] = {}
    for key, row in _numbered(data["flagged"]):
        movement = _take(pools, row)
        if movement is not None and str(movement.pk) in decided:
            covered[key] = abs(int(movement.amount_cents))
    if not covered:
        return data
    return _regroup(
        data,
        covered,
        key=DECIDED_KEY,
        status=DECIDED_STATUS,
        filter_label=DECIDED_FILTER,
        parts=lambda row_key: [
            {
                "kind": DECIDED_STATUS,
                "label": "Resolvido na lista “Para você decidir”",
                "amount": _money(covered[row_key]),
                "source": "",
                "suggestion": "",
            }
        ],
    )


def with_ledger(source: ReconciliationSourceFile, data: dict[str, Any]) -> dict[str, Any]:
    """D-490: o que já está no Razão sai de “Para você decidir” (a cliente não valida de novo)."""
    if not data.get("flagged"):
        return data
    gaps: dict[RowKey, dict[str, str]] = {}
    covered = in_ledger(source, list(data["flagged"]), gaps)
    if gaps:
        data = {
            **data,
            "flagged": [
                {**row, YIELD_KEY: gaps[key]} if key in gaps else row
                for key, row in _numbered(data["flagged"])
            ],
        }
    if not covered:
        return data
    result = _regroup(
        data,
        covered,
        key=LEDGER_KEY,
        status=LEDGER_STATUS,
        filter_label=LEDGER_FILTER,
        parts=lambda row_key: [
            {
                "kind": LEDGER_PART,
                "label": "Lançado no Domínio pela contadora",
                "amount": _money(covered[row_key]),
                "source": "Razão",
                "suggestion": "",
            }
        ],
    )
    result["ledger_covered"] = len(covered)
    return result


def with_rules(
    source: ReconciliationSourceFile, data: dict[str, Any] | None
) -> dict[str, Any] | None:
    """O resumo do passo 3 sem o que já está no Razão (D-490) nem o coberto por regra (D-480)."""
    if not data or not data.get("statuses"):
        return data
    data = with_conflicts(source, data)  # D-483
    data = with_decided(source, data)  # D-516
    data = with_ledger(source, data)  # D-490
    if not data.get("flagged"):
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

    result = _regroup(
        data,
        {row_key: item["cents"] for row_key, item in covered.items()},
        key=RULE_KEY,
        status=RULE_STATUS,
        filter_label=RULE_FILTER,
        parts=lambda row_key: [
            {
                "kind": RULE_PART,
                "label": (
                    f"débito {account(covered[row_key]['debit'])} · "
                    f"crédito {account(covered[row_key]['credit'])}"
                ),
                "amount": _money(covered[row_key]["cents"]),
                "source": rule_label(covered[row_key]["rule"]),
                "suggestion": "",
            }
        ],
    )
    result["rules_covered"] = len(covered)
    return result

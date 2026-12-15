"""D-397 item 8: what really happened to each bank movement, in the client's words (direct use).

Offices outside direct use keep the existing review-oriented screens; nothing here writes.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from typing import Any

from apps.hub.models import (
    JournalEntry,
    MovementReconciliation,
    NormalizedMovement,
    ReconciliationRule,
)

OUTCOMES: dict[str, tuple[str, str]] = {
    "confirmed": ("Conferido com o Razão", "is-active"),
    "exported": ("Enviado ao Domínio", "is-active"),
    "posted": ("Lançado pela CICA", "is-active"),
    "repeated": ("No Razão · valor repetido", "is-active"),
    "repeated_missing": ("Valor repetido · um pode faltar no Razão", "is-warning"),
    "split": ("No Razão em vários lançamentos · não lançado", "is-muted"),
    "similar": ("Parecido com o Razão · não lançado", "is-muted"),
    "month_yield": ("Rendimento do mês já no Razão · não lançado", "is-muted"),
    "no_rule": ("Sem regra · não lançado", "is-muted"),
    "pdf_unvalidated": ("PDF sem leitura validada · não lançado", "is-muted"),
    "no_razao": ("Aguardando o Razão do mês", "is-muted"),
    "before_ledger": ("Antes de setembro de 2026 · sem Razão", "is-muted"),
    "statement_only": ("Extrato sem Razão", "is-muted"),
    "repeated_file": ("Repetido de outro extrato · não lançado", "is-muted"),
    "ignored": ("Ignorado", "is-muted"),
}
HELP = {
    "confirmed": "Já está no Razão do Domínio.",
    "exported": "Lançado pela CICA e incluído num arquivo para o Domínio.",
    "posted": "Lançado pela CICA; vai no próximo arquivo para o Domínio.",
    "repeated": (
        "Está no Razão, mas há mais registros de mesmo valor e data do que movimentos (ou uma "
        "conferência do grupo foi desfeita); a CICA não escolhe qual é qual e não lança nada."
    ),
    "repeated_missing": (
        "Há mais movimentos iguais (mesmo valor e data) no extrato do que no Razão; a CICA "
        "não sabe qual falta e não lança nada."
    ),
    "split": (
        "No Razão do mesmo dia há lançamentos que somam exatamente este valor (por exemplo, "
        "folha por funcionário ou principal e juros); a CICA não lança para não duplicar."
    ),
    "similar": (
        "Há um registro parecido no Razão (mesmo valor e data próxima, ou mesmo valor e mesma "
        "nota); não foi lançado."
    ),
    "month_yield": (
        "O Razão tem o rendimento do mês num lançamento só; a CICA compara o total do mês e não "
        "lança dia a dia para não duplicar."
    ),
    "no_rule": "Nenhuma regra reconhece este histórico ainda; nada foi lançado.",
    "pdf_unvalidated": (
        "Veio de um extrato em PDF cuja leitura a CICA não confere pelo saldo; ela compara com o "
        "Razão, mas não lança. Para lançar, envie o OFX do banco."
    ),
    "no_razao": "O Razão deste mês ainda não chegou; a CICA lança depois que ele chegar.",
    "before_ledger": (
        "A CICA só confere com o Razão do Domínio a partir de setembro de 2026; este movimento é "
        "de antes. Confira se o extrato do banco é do período certo."
    ),
    "statement_only": "Conta sem conta contábil no Domínio: só consulta do extrato.",
    "repeated_file": (
        "O mesmo movimento (data e valor) já veio de outro arquivo do extrato desta conta; a CICA "
        "não lança duas vezes."
    ),
    "ignored": "Marcado para não lançar.",
}


def movement_outcomes(movements: Iterable[NormalizedMovement]) -> dict[str, dict[str, str]]:
    from apps.hub.direct_use import _ledger_months, unvalidated_pdf
    from apps.hub.double_booking import covered_by_same_day_sum, is_similar, ledger_index
    from apps.hub.ledger_requests import FIRST_LEDGER_MONTH

    movements = [m for m in movements if m is not None]
    if not movements:
        return {}
    ids = [m.pk for m in movements]
    confirmed = set(
        MovementReconciliation.objects.filter(
            movement_id__in=ids, state=MovementReconciliation.State.CONFIRMED
        ).values_list("movement_id", flat=True)
    )
    entry_state: dict[Any, str] = {}
    rank: dict[str, int] = {JournalEntry.State.EXPORTED: 3, JournalEntry.State.APPROVED: 2}
    for movement_id, state in (
        JournalEntry.objects.filter(movement_id__in=ids)
        .exclude(state=JournalEntry.State.INVALID)
        .exclude(purpose="source_ledger")
        .values_list("movement_id", "state")
    ):
        if rank.get(state, 0) > rank.get(entry_state.get(movement_id, ""), 0):
            entry_state[movement_id] = state
    accounts: dict[Any, tuple[set[tuple[int, int]], Any]] = {}
    result: dict[str, dict[str, str]] = {}
    for movement in movements:
        account = movement.financial_account
        if movement.review_state == NormalizedMovement.ReviewState.IGNORED:
            key = "repeated_file" if repeated_file(movement) else "ignored"
        elif movement.pk in confirmed:
            key = "confirmed"
        elif entry_state.get(movement.pk) == JournalEntry.State.EXPORTED:
            key = "exported"
        elif entry_state.get(movement.pk) == JournalEntry.State.APPROVED:
            key = "posted"
        elif account is None or not account.ledger_code:
            key = "statement_only"
        else:
            if account.pk not in accounts:
                accounts[account.pk] = (_ledger_months(account), ledger_index(account))
            months, index = accounts[account.pk]
            occurred = movement.occurred_on
            if occurred is not None and occurred < FIRST_LEDGER_MONTH:
                key = "before_ledger"  # D-469: o Razão desse mês nunca será pedido
            elif occurred is None or (occurred.year, occurred.month) not in months:
                # D-513: já lançado pelo Razão de outra conta da empresa (transferência)
                key = "similar" if is_similar(index, movement) else "no_razao"
            elif _same_day_free(index, movement):
                key = (
                    "repeated"
                    if _same_day_free(index, movement) >= _same_day_bank(movement)
                    else "repeated_missing"
                )
            elif covered_by_same_day_sum(index, movement):
                key = "split"
            elif movement.pk in index.yields:
                key = "month_yield"  # D-515
            elif is_similar(index, movement):
                key = "similar"
            elif unvalidated_pdf(movement):
                key = "pdf_unvalidated"
            else:
                key = "no_rule"
        label, css = OUTCOMES[key]
        help_text = HELP[key]
        if key == "repeated_file":
            help_text = f"{help_text} Arquivo de origem: {repeated_file(movement)}."
        result[str(movement.pk)] = {"key": key, "label": label, "css": css, "help": help_text}
    return result


def repeated_file(movement: NormalizedMovement) -> str:
    """D-416: name of the other statement file this ignored movement repeats, if any."""
    details = movement.confidence_details or {}
    if details.get("ignored_reason") != "repeated_from_other_file":
        return ""
    return str(details.get("repeated_file") or "outro arquivo")


def _same_day_free(index: Any, movement: NormalizedMovement) -> int:
    """Free Razão records with the same day, direction and amount (repeated values)."""
    return sum(
        1
        for occurred, used_by in index.get((movement.direction, abs(movement.amount_cents)), ())
        if occurred == movement.occurred_on and not (used_by - {movement.pk})
    )


def _same_day_bank(movement: NormalizedMovement) -> int:
    """Bank movements of the account still open with the same day, direction and amount."""
    return (
        NormalizedMovement.objects.filter(
            organization_id=movement.organization_id,
            financial_account_id=movement.financial_account_id,
            source_file__origin="bank_statement",
            occurred_on=movement.occurred_on,
            direction=movement.direction,
            amount_cents=movement.amount_cents,
        )
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exclude(reconciliations__state=MovementReconciliation.State.CONFIRMED)
        .count()
    )


def outcome_counts(outcomes: dict[str, dict[str, str]]) -> list[dict[str, Any]]:
    counts = Counter(item["key"] for item in outcomes.values())
    return [
        {"key": key, "label": OUTCOMES[key][0], "count": counts[key], "help": HELP[key]}
        for key in OUTCOMES
        if counts[key]
    ]


def rule_label(rule: ReconciliationRule | None) -> str:
    """Pattern instead of the technical rule name ("DE-PARA Razão 0d00…")."""
    from apps.hub.depara_ai_auto import RULE_PREFIX as AI_PREFIX
    from apps.hub.depara_ledger import LEVEL_LABELS, RULE_PREFIX, suggestion_evidence

    if rule is None:
        return ""
    if not rule.name.startswith((RULE_PREFIX, AI_PREFIX)):
        return rule.name
    evidence = suggestion_evidence(rule) or {}
    if rule.name.startswith(AI_PREFIX):
        from apps.audit.models import AuditEvent
        from apps.hub.depara_ai_auto import SUGGESTED_ACTION

        event = (
            AuditEvent.objects.filter(action=SUGGESTED_ACTION, target_id=str(rule.pk))
            .order_by("-occurred_at")
            .first()
        )
        label = (event.metadata or {}).get("label", "") if event else ""
        return f"Regra da IA: “{label}”" if label else "Regra da IA"
    label = evidence.get("label", "")
    level = LEVEL_LABELS.get(evidence.get("level", ""), "Padrão")
    return f"Regra pelo Razão: {level.lower()} “{label}”" if label else "Regra pelo Razão"

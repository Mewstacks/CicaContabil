"""D-463 item 7: o que os outros arquivos do mês explicam vira sugestão DE-PARA a aprovar.

D-483: a conta a que os arquivos chegam também fica guardada para os movimentos já lançados no
Razão; quando ela é a mesma da contadora, o aprendizado do Razão aceita a regra com um só exemplo.

Só para movimentos do extrato ainda sem lançamento (fora do Razão, sem regra e sem lançamento da
CICA). Cada sugestão é uma regra em rascunho com prefixo próprio: a rotina do uso direto (D-393)
não a ativa nem a retira. Uma pessoa ativa ou descarta no passo 3; ativa, o lançamento do que
falta entra no arquivo do Domínio pelo caminho de sempre (``post_unbooked``).
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
from datetime import date
from typing import Any

from django.db import transaction

from apps.audit.services import record_event
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    NormalizedMovement,
    ReconciliationRule,
    ReconciliationSourceFile,
)

logger = logging.getLogger(__name__)
RULE_PREFIX = "DE-PARA Arquivos"
SUGGESTED_ACTION = "hub.reconciliation.depara_month_files_suggested"
DECISION = "D-463"
MAX_RULES = 60
FILE_CONTRA_KEY = "file_contra"  # D-483: movimento → conta única dada pelos arquivos do mês


def _fingerprint(
    account: FinancialAccount, conditions: list[dict[str, Any]], debit: str, credit: str
) -> str:
    payload = {
        "account": str(account.pk),
        "conditions": conditions,
        "debit": debit,
        "credit": credit,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()


def _contra(line: Any, suggestions: Any) -> tuple[str, str] | None:
    """A única conta “banco” sugerida para a linha, com o motivo; ``None`` se não for única."""
    accounts: set[str] = set()
    labels: list[str] = []
    for part in line.parts:
        for suggestion in suggestions.for_part(part):
            if suggestion.role != "banco":
                continue
            if len(suggestion.accounts) != 1:
                return None
            accounts.add(str(suggestion.accounts[0].code))
        labels.append(part.label)
    if len(accounts) != 1:
        return None
    return next(iter(accounts)), "; ".join(dict.fromkeys(label for label in labels if label))[:240]


def _open(movement: NormalizedMovement) -> bool:
    """Movimento que ainda vai para o arquivo do Domínio se uma regra o reconhecer."""
    from apps.hub.direct_use import unvalidated_pdf
    from apps.hub.models import JournalEntry

    return (
        movement.classification_source == NormalizedMovement.ClassificationSource.NONE
        and movement.review_state != NormalizedMovement.ReviewState.IGNORED
        and not movement.reconciliations.filter(state="confirmed").exists()
        and not movement.journal_entries.exclude(state=JournalEntry.State.INVALID).exists()
        and not unvalidated_pdf(movement)
    )


def _conditions(
    movement: NormalizedMovement, account: FinancialAccount
) -> list[dict[str, Any]] | None:
    from apps.hub.depara_ledger import _raw_words

    words = _raw_words(movement.description or "")
    if not words:
        return None
    pattern = r"\b" + r"\b.*\b".join(re.escape(word) for word in words) + r"\b"
    if len(pattern) > 160:
        return None
    return [
        {"field": "description", "operator": "regex", "value": pattern},
        {"field": "direction", "operator": "equals", "value": movement.direction},
        {"field": "financial_account", "operator": "equals", "value": account.account_reference},
    ]


def create_suggestions(
    *,
    source: ReconciliationSourceFile,
    movements: dict[int, NormalizedMovement],
    output: Any,
    actor: Any,
    request: Any = None,
) -> list[str]:
    """Rascunhos DE-PARA para as linhas explicadas; devolve os ids das regras deste envio."""
    from apps.hub.depara_ledger import _matches, ledger_examples

    account = source.financial_account
    suggestions = getattr(output, "suggestions", None)
    if account is None or not account.ledger_code or suggestions is None:
        return []
    examples, _others = ledger_examples(account)
    grouped: dict[str, dict[str, Any]] = {}
    for line in output.result.lines:
        if line.bank.account != "extrato" or not line.parts:
            continue
        movement = movements.get(line.bank.index)
        if movement is None or not _open(movement):
            continue
        found = _contra(line, suggestions)
        if found is None:
            continue
        contra, label = found
        if contra == str(account.ledger_code):
            continue
        conditions = _conditions(movement, account)
        if conditions is None:
            continue
        debit, credit = (
            (contra, account.ledger_code)
            if movement.direction == NormalizedMovement.Direction.OUTFLOW
            else (account.ledger_code, contra)
        )
        if any(
            _matches(conditions, example.movement) and example.action != (debit, credit)
            for example in examples
        ):
            continue  # o Razão já diz outra conta para este histórico
        key = _fingerprint(account, conditions, debit, credit)
        item = grouped.setdefault(
            key,
            {"conditions": conditions, "debit": debit, "credit": credit, "label": label, "ids": []},
        )
        item["ids"].append(str(movement.pk))
    rule_ids: list[str] = []
    with transaction.atomic():
        ClientCompany.objects.select_for_update().get(
            pk=source.company_id, organization_id=source.organization_id
        )
        for key, item in list(grouped.items())[:MAX_RULES]:
            name = f"{RULE_PREFIX} {key[:24]}"
            existing = ReconciliationRule.objects.filter(
                organization_id=source.organization_id, company_id=source.company_id, name=name
            ).first()
            if existing is not None:
                rule_ids.append(str(existing.pk))
                continue
            rule = ReconciliationRule.objects.create(
                organization_id=source.organization_id,
                company_id=source.company_id,
                name=name,
                priority=150,  # depois das regras do Razão (100), antes da IA (200)
                state=ReconciliationRule.State.DRAFT,
                all_conditions=item["conditions"],
                any_conditions=[],
                actions={
                    "debit_account_code": item["debit"],
                    "credit_account_code": item["credit"],
                    "accounting_history": item["label"][:500] or "Outros arquivos do mês",
                    # Ativar é a aprovação: sem segunda revisão por movimento.
                    "require_review": False,
                },
            )
            record_event(
                action=SUGGESTED_ACTION,
                actor=actor,
                organization=source.organization,
                target=rule,
                request=request,
                metadata={
                    "decision": DECISION,
                    "financial_account_id": str(account.pk),
                    "source_file_id": str(source.pk),
                    "label": item["label"],
                    "movement_ids": item["ids"][:200],
                    "source": "outros_arquivos",
                },
            )
            rule_ids.append(str(rule.pk))
    return rule_ids


def rows(source: ReconciliationSourceFile, rule_ids: list[str]) -> list[dict[str, Any]]:
    """Sugestões deste extrato para a tela, com o movimento de exemplo e os nomes das contas."""
    from apps.hub.postable_accounts import account_names
    from apps.hub.reconciliation_service import _matches_condition

    if not rule_ids:
        return []
    rules = list(
        ReconciliationRule.objects.filter(
            organization_id=source.organization_id,
            company_id=source.company_id,
            pk__in=rule_ids,
            name__startswith=RULE_PREFIX,
        ).order_by("created_at", "id")
    )
    codes = {
        str(rule.actions.get(key) or "")
        for rule in rules
        for key in ("debit_account_code", "credit_account_code")
    } - {""}
    names = account_names(source.company, codes)
    ledger_code = str(getattr(source.financial_account, "ledger_code", "") or "")
    movements = list(source.movements.exclude(amount_cents=0).order_by("occurred_on", "id"))
    result = []
    for rule in rules:
        debit = str(rule.actions.get("debit_account_code") or "")
        credit = str(rule.actions.get("credit_account_code") or "")
        contra = credit if debit == ledger_code else debit
        matched = [
            movement
            for movement in movements
            if all(_matches_condition(condition, movement) for condition in rule.all_conditions)
        ]
        sample = matched[0] if matched else None
        result.append(
            {
                "rule": rule,
                "description": sample.description if sample else "",
                "occurred_on": sample.occurred_on if sample else None,
                "amount": (abs(sample.amount_cents) / 100) if sample else None,
                "direction": "Saída" if sample and sample.direction == "outflow" else "Entrada",
                "count": len(matched),
                "contra": contra,
                "contra_name": names.get(contra, ""),
                "why": rule.actions.get("accounting_history", ""),
            }
        )
    return result


def discard(*, rule: ReconciliationRule, actor: Any, request: Any = None) -> None:
    current = ReconciliationRule.objects.select_for_update().get(pk=rule.pk)
    if current.state != ReconciliationRule.State.DRAFT:
        raise ValueError("A sugestão mudou. Recarregue a página antes de continuar.")
    current.state = ReconciliationRule.State.DISABLED
    current.save(update_fields=["state", "updated_at"])
    record_event(
        action="hub.reconciliation.rule.state_changed",
        actor=actor,
        organization=current.organization,
        target=current,
        request=request,
        metadata={"state": "disabled", "reason": "sugestao_descartada", "decision": DECISION},
    )


def file_contras(
    *, source: ReconciliationSourceFile, movements: dict[int, NormalizedMovement], output: Any
) -> dict[str, str]:
    """D-483: a conta de contrapartida única a que os arquivos do mês chegaram, por movimento.

    Vale para todo movimento do extrato, lançado ou não. Guardado no resumo do passo 3, serve para
    confirmar o exemplo do Razão (aprendizado com um só exemplo) e para avisar quando uma regra
    DE-PARA ativa lança em outra conta."""
    account = source.financial_account
    suggestions = getattr(output, "suggestions", None)
    if account is None or not account.ledger_code or suggestions is None:
        return {}
    found: dict[str, str] = {}
    for line in output.result.lines:
        if line.bank.account != "extrato" or not line.parts:
            continue
        movement = movements.get(line.bank.index)
        contra = _contra(line, suggestions) if movement is not None else None
        if movement is None or contra is None or contra[0] == str(account.ledger_code):
            continue
        found[str(movement.pk)] = contra[0]
    return found


def stored_file_contras(account: FinancialAccount) -> dict[str, str]:
    """Movimento → conta que os arquivos do mês indicaram (gravado no passo 3, D-483)."""
    from apps.hub.models import MonthSourcesSummary

    stored: dict[str, str] = {}
    for summary in MonthSourcesSummary.objects.filter(
        organization_id=account.organization_id,
        company_id=account.company_id,
        source_file__financial_account=account,
    ).only("summary"):
        contras = (summary.summary or {}).get(FILE_CONTRA_KEY)
        if isinstance(contras, dict):
            stored.update({str(key): str(value) for key, value in contras.items()})
    return stored


def confirmed_examples(account: FinancialAccount, examples: list[Any]) -> frozenset[Any]:
    """D-483: movimentos cujo exemplo do Razão tem a mesma conta que os arquivos do mês deram."""
    if not examples or not account.ledger_code:
        return frozenset()
    stored = stored_file_contras(account)
    if not stored:
        return frozenset()
    bank = str(account.ledger_code)
    confirmed = set()
    for example in examples:
        contra = example.credit if str(example.debit) == bank else example.debit
        if stored.get(str(example.movement.pk)) == str(contra):
            confirmed.add(example.movement.pk)
    return frozenset(confirmed)


def month_movements(source: ReconciliationSourceFile, month: date) -> dict[int, NormalizedMovement]:
    """Mesma ordem de ``bank_lines``: índice da linha → movimento."""
    from apps.hub.month_sources_step import _month_end

    movements = (
        source.movements.filter(occurred_on__gte=month, occurred_on__lte=_month_end(month))
        .exclude(amount_cents=0)
        .order_by("occurred_on", "created_at", "pk")
    )
    return {index: movement for index, movement in enumerate(movements, 1)}

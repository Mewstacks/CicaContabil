"""D-391: DE-PARA suggestions learned from the contra accounts the office booked in the Razão.

Truth comes only from confirmed bank-statement ↔ Razão reconciliations whose Domínio journal
has exactly one contra line. A suggestion needs repeated, unanimous evidence and must not match
any other historical movement of the account with a different contra account. Suggestions are
created as DRAFT rules; activation stays a human decision (depara_rule_activation).
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any

from django.db import transaction

from apps.audit.models import AuditEvent
from apps.audit.services import record_event
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    MovementReconciliation,
    NormalizedMovement,
    ReconciliationRule,
)
from apps.hub.reconciliation_bridge import independent_record
from apps.hub.reconciliation_service import _matches_condition

logger = logging.getLogger(__name__)
SUGGESTED_ACTION = "hub.reconciliation.depara_ledger_suggested"
RULE_PREFIX = "DE-PARA Razão"
LEVELS = (
    # (name, minimum support)
    ("exato", 2),
    ("palavras", 2),
    ("inicio", 5),
)
LEVEL_LABELS = {
    "exato": "Histórico igual a",
    "palavras": "Histórico com as palavras",
    "inicio": "Histórico começa com",
    "geral": "Histórico começa com",
}
# D-481: regra geral com exceções ("PAGAMENTO PIX", menos os favorecidos lançados em outra conta).
GENERAL = "geral"
GENERAL_MINIMUM = 8
GENERAL_SHARE = 0.8
GENERAL_EXCEPTIONS = 6
# D-483: com um só exemplo, a regra por favorecido nasce quando os outros arquivos do mês, por conta
# própria, chegaram à mesma conta que a contadora usou no Razão (duas fontes concordando).
CONFIRMED_LEVELS = ("exato", "palavras")


@dataclass(frozen=True)
class LedgerExample:
    movement: NormalizedMovement
    debit: str
    credit: str
    history: str
    month: str

    @property
    def action(self) -> tuple[str, str]:
        return self.debit, self.credit


@dataclass
class Suggestion:
    level: str
    label: str
    direction: str
    conditions: list[dict[str, Any]]
    debit: str
    credit: str
    history: str
    examples: list[LedgerExample] = field(default_factory=list)
    confirmed_by_files: bool = False  # D-483: abaixo do mínimo, aceita pelos arquivos do mês

    @property
    def support(self) -> int:
        return len(self.examples)

    @property
    def months(self) -> list[str]:
        return sorted({example.month for example in self.examples})

    def fingerprint(self) -> str:
        payload = {"conditions": self.conditions, "debit": self.debit, "credit": self.credit}
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(encoded.encode()).hexdigest()


def _plain(text: str) -> str:
    folded = unicodedata.normalize("NFKD", text or "")
    ascii_text = "".join(char for char in folded if not unicodedata.combining(char)).upper()
    return " ".join(re.sub(r"[^A-Z0-9 ]", " ", ascii_text).split())


def _raw_words(text: str) -> list[str]:
    return [word for word in re.split(r"[\W_]+", text or "") if word and not re.search(r"\d", word)]


def _words(text: str) -> list[str]:
    return [_plain(word) for word in _raw_words(text) if _plain(word)]


def ledger_examples(
    account: FinancialAccount,
) -> tuple[list[LedgerExample], list[NormalizedMovement]]:
    """Single-contra truth examples, plus every other reconciled movement (for false positives)."""
    by_movement: dict[Any, list[MovementReconciliation]] = defaultdict(list)
    for row in MovementReconciliation.objects.filter(
        organization_id=account.organization_id,
        state=MovementReconciliation.State.CONFIRMED,
        movement__financial_account=account,
        movement__company_id=account.company_id,
        movement__source_file__origin="bank_statement",
    ).select_related("movement", "movement__financial_account", "entry"):
        by_movement[row.movement_id].append(row)
    examples: list[LedgerExample] = []
    others: list[NormalizedMovement] = []
    for rows in by_movement.values():
        movement = rows[0].movement
        if len(rows) != 1 or rows[0].amount_cents != abs(movement.amount_cents):
            others.append(movement)
            continue
        entry = rows[0].entry
        record = independent_record(entry)
        lines = list(entry.lines.all()) if record is not None else []
        bank = [line for line in lines if line.pk == record.bank_line_id] if record else []
        contra = [line for line in lines if record is None or line.pk != record.bank_line_id]
        if len(bank) != 1 or len(contra) != 1 or not movement.occurred_on:
            others.append(movement)
            continue
        sides = {bank[0].side: bank[0].account_code, contra[0].side: contra[0].account_code}
        debit, credit = sides.get("debit", ""), sides.get("credit", "")
        if not debit or not credit or debit == credit:
            others.append(movement)
            continue
        examples.append(
            LedgerExample(
                movement=movement,
                debit=str(debit),
                credit=str(credit),
                history=(entry.history or "").strip(),
                month=movement.occurred_on.strftime("%Y-%m"),
            )
        )
    return examples, others


def split_movements(account: FinancialAccount) -> list[NormalizedMovement]:
    """D-520: movimentos confirmados que a contadora lançou em mais de uma contrapartida."""
    contras: dict[Any, set[str]] = defaultdict(set)
    movements: dict[Any, NormalizedMovement] = {}
    for row in (
        MovementReconciliation.objects.filter(
            organization_id=account.organization_id,
            state=MovementReconciliation.State.CONFIRMED,
            movement__financial_account=account,
            movement__company_id=account.company_id,
            movement__source_file__origin="bank_statement",
        )
        .select_related("movement", "movement__financial_account", "entry")
        .prefetch_related("entry__lines")
    ):
        record = independent_record(row.entry)
        if record is None:
            continue
        movements[row.movement_id] = row.movement
        contras[row.movement_id] |= {
            str(line.account_code)
            for line in row.entry.lines.all()
            if line.pk != record.bank_line_id and line.account_code
        }
    return [movements[pk] for pk, codes in contras.items() if len(codes) > 1]


def _description_condition(
    level: str, group: list[LedgerExample]
) -> tuple[dict[str, Any], str] | None:
    descriptions = [example.movement.description or "" for example in group]
    if level == "exato":
        if len({text.casefold().strip() for text in descriptions}) != 1:
            return None
        value = descriptions[0].strip()
        return {"field": "description", "operator": "equals", "value": value}, value
    words = _raw_words(descriptions[0])
    if level == "inicio":
        words = words[:2]
    if not words or (level == "inicio" and len(words) < 2):
        return None
    if level == "inicio":
        pattern = r"^\W*" + r"\W+".join(re.escape(word) for word in words) + r"\b"
    else:
        # D-481: a última palavra vale pelo começo. O extrato em PDF corta o histórico na largura
        # da coluna ("MAREE INSTITUICAO D"), e o do Domínio traz o nome inteiro ("... DE PA").
        pattern = r"\b" + r"\b.*\b".join(re.escape(word) for word in words)
    if len(pattern) > 160:
        return None
    label = " ".join(_plain(word) for word in words)
    return {"field": "description", "operator": "regex", "value": pattern}, label


def _group_key(level: str, example: LedgerExample) -> str:
    text = example.movement.description or ""
    if level == "exato":
        return text.casefold().strip()
    words = _words(text)
    return " ".join(words[:2] if level == "inicio" else words)


def _matches(conditions: list[dict[str, Any]], movement: NormalizedMovement) -> bool:
    return all(_matches_condition(condition, movement) for condition in conditions)


def _history(group: list[LedgerExample], label: str) -> str:
    histories = Counter(example.history for example in group if example.history)
    if histories:
        text, count = histories.most_common(1)[0]
        if count * 2 >= len(group):
            return text[:500]
    return label[:500]


def propose(account: FinancialAccount) -> dict[str, Any]:
    """Validated suggestions for one bank account; read only."""
    from apps.hub.month_files_depara import confirmed_examples

    examples, others = ledger_examples(account)
    active = frozenset(
        ReconciliationRule.objects.filter(
            organization_id=account.organization_id,
            company_id=account.company_id,
            name__startswith=RULE_PREFIX,
            state=ReconciliationRule.State.ACTIVE,
        ).values_list("name", flat=True)
    )
    return propose_from(
        examples,
        others,
        account.account_reference,
        confirmed_examples(account, examples),
        active_names=active,
    )


def propose_from(
    examples: list[LedgerExample],
    others: list[NormalizedMovement],
    reference: str,
    confirmed: frozenset[Any] = frozenset(),
    active_names: frozenset[str] | None = None,
) -> dict[str, Any]:
    """`propose` sobre exemplos já lidos (também usado para medir fora da amostra).

    ``confirmed``: movimentos cujo exemplo do Razão os outros arquivos do mês confirmaram
    (D-483). ``active_names``: nomes das regras ativas; a regra geral só substitui as que cobre
    quando está entre elas (D-486). ``None`` (medições) trata a regra geral como ativa."""
    candidates: list[Suggestion] = []
    rejected: Counter[str] = Counter()
    for level, minimum in LEVELS:
        groups: dict[tuple[str, str], list[LedgerExample]] = defaultdict(list)
        for example in examples:
            key = _group_key(level, example)
            if key:
                groups[(key, example.movement.direction)].append(example)
        for (_key, direction), group in groups.items():
            by_files = (
                len(group) < minimum
                and level in CONFIRMED_LEVELS
                and all(example.movement.pk in confirmed for example in group)
            )
            if len(group) < minimum and not by_files:
                continue
            actions = {example.action for example in group}
            if len(actions) != 1:
                rejected["divergente"] += 1
                continue
            built = _description_condition(level, group)
            if built is None:
                rejected["padrao_invalido"] += 1
                continue
            condition, label = built
            conditions = [
                condition,
                {"field": "direction", "operator": "equals", "value": direction},
                {"field": "financial_account", "operator": "equals", "value": reference},
            ]
            if not all(_matches(conditions, example.movement) for example in group):
                rejected["padrao_invalido"] += 1
                continue
            action = next(iter(actions))
            false_positive = any(
                _matches(conditions, example.movement) and example.action != action
                for example in examples
            ) or any(_matches(conditions, movement) for movement in others)
            if false_positive:
                rejected["casaria_outra_conta"] += 1
                continue
            covered = [example for example in examples if _matches(conditions, example.movement)]
            candidates.append(
                Suggestion(
                    level=level,
                    label=label,
                    direction=direction,
                    conditions=conditions,
                    debit=action[0],
                    credit=action[1],
                    history=_history(group, label),
                    examples=covered,
                    confirmed_by_files=by_files,
                )
            )
    # Keep the broadest validated rule; drop a narrower one fully covered with the same action.
    candidates.extend(_general_suggestions(examples, others, reference, candidates))
    order = {name: index for index, (name, _minimum) in enumerate(LEVELS)}
    order[GENERAL] = len(LEVELS)
    candidates.sort(key=lambda item: (-order[item.level], -item.support))
    kept: list[Suggestion] = []

    def replaces(rule: Suggestion) -> bool:
        # D-486: a regra geral em rascunho convive com as regras por favorecido que cobre.
        return rule.level != GENERAL or active_names is None or _rule_name(rule) in active_names

    for candidate in candidates:
        ids = {example.movement.pk for example in candidate.examples}
        if any(
            replaces(k)
            and (k.debit, k.credit) == (candidate.debit, candidate.credit)
            and ids <= {example.movement.pk for example in k.examples}
            for k in kept
        ):
            continue
        kept.append(candidate)
    covered_ids = {example.movement.pk for suggestion in kept for example in suggestion.examples}
    return {
        "examples": len(examples),
        "excluded_compound_or_partial": len(others),
        "suggestions": kept,
        "covered": len(covered_ids),
        "rejected": dict(rejected),
    }


def _exception_pattern(words: list[str]) -> str:
    return r"^(?!.*\b" + r"\b.*\b".join(re.escape(word) for word in words) + ")"


def _general_suggestions(
    examples: list[LedgerExample],
    others: list[NormalizedMovement],
    reference: str,
    found: list[Suggestion],
) -> list[Suggestion]:
    """D-481: começo do histórico com uma conta dominante e poucas exceções por favorecido.

    O grupo de “Histórico começa com” que a regra comum recusa (contas divergentes ou movimento
    desdobrado no Razão) vira regra quando a conta dominante tem pelo menos 8 exemplos e 80% do
    grupo; cada exceção é excluída pelas palavras próprias do histórico dela (o favorecido). As
    exceções ficam sem regra, para a contadora decidir."""
    groups: dict[tuple[str, str], list[LedgerExample]] = defaultdict(list)
    for example in examples:
        key = _group_key("inicio", example)
        if key:
            groups[(key, example.movement.direction)].append(example)
    covered_by_found = {(s.direction, s.label) for s in found if s.level == "inicio"}
    suggestions: list[Suggestion] = []
    for (key, direction), group in groups.items():
        if (direction, key) in covered_by_found:
            continue
        built = _description_condition("inicio", group)
        if built is None:
            continue
        base, label = built
        scope = [
            base,
            {"field": "direction", "operator": "equals", "value": direction},
            {"field": "financial_account", "operator": "equals", "value": reference},
        ]
        members = [e for e in examples if _matches(scope, e.movement)]
        split = [m for m in others if _matches(scope, m)]
        counts = Counter(e.action for e in members)
        if not counts:
            continue
        action, support = counts.most_common(1)[0]
        dissent = [e.movement for e in members if e.action != action] + split
        if not dissent or support < GENERAL_MINIMUM:
            continue
        if support / (len(members) + len(split)) < GENERAL_SHARE:
            continue
        texts = [e.movement.description or "" for e in members]
        common = {
            word
            for word, count in Counter(w for t in texts for w in set(_words(t))).items()
            if count * 2 >= len(texts)
        }
        exceptions: list[list[str]] = []
        for movement in dissent:
            own = [w for w in _raw_words(movement.description or "") if _plain(w) not in common]
            if not own:
                exceptions = []
                break
            if own[:2] not in exceptions:
                exceptions.append(own[:2])
        if not exceptions or len(exceptions) > GENERAL_EXCEPTIONS:
            continue
        excluded = [
            {"field": "description", "operator": "regex", "value": _exception_pattern(words)}
            for words in exceptions
        ]
        if any(len(item["value"]) > 160 for item in excluded):
            continue
        conditions = [scope[0], *excluded, *scope[1:]]
        if any(_matches(conditions, movement) for movement in dissent):
            continue
        covered = [e for e in members if _matches(conditions, e.movement)]
        if len(covered) < GENERAL_MINIMUM or any(e.action != action for e in covered):
            continue
        names = ", ".join(" ".join(_plain(w) for w in words) for words in exceptions)
        suggestions.append(
            Suggestion(
                level=GENERAL,
                label=f"{label}, exceto {names}",
                direction=direction,
                conditions=conditions,
                debit=action[0],
                credit=action[1],
                history=_history(covered, label),
                examples=covered,
            )
        )
    return suggestions


def _rule_name(suggestion: Suggestion) -> str:
    return f"{RULE_PREFIX} {suggestion.fingerprint()[:24]}"


@transaction.atomic
def create_drafts(account: FinancialAccount) -> dict[str, Any]:
    """Create one DRAFT rule per new validated suggestion (technical actor, no activation)."""
    ClientCompany.objects.select_for_update().get(
        pk=account.company_id, organization_id=account.organization_id
    )
    result = propose(account)
    created, existing = [], 0
    for suggestion in result["suggestions"]:
        name = _rule_name(suggestion)
        found = ReconciliationRule.objects.filter(
            organization_id=account.organization_id, company_id=account.company_id, name=name
        ).first()
        if found is not None:
            existing += 1
            if _revive(found, account):
                _record_suggestion(account, found, suggestion)  # evidência atual
            continue
        rule = ReconciliationRule.objects.create(
            organization_id=account.organization_id,
            company_id=account.company_id,
            name=name,
            priority=100,
            state=ReconciliationRule.State.DRAFT,
            all_conditions=suggestion.conditions,
            any_conditions=[],
            actions={
                "debit_account_code": suggestion.debit,
                "credit_account_code": suggestion.credit,
                "accounting_history": suggestion.history,
                "require_review": True,
            },
        )
        _record_suggestion(account, rule, suggestion)
        created.append(rule)
    valid_names = {_rule_name(suggestion) for suggestion in result["suggestions"]}
    retired = 0
    from apps.hub.direct_use import routine_owns

    for rule, _evidence in ledger_rules(account):
        # D-393: rules the direct-use routine activated are retired like drafts.
        if rule.name in valid_names or not routine_owns(rule):
            continue
        rule.state = ReconciliationRule.State.DISABLED
        rule.save(update_fields=["state", "updated_at"])
        record_event(
            action="hub.reconciliation.rule.state_changed",
            actor=None,
            organization=account.organization,
            target=rule,
            metadata={"state": "disabled", "reason": "sem_evidencia_atual", "decision": "D-392"},
        )
        from apps.hub.direct_use import withdraw_rule_entries

        withdraw_rule_entries(rule)  # D-396
        retired += 1
    return {**result, "created": len(created), "existing": existing, "retired": retired}


def _record_suggestion(
    account: FinancialAccount, rule: ReconciliationRule, suggestion: Suggestion
) -> None:
    # D-483: com um só exemplo, aceita porque os arquivos do mês deram a mesma conta.
    source = "razao_e_arquivos" if suggestion.confirmed_by_files else "razao_confirmado"
    record_event(
        action=SUGGESTED_ACTION,
        actor=None,
        organization=account.organization,
        target=rule,
        metadata={
            "decision": "D-391",
            "financial_account_id": str(account.pk),
            "level": suggestion.level,
            "label": suggestion.label,
            "direction": suggestion.direction,
            "support": suggestion.support,
            "months": suggestion.months,
            "movement_ids": [str(e.movement.pk) for e in suggestion.examples][:200],
            "in_sample_false_positives": 0,
            "source": source,
            **({"confirmed_by_files": True} if suggestion.confirmed_by_files else {}),
        },
    )


def _revive(rule: ReconciliationRule, account: FinancialAccount) -> bool:
    """D-486 item 2: a rule the routine retired (D-392) returns to draft when its suggestion is
    valid again; one a person discarded or disabled never comes back by itself."""
    if rule.state != ReconciliationRule.State.DISABLED:
        return False
    last = (
        AuditEvent.objects.filter(
            organization_id=rule.organization_id,
            action="hub.reconciliation.rule.state_changed",
            target_type="hub.reconciliationrule",
            target_id=str(rule.pk),
        )
        .order_by("-occurred_at")
        .first()
    )
    if last is None or last.actor_id is not None:
        return False
    if (last.metadata or {}).get("reason") != "sem_evidencia_atual":
        return False
    rule.state = ReconciliationRule.State.DRAFT
    rule.save(update_fields=["state", "updated_at"])
    record_event(
        action="hub.reconciliation.rule.state_changed",
        actor=None,
        organization=account.organization,
        target=rule,
        metadata={"state": "draft", "reason": "evidencia_de_volta", "decision": "D-486"},
    )
    return True


def refresh_now(account_id: Any) -> None:
    """D-392 suggestions, then the direct-use routine (D-393/D-395); never raises."""
    try:
        account = FinancialAccount.objects.select_related("company", "organization").get(
            pk=account_id, active=True
        )
        create_drafts(account)
    except Exception:
        # D-397: a failure here no longer skips the direct-use routine.
        logger.exception("DE-PARA pelo Razão não atualizado para a conta %s", account_id)
    from apps.hub.direct_use import run_for_account_safely

    run_for_account_safely(account_id)  # D-393; no-op outside direct-use offices
    from apps.hub.month_autofile import refresh_for_account

    refresh_for_account(account_id)  # D-512: the month file follows the new Razão and rules


def refresh_ledger_suggestions(account_id: Any) -> None:
    """D-392: after confirmations commit, refresh in the worker (D-397: never in the request)."""

    def run() -> None:
        try:
            from apps.hub.tasks import refresh_account_automation

            refresh_account_automation.delay(str(account_id))
        except Exception:
            logger.exception("Rotina da conta %s não agendada; executando agora", account_id)
            refresh_now(account_id)

    if account_id:
        transaction.on_commit(run)


def suggestion_evidence(rule: ReconciliationRule) -> dict[str, Any] | None:
    event = (
        AuditEvent.objects.filter(
            organization_id=rule.organization_id,
            action=SUGGESTED_ACTION,
            target_type="hub.reconciliationrule",
            target_id=str(rule.pk),
        )
        .order_by("-occurred_at")
        .first()
    )
    return event.metadata if event else None


def evaluate(account: FinancialAccount, *, month: str) -> dict[str, Any]:
    """Out-of-sample check: Razão-booked contra accounts of ``month`` vs current DE-PARA rules."""
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise ValueError("Informe a competência no formato AAAA-MM.")
    rules = list(
        ReconciliationRule.objects.filter(
            organization_id=account.organization_id,
            company_id=account.company_id,
            name__startswith=RULE_PREFIX,
            state__in=[ReconciliationRule.State.DRAFT, ReconciliationRule.State.ACTIVE],
        )
    )
    learned_from = {
        str(rule.pk): set((suggestion_evidence(rule) or {}).get("months", [])) for rule in rules
    }
    examples, _others = ledger_examples(account)
    correct = wrong = uncovered = conflicts = 0
    for example in (e for e in examples if e.month == month):
        hits = {
            (rule.actions.get("debit_account_code"), rule.actions.get("credit_account_code"))
            for rule in rules
            if month not in learned_from[str(rule.pk)]
            and _matches(rule.all_conditions, example.movement)
        }
        if not hits:
            uncovered += 1
        elif len(hits) > 1:
            conflicts += 1
        elif next(iter(hits)) == example.action:
            correct += 1
        else:
            wrong += 1
    predicted = correct + wrong
    return {
        "decision": "D-391",
        "month": month,
        "rules_evaluated": len(rules),
        "booked_movements": correct + wrong + uncovered + conflicts,
        "correct": correct,
        "wrong": wrong,
        "conflicts": conflicts,
        "uncovered": uncovered,
        "precision_percent": round(100 * correct / predicted, 4) if predicted else None,
        "note": "Regras aprendidas na própria competência avaliada são ignoradas.",
    }


def ledger_rules(account: FinancialAccount) -> list[tuple[ReconciliationRule, dict[str, Any]]]:
    """Razão-derived rules of this bank account with their recorded evidence."""
    rows = []
    for rule in ReconciliationRule.objects.filter(
        organization_id=account.organization_id,
        company_id=account.company_id,
        name__startswith=RULE_PREFIX,
    ):
        evidence = suggestion_evidence(rule)
        if evidence and evidence.get("financial_account_id") == str(account.pk):
            rows.append((rule, evidence))
    rows.sort(key=lambda item: (-int(item[1].get("support", 0)), item[0].name))
    return rows


@transaction.atomic
def discard_suggestion(*, rule: ReconciliationRule, actor: Any, request: Any = None) -> None:
    """A draft the reviewer rejects becomes disabled; it can still be activated later."""
    from apps.hub.title_persistence import authorize_title_account

    ClientCompany.objects.select_for_update().get(
        pk=rule.company_id, organization_id=rule.organization_id
    )
    current = ReconciliationRule.objects.select_for_update().get(pk=rule.pk)
    evidence = suggestion_evidence(current) or {}
    account = FinancialAccount.objects.select_related("company").get(
        pk=str(evidence.get("financial_account_id") or ""),
        organization_id=current.organization_id,
    )
    authorize_title_account(account, actor)
    if current.state != ReconciliationRule.State.DRAFT:
        raise ValueError("A sugestão mudou. Reabra a lista antes de continuar.")
    current.state = ReconciliationRule.State.DISABLED
    current.save(update_fields=["state", "updated_at"])
    record_event(
        action="hub.reconciliation.rule.state_changed",
        actor=actor,
        organization=account.organization,
        target=current,
        request=request,
        metadata={"state": "disabled", "reason": "sugestao_descartada", "decision": "D-391"},
    )

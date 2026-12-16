"""D-516, D-522: “Para você decidir” resolvido na própria tabela, com as contas já sugeridas.

A lista guardada pela leitura não muda. O que a pessoa decide fica em `missing["decisions"]`, por
cima dela: `launch` tem um lançamento aprovado do mês (`purpose="month_close"`), que o arquivo do
Domínio leva como os outros; `skip` só tira a linha da lista. Nada é escrito no Domínio."""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from datetime import date
from typing import Any
from uuid import uuid4

from django.db import transaction
from django.utils import timezone

from apps.audit.services import record_event
from apps.hub.models import (
    ClientCompany,
    IndependentLedgerRecord,
    JournalEntry,
    JournalLine,
    MonthSourcesSummary,
    NormalizedMovement,
    ReconciliationSourceFile,
)

DECISION = "D-516"
LAUNCH, SKIP, GAP = "launch", "skip", "gap"
YIELD = "yield"  # D-522: um movimento do rendimento que o Domínio já tem em parte
TAX_NAMES = {
    "IRRF": re.compile(r"\bIRR?F?\b|\bIMPOSTO (?:DE|SOBRE A) RENDA\b"),
    "IOF": re.compile(r"\bIOF\b|\bOPERACOES FINANCEIRAS\b"),
}
FROM_LEDGER = "Conta usada no Domínio neste mês"
FROM_RULE = "Conta da regra DE-PARA"
FROM_FILES = "Conta pelos documentos do mês"
FROM_AI = "Conta sugerida pela IA"
FROM_LEARNING = "Conta sugerida pelo DE-PARA"
LAUNCHED_ACTION = "hub.reconciliation.left_out_launched"
SKIPPED_ACTION = "hub.reconciliation.left_out_skipped"
UNDONE_ACTION = "hub.reconciliation.left_out_undone"
SETTLEMENT_ROW = ("Baixa ", "Juros/multa recebidos — ")
UNEXPLAINED = "os documentos do mês não dizem a conta; informe a que falta"
SUGGESTED = re.compile(r"(banco|baixa): (\d+) [^;]*?(?=;|$)")


class LeftOutError(ValueError):
    """A linha não foi resolvida; a mensagem é para a contadora."""


def row_keys(rows: list[dict[str, Any]]) -> list[str]:
    """Identidade de cada linha da lista, igual de uma leitura para a outra."""
    seen: Counter[tuple[str, str, str]] = Counter()
    keys = []
    for row in rows:
        identity = (str(row.get("date")), str(row.get("history")), str(row.get("amount")))
        seen[identity] += 1
        text = "|".join((*identity, str(seen[identity])))
        keys.append(hashlib.sha256(text.encode()).hexdigest()[:16])
    return keys


def is_settlement(row: dict[str, Any]) -> bool:
    return bool(row.get("side")) or str(row.get("history") or "").startswith(SETTLEMENT_ROW)


def _states(decisions: list[dict[str, Any]]) -> dict[str, str]:
    ids = [item["entry"] for item in decisions if item.get("entry")]
    return {
        str(pk): state
        for pk, state in JournalEntry.objects.filter(pk__in=ids)
        .exclude(state=JournalEntry.State.INVALID)
        .values_list("pk", "state")
    }


def active_decisions(missing: dict[str, Any] | None) -> list[dict[str, Any]]:
    """As decisões que valem: a de um lançamento retirado depois deixa de valer."""
    decisions = list((missing or {}).get("decisions") or [])
    states = _states(decisions)
    return [
        {**item, "state": states.get(item.get("entry") or "", "")}
        for item in decisions
        if not item.get("entry") or item["entry"] in states
    ]


def _parts(
    row: dict[str, Any], summary: dict[str, Any]
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Os movimentos do resumo (e a parte deles) de onde saiu a baixa da linha."""
    history = str(row.get("history") or "")
    origin = history.rsplit(" — ", 1)[-1].strip()
    document = re.search(r"Baixa (?:NF|CT-e|Doc\.) (\S+)", history)
    return [
        (movement, part)
        for movement in summary.get("movements") or []
        for part in movement.get("parts") or []
        if str(part.get("source") or "").strip() == origin
        and (document is None or document[1] in str(part.get("label") or "").split())
    ]


def _elsewhere(source: ReconciliationSourceFile, rows: dict[str, dict[str, Any]]) -> set[str]:
    """Baixas que são de outra conta do mês: a leitura de cada extrato traz as mesmas (D-506).

    Cada uma aparece só na conta que pagou ou recebeu, e nunca depois de resolvida em outra."""
    from apps.hub.month_rules import BANK

    if not rows:
        return set()
    current = MonthSourcesSummary.objects.filter(source_file=source).first()
    if current is None:
        return set()

    def owned(key: str, data: dict[str, Any]) -> bool:
        return any(movement.get("account") == BANK for movement, _part in _parts(rows[key], data))

    hidden: set[str] = set()
    mine = {key for key in rows if owned(key, current.summary or {})}
    others = MonthSourcesSummary.objects.filter(
        organization_id=source.organization_id, company_id=current.company_id, month=current.month
    ).exclude(pk=current.pk)
    for other in others.order_by("created_at", "pk"):
        data = other.summary or {}
        missing = data.get("missing") or {}
        listed = set(row_keys(list(missing.get("left_out") or []))) & set(rows)
        hidden |= {key for item in active_decisions(missing) for key in item["keys"]} & set(rows)
        first = (other.created_at, str(other.pk)) < (current.created_at, str(current.pk))
        hidden |= {
            key for key in listed - mine if owned(key, data) or (first and key not in hidden)
        }
    return hidden


def open_rows(source: ReconciliationSourceFile, missing: dict[str, Any]) -> dict[str, Any]:
    """A lista com a chave de cada linha, sem as que a pessoa já resolveu nem as de outra conta."""
    rows = list(missing.get("left_out") or [])
    decisions = active_decisions(missing)
    decided = {key for item in decisions for key in item["keys"]}
    decided |= _elsewhere(
        source,
        {
            key: row
            for row, key in zip(rows, row_keys(rows), strict=True)
            if is_settlement(row) and key not in decided
        },
    )
    kept = [
        {**row, "key": key}
        for row, key in zip(rows, row_keys(rows), strict=True)
        if key not in decided
    ]
    return {**missing, "left_out": kept, "decided": decisions}


def decided_movements(company_id: Any, month: date) -> set[str]:
    """Movimentos do mês resolvidos pela pessoa, em qualquer conta da empresa."""
    return {
        str(pk)
        for summary in MonthSourcesSummary.objects.filter(company_id=company_id, month=month)
        for item in active_decisions((summary.summary or {}).get("missing"))
        for pk in item.get("movements") or []
    }


def _own_code(source: ReconciliationSourceFile) -> str:
    return str(getattr(source.financial_account, "ledger_code", "") or "").strip()


def _planned_accounts(row: dict[str, Any], summary: dict[str, Any]) -> tuple[str, str]:
    """Débito e crédito da baixa que a leitura já tinha achado."""
    if row.get("debit") and row.get("credit"):
        return str(row["debit"]), str(row["credit"])
    if not str(row["history"]).startswith("Baixa "):
        return "", ""
    found: set[tuple[str, str]] = set()
    for movement, part in _parts(row, summary):
        accounts = dict(SUGGESTED.findall(str(part.get("suggestion") or "")))
        bank, title = accounts.get("banco", ""), accounts.get("baixa", "")
        if " + " in str(part.get("suggestion") or ""):
            return "", ""  # mais de uma conta possível: a pessoa escolhe
        outflow = str(movement.get("amount") or "").strip().startswith("-")
        found.add((title, bank) if outflow else (bank, title))
    return found.pop() if len(found) == 1 else ("", "")


def _booked_income(source: ReconciliationSourceFile, month: date) -> tuple[str, dict[str, str]]:
    """As contas que o Razão do mês usou no rendimento: a de receita e a de cada imposto (D-522).

    A receita é a maior contrapartida a crédito. O imposto sai do nome da conta a débito; sem nome
    que o diga, vale a única (ou a maior) conta que não é do outro imposto."""
    from apps.hub.account_discovery_suggest import plain
    from apps.hub.month_yields import is_yield
    from apps.hub.postable_accounts import account_names

    own = _own_code(source)
    records = IndependentLedgerRecord.objects.filter(
        organization_id=source.organization_id,
        financial_account=source.financial_account,
        accounting_entry__occurred_on__year=month.year,
        accounting_entry__occurred_on__month=month.month,
    ).select_related("entry")
    entries = {item.entry_id for item in records if is_yield(item.entry.history)}
    totals: dict[str, Counter[str]] = {"credit": Counter(), "debit": Counter()}
    for line in JournalLine.objects.filter(entry_id__in=entries).exclude(account_code=own):
        totals[str(line.side)][line.account_code] += line.amount_cents
    income = totals["credit"].most_common(1)
    debits = [code for code, _cents in totals["debit"].most_common()]
    names = {code: plain(name) for code, name in account_names(source.company, debits).items()}
    taxes: dict[str, str] = {}
    for tax, pattern in TAX_NAMES.items():
        named = [code for code in debits if pattern.search(names.get(code, ""))]
        others = [item for key, item in TAX_NAMES.items() if key != tax]
        free = [c for c in debits if not any(item.search(names.get(c, "")) for item in others)]
        if named or free:
            taxes[tax] = (named or free)[0]
    return (income[0][0] if income else ""), taxes


def _tax_of(history: Any) -> str:
    from apps.hub.account_discovery_suggest import plain

    text = plain(history)
    return next((tax for tax in reversed(TAX_NAMES) if TAX_NAMES[tax].search(text)), "")


def _rule_contra(found: Any, own: str, side: str) -> str:
    """A outra conta da regra, se ela lança a conta do banco do mesmo lado do movimento."""
    if found is None:
        return ""
    debit, credit = (str(found[1][f"{key}_account_code"]) for key in ("debit", "credit"))
    if side == "debit":
        return credit if debit == own else ""
    return debit if credit == own else ""


def _suggest(source: ReconciliationSourceFile, rows: list[dict[str, Any]]) -> None:
    """D-522 item 2: a outra conta de cada movimento, com a origem, na ordem da decisão."""
    from apps.hub.depara_ai_auto import RULE_PREFIX, contradicted
    from apps.hub.month_files_depara import stored_file_contras
    from apps.hub.month_rules import _active_rules, _draft_rules, _single_action
    from apps.hub.postable_accounts import invalid_account_codes

    account = source.financial_account
    rows = [row for row in rows if row["can_launch"] and row["movements"]]
    if account is None or not rows:
        return
    own = _own_code(source)
    movements = {
        str(item.pk): item
        for item in NormalizedMovement.objects.filter(
            organization_id=source.organization_id, pk__in=[row["movements"][0] for row in rows]
        ).select_related("financial_account")
    }
    active, drafts = _active_rules(source), _draft_rules(source)
    files = stored_file_contras(account)
    found: dict[str, list[tuple[str, str, Any]]] = {}
    for row in rows:
        movement = movements.get(row["movements"][0])
        if movement is None:
            continue
        options = [(row.pop("booked", ""), FROM_LEDGER, None)]
        rule = _single_action(movement, active)
        options.append((_rule_contra(rule, own, row["fixed"]), FROM_RULE, None))
        options.append((files.get(str(movement.pk), ""), FROM_FILES, None))
        draft = _single_action(movement, drafts)
        ai = draft is not None and draft[0].name.startswith(RULE_PREFIX)
        options.append(
            (
                _rule_contra(draft, own, row["fixed"]),
                FROM_AI if ai else FROM_LEARNING,
                draft[0] if draft is not None else None,
            )
        )
        found[row["key"]] = [item for item in options if item[0] and item[0] != own]
    used = {item[2].pk: item[2] for items in found.values() for item in items if item[2]}
    refused = contradicted(account, list(used.values())) if used else set()
    codes = {item[0] for items in found.values() for item in items}
    wrong = invalid_account_codes(source.company, codes)
    offered: set[Any] = set()
    for row in rows:
        for code, why, rule in found.get(row["key"], ()):
            if code in wrong or (rule is not None and rule.pk in refused):
                continue
            row["credit" if row["fixed"] == "debit" else "debit"] = code
            row["why"], row["reason"] = why, ""
            # D-515: o rendimento que o Razão já tem em parte não vira regra.
            if rule is not None and row["kind"] != YIELD and rule.pk not in offered:
                offered.add(rule.pk)
                row["rule_id"] = str(rule.pk)
            break


def _gap_text(gap: dict[str, Any], cents: int, count: int) -> dict[str, Any]:
    """D-518: a conta dos dois lados, para a pessoa entender a linha sem abrir o extrato."""
    booked = gap["booked"]
    days = list(dict.fromkeys(booked))
    entries = f"{len(booked)} lançamento{'s' if len(booked) != 1 else ''}"
    when = f"de {days[0]}" if len(days) == 1 else f"de {days[0]} a {days[-1]}"
    return {
        "title": f"O rendimento da aplicação em {gap['month']} não é igual no extrato e no Domínio",
        "lines": [
            {
                "label": "Extrato",
                "amount": gap["statement"],
                "detail": f"R$ {gap['gross']} de rendimentos menos R$ {gap['discount']} de "
                f"descontos (IRRF e IOF), em {count} movimento{'s' if count != 1 else ''}",
            },
            {"label": "Domínio", "amount": gap["ledger"], "detail": f"{entries}, {when}"},
            {
                "label": "Diferença",
                "amount": gap["difference"].lstrip("-"),
                "detail": f"a {'mais' if cents > 0 else 'menos'} no extrato",
            },
        ],
    }


def _gap_month(rows: list[dict[str, Any]]) -> date:
    return date.fromisoformat(str(rows[0]["date"])).replace(day=1)


def _gap_row(
    source: ReconciliationSourceFile,
    rows: list[dict[str, Any]],
    income: str,
    decisions: list[dict[str, Any]],
) -> dict[str, Any]:
    """O rendimento do mês: a conta dos dois lados e a opção de resolver tudo de uma vez."""
    from apps.hub.month_rules import _cents, _money

    gap, month = rows[0]["gap"], _gap_month(rows)
    cents = _cents(gap["difference"]) or 0
    own = _own_code(source)
    started = any(
        item["row"] == YIELD and str(item["date"])[:7] == f"{month:%Y-%m}" for item in decisions
    )
    return {
        "key": f"{GAP}-{month:%Y-%m}",
        "kind": GAP,
        "keys": [row["key"] for row in rows],
        "movements": [row["movement"] for row in rows],
        "count": len(rows),
        "date": max(str(row["date"]) for row in rows),
        "history": f"Diferença de rendimentos de {gap['month']}",
        "amount": _money(abs(cents)),
        "cents": cents,
        "reason": "",
        "gap": _gap_text(gap, cents, gap["count"]),
        "booked_on": gap["booked"][-1],
        "booked_total": gap["ledger"],
        "debit": own if cents > 0 else income,
        "credit": income if cents > 0 else own,
        "fixed": "debit" if cents > 0 else "credit",
        "can_launch": bool(own),
        "open": not started,  # D-522 item 4: com um movimento resolvido, a diferença não vale mais
    }


def gap_rows(
    source: ReconciliationSourceFile, missing: dict[str, Any], *, suggest: bool = True
) -> list[dict[str, Any]]:
    """D-522 item 3: um rendimento do mês por item, com a diferença e o que ela abrange."""
    gaps: dict[str, list[dict[str, Any]]] = {}
    for row in missing.get("left_out") or []:
        if row.get("gap"):
            gaps.setdefault(row["gap"]["month"], []).append(row)
    decisions = list(missing.get("decided") or [])
    return [
        _gap_row(
            source,
            rows,
            _booked_income(source, _gap_month(rows))[0] if suggest else "",
            decisions,
        )
        for rows in gaps.values()
    ]


def left_groups(
    source: ReconciliationSourceFile,
    summary: dict[str, Any],
    missing: dict[str, Any],
    *,
    suggest: bool = True,
) -> list[dict[str, Any]]:
    """As linhas abertas como a tela mostra, uma por lançamento, com as contas sugeridas.

    O rendimento do mês que o Domínio já tem em parte leva `group`, a chave de `gap_rows`."""
    from apps.hub.month_missing import FLAGGED_REASON
    from apps.hub.month_rules import _cents

    own = _own_code(source)
    booked: dict[date, tuple[str, dict[str, str]]] = {}
    result: list[dict[str, Any]] = []
    for row in missing.get("left_out") or []:
        item = {
            **row,
            "keys": [row["key"]],
            "count": 1,
            "cents": abs(_cents(row["amount"]) or 0),
            "movements": [row["movement"]] if row.get("movement") else [],
            "debit": "",
            "credit": "",
            "fixed": "",
            "why": "",
            "kind": YIELD if row.get("gap") else "bank",
            "reason": UNEXPLAINED if row.get("reason") == FLAGGED_REASON else row["reason"],
            "can_launch": bool(row.get("movement") and own),
        }
        if is_settlement(row):
            debit, credit = _planned_accounts(row, summary)
            item.update(kind="settlement", debit=debit, credit=credit, can_launch=True)
        elif item["can_launch"]:
            side = "debit" if row["direction"] == "inflow" else "credit"
            item.update({side: own, "fixed": side})
        if item["kind"] == YIELD:
            month = _gap_month([row])
            item["group"] = f"{GAP}-{month:%Y-%m}"
            if suggest and month not in booked:
                booked[month] = _booked_income(source, month)
            if suggest:
                income, taxes = booked[month]
                tax = _tax_of(row["history"])
                if tax or row["direction"] == "inflow":
                    item["booked"] = taxes.get(tax, "") if tax else income
        result.append(item)
    if suggest:
        _suggest(source, [item for item in result if item["kind"] != "settlement"])
    # No mesmo dia, o rendimento vem antes do imposto dele.
    return sorted(
        result,
        key=lambda item: (
            str(item["date"]),
            item["kind"] == YIELD and item["fixed"] == "credit",
            str(item["history"]),
        ),
    )


def _locked(
    source: ReconciliationSourceFile,
) -> tuple[MonthSourcesSummary, dict[str, Any]]:
    from apps.hub.month_autofile import _lock

    company = ClientCompany.objects.select_related("organization").get(pk=source.company_id)
    _lock(company)
    summary = MonthSourcesSummary.objects.select_for_update().filter(source_file=source).first()
    missing = dict((summary.summary or {}).get("missing") or {}) if summary else {}
    if summary is None or not missing or missing.get("error"):
        raise LeftOutError("Leia os documentos do mês antes de resolver esta lista.")
    return summary, missing


def _save(summary: MonthSourcesSummary, missing: dict[str, Any]) -> None:
    summary.summary = {**(summary.summary or {}), "missing": missing}
    summary.save(update_fields=["summary", "updated_at"])


def _code(value: Any, company: ClientCompany) -> str:
    """Aceita o código, “código nome” (como a lista mostra) ou só o nome, se for de uma conta só."""
    from apps.hub.postable_accounts import invalid_account_codes

    text = " ".join(str(value or "").split())
    code = text.split(" ", 1)[0]
    if not text or not invalid_account_codes(company, [code]):
        return code
    named = [item for item, name in account_options(company) if name.casefold() == text.casefold()]
    return named[0] if len(named) == 1 else code


def _launch(
    source: ReconciliationSourceFile,
    row: dict[str, Any],
    debit: str,
    credit: str,
    actor: Any,
    index: Any,
) -> JournalEntry:
    from apps.hub.month_missing import PURPOSE, _still_missing
    from apps.hub.postable_accounts import invalid_account_codes
    from apps.hub.reconciliation_service import ReconciliationError, approve_journal_entry

    name = str(row["history"])[:80]
    if not row["can_launch"]:
        raise LeftOutError(
            f"{name}: a CICA não achou o movimento do extrato desta linha; lance pela conta dele."
        )
    debit = row["debit"] if row["fixed"] == "debit" else _code(debit, source.company)
    credit = row["credit"] if row["fixed"] == "credit" else _code(credit, source.company)
    if not debit or not credit:
        raise LeftOutError(f"{name}: informe a conta de débito e a de crédito.")
    if debit == credit:
        raise LeftOutError(f"{name}: débito e crédito não podem ser a mesma conta.")
    if wrong := invalid_account_codes(source.company, [debit, credit]):
        raise LeftOutError(
            f"{name}: conta {', '.join(sorted(wrong))} não existe no plano ou não aceita "
            "lançamento."
        )
    movement = None
    if row["kind"] in {"bank", YIELD}:
        if not _still_missing(row["movements"][0], source, index, income=row["kind"] == YIELD):
            raise LeftOutError(
                f"{name}: o Razão já tem um lançamento igual ou a CICA já lançou este movimento. "
                "Se ele já está no Domínio, use “Não lançar”."
            )
        movement = NormalizedMovement.objects.get(pk=row["movements"][0])
    entry = JournalEntry.objects.create(
        organization=source.organization,
        company=source.company,
        movement=movement,
        source_movement_revision=movement.revision if movement is not None else None,
        occurred_on=date.fromisoformat(str(row["date"])),
        history=str(row["history"])[:1000],
        purpose=PURPOSE,
    )
    JournalLine.objects.bulk_create(
        JournalLine(
            organization=source.organization,
            entry=entry,
            account_code=code,
            side=side,
            amount_cents=abs(int(row["cents"])),
        )
        for code, side in ((debit, JournalLine.Side.DEBIT), (credit, JournalLine.Side.CREDIT))
    )
    try:
        return approve_journal_entry(entry=entry, actor=actor)
    except ReconciliationError as exc:
        raise LeftOutError(f"{name}: {exc}") from exc


@transaction.atomic
def decide(
    *,
    source: ReconciliationSourceFile,
    choices: dict[str, tuple[str, str]],
    kind: str,
    actor: Any,
    request: Any = None,
) -> int:
    """Resolve as linhas escolhidas, tudo ou nada. `choices`: chave → (débito, crédito)."""
    from apps.hub.double_booking import ledger_index
    from apps.hub.month_missing import without_booked

    summary, missing = _locked(source)
    view = without_booked(source, missing) or {}
    rows = {
        row["key"]: row
        for row in [
            *left_groups(source, summary.summary or {}, view, suggest=False),
            *(row for row in gap_rows(source, view, suggest=False) if row["open"]),
        ]
    }
    chosen = [key for item in choices if item in rows for key in rows[item]["keys"]]
    if not choices or set(choices) - set(rows) or len(chosen) != len(set(chosen)):
        raise LeftOutError("Esta lista mudou. Confira de novo e repita.")
    name = getattr(actor, "get_full_name", lambda: "")() or getattr(actor, "email", "")
    decisions = [
        {key: value for key, value in item.items() if key != "state"}
        for item in active_decisions(missing)
    ]
    # Uma leitura do Razão para todas as linhas: lançar aqui não muda o Razão.
    index = ledger_index(source.financial_account) if source.financial_account else None
    for key, (debit, credit) in choices.items():
        row = rows[key]
        item = {
            "id": uuid4().hex[:12],
            "kind": kind,
            "row": row["kind"],
            "keys": row["keys"],
            "movements": row["movements"],
            "date": str(row["date"]),
            "history": row["history"],
            "amount": row["amount"],
            "cents": row["cents"],
            "entry": "",
            "by": name,
            "at": timezone.now().isoformat(),
        }
        if kind == LAUNCH:
            entry = _launch(source, row, debit, credit, actor, index)
            item["entry"] = str(entry.pk)
        decisions.append(item)
        record_event(
            action=LAUNCHED_ACTION if kind == LAUNCH else SKIPPED_ACTION,
            actor=actor,
            organization=source.organization,
            target=summary,
            request=request,
            metadata={
                "decision": DECISION,
                "month": summary.month.isoformat(),
                "rows": len(row["keys"]),
                "row_kind": row["kind"],
            },
        )
    _save(summary, {**missing, "decisions": decisions})
    return len(choices)


@transaction.atomic
def undo(
    *, source: ReconciliationSourceFile, decision_id: str, actor: Any, request: Any = None
) -> None:
    """Devolve a linha à lista. O lançamento sai do arquivo que ninguém baixou."""
    from apps.hub.export_discard import discard_export
    from apps.hub.month_autofile import _replaceable

    summary, missing = _locked(source)
    decisions = list(missing.get("decisions") or [])
    item = next((item for item in decisions if item["id"] == decision_id), None)
    if item is None:
        raise LeftOutError("Esta decisão já foi desfeita.")
    if item.get("entry"):
        entry = JournalEntry.objects.select_for_update().get(
            pk=item["entry"], organization_id=source.organization_id
        )
        if entry.state == JournalEntry.State.EXPORTED:
            for export in _replaceable(source.company, summary.month):
                discard_export(export=export, actor=actor, request=request)
            entry.refresh_from_db()
        if entry.state == JournalEntry.State.EXPORTED:
            raise LeftOutError(
                "Este lançamento está num arquivo já baixado. Se ele não foi importado no Domínio, "
                "descarte o arquivo antes de desfazer."
            )
        _invalidate(entry)
    _save(summary, {**missing, "decisions": [row for row in decisions if row["id"] != item["id"]]})
    record_event(
        action=UNDONE_ACTION,
        actor=actor,
        organization=source.organization,
        target=summary,
        request=request,
        metadata={"decision": DECISION, "month": summary.month.isoformat(), "kind": item["kind"]},
    )


def _invalidate(entry: JournalEntry) -> None:
    JournalEntry.objects.filter(pk=entry.pk, state=JournalEntry.State.APPROVED).update(
        state=JournalEntry.State.INVALID
    )


def in_open_file(missing: dict[str, Any]) -> bool:
    return any(item["state"] == JournalEntry.State.EXPORTED for item in active_decisions(missing))


def _gap_changed(source: ReconciliationSourceFile, item: dict[str, Any]) -> bool:
    from apps.hub.double_booking import ledger_index

    yields = ledger_index(source.financial_account).yields if source.financial_account else {}
    found = next((yields[m.pk] for m in _movements(source, item) if m.pk in yields), None)
    return found is None or found.difference != item["cents"]


def _booked_now(source: ReconciliationSourceFile, item: dict[str, Any], matcher: Any) -> bool:
    """D-522: o Razão passou a ter o rendimento lançado aqui (o próprio, ou o total do mês)."""
    return any(matcher.covers(movement) for movement in _movements(source, item))


def _movements(source: ReconciliationSourceFile, item: dict[str, Any]) -> list[NormalizedMovement]:
    return list(
        NormalizedMovement.objects.filter(
            organization_id=source.organization_id, pk__in=item.get("movements") or []
        )
    )


def settle(source: ReconciliationSourceFile, actor: Any) -> None:
    """Item 5: antes de gerar o arquivo, as decisões contra a leitura e o Razão de agora.

    A linha que a leitura nova passou a lançar fica com a decisão da pessoa. A que saiu da leitura
    porque o Domínio já a tem perde o lançamento ainda sem arquivo."""
    from apps.hub.double_booking import LedgerMatcher
    from apps.hub.month_rules import _cents

    matcher = LedgerMatcher()
    summary = MonthSourcesSummary.objects.select_for_update().filter(source_file=source).first()
    missing = dict((summary.summary or {}).get("missing") or {}) if summary else {}
    decisions = active_decisions(missing)
    if summary is None or missing.get("error") or not missing.get("decisions"):
        return
    current = set(row_keys(list(missing.get("left_out") or [])))
    entries = list(missing.get("entries") or [])
    kept = []
    for item in decisions:
        approved = item["state"] == JournalEntry.State.APPROVED
        stale = not set(item["keys"]) <= current
        if item["row"] == GAP:
            stale = stale or (approved and _gap_changed(source, item))
        elif item["row"] == YIELD:
            stale = stale or (approved and _booked_now(source, item, matcher))
        same = next(
            (
                entry
                for entry in entries
                if stale
                and item["row"] != GAP
                and entry["date"] == item["date"]
                and entry["history"] == item["history"]
                and sum(int(cents) for _d, _c, cents in entry["lines"])
                == abs(_cents(item["amount"]) or 0)
            ),
            None,
        )
        if same is not None:
            entries.remove(same)
        elif stale and item["state"] != JournalEntry.State.EXPORTED:
            if approved:
                _invalidate(JournalEntry.objects.get(pk=item["entry"]))
            record_event(
                action=UNDONE_ACTION,
                actor=actor,
                organization=source.organization,
                target=summary,
                metadata={
                    "decision": DECISION,
                    "month": summary.month.isoformat(),
                    "kind": item["kind"],
                    "reason": "leitura_nova",
                },
            )
            continue
        kept.append({key: value for key, value in item.items() if key != "state"})
    from apps.hub.month_missing import _rows_total

    _save(
        summary,
        {**missing, "decisions": kept, "entries": entries, "total": _rows_total(entries)},
    )


def carry(source: ReconciliationSourceFile, month: date, missing: dict[str, Any]) -> None:
    """A leitura nova do mesmo mês guarda o que a pessoa já tinha resolvido."""
    previous = MonthSourcesSummary.objects.filter(source_file=source).first()
    if previous is None:
        return
    decisions = ((previous.summary or {}).get("missing") or {}).get("decisions")
    if decisions and previous.month == month:
        missing["decisions"] = decisions


def account_options(company: ClientCompany) -> list[tuple[str, str]]:
    """Contas do plano para escolher por código ou nome."""
    from apps.hub.models import LedgerAccount
    from apps.hub.multisource.suggested_accounts import chart_for_company

    options = dict(
        LedgerAccount.objects.filter(
            organization_id=company.organization_id,
            company=company,
            active=True,
            accepts_entries=True,
        ).values_list("code", "name")
    )
    chart = chart_for_company(company)
    for account in getattr(chart, "accounts", []):
        options.setdefault(str(account.code), account.name)
    return sorted(options.items(), key=lambda item: (item[1], item[0]))

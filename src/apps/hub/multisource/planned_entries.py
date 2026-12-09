"""Prévia dos lançamentos de baixa que o multifontes geraria — D-421, PC-33.

O lançamento do banco continua com o uso direto (D-393). Aqui ficam só as baixas que a CONTAD
fazia no Domínio: conta de passagem (COBRANÇA ou PAGAMENTO DE FORNECEDORES) contra a conta do
cliente ou do fornecedor, e os juros recebidos. É prévia: nada é gravado e não há arquivo `.txt`
(D-421 item 5).
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from apps.hub.multisource.common import money
from apps.hub.multisource.matching import AUTOMATIC, SimulationResult
from apps.hub.multisource.title_position import PAYABLE, RECEIVABLE, TitlePosition

READY = "pronto quando as contas forem confirmadas"
NO_ACCOUNT = "sem conta sugerida"
AMBIGUOUS = "mais de uma conta com o mesmo nome no plano — escolher"
ALREADY = "o Domínio já registra baixa deste título — não lançar"
WITHHELD = "retenção na nota — conta do tributo a definir"


@dataclass(frozen=True)
class PlannedEntry:
    occurred_on: date
    history: str
    debit: str
    credit: str
    amount_cents: int
    origin: str
    situation: str
    line_key: tuple[str, int] = ("", -1)  # (conta, índice) do movimento; D-443
    # D-476: (lado, documento, parte) da baixa de título emitido no mês (D-439); vazio nas demais.
    issued: tuple[str, str, str] = ()
    source: str = ""  # D-476: cobrança/pagamento de origem (juros acompanham a baixa do título)


def _accounts(suggestions: object, part: object, role: str) -> list[str]:
    if suggestions is None:
        return []
    for suggestion in suggestions.for_part(part):  # type: ignore[attr-defined]
        if suggestion.role == role and suggestion.accounts:
            return [str(a) for a in suggestion.accounts]
    return []


Key = tuple[str, str, str, date]


def _reference_balances(
    references: dict[str, TitlePosition | None],
) -> tuple[set[str], dict[Key, int]]:
    """Tipos com posição do Domínio do mês e o saldo de cada parcela nela.

    O relatório do Domínio não detalha título quitado (Q-59): parcela ausente da posição do mês, ou
    com saldo menor que o de abertura, já teve baixa no Domínio."""
    kinds: set[str] = set()
    balances: dict[Key, int] = {}
    for position in references.values():
        if position is None:
            continue
        kinds.add(position.kind)
        for item in position.installments:
            balances[(item.kind, item.party_code, item.document, item.due_on)] = item.balance_cents
    return kinds, balances


def plan_settlements(
    result: SimulationResult,
    suggestions: object = None,
    references: dict[str, TitlePosition | None] | None = None,
) -> list[PlannedEntry]:
    kinds, balances = _reference_balances(references or {})
    settled_sources: set[str] = set()
    entries: list[PlannedEntry] = []
    for line in result.lines:
        if line.status != AUTOMATIC:
            continue  # sinalizado ou só identificado nunca gera baixa (D-421 item 2)
        bank = line.bank
        origin = f"{bank.account} {bank.occurred_on:%d/%m/%Y} {money(bank.amount_cents)}"
        for part in line.parts:
            if part.kind not in ("receivable", "payable", "interest"):
                continue
            item = result.installments.get(part.installment_key) if part.installment_key else None
            if part.kind == "interest":
                history = f"Juros/multa recebidos — {part.source}"
            elif item is not None:
                history = (
                    f"Baixa NF {item.document} parc. {item.ordinal}/{item.count} — "
                    f"{item.party_name} — {part.source}"
                )
            elif part.issued_in_month:
                # D-439: título emitido no mês; a posição do Domínio não detalha título quitado
                # (Q-59), então não há como marcar “o Domínio já registra baixa”.
                history = f"Baixa {part.document} (emitido no mês) — {part.party} — {part.source}"
            else:
                continue
            passage = _accounts(suggestions, part, "banco")
            other = _accounts(suggestions, part, "baixa")
            debit, credit = (other, passage) if part.kind == PAYABLE else (passage, other)
            situation = READY if debit and credit else NO_ACCOUNT
            if len(debit) > 1 or len(credit) > 1:
                situation = AMBIGUOUS
            if item is not None and part.kind in (RECEIVABLE, PAYABLE) and item.kind in kinds:
                key = (item.kind, item.party_code, item.document, item.due_on)
                if balances.get(key, 0) < item.balance_cents:
                    situation = ALREADY
                    settled_sources.add(part.source)
            if part.kind == "interest" and part.source in settled_sources:
                situation = ALREADY  # juros acompanham a baixa do título da mesma cobrança
            entries.append(
                PlannedEntry(
                    bank.occurred_on,
                    history,
                    " | ".join(debit),
                    " | ".join(credit),
                    part.amount_cents,
                    origin,
                    situation,
                    (bank.account, bank.index),
                    (part.kind, part.document, part.party)
                    if item is None and part.issued_in_month
                    else (),
                    part.source,
                )
            )
            withheld, note = _withheld(part, item)
            if withheld:
                # D-440/D-445: o fornecedor fica com o bruto menos o IRRF da entrada da nota; o
                # PIS/COFINS/CSLL retido vai para a conta do tributo na baixa.
                assert item is not None
                tax = _accounts(suggestions, part, "retencao") if note else []
                tax_situation = READY if len(tax) == 1 and len(debit) == 1 else WITHHELD
                entries.append(
                    PlannedEntry(
                        bank.occurred_on,
                        f"Retenção na NF {item.document} parc. {item.ordinal}/{item.count} — "
                        f"{item.party_name} (bruto {money(item.gross_cents)}, líquido "
                        f"{money(item.amount_cents)}{note})",
                        " | ".join(debit),
                        " | ".join(tax),
                        withheld,
                        origin,
                        ALREADY if situation == ALREADY else tax_situation,
                        (bank.account, bank.index),
                    )
                )
    return entries


IRRF_RATE = Decimal("0.015")  # IRRF na entrada da nota (13 meses, D-445 item 5)
PCC_RATE = Decimal("0.0465")  # PIS/COFINS/CSLL na baixa


def _share(gross: int, rate: Decimal) -> int:
    return int((Decimal(gross) * rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _withheld(part: object, item: object) -> tuple[int, str]:
    """Retenção lançada nesta baixa e a nota da composição (D-440/D-445); (0, "") fora da regra.

    Só na parcela a pagar quitada inteira. Retido = IRRF 1,5% + PIS/COFINS/CSLL 4,65% do bruto:
    a baixa leva só os 4,65%; só 4,65%: leva tudo; só 1,5%: nada (já entrou com a nota). Outra
    composição: o valor retido inteiro, com a conta do tributo a definir."""
    if item is None or getattr(part, "kind", "") != PAYABLE:
        return 0, ""
    if item.paid_cents or part.amount_cents != item.balance_cents:  # type: ignore[attr-defined]
        return 0, ""  # parcial ou com pagamento anterior: fora da regra
    withheld = int(item.withheld_cents)  # type: ignore[attr-defined]
    if not withheld:
        return 0, ""
    gross = int(item.gross_cents)  # type: ignore[attr-defined]
    irrf, pcc = _share(gross, IRRF_RATE), _share(gross, PCC_RATE)
    if abs(withheld - irrf - pcc) <= 1:
        return withheld - irrf, f"; IRRF {money(irrf)} na entrada da nota"
    if abs(withheld - pcc) <= 1:
        return withheld, "; PIS/COFINS/CSLL"
    if abs(withheld - irrf) <= 1:
        return 0, ""
    return withheld, ""


def render_planned_csv(entries: list[PlannedEntry]) -> str:
    out = io.StringIO()
    writer = csv.writer(out, delimiter=";")
    writer.writerow(
        ["data", "historico", "debito", "credito", "valor", "movimento_do_banco", "situacao"]
    )
    for entry in entries:
        writer.writerow(
            [
                entry.occurred_on.strftime("%d/%m/%Y"),
                entry.history,
                entry.debit or "a definir",
                entry.credit or "a definir",
                money(entry.amount_cents),
                entry.origin,
                entry.situation,
            ]
        )
    return out.getvalue()


def planned_summary(entries: list[PlannedEntry]) -> list[str]:
    def total(rows: list[PlannedEntry]) -> str:
        return money(sum(e.amount_cents for e in rows))

    ready = [e for e in entries if e.situation == READY]
    already = [e for e in entries if e.situation == ALREADY]
    missing = [e for e in entries if e.situation == NO_ACCOUNT]
    ambiguous = [e for e in entries if e.situation == AMBIGUOUS]
    withheld = [e for e in entries if e.situation == WITHHELD]
    return [
        "",
        "## Lançamentos de baixa previstos (D-421, prévia)",
        "",
        "O lançamento do banco segue o uso direto; estes são só as baixas que a CONTAD fazia no "
        "Domínio. Nada foi lançado e não há arquivo para importar.",
        "",
        f"- Prontos quando as contas forem confirmadas: {len(ready)} · {total(ready)}",
        f"- O Domínio já registra a baixa (não lançar): {len(already)} · {total(already)}",
        f"- Sem conta sugerida: {len(missing)} · {total(missing)}",
        f"- Mais de uma conta com o mesmo nome (escolher): {len(ambiguous)} · {total(ambiguous)}",
        *(
            [
                f"- Retenções na nota, conta do tributo a definir (D-440): {len(withheld)} · "
                f"{total(withheld)}"
            ]
            if withheld
            else []
        ),
    ]

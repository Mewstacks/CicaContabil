"""Domínio sources read by the agent → simulation inputs (D-432, PC-33).

The imported statement becomes the bank lines; the title position snapshot becomes the same
`TitlePosition` the `.xls` reader returns. The open balance follows D-394: cash (type 1) already
includes interest (type 2) and penalty (type 3); discount (type 4) settles principal without cash;
withholdings (6 to 10) are already outside the net amount. Type 5 also settles principal (D-433:
with it the SURIA positions match the Domínio `.xls` reports title by title).
"""

from __future__ import annotations

import re
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from apps.hub.multisource.common import MultisourceError
from apps.hub.multisource.matching import BankLine
from apps.hub.multisource.title_position import (
    PAYABLE,
    RECEIVABLE,
    PositionInstallment,
    TitlePosition,
    _with_ordinals,
)

# CTEXTRATO_BANCARIO_LANCAMENTO_ITEM.TIPO: D soma ao saldo (entrada), C subtrai (saída).
DIRECTION_SIGN = {"D": 1, "C": -1}
SIDES = {RECEIVABLE: "receivable", PAYABLE: "payable"}


# Campos CHAR do SQL Anywhere chegam às vezes com NUL ou outros controles de preenchimento;
# eles não têm significado e quebram a planilha (openpyxl recusa) e a comparação de textos.
_CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def _text(value: str | None) -> str:
    return _CONTROL.sub(" ", value or "").strip()


def _cents(value: str | None) -> int:
    if value is None:
        return 0
    return int(Decimal(value) * 100)


def _day(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def bank_lines_from_statement(
    snapshot: dict[str, Any], *, account: int | None = None
) -> tuple[date, list[BankLine]]:
    """Itens do extrato importado no Domínio. Com mais de uma conta no mês, `account` (código
    contábil do banco) escolhe a conta (D-446); sem ele, a leitura é recusada."""
    queries = snapshot["queries"]
    headers = queries["statement_headers"]
    if account is not None:
        headers = [row for row in headers if int(row["account_code"]) == int(account)]
    if not headers:
        raise MultisourceError(
            "O Domínio não tem extrato importado desta empresa no mês"
            + (f" na conta {account}." if account is not None else ".")
        )
    accounts = {row["account_code"] for row in headers}
    if len(accounts) != 1:
        raise MultisourceError(
            "O Domínio tem extrato de mais de uma conta neste mês; "
            "informe a conta contábil do banco do extrato."
        )
    statements = {row["statement_id"] for row in headers}
    period = min(date.fromisoformat(row["competence"]) for row in headers)
    period = date(period.year, period.month, 1)
    items = sorted(
        (row for row in queries["statement_items"] if row["statement_id"] in statements),
        key=lambda row: (row["date"], row["statement_id"], row["item_id"]),
    )
    lines = []
    for index, row in enumerate(items, 1):
        sign = DIRECTION_SIGN.get(row["direction"])
        amount = _cents(row["amount"])
        if sign is None or amount <= 0:
            raise MultisourceError(
                "O extrato do Domínio tem um item fora do formato esperado; "
                "envie o extrato pelo arquivo."
            )
        lines.append(
            BankLine(
                index,
                date.fromisoformat(row["date"]),
                sign * amount,
                _text(row["description"]),
                _text(row["document"]),
            )
        )
    return period, lines


def position_from_snapshot(
    snapshot: dict[str, Any], kind: str, *, company_name: str, company_cnpj: str, cut: date
) -> TitlePosition:
    side = SIDES[kind]
    queries = snapshot["queries"]
    notes = {row["note_id"]: row for row in queries[f"{side}_notes"]}
    parties = {row["party_code"]: row for row in queries[f"{side}_parties"]}
    payments: dict[tuple[int, int], dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for row in queries[f"{side}_payments"]:
        payments[(row["note_id"], row["installment"])][row["payment_type"]] += _cents(row["amount"])
    items: list[PositionInstallment] = []
    warnings: list[str] = []
    missing_party = 0
    for row_number, row in enumerate(queries[f"{side}_installments"], 1):
        note = notes[row["note_id"]]
        net = _cents(row["net_amount"]) or _cents(row["gross_amount"])
        paid = payments[(row["note_id"], row["installment"])]
        cash, interest, penalty, discount, returned = paid[1], paid[2], paid[3], paid[4], paid[5]
        principal = cash - interest - penalty + discount + returned
        balance = net - principal
        if net <= 0 or balance <= 0:
            continue  # superset of the query: settled by discount, type 5 or interest split
        party = parties.get(note["party_code"])
        if party is None:
            missing_party += 1
        items.append(
            PositionInstallment(
                kind=kind,
                party_code=str(note["party_code"] or ""),
                party_name=_text((party or {}).get("name")),
                document=_text(note["number"]),
                ordinal=0,
                count=0,
                issued_on=_day(note["issued_on"]),
                moved_on=_day(note["posted_on"]),
                due_on=date.fromisoformat(row["due_date"]),
                amount_cents=net,
                paid_cents=cash,
                interest_cents=interest,
                penalty_cents=penalty,
                other_cents=0,
                discount_cents=discount,
                returned_cents=returned,
                balance_cents=balance,
                status="Parcial" if principal > 0 else "Aberta",
                row=row_number,
                gross_cents=_cents(row["gross_amount"]),  # D-440: retenção = bruto - líquido
            )
        )
    if missing_party:
        warnings.append(
            f"{missing_party} parcela(s) sem cadastro de cliente/fornecedor no Domínio."
        )
    items = _with_ordinals(items)
    return TitlePosition(
        kind=kind,
        company_name=company_name,
        company_cnpj=company_cnpj,
        emitted_on=cut - timedelta(days=1),
        installments=tuple(items),
        reported_amount_cents=sum(i.amount_cents for i in items),
        reported_paid_cents=sum(i.paid_cents for i in items),
        reported_balance_cents=sum(i.balance_cents for i in items),
        warnings=tuple(warnings),
    )


def issued_from_snapshot(snapshot: dict[str, Any], kind: str) -> list[PositionInstallment]:
    """D-500: parcelas das notas com saída/entrada no mês, todas em aberto (saldo = valor).

    O cruzamento do mês baixa as que a CICA identificar pagas; a ordem da parcela é a do
    vencimento dentro da nota."""
    items: list[PositionInstallment] = []
    for row_number, row in enumerate(snapshot["queries"][f"{SIDES[kind]}_issued"], 1):
        net = _cents(row["net_amount"]) or _cents(row["gross_amount"])
        if net <= 0:
            continue
        items.append(
            PositionInstallment(
                kind=kind,
                party_code=str(row["party_code"] or ""),
                party_name=_text(row["party_name"]),
                document=_text(row["number"]),
                ordinal=0,
                count=0,
                issued_on=_day(row["issued_on"]),
                moved_on=_day(row["posted_on"]),
                due_on=date.fromisoformat(row["due_date"]),
                amount_cents=net,
                paid_cents=0,
                interest_cents=0,
                penalty_cents=0,
                other_cents=0,
                discount_cents=0,
                returned_cents=0,
                balance_cents=net,
                status="Aberta",
                row=row_number,
                gross_cents=_cents(row["gross_amount"]),
            )
        )
    return _with_ordinals(items)

"""Retenção na nota paga separada na prévia de lançamentos (D-440). Dados fictícios."""

from __future__ import annotations

from dataclasses import replace

from tests.test_multisource_matching import D1, cash, inst, position, sheet
from tests.test_multisource_month_titles import chart

from apps.hub.multisource.matching import AUTOMATIC, BankLine, simulate
from apps.hub.multisource.planned_entries import (
    ALREADY,
    READY,
    WITHHELD,
    plan_settlements,
    planned_summary,
)
from apps.hub.multisource.suggested_accounts import suggest_accounts
from apps.hub.multisource.title_position import PAYABLE

NET, GROSS = 75922, 79684
TITLE = replace(inst(PAYABLE, "701", "BIJUTERIAS OMEGA LTDA", "4348", D1, NET), gross_cents=GROSS)


def paid(title=TITLE, amount=NET):
    bank = [BankLine(1, D1, -amount, "LIQUIDACAO BOLETO 10640412000140 BIJUTERIAS OMEGA")]
    return simulate(
        bank,
        payables=position(PAYABLE, title),
        cashbook=sheet(cash(1, D1, "PAGTO BIJUTERIAS OMEGA NF 4348", -amount)),
    )


def test_installment_reports_withheld_amount_only_when_gross_is_known():
    assert TITLE.withheld_cents == GROSS - NET
    assert replace(TITLE, gross_cents=0).withheld_cents == 0  # `.xls`: bruto desconhecido
    assert replace(TITLE, gross_cents=NET - 1).withheld_cents == 0


def test_full_payment_plans_the_withholding_against_the_supplier():
    result = paid()
    assert result.lines[0].status == AUTOMATIC
    assert result.closing[TITLE.key] == 0  # o saldo segue pelo líquido; a posição não muda
    planned = plan_settlements(result, suggest_accounts(result, chart()))
    assert [(e.debit, e.credit, e.amount_cents, e.situation) for e in planned] == [
        ("701 BIJUTERIAS OMEGA LTDA", "4 PAGAMENTO DE FORNECEDORES", NET, READY),
        ("701 BIJUTERIAS OMEGA LTDA", "", GROSS - NET, WITHHELD),
    ]
    assert planned[1].history == (
        "Retenção na NF 4348 parc. 1/1 — BIJUTERIAS OMEGA LTDA (bruto 796,84, líquido 759,22)"
    )
    summary = planned_summary(planned)
    assert "- Retenções na nota, conta do tributo a definir (D-440): 1 · 37,62" in summary


def test_partial_or_previously_paid_installment_has_no_withholding_entry():
    earlier = replace(TITLE, paid_cents=10000, balance_cents=NET - 10000)
    result = paid(earlier, NET - 10000)
    planned = plan_settlements(result, suggest_accounts(result, chart()))
    assert [e.situation for e in planned] == [READY]


def test_withholding_follows_the_already_settled_mark():
    result = paid()
    closing = position(PAYABLE)  # parcela ausente na posição do mês: o Domínio já baixou
    planned = plan_settlements(result, suggest_accounts(result, chart()), {"payables": closing})
    assert [e.situation for e in planned] == [ALREADY, ALREADY]

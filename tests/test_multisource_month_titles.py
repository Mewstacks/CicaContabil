"""Baixa de título emitido no próprio mês pela nota citada (D-439). Dados fictícios."""

from __future__ import annotations

from dataclasses import replace

import pytest
from tests.test_multisource_matching import (
    D1,
    PAYABLES,
    RECEIVABLES,
    cash,
    collection,
    inst,
    item,
    position,
    sheet,
)
from tests.test_multisource_suggested_accounts import ROWS, row

from apps.hub.multisource.client_cashbook import CashbookSheet
from apps.hub.multisource.matching import (
    AUTOMATIC,
    FLAGGED,
    IDENTIFIED,
    BankLine,
    _party_from_history,
    simulate,
)
from apps.hub.multisource.planned_entries import READY, plan_settlements
from apps.hub.multisource.report import render_summary
from apps.hub.multisource.suggested_accounts import Chart, suggest_accounts
from apps.hub.multisource.title_position import PAYABLE, RECEIVABLE

EXTRA = (
    row(510, "11020010016", "CLIENTE GAMA CALCADOS LTDA - 77"),
    row(700, "21010010011", "FORNECEDOR NOVO INDUSTRIA E COMERCIO LTDA"),
    row(701, "21010010012", "BIJUTERIAS OMEGA LTDA"),
)


def chart() -> Chart:
    return Chart([r for r in [*ROWS, *EXTRA] if r["chart_company_code"] == 900])


def test_payment_of_note_outside_opening_position_settles_title_issued_in_month():
    bank = [BankLine(1, D1, -225400, "PAGAMENTO PIX 44444444000144 FORNECEDOR NOVO INDU")]
    result = simulate(
        bank, payables=PAYABLES, cashbook=sheet(cash(3, D1, "PAGTO FORNECEDOR NF 70862", -225400))
    )
    line = result.lines[0]
    assert line.status == AUTOMATIC
    [part] = line.parts
    assert (part.kind, part.amount_cents, part.document, part.party) == (
        PAYABLE,
        225400,
        "NF 70862",
        "FORNECEDOR NOVO INDU",
    )
    assert part.issued_in_month and part.installment_key is None
    assert part.label == "NF 70862 · emitido no mês · FORNECEDOR NOVO INDU"
    # Não entra na posição: abertura e saldo final só têm os títulos da posição de abertura.
    assert set(result.installments) == {i.key for i in PAYABLES.installments}


def test_collection_item_with_invoice_outside_position_settles_nominal_and_keeps_interest():
    bank = [BankLine(1, D1, 18765 + 120, "LIQ.COBRANCA SIMPLES COB000003")]
    novo = replace(
        item("CLIENTE GAMA CALCADOS LTDA", 18765, interest=120), your_number="*103009901"
    )
    result = simulate(bank, collection=collection(novo), receivables=RECEIVABLES)
    line = result.lines[0]
    assert line.status == AUTOMATIC
    assert [(p.kind, p.amount_cents) for p in line.parts] == [
        (RECEIVABLE, 18765),
        ("interest", 120),
    ]
    assert line.parts[0].label == "NF 30099 · emitido no mês · CLIENTE GAMA CALCADOS LTDA"


def test_several_notes_or_no_name_stay_identified_without_settlement():
    bank = [
        BankLine(1, D1, -27504, "LIQUIDACAO BOLETO SICREDI 41347908000153 TRANSP"),
        BankLine(2, D1, -9110, "SEM NOME"),
    ]
    cashbook = sheet(
        cash(1, D1, "PAGTO JC CTE 325914 E 326018", -27504),
        cash(2, D1, "PAGTO NF 12824", -9110),
    )
    result = simulate(bank, payables=PAYABLES, cashbook=cashbook)
    assert [r.status for r in result.lines] == [IDENTIFIED, IDENTIFIED]
    assert [p.kind for r in result.lines for p in r.parts] == ["document", "document"]


def test_same_party_hint_still_wins_over_month_title():
    # NF digitada errada no caixa, mas o fornecedor tem título aberto do mesmo valor.
    bank = [BankLine(1, D1, -60000, "LIQUIDACAO BOLETO 22222222000122 SOFTWARE EPSILON TEC")]
    result = simulate(
        bank, payables=PAYABLES, cashbook=sheet(cash(1, D1, "PAGTO EPSILON NF 59560", -60000))
    )
    assert result.lines[0].status == FLAGGED
    assert "confirmar se é o mesmo documento" in result.lines[0].reasons[0]


def test_cash_tab_without_statement_takes_the_name_from_history():
    cash_tab = CashbookSheet(
        "CAIXA", 0, (cash(7, D1, "PAGTO BIJUTERIAS OMEGA NF 1414", -217800),), ()
    )
    result = simulate([], payables=PAYABLES, cash_accounts=[cash_tab])
    [line] = result.lines
    assert line.status == AUTOMATIC
    assert line.parts[0].party == "BIJUTERIAS OMEGA"


@pytest.mark.parametrize(
    ("history", "name"),
    [
        ("PAGTO BELLA AVCESS NF 1414", "BELLA AVCESS"),
        ("PAGTO NF 941 STAND ACESS", "STAND ACESS"),
        ("PATGO JASPER NOTA DE DEBITO 290", "JASPER"),
        ("PGTO CDL NOTA 009/2026", "CDL"),
        ("RECEB PIX NF 30106/01", ""),
        ("PAGTO NF 12824", ""),
    ],
)
def test_party_name_from_cashbook_history(history, name):
    assert _party_from_history(history) == name


def test_month_titles_are_planned_with_account_found_by_truncated_name():
    bank = [
        BankLine(1, D1, -225400, "PAGAMENTO PIX 44444444000144 FORNECEDOR NOVO INDU"),
        BankLine(2, D1, 18765, "LIQ.COBRANCA SIMPLES COB000003"),
    ]
    novo = replace(item("CLIENTE GAMA CALCADOS LTDA", 18765), your_number="*103009901")
    result = simulate(
        bank,
        collection=collection(novo),
        receivables=RECEIVABLES,
        payables=PAYABLES,
        cashbook=sheet(cash(3, D1, "PAGTO FORNECEDOR NF 70862", -225400)),
    )
    # A posição do mês do Domínio não detalha título quitado: nada vira "já registrado".
    reference = position(RECEIVABLE, inst(RECEIVABLE, "77", "CLIENTE GAMA", "1", D1, 5000))
    planned = plan_settlements(
        result, suggest_accounts(result, chart()), {"receivables": reference}
    )
    assert [(e.debit, e.credit, e.amount_cents, e.situation) for e in planned] == [
        (
            "700 FORNECEDOR NOVO INDUSTRIA E COMERCIO LTDA",
            "4 PAGAMENTO DE FORNECEDORES",
            225400,
            READY,
        ),
        ("9 COBRANÇA", "510 CLIENTE GAMA CALCADOS LTDA - 77", 18765, READY),
    ]
    assert planned[0].history.startswith("Baixa NF 70862 (emitido no mês) — FORNECEDOR NOVO INDU")
    summary = render_summary(result, title="Simulação")
    assert "dos quais títulos emitidos no mês, pela nota citada (D-439): 1 · 187,65" in summary
    assert "dos quais títulos emitidos no mês, pela nota citada (D-439): 1 · 2.254,00" in summary


def test_name_lookup_never_returns_the_passage_accounts():
    plan = chart()
    assert plan.party_by_name(PAYABLE, "PAGAMENTO DE FORNECEDORES") == ()
    assert plan.party_by_name(RECEIVABLE, "COBRANCA") == ()
    assert [a.code for a in plan.party_by_name(PAYABLE, "BIJUTERIAS OMEGA")] == [701]

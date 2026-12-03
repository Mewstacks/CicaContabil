"""Arquivo do mês para a empresa de teste do Domínio (D-443, fase B). Dados fictícios."""

from __future__ import annotations

import pytest
from tests.test_multisource_matching import (
    D1,
    D2,
    PAYABLES,
    RECEIVABLES,
    cash,
    collection,
    item,
    sheet,
)
from tests.test_multisource_suggested_accounts import ROWS, row
from tests.test_multisource_transfers import OWN, tab
from tests.test_multisource_transfers import cash as tab_cash

from apps.hub.multisource.client_cashbook import CashbookSheet
from apps.hub.multisource.common import MultisourceError
from apps.hub.multisource.matching import BankLine, simulate
from apps.hub.multisource.month_file import (
    BANK,
    OTHER_SIDE,
    SETTLEMENT,
    build_month_file,
    month_summary,
    render_month_csv,
    render_month_txt,
)
from apps.hub.multisource.planned_entries import plan_settlements
from apps.hub.multisource.suggested_accounts import Chart, suggest_accounts

BANK_ACCOUNT = 8
EXTRA = (
    row(3, "1101002002", "CAIXA ECONOMICA FEDERAL"),
    row(600, "21010010013", "TRANSPORTES DELTA LTDA"),
)


def chart() -> Chart:
    return Chart([r for r in [*ROWS, *EXTRA] if r["chart_company_code"] == 900])


def build(result):
    plan = chart()
    suggestions = suggest_accounts(result, plan)
    planned = plan_settlements(result, suggestions)
    return build_month_file(result, suggestions, plan, planned, bank_account=BANK_ACCOUNT)


def pairs(month, kind):
    return [(r.debit, r.credit, r.amount_cents) for r in month.rows if r.kind == kind]


def test_collection_goes_to_the_passage_account_and_settles_each_title():
    bank = [BankLine(1, D1, 140000 + 1120 + 445667, "LIQ.COBRANCA SIMPLES COB000003")]
    result = simulate(
        bank,
        collection=collection(
            item("CLIENTE ALFA LTDA", 140000, interest=1120),
            item("CLIENTE BETA SA", 445667, our="26/000002-2"),
        ),
        receivables=RECEIVABLES,
    )
    month = build(result)
    assert pairs(month, BANK) == [(8, 9, 140000 + 1120 + 445667)]
    assert sorted(pairs(month, SETTLEMENT)) == [(9, 132, 1120), (9, 500, 140000), (9, 501, 445667)]
    assert month.left_out == []


def test_payment_with_payroll_nature_gets_the_other_side_of_the_passage():
    bank = [BankLine(1, D1, -30000, "DEB. FOLHA PAGTO")]
    cashbook = sheet(
        cash(1, D1, "SALARIO PESSOA A", -10000), cash(2, D1, "SALARIO PESSOA B", -20000)
    )
    month = build(simulate(bank, cashbook=cashbook))
    assert pairs(month, BANK) == [(4, 8, 30000)]
    assert sorted(pairs(month, OTHER_SIDE)) == [(73, 4, 10000), (73, 4, 20000)]


def test_flagged_and_ambiguous_movements_stay_out_with_the_reason():
    bank = [
        BankLine(1, D1, -10000, "LIQUIDACAO BOLETO 33333333000133 FRETE ZETA"),  # duas iguais
        BankLine(2, D2, -1000000, "PAGAMENTO PIX 12345678900 SOCIO"),
    ]
    cashbook = sheet(cash(2, D2, "DISTRIBUIÇÃO DE LUCROS", -1000000))
    month = build(simulate(bank, payables=PAYABLES, cashbook=cashbook))
    assert month.rows == []
    reasons = [x.reason for x in month.left_out]
    assert reasons[0] == "movimento sinalizado para a contadora"
    assert reasons[1].endswith("conta do lado do banco a escolher")  # sócios meio a meio
    assert "movimento sinalizado" in render_month_csv(month)


def test_transfer_goes_out_only_from_the_paying_side():
    bank = [BankLine(1, D1, -500000, f"DEBITO TED/IB {OWN} EMPRESA FICTICIA")]
    main = [tab_cash("BANCO", 1, D1, "TRANS OUTRO BANCO", -500000)]
    cef = tab("CEF", tab_cash("CEF", 4, D1, "RECEBIMENTO BANCO", 500000))
    result = simulate(bank, cashbook=tab("BANCO", *main), cash_accounts=[cef], own_tax_id=OWN)
    month = build(result)
    assert pairs(month, BANK) == [(3, 8, 500000)]
    assert month.left_out == []


def test_cash_tab_settles_the_title_directly_against_the_customer():
    bank = [BankLine(1, D1, 445667, "LIQ.COBRANCA SIMPLES COB000003")]
    cash_sheet = CashbookSheet("CAIXA", 0, (cash(7, D2, "RECEB BETA NF 200", 445667),), ())
    result = simulate(
        bank,
        collection=collection(item("CLIENTE BETA SA", 445667)),
        receivables=RECEIVABLES,
        cash_accounts=[cash_sheet],
    )
    month = build(result)
    # Banco: passagem e baixa; dinheiro: CAIXA direto contra o cliente, sem baixa à parte.
    assert pairs(month, BANK) == [(8, 9, 445667), (1, 501, 445667)]
    assert pairs(month, SETTLEMENT) == [(9, 501, 445667)]


def test_settlements_of_a_movement_left_out_also_stay_out():
    bank = [BankLine(1, D1, -13325, "LIQUIDACAO BOLETO 11111111000111 TRANSP DELTA")]
    result = simulate(
        bank,
        payables=PAYABLES,
        cashbook=sheet(cash(5, D1, "PAGTO DELTA (CTE 70001, 70002)", -13325)),
    )
    plan = Chart([r for r in ROWS if r["chart_company_code"] == 900 and r["account_code"] != 4])
    suggestions = suggest_accounts(result, plan)
    month = build_month_file(
        result, suggestions, plan, plan_settlements(result, suggestions), bank_account=8
    )
    assert month.rows == []
    assert {x.kind for x in month.left_out} == {BANK, SETTLEMENT}


def test_test_company_file_never_targets_the_plan_company():
    bank = [BankLine(1, D1, -30000, "DEB. FOLHA PAGTO")]
    cashbook = sheet(cash(1, D1, "SALARIO PESSOA A", -30000))
    month = build(simulate(bank, cashbook=cashbook))
    with pytest.raises(MultisourceError, match="não pode ser a empresa do plano"):
        render_month_txt(month, test_company=900, plan_company=900)
    content = render_month_txt(month, test_company=9900, plan_company=900).decode("cp1252")
    records = content.split("\r\n")
    assert records[0].startswith("010009900" + " " * 14)  # empresa de teste, sem CNPJ
    assert [r[:2] for r in records if r] == ["01", "02", "03", "02", "03", "99"]
    summary = "\n".join(month_summary(month, test_company=9900))
    assert "empresa de teste 9900" in summary and "lançamento do banco: 1 · 300,00" in summary

"""Contas sugeridas corrigidas pela conferência de outubro (D-442, V-506). Dados fictícios."""

from __future__ import annotations

import json

import pytest
from tests.test_multisource_matching import D1, PAYABLES, RECEIVABLES, cash, sheet
from tests.test_multisource_suggested_accounts import ROWS, row

from apps.hub.multisource.common import MultisourceError, abbreviation_match
from apps.hub.multisource.matching import AUTOMATIC, BankLine, simulate
from apps.hub.multisource.planned_entries import AMBIGUOUS, READY, plan_settlements
from apps.hub.multisource.suggested_accounts import (
    Chart,
    read_usage_json,
    suggest_accounts,
    summary_lines,
)
from apps.hub.multisource.title_position import PAYABLE, RECEIVABLE

EXTRA = (
    row(71, "2101002001", "ADIANTAMENTO DE CLIENTES"),
    row(510, "11020010016", "CLIENTE GAMA CALCADOS LTDA - 77"),
    row(801, "21010010013", "FORNECEDOR REPETIDO LTDA"),
    row(802, "21010010014", "FORNECEDOR REPETIDO LTDA"),
    row(803, "21010010015", "J. SILVEIRA - ME"),
    row(804, "21010010016", "TRANSPORTES DELTA LTDA"),
    row(805, "21010010017", "TRANSPORTES DELTA LTDA - FILIAL"),
)


def chart(*, advance: bool = True) -> Chart:
    rows = [*ROWS, *EXTRA] if advance else [*ROWS, *EXTRA[1:]]
    return Chart([r for r in rows if r["chart_company_code"] == 900])


@pytest.mark.parametrize(
    ("short", "long_", "expected"),
    [
        ("JOAO SILVEIRA", "J. SILVEIRA - ME", True),
        ("INDUSTRIA DE PECAS", "IND DE PECAS P CALC ALFA - 12", True),
        ("LZ C DE A DE MO", "LZ COMERCIO DE ARTIGOS DE MODA LTDA", True),
        ("LZ C DE A DE MODA EIRELI", "LZ COMERCIO DE ARTIGOS DE MODA LTDA", True),  # V-509
        ("SOL ACESSORI", "SOL TUBOS E FIOS LTDA", False),  # termo diferente
        ("DE A", "DE ARTES LTDA", False),  # só preposição igual
        ("SILVEIRA", "J. SILVEIRA - ME", False),  # um termo: fica com o nome truncado (D-439)
    ],
)
def test_abbreviated_names(short, long_, expected):
    assert abbreviation_match(short, long_) is expected


def test_abbreviated_name_finds_the_single_supplier_account():
    assert [a.code for a in chart().party_by_name(PAYABLE, "JOAO SILVEIRA")] == [803]


def test_same_name_accounts_are_narrowed_by_thirteen_months_of_movement():
    plan = chart()
    # Sem padrões: nome truncado com duas contas não sugere nada (D-439).
    assert plan.party_by_name(PAYABLE, "FORNECEDOR REPET") == ()
    assert [a.code for a in plan.party_by_name(PAYABLE, "TRANSPORTES DEL")] == []
    plan.with_usage({"802", "804"})
    assert [a.code for a in plan.party_by_name(PAYABLE, "FORNECEDOR REPET")] == [802]
    assert [a.code for a in plan.party_by_name(PAYABLE, "FORNECEDOR REPETIDO LTDA")] == [802]
    assert [a.code for a in plan.party_by_name(PAYABLE, "TRANSPORTES DEL")] == [804]
    # As duas com movimento: ficam as duas, para a contadora escolher.
    plan.with_usage({"801", "802"})
    assert [a.code for a in plan.party_by_name(PAYABLE, "FORNECEDOR REPET")] == [801, 802]


def test_position_title_without_code_or_exact_name_uses_the_name_lookup():
    plan = chart()
    assert [a.code for a in plan.party(RECEIVABLE, "CLIENTE GAMA", "999")] == [510]
    assert [a.code for a in plan.party(RECEIVABLE, "CLIENTE GAMA CALCADOS LTDA - 77", "510")] == [
        510
    ]


def test_cash_withdrawal_goes_to_cash_whatever_the_cashbook_nature():
    bank = [
        BankLine(1, D1, -3000000, "SAQUE DIN AG CHEQUE"),
        BankLine(2, D1, -1000000, "PAGAMENTO PIX 12345678900 SOCIO"),
    ]
    cashbook = sheet(
        cash(1, D1, "DISTRIBUIÇÃO DE LUCROS", -3000000),
        cash(2, D1, "DISTRIBUIÇÃO DE LUCROS", -1000000),
    )
    result = simulate(bank, cashbook=cashbook)
    suggestions = suggest_accounts(result, chart())
    withdrawal, pix = (suggestions.text(line.parts[0]) for line in result.lines)
    assert withdrawal.startswith("banco: 1 CAIXA (saque em dinheiro vai para o caixa")
    assert "385 EMPRÉSTIMO A SÓCIA FICTICIA" in pix  # PIX ao sócio continua como antes


def test_federal_revenue_payment_follows_the_payroll_guide():
    bank = [BankLine(1, D1, -218783, "PAGAMENTO PIX 00394460005887 RECEITA FEDERAL")]
    result = simulate(bank, cashbook=sheet(cash(1, D1, "PAGTO RECEITA FEDERAL", -218783)))
    text = suggest_accounts(result, chart()).text(result.lines[0].parts[0])
    assert text.startswith(
        "banco: 74 INSS A RECOLHER + 82 CONTRIBUIÇÕES FEDERAIS A RECOLHER + 85 IRF A RECOLHER"
    )


def _month_receipt(payer: str):
    bank = [BankLine(1, D1, 2273100, f"RECEBIMENTO PIX 11111111000111 {payer}")]
    cashbook = sheet(cash(1, D1, "RECEB PIX NF 30128", 2273100))
    result = simulate(bank, receivables=RECEIVABLES, payables=PAYABLES, cashbook=cashbook)
    assert result.lines[0].status == AUTOMATIC
    return result


def test_month_receipt_from_payer_without_customer_account_is_an_advance():
    result = _month_receipt("TERCEIRO PAGADOR")
    suggestions = suggest_accounts(result, chart())
    assert suggestions.text(result.lines[0].parts[0]).startswith(
        "banco: 9 COBRANÇA; baixa: 71 ADIANTAMENTO DE CLIENTES (pagador sem conta de cliente"
    )
    [entry] = plan_settlements(result, suggestions)
    assert (entry.debit, entry.credit, entry.situation) == (
        "9 COBRANÇA",
        "71 ADIANTAMENTO DE CLIENTES",
        READY,
    )
    # Sem a conta de adiantamento no plano, continua sem conta.
    plain = suggest_accounts(result, chart(advance=False))
    assert plain.text(result.lines[0].parts[0]).endswith("conta do cliente/fornecedor não achada)")


def test_month_receipt_from_known_customer_keeps_the_customer_account():
    result = _month_receipt("CLIENTE GAMA")
    text = suggest_accounts(result, chart()).text(result.lines[0].parts[0])
    assert text == "banco: 9 COBRANÇA; baixa: 510 CLIENTE GAMA CALCADOS LTDA - 77"


def test_several_used_accounts_ask_to_choose_in_the_preview():
    bank = [BankLine(1, D1, -50000, "PAGAMENTO PIX 33333333000133 FORNECEDOR REPET")]
    result = simulate(
        bank, payables=PAYABLES, cashbook=sheet(cash(1, D1, "PAGTO FORNECEDOR NF 777", -50000))
    )
    plan = chart().with_usage({"801", "802"})
    [entry] = plan_settlements(result, suggest_accounts(result, plan))
    assert entry.situation == AMBIGUOUS


def _patterns(**overrides):
    data = {
        "completed": True,
        "chart_companies": [900],
        "accounts": {
            "802": {"chart_company": 900, "name": "FORNECEDOR REPETIDO LTDA"},
            "9": {"chart_company": 900, "name": "COBRANÇA"},
            "77": {"chart_company": 901, "name": "OUTRA EMPRESA"},
        },
    }
    return json.dumps({**data, **overrides}).encode()


def test_patterns_report_gives_the_accounts_with_movement_of_the_chart():
    assert read_usage_json(_patterns(), 900) == frozenset({"802", "9"})
    with pytest.raises(MultisourceError, match="incompleto"):
        read_usage_json(_patterns(completed=False), 900)
    with pytest.raises(MultisourceError, match="empresa 902 ausente"):
        read_usage_json(_patterns(), 902)
    with pytest.raises(MultisourceError, match="JSON inválido"):
        read_usage_json(b"{", 900)


def test_summary_tells_how_many_accounts_had_movement():
    result = _month_receipt("CLIENTE GAMA")
    suggestions = suggest_accounts(result, chart())
    text = "\n".join(summary_lines(suggestions, chart_size=10, used=1802))
    assert "Contas com movimento nos 13 meses, para desempatar nomes iguais (D-442): 1802." in text
    assert "D-442" not in "\n".join(summary_lines(suggestions, chart_size=10))


def test_loan_installment_goes_whole_to_the_current_liability_of_the_contract():
    """D-445 item 6 (Q-55 pelo histórico): conta do contrato no circulante, sem separar juros."""
    from apps.hub.multisource.matching import LineResult, Part
    from apps.hub.multisource.suggested_accounts import suggest_part

    plan = Chart(
        [
            r
            for r in [
                *ROWS,
                row(117, "2107001010", "BANCO FICTICIO CONTRATO C123456-7"),
                row(118, "2108001002", "BANCO FICTICIO CONTRATO C123456-7"),
                row(231, "4201023004", "JUROS PASSIVOS"),
            ]
            if r["chart_company_code"] == 900
        ]
    )
    line = LineResult(BankLine(1, D1, -865461, "LIQUIDACAO DE PARCELA"))
    part = Part("loan", 865461, "Empréstimo C123456-7 · parcela 003/035")
    result = simulate([], payables=PAYABLES)
    [suggestion] = suggest_part(line, part, plan, result)
    assert [a.code for a in suggestion.accounts] == [117]
    assert "parcela inteira" in suggestion.note

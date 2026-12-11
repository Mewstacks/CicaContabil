"""D-493 item 2: o passo 3 cruza, na mesma rodada, os extratos de todas as contas do mês.

Dados fictícios: nenhum CNPJ, CPF ou nome real.
"""

from __future__ import annotations

import io
from datetime import date

import pytest
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_month_close import D15, OCT, office  # noqa: F401

from apps.hub.models import FinancialAccount, NormalizedMovement, ReconciliationSourceFile
from apps.hub.month_close import plan_posting
from apps.hub.month_sources_step import is_cash_account, other_accounts
from apps.hub.multisource.matching import BankLine
from apps.hub.multisource.month_file import BANK, SETTLEMENT, FileRow, MonthFile
from apps.hub.multisource.service import OtherAccount, SimulationSources, run_simulation
from apps.hub.reconciliation_service import create_source_file, process_run

NOV = date(2026, 11, 1)
D13 = date(2026, 11, 13)


def _cashbook_xlsx() -> bytes:
    from openpyxl import Workbook

    book = Workbook()
    bank = book.active
    bank.title = "SICREDI"
    bank.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    bank.append([D13, "SAQUE PARA O CAIXA", None, 300.0, None])
    bank.append([date(2026, 11, 14), "TARIFA", None, 9.9, None])
    bank.append([date(2026, 11, 16), "PIX RECEBIDO CLIENTE", 50.0, None, None])
    caixa = book.create_sheet("CAIXA")
    caixa.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    caixa.append([D13, "RECEBIDO SICREDI", 300.0, None, None])
    caixa.append([date(2026, 11, 20), "PAGTO ALUGUEL", None, 120.5, None])
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def _bank_lines() -> list[BankLine]:
    return [
        BankLine(1, D13, -30000, "SAQUE DIN AG RECIBO-X1"),
        BankLine(2, date(2026, 11, 14), -990, "TARIFA"),
        BankLine(3, date(2026, 11, 16), 5000, "PIX RECEBIDO CLIENTE"),
    ]


def _caixa(lines=None) -> OtherAccount:
    lines = lines or [
        BankLine(1, D13, 30000, "RECEBIDO SICREDI", account="Caixa"),
        BankLine(2, date(2026, 11, 20), -12050, "PAGTO ALUGUEL", account="Caixa"),
    ]
    return OtherAccount("Caixa", 30, lines, is_cash=True)


def test_other_statement_takes_the_place_of_its_tab_and_pairs_the_withdrawal():
    output = run_simulation(
        SimulationSources(
            statement=b"",
            bank_lines=_bank_lines(),
            period_start=NOV,
            cashbook=_cashbook_xlsx(),
            other_accounts=[_caixa()],
        )
    )
    result = output.result
    accounts = [line.bank.account for line in result.lines]
    # A aba CAIXA deixou de ser conta sem extrato: as linhas são as do extrato importado.
    assert accounts.count("Caixa") == 2 and "CAIXA" not in accounts
    assert any("aba CAIXA explica" in warning for warning in result.warnings)
    [pair] = result.transfers
    assert pair.outgoing.bank.description.startswith("SAQUE")
    assert pair.incoming.bank.account == "Caixa" and pair.source_name == "SICREDI"
    assert output.other_accounts[0].ledger_code == 30


def test_without_other_statements_the_tabs_work_as_before():
    output = run_simulation(
        SimulationSources(
            statement=b"",
            bank_lines=_bank_lines(),
            period_start=NOV,
            cashbook=_cashbook_xlsx(),
        )
    )
    accounts = {line.bank.account for line in output.result.lines}
    assert "CAIXA" in accounts and "Caixa" not in accounts


def test_other_account_rows_go_through_the_page_of_its_own_statement(office):  # noqa: F811
    origin = "extrato 15/10/2026 50,00"
    month_file = MonthFile(
        rows=[
            FileRow(D15, "LIQ COBRANCA", 8, 9, 5000, BANK, origin, ("extrato", 1)),
            FileRow(D15, "Baixa NF 1 — CLIENTE", 9, 500, 5000, SETTLEMENT, origin, ("extrato", 1)),
            FileRow(D15, "PAGTO ALUGUEL", 300, 30, 12050, BANK, "Caixa 15/10", ("Caixa", 2)),
            FileRow(
                D15, "Baixa NF 2 — FORN", 400, 30, 700, SETTLEMENT, "Caixa 15/10", ("Caixa", 3)
            ),
        ],
        left_out=[],
    )
    plan = plan_posting(
        office["company"],
        OCT,
        month_file,
        bank_account=8,
        account=office["account"],
        keep_settlements=True,
        hold_other_accounts=True,
        require_ledger=False,
        own_pages=frozenset({"Caixa"}),
    )
    assert [history for _d, history, _l, _m in plan.entries] == [
        "LIQ COBRANCA",
        "Baixa NF 1 — CLIENTE",
    ]
    assert plan.elsewhere == [(D15, "PAGTO ALUGUEL", 12050, "Caixa")]
    assert plan.held == []


def test_other_accounts_reads_the_valid_movements_of_the_month(office):  # noqa: F811
    org, company = office["org"], office["company"]
    cash = FinancialAccount.objects.create(
        organization=org,
        company=company,
        name="Caixa",
        account_reference="748:999",
        ledger_code="30",
    )
    ofx = (
        "OFXHEADER:100\n<OFX><BANKID>748<ACCTID>999<BANKTRANLIST>"
        "<STMTTRN><DTPOSTED>20261013<TRNAMT>300.00<FITID>x-1<MEMO>RECEBIDO SICREDI</STMTTRN>"
        "<STMTTRN><DTPOSTED>20261020<TRNAMT>-120.50<FITID>x-2<MEMO>PAGTO ALUGUEL</STMTTRN>"
        "<STMTTRN><DTPOSTED>20261101<TRNAMT>-5.00<FITID>x-3<MEMO>OUTRO MES</STMTTRN>"
        "</BANKTRANLIST></OFX>"
    )
    _source, run, _ = create_source_file(
        organization=org,
        company=company,
        financial_account=cash,
        filename="caixa.ofx",
        content=ofx.encode(),
        origin="bank_statement",
    )
    process_run(str(run.pk))
    NormalizedMovement.objects.filter(financial_account=cash, amount_cents__in=[-12050]).update(
        review_state=NormalizedMovement.ReviewState.IGNORED
    )
    source = ReconciliationSourceFile.objects.get(original_filename="extrato-c.ofx")
    [found] = other_accounts(source, OCT)
    assert found.name == "Caixa" and found.ledger_code == 30 and found.is_cash
    assert [(line.amount_cents, line.account) for line in found.lines] == [(30000, "Caixa")]
    # A página do próprio Caixa não se vê como “outra conta”.
    caixa_source = ReconciliationSourceFile.objects.get(original_filename="caixa.ofx")
    assert [other.name for other in other_accounts(caixa_source, OCT)] == ["Banco"]


@pytest.mark.parametrize(
    ("name", "cash"),
    [("Caixa", True), ("CAIXA FÍSICO", True), ("Caixa Econômica Federal", False), ("Banco", False)],
)
def test_cash_account_by_name(name, cash):
    assert is_cash_account(name) is cash


def test_list_counts_what_goes_through_the_other_pages(office, settings, monkeypatch):  # noqa: F811
    from types import SimpleNamespace

    from apps.hub.month_missing import build_missing
    from apps.hub.multisource.month_file import LeftOut

    settings.CICA_MONTH_CLOSE_CUTOVER = []
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(office["org"].pk)]
    monkeypatch.setattr(
        "apps.hub.multisource.suggested_accounts.chart_for_company", lambda company: object()
    )
    seen: dict = {}

    def build(result, suggestions, chart, planned, *, bank_account, include_already, own_accounts):
        seen["own"] = own_accounts
        origin = "extrato 15/10/2026 50,00"
        return MonthFile(
            rows=[
                FileRow(D15, "LIQ COBRANCA", 8, 9, 5000, BANK, origin, ("extrato", 1)),
                FileRow(D15, "PAGTO ALUGUEL", 300, 30, 12050, BANK, "Caixa 15/10", ("Caixa", 2)),
            ],
            left_out=[
                LeftOut(D15, "SEM NOTA", 900, BANK, "Caixa 15/10/2026 -9,00", "sem evidência"),
                LeftOut(D15, "PIX SEM NOME", 1200, BANK, "extrato 15/10/2026 12,00", "x"),
            ],
        )

    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", build)
    output = SimpleNamespace(
        result=None,
        suggestions=object(),
        planned=[],
        period_start=OCT,
        other_accounts=[_caixa()],
    )
    source = ReconciliationSourceFile.objects.get(original_filename="extrato-c.ofx")
    data = build_missing(output, source, has_reference=True)
    assert seen["own"] == {"Caixa": (30, True)}
    assert data["other_accounts"] == ["Caixa"] and data["elsewhere"] == 2
    assert [row["history"] for row in data["left_out"]] == ["PIX SEM NOME"]
    assert [entry["history"] for entry in data["entries"]] == ["LIQ COBRANCA"]
    coverage = data["coverage"]
    assert coverage["total"] == coverage["covered"] + coverage["pending"] == 2

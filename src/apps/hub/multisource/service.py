"""Execução da simulação multifontes a partir dos arquivos do mês (D-409 a D-413).

Compartilhado pelo comando `simular_multifontes` e pela tela de fechamento: recebe os bytes de cada
fonte, lê, simula e monta os relatórios. Nada é gravado.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from apps.hub.multisource.common import MultisourceError
from apps.hub.multisource.ledger_comparison import LedgerComparison
from apps.hub.multisource.matching import SimulationResult
from apps.hub.multisource.position_workbook import render_position_xlsx


@dataclass
class SimulationSources:
    statement: bytes
    collection: bytes | None = None
    receivables: bytes | None = None
    payables: bytes | None = None
    cashbook: bytes | None = None
    cashbook_sheet: str = "SICREDI"
    cash_sheets: Sequence[str] = ()
    reference_receivables: bytes | None = None
    reference_payables: bytes | None = None
    investment: bytes | None = None
    ledger_pdf: bytes | None = None
    ledger_csv: bytes | None = None
    documents: Sequence[tuple[str, bytes]] = ()  # (nome do arquivo, conteúdo)
    # D-434: escaneados lidos no navegador da tela (nome, primeira e segunda leitura por página).
    scanned_pages: Sequence[Any] = ()
    tax_id: str = ""
    loans: Sequence[bytes] = ()  # D-418: consulta de parcelas do empréstimo
    chart: Any = None  # D-420: plano de contas da empresa (contas sugeridas, a confirmar)
    cards: Sequence[bytes] = ()  # D-418: fatura do cartão
    # D-432: extrato e posições lidos do Domínio pelo agente, já convertidos.
    bank_lines: Sequence[Any] | None = None
    period_start: date | None = None
    positions: dict[str, Any] = field(default_factory=dict)
    # D-443 fase B: arquivo do mês para uma empresa de teste (nunca a do plano).
    test_company: int | None = None
    plan_company: int | None = None
    bank_account: int | None = None


@dataclass
class SimulationOutput:
    period_start: date
    result: SimulationResult
    comparison: LedgerComparison | None
    reports: dict[str, str | bytes] = field(default_factory=dict)
    suggestions: Any = None  # D-420

    @property
    def period_label(self) -> str:
        return f"{self.period_start:%m/%Y}"


POSITION_LABELS = {
    "receivables": "posição a receber do mês anterior",
    "payables": "posição a pagar do mês anterior",
    "reference_receivables": "posição a receber do mês",
    "reference_payables": "posição a pagar do mês",
}


def run_simulation(sources: SimulationSources) -> SimulationOutput:
    """Lê as fontes e simula. Erros de leiaute viram `MultisourceError` legível para o usuário."""
    from apps.hub.bank_evidence import read_sicredi_pdf
    from apps.hub.multisource.client_cashbook import read_client_cashbook_xlsx
    from apps.hub.multisource.francesinha import read_francesinha_pdf
    from apps.hub.multisource.investment import read_investment_pdf
    from apps.hub.multisource.ledger_comparison import (
        compare_with_ledger,
        movements_from_ledger_csv,
        movements_from_pdf,
    )
    from apps.hub.multisource.matching import BankLine, simulate
    from apps.hub.multisource.report import (
        render_differences_csv,
        render_documents_csv,
        render_ledger_csv,
        render_ledger_summary,
        render_lines_csv,
        render_position_csv,
        render_summary,
    )
    from apps.hub.multisource.scanned_documents import documents_from_pages, read_scanned_pdf
    from apps.hub.multisource.title_position import PAYABLE, RECEIVABLE, read_title_position_xls
    from apps.hub.reconciliation_service import ReconciliationError

    if sources.bank_lines is not None:
        if sources.period_start is None:
            raise MultisourceError("Informe a competência do extrato do Domínio.")
        period_start = sources.period_start
        bank_lines = list(sources.bank_lines)
    else:
        try:
            statement = read_sicredi_pdf(sources.statement)
        except ReconciliationError as exc:
            raise MultisourceError(str(exc)) from exc
        if statement is None:
            raise MultisourceError("Extrato fora do leiaute Sicredi suportado (PDF de texto).")
        period_start = statement.period_start
        bank_lines = [
            BankLine(i, line.occurred_on, line.amount_cents, line.description, line.document)
            for i, line in enumerate(statement.lines, 1)
        ]
    collection = read_francesinha_pdf(sources.collection) if sources.collection else None
    positions = dict(sources.positions)
    for name, kind in (
        ("receivables", RECEIVABLE),
        ("payables", PAYABLE),
        ("reference_receivables", RECEIVABLE),
        ("reference_payables", PAYABLE),
    ):
        content = getattr(sources, name)
        if not content or name in positions:
            continue
        position = read_title_position_xls(content)
        if position.kind != kind:
            raise MultisourceError(
                f"O arquivo enviado como {POSITION_LABELS[name]} é de outro tipo."
            )
        if sources.tax_id and position.company_cnpj != sources.tax_id:
            raise MultisourceError(
                f"O CNPJ da {POSITION_LABELS[name]} é diferente do CNPJ da empresa escolhida."
            )
        positions[name] = position
    cashbook = None
    cash_accounts = []
    if sources.cashbook:
        workbook = read_client_cashbook_xlsx(sources.cashbook)
        cashbook = workbook.sheet(sources.cashbook_sheet)
        cash_accounts = [workbook.sheet(name) for name in sources.cash_sheets]
    elif sources.cash_sheets:
        raise MultisourceError("Abas sem extrato exigem o caixa do cliente.")
    if sources.ledger_pdf and sources.ledger_csv:
        raise MultisourceError("Envie o Razão em PDF ou em CSV, não os dois.")
    investment = read_investment_pdf(sources.investment) if sources.investment else None
    from apps.hub.multisource.credit import read_card_pdf, read_loan_pdf

    loans = [read_loan_pdf(content) for content in sources.loans]
    cards = [read_card_pdf(content) for content in sources.cards]
    documents = []
    for name, content in sources.documents:
        documents.extend(read_scanned_pdf(content, source=name, own_tax_id=sources.tax_id))
    for scan in sources.scanned_pages:
        documents.extend(
            documents_from_pages(
                scan.first, scan.second, source=scan.name, own_tax_id=sources.tax_id
            )
        )
    ledger_movements = None
    if sources.ledger_pdf:
        from apps.hub.ledger_evidence import LedgerEvidenceError, read_dominio_ledger_pdf

        try:
            ledger_movements = movements_from_pdf(read_dominio_ledger_pdf(sources.ledger_pdf))
        except LedgerEvidenceError as exc:
            raise MultisourceError(str(exc)) from exc
    if sources.ledger_csv:
        ledger_movements = movements_from_ledger_csv(sources.ledger_csv)

    result = simulate(
        bank_lines,
        collection=collection,
        receivables=positions.get("receivables"),
        payables=positions.get("payables"),
        cashbook=cashbook,
        reference_receivables=positions.get("reference_receivables"),
        reference_payables=positions.get("reference_payables"),
        cash_accounts=cash_accounts,
        investment=investment,
        documents=documents,
        own_tax_id=sources.tax_id,
        loans=loans,
        cards=cards,
    )
    output = SimulationOutput(period_start, result, None)
    if sources.chart is not None:
        from apps.hub.multisource.suggested_accounts import suggest_accounts

        output.suggestions = suggest_accounts(result, sources.chart)
    output.reports = {
        "resumo.md": render_summary(result, title=f"Simulação multifontes — {output.period_label}"),
        "movimentos.csv": render_lines_csv(result, output.suggestions),
        "posicao.csv": render_position_csv(result),
        "diferencas-posicao.csv": render_differences_csv(result),
    }
    if result.installments:
        output.reports["posicao-titulos.xlsx"] = render_position_xlsx(
            result, period=period_start
        )  # D-417
    if documents:
        output.reports["documentos.csv"] = render_documents_csv(result)
    from apps.hub.multisource.planned_entries import (
        plan_settlements,
        planned_summary,
        render_planned_csv,
    )

    planned = plan_settlements(
        result,
        output.suggestions,
        {
            "receivables": positions.get("reference_receivables"),
            "payables": positions.get("reference_payables"),
        },
    )
    if planned:  # D-421: prévia das baixas, sem arquivo .txt
        output.reports["lancamentos-previstos.csv"] = render_planned_csv(planned)
        output.reports["resumo.md"] += "\n".join(planned_summary(planned)) + "\n"
    if output.suggestions is not None:
        from apps.hub.multisource.suggested_accounts import summary_lines

        output.reports["resumo.md"] += (
            "\n".join(
                summary_lines(
                    output.suggestions,
                    chart_size=len(sources.chart),
                    used=len(getattr(sources.chart, "used", ())),
                )
            )
            + "\n"
        )
    if sources.test_company is not None:
        from apps.hub.multisource.month_file import (
            build_month_file,
            month_summary,
            render_month_csv,
            render_month_txt,
        )

        if sources.chart is None or sources.bank_account is None or sources.plan_company is None:
            raise MultisourceError(
                "O arquivo da empresa de teste exige o plano de contas e a conta do banco (D-443)."
            )
        month = build_month_file(
            result, output.suggestions, sources.chart, planned, bank_account=sources.bank_account
        )
        output.reports["lancamentos-empresa-teste.txt"] = render_month_txt(
            month, test_company=sources.test_company, plan_company=sources.plan_company
        )
        output.reports["lancamentos-empresa-teste.csv"] = render_month_csv(month)
        output.reports["resumo.md"] += (
            "\n".join(month_summary(month, test_company=sources.test_company)) + "\n"
        )
    if ledger_movements is not None:
        output.comparison = compare_with_ledger(result, ledger_movements)
        output.reports["resumo.md"] += render_ledger_summary(output.comparison)
        output.reports["comparacao-razao.csv"] = render_ledger_csv(output.comparison)
    return output

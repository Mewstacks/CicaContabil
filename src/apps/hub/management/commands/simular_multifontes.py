"""Simular a conciliação multifontes de um mês (D-409, PC-33), sem gravar nada no banco.

Exemplo:
    manage.py simular_multifontes --extrato extrato.pdf --francesinha francesinha.pdf \\
        --receber CR-09.xls --pagar CP-09.xls --caixa caixa.xlsx --aba SICREDI \\
        --receber-referencia CR-10.xls --pagar-referencia CP-10.xls --saida /pasta/privada
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandError, CommandParser

from apps.hub.multisource.common import MAX_SOURCE_BYTES, MultisourceError


def _read(path: Path | None, limit: int = MAX_SOURCE_BYTES) -> bytes | None:
    if path is None:
        return None
    if not path.is_file():
        raise CommandError(f"Arquivo não encontrado: {path}")
    if path.stat().st_size > limit:
        raise CommandError(f"Arquivo maior que {limit // (1024 * 1024)} MiB: {path.name}")
    return path.read_bytes()


def _chart(options: dict[str, Any]) -> Any:
    """Plano de contas para as contas sugeridas (D-420); exige o código da empresa do plano."""
    path, company = options.get("plano_contas"), options.get("plano_empresa")
    if options.get("padroes") is not None and path is None:
        raise CommandError("--padroes exige --plano-contas e --plano-empresa.")
    if path is None and company is None:
        return None
    if path is None or company is None:
        raise CommandError("Informe --plano-contas e --plano-empresa juntos.")
    from apps.hub.multisource.suggested_accounts import read_chart_jsonl, read_usage_json

    content = _read(path, limit=200 * 1024 * 1024)
    usage = _read(options.get("padroes"), limit=50 * 1024 * 1024)
    try:
        chart = read_chart_jsonl(content or b"", company)
        # D-442: contas com movimento nos 13 meses desempatam nomes iguais.
        return chart.with_usage(read_usage_json(usage, company)) if usage is not None else chart
    except MultisourceError as exc:
        raise CommandError(str(exc)) from exc


def _dominio_sources(folder: Path, cnpj: str, account: int | None = None) -> dict[str, Any]:
    """Coletas do agente exportadas da produção (D-432): extrato do mês e posições de abertura e
    fechamento, já validadas pelo hash e pelo contrato na exportação; aqui só convertidas."""
    import json
    from datetime import date

    from apps.hub.multisource.dominio_sources import (
        bank_lines_from_statement,
        position_from_snapshot,
    )
    from apps.hub.multisource.title_position import PAYABLE, RECEIVABLE

    loaded: dict[str, dict[str, Any]] = {}
    for label in ("statement", "opening_position", "closing_position"):
        path = folder / f"{label}.json"
        content = _read(path, limit=50 * 1024 * 1024)
        try:
            loaded[label] = json.loads(content or b"")
        except json.JSONDecodeError as exc:
            raise CommandError(f"Coleta do Domínio inválida: {path.name}.") from exc
    try:
        period, lines = bank_lines_from_statement(loaded["statement"]["snapshot"], account=account)
        positions = {}
        names = {
            "opening_position": ("receivables", "payables"),
            "closing_position": ("reference_receivables", "reference_payables"),
        }
        for label, (receivable_name, payable_name) in names.items():
            cut = date.fromisoformat(loaded[label]["meta"]["reference_month"])
            for name, kind in ((receivable_name, RECEIVABLE), (payable_name, PAYABLE)):
                positions[name] = position_from_snapshot(
                    loaded[label]["snapshot"], kind, company_name="", company_cnpj=cnpj, cut=cut
                )
    except (KeyError, ValueError, MultisourceError) as exc:
        raise CommandError(f"Coleta do Domínio fora do formato esperado: {exc}") from exc
    return {"bank_lines": lines, "period_start": period, "positions": positions}


class Command(BaseCommand):
    help = "Simular a conciliação multifontes (extrato, francesinha, posição, caixa) sem gravar."
    requires_system_checks: list[str] = []
    requires_migrations_checks = False

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("--extrato", type=Path, help="Extrato Sicredi em PDF.")
        parser.add_argument(
            "--fontes-dominio",
            type=Path,
            help="Pasta com as coletas do agente exportadas (statement, opening_position e "
            "closing_position .json), no lugar do extrato PDF e das posições .xls (D-432).",
        )
        parser.add_argument("--francesinha", type=Path, help="Francesinha Sicredi em PDF.")
        parser.add_argument(
            "--receber", type=Path, help="Posição a receber do mês anterior (.xls)."
        )
        parser.add_argument("--pagar", type=Path, help="Posição a pagar do mês anterior (.xls).")
        parser.add_argument("--caixa", type=Path, help="Caixa do cliente (.xlsx).")
        parser.add_argument(
            "--aba",
            default="",
            help="Aba do caixa que corresponde ao extrato (sem ela, a que coincide com o extrato).",
        )
        parser.add_argument(
            "--documentos",
            type=Path,
            action="append",
            default=[],
            help="PDF escaneado com boletos, recibos, DANFE ou CT-e (OCR local); pode repetir.",
        )
        parser.add_argument("--aplicacao", type=Path, help="Extrato de aplicação Sicredi (PDF).")
        parser.add_argument(
            "--plano-contas",
            type=Path,
            help="Plano de contas no contrato da descoberta D-373 (chart-accounts.jsonl).",
        )
        parser.add_argument(
            "--plano-empresa", type=int, help="Código da empresa do plano no Domínio (ex.: 212)."
        )
        parser.add_argument(
            "--padroes",
            type=Path,
            help="Padrões de 13 meses do Domínio (padroes.json, D-438); desempata contas de mesmo "
            "nome pelas que tiveram movimento (D-442).",
        )
        parser.add_argument(
            "--empresa-teste",
            type=int,
            help="Código da empresa de TESTE no Domínio: gera o lote 19 do mês para importar lá "
            "(D-443); nunca a empresa do plano.",
        )
        parser.add_argument(
            "--conta-banco",
            type=int,
            help="Código da conta contábil do banco do extrato (ex.: 8), para o arquivo de teste.",
        )
        parser.add_argument(
            "--emprestimo",
            type=Path,
            action="append",
            default=[],
            help="Consulta de parcelas do empréstimo Sicredi (PDF); pode repetir.",
        )
        parser.add_argument(
            "--fatura-cartao",
            type=Path,
            action="append",
            default=[],
            help="Fatura do cartão Sicredi (PDF); pode repetir.",
        )
        parser.add_argument(
            "--razao-pdf", type=Path, help="Razão da conta bancária (PDF do Domínio)."
        )
        parser.add_argument(
            "--razao-csv", type=Path, help="Razão da conta bancária no contrato ledger-csv-v1."
        )
        parser.add_argument(
            "--aba-sem-extrato",
            action="append",
            default=[],
            help="Aba do caixa sem extrato (ex.: CAIXA em dinheiro); pode repetir.",
        )
        parser.add_argument(
            "--receber-referencia", type=Path, help="Posição a receber do mês (.xls)."
        )
        parser.add_argument("--pagar-referencia", type=Path, help="Posição a pagar do mês (.xls).")
        parser.add_argument(
            "--cnpj", help="CNPJ esperado da empresa (14 dígitos), conferido nas posições."
        )
        parser.add_argument(
            "--saida", type=Path, required=True, help="Pasta privada para os relatórios."
        )

    def handle(self, *args: Any, **options: Any) -> None:
        from apps.hub.multisource.scanned_documents import MAX_SCAN_BYTES
        from apps.hub.multisource.service import SimulationSources, run_simulation

        dominio = options["fontes_dominio"]
        if (options["extrato"] is None) == (dominio is None):
            raise CommandError("Informe --extrato ou --fontes-dominio (um dos dois).")
        position_files = ("receber", "pagar", "receber_referencia", "pagar_referencia")
        if dominio is not None and any(options[name] for name in position_files):
            raise CommandError("Com --fontes-dominio, as posições vêm do Domínio; tire os .xls.")
        statement = _read(options["extrato"]) or b""
        if options["razao_pdf"] and options["razao_csv"]:
            raise CommandError("Informe o Razão em PDF ou em CSV, não os dois.")
        if options["aba_sem_extrato"] and not options["caixa"]:
            raise CommandError("--aba-sem-extrato exige --caixa.")
        if options["empresa_teste"] is not None and (
            options["conta_banco"] is None or options["plano_contas"] is None
        ):
            raise CommandError("--empresa-teste exige --conta-banco e --plano-contas.")
        if (
            options["empresa_teste"] is not None
            and options["empresa_teste"] == options["plano_empresa"]
        ):
            raise CommandError("A empresa de teste não pode ser a empresa do plano (D-443).")
        documents = []
        for path in options["documentos"]:
            content = _read(path, MAX_SCAN_BYTES)
            assert content is not None
            documents.append((path.name, content))
        from_dominio = (
            _dominio_sources(dominio, options["cnpj"] or "", options["conta_banco"])
            if dominio
            else {}
        )
        sources = SimulationSources(
            statement=statement,
            collection=_read(options["francesinha"]),
            receivables=_read(options["receber"]),
            payables=_read(options["pagar"]),
            cashbook=_read(options["caixa"]),
            cashbook_sheet=options["aba"],
            cash_sheets=options["aba_sem_extrato"],
            reference_receivables=_read(options["receber_referencia"]),
            reference_payables=_read(options["pagar_referencia"]),
            investment=_read(options["aplicacao"]),
            ledger_pdf=_read(options["razao_pdf"]),
            ledger_csv=_read(options["razao_csv"]),
            documents=documents,
            tax_id=options["cnpj"] or "",
            loans=[_read(path) or b"" for path in options["emprestimo"]],
            chart=_chart(options),
            cards=[_read(path) or b"" for path in options["fatura_cartao"]],
            **from_dominio,
            test_company=options["empresa_teste"],
            plan_company=options["plano_empresa"],
            bank_account=options["conta_banco"],
        )
        try:
            output = run_simulation(sources)
        except MultisourceError as exc:
            raise CommandError(str(exc)) from exc
        target_dir: Path = options["saida"]
        target_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        for name, content in output.reports.items():
            target = target_dir / name
            if isinstance(content, bytes):
                target.write_bytes(content)  # planilha da posição (D-417)
            else:
                target.write_text(content, encoding="utf-8")
            target.chmod(0o600)
        result = output.result
        self.stdout.write(
            f"{len(result.lines)} movimentos: {result.automatic_share:.1%} automático, "
            f"{result.identified_share:.1%} identificados. Relatórios em {target_dir}"
        )

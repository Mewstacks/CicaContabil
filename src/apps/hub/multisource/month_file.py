"""Arquivo do mês para uma empresa de teste do Domínio — D-443 fase B, PC-33.

O mês inteiro como o CICA lançaria: o lançamento do banco de cada movimento (contas sugeridas,
D-420/D-438/D-442), as baixas da prévia (D-421) e a outra ponta das naturezas com conta de
passagem (D-438). Destino só de teste: nunca a empresa do plano, sem CNPJ no cabeçalho e sem a
trava “Razão recebido” da D-393. O que não tem conta única fica fora, num CSV com o motivo.
"""

from __future__ import annotations

import csv
import io
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from typing import Any

from apps.hub.multisource.common import MultisourceError, money
from apps.hub.multisource.matching import FLAGGED, SimulationResult
from apps.hub.multisource.planned_entries import ALREADY, READY, PlannedEntry
from apps.hub.multisource.suggested_accounts import TAB_ACCOUNTS, Chart

BANK = "lançamento do banco"
SETTLEMENT = "baixa"
OTHER_SIDE = "outra ponta da natureza"


@dataclass(frozen=True)
class FileRow:
    occurred_on: date
    history: str
    debit: int
    credit: int
    amount_cents: int
    kind: str
    origin: str
    # D-471: (conta, índice) do movimento; separa dois movimentos iguais no mesmo dia.
    line: tuple[str, int] = ("", -1)


@dataclass(frozen=True)
class LeftOut:
    occurred_on: date
    history: str
    amount_cents: int
    kind: str
    origin: str
    reason: str


@dataclass
class MonthFile:
    rows: list[FileRow]
    left_out: list[LeftOut]


def _single(accounts: tuple[Any, ...] | list[Any]) -> int | None:
    return int(accounts[0].code) if len(accounts) == 1 else None


def _own_account(
    line_account: str,
    bank_account: int,
    chart: Chart,
    own_accounts: dict[str, tuple[int | None, bool]] | None = None,
) -> int | None:
    """Conta do extrato pelo código informado; aba do caixa pelo nome da aba (D-415); extrato de
    outra conta da empresa pela conta contábil dela (D-493 item 2)."""
    if line_account == "extrato":
        return bank_account
    if own_accounts and line_account in own_accounts and own_accounts[line_account][0]:
        return own_accounts[line_account][0]
    name = TAB_ACCOUNTS.get(line_account.upper(), line_account.upper())
    return _single(chart.named(name))


def _code(text: str) -> int | None:
    """Conta única da prévia ("8 BANCO SICREDI"); várias ("a | b") ou nenhuma: None."""
    if not text or " | " in text:
        return None
    head = text.split(" ", 1)[0]
    return int(head) if head.isdigit() else None


def _part_account(
    line: Any,
    part: Any,
    suggestions: Any,
    own_accounts: dict[str, tuple[int | None, bool]] | None = None,
) -> tuple[int | None, str]:
    """Conta do lado do banco da parte. Nas abas sem extrato (dinheiro), título vai direto contra o
    cliente/fornecedor: COBRANÇA e PAGAMENTO DE FORNECEDORES são passagem só do banco (D-443)."""
    found = suggestions.for_part(part)
    role = "banco"
    other_bank = bool(own_accounts) and not own_accounts.get(line.bank.account, (None, True))[1]
    if (
        line.bank.account != "extrato"
        and not other_bank
        and part.kind in ("receivable", "payable", "interest")
    ):
        role = "baixa"
    chosen = [s for s in found if s.role == role]
    account = _single(chosen[0].accounts) if chosen else None
    if account is not None:
        return account, ""
    what = "cliente/fornecedor" if role == "baixa" else "lado do banco"
    state = "a escolher" if chosen and chosen[0].accounts else "não sugerida"
    return None, f"{part.label}: conta do {what} {state}"


def build_month_file(
    result: SimulationResult,
    suggestions: Any,
    chart: Chart,
    planned: list[PlannedEntry],
    *,
    bank_account: int,
    include_already: bool = True,
    own_accounts: dict[str, tuple[int | None, bool]] | None = None,
) -> MonthFile:
    """`include_already`: na empresa de teste (fase B) entram também as baixas que a contadora já
    fez à mão na real; no lançamento real (fase C) elas ficam fora, para não baixar duas vezes."""
    rows: list[FileRow] = []
    left: list[LeftOut] = []
    launched: set[tuple[str, int]] = set()  # movimentos com lançamento do banco no arquivo
    for line in result.lines:
        bank = line.bank
        origin = f"{bank.account} {bank.occurred_on:%d/%m/%Y} {money(bank.amount_cents)}"
        history = bank.description

        def out(reason: str, *, bank: Any = bank, origin: str = origin) -> None:
            left.append(
                LeftOut(
                    bank.occurred_on, bank.description, abs(bank.amount_cents), BANK, origin, reason
                )
            )

        if line.status == FLAGGED:
            out("movimento sinalizado para a contadora")
            continue
        own = _own_account(bank.account, bank_account, chart, own_accounts)
        if own is None:
            out("conta da aba do caixa não achada no plano")
            continue
        by_account: dict[int, int] = defaultdict(int)
        other_sides: list[FileRow] = []
        missing = ""
        skipped_transfer = False
        for part in line.parts:
            if part.kind == "transfer" and bank.amount_cents > 0:
                skipped_transfer = True  # sai pelo lado que paga (D-443 item 1)
                continue
            account, missing = _part_account(line, part, suggestions, own_accounts)
            if account is None:
                break
            by_account[account] += part.amount_cents
            if part.kind == "nature":
                baixa = [s for s in suggestions.for_part(part) if s.role == "baixa"]
                other = _single(baixa[0].accounts) if baixa else None
                if baixa and other is None:
                    missing = f"{part.label}: outra ponta da natureza a escolher"
                    break
                if other is not None:
                    debit, credit = (other, account) if bank.amount_cents < 0 else (account, other)
                    other_sides.append(
                        FileRow(
                            bank.occurred_on,
                            f"{part.label} — {history}",
                            debit,
                            credit,
                            part.amount_cents,
                            OTHER_SIDE,
                            origin,
                            (bank.account, bank.index),
                        )
                    )
        if missing:
            out(missing)
            continue
        if skipped_transfer and not by_account:
            continue
        explained = sum(by_account.values())
        if not by_account or explained != abs(bank.amount_cents):
            out(f"partes somam {money(explained)}, o movimento tem {money(abs(bank.amount_cents))}")
            continue
        for account, cents in sorted(by_account.items()):
            debit, credit = (own, account) if bank.amount_cents > 0 else (account, own)
            rows.append(
                FileRow(
                    bank.occurred_on,
                    history,
                    debit,
                    credit,
                    cents,
                    BANK,
                    origin,
                    (bank.account, bank.index),
                )
            )
        rows.extend(other_sides)
        launched.add((bank.account, bank.index))
    for entry in planned:
        bank_page = (
            entry.line_key[0] == "extrato"
            or not (own_accounts or {}).get(entry.line_key[0], (None, True))[1]
        )
        if not bank_page and entry.line_key in launched:
            continue  # dinheiro: o título já foi direto contra o cliente/fornecedor
        debit, credit = _code(entry.debit), _code(entry.credit)
        reason = entry.situation
        if entry.line_key not in launched:
            reason = "lançamento do banco deste movimento ficou fora do arquivo"
        elif (
            entry.situation in ((READY, ALREADY) if include_already else (READY,))
            and debit is not None
            and credit is not None
        ):
            rows.append(
                FileRow(
                    entry.occurred_on,
                    entry.history,
                    debit,
                    credit,
                    entry.amount_cents,
                    SETTLEMENT,
                    entry.origin,
                    entry.line_key,
                )
            )
            continue
        left.append(
            LeftOut(
                entry.occurred_on,
                entry.history,
                entry.amount_cents,
                SETTLEMENT,
                entry.origin,
                reason,
            )
        )
    rows.sort(key=lambda r: (r.occurred_on, r.origin, r.kind != BANK, r.amount_cents, r.debit))
    left.sort(key=lambda r: (r.occurred_on, r.origin))
    return MonthFile(rows, left)


def render_month_txt(month: MonthFile, *, test_company: int, plan_company: int) -> bytes:
    if test_company == plan_company:
        raise MultisourceError(
            "A empresa de teste não pode ser a empresa do plano: o arquivo é só para teste (D-443)."
        )
    from apps.hub.reconciliation_service import ReconciliationError, render_lote19_rows

    try:
        return render_lote19_rows(
            test_company,
            "",  # sem CNPJ: destino de teste
            [
                (r.occurred_on, r.history, str(r.debit), str(r.credit), r.amount_cents)
                for r in month.rows
            ],
        )
    except ReconciliationError as exc:
        raise MultisourceError(str(exc)) from exc


def render_month_csv(month: MonthFile) -> str:
    out = io.StringIO()
    writer = csv.writer(out, delimiter=";")
    writer.writerow(
        [
            "no_arquivo",
            "data",
            "tipo",
            "historico",
            "debito",
            "credito",
            "valor",
            "movimento_do_banco",
            "motivo",
        ]
    )
    for r in month.rows:
        writer.writerow(
            [
                "sim",
                f"{r.occurred_on:%d/%m/%Y}",
                r.kind,
                r.history,
                r.debit,
                r.credit,
                money(r.amount_cents),
                r.origin,
                "",
            ]
        )
    for x in month.left_out:
        writer.writerow(
            [
                "não",
                f"{x.occurred_on:%d/%m/%Y}",
                x.kind,
                x.history,
                "",
                "",
                money(x.amount_cents),
                x.origin,
                x.reason,
            ]
        )
    return out.getvalue()


def month_summary(month: MonthFile, *, test_company: int) -> list[str]:
    def count(kind: str) -> tuple[int, str]:
        rows = [r for r in month.rows if r.kind == kind]
        return len(rows), money(sum(r.amount_cents for r in rows))

    out_bank = [x for x in month.left_out if x.kind == BANK]
    out_settle = [x for x in month.left_out if x.kind == SETTLEMENT]
    lines = [
        "",
        f"## Arquivo para a empresa de teste {test_company} (D-443, fase B)",
        "",
        "Lote 19 só para importar numa empresa de teste com o mesmo plano; nunca na empresa real.",
        "",
    ]
    for kind in (BANK, SETTLEMENT, OTHER_SIDE):
        n, total = count(kind)
        lines.append(f"- No arquivo, {kind}: {n} · {total}")
    lines += [
        f"- Fora do arquivo, movimentos do banco: {len(out_bank)} · "
        f"{money(sum(x.amount_cents for x in out_bank))}",
        f"- Fora do arquivo, baixas: {len(out_settle)} · "
        f"{money(sum(x.amount_cents for x in out_settle))}",
        "- O motivo de cada item fora está em `lancamentos-empresa-teste.csv`.",
    ]
    return lines

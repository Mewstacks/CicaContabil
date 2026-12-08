"""D-467: caixa do cliente em qualquer formato e abas descobertas sozinhas. Sem chamada real."""

from __future__ import annotations

import io
import json
from datetime import date, datetime

import pytest
from django.core.cache import cache
from openpyxl import Workbook

from apps.hub.depara_ai_auto import DeparaAiUnavailable
from apps.hub.multisource import scanned_ai
from apps.hub.multisource.cashbook_ai import column_map, read_layout, sample
from apps.hub.multisource.client_cashbook import (
    ColumnMap,
    parse_mapped_sheet,
    read_client_cashbook,
    split_accounts,
    workbook_rows,
)
from apps.hub.multisource.common import MultisourceError
from apps.hub.multisource.matching import BankLine
from apps.hub.multisource.service import SimulationSources, run_simulation
from apps.intelligence.models import EgressAudit

D = date(2026, 10, 1)


def _book(sheets: dict[str, list[list[object]]]) -> bytes:
    book = Workbook()
    book.remove(book.active)
    for name, rows in sheets.items():
        sheet = book.create_sheet(name)
        for row in rows:
            sheet.append(row)
    stream = io.BytesIO()
    book.save(stream)
    return stream.getvalue()


# Formato de outro cliente: título, cabeçalho na 3ª linha, valor único com coluna D/C.
FREE_ROWS: list[list[object]] = [
    ["Controle financeiro - Banco do Povo", None, None, None],
    [None, None, None, None],
    ["Dt. pagto", "Descrição", "Tipo", "Valor (R$)"],
    [datetime(2026, 10, 1), "Saldo inicial", "C", 1000],
    [datetime(2026, 10, 2), "Recebimento cliente X NF 120", "C", "1.500,00"],
    [None, "parcela 1", None, None],
    ["03/10/2026", "Pagamento fornecedor Y", "D", 250.5],
    [datetime(2026, 10, 5), "Tarifa", "D", "12,90"],
    [None, "TOTAL", None, "1.236,60"],
]
FREE_MAP = ColumnMap(header_row=3, date=0, history=(1,), amount=3, kind=2, outflow_words=("D",))


def test_mapped_sheet_reads_single_amount_with_kind_column():
    sheet = parse_mapped_sheet("BANCO", FREE_ROWS, FREE_MAP)
    assert not isinstance(sheet, str)
    assert sheet.opening_cents == 100000
    assert [(line.occurred_on.day, line.amount_cents) for line in sheet.lines] == [
        (2, 150000),
        (3, -25050),
        (5, -1290),
    ]
    assert sheet.lines[0].history == "Recebimento cliente X NF 120 parcela 1"
    assert str(sheet.lines[0].refs[0]) == "NF 120"


def test_mapped_sheet_with_signed_amount_and_two_columns():
    signed = [["Data", "Hist", "Valor"], [D, "Entrada", 10], [D, "Saida", -4]]
    sheet = parse_mapped_sheet("X", signed, ColumnMap(1, 0, (1,), amount=2))
    assert [line.amount_cents for line in sheet.lines] == [1000, -400]
    two = [["Quando", "O quê", "Créd", "Déb"], ["01/10/26", "a", "5,00", None], [D, "b", None, 3]]
    sheet = parse_mapped_sheet("Y", two, ColumnMap(1, 0, (1,), inflow=2, outflow=3))
    assert [line.amount_cents for line in sheet.lines] == [500, -300]


def test_mapped_sheet_is_refused_when_the_map_does_not_hold():
    wrong = ColumnMap(header_row=3, date=1, history=(0,), amount=2)  # colunas trocadas
    reason = parse_mapped_sheet("BANCO", FREE_ROWS, wrong)
    assert isinstance(reason, str) and "BANCO" in reason


def test_free_layout_needs_the_layout_reader():
    content = _book({"Banco do Povo": FREE_ROWS})
    with pytest.raises(MultisourceError, match="IA está desligada"):
        read_client_cashbook(content)
    calls = []

    def reader(name, rows):
        calls.append(name)
        return FREE_MAP

    book = read_client_cashbook(content, reader)
    assert calls == ["Banco do Povo"] and len(book.sheets[0].lines) == 3
    assert "formato que a IA reconheceu" in book.notes[0]


def test_fixed_layout_does_not_call_the_reader_and_summary_tabs_are_skipped():
    fixed = [["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"], [D, "VENDA", 10, None]]
    content = _book({"SICREDI": fixed, "Resumo": [["Total do mês", 10]]})
    seen = []

    def reader(name, rows):
        seen.append(name)
        return None  # a IA disse que não é aba de movimentos

    book = read_client_cashbook(content, reader)
    assert seen == ["Resumo"] and [s.name for s in book.sheets] == ["SICREDI"]
    assert book.notes == ()


def test_reader_failure_keeps_the_other_tabs_and_says_why():
    fixed = [["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA"], [D, "VENDA", 10, None]]
    content = _book({"SICREDI": fixed, "Outra": FREE_ROWS, "Mais": FREE_ROWS})

    def capped(name, rows):
        raise DeparaAiUnavailable("teto de gasto da IA atingido")

    book = read_client_cashbook(content, capped)
    assert [s.name for s in book.sheets] == ["SICREDI"]
    assert all("teto de gasto" in note for note in book.notes) and len(book.notes) == 2


def test_invalid_xls_is_reported():
    with pytest.raises(MultisourceError, match=r"\.xls ilegível"):
        workbook_rows(b"\xd0\xcf\x11\xe0" + b"0" * 40)


def _bank(*items: tuple[int, int]) -> list[BankLine]:
    return [BankLine(i, date(2026, 10, day), cents, "x") for i, (day, cents) in enumerate(items, 1)]


def _sheet_book(sheets: dict[str, list[tuple[int, int]]]):
    rows = {
        name: [["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA"]]
        + [
            [date(2026, 10, day), "MOV", cents / 100 if cents > 0 else None, None]
            if cents > 0
            else [date(2026, 10, day), "MOV", None, -cents / 100]
            for day, cents in lines
        ]
        for name, lines in sheets.items()
    }
    return read_client_cashbook(_book(rows))


def test_bank_tab_is_the_one_that_matches_the_statement():
    bank = _bank((1, -30000), (2, 15000), (4, -1290), (6, 9999))
    book = _sheet_book(
        {
            "CAIXA": [(1, 30000), (3, -5000)],  # saque que entrou no caixa
            "BANCO PRINCIPAL": [(1, -10000), (1, -20000), (3, 15000), (4, -1290)],
            "CEF": [(9, 700)],
        }
    )
    main, others, notes = split_accounts(book, bank)
    assert main.name == "BANCO PRINCIPAL"  # folha desdobrada no caixa e data 1 dia depois contam
    assert [s.name for s in others] == ["CAIXA", "CEF"]
    assert "BANCO PRINCIPAL corresponde ao extrato" in notes[0]


def test_no_matching_tab_leaves_the_cashbook_out():
    bank = _bank((1, -30000), (2, 15000), (4, -1290))
    book = _sheet_book({"CAIXA": [(1, 999)], "OUTRA": [(2, 15000), (8, 777)]})
    main, others, notes = split_accounts(book, bank)
    assert main is None and others == [] and "ficou de fora" in notes[0]
    tied = _sheet_book({"A": [(2, 15000), (4, -1290)], "B": [(2, 15000), (4, -1290)]})
    assert split_accounts(tied, _bank((2, 15000), (4, -1290)))[0] is None


def test_simulation_splits_tabs_without_being_told():
    bank = _bank((1, -30000), (2, 15000), (4, -1290))
    content = _book(
        {
            "CAIXA": [["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA"], [D, "SAQUE", 300, None]],
            "BANCO": [
                ["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA"],
                [D, "SAQUE PARA CAIXA", None, 300],
                [date(2026, 10, 2), "RECEBIDO", 150, None],
                [date(2026, 10, 4), "TARIFA", None, 12.9],
            ],
        }
    )
    output = run_simulation(
        SimulationSources(statement=b"", bank_lines=bank, period_start=D, cashbook=content)
    )
    assert any("BANCO corresponde ao extrato" in w for w in output.result.warnings)
    assert any("sem extrato: CAIXA" in w for w in output.result.warnings)


def test_column_map_from_the_answer():
    answer = {
        "movimentos": True,
        "linha_cabecalho": 3,
        "data": "A",
        "historico": ["B"],
        "entrada": None,
        "saida": None,
        "valor_unico": "D",
        "coluna_tipo": "C",
        "textos_de_saida": ["D"],
        "valor_positivo_e_saida": False,
        "saldo": None,
    }
    assert column_map(answer, 3) == FREE_MAP
    assert column_map({**answer, "movimentos": False}, 3) is None
    assert isinstance(column_map({**answer, "data": None}, 3), str)
    assert isinstance(column_map({**answer, "valor_unico": None}, 3), str)


def test_sample_is_small_and_keeps_row_numbers():
    rows = [[None]] + [[f"linha {n}", "x" * 80] + [1] * 20 for n in range(60)]
    picked = sample(rows)
    assert len(picked) == 25 and picked[0][0] == 2
    assert len(picked[0][1]) == 12 and len(picked[0][1][1]) == 40


@pytest.mark.django_db
def test_read_layout_uses_the_d395_cap_audit_and_cache(organization, settings, monkeypatch):
    cache.clear()
    settings.CICA_DEPARA_AI_DAILY_CENTS = 100
    answer = {
        "movimentos": True,
        "linha_cabecalho": 3,
        "data": "A",
        "historico": ["B"],
        "entrada": None,
        "saida": None,
        "valor_unico": "D",
        "coluna_tipo": "C",
        "textos_de_saida": ["D"],
        "valor_positivo_e_saida": False,
        "saldo": None,
    }
    sent = []

    def fake_post(payload):
        sent.append(payload)
        content = [{"type": "text", "text": json.dumps(answer)}]
        usage = {"input_tokens": 900, "output_tokens": 60}
        return {"stop_reason": "end_turn", "content": content, "usage": usage}, 200, "req-1"

    monkeypatch.setattr(scanned_ai, "_post", fake_post)
    assert read_layout("Banco do Povo", FREE_ROWS, organization=organization) == FREE_MAP
    prompt = sent[0]["messages"][0]["content"]
    assert "Aba “Banco do Povo”" in prompt and "3: A=Dt. pagto | B=Descrição" in prompt
    audit = EgressAudit.objects.get()
    assert audit.purpose == "depara_auto" and audit.call_state == "succeeded"
    # Mês seguinte, mesmo formato com outras linhas e o cabeçalho noutra posição: sem IA.
    later = [["Outro título"], *FREE_ROWS[2:3], [D, "Venda", "C", 10]]
    mapping = read_layout("Banco do Povo NOV", later, organization=organization)
    assert len(sent) == 1 and mapping.header_row == 2 and mapping.amount == 3
    settings.CICA_DEPARA_AI_DAILY_CENTS = 0
    with pytest.raises(DeparaAiUnavailable, match="teto"):
        read_layout("Outra", [["a", "b"], [1, 2]], organization=organization)

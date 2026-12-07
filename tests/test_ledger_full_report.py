"""D-460: Razão completo do Domínio (várias contas) no fechamento do mês. Dados sintéticos."""

from __future__ import annotations

from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from reportlab.pdfgen.canvas import Canvas

from apps.hub import ledger_evidence
from apps.hub.ledger_evidence import LedgerEvidenceError, read_dominio_ledger_pdf
from test_ledger_evidence import COMPANY, HEIGHT, WIDTH, ledger_pdf, money
from test_multisource_screen import URL, payload, screen  # noqa: F401 - fixture

STEP = 20
FIRST_TOP = 95
LAST_TOP = 790


def full_report(accounts, *, rows_per_page=None):
    """Razão com várias contas, no fluxo do Domínio: cada conta começa numa linha “Conta:”
    no corpo da folha e termina no “Total da conta:”, sem quebrar página entre contas."""
    items = []
    for code, name, opening, rows in accounts:
        items.append((code, name, "account", None))
        items.append((code, name, "opening", opening))
        previous = opening
        for row in rows:
            previous += row.get("debit", 0) - row.get("credit", 0)
            items.append((code, name, "row", {**row, "balance": previous}))
        debit = sum(r.get("debit", 0) for r in rows)
        credit = sum(r.get("credit", 0) for r in rows)
        items.append((code, name, "total", (debit, credit)))
    stream = BytesIO()
    canvas = Canvas(stream, pagesize=(WIDTH, HEIGHT))
    page, top, entry, per_page = 0, LAST_TOP + 1, 100000, 0
    for code, name, kind, value in items:
        if top > LAST_TOP or (rows_per_page and per_page >= rows_per_page and kind == "row"):
            if page:
                canvas.showPage()
            page += 1
            top, per_page = FIRST_TOP, 0
            canvas.setFont("Helvetica", 7)
            for x, head_top, text in [
                (0, 10, f"Empresa: {COMPANY}"),
                (465, 10, f"Folha: {page:04}"),
                (0, 22, "C.N.P.J.: 00.000.000/0001-00"),
                (0, 32, "Período: 01/09/2026 - 30/09/2026"),
                (264, 50, "RAZÃO"),
                (0, 70, "Data"),
                (46, 70, "Número Histórico"),
                (315, 70, "Cta.C.Part."),
                (381, 70, "Débito"),
                (438, 70, "Crédito"),
                (495, 70, "Saldo-Exercício"),
                (0, 80, f"Conta: {code} - 1.1.{code} {name}"),
            ]:
                canvas.drawString(x, HEIGHT - head_top, text)
        y = HEIGHT - top
        if kind == "account":
            canvas.drawString(0, y, f"Conta: {code} 1.1.{code} {name}")
        elif kind == "opening":
            canvas.drawString(79, y, "SALDO ANTERIOR")
            canvas.drawRightString(554, y, money(value, balance=True))
        elif kind == "row":
            entry += 1
            per_page += 1
            canvas.drawString(0, y, value.get("date", "01/09/2026"))
            canvas.drawRightString(75, y, str(entry))
            canvas.drawString(79, y - 9, "Historico sintetico")
            canvas.drawRightString(355, y, "9")
            if value.get("debit"):
                canvas.drawRightString(406, y, money(value["debit"]))
            if value.get("credit"):
                canvas.drawRightString(466, y, money(value["credit"]))
            canvas.drawRightString(554, y, money(value["balance"], balance=True))
        else:
            canvas.drawString(257, y, "Total da conta:")
            canvas.drawRightString(406, y, money(value[0]))
            canvas.drawRightString(466, y, money(value[1]))
        top += STEP
    canvas.showPage()
    canvas.save()
    return stream.getvalue()


CASH = ("1", "CAIXA SINTETICO", 5000, [{"debit": 100}, {"credit": 50}])
BANK = (
    "8",
    "BANCO SINTETICO",
    0,
    [{"debit": 10000 + i} if i % 2 else {"credit": 300 + i} for i in range(50)],
)
FUND = ("13", "APLICACAO SINTETICA", 9000, [{"debit": 700}])


def test_reads_only_the_bank_account_from_a_full_report():
    content = full_report([CASH, BANK, FUND])
    report = read_dominio_ledger_pdf(content, "8")
    assert (report.ledger_code, report.ledger_name) == ("8", "BANCO SINTETICO")
    assert len(report.lines) == 50 and report.opening_cents == 0
    assert report.closing_cents == sum(r.get("debit", 0) - r.get("credit", 0) for r in BANK[3])
    assert len({line.reference["page"] for line in report.lines}) > 1  # a conta cruza folhas
    other = read_dominio_ledger_pdf(content, "13")
    assert other.ledger_code == "13" and other.opening_cents == 9000 and len(other.lines) == 1


def test_bank_account_that_starts_a_page_is_read_too():
    content = full_report([CASH, BANK, FUND], rows_per_page=2)
    assert len(read_dominio_ledger_pdf(content, "8").lines) == 50


@pytest.mark.parametrize(
    ("code", "message"),
    [
        (None, "Razão com várias contas: informe a conta contábil do banco do extrato."),
        ("99", "Razão: a conta 99 não está no arquivo enviado."),
    ],
)
def test_full_report_needs_an_account_that_is_in_it(code, message):
    with pytest.raises(LedgerEvidenceError) as error:
        read_dominio_ledger_pdf(full_report([CASH, BANK]), code)
    assert str(error.value) == message


def test_single_account_report_keeps_working_and_refuses_another_account():
    assert len(read_dominio_ledger_pdf(ledger_pdf(), "8").lines) == 2
    assert len(read_dominio_ledger_pdf(ledger_pdf()).lines) == 2
    with pytest.raises(LedgerEvidenceError, match="o arquivo é da conta 8, não da conta 5"):
        read_dominio_ledger_pdf(ledger_pdf(), "5")


def test_account_split_in_two_places_is_refused():
    content = full_report([BANK, CASH, BANK])
    with pytest.raises(LedgerEvidenceError, match="aparece em trechos separados"):
        read_dominio_ledger_pdf(content, "8")


@pytest.mark.django_db
def test_screen_reads_the_razao_of_the_bank_account_typed(screen, monkeypatch):  # noqa: F811
    seen = []

    def fake(content, account_code=None):
        seen.append(account_code)
        raise LedgerEvidenceError("Razão sintético recusado.")

    monkeypatch.setattr(ledger_evidence, "read_dominio_ledger_pdf", fake)
    data = payload(
        screen["company"],
        ledger=SimpleUploadedFile("razao.pdf", b"%PDF", "application/pdf"),
        bank_account="8",
    )
    response = screen["client"].post(reverse(URL), data)
    assert "Razão sintético recusado." in response.content.decode()
    assert seen == ["8"]

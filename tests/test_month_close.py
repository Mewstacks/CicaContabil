"""Fase C: fechamento do mês lançado na empresa real a partir da data de corte (D-445). Fictício."""

from __future__ import annotations

import csv
import io
from datetime import date
from types import SimpleNamespace

import pytest
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_multisource_matching import inst, position

from apps.audit.models import AuditEvent
from apps.hub.ledger_import import LEDGER_COLUMNS
from apps.hub.models import JournalEntry, LedgerAccount, MonthCloseRun, MonthCloseSource
from apps.hub.month_close import (
    POSTED_ACTION,
    MonthCloseError,
    active,
    carried_position,
    cutover,
    post_month_close,
    purge_expired_sources,
    undo_month_close,
)
from apps.hub.multisource.month_file import BANK, SETTLEMENT, FileRow, MonthFile
from apps.hub.multisource.service import carry_position
from apps.hub.multisource.title_position import RECEIVABLE
from apps.hub.reconciliation_service import create_source_file, process_run

pytestmark = pytest.mark.django_db
D15 = date(2026, 10, 15)
OCT, NOV = date(2026, 10, 1), date(2026, 11, 1)


@pytest.fixture
def office(setup, settings):  # noqa: F811
    org, company, account = setup["org"], setup["company"], setup["account"]
    account.ledger_code = "8"
    account.save(update_fields=["ledger_code"])
    for code in ("8", "9", "4", "1", "500", "227"):
        LedgerAccount.objects.create(
            organization=org, company=company, code=code, name=f"Conta {code}"
        )
    settings.CICA_MONTH_CLOSE_CUTOVER = [f"{company.pk}=2026-10"]
    _october(setup)
    return setup


def _october(setup):  # noqa: F811
    """Extrato: recebimento 50,00 (sem lançamento) e tarifa 43,22 (já no Razão)."""
    org, company, account = setup["org"], setup["company"], setup["account"]
    ofx = (
        "OFXHEADER:100\n<OFX><BANKID>748<ACCTID>123<BANKTRANLIST>"
        "<STMTTRN><DTPOSTED>20261015<TRNAMT>50.00<FITID>c-1<MEMO>LIQ COBRANCA</STMTTRN>"
        "<STMTTRN><DTPOSTED>20261015<TRNAMT>-43.22<FITID>c-2<MEMO>TARIFA</STMTTRN>"
        "</BANKTRANLIST></OFX>"
    )
    _source, run, _ = create_source_file(
        organization=org,
        company=company,
        financial_account=account,
        filename="extrato-c.ofx",
        content=ofx.encode(),
        origin="bank_statement",
    )
    process_run(str(run.pk))
    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(LEDGER_COLUMNS)
    common = ["razao-c-1", "bank", "2026-10-15", "Razão TARIFA"]
    writer.writerow([*common, "8", "credit", 4322, "outflow", ""])
    writer.writerow([common[0], "other", *common[2:], "227", "debit", 4322, "", ""])
    _ledger, run, _ = create_source_file(
        organization=org,
        company=company,
        financial_account=account,
        filename="razao-c.csv",
        content=output.getvalue().encode(),
        origin="accounting",
    )
    process_run(str(run.pk))


def _month_file():
    origin_receipt, origin_fee = "extrato 15/10/2026 50,00", "extrato 15/10/2026 -43,22"
    return MonthFile(
        rows=[
            FileRow(D15, "LIQ COBRANCA", 8, 9, 5000, BANK, origin_receipt),
            FileRow(
                D15, "Baixa NF 1 parc. 1/1 — CLIENTE", 9, 500, 5000, SETTLEMENT, origin_receipt
            ),
            FileRow(D15, "TARIFA", 227, 8, 4322, BANK, origin_fee),
            FileRow(D15, "RECEB NF 2", 1, 500, 1000, BANK, "CAIXA 15/10/2026 10,00"),
        ],
        left_out=[],
    )


def _output(closing=None):
    closing = closing or {(RECEIVABLE, "1", "1", 1): 0, (RECEIVABLE, "1", "2", 1): 7000}
    return SimpleNamespace(result=SimpleNamespace(closing=closing, automatic_share=0.7))


def _post(office, month=OCT, **kwargs):
    return post_month_close(
        company=office["company"],
        month=month,
        output=_output(),
        month_file=_month_file(),
        bank_account=8,
        actor=office["user"],
        **kwargs,
    )


def test_cutover_is_empty_by_default_and_read_per_company(office, settings):
    company = office["company"]
    assert cutover(company) == OCT and active(company, OCT) and active(company, NOV)
    assert not active(company, date(2026, 9, 1))
    settings.CICA_MONTH_CLOSE_CUTOVER = []
    assert cutover(company) is None and not active(company, OCT)
    with pytest.raises(MonthCloseError, match="ainda não tem data de corte"):
        _post(office)


def test_posting_links_the_movement_skips_the_ledger_and_keeps_position_and_sources(office):
    run = _post(office, sources=[("francesinha", "francesinha.pdf", b"%PDF-ficticio")])
    entries = JournalEntry.objects.filter(pk__in=run.entry_ids).order_by("occurred_on", "history")
    assert {e.state for e in entries} == {JournalEntry.State.APPROVED}
    assert {e.purpose for e in entries} == {"month_close"}
    # Recebimento (ligado ao movimento do extrato), baixa e dinheiro; a tarifa já está no Razão.
    assert len(run.entry_ids) == 3
    assert run.summary["skipped"] == [
        ["extrato 15/10/2026 -43,22", "parecido com um lançamento do Razão"]
    ]
    receipt = entries.get(history="LIQ COBRANCA")
    assert receipt.movement is not None and receipt.movement.amount_cents in (5000, -5000)
    assert sorted(
        (line.side, line.account_code, line.amount_cents) for line in receipt.lines.all()
    ) == [("credit", "9", 5000), ("debit", "8", 5000)]
    assert run.closing_position == [[RECEIVABLE, "1", "1", 1, 0], [RECEIVABLE, "1", "2", 1, 7000]]
    [source] = MonthCloseSource.objects.filter(run=run)
    assert source.retain_until == date(2031, 12, 31) and source.size_bytes == 13
    assert AuditEvent.objects.filter(action=POSTED_ACTION).count() == 1
    assert carried_position(office["company"], NOV) == {
        (RECEIVABLE, "1", "1", 1): 0,
        (RECEIVABLE, "1", "2", 1): 7000,
    }


def test_one_close_per_month_undo_and_continuity(office):
    run = _post(office)
    with pytest.raises(MonthCloseError, match="já foi gerado"):
        _post(office)
    with pytest.raises(MonthCloseError, match="Lance antes o mês anterior"):
        _post(office, month=date(2026, 12, 1))
    undo_month_close(run=run, actor=office["user"])
    run.refresh_from_db()
    assert run.state == MonthCloseRun.State.UNDONE
    assert set(
        JournalEntry.objects.filter(pk__in=run.entry_ids).values_list("state", flat=True)
    ) == {JournalEntry.State.INVALID}
    again = _post(office)  # o movimento ligado ao lançamento desfeito volta a poder ser lançado
    assert len(again.entry_ids) == 3
    JournalEntry.objects.filter(pk=again.entry_ids[0]).update(state=JournalEntry.State.EXPORTED)
    with pytest.raises(MonthCloseError, match="já foi exportada"):
        undo_month_close(run=again, actor=office["user"])


def test_month_without_ledger_read_is_refused(office):
    with pytest.raises(MonthCloseError, match="Lance antes o mês anterior"):
        _post(office, month=NOV)  # a continuidade da carteira vem primeiro
    run = _post(office)
    assert run.state == MonthCloseRun.State.POSTED
    with pytest.raises(MonthCloseError, match="Busque o Razão do mês"):
        _post(office, month=NOV)  # outubro lançado, mas o Razão de novembro não foi lido


def test_cica_position_replaces_the_opening_balance_and_warns_on_manual_settlement():
    opening = position(
        RECEIVABLE,
        inst(RECEIVABLE, "1", "CLIENTE", "1", D15, 5000),
        inst(RECEIVABLE, "1", "CLIENTE", "2", D15, 3000),  # baixada à mão no Domínio
        inst(RECEIVABLE, "1", "CLIENTE", "3", D15, 9000),  # nova: entra como veio
    )
    keys = [item.key for item in opening.installments]
    carried = {keys[0]: 0, keys[1]: 7000}
    moved = carry_position(opening, carried)
    assert [item.balance_cents for item in moved.installments] == [0, 7000, 9000]
    assert "1 parcela(s) com baixa no Domínio depois do corte" in moved.warnings[-1]


def test_expired_sources_lose_only_the_content(office):
    run = _post(office, sources=[("caixa", "caixa.xlsx", b"conteudo")])
    assert purge_expired_sources(date(2031, 12, 31)) == 0
    assert purge_expired_sources(date(2032, 1, 1)) == 1
    source = MonthCloseSource.objects.get(run=run)
    assert not source.content and source.sha256


def test_direct_use_never_posts_a_movement_the_month_close_already_posted(office):
    from apps.hub.models import NormalizedMovement
    from apps.hub.month_close import covers_movement

    run = _post(office)
    receipt = JournalEntry.objects.get(pk__in=run.entry_ids, history="LIQ COBRANCA")
    movement = receipt.movement
    assert covers_movement(movement)
    # Mesmo sem a ligação (extrato enviado depois do fechamento), a partida no banco basta.
    JournalEntry.objects.filter(pk=receipt.pk).update(movement=None)
    assert covers_movement(NormalizedMovement.objects.get(pk=movement.pk))
    undo_month_close(run=run, actor=office["user"])
    assert not covers_movement(NormalizedMovement.objects.get(pk=movement.pk))


def test_month_close_screen_shows_phase_c_only_with_cutover(office, settings):
    from django.urls import reverse

    client, company = office["client"], office["company"]
    url = reverse("hub:reconciliation-multisource")
    first = client.get(url).content.decode()
    assert "Arquivo do mês para o Domínio" in first
    assert "Gerar o arquivo do mês para o Domínio" in first and "Conferir e lançar" not in first
    base = {"company": company.pk, "month": "2026-10", "use_dominio": "on"}
    unconfirmed = client.post(url, {**base, "action": "post_month"})
    assert unconfirmed.status_code == 400
    undo = client.post(url, {**base, "action": "undo_month"})
    assert undo.status_code == 400 and "Não há arquivo do mês" in undo.content.decode()
    run = _post(office)
    page = client.post(url, {**base, "action": "undo_month"}).content.decode()
    assert "Arquivo do mês desfeito" in page
    run.refresh_from_db()
    assert run.state == MonthCloseRun.State.UNDONE
    settings.CICA_MONTH_CLOSE_CUTOVER = []
    assert "Arquivo do mês para o Domínio" not in client.get(url).content.decode()

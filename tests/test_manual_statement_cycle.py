"""D-456: extrato enviado à mão (OFX ou PDF) com o Razão relido sozinho. Dados sintéticos."""

from __future__ import annotations

from datetime import date, datetime
from io import BytesIO
from zoneinfo import ZoneInfo

import pytest
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from reportlab.pdfgen.canvas import Canvas
from tests.test_depara_ledger import BASE, _load, setup  # noqa: F401  (fixture reuse)
from tests.test_direct_use import _fresh_razao
from tests.test_statement_repeated_files import sicredi_pdf

from apps.hub import manual_statement_cycle as manual
from apps.hub.direct_use import run_for_account
from apps.hub.direct_use_ui import movement_outcomes
from apps.hub.models import (
    FinancialAccount,
    JournalEntry,
    NormalizedMovement,
    ReconciliationLedgerMapping,
)
from apps.hub.reconciliation_service import create_source_file, process_run

pytestmark = pytest.mark.django_db
BRT = ZoneInfo("America/Sao_Paulo")


def _ofx(rows):
    """rows: (yyyymmdd, text, cents)."""
    body = "".join(
        f"<STMTTRN><DTPOSTED>{day}<TRNAMT>{cents / 100:.2f}<FITID>m-{i}<MEMO>{text}</STMTTRN>"
        for i, (day, text, cents) in enumerate(rows)
    )
    return f"OFXHEADER:100\n<OFX><BANKID>748<ACCTID>123<BANKTRANLIST>{body}</BANKTRANLIST></OFX>"


def _generic_pdf(lines):
    """A bank PDF outside the validated layout: one text line per movement."""
    stream = BytesIO()
    canvas = Canvas(stream, pagesize=(612, 792))
    canvas.setFont("Helvetica", 9)
    canvas.drawString(40, 760, "Extrato de conta corrente")
    for i, line in enumerate(lines):
        canvas.drawString(40, 730 - i * 18, line)
    canvas.showPage()
    canvas.save()
    return stream.getvalue()


def _send(office, name, content):
    source, run, _ = create_source_file(
        organization=office["org"],
        company=office["company"],
        financial_account=office["account"],
        filename=name,
        content=content,
        origin="bank_statement",
    )
    process_run(str(run.pk))
    return source


@pytest.fixture
def office(setup, settings, monkeypatch):  # noqa: F811
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(setup["org"].pk)]
    ReconciliationLedgerMapping.objects.create(
        organization=setup["org"],
        financial_account=setup["account"],
        scope={},
        account_identity={},
        revision="r",
        evidence_reference="sintético",
        reviewed_by=setup["user"],
        reviewed_at=timezone.now(),
    )
    calls: list[tuple[date, object]] = []
    requested: set[date] = set()

    def fake_request(**kwargs):
        calls.append((kwargs["month"], kwargs["request_key"]))
        requested.add(kwargs["month"])

    monkeypatch.setattr("apps.hub.ledger_requests.request_ledger", fake_request)
    monkeypatch.setattr("apps.hub.ledger_requests._mapping", lambda _account: {"revision": "r"})
    monkeypatch.setattr(manual, "_ever_requested", lambda _account, month: month in requested)
    return {**setup, "calls": calls, "requested": requested}


def test_manual_account_asks_the_razao_of_the_window_and_of_open_months(office):
    _send(
        office,
        "extrato.ofx",
        _ofx([("20260912", "TARIFA", -1000), ("20261015", "PIX", -2000)]).encode(),
    )
    assert manual.manual_accounts() == [office["account"]]
    now = datetime(2026, 11, 20, 10, 10, tzinfo=BRT)
    assert manual.run_manual_account(office["account"], now=now) == {
        "2026-09": {"Razão": "Razão pedido", "motivo": "itens em aberto"},
        "2026-10": {"Razão": "Razão pedido", "motivo": "competência da janela"},
    }
    # Mesmo dia: a mesma chave, então o pedido não se repete.
    manual.run_manual_account(office["account"], now=now)
    assert office["calls"][0] == office["calls"][2]
    # Janeiro: outubro saiu da janela e da releitura, e o Razão dele já foi pedido.
    assert (
        manual.run_manual_account(office["account"], now=datetime(2027, 1, 5, 10, 10, tzinfo=BRT))
        == {}
    )


def test_a_month_whose_razao_was_never_asked_is_asked_once(office):
    _send(office, "extrato.ofx", _ofx([("20260912", "TARIFA", -1000)]).encode())
    january = datetime(2027, 1, 5, 10, 10, tzinfo=BRT)
    assert manual.run_manual_account(office["account"], now=january) == {
        "2026-09": {"Razão": "Razão pedido", "motivo": "Razão nunca pedido"}
    }
    assert manual.run_manual_account(office["account"], now=january) == {}


def test_month_outside_the_link_is_reported_and_not_asked(office, monkeypatch):
    _send(office, "extrato.ofx", _ofx([("20261015", "PIX", -2000)]).encode())
    monkeypatch.setattr("apps.hub.ledger_requests._mapping_month_allowed", lambda *_a: False)
    report = manual.run_manual_account(
        office["account"], now=datetime(2026, 11, 20, 10, 10, tzinfo=BRT)
    )
    assert report == {
        "2026-10": {"Razão": "vínculo do mês pendente", "motivo": "competência da janela"}
    }
    assert office["calls"] == []


def test_only_linked_accounts_outside_the_dominio_cycle_in_direct_use_take_part(office, settings):
    account = office["account"]
    assert manual.manual_accounts() == []  # sem movimento do extrato
    _send(office, "extrato.ofx", _ofx([("20261015", "PIX", -2000)]).encode())
    assert manual.manual_accounts() == [account]
    FinancialAccount.objects.create(  # sem vínculo ao Razão
        organization=office["org"],
        company=office["company"],
        name="Outro banco",
        account_reference="001:999",
        ledger_code="1.2",
    )
    assert manual.manual_accounts() == [account]
    FinancialAccount.objects.filter(pk=account.pk).update(dominio_statement_from=date(2026, 11, 1))
    assert manual.manual_accounts() == []  # D-450: já está no ciclo do Domínio
    FinancialAccount.objects.filter(pk=account.pk).update(dominio_statement_from=None)
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    assert manual.manual_accounts() == []


def test_cycle_task_fans_out_manual_accounts_and_one_failure_does_not_stop_others(
    office, monkeypatch
):
    from apps.hub.tasks import dominio_statement_cycle_task

    _send(office, "extrato.ofx", _ofx([("20261015", "PIX", -2000)]).encode())

    def explode(_account, **_kwargs):
        raise RuntimeError("falha sintética")

    monkeypatch.setattr(manual, "run_manual_account", explode)
    assert dominio_statement_cycle_task() == 1
    assert manual.run_manual_account_safely(office["account"].pk) == {"erro": True}


def test_pdf_outside_the_validated_layout_is_conferred_but_never_posted(
    office, django_capture_on_commit_callbacks
):
    with django_capture_on_commit_callbacks(execute=True):
        _load(office, BASE)  # LIQUIDACAO BOLETO → 4.1, ativa no uso direto
    generic = _send(
        office, "extrato-outro-banco.pdf", _generic_pdf(["15/10/2026 LIQUIDACAO BOLETO 777 -43,21"])
    )
    validated = _send(
        office, "extrato-sicredi.pdf", sicredi_pdf([("16/10/2026", "LIQUIDACAO BOLETO 779", -4400)])
    )
    with django_capture_on_commit_callbacks(execute=True):
        _fresh_razao(office)  # o Razão de outubro chega sem nenhum dos dois boletos
    run_for_account(office["account"])
    loose = NormalizedMovement.objects.get(source_file=generic)
    checked = NormalizedMovement.objects.get(source_file=validated)
    assert not loose.journal_entries.exclude(state=JournalEntry.State.INVALID).exists()
    assert checked.journal_entries.filter(state=JournalEntry.State.APPROVED).count() == 1
    outcome = movement_outcomes([loose])[str(loose.pk)]
    assert outcome["label"] == "PDF sem leitura validada · não lançado"
    assert "OFX" in outcome["help"]


def test_upload_of_a_pdf_statement_says_the_razao_comes_by_itself(office):
    response = office["client"].post(
        reverse("hub:reconciliation-upload"),
        {
            "purpose": "general",
            "company": str(office["company"].pk),
            "financial_account": str(office["account"].pk),
            "origin": "bank_statement",
            "files": [
                SimpleUploadedFile(
                    "extrato.pdf",
                    _generic_pdf(["15/10/2026 PIX RECEBIDO 10,00"]),
                    "application/pdf",
                )
            ],
        },
    )
    assert response.status_code == 302
    texts = [str(message) for message in get_messages(response.wsgi_request)]
    assert any("vem sozinho na próxima busca automática" in text for text in texts)

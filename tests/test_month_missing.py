"""D-471: “O que falta no Domínio” no passo 3 e os lançamentos para o arquivo. Dados fictícios."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pytest
from django.contrib.messages import get_messages
from django.urls import reverse
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_month_close import D15, OCT, office  # noqa: F401

# O passo 3 importa o plano no carregamento; carregá-lo antes evita prender o substituto do teste.
import apps.hub.month_sources_step  # noqa: F401
from apps.audit.models import AuditEvent
from apps.hub.models import (
    JournalEntry,
    MonthSourcesSummary,
    NormalizedMovement,
    ReconciliationSourceFile,
)
from apps.hub.month_missing import (
    NO_REFERENCE,
    POSTED_ACTION,
    UNDONE_ACTION,
    build_missing,
    posted_state,
)
from apps.hub.multisource.month_file import (
    BANK,
    OTHER_SIDE,
    SETTLEMENT,
    FileRow,
    LeftOut,
    MonthFile,
)
from apps.hub.multisource.planned_entries import ALREADY, READY, PlannedEntry

pytestmark = pytest.mark.django_db
RECEIPT, FEE = "extrato 15/10/2026 50,00", "extrato 15/10/2026 -43,22"


@pytest.fixture
def ready(office, settings, monkeypatch):  # noqa: F811
    """Escritório com uso direto e sem data de corte: o passo 3 não depende da D-445."""
    settings.CICA_MONTH_CLOSE_CUTOVER = []
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(office["org"].pk)]
    monkeypatch.setattr(
        "apps.hub.multisource.suggested_accounts.chart_for_company", lambda company: object()
    )
    office["source"] = ReconciliationSourceFile.objects.get(original_filename="extrato-c.ofx")
    return office


def _month_file(captured=None):
    def build(result, suggestions, chart, planned, *, bank_account, include_already):
        if captured is not None:
            captured.update(planned=planned, include_already=include_already, bank=bank_account)
        return MonthFile(
            rows=[
                FileRow(D15, "LIQ COBRANCA", 8, 9, 5000, BANK, RECEIPT),
                FileRow(D15, "Baixa NF 1 parc. 1/1 — CLIENTE", 9, 500, 5000, SETTLEMENT, RECEIPT),
                FileRow(D15, "TARIFA", 227, 8, 4322, BANK, FEE),
                FileRow(D15, "Baixa NF 7 parc. 1/1 — FORNECEDOR", 4, 9, 4322, SETTLEMENT, FEE),
                FileRow(D15, "Natureza — TARIFA", 1, 4, 4322, OTHER_SIDE, FEE),
            ],
            left_out=[
                LeftOut(D15, "Baixa NF 3 — CLIENTE", 900, SETTLEMENT, RECEIPT, ALREADY),
                LeftOut(D15, "PIX SEM NOME", 1200, BANK, "extrato 15/10/2026 12,00", "x"),
            ],
        )

    return build


def _output(planned=()):
    return SimpleNamespace(
        result=None, suggestions=object(), planned=list(planned), period_start=OCT
    )


def _planned(history, situation=READY):
    return PlannedEntry(D15, history, "9", "500", 700, RECEIPT, situation, ("extrato", 1))


def _summary(ready, missing):
    return MonthSourcesSummary.objects.create(
        organization=ready["org"],
        source_file=ready["source"],
        company=ready["company"],
        month=OCT,
        summary={"total": 2, "statuses": [], "parts": {}, "missing": missing},
    )


def _post(client, source, action):
    return client.post(
        reverse("hub:reconciliation-source-month-files", args=[source.pk]), {"action": action}
    )


def _review(ready):
    url = reverse("hub:reconciliation-source-review", args=[ready["source"].pk])
    response = ready["client"].get(url)
    assert response.status_code == 200
    return response.content.decode()


def test_list_keeps_what_is_missing_and_the_settlement_of_a_booked_movement(ready, monkeypatch):
    captured: dict = {}
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file(captured))
    planned = [
        _planned("Baixa NF 1 parc. 1/1 — CLIENTE"),
        _planned("Baixa NF 9 (emitido no mês) — CLIENTE"),
    ]
    data = build_missing(_output(planned), ready["source"], has_reference=False)
    assert data["error"] == "" and captured["include_already"] is False and captured["bank"] == 8
    # Sem a posição do fim do mês, nenhuma baixa vai para o arquivo (D-471 item 2).
    assert captured["planned"] == []
    histories = [entry["history"] for entry in data["entries"]]
    # O recebimento e sua baixa faltam; a tarifa já está no Razão, mas a baixa dela continua.
    assert histories == [
        "LIQ COBRANCA",
        "Baixa NF 1 parc. 1/1 — CLIENTE",
        "Baixa NF 7 parc. 1/1 — FORNECEDOR",
    ]
    assert data["entries"][0]["movement"] and data["entries"][1]["movement"] == ""
    assert data["total"] == "143,22"
    # Já no Domínio: a tarifa (uma vez, com a outra ponta dela) e a baixa que o Domínio registra.
    assert data["already"] == 2
    reasons = {row["history"]: row["reason"] for row in data["left_out"]}
    assert reasons["PIX SEM NOME"] == "x"
    assert reasons["Baixa NF 1 parc. 1/1 — CLIENTE"] == NO_REFERENCE
    assert reasons["Baixa NF 9 (emitido no mês) — CLIENTE"] == NO_REFERENCE


def test_with_the_month_end_position_the_ready_settlements_go_to_the_file(ready, monkeypatch):
    captured: dict = {}
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file(captured))
    planned = [
        _planned("Baixa NF 1 parc. 1/1 — CLIENTE"),
        _planned("Baixa NF 2", ALREADY),
        _planned("Baixa NF 9 (emitido no mês) — CLIENTE"),
    ]
    data = build_missing(_output(planned), ready["source"], has_reference=True)
    assert [item.history for item in captured["planned"]] == [
        "Baixa NF 1 parc. 1/1 — CLIENTE",
        "Baixa NF 2",
    ]
    # Título emitido no mês: a posição não mostra se já foi baixado (Q-59).
    reasons = {row["history"]: row["reason"] for row in data["left_out"]}
    assert "emitido no mês" in reasons["Baixa NF 9 (emitido no mês) — CLIENTE"]


def test_without_the_razao_of_the_month_the_file_still_comes_out(ready, monkeypatch):
    """D-493: o arquivo sai antes do Razão; a conferência vem depois da importação."""
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    data = build_missing(
        SimpleNamespace(**{**vars(_output()), "period_start": date(2026, 11, 1)}),
        ready["source"],
        has_reference=True,
    )
    assert data["error"] == "" and data["without_ledger"] is True
    assert data["entries"]
    coverage = data["coverage"]
    assert coverage["total"] == coverage["covered"] + coverage["pending"]


def test_post_undo_and_post_again_from_the_result_page(ready, monkeypatch):
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    source, client = ready["source"], ready["client"]
    _summary(ready, build_missing(_output(), source, has_reference=True))
    html = _review(ready)
    assert "O que falta no Domínio (3)" in html
    assert "Pôr 3 lançamentos no arquivo do Domínio" in html
    assert "Fica para a contadora (1)" in html and "PIX SEM NOME" in html
    assert "2 itens já estão no Domínio" in html
    assert "3 faltam no Domínio" in html  # linha do tempo do passo 3
    # Situação do mês: o próximo passo é a lista (D-471).
    assert "3 lançamentos faltam no Domínio" in html and 'href="#falta-no-dominio"' in html

    response = _post(client, source, "post_missing")
    assert response.status_code == 302 and response["Location"].endswith("#outros-arquivos")
    summary = MonthSourcesSummary.objects.get(source_file=source)
    ids = summary.summary["missing"]["posted"]["entry_ids"]
    entries = JournalEntry.objects.filter(pk__in=ids)
    assert entries.count() == 3
    assert {e.state for e in entries} == {JournalEntry.State.APPROVED}
    assert {e.purpose for e in entries} == {"month_close"}
    receipt = entries.get(history="LIQ COBRANCA")
    assert receipt.movement is not None and abs(receipt.movement.amount_cents) == 5000
    assert AuditEvent.objects.filter(action=POSTED_ACTION).count() == 1

    html = _review(ready)
    assert "No arquivo do Domínio" in html and "3 no arquivo do Domínio" in html
    assert "Pôr 3 lançamentos" not in html
    # Passo 4: o recebimento (ligado ao movimento) e as duas baixas vão no arquivo.
    assert "3 lançamentos da CICA prontos para enviar ao Domínio" in html

    response = _post(client, source, "post_missing")
    assert "já estão no arquivo do Domínio" in str(list(get_messages(response.wsgi_request))[-1])
    assert JournalEntry.objects.filter(purpose="month_close").count() == 3

    _post(client, source, "undo_missing")
    assert set(entries.values_list("state", flat=True)) == {JournalEntry.State.INVALID}
    assert (
        posted_state(MonthSourcesSummary.objects.get(source_file=source).summary["missing"]) is None
    )
    assert AuditEvent.objects.filter(action=UNDONE_ACTION).count() == 1

    _post(client, source, "post_missing")  # o movimento desfeito volta a poder ser lançado
    summary.refresh_from_db()
    again = summary.summary["missing"]["posted"]["entry_ids"]
    assert len(again) == 3
    JournalEntry.objects.filter(pk=again[0]).update(state=JournalEntry.State.EXPORTED)
    response = _post(client, source, "undo_missing")
    assert "estorne no Domínio" in str(list(get_messages(response.wsgi_request))[-1])


def test_what_the_razao_has_stays_marked_and_goes_to_the_file_when_chosen(ready, monkeypatch):
    """D-493 item 3: o que o Razão já tem fica à vista, marcado, e vai ao arquivo se escolhido."""
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    source, client = ready["source"], ready["client"]
    data = build_missing(_output(), source, has_reference=True)
    already = data["already_entries"]
    assert [entry["history"] for entry in already] == ["TARIFA", "Natureza — TARIFA"]
    assert already[0]["movement"] and already[0]["lines"] == [["227", "8", 4322]]
    assert data["already_total"] == "86,44"
    _summary(ready, data)
    html = _review(ready)
    assert "Já no Domínio (2)" in html and 'name="include_already"' in html

    response = client.post(
        reverse("hub:reconciliation-source-month-files", args=[source.pk]),
        {"action": "post_missing", "include_already": "1"},
    )
    text = str(list(get_messages(response.wsgi_request))[-1])
    assert "5 lançamentos no arquivo do Domínio" in text and "2 já estão no Domínio" in text
    ids = MonthSourcesSummary.objects.get(source_file=source).summary["missing"]["posted"]
    assert ids["already_included"] == 2 and len(ids["entry_ids"]) == 5
    tariff = JournalEntry.objects.get(purpose="month_close", history="TARIFA")
    assert tariff.movement is not None and tariff.state == JournalEntry.State.APPROVED


def _reconcile(ready, movement):
    """Conciliação confirmada com o Razão (o boleto do relato da D-509)."""
    from apps.hub.models import MovementReconciliation

    ledger = JournalEntry.objects.create(
        organization=ready["org"],
        company=ready["company"],
        occurred_on=movement.occurred_on,
        history="Razão",
        purpose="source_ledger",
    )
    MovementReconciliation.objects.create(
        organization=ready["org"],
        movement=movement,
        entry=ledger,
        amount_cents=abs(movement.amount_cents),
        state="confirmed",
    )


def test_chosen_already_in_dominio_goes_even_when_reconciled(ready, monkeypatch):
    """D-509: com a caixa marcada, o conciliado com o Razão vai ao arquivo, marcado."""
    from apps.hub.reconciliation_service import validate_journal_entry

    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    source, client = ready["source"], ready["client"]
    data = build_missing(_output(), source, has_reference=True)
    _summary(ready, data)
    tariff_movement = NormalizedMovement.objects.get(pk=data["already_entries"][0]["movement"])
    _reconcile(ready, tariff_movement)

    response = client.post(
        reverse("hub:reconciliation-source-month-files", args=[source.pk]),
        {"action": "post_missing", "include_already": "1"},
    )
    text = str(list(get_messages(response.wsgi_request))[-1])
    assert "5 lançamentos no arquivo do Domínio" in text, text
    tariff = JournalEntry.objects.get(purpose="month_close", history="TARIFA")
    assert tariff.already_in_dominio and tariff.state == JournalEntry.State.APPROVED
    assert validate_journal_entry(tariff) == []
    # Fora da escolha, a trava continua: o mesmo movimento sem a marca é recusado.
    tariff.already_in_dominio = False
    assert any("já possui conciliação" in error for error in validate_journal_entry(tariff))
    # O que entrou pela lista do que falta não leva a marca.
    others = JournalEntry.objects.filter(purpose="month_close", already_in_dominio=False)
    assert others.count() == 3


def test_without_the_choice_what_the_razao_has_stays_out(ready, monkeypatch):
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    source = ready["source"]
    _summary(ready, build_missing(_output(), source, has_reference=True))
    _post(ready["client"], source, "post_missing")
    assert not JournalEntry.objects.filter(purpose="month_close", history="TARIFA").exists()


def test_post_checks_again_and_skips_what_was_booked_meanwhile(ready, monkeypatch):
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    source, client = ready["source"], ready["client"]
    data = build_missing(_output(), source, has_reference=True)
    _summary(ready, data)
    movement = NormalizedMovement.objects.get(pk=data["entries"][0]["movement"])
    JournalEntry.objects.create(
        organization=ready["org"],
        company=ready["company"],
        movement=movement,
        occurred_on=D15,
        history="lançado à parte",
        state=JournalEntry.State.APPROVED,
    )
    response = _post(client, source, "post_missing")
    text = str(list(get_messages(response.wsgi_request))[-1])
    assert "2 lançamentos no arquivo do Domínio" in text and "1 ficou fora" in text
    assert JournalEntry.objects.filter(purpose="month_close").count() == 2


def test_reading_the_files_again_waits_for_the_undo(ready, monkeypatch):
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    source, client = ready["source"], ready["client"]
    _summary(ready, build_missing(_output(), source, has_reference=True))
    _post(client, source, "post_missing")
    response = client.post(
        reverse("hub:reconciliation-source-month-files", args=[source.pk]),
        {"month": "2026-10", "action": "simulate"},
    )
    assert "Desfaça-os antes" in str(list(get_messages(response.wsgi_request))[-1])
    assert JournalEntry.objects.filter(purpose="month_close").count() == 3


def test_a_list_error_is_shown_without_the_button(ready):
    _summary(ready, {"error": "A empresa ainda não tem o plano de contas do Domínio na CICA."})
    html = _review(ready)
    assert "O que falta no Domínio" in html and "ainda não tem o plano de contas" in html
    assert "post_missing" not in html


def test_reading_the_files_for_real_builds_the_list_with_the_chart(office, settings, monkeypatch):  # noqa: F811
    """Caminho real do passo 3: o caixa do cliente lido contra o extrato e o Razão de outubro."""
    import io

    from django.core.files.uploadedfile import SimpleUploadedFile
    from openpyxl import Workbook

    from apps.hub.multisource.suggested_accounts import Chart

    settings.CICA_MONTH_CLOSE_CUTOVER = []
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(office["org"].pk)]
    chart = Chart(
        [
            {"account_code": 8, "account_name_raw": "BANCO SICREDI", "account_type_raw": "A"},
            {
                "account_code": 227,
                "account_name_raw": "DESPESAS BANCARIAS",
                "account_type_raw": "A",
            },
        ]
    )
    monkeypatch.setattr(
        "apps.hub.multisource.suggested_accounts.chart_for_company", lambda company: chart
    )
    monkeypatch.setattr("apps.hub.month_sources_step.chart_for_company", lambda company: chart)
    book = Workbook()
    sheet = book.active
    sheet.title = "SICREDI"
    sheet.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    sheet.append([D15, "TARIFA BANCARIA", None, 43.22])
    sheet.append([D15, "DEPOSITO CLIENTE FICTICIO", 50, None])
    stream = io.BytesIO()
    book.save(stream)
    source = ReconciliationSourceFile.objects.get(original_filename="extrato-c.ofx")
    response = office["client"].post(
        reverse("hub:reconciliation-source-month-files", args=[source.pk]),
        {
            "month": "2026-10",
            "action": "simulate",
            "cashbook": SimpleUploadedFile("caixa.xlsx", stream.getvalue()),
        },
    )
    assert response.status_code == 302
    missing = MonthSourcesSummary.objects.get(source_file=source).summary["missing"]
    assert missing["error"] == "", missing
    # A tarifa já está no Razão; nada é lançado ao ler, só ao apertar o botão.
    assert missing["already"] >= 1
    assert all("TARIFA" not in entry["history"] for entry in missing["entries"])
    assert missing["posted"] is None
    assert not JournalEntry.objects.filter(purpose="month_close").exists()


def _twin_pix(ready, *, in_ledger):
    """Dois PIX iguais (9,12) no mesmo dia, como os 2 x 912,00 da SURIA em 05/10/2026."""
    import csv
    import io

    from apps.hub.ledger_import import LEDGER_COLUMNS
    from apps.hub.reconciliation_service import create_source_file, process_run

    org, company, account = ready["org"], ready["company"], ready["account"]
    ofx = (
        "OFXHEADER:100\n<OFX><BANKID>748<ACCTID>123<BANKTRANLIST>"
        "<STMTTRN><DTPOSTED>20261015<TRNAMT>-9.12<FITID>t-1<MEMO>PIX LUANA</STMTTRN>"
        "<STMTTRN><DTPOSTED>20261015<TRNAMT>-9.12<FITID>t-2<MEMO>PIX LUANA</STMTTRN>"
        "</BANKTRANLIST></OFX>"
    )
    _source, run, _ = create_source_file(
        organization=org,
        company=company,
        financial_account=account,
        filename="extrato-gemeos.ofx",
        content=ofx.encode(),
        origin="bank_statement",
    )
    process_run(str(run.pk))
    if in_ledger:
        output = io.StringIO()
        writer = csv.writer(output, delimiter=";")
        writer.writerow(LEDGER_COLUMNS)
        common = ["razao-t-1", "bank", "2026-10-15", "Razão PIX"]
        writer.writerow([*common, "8", "credit", 912, "outflow", ""])
        writer.writerow([common[0], "other", *common[2:], "4", "debit", 912, "", ""])
        _ledger, run, _ = create_source_file(
            organization=org,
            company=company,
            financial_account=account,
            filename="razao-gemeos.csv",
            content=output.getvalue().encode(),
            origin="accounting",
        )
        process_run(str(run.pk))
    origin = "extrato 15/10/2026 -9,12"
    return MonthFile(
        rows=[
            FileRow(D15, "PIX LUANA", 4, 8, 912, BANK, origin, ("extrato", 1)),
            FileRow(D15, "PIX LUANA", 4, 8, 912, BANK, origin, ("extrato", 2)),
        ],
        left_out=[],
    )


@pytest.mark.parametrize("in_ledger", [False, True])
def test_two_equal_movements_on_the_same_day_stay_apart(ready, in_ledger):
    from apps.hub.month_close import plan_posting

    month_file = _twin_pix(ready, in_ledger=in_ledger)
    plan = plan_posting(ready["company"], OCT, month_file, bank_account=8, account=ready["account"])
    # Antes viravam um lançamento só de 2 x 9,12, sem movimento e sem achar o Razão.
    assert all(lines == [("4", "8", 912)] for _d, _h, lines, _m in plan.entries)
    movements = [movement for _d, _h, _l, movement in plan.entries]
    assert None not in movements and len({m.pk for m in movements}) == len(movements)
    if in_ledger:  # um registro do Razão cobre um dos dois; o outro ainda falta
        assert len(plan.entries) == 1
        assert plan.skipped == [("extrato 15/10/2026 -9,12", "parecido com um lançamento do Razão")]
    else:
        assert len(plan.entries) == 2 and plan.skipped == []


def test_account_names_come_from_the_domain_chart(ready, monkeypatch):
    from apps.hub.month_sources_step import _missing_view

    chart = SimpleNamespace(by_code={"77": SimpleNamespace(name="TARIFAS BANCARIAS")})
    monkeypatch.setattr("apps.hub.month_sources_step.chart_for_company", lambda company: chart)
    view = _missing_view(
        ready["source"],
        {"entries": [{"date": "2026-10-15", "lines": [["77", "8", 4322]]}], "left_out": []},
    )
    line = view["entries"][0]["lines"][0]
    assert line["debit"] == "77 TARIFAS BANCARIAS" and line["credit"] == "8 Conta 8"


def test_cash_and_other_bank_lines_wait_for_the_accountant(ready, monkeypatch):
    """Teste real de 09/12: caixa e CEF já estavam no Domínio; a CICA só tem o Razão da 8."""
    cash = "CAIXA 15/10/2026 10,00"

    def build(result, suggestions, chart, planned, *, bank_account, include_already):
        return MonthFile(
            rows=[
                FileRow(D15, "LIQ COBRANCA", 8, 9, 5000, BANK, RECEIPT, ("extrato", 1)),
                FileRow(D15, "RECEB NF 2", 1, 500, 1000, BANK, cash, ("CAIXA", 1)),
                FileRow(D15, "Natureza — RECEB NF 2", 500, 4, 1000, OTHER_SIDE, cash, ("CAIXA", 1)),
                FileRow(D15, "TARIFA", 227, 8, 4322, BANK, FEE, ("extrato", 2)),
            ],
            left_out=[],
        )

    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", build)
    chart = SimpleNamespace(by_code={"1": SimpleNamespace(name="CAIXA")})
    monkeypatch.setattr(
        "apps.hub.multisource.suggested_accounts.chart_for_company", lambda c: chart
    )
    data = build_missing(_output(), ready["source"], has_reference=True)
    assert [entry["history"] for entry in data["entries"]] == ["LIQ COBRANCA"]
    assert data["already"] == 1  # a tarifa, uma vez; o caixa não conta como “já no Domínio”
    reasons = {row["history"]: row["reason"] for row in data["left_out"]}
    assert reasons == {
        "RECEB NF 2": "conta 1 CAIXA (caixa ou outro banco): a CICA não tem o Razão dela para ver "
        "se já foi lançado"
    }


def test_settlements_read_from_the_dominio_take_issued_titles_off_the_list(ready, monkeypatch):
    """D-476: a NF emitida no mês já baixada no Domínio sai da lista, com os juros da cobrança."""
    from apps.hub.month_settlements import NOT_READ, NOT_SETTLED, UNDECIDED, settled_index

    captured: dict = {}
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file(captured))

    def issued(number, party, source="francesinha 1"):
        return PlannedEntry(
            D15,
            f"Baixa NF {number} (emitido no mês) — {party} — {source}",
            "9",
            "500",
            700,
            RECEIPT,
            READY,
            ("extrato", 1),
            ("receivable", f"NF {number}", party),
            source,
        )

    juros = PlannedEntry(
        D15,
        "Juros/multa recebidos — francesinha 1",
        "9",
        "132",
        50,
        RECEIPT,
        READY,
        ("extrato", 1),
        (),
        "francesinha 1",
    )
    planned = [
        issued("30129", "PIAZZA FABRICA"),
        juros,
        issued("30130", "LOTUS CALCADOS", "francesinha 2"),
        issued("30131", "METALURGICA REUTER", "francesinha 3"),
    ]
    rows = [
        {
            "note_id": 1,
            "installment": 1,
            "payment_type": 1,
            "number": "30129",
            "party_name": "PIAZZA FABRICA DE CALC E ART COURO LTDA",
        },
        {
            "note_id": 2,
            "installment": 1,
            "payment_type": 1,
            "number": "30131",
            "party_name": "METALURGICA W.S EIRELI",
        },
        {
            "note_id": 3,
            "installment": 1,
            "payment_type": 1,
            "number": "30131",
            "party_name": "OUTRA METALURGICA",
        },
    ]
    index = settled_index({"queries": {"receivable_settlements": rows, "payable_settlements": []}})
    monkeypatch.setattr("apps.hub.month_settlements.month_index", lambda company, month: index)
    data = build_missing(_output(planned), ready["source"], has_reference=True)
    reasons = {row["history"]: row["reason"] for row in data["left_out"]}
    assert not any("30129" in history or "Juros" in history for history in reasons)
    assert (
        reasons["Baixa NF 30130 (emitido no mês) — LOTUS CALCADOS — francesinha 2"] == NOT_SETTLED
    )
    assert (
        reasons["Baixa NF 30131 (emitido no mês) — METALURGICA REUTER — francesinha 3"] == UNDECIDED
    )
    assert captured["planned"] == []  # nada desta regra vai para o arquivo
    assert data["already"] == 2 + 2  # as duas do teste-base mais a NF 30129 e seus juros

    monkeypatch.setattr("apps.hub.month_settlements.month_index", lambda company, month: None)
    data = build_missing(_output(planned), ready["source"], has_reference=True)
    reasons = {row["history"]: row["reason"] for row in data["left_out"]}
    assert reasons["Baixa NF 30129 (emitido no mês) — PIAZZA FABRICA — francesinha 1"] == NOT_READ


def test_saved_list_is_checked_again_when_the_settlements_arrive(ready, monkeypatch):
    """D-477: a lista guardada antes da leitura das baixas se atualiza ao abrir o passo 3."""
    from apps.hub.month_settlements import NOT_SETTLED, settled_index

    old = "título emitido no mês: a posição do Domínio não mostra se já foi baixado"
    missing = {
        "error": "",
        "entries": [
            {
                "date": "2026-10-15",
                "history": "Juros/multa recebidos — francesinha 1",
                "lines": [["9", "132", 995]],
                "movement": "",
                "amount": "9,95",
            },
            {
                "date": "2026-10-16",
                "history": "LIQ COBRANCA",
                "lines": [["9", "500", 5000]],
                "movement": "",
                "amount": "50,00",
            },
        ],
        "total": "59,95",
        "left_out": [
            {"date": "2026-10-05", "history": "PIX SEM NOME", "amount": "912,00", "reason": "x"},
            {
                "date": "2026-10-15",
                "history": "Baixa NF 30129 (emitido no mês) — PIAZZA FABRICA — francesinha 1",
                "amount": "1.793,70",
                "reason": old,
            },
            {
                "date": "2026-10-21",
                "history": "Baixa NF 30130 (emitido no mês) — LOTUS CALCADOS — francesinha 2",
                "amount": "2.635,08",
                "reason": old,
            },
        ],
        "already": 268,
        "has_reference": True,
        "posted": None,
    }
    _summary(ready, missing)
    rows = [
        {
            "note_id": 1,
            "installment": 1,
            "payment_type": 1,
            "number": "30129",
            "party_name": "PIAZZA FABRICA DE CALC E ART COURO LTDA",
        }
    ]
    index = settled_index({"queries": {"receivable_settlements": rows, "payable_settlements": []}})
    reads: list[int] = []

    def month_index(company, month):
        reads.append(1)
        return index

    monkeypatch.setattr("apps.hub.month_settlements.month_index", month_index)
    monkeypatch.setattr("apps.hub.month_missing.settled_read", lambda company, month: "")
    assert "Fica para a contadora (3)" in _review(ready)  # sem leitura recebida, nada muda
    assert reads == []

    monkeypatch.setattr("apps.hub.month_missing.settled_read", lambda company, month: "job-1")
    html = _review(ready)
    assert "Fica para a contadora (2)" in html and "PIAZZA" not in html
    saved = MonthSourcesSummary.objects.get(source_file=ready["source"]).summary["missing"]
    assert [row["history"][:16] for row in saved["left_out"]] == [
        "PIX SEM NOME",
        "Baixa NF 30130 (",
    ]
    assert saved["left_out"][1]["reason"] == NOT_SETTLED
    assert [entry["history"] for entry in saved["entries"]] == ["LIQ COBRANCA"]
    assert saved["total"] == "50,00"
    assert saved["already"] == 268 + 2  # a NF 30129 e os juros da mesma cobrança
    assert saved["settlements_read"] == "job-1"

    _review(ready)  # mesma leitura: não confere de novo
    assert reads == [1]


def test_saved_list_without_side_needs_a_single_side_to_prove():
    """D-477: linha antiga sem o lado só sai se exatamente um lado provar."""
    from apps.hub.month_missing import recheck_issued
    from apps.hub.month_settlements import UNDECIDED, settled_index

    row = {"number": "30129", "party_name": "PIAZZA FABRICA", "payment_type": 1, "installment": 1}
    index = settled_index(
        {
            "queries": {
                "receivable_settlements": [{**row, "note_id": 1}],
                "payable_settlements": [{**row, "note_id": 2}],
            }
        }
    )
    history = "Baixa NF 30129 (emitido no mês) — PIAZZA FABRICA — francesinha 1"
    missing = {"left_out": [{"history": history, "reason": "x"}], "entries": [], "already": 0}
    data = recheck_issued(missing, index)
    assert data["left_out"][0]["reason"] == UNDECIDED and data["already"] == 0
    data = recheck_issued(
        {**missing, "left_out": [{"history": history, "reason": "x", "side": "payable"}]}, index
    )
    assert data["left_out"] == [] and data["already"] == 1


def test_dominio_request_button_is_outside_the_send_again_section(ready, monkeypatch):
    """D-478: com o resultado na tela, o pedido das fontes do Domínio não fica escondido."""
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    _summary(ready, build_missing(_output(), ready["source"], has_reference=True))
    html = _review(ready)
    assert html.count('value="request_positions"') == 1
    assert html.index('value="request_positions"') < html.index("month-files-again")
    assert "A posição de títulos do Domínio ainda não foi buscada" in html


def test_step_has_no_processing_report(ready, monkeypatch):
    """D-482: o passo 3 não tem mais o “Relatório do processamento” (revoga a D-479)."""
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    source, client = ready["source"], ready["client"]
    _summary(ready, build_missing(_output(), source, has_reference=True))
    assert "Relatório do processamento" not in _review(ready)
    assert (
        client.get(f"/app/conciliacao/arquivos/{source.pk}/outros-arquivos/relatorio/").status_code
        == 404
    )


def test_step_says_which_statements_were_crossed(ready):
    """D-493 item 2: o passo 3 diz com quais extratos cruzou e o que vai por outra página."""
    _summary(
        ready,
        {
            "error": "",
            "entries": [],
            "left_out": [],
            "already": 0,
            "other_accounts": ["Caixa", "CEF"],
            "elsewhere": 3,
            "coverage": {"covered": 0, "total": 0, "pending": 0, "bank_pending": 0},
        },
    )
    html = _review(ready)
    assert "Cruzado na mesma rodada com os extratos de Caixa, CEF." in html
    assert "3 movimentos dessas contas entram pelo passo 3 do extrato de cada uma." in html

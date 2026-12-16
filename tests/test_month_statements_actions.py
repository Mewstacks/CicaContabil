"""D-498: saldos e ações do quadro “Extratos importados no mês”, aplicação como extrato e busca da
posição em segundo plano. Dados sintéticos."""

# ruff: noqa: F811  (fixtures importadas de outros módulos de teste)

from __future__ import annotations

import io
from datetime import date

import pytest
from django.contrib.messages import get_messages
from django.core.exceptions import PermissionDenied
from django.urls import reverse
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_dominio_sources import complete, source_office, statement_snapshot  # noqa: F401
from tests.test_dominio_statement_import import _bank_ofx, captured, ofx_account  # noqa: F401
from tests.test_month_close import office  # noqa: F401
from tests.test_month_missing import ready  # noqa: F401
from tests.test_multisource_investment import PAGE_1, PAGE_2

import apps.hub.month_sources_step  # noqa: F401
from apps.hub.models import FinancialAccount, NormalizedMovement, ReconciliationSourceFile
from apps.hub.month_statements import (
    REMOVED_FROM_MONTH,
    StatementActionError,
    month_statements,
    remove_from_month,
    restore_to_month,
)
from apps.hub.reconciliation_service import create_source_file, process_run

pytestmark = pytest.mark.django_db
NOV = date(2026, 11, 1)


def _caixa(bank, user, *, opening=100.0):
    from openpyxl import Workbook

    caixa = FinancialAccount.objects.create(
        organization=bank.organization,
        company=bank.company,
        name="Caixa",
        bank_code="CAIXA",
        account_reference="caixa",
        ledger_code="5",
    )
    book = Workbook()
    sheet = book.active
    sheet.title = "CAIXA"
    sheet.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    sheet.append([None, "SALDO ANTERIOR", None, None, opening])
    sheet.append([date(2026, 11, 3), "RECEBIDO SICREDI", 300.0, None, None])
    sheet.append([date(2026, 11, 5), "PGTO NF 123 FORNECEDOR", None, 120.5, None])
    buffer = io.BytesIO()
    book.save(buffer)
    source, run, _created = create_source_file(
        organization=caixa.organization,
        company=caixa.company,
        financial_account=caixa,
        filename="Caixa NOVEMBRO 2026.xlsx",
        content=buffer.getvalue(),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    return source


def test_cash_tab_shows_the_month_balances_and_that_they_close(ofx_account):
    _job, bank, user = ofx_account
    source = _caixa(bank, user)
    [row] = month_statements(source, NOV)
    assert (row["opening"], row["closing"]) == ("100,00", "279,50")
    assert row["origin"] == "Planilha da cliente"  # D-502 item 3
    assert row["balance_checked"] is True
    assert row["can_remove"] and not row["can_restore"]
    assert f"upload_account={source.financial_account_id}" in row["replace_href"]


def test_ofx_balance_comes_from_the_ledger_balance_of_the_file(ofx_account):
    _job, bank, user = ofx_account
    ofx = (
        "OFXHEADER:100\n<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS><CURDEF>BRL<BANKACCTFROM>"
        "<BANKID>748<BRANCHID>0101<ACCTID>123</BANKACCTFROM><BANKTRANLIST>"
        "<DTSTART>20261101<DTEND>20261130"
        "<STMTTRN><TRNTYPE>CREDIT<DTPOSTED>20261110<TRNAMT>200.00<FITID>b-1<MEMO>PIX</STMTTRN>"
        "<STMTTRN><TRNTYPE>DEBIT<DTPOSTED>20261120<TRNAMT>-50.00<FITID>b-2<MEMO>TARIFA</STMTTRN>"
        "</BANKTRANLIST><LEDGERBAL><BALAMT>1150.00<DTASOF>20261130</LEDGERBAL>"
        "</STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>"
    )
    source, run, _created = create_source_file(
        organization=bank.organization,
        company=bank.company,
        financial_account=bank,
        filename="sicredi-novembro.ofx",
        content=ofx.encode(),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    [row] = month_statements(source, NOV)
    assert (row["opening"], row["closing"], row["balance_checked"]) == (
        "1.000,00",
        "1.150,00",
        True,
    )


def test_d502_ofx_with_zero_ledger_balance_counts_as_not_informed(ofx_account):
    _job, bank, user = ofx_account
    ofx = (
        "OFXHEADER:100\n<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS><CURDEF>BRL<BANKACCTFROM>"
        "<BANKID>748<BRANCHID>0101<ACCTID>123</BANKACCTFROM><BANKTRANLIST>"
        "<DTSTART>20261101<DTEND>20261130"
        "<STMTTRN><TRNTYPE>CREDIT<DTPOSTED>20261110<TRNAMT>200.00<FITID>z-1<MEMO>PIX</STMTTRN>"
        "</BANKTRANLIST><LEDGERBAL><BALAMT>0.00<DTASOF>20261130</LEDGERBAL>"
        "</STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>"
    )
    source, run, _created = create_source_file(
        organization=bank.organization,
        company=bank.company,
        financial_account=bank,
        filename="sicredi-saldo-zero.ofx",
        content=ofx.encode(),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    [row] = month_statements(source, NOV)
    assert row["opening"] == "" and row["balance_checked"] is None
    assert row["origin"] == "Arquivo do banco"


def test_statement_without_balance_says_so(ofx_account):
    _job, bank, user = ofx_account
    source, run, _created = create_source_file(
        organization=bank.organization,
        company=bank.company,
        financial_account=bank,
        filename="sem-saldo.ofx",
        content=_bank_ofx(("748", "0101", "123"), date(2026, 11, 10)),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    [row] = month_statements(source, NOV)
    assert row["opening"] == "" and row["balance_checked"] is None


def test_remove_ignores_the_month_and_restore_brings_it_back(ofx_account):
    _job, bank, user = ofx_account
    source = _caixa(bank, user)
    before = dict(
        NormalizedMovement.objects.filter(source_file=source).values_list("pk", "review_state")
    )
    item, count = remove_from_month(source, str(source.pk), NOV)
    assert (item, count) == (source, 2)
    movements = NormalizedMovement.objects.filter(source_file=source)
    assert all(
        m.review_state == NormalizedMovement.ReviewState.IGNORED
        and m.confidence_details["ignored_reason"] == REMOVED_FROM_MONTH
        for m in movements
    )
    [row] = month_statements(source, NOV)
    assert row["removed"] and row["can_restore"] and not row["can_remove"]
    with pytest.raises(StatementActionError, match="não tem movimentos ativos"):
        remove_from_month(source, str(source.pk), NOV)
    restore_to_month(source, str(source.pk), NOV)
    after = dict(movements.values_list("pk", "review_state"))
    assert after == before
    assert not any("ignored_reason" in m.confidence_details for m in movements.all())


def test_remove_is_refused_when_the_cica_already_posted(ofx_account, monkeypatch):
    _job, bank, user = ofx_account
    source = _caixa(bank, user)
    monkeypatch.setattr(
        "apps.hub.month_statements.JournalEntry.objects.filter",
        lambda **kwargs: type(
            "Q", (), {"exclude": lambda self, **k: type("C", (), {"count": lambda s: 1})()}
        )(),
    )
    with pytest.raises(StatementActionError, match="já têm lançamento da CICA"):
        remove_from_month(source, str(source.pk), NOV)
    assert not NormalizedMovement.objects.filter(
        source_file=source, review_state=NormalizedMovement.ReviewState.IGNORED
    ).exists()


def test_removing_the_bank_file_brings_back_the_dominio_items_it_replaced(ofx_account):
    """D-494 ao contrário: sem o arquivo do banco, o extrato do Domínio volta; e sai de novo."""
    from apps.hub.dominio_statement_import import import_dominio_statement, use_dominio_statement

    job, account, user = ofx_account
    use_dominio_statement(account=account, start=date(2026, 10, 1), actor=user)
    account.refresh_from_db()
    import_dominio_statement(job=job, account=account, actor=user)
    day = min(
        NormalizedMovement.objects.filter(financial_account=account).values_list(
            "occurred_on", flat=True
        )
    )
    source, run, _created = create_source_file(
        organization=account.organization,
        company=account.company,
        financial_account=account,
        filename="banco-outubro.ofx",
        content=_bank_ofx(("748", "0101", "123"), day),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    month = day.replace(day=1)

    def replaced():
        return NormalizedMovement.objects.filter(
            financial_account=account,
            confidence_details__ignored_reason="replaced_by_bank_file",
            review_state=NormalizedMovement.ReviewState.IGNORED,
        ).count()

    assert replaced()
    remove_from_month(source, str(source.pk), month)
    assert replaced() == 0
    restore_to_month(source, str(source.pk), month)
    assert replaced()


def test_restore_is_refused_when_another_bank_file_covers_the_days(ofx_account):
    _job, bank, user = ofx_account
    first, run, _ = create_source_file(
        organization=bank.organization,
        company=bank.company,
        financial_account=bank,
        filename="primeiro.ofx",
        content=_bank_ofx(("748", "0101", "123"), date(2026, 11, 10)),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    remove_from_month(first, str(first.pk), NOV)
    content = _bank_ofx(("748", "0101", "123"), date(2026, 11, 10)).replace(b"BANCO", b"NOVO")
    second, run, _ = create_source_file(
        organization=bank.organization,
        company=bank.company,
        financial_account=bank,
        filename="segundo.ofx",
        content=content,
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    assert (
        NormalizedMovement.objects.filter(
            source_file=second, review_state=NormalizedMovement.ReviewState.IGNORED
        ).count()
        == 0
    )
    with pytest.raises(StatementActionError, match=r"segundo\.ofx"):
        restore_to_month(second, str(first.pk), NOV)


def _blank_pdf() -> bytes:
    from pypdf import PdfWriter

    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def test_investment_statement_becomes_the_movements_of_its_account(ofx_account, monkeypatch):
    from apps.hub.multisource.investment import parse_investment_text

    _job, bank, user = ofx_account
    monkeypatch.setattr(
        "apps.hub.multisource.investment.read_investment_pdf",
        lambda content: parse_investment_text([PAGE_1, PAGE_2]),
    )
    application = FinancialAccount.objects.create(
        organization=bank.organization,
        company=bank.company,
        name="Aplicação Sicredi",
        bank_code="748",
        account_reference="aplicacao",
        ledger_code="12",
    )
    source, run, _created = create_source_file(
        organization=application.organization,
        company=application.company,
        financial_account=application,
        filename="extrato aplicação.pdf",
        content=_blank_pdf(),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    movements = list(
        NormalizedMovement.objects.filter(source_file=source).order_by("source_reference__line")
    )
    assert [(m.description, m.amount_cents) for m in movements] == [
        ("APLICACAO", 50000),
        ("RESGATE", -40000),
        ("RENDIMENTOS", 1000),
        ("IRRF SOBRE RENDIMENTOS", -200),
    ]
    [row] = month_statements(source, date(2026, 10, 1))
    assert (row["opening"], row["closing"], row["balance_checked"]) == (
        "1.000,00",
        "1.108,00",
        True,
    )


def test_investment_statement_that_does_not_close_is_refused(ofx_account, monkeypatch):
    from apps.hub.multisource.investment import parse_investment_text
    from apps.hub.reconciliation_service import ReconciliationError, _records_from_investment_pdf

    broken = PAGE_2.replace("1.108,00", "1.109,00")
    monkeypatch.setattr(
        "apps.hub.multisource.investment.read_investment_pdf",
        lambda content: parse_investment_text([PAGE_1, broken]),
    )
    with pytest.raises(ReconciliationError, match="não fecha"):
        _records_from_investment_pdf(b"x")


def test_other_pdf_is_not_taken_for_an_investment_statement():
    from apps.hub.reconciliation_service import _records_from_investment_pdf

    assert _records_from_investment_pdf(_blank_pdf()) is None


# Tela: ações do quadro e busca da posição em segundo plano.


def _post(ready, **data):
    url = reverse("hub:reconciliation-source-month-files", args=[ready["source"].pk])
    return ready["client"].post(url, data)


def test_panel_shows_balances_and_actions_on_the_page(ready):
    url = reverse("hub:reconciliation-source-review", args=[ready["source"].pk])
    html = ready["client"].get(url).content.decode()
    assert "Saldo no mês" in html
    assert 'value="remove_statement"' in html and 'value="replace_statement"' in html
    assert "data-confirm=" in html


def test_remove_and_restore_through_the_page(ready):
    source = ready["source"]
    response = _post(ready, action="remove_statement", statement_id=str(source.pk), month="2026-10")
    assert response.status_code == 302 and response.url.endswith("#month-statements-title")
    texts = [str(m) for m in get_messages(response.wsgi_request)]
    assert any("saiu do mês" in text for text in texts)
    assert (
        not NormalizedMovement.objects.filter(source_file=source)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exists()
    )
    response = _post(
        ready, action="restore_statement", statement_id=str(source.pk), month="2026-10"
    )
    assert (
        NormalizedMovement.objects.filter(source_file=source)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .exists()
    )


def test_replace_opens_the_upload_of_the_same_account(ready):
    source = ready["source"]
    response = _post(
        ready, action="replace_statement", statement_id=str(source.pk), month="2026-10"
    )
    assert response.status_code == 302
    assert "open_upload=1" in response.url
    assert f"upload_account={source.financial_account_id}" in response.url


def test_statement_of_another_company_is_refused(ready):
    other = ReconciliationSourceFile.objects.exclude(company=ready["source"].company).first()
    target = str(other.pk) if other else "00000000-0000-0000-0000-000000000000"
    response = _post(ready, action="remove_statement", statement_id=target, month="2026-10")
    texts = [str(m) for m in get_messages(response.wsgi_request)]
    assert any("não encontrado" in text for text in texts)


def test_positions_are_asked_in_the_background_and_followed(ready, monkeypatch):
    calls = []
    monkeypatch.setattr(
        "apps.hub.month_sources_step.request_month_sources",
        lambda **kwargs: calls.append(kwargs) or [],
    )
    monkeypatch.setattr(
        "apps.hub.month_sources_step.position_status",
        lambda *_args: {"state": "waiting", "text": "buscando", "button": ""},
    )
    url = reverse("hub:reconciliation-source-month-files", args=[ready["source"].pk])
    response = ready["client"].post(
        url, {"action": "request_positions", "month": "2026-10"}, HTTP_X_CICA_BACKGROUND="1"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["state"] == "waiting" and "anexos continuam liberados" in body["text"]
    assert len(calls) == 1 and calls[0]["refresh"] is True  # D-530: “Atualizar” pede outra
    response = ready["client"].post(
        url, {"action": "position_status", "month": "2026-10"}, HTTP_X_CICA_BACKGROUND="1"
    )
    assert response.json() == {"state": "waiting", "text": "buscando", "button": ""}
    response = ready["client"].post(url, {"action": "position_status", "month": "x"})
    assert response.status_code == 400


@pytest.mark.parametrize("page", ["month", "statement"])
def test_position_request_refused_explains_why(ready, monkeypatch, page):
    """D-530: sem permissão de pedir ao agente, a resposta explica em vez de um erro sem texto."""

    def refuse(**_kwargs):
        raise PermissionDenied

    monkeypatch.setattr("apps.hub.month_sources_step.request_month_sources", refuse)
    monkeypatch.setattr("apps.hub.dominio_source_requests.request_month_sources", refuse)
    source = ready["source"]
    url = (
        reverse("hub:reconciliation-month-action", args=[source.company_id, "2026-10"])
        if page == "month"
        else reverse("hub:reconciliation-source-month-files", args=[source.pk])
    )
    response = ready["client"].post(
        url, {"action": "request_positions", "month": "2026-10"}, HTTP_X_CICA_BACKGROUND="1"
    )
    assert response.status_code == 400
    assert "Só um usuário do escritório pode pedir" in response.json()["detail"]

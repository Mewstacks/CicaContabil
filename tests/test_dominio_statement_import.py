"""D-447: o extrato importado no Domínio entra no uso direto como extrato da conta. Sintético."""

from __future__ import annotations

from datetime import date

import pytest
from tests.test_dominio_sources import complete, source_office, statement_snapshot  # noqa: F401

from apps.hub.dominio_source_requests import load_snapshot, request_month_sources
from apps.hub.dominio_statement_import import (
    already_posted_in_dominio,
    import_dominio_statement,
    statement_ofx,
)
from apps.hub.models import FinancialAccount, NormalizedMovement, ReconciliationSourceFile
from apps.hub.multisource.common import MultisourceError
from apps.hub.reconciliation import parse_ofx

pytestmark = pytest.mark.django_db


@pytest.fixture
def captured(source_office):  # noqa: F811
    agent, company, user = source_office
    job = request_month_sources(company=company, actor=user, month=date(2026, 10, 1))[0]
    assert complete(agent, job, statement_snapshot(job.scope)).status_code == 200
    job.refresh_from_db()
    account = FinancialAccount.objects.create(
        organization=company.organization,
        company=company,
        name="Banco (extrato do Domínio)",
        bank_code="dominio",
        account_reference="dominio-extrato:37:8",
        ledger_code="8",
    )
    return job, account, user


def test_statement_becomes_an_ofx_of_the_linked_account(captured):
    job, account, _user = captured
    month, content = statement_ofx(load_snapshot(job), account)
    parsed = parse_ofx(content)
    assert month == date(2026, 10, 1)
    assert parsed.account_reference == "dominio-extrato:37:8"
    assert [(t.occurred_on.day, t.amount_cents, t.description) for t in parsed.transactions] == [
        (1, -500, "TARIFA"),
        (2, 10_000, "PIX RECEBIDO CLIENTE A"),
    ]
    # O item 1 do extrato sintético já tem lançamento no Domínio.
    assert [t.external_id for t in parsed.transactions] == ["dominio:1:2", "dominio:1:1:lancado"]
    other = FinancialAccount(
        organization=account.organization,
        company=account.company,
        account_reference="748:0101:123",
        ledger_code="8",
    )
    with pytest.raises(MultisourceError, match="não foi vinculada pelo extrato"):
        statement_ofx(load_snapshot(job), other)
    nine = FinancialAccount(
        organization=account.organization,
        company=account.company,
        account_reference="dominio-extrato:37:9",
        ledger_code="9",
    )
    with pytest.raises(MultisourceError, match="da conta 9"):
        statement_ofx(load_snapshot(job), nine)


def test_import_feeds_direct_use_once_and_marks_what_the_dominio_already_posted(captured):
    job, account, user = captured
    first = import_dominio_statement(job=job, account=account, actor=user)
    assert first["created"] is True and first["month"] == "2026-10-01"
    source = ReconciliationSourceFile.objects.get(financial_account=account)
    assert source.origin == ReconciliationSourceFile.Origin.BANK_STATEMENT
    movements = {m.description: m for m in NormalizedMovement.objects.filter(source_file=source)}
    assert set(movements) == {"TARIFA", "PIX RECEBIDO CLIENTE A"}
    assert already_posted_in_dominio(movements["PIX RECEBIDO CLIENTE A"])
    assert not already_posted_in_dominio(movements["TARIFA"])
    again = import_dominio_statement(job=job, account=account, actor=user)
    assert again["created"] is False
    assert ReconciliationSourceFile.objects.filter(financial_account=account).count() == 1


def test_a_new_collection_imports_only_the_new_items(captured):
    """D-448: o mesmo item do Domínio nunca entra duas vezes, mesmo depois de lançado lá."""
    job, account, user = captured
    import_dominio_statement(job=job, account=account, actor=user)
    later = request_month_sources(
        company=account.company, actor=user, month=date(2026, 10, 1), refresh=True
    )[0]
    items = [
        ("2026-10-02", "PIX RECEBIDO CLIENTE A", "100.00", "D", 1),
        ("2026-10-01", "TARIFA", "5.00", "C", 1),  # agora ligado a lançamento no Domínio
        ("2026-10-03", "PIX RECEBIDO CLIENTE B", "40.00", "D", 0),
    ]
    agent = job.agent
    assert complete(agent, later, statement_snapshot(later.scope, items=items)).status_code == 200
    later.refresh_from_db()
    result = import_dominio_statement(job=later, account=account, actor=user)
    assert result["created"] is True and result["new"] == 1
    descriptions = sorted(
        NormalizedMovement.objects.filter(financial_account=account).values_list(
            "description", flat=True
        )
    )
    assert descriptions == ["PIX RECEBIDO CLIENTE A", "PIX RECEBIDO CLIENTE B", "TARIFA"]
    assert ReconciliationSourceFile.objects.filter(financial_account=account).count() == 2
    nothing = import_dominio_statement(job=later, account=account, actor=user)
    assert nothing == {"created": False, "new": 0, "month": "2026-10-01"}


# D-450: conta vinculada pelo OFX ligada ao extrato do Domínio desde uma competência.


def _bank_ofx(reference_parts, day):
    bank, branch, number = reference_parts
    return (
        "OFXHEADER:100\nDATA:OFXSGML\nVERSION:102\nCHARSET:UTF-8\n\n<OFX><BANKMSGSRSV1>"
        "<STMTTRNRS><STMTRS><CURDEF>BRL<BANKACCTFROM>"
        f"<BANKID>{bank}<BRANCHID>{branch}<ACCTID>{number}</BANKACCTFROM><BANKTRANLIST>"
        f"<STMTTRN><TRNTYPE>DEBIT<DTPOSTED>{day:%Y%m%d}<TRNAMT>-5.00<FITID>BANCO{day:%Y%m%d}"
        "<MEMO>TARIFA</STMTTRN></BANKTRANLIST></STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>\n"
    ).encode()


@pytest.fixture
def ofx_account(captured, settings):
    from django.utils import timezone

    from apps.hub.models import ReconciliationLedgerMapping

    job, _dominio_account, user = captured
    company = job.company
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(company.organization_id)]
    account = FinancialAccount.objects.create(
        organization=company.organization,
        company=company,
        name="Banco por OFX",
        bank_code="748",
        account_reference="748:0101:123",
        ledger_code="8",
    )
    ReconciliationLedgerMapping.objects.create(
        organization=company.organization,
        financial_account=account,
        scope={},
        account_identity={},
        revision="r",
        evidence_reference="sintético",
        reviewed_by=user,
        reviewed_at=timezone.now(),
    )
    return job, account, user


def test_ofx_account_uses_its_own_identity_only_after_it_is_switched(ofx_account):
    from apps.hub.dominio_statement_import import use_dominio_statement

    job, account, user = ofx_account
    with pytest.raises(MultisourceError, match="não foi vinculada pelo extrato"):
        statement_ofx(load_snapshot(job), account)
    assert use_dominio_statement(account=account, start=date(2026, 10, 15), actor=user) is True
    assert use_dominio_statement(account=account, start=date(2026, 10, 1), actor=user) is False
    account.refresh_from_db()
    assert account.dominio_statement_from == date(2026, 10, 1)
    assert account.review_history[-1]["decision"] == "D-450"
    month, content = statement_ofx(load_snapshot(job), account)
    parsed = parse_ofx(content)
    assert month == date(2026, 10, 1)
    # O importador exige a identificação do OFX da conta; ela não muda.
    assert parsed.account_reference == "748:0101:123"
    assert [t.external_id for t in parsed.transactions] == ["dominio:1:2", "dominio:1:1:lancado"]
    result = import_dominio_statement(job=job, account=account, actor=user)
    assert result["created"] is True and result["new"] == 2
    with pytest.raises(MultisourceError, match="já recebe o extrato do Domínio desde 10/2026"):
        use_dominio_statement(account=account, start=date(2026, 11, 1), actor=user)


def test_two_part_ofx_identity_is_rebuilt_the_way_the_reader_joins_it(ofx_account):
    job, account, _user = ofx_account
    FinancialAccount.objects.filter(pk=account.pk).update(
        account_reference="748:1010000000000001", dominio_statement_from=date(2026, 10, 1)
    )
    account.refresh_from_db()
    _month, content = statement_ofx(load_snapshot(job), account)
    assert parse_ofx(content).account_reference == "748:1010000000000001"


def test_month_before_the_start_is_refused(ofx_account):
    job, account, _user = ofx_account
    FinancialAccount.objects.filter(pk=account.pk).update(dominio_statement_from=date(2026, 11, 1))
    account.refresh_from_db()
    with pytest.raises(MultisourceError, match="só desde 11/2026"):
        statement_ofx(load_snapshot(job), account)


def test_switch_is_refused_over_bank_ofx_of_the_same_months(ofx_account):
    from apps.hub.dominio_statement_import import use_dominio_statement
    from apps.hub.reconciliation import import_ofx

    _job, account, user = ofx_account
    import_ofx(
        organization=account.organization,
        company=account.company,
        filename="banco.ofx",
        content=_bank_ofx(("748", "0101", "123"), date(2026, 10, 3)),
        financial_account=account,
        actor=user,
    )
    with pytest.raises(MultisourceError, match="movimento\\(s\\) de OFX do banco em 10/2026"):
        use_dominio_statement(account=account, start=date(2026, 10, 1), actor=user)
    assert use_dominio_statement(account=account, start=date(2026, 11, 1), actor=user) is True


def test_bank_file_after_the_start_replaces_the_dominio_items_of_its_period(ofx_account):
    """D-494: o extrato do banco é aceito depois da competência inicial e prevalece."""
    from apps.hub.dominio_statement_import import import_dominio_statement, use_dominio_statement
    from apps.hub.reconciliation_service import create_source_file, process_run

    job, account, user = ofx_account
    use_dominio_statement(account=account, start=date(2026, 10, 1), actor=user)
    account.refresh_from_db()
    import_dominio_statement(job=job, account=account, actor=user)
    dominio = list(NormalizedMovement.objects.filter(financial_account=account))
    assert dominio and all(m.source_reference["fitid"].startswith("dominio:") for m in dominio)
    days = sorted(m.occurred_on for m in dominio)
    content = _bank_ofx(("748", "0101", "123"), days[0])
    source, run, _created = create_source_file(
        organization=account.organization,
        company=account.company,
        financial_account=account,
        filename="banco-outubro.ofx",
        content=content,
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    bank = NormalizedMovement.objects.get(source_file=source)
    assert bank.review_state != NormalizedMovement.ReviewState.IGNORED
    replaced = [
        m
        for m in NormalizedMovement.objects.filter(financial_account=account).exclude(pk=bank.pk)
        if m.occurred_on == days[0]
    ]
    assert replaced and all(
        m.review_state == NormalizedMovement.ReviewState.IGNORED
        and m.confidence_details["ignored_reason"] == "replaced_by_bank_file"
        for m in replaced
    )


def test_cycle_does_not_import_the_dominio_statement_over_a_bank_file(ofx_account):
    from apps.hub.dominio_statement_import import import_dominio_statement, use_dominio_statement
    from apps.hub.reconciliation_service import create_source_file, process_run

    job, account, user = ofx_account
    use_dominio_statement(account=account, start=date(2026, 10, 1), actor=user)
    account.refresh_from_db()
    _source, run, _created = create_source_file(
        organization=account.organization,
        company=account.company,
        financial_account=account,
        filename="banco-outubro.ofx",
        content=_bank_ofx(("748", "0101", "123"), date(2026, 10, 3)),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    result = import_dominio_statement(job=job, account=account, actor=user)
    assert result["created"] is False and result.get("bank_file") is True
    assert not any(
        m.source_reference.get("fitid", "").startswith("dominio:")
        for m in NormalizedMovement.objects.filter(financial_account=account)
    )


def test_switch_needs_direct_use_and_a_ledger_link(ofx_account, settings):
    from apps.hub.dominio_statement_import import use_dominio_statement
    from apps.hub.models import ReconciliationLedgerMapping

    _job, account, user = ofx_account
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    with pytest.raises(MultisourceError, match="uso direto"):
        use_dominio_statement(account=account, start=date(2026, 10, 1), actor=user)
    ReconciliationLedgerMapping.objects.filter(financial_account=account).delete()
    with pytest.raises(MultisourceError, match="Vincule a conta ao Razão"):
        use_dominio_statement(account=account, start=date(2026, 10, 1), actor=user)


def test_command_switches_the_ofx_account_by_company_and_ledger_codes(ofx_account, membership):
    from io import StringIO

    from django.core.management import call_command

    _job, account, user = ofx_account
    out = StringIO()
    call_command(
        "usar_extrato_dominio",
        ator=str(user.pk),
        empresa="37",
        conta="8",
        desde="2026-10",
        stdout=out,
    )
    assert "ligada ao extrato do Domínio desde 2026-10" in out.getvalue()
    account.refresh_from_db()
    assert account.dominio_statement_from == date(2026, 10, 1)


def test_month_panel_lists_every_account_statement_of_the_month(ofx_account):
    from apps.hub.dominio_statement_import import import_dominio_statement, use_dominio_statement
    from apps.hub.month_statements import month_statements

    job, account, user = ofx_account
    use_dominio_statement(account=account, start=date(2026, 10, 1), actor=user)
    account.refresh_from_db()
    import_dominio_statement(job=job, account=account, actor=user)
    movement = NormalizedMovement.objects.filter(financial_account=account).first()
    rows = month_statements(movement.source_file, date(2026, 10, 1))
    assert len(rows) == 1
    row = rows[0]
    assert row["current"] and row["is_dominio"]
    assert row["origin"] == "Lido do Domínio (conferência)"
    assert row["count"] == NormalizedMovement.objects.filter(financial_account=account).count()
    assert month_statements(movement.source_file, date(2026, 12, 1)) == []
    assert month_statements(movement.source_file, None) == []


# D-495: aba CAIXA da planilha da cliente como extrato da conta Caixa.


def _cashbook_xlsx() -> bytes:
    import io

    from openpyxl import Workbook

    book = Workbook()
    first = book.active
    first.title = "SICREDI"
    first.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    first.append([date(2026, 11, 3), "SAQUE PARA O CAIXA", None, 300.0, None])
    caixa = book.create_sheet("CAIXA")
    caixa.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    caixa.append([date(2026, 11, 3), "SAQUE SICREDI", 300.0, None, None])
    caixa.append([date(2026, 11, 5), "PGTO NF 123 FORNECEDOR", None, 120.5, None])
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def test_cashbook_tab_is_matched_to_its_account_only():
    from apps.hub.reconciliation_service import cashbook_tab_for

    tabs = ["SICREDI", "CAIXA", "CEF"]
    assert cashbook_tab_for("Caixa", tabs) == "CAIXA"
    assert cashbook_tab_for("CAIXA FÍSICO", tabs) == "CAIXA"
    assert cashbook_tab_for("Caixa Econômica Federal", tabs) == "CEF"
    assert cashbook_tab_for("Banco Sicredi", tabs) == "SICREDI"
    assert cashbook_tab_for("Banco do Brasil", tabs) == ""


def test_caixa_tab_becomes_the_statement_of_the_caixa_account(ofx_account):
    from apps.hub.reconciliation_service import create_source_file, process_run

    _job, bank, user = ofx_account
    caixa = FinancialAccount.objects.create(
        organization=bank.organization,
        company=bank.company,
        name="Caixa",
        bank_code="CAIXA",
        account_reference="caixa",
        ledger_code="5",
    )
    source, run, _created = create_source_file(
        organization=caixa.organization,
        company=caixa.company,
        financial_account=caixa,
        filename="Caixa NOVEMBRO 2026.xlsx",
        content=_cashbook_xlsx(),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    movements = list(NormalizedMovement.objects.filter(source_file=source).order_by("occurred_on"))
    assert [(m.occurred_on, m.amount_cents, m.direction) for m in movements] == [
        (date(2026, 11, 3), 30000, NormalizedMovement.Direction.INFLOW),
        (date(2026, 11, 5), -12050, NormalizedMovement.Direction.OUTFLOW),
    ]
    assert movements[1].document_number == "NF 123"


def test_caixa_tab_balance_is_checked_line_by_line(ofx_account):
    """D-495 item 1: saldo da aba diferente do calculado vira alerta do processamento."""
    import io

    from openpyxl import Workbook

    from apps.hub.models import ReconciliationRun
    from apps.hub.reconciliation_service import create_source_file, process_run

    _job, bank, user = ofx_account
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
    sheet.append([None, "SALDO ANTERIOR", None, None, 100.0])
    sheet.append([date(2026, 11, 3), "RECEBIDO SICREDI", 300.0, None, 400.0])
    sheet.append([date(2026, 11, 5), "PGTO NF 123 FORNECEDOR", None, 120.5, 289.5])
    buffer = io.BytesIO()
    book.save(buffer)
    source, run, _created = create_source_file(
        organization=caixa.organization,
        company=caixa.company,
        financial_account=caixa,
        filename="Caixa saldo.xlsx",
        content=buffer.getvalue(),
        origin="bank_statement",
        actor=user,
    )
    process_run(str(run.pk))
    run.refresh_from_db()
    assert run.state == ReconciliationRun.State.COMPLETED_ALERTS
    [alert] = [error for error in run.errors if error["code"] == "balance_mismatch"]
    assert "289.50 vs. 279.50" in alert["message"]
    assert NormalizedMovement.objects.filter(source_file=source).count() == 2


def test_each_ofx_of_one_upload_goes_to_the_account_it_identifies(ofx_account):
    """D-493: vários extratos num envio, cada um na sua conta."""
    from apps.hub.views import _account_for_upload

    _job, bank, _user = ofx_account
    other = FinancialAccount.objects.create(
        organization=bank.organization,
        company=bank.company,
        name="CEF",
        bank_code="104",
        account_reference="104:0001:999",
    )
    office, company = bank.organization, bank.company
    own = _bank_ofx(("748", "0101", "123"), date(2026, 11, 3))
    cef = _bank_ofx(("104", "0001", "999"), date(2026, 11, 3))
    unknown = _bank_ofx(("001", "0001", "555"), date(2026, 11, 3))
    assert _account_for_upload(office, company, bank, "a.ofx", own) == bank
    assert _account_for_upload(office, company, bank, "b.ofx", cef) == other
    assert _account_for_upload(office, company, bank, "c.ofx", unknown) == bank
    assert _account_for_upload(office, company, bank, "d.pdf", cef) == bank

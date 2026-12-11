"""D-496: arquivo do Domínio no leiaute de lote com separador, igual ao modelo da contadora."""

from __future__ import annotations

from datetime import date

import pytest

from apps.hub.accounting_import import export_allowed
from apps.hub.models import AccountingExport, ClientCompany, JournalEntry, JournalLine
from apps.hub.reconciliation_service import (
    ReconciliationError,
    get_accounting_export_adapter,
    render_dominio_separator,
    render_separator_rows,
)
from apps.organizations.models import Organization

pytestmark = pytest.mark.django_db

# Mesmo formato do modelo enviado pela CONTAD (`Tarifas_EXTRATTA_11.2026.txt`), com dados
# sintéticos: |0000|CNPJ|, e para cada lançamento |6000|X|||| e |6100|...||||, CRLF.
MODEL = (
    b"|0000|12345678000190|\r\n"
    b"|6000|X||||\r\n"
    b"|6100|01/11/2026|520266|69853|8,99||TARIFA DE MANUTENCAO - FULANO DE TAL||||\r\n"
    b"|6000|X||||\r\n"
    b"|6100|30/11/2026|520266|201842|1370,19||PAGTO AGUA/LUZ OUTUBRO||||\r\n"
)


@pytest.fixture
def company():
    organization = Organization.objects.create(name="Separador", slug="separador")
    return ClientCompany.objects.create(
        organization=organization,
        name="Empresa sintética",
        dominio_code="212",
        dominio_registration_raw="12.345.678/0001-90",
    )


def entry(company, lines, *, history, on):
    item = JournalEntry.objects.create(
        organization=company.organization,
        company=company,
        occurred_on=on,
        history=history,
        state=JournalEntry.State.APPROVED,
    )
    JournalLine.objects.bulk_create(
        [
            JournalLine(
                organization=company.organization,
                entry=item,
                account_code=code,
                side=side,
                amount_cents=amount,
            )
            for code, side, amount in lines
        ]
    )
    return item


def test_rows_render_byte_for_byte_like_the_model():
    rows = [
        (date(2026, 11, 1), "TARIFA DE MANUTENCAO - FULANO DE TAL", "520266", "69853", 899),
        (date(2026, 11, 30), "PAGTO AGUA/LUZ OUTUBRO", "520266", "201842", 137019),
    ]
    assert render_separator_rows("12345678000190", rows) == MODEL


def test_entries_render_in_date_order_with_company_cnpj(company):
    late = entry(
        company,
        [("520266", "debit", 137019), ("201842", "credit", 137019)],
        history="PAGTO AGUA/LUZ OUTUBRO",
        on=date(2026, 11, 30),
    )
    early = entry(
        company,
        [("69853", "credit", 899), ("520266", "debit", 899)],
        history="TARIFA DE MANUTENCAO - FULANO DE TAL",
        on=date(2026, 11, 1),
    )
    assert render_dominio_separator([late, early]) == MODEL


def test_history_is_ascii_without_separator_or_line_breaks(company):
    item = entry(
        company,
        [("8", "debit", 100000), ("41", "credit", 100000)],
        history="Distribuição de lucros | sócia\nJosé  —  nov/26",
        on=date(2026, 11, 9),
    )
    content = render_dominio_separator([item])
    assert content.decode("ascii").splitlines()[2] == (
        "|6100|09/11/2026|8|41|1000,00||Distribuicao de lucros socia Jose nov/26||||"
    )


def test_one_side_against_many_parts_becomes_one_pair_each(company):
    item = entry(
        company,
        [("8", "debit", 10500), ("1201", "credit", 10000), ("3105", "credit", 500)],
        history="Recebimento NF 30097 com juros",
        on=date(2026, 11, 3),
    )
    lines = render_dominio_separator([item]).decode("ascii").splitlines()
    assert lines[1:] == [
        "|6000|X||||",
        "|6100|03/11/2026|8|3105|5,00||Recebimento NF 30097 com juros||||",
        "|6000|X||||",
        "|6100|03/11/2026|8|1201|100,00||Recebimento NF 30097 com juros||||",
    ]


def test_company_without_cnpj_is_refused(company):
    company.dominio_registration_raw = ""
    company.save(update_fields=["dominio_registration_raw"])
    item = entry(
        company,
        [("8", "debit", 100), ("41", "credit", 100)],
        history="Tarifa",
        on=date(2026, 11, 3),
    )
    with pytest.raises(ReconciliationError, match="CNPJ"):
        render_dominio_separator([item])


def test_separator_is_chosen_by_layout_and_lote19_stays_for_internal_calls(settings, company):
    sep = get_accounting_export_adapter("dominio", "separador")
    assert sep.version == "dominio-lote-separador-v1"
    assert get_accounting_export_adapter("dominio", "lote19").version == "dominio-lote19-v1"
    # Homologação e prévia sem leiaute mantêm a versão já registrada.
    assert get_accounting_export_adapter("dominio").version == "dominio-lote19-v1"
    with pytest.raises(ReconciliationError):
        get_accounting_export_adapter("dominio", "outro")
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(company.organization_id)]
    for version in ("dominio-lote-separador-v1", "dominio-lote19-v1"):
        assert export_allowed(company.organization, AccountingExport.Target.DOMINIO, version)
    assert not export_allowed(company.organization, AccountingExport.Target.DOMINIO, "x-v1")


# D-499: centro de custo no registro 6110 do leiaute oficial do Domínio.


def _with_centers(company, debit_center, credit_center, *, on=date(2026, 11, 5)):
    item = JournalEntry.objects.create(
        organization=company.organization,
        company=company,
        occurred_on=on,
        history="TARIFA",
        state=JournalEntry.State.APPROVED,
    )
    JournalLine.objects.bulk_create(
        [
            JournalLine(
                organization=company.organization,
                entry=item,
                account_code="227",
                side="debit",
                amount_cents=4322,
                cost_center_code=debit_center,
            ),
            JournalLine(
                organization=company.organization,
                entry=item,
                account_code="8",
                side="credit",
                amount_cents=4322,
                cost_center_code=credit_center,
            ),
        ]
    )
    return item


def test_rows_with_cost_center_get_the_6110_child_record():
    rows = [
        (date(2026, 11, 1), "TARIFA", "227", "8", 899),
        (date(2026, 11, 2), "PAGTO", "520266", "8", 137019),
    ]
    assert render_separator_rows("12345678000190", rows, [("12", ""), ("", "")]) == (
        b"|0000|12345678000190|\r\n"
        b"|6000|X||||\r\n"
        b"|6100|01/11/2026|227|8|8,99||TARIFA||||\r\n"
        b"|6110|12||8,99|\r\n"
        b"|6000|X||||\r\n"
        b"|6100|02/11/2026|520266|8|1370,19||PAGTO||||\r\n"
    )


def test_without_cost_center_the_file_is_unchanged():
    rows = [
        (date(2026, 11, 1), "TARIFA DE MANUTENCAO - FULANO DE TAL", "520266", "69853", 899),
        (date(2026, 11, 30), "PAGTO AGUA/LUZ OUTUBRO", "520266", "201842", 137019),
    ]
    assert render_separator_rows("12345678000190", rows, [("", ""), ("", "")]) == MODEL


def test_entry_cost_center_goes_to_the_counterpart_only(company, monkeypatch):
    monkeypatch.setattr("apps.hub.reconciliation_service._bank_ledger_code", lambda entry: "8")
    content = render_dominio_separator([_with_centers(company, "12", "12")])
    assert content.endswith(b"|6100|05/11/2026|227|8|43,22||TARIFA||||\r\n|6110|12||43,22|\r\n")


def test_entry_without_bank_keeps_both_centers(company):
    content = render_dominio_separator([_with_centers(company, "12", "7")])
    assert b"|6110|12|7|43,22|\r\n" in content


def test_non_numeric_cost_center_is_refused(company):
    with pytest.raises(ReconciliationError, match="Centro de custo"):
        render_dominio_separator([_with_centers(company, "ADM", "")])

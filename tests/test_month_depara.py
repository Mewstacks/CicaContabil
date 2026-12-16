"""D-520: DE-PARA completo da empresa na competência. Dados fictícios."""

from __future__ import annotations

from datetime import date

import pytest
from django.test import Client
from django.urls import reverse
from tests.test_depara_ledger import BASE, _load, setup  # noqa: F401  (fixture reuse)
from tests.test_direct_use import OCTOBER_BANK, OCTOBER_LEDGER, _october
from tests.test_month_company import _second_statement

import apps.hub.depara_ai_auto as ai
from apps.accounts.models import User
from apps.hub import depara_ai_complete as complete
from apps.hub.models import (
    ClientCompany,
    FinancialAccount,
    IndependentLedgerRecord,
    JournalLine,
    MovementReconciliation,
    NormalizedMovement,
    ProductModule,
    ReconciliationRule,
)
from apps.hub.month_depara import Row, _same_totals, build
from apps.organizations.models import Membership, Organization
from apps.platform.models import TenantContract

pytestmark = pytest.mark.django_db
OCT = date(2026, 10, 1)


@pytest.fixture
def month(setup, settings):  # noqa: F811
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(setup["org"].pk)]
    _load(setup, BASE)
    _october(setup, OCTOBER_BANK, OCTOBER_LEDGER)
    return setup


def _url(month):
    return reverse("hub:reconciliation-month-depara", args=[month["company"].pk, "2026-10"])


def _draft(month, word="DEPOSITO QUALQUER", contra="3.1"):
    """Uma linha da IA em rascunho, como a D-487 cria."""
    pattern = next(p for p in complete.patterns(month["account"]) if word in p.sample.description)
    assert complete._create_line(
        month["account"], pattern, contra, "motivo fictício", complete.SOURCE, [], []
    )
    return ReconciliationRule.objects.get(name__startswith=ai.RULE_PREFIX)


def _split(text, month_number, first="4.1", second="5.1"):
    """Divide o lançamento do Razão ligado ao movimento em duas contrapartidas."""
    link = MovementReconciliation.objects.filter(
        movement__description=text, movement__occurred_on__month=month_number, state="confirmed"
    ).first()
    record = IndependentLedgerRecord.objects.get(entry=link.entry)
    line = link.entry.lines.exclude(pk=record.bank_line_id).get()
    total = line.amount_cents
    JournalLine.objects.filter(pk=line.pk).update(account_code=first, amount_cents=total - 100)
    JournalLine.objects.create(
        organization_id=line.organization_id,
        entry=link.entry,
        account_code=second,
        side=line.side,
        amount_cents=100,
    )
    return link.movement, total


def _rows(month):
    [section] = build(month["company"], OCT)["sections"]
    return section["rows"]


def test_every_movement_of_the_month_is_in_the_table(month):
    table = build(month["company"], OCT)
    movements = NormalizedMovement.objects.filter(
        financial_account=month["account"],
        source_file__origin="bank_statement",
        occurred_on__month=10,
    )
    assert table["movements"] == movements.count() > 0
    assert table["movements"] == table["defined"] + table["draft"] + table["missing"]
    assert "DEPOSITO QUALQUER" in {r["description"] for r in _rows(month) if r["source"] == "none"}
    # Só a competência pedida: o que é só de setembro não aparece.
    assert build(month["company"], date(2026, 8, 1))["sections"] == []


def test_split_entry_shows_every_account_with_its_value(month):
    link = MovementReconciliation.objects.filter(
        movement__occurred_on__month=9, state="confirmed"
    ).first()
    text = link.movement.description
    _movement, total = _split(text, 9)
    [section] = build(month["company"], date(2026, 9, 1))["sections"]
    row = next(r for r in section["rows"] if len(r["debit"]) + len(r["credit"]) == 3)
    sides = [*row["debit"], *row["credit"]]
    assert {item["code"] for item in sides} == {"1.1", "4.1", "5.1"}
    assert next(i for i in sides if i["code"] == "5.1")["amount"] == "1,00"
    assert row["source"] == "ledger" and total > 100


def test_same_accounts_and_total_become_one_line():
    """Dados fictícios: 2 resgates no extrato, 3 no Razão, nas mesmas contas e com o mesmo total."""
    lines = {("debit", "1.1"): 900, ("credit", "3.1"): 900}
    bank = Row("RESGATE", "inflow", "rule", 2, 900, dict(lines))
    booked = Row("VLR REF RESGATE", "inflow", "ledger_only", 3, 900, dict(lines))
    assert _same_totals([bank, booked]) == [bank] and bank.source == "ledger"
    other = Row("VLR REF RESGATE", "inflow", "ledger_only", 3, 800, dict(lines))
    bank.source = "rule"
    assert _same_totals([bank, other]) == [bank, other] and bank.source == "rule"


def test_split_entry_retires_and_blocks_the_ai_line(month):
    rule = _draft(month)
    assert next(r for r in _rows(month) if r["source"] == "draft")["rule_id"] == rule.pk
    _load(month, [("DEPOSITO QUALQUER", 7000, "3.1")], month="11", tag="n")
    rule.refresh_from_db()
    ReconciliationRule.objects.filter(pk=rule.pk).update(state="draft")
    _split("DEPOSITO QUALQUER", 11)
    # Antes da rotina: a página não oferece a linha e ninguém consegue aprovar.
    assert not [r for r in _rows(month) if r["source"] == "draft"]
    rule.refresh_from_db()
    with pytest.raises(ValueError, match="outra conta"):
        complete.approve(rule=rule, actor=month["user"])
    assert ai.retire_contradicted(month["account"]) == 1
    rule.refresh_from_db()
    assert rule.state == "disabled"


def test_approved_rule_is_kept_even_if_the_razao_splits_later(month):
    rule = _draft(month)
    complete.approve(rule=rule, actor=month["user"])
    _load(month, [("DEPOSITO QUALQUER", 7000, "3.1")], month="11", tag="n")
    _split("DEPOSITO QUALQUER", 11)
    ai.retire_contradicted(month["account"])
    rule.refresh_from_db()
    assert rule.state == "active"


def test_page_lists_and_approves_the_line(month):
    rule = _draft(month)
    html = month["client"].get(_url(month)).content.decode()
    assert "DE-PARA de outubro de 2026" in html and "Aprovar tudo o que está a aprovar (1)" in html
    assert "DEPOSITO QUALQUER" in html and "Conta 3.1" in html
    month["client"].post(_url(month), {"rule_id": str(rule.pk)})
    rule.refresh_from_db()
    assert rule.state == "active"
    assert not [r for r in _rows(month) if r["source"] in ("draft", "none") and r["rule_id"]]


def test_only_a_line_of_the_page_can_be_approved(month):
    rule = _draft(month)
    other = "00000000-0000-0000-0000-000000000000"
    month["client"].post(_url(month), {"rule_id": other})
    Membership.objects.update(role="auditor")
    assert "Aprovar" not in month["client"].get(_url(month)).content.decode()
    month["client"].post(_url(month), {"action": "approve_all"})
    rule.refresh_from_db()
    assert rule.state == "draft"


def test_page_needs_direct_use_and_tells_an_empty_month(month, settings):
    empty = reverse("hub:reconciliation-month-depara", args=[month["company"].pk, "2026-07"])
    assert "Nenhum movimento em julho de 2026" in month["client"].get(empty).content.decode()
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    assert month["client"].get(_url(month)).status_code == 404


def test_account_with_more_movements_comes_first(month):
    _second_statement(month)  # conta “Itaú” com 1 movimento
    FinancialAccount.objects.filter(pk=month["account"].pk).update(name="Zeta")
    names = [s["account"].name for s in build(month["company"], OCT)["sections"]]
    assert names == ["Zeta", "Itaú"]


def test_month_page_links_to_the_depara(month):
    page = reverse("hub:reconciliation-month", args=[month["company"].pk, "2026-10"])
    assert _url(month) in month["client"].get(page).content.decode()


def test_another_office_never_opens_or_approves(month, settings):
    """Com o uso direto ligado nos dois escritórios, a empresa do outro não existe."""
    rule = _draft(month)
    other = Organization.objects.create(name="Outro Escritório", slug="outro-escritorio-d520")
    ProductModule.objects.create(organization=other, code="reconciliation", enabled=True)
    TenantContract.objects.create(
        organization=other, status="active", selected_modules=["reconciliation"]
    )
    user = User.objects.create_user("outro@depara.test", "safe-test-password-123")
    Membership.objects.create(organization=other, user=user, role="owner")
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = [str(month["org"].pk), str(other.pk)]
    own = ClientCompany.objects.create(organization=other, name="Empresa B", dominio_code="T2")
    client = Client()
    client.force_login(user)
    session = client.session
    session["hub_organization_id"] = str(other.pk)
    session.save()
    # Controle: a página do próprio escritório resolve a empresa (404 só por não ter movimento).
    assert client.get(f"/app/empresas/{own.pk}/").status_code == 200
    assert client.get(_url(month)).status_code == 404
    assert client.post(_url(month), {"rule_id": str(rule.pk)}).status_code == 404
    assert client.post(_url(month), {"action": "approve_all"}).status_code == 404
    rule.refresh_from_db()
    assert rule.state == "draft"


def _pdf_text(content):
    from io import BytesIO

    from pypdf import PdfReader

    return " ".join(
        " ".join(page.extract_text() for page in PdfReader(BytesIO(content)).pages).split()
    )


def test_depara_is_saved_as_pdf_with_the_content_of_the_page(month):
    """D-527: o arquivo tem cada conta, histórico, destino e valor que a página mostra."""
    type(month["company"]).objects.filter(pk=month["company"].pk).update(name="Ação <b> & Cia")
    _draft(month)
    html = month["client"].get(_url(month)).content.decode()
    assert 'href="?format=pdf"' in html
    response = month["client"].get(_url(month), {"format": "pdf"})
    assert response.status_code == 200 and response["Content-Type"] == "application/pdf"
    assert response["Content-Disposition"].endswith('filename="de-para-acao-b-cia-2026-10.pdf"')
    assert "no-store" in response["Cache-Control"]
    text = _pdf_text(response.content)
    assert "DE-PARA de outubro de 2026" in text and "Ação <b> & Cia" in text
    table = build(month["company"], OCT)
    assert f"Movimentos: {table['movements']}" in text and "A aprovar" in text
    for section in table["sections"]:
        assert section["account"].name in text
        for row in section["rows"]:
            assert " ".join(row["description"].split()) in text
            assert f"R$ {row['total']}" in text and row["label"] in text
            assert all(item["code"] in text for item in row["debit"] + row["credit"])


def test_depara_pdf_follows_the_access_of_the_page(month, settings):
    empty = reverse("hub:reconciliation-month-depara", args=[month["company"].pk, "2026-07"])
    page = month["client"].get(empty, {"format": "pdf"})
    assert page["Content-Type"].startswith("text/html") and b"Salvar em PDF" not in page.content
    assert month["client"].get(_url(month), {"format": "pdf"}).content.startswith(b"%PDF")
    Membership.objects.update(role="auditor")  # sem acesso à empresa, nem página nem PDF
    assert month["client"].get(_url(month)).status_code == 404
    assert month["client"].get(_url(month), {"format": "pdf"}).status_code == 404
    Membership.objects.update(role="owner")
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    assert month["client"].get(_url(month), {"format": "pdf"}).status_code == 404


def test_depara_pdf_splits_an_entry_with_many_accounts():
    from types import SimpleNamespace

    from apps.hub.month_depara_pdf import depara_pdf

    many = [{"code": str(n), "name": f"Conta {n}", "amount": "1,00"} for n in range(1000, 1150)]
    row = {
        "description": "FOLHA FICTICIA",
        "direction": "Saída",
        "count": 1,
        "total": "150,00",
        "label": "No Razão",
        "debit": many,
        "credit": [],
    }
    section = {
        "account": SimpleNamespace(name="Banco"),
        "rows": [row],
        "movements": 1,
        "contras": 150,
    }
    totals = {"movements": 1, "defined": 1, "draft": 0, "missing": 0, "sections": [section]}
    text = _pdf_text(depara_pdf("Empresa", "outubro de 2026", totals))
    assert "Conta 1000" in text and "Conta 1149" in text and "Página 2" in text


def test_depara_pdf_starts_the_long_table_on_the_first_page():
    from io import BytesIO
    from types import SimpleNamespace

    from pypdf import PdfReader

    from apps.hub.month_depara_pdf import depara_pdf

    rows = [
        {
            "description": f"PIX FICTICIO {n}",
            "direction": "Entrada",
            "count": 1,
            "total": "1,00",
            "label": "Sem conta",
            "debit": [],
            "credit": [],
        }
        for n in range(1, 81)
    ]
    section = {
        "account": SimpleNamespace(name="Banco"),
        "rows": rows,
        "movements": 80,
        "contras": 0,
    }
    totals = {"movements": 80, "defined": 0, "draft": 0, "missing": 80, "sections": [section]}
    pages = PdfReader(BytesIO(depara_pdf("Empresa", "outubro de 2026", totals))).pages
    assert "PIX FICTICIO 1\n" in pages[0].extract_text() + "\n"
    assert "PIX FICTICIO 80" in pages[-1].extract_text()
    assert all("Histórico (DE)" in page.extract_text() for page in pages)  # cabeçalho repetido

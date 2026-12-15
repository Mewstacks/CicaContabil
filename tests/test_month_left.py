"""D-516: “Ficaram de fora” ajustado e resolvido na própria tabela. Dados fictícios."""

from __future__ import annotations

import re

import pytest
from django.urls import reverse
from tests.test_all_accounts_ledger import booked  # noqa: F401
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_ledger_other_shapes import _razao, yields  # noqa: F401
from tests.test_month_autofile import _download, _generate, cnpj  # noqa: F401
from tests.test_month_close import office  # noqa: F401
from tests.test_month_company import _second_statement, _url
from tests.test_month_missing import _review, _summary, _user, ready  # noqa: F401
from tests.test_month_only_missing import _in_razao, _movement

from apps.audit.models import AuditEvent
from apps.hub.models import AccountingExport, JournalEntry, MonthSourcesSummary
from apps.hub.month_autofile import release_for_reading
from apps.hub.month_left import (
    LAUNCH,
    LAUNCHED_ACTION,
    SKIP,
    LeftOutError,
    _planned_accounts,
    carry,
    decide,
    left_groups,
    row_keys,
    settle,
    undo,
)
from apps.hub.month_missing import FLAGGED_REASON, NO_REFERENCE, without_booked
from apps.hub.month_rules import with_rules

pytestmark = pytest.mark.django_db
BAIXA = "Baixa NF 70 parc. 1/1 — PAPELARIA FICTICIA — extrato linha 4"


def _row(history, amount, reason, **extra):
    return {
        "date": "2026-10-15",
        "history": history,
        "amount": amount,
        "reason": reason,
        **extra,
    }


@pytest.fixture
def left(ready, cnpj):  # noqa: F811
    """Uma baixa com as contas achadas e um PIX que os documentos não explicaram."""
    ready["pix"] = _movement(ready, "PIX FICTICIO", -1200)
    ready["summary"] = _summary(
        ready,
        {
            "error": "",
            "entries": [],
            "total": "0,00",
            "already": 0,
            "already_entries": [],
            "posted": None,
            "left_out": [
                _row(BAIXA, "68,00", NO_REFERENCE, debit="500", credit="4"),
                _row("PIX FICTICIO", "12,00", FLAGGED_REASON),
            ],
        },
    )
    ready["summary"].summary["auto_file"] = True
    ready["summary"].save()
    return ready


def _missing(left):
    return MonthSourcesSummary.objects.get(source_file=left["source"]).summary["missing"]


def _open(left):
    missing = without_booked(left["source"], _missing(left))
    return {row["history"]: row for row in left_groups(left["source"], {}, missing)}


def _post(left, action, **data):
    url = reverse("hub:reconciliation-source-month-files", args=[left["source"].pk])
    return left["client"].post(url, {"action": action, **data}, follow=True)


def _hand_entries():
    return JournalEntry.objects.filter(purpose="month_close").exclude(state="invalid")


def _lines(entry):
    return {(line.side, line.account_code, line.amount_cents) for line in entry.lines.all()}


def test_the_table_shows_the_accounts_and_the_buttons(left):
    html = _review(left)
    rows = _open(left)
    table = html[html.index('id="month-missing-left"') :]
    baixa, pix = rows[BAIXA], rows["PIX FICTICIO"]
    assert f'name="debit-{baixa["key"]}" value="500 Conta 500"' in table
    assert f'value="left:launch:{baixa["key"]}"' in table and "Não lançar" in table
    # a conta do banco não muda; só a outra é digitada
    assert pix["fixed"] == "credit" and pix["credit"] == "8"
    assert re.search(rf'type="hidden" name="credit-{pix["key"]}"', table)
    assert re.search(rf'type="text"[^>]*name="debit-{pix["key"]}"', table)
    assert '<option value="227 Conta 227">' in table


def test_launching_goes_to_the_month_file(left):
    rows = _open(left)
    key = rows["PIX FICTICIO"]["key"]
    html = _post(left, f"left:launch:{key}", **{f"debit-{key}": "227 Conta 227"}).content.decode()
    entry = _hand_entries().get()
    assert _lines(entry) == {("debit", "227", 1200), ("credit", "8", 1200)}
    assert entry.movement == left["pix"] and entry.state == "exported"
    assert str(entry.pk) in AccountingExport.objects.get(state="ready").entry_ids
    assert "PIX FICTICIO" not in _open(left)
    assert "Resolvidos por você (1)" in html and "No arquivo do Domínio" in html
    assert AuditEvent.objects.filter(action=LAUNCHED_ACTION).count() == 1


def test_all_filled_rows_at_once(left):
    rows = _open(left)
    data = {"row": [row["key"] for row in rows.values()]}
    for row in rows.values():
        data[f"debit-{row['key']}"] = row["debit"]
        data[f"credit-{row['key']}"] = row["credit"]
    _post(left, "left:all", **data)
    assert [entry.history for entry in _hand_entries()] == [BAIXA]  # o PIX estava sem débito


def test_not_launching_only_leaves_the_list_and_can_be_undone(left):
    _post(left, f"left:skip:{_open(left)[BAIXA]['key']}")
    assert BAIXA not in _open(left) and not _hand_entries().exists()
    item = _missing(left)["decisions"][0]
    assert (item["kind"], item["entry"]) == (SKIP, "")
    _post(left, f"left:undo:{item['id']}")
    assert BAIXA in _open(left)


@pytest.mark.parametrize(
    ("debit", "text"),
    [("", "informe a conta"), ("99999", "não existe no plano"), ("8", "mesma conta")],
)
def test_wrong_accounts_change_nothing(left, debit, text):
    key = _open(left)["PIX FICTICIO"]["key"]
    html = _post(left, f"left:launch:{key}", **{f"debit-{key}": debit}).content.decode()
    assert text in html and not _hand_entries().exists()
    assert not _missing(left).get("decisions")


def test_account_by_name(left):
    key = _open(left)["PIX FICTICIO"]["key"]
    _post(left, f"left:launch:{key}", **{f"debit-{key}": "conta 227"})
    assert ("debit", "227", 1200) in _lines(_hand_entries().get())


def test_what_the_razao_has_is_refused(left):
    key = _open(left)["PIX FICTICIO"]["key"]
    _in_razao(left, left["pix"], [("227", "debit", 1200), ("8", "credit", 1200)])
    with pytest.raises(LeftOutError):
        decide(source=left["source"], choices={key: ("227", "8")}, kind=LAUNCH, actor=_user(left))
    assert not _hand_entries().exists()


def test_undo_takes_it_out_of_the_open_file_but_not_of_a_downloaded_one(left):
    user, source = _user(left), left["source"]
    for downloaded in (False, True):
        decide(
            source=source,
            choices={_open(left)[BAIXA]["key"]: ("500", "4")},
            kind=LAUNCH,
            actor=user,
        )
        export = _generate(left).export
        if downloaded:
            _download(left, export)
        item = _missing(left)["decisions"][0]["id"]
        if downloaded:
            with pytest.raises(LeftOutError, match="já baixado"):
                undo(source=source, decision_id=item, actor=user)
            assert _hand_entries().count() == 1
        else:
            undo(source=source, decision_id=item, actor=user)
            export.refresh_from_db()
            assert export.state == "discarded" and not _hand_entries().exists()


def _decided(left):
    decide(
        source=left["source"],
        choices={_open(left)[BAIXA]["key"]: ("500", "4")},
        kind=LAUNCH,
        actor=_user(left),
    )


def _read_again(left, **missing):
    """A leitura nova monta a lista do zero e guarda as decisões."""
    new = {**_missing(left), **missing}
    new.pop("decisions")
    carry(left["source"], left["summary"].month, new)
    summary = MonthSourcesSummary.objects.get(source_file=left["source"])
    summary.summary = {**summary.summary, "missing": new}
    summary.save()


def test_reading_again_keeps_the_decision(left):
    _decided(left)
    _read_again(left)
    settle(left["source"], _user(left))
    assert BAIXA not in _open(left) and _hand_entries().count() == 1


def test_the_same_entry_in_the_new_reading_is_not_doubled(left):
    _decided(left)
    entry = {"date": "2026-10-15", "history": BAIXA, "lines": [["500", "4", 6800]], "movement": ""}
    _read_again(left, left_out=[], entries=[entry])
    _generate(left)
    assert _hand_entries().count() == 1 and not _missing(left)["entries"]


def test_what_dominio_has_in_the_new_reading_withdraws_the_entry(left):
    _decided(left)
    _read_again(left, left_out=[])
    assert _generate(left).export is None
    assert not _hand_entries().exists() and not _missing(left)["decisions"]


def test_sending_the_documents_again_opens_the_file_with_it(left):
    _decided(left)
    export = _generate(left).export
    release_for_reading(
        company=left["company"],
        month=left["summary"].month,
        files=[left["source"]],
        actor=_user(left),
    )
    export.refresh_from_db()
    assert export.state == "discarded" and _hand_entries().get().state == "approved"


def test_the_month_page_has_the_same_table(left):
    html = left["client"].get(_url(left)).content.decode()
    key = _open(left)[BAIXA]["key"]
    assert f'value="left:launch:{key}"' in html and 'id="contas-do-plano"' in html
    response = _post(left, f"left:skip:{key}", next=_url(left))
    assert response.redirect_chain[-1][0] == f"{_url(left)}#ficaram-{left['source'].pk}"


@pytest.mark.parametrize("payer", ["first", "second", "unknown"])
def test_the_same_settlement_read_with_two_statements_is_shown_once(left, payer):
    """D-506: cada extrato é lido com os mesmos documentos e traz a mesma baixa."""
    other = _second_statement(left)
    first = MonthSourcesSummary.objects.get(source_file=left["source"])

    def movements(own):
        part = {"label": "NF 70 · parcela 1/1", "source": "extrato linha 4"}
        return [{"account": "extrato" if own else "OUTRA", "amount": "-68,00", "parts": [part]}]

    known = payer != "unknown"
    first.summary["movements"] = movements(payer == "first") if known else []
    first.save()
    MonthSourcesSummary.objects.create(
        organization=left["org"],
        source_file=other,
        company=left["company"],
        month=first.month,
        summary={
            "movements": movements(payer == "second") if known else [],
            "missing": {"error": "", "entries": [], "left_out": [_missing(left)["left_out"][0]]},
        },
    )

    def shown():
        result = []
        for source in (left["source"], other):
            data = MonthSourcesSummary.objects.get(source_file=source).summary
            view = without_booked(source, data["missing"])
            result.append(BAIXA in {row["history"] for row in view["left_out"]})
        return result

    assert shown() == ([False, True] if payer == "second" else [True, False])
    source = other if payer == "second" else left["source"]
    key = row_keys([_missing(left)["left_out"][0]])[0]
    decide(source=source, choices={key: ("500", "4")}, kind=LAUNCH, actor=_user(left))
    assert shown() == [False, False] and _hand_entries().count() == 1


def test_who_only_reads_has_no_buttons(left):
    from django.template.loader import render_to_string

    from apps.hub.month_sources_step import left_view
    from apps.organizations.models import Membership

    shown = left_view(left["source"], without_booked(left["source"], _missing(left)), {})
    html = render_to_string("hub/partials/left_out_table.html", {"missing": shown})
    assert BAIXA in html and "<button" not in html and "<input" not in html
    assert "não tem certeza" not in html and "não sabe o motivo" not in html  # D-519
    key = _open(left)[BAIXA]["key"]
    Membership.objects.update(role="auditor")
    _post(left, f"left:skip:{key}")
    assert not _missing(left).get("decisions")


def test_accounts_of_a_list_saved_before():
    """A lista guardada antes da D-516 não tem as contas: elas saem do texto da sugestão."""
    part = {
        "label": "NF 70 · parcela 1/1 · PAPELARIA FICTICIA",
        "source": "extrato linha 4",
        "suggestion": "banco: 4 PAGAMENTO DE FORNECEDORES; baixa: 7000 PAPELARIA; retencao: 82 X",
    }
    row = {"history": BAIXA}
    summary = {"movements": [{"amount": "-68,00", "parts": [part]}]}
    assert _planned_accounts(row, summary) == ("7000", "4")
    summary["movements"][0]["amount"] = "68,00"
    assert _planned_accounts(row, summary) == ("4", "7000")
    part["suggestion"] = "banco: 4 PAGAMENTO; baixa: 7000 PAPELARIA + 7001 PAPELARIA"
    assert _planned_accounts(row, summary) == ("", "")


# Rendimento do mês (D-515) na mesma tabela


@pytest.fixture
def income(yields, settings):  # noqa: F811
    _razao(yields, [("2026-10-31", "RENDIMENTO DO MES", 700)])
    rows = [
        ("2026-10-05", "RENDIMENTOS", "10,00"),
        ("2026-10-05", "IRRF SOBRE RENDIMENTOS", "2,00"),
        ("2026-10-20", "RENDIMENTOS", "5,00"),
        ("2026-10-20", "IRRF SOBRE RENDIMENTOS", "1,00"),
    ]
    MonthSourcesSummary.objects.create(
        organization=yields["org"],
        source_file=yields["source"],
        company=yields["company"],
        month="2026-10-01",
        summary={
            "missing": {
                "error": "",
                "entries": [],
                "left_out": [
                    {"date": day, "history": text, "amount": amount, "reason": FLAGGED_REASON}
                    for day, text, amount in rows
                ],
            }
        },
    )
    return yields


def test_income_is_one_row_and_only_the_difference_is_launched(income):
    from tests.test_ledger_other_shapes import INVESTMENT, _list

    source, user = income["source"], income["user"]
    row = next(iter(_open(income).values()))
    assert list(_open(income)) == ["Diferença de rendimentos de 10/2026"]
    assert (row["count"], row["amount"], row["fixed"]) == (4, "5,00", "debit")
    assert (row["debit"], row["credit"]) == (INVESTMENT, "3.1")  # a receita usada no Razão
    # D-518: a linha mostra a conta dos dois lados e de que lado está a diferença
    assert "10/2026 não é igual no extrato e no Domínio" in row["gap"]["title"]
    assert [(line["label"], line["amount"], line["detail"]) for line in row["gap"]["lines"]] == [
        (
            "Extrato",
            "12,00",
            "R$ 15,00 de rendimentos menos R$ 3,00 de descontos (IRRF e IOF), em 4 movimentos",
        ),
        ("Domínio", "7,00", "1 lançamento, de 31/10/2026"),
        ("Diferença", "5,00", "a mais no extrato"),
    ]
    decide(source=source, choices={row["key"]: ("", "3.1")}, kind=LAUNCH, actor=user)
    entry = _hand_entries().get()
    assert _lines(entry) == {("debit", INVESTMENT, 500), ("credit", "3.1", 500)}
    assert not _open(income)
    data = with_rules(income["bank_source"], _list(income))  # some também do passo 2
    assert [item["description"] for item in data["flagged"]] == ["RESGATE"]
    settle(source, user)
    assert _hand_entries().count() == 1


def test_income_difference_changed_by_the_razao_is_withdrawn(income):
    row = next(iter(_open(income).values()))
    decide(
        source=income["source"],
        choices={row["key"]: ("", "3.1")},
        kind=LAUNCH,
        actor=income["user"],
    )
    _razao(income, [("2026-10-31", "RENDIMENTO COMPLEMENTO", 500)], tag="b")
    settle(income["source"], income["user"])
    assert not _hand_entries().exists()

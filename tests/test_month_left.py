"""D-516: “Ficaram de fora” ajustado e resolvido na própria tabela. Dados fictícios."""

from __future__ import annotations

import hashlib
import re

import pytest
from django.core.files.base import ContentFile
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
from apps.hub.models import (
    AccountingExport,
    IndependentLedgerRecord,
    JournalEntry,
    JournalLine,
    LedgerAccount,
    MonthSourcesSummary,
    ReconciliationRule,
)
from apps.hub.month_autofile import release_for_reading
from apps.hub.month_left import (
    FROM_AI,
    FROM_LEDGER,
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


def _income(income):
    """O que falta do rendimento do mês, com as partes (D-523)."""
    missing = without_booked(income["source"], _missing(income))
    rows = [r for r in left_groups(income["source"], {}, missing) if r["kind"] == "gap"]
    return rows[0] if rows else None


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
    table = html[html.index('id="para-voce-decidir"') :]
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


def _second_account(left, rows):
    """Outra conta do mês com a lista dela."""
    other = _second_statement(left)
    MonthSourcesSummary.objects.create(
        organization=left["org"],
        source_file=other,
        company=left["company"],
        month=left["summary"].month,
        summary={"missing": {"error": "", "entries": [], "left_out": rows}},
    )
    return other


def test_one_list_has_every_account_of_the_month(left):
    """D-524: os itens da outra conta aparecem, são ajustados e lançados nesta página."""
    row = {**_row("TARIFA ITAU", "12,00", FLAGGED_REASON), "date": "2026-10-20"}
    other = _second_account(left, [row])
    other_url = reverse("hub:reconciliation-source-month-files", args=[other.pk])
    page = reverse("hub:reconciliation-source-review", args=[left["source"].pk])
    key = row_keys([row])[0]

    html = _review(left)
    block = html[html.index('id="para-voce-decidir"') : html.index("month-files-again")]
    own, second = block.split(f'id="ficaram-{other.pk}"')
    assert "Para você decidir (3)" in own and "PIX FICTICIO" in own and "TARIFA ITAU" not in own
    assert "Itaú (1)" in second and f'action="{other_url}"' in second
    assert f'value="left:launch:{key}"' in second and "para decidir</span>" not in block
    assert html.count('id="contas-do-plano"') == 1
    assert "Falta decidir 3 itens" in html  # o aviso do passo 3 soma o mês

    response = left["client"].post(
        other_url,
        {"action": f"left:launch:{key}", f"debit-{key}": "227", "next": page},
        follow=True,
    )
    assert response.redirect_chain[-1][0].startswith(page)
    entry = _hand_entries().get()
    assert _lines(entry) == {("debit", "227", 1200), ("credit", "9", 1200)}
    html = _review(left)
    second = html.split(f'id="ficaram-{other.pk}"')[1].split("month-files-again")[0]
    assert "Para você decidir (2)" in html and "Resolvidos por você (1)" in second


def test_step_two_lists_the_files_and_the_same_count_as_the_list(left):
    """D-526: os arquivos do mês, uma vez cada, e o “para decidir” igual ao da lista."""
    row = {**_row("TARIFA ITAU", "12,00", FLAGGED_REASON), "date": "2026-10-20"}
    other = _second_account(left, [row])
    shared = {"label": "Francesinha Sicredi (PDF)", "name": "francesinha <b>.pdf"}
    scan = {"label": "Escaneado lido neste computador · 2 páginas", "name": "boletos.pdf"}
    MonthSourcesSummary.objects.filter(source_file=left["source"]).update(files=[shared])
    MonthSourcesSummary.objects.filter(source_file=other).update(files=[shared, scan])
    html = _review(left)
    files = html.split('id="month-attached-title"')[1].split("</section>")[0]
    assert "Arquivos anexados (2)" in files and files.count("francesinha &lt;b&gt;.pdf") == 1
    assert "boletos.pdf" in files and "2 páginas" in files
    assert html.index('id="month-attached-title"') < html.index('id="para-voce-decidir"')
    assert "Para você decidir (3)" in html and "explicados · 3 para decidir" in html


def test_statement_not_read_yet_shows_what_the_others_have(left):
    other = _second_statement(left)  # sem os documentos do mês
    html = left["client"].get(reverse("hub:reconciliation-source-review", args=[other.pk]))
    html = html.content.decode()
    assert f'id="ficaram-{left["source"].pk}"' in html and "PIX FICTICIO" in html
    assert "Para você decidir (2)" in html and 'id="contas-do-plano"' in html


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


def _split_razao(base, *names):
    """O lançamento do mês como o escritório faz: líquido de 7,00, IRRF de 2,00 e IOF de 1,00."""
    for code, name in (("2.32", names[0]), ("4.05", names[1])):
        LedgerAccount.objects.create(
            organization=base["org"], company=base["company"], code=code, name=name
        )
    record = IndependentLedgerRecord.objects.get(financial_account=base["investment"])
    record.entry.lines.filter(side="credit").update(amount_cents=1000)
    for code, cents in (("2.32", 200), ("4.05", 100)):
        JournalLine.objects.create(
            organization=base["org"],
            entry=record.entry,
            account_code=code,
            side="debit",
            amount_cents=cents,
        )


def _shown(row):
    return [
        (part["history"], part["debit"], part["credit"], part["amount"]) for part in row["parts"]
    ]


def _launch_income(income, row, **tax):
    key = row["key"]
    decide(
        source=income["source"],
        choices={key: ("", "")},
        parts={
            part["key"]: (part["debit"], part["credit"]) if not tax else tax[part["label"]]
            for part in row["parts"]
        },
        kind=LAUNCH,
        actor=income["user"],
    )


def test_only_what_dominio_lacks_is_offered_and_launched(income):
    """O Razão só tem o líquido de 7,00: faltam 8,00 de rendimento e 3,00 de imposto."""
    from tests.test_ledger_other_shapes import INVESTMENT, _list

    _tax_rule(income, "DE-PARA IA irrf", "1.15")  # o Razão não mostra a conta do imposto
    row = _income(income)
    assert list(_open(income)) == ["Rendimentos e IRRF de aplicação 10/2026"]  # nenhum dos 4
    assert _shown(row) == [
        ("Rendimentos de 10/2026", INVESTMENT, "3.1", "8,00"),
        ("IRRF de 10/2026", "1.15", INVESTMENT, "3,00"),
    ]
    assert [part["why"] for part in row["parts"]] == [FROM_LEDGER, FROM_AI]
    assert not any(part.get("rule_id") for part in row["parts"])
    assert row["title"].endswith("só o que falta no Domínio")
    assert row["text"] == (
        "O Domínio já tem R$ 7,00 líquidos (31/10/2026); o extrato soma R$ 12,00."
    )
    _launch_income(income, row)
    entry = _hand_entries().get()
    assert _lines(entry) == {
        ("debit", INVESTMENT, 800),
        ("credit", "3.1", 800),
        ("debit", "1.15", 300),
        ("credit", INVESTMENT, 300),
    }
    assert not _open(income)
    data = with_rules(income["bank_source"], _list(income))  # some também do passo 2
    assert [item["description"] for item in data["flagged"]] == ["RESGATE"]
    settle(income["source"], income["user"])
    assert _hand_entries().count() == 1


@pytest.mark.parametrize(
    ("names", "tax"),
    [
        (("IRRF A RECUPERAR", "IOF"), "2.32"),
        (("IOF S/ APLICACAO", "IMPOSTO DE RENDA RETIDO"), "4.05"),
        (("IOF", "OUTRAS DESPESAS"), "4.05"),  # a que não é do outro imposto
    ],
)
def test_what_is_missing_uses_the_accounts_of_dominio(income, names, tax):
    """10,00 e 3,00 já estão lá: falta só o rendimento de 5,00, sem imposto."""
    from tests.test_ledger_other_shapes import INVESTMENT

    _split_razao(income, *names)
    row = _income(income)
    assert _shown(row) == [("Rendimentos de 10/2026", INVESTMENT, "3.1", "5,00")]
    JournalLine.objects.filter(account_code="4.05", side="debit").update(amount_cents=50)
    JournalLine.objects.filter(account_code="2.32", side="debit").update(amount_cents=50)
    JournalLine.objects.filter(
        entry__independent_source__financial_account=income["investment"],
        account_code="3.1",
        side="credit",
    ).update(amount_cents=800)
    row = _income(income)
    assert _shown(row)[1] == ("IRRF de 10/2026", tax, INVESTMENT, "2,00")


def test_income_of_the_month_file_goes_as_two_pairs(income):
    from apps.hub.reconciliation_service import _lote19_pairs

    _split_razao(income, "IRRF A RECUPERAR", "IOF")
    JournalLine.objects.filter(account_code="4.05", side="debit").delete()
    JournalLine.objects.filter(entry__purpose="source_ledger", amount_cents=1000).filter(
        account_code="3.1", side="credit"
    ).update(amount_cents=900)
    _launch_income(income, _income(income))
    pairs = _lote19_pairs(
        sorted(_hand_entries().get().lines.all(), key=lambda x: (x.amount_cents, x.account_code))
    )
    assert pairs == [("2.32", "9.1", 100), ("9.1", "3.1", 600)]


def test_accounts_that_do_not_add_up_leave_only_the_net_difference(income):
    from tests.test_ledger_other_shapes import INVESTMENT

    _split_razao(income, "IRRF A RECUPERAR", "IOF")
    JournalLine.objects.filter(account_code="4.05", side="debit").update(amount_cents=999)
    row = _income(income)
    assert _shown(row) == [("Diferença de rendimentos de 10/2026", INVESTMENT, "3.1", "5,00")]


def test_dominio_with_more_than_the_statement_is_an_adjustment(income):
    from tests.test_ledger_other_shapes import INVESTMENT

    _razao(income, [("2026-10-31", "RENDIMENTO COMPLEMENTO", 1100)], tag="b")
    row = _income(income)
    first = row["parts"][0]
    assert (first["debit"], first["credit"], first["amount"]) == ("3.1", INVESTMENT, "3,00")
    assert "a mais no Domínio" in first["history"] and "acerto" in row["title"]


def test_income_changed_by_the_razao_is_withdrawn(income):
    _tax_rule(income, "DE-PARA IA irrf", "1.15")
    _launch_income(income, _income(income))
    _razao(income, [("2026-10-31", "RENDIMENTO COMPLEMENTO", 500)], tag="b")
    settle(income["source"], income["user"])
    assert not _hand_entries().exists()


def test_movement_resolved_alone_before_is_discounted(income):
    """Decisão da v237, um movimento por vez: o que falta já desconta o que ela resolveu."""
    missing = without_booked(income["source"], _missing(income))
    raw = next(r for r in missing["left_out"] if r["amount"] == "5,00")
    summary = MonthSourcesSummary.objects.get(source_file=income["source"])
    summary.summary["missing"]["decisions"] = [
        {
            "id": "a",
            "kind": SKIP,
            "row": "yield",
            "keys": [raw["key"]],
            "movements": [raw["movement"]],
            "date": raw["date"],
            "history": raw["history"],
            "amount": raw["amount"],
            "cents": 500,
            "entry": "",
        }
    ]
    summary.save()
    assert [part["amount"] for part in _income(income)["parts"]] == ["3,00", "3,00"]


def _tax_rule(income, name, code, state="draft"):
    from tests.test_ledger_other_shapes import INVESTMENT

    LedgerAccount.objects.get_or_create(
        organization=income["org"], company=income["company"], code=code, defaults={"name": code}
    )
    return ReconciliationRule.objects.create(
        organization=income["org"],
        company=income["company"],
        name=name,
        state=state,
        all_conditions=[{"field": "description", "operator": "contains", "value": "IRRF"}],
        actions={
            "debit_account_code": code,
            "credit_account_code": INVESTMENT,
            "require_review": False,
        },
    )


def test_account_that_takes_no_entries_is_not_suggested(income):
    _tax_rule(income, "DE-PARA IA irrf", "1.15")
    LedgerAccount.objects.filter(code="1.15").update(accepts_entries=False)
    assert _income(income)["parts"][1]["debit"] == ""


def test_month_made_from_scratch_offers_every_income(income):
    """Sem rendimento no Razão, cada movimento do extrato é um lançamento com a conta da IA."""
    IndependentLedgerRecord.objects.filter(financial_account=income["investment"]).delete()
    rule = _tax_rule(income, "DE-PARA IA irrf", "1.15")
    missing = without_booked(income["source"], _missing(income))
    rows = left_groups(income["source"], {}, missing)
    assert len(rows) == 4 and {row["kind"] for row in rows} == {"bank"}
    taxes = [row for row in rows if row["history"].startswith("IRRF")]
    assert [(row["debit"], row["why"]) for row in taxes] == [("1.15", FROM_AI)] * 2
    assert [row.get("rule_id") for row in taxes] == [str(rule.pk), None]


def _page(income):
    income["source"].runs.update(state="completed")
    income["source"].content.save("out.csv", ContentFile(b"fict"), save=False)
    income["source"].content_hash = hashlib.sha256(b"fict").hexdigest()
    income["source"].size_bytes = 4
    income["source"].save()
    url = reverse("hub:reconciliation-source-review", args=[income["source"].pk])
    return income["client"].get(url).content.decode()


def test_the_page_shows_only_what_is_missing_and_launches_it(income):
    summary = MonthSourcesSummary.objects.get(source_file=income["source"])
    summary.summary["total"] = 4
    summary.save()
    _tax_rule(income, "DE-PARA IA irrf", "1.15")
    row = _income(income)
    html = _page(income)
    start = html.index('id="para-voce-decidir"')
    block = html[start : html.index("month-files-again", start)]
    assert "Para você decidir (1)" in block and 'tabindex="-1" open>' in block
    assert "só o que falta no Domínio" in block and "R$ 8,00" in block and "R$ 3,00" in block
    assert "IRRF SOBRE RENDIMENTOS" not in block  # os 4 movimentos não são sugeridos
    assert block.count('value="left:launch:') == 1
    key = row["key"]
    data = {f"debit-{key}-income": "9.1", f"credit-{key}-income": "3.1"}
    _post(income, f"left:launch:{key}", **data, **{f"debit-{key}-tax": ""})
    assert not _hand_entries().exists()  # falta a conta do imposto: nada é lançado
    html = _post(income, f"left:launch:{key}", **data, **{f"debit-{key}-tax": "1.15"})
    assert _hand_entries().count() == 1 and _income(income) is None
    assert "Resolvidos por você (1)" in html.content.decode()


def test_bank_row_comes_filled_and_the_rule_can_be_approved_there(left):
    rule = ReconciliationRule.objects.create(
        organization=left["org"],
        company=left["company"],
        name="DE-PARA IA pix",
        state="draft",
        all_conditions=[{"field": "description", "operator": "contains", "value": "PIX FICTICIO"}],
        actions={"debit_account_code": "227", "credit_account_code": "8", "require_review": False},
    )
    pix = _open(left)["PIX FICTICIO"]
    assert (pix["debit"], pix["credit"], pix["why"]) == ("227", "8", FROM_AI)
    assert pix["rule_id"] == str(rule.pk)
    html = _review(left)
    assert f'value="left:rule:{rule.pk}"' in html and FROM_AI in html
    _post(left, f"left:rule:{rule.pk}")
    rule.refresh_from_db()
    assert rule.state == "active"


def test_movement_a_rule_already_launched_leaves_the_table(left):
    JournalEntry.objects.create(
        organization=left["org"],
        company=left["company"],
        movement=left["pix"],
        occurred_on=left["pix"].occurred_on,
        history="PIX FICTICIO",
        state="approved",
    )
    assert list(_open(left)) == [BAIXA]

"""D-511: o arquivo do mês leva só o que falta no Domínio; descarte do arquivo. Dados fictícios."""

from __future__ import annotations

import pytest
from django.contrib.messages import get_messages
from django.core.files.base import ContentFile
from django.urls import reverse
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_month_close import D15, OCT, office  # noqa: F401
from tests.test_month_company import _action, _second_statement, _url
from tests.test_month_missing import _month_file, _output, _summary, ready  # noqa: F401

from apps.hub.export_discard import DiscardError, discard_export
from apps.hub.models import (
    AccountingExport,
    AccountingImportReceipt,
    ClientCompany,
    JournalEntry,
    JournalLine,
    MonthSourcesSummary,
    MovementReconciliation,
    NormalizedMovement,
)
from apps.hub.month_missing import build_missing, posted_state
from apps.hub.multisource.month_file import BANK, LeftOut, MonthFile
from apps.organizations.models import Organization

pytestmark = pytest.mark.django_db


def _empty_file(*left):
    """Os documentos não explicaram nada (a francesinha do mês errado)."""
    return lambda *args, **kwargs: MonthFile(rows=[], left_out=list(left))


def _movement(ready, history, cents, source=None):  # noqa: F811
    source = source or ready["source"]
    return NormalizedMovement.objects.create(
        organization=ready["org"],
        company=ready["company"],
        run=source.movements.first().run,
        source_key=f"d511-{history}",
        source_file=source,
        financial_account=source.financial_account,
        occurred_on=D15,
        amount_cents=cents,
        direction="outflow" if cents < 0 else "inflow",
        description=history,
        original_description=history,
    )


def _in_razao(ready, movement, lines, history="Razão"):  # noqa: F811
    entry = JournalEntry.objects.create(
        organization=ready["org"],
        company=ready["company"],
        occurred_on=movement.occurred_on,
        history=history,
        purpose="source_ledger",
    )
    for code, side, cents in lines:
        JournalLine.objects.create(
            organization=ready["org"],
            entry=entry,
            account_code=code,
            side=side,
            amount_cents=cents,
        )
    MovementReconciliation.objects.create(
        organization=ready["org"],
        movement=movement,
        entry=entry,
        amount_cents=abs(movement.amount_cents),
        state="confirmed",
    )
    return entry


def _export(ready, entries, **fields):  # noqa: F811
    export = AccountingExport(
        organization=ready["org"],
        company=ready["company"],
        period_start=OCT,
        period_end=D15.replace(day=31),
        state="ready",
        content_hash="a" * 64,
        entry_ids=[str(entry.pk) for entry in entries],
        **fields,
    )
    export.content.save("lancamentos.txt", ContentFile(b"|0000|"), save=False)
    export.save()
    return export


def test_the_box_comes_unchecked_and_the_file_takes_only_what_is_missing(ready, monkeypatch):  # noqa: F811
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    _summary(ready, build_missing(_output(), ready["source"], has_reference=True))
    html = ready["client"].get(_url(ready)).content.decode()
    box = html.split('name="include_already"')[1].split(">")[0]
    assert "checked" not in box
    review = reverse("hub:reconciliation-source-review", args=[ready["source"].pk])
    box = ready["client"].get(review).content.decode().split('name="include_already"')[1]
    assert "checked" not in box.split(">")[0]
    _action(ready, {"action": "post_all"})
    posted = JournalEntry.objects.filter(purpose="month_close")
    assert posted.count() == 3 and not posted.filter(already_in_dominio=True).exists()


def test_the_box_takes_what_the_razao_has_with_its_own_accounts(ready, monkeypatch):  # noqa: F811
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _empty_file())
    payroll = _movement(ready, "FOLHA", -1000)
    _in_razao(
        ready,
        payroll,
        [("227", "debit", 700), ("4", "debit", 300), ("8", "credit", 1000)],
        "Folha do mês",
    )
    data = build_missing(_output(), ready["source"], has_reference=False)
    assert data["entries"] == []
    row = next(item for item in data["already_entries"] if item["history"] == "Folha do mês")
    assert row["lines"] == [["227", "8", 700], ["4", "8", 300]]
    assert row["movement"] == str(payroll.pk)
    # A tarifa do teste-base está no Razão só por semelhança: contada, não levada.
    assert data["already_unlisted"] == 1

    _summary(ready, data)
    html = ready["client"].get(_url(ready)).content.decode()
    assert "Nenhum lançamento pronto falta no Domínio." in html
    response = _action(ready, {"action": "post_all"})
    assert "nada pronto falta no Domínio" in str(list(get_messages(response.wsgi_request))[-1])
    assert not JournalEntry.objects.filter(purpose="month_close").exists()
    _action(ready, {"action": "post_all", "include_already": "1"})
    entry = JournalEntry.objects.get(purpose="month_close")
    assert entry.already_in_dominio and entry.history == "Folha do mês" and entry.lines.count() == 4


def test_a_movement_with_two_razao_entries_takes_both(ready, monkeypatch):  # noqa: F811
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _empty_file())
    movement = _movement(ready, "BOLETOS", -1000)
    _in_razao(ready, movement, [("4", "debit", 600), ("8", "credit", 600)], "Boleto A")
    _in_razao(ready, movement, [("4", "debit", 400), ("8", "credit", 400)], "Boleto B")
    _summary(ready, build_missing(_output(), ready["source"], has_reference=False))
    _action(ready, {"action": "post_all", "include_already": "1"})
    posted = JournalEntry.objects.filter(purpose="month_close").values_list("history", flat=True)
    assert sorted(posted) == ["Boleto A", "Boleto B"]


def test_a_transfer_between_two_accounts_goes_once_by_the_paying_one(ready, monkeypatch):  # noqa: F811
    from apps.hub.double_booking import ledger_index
    from apps.hub.month_missing import ledger_entries

    itau = _second_statement(ready)
    monkeypatch.setattr("apps.hub.direct_use._ledger_months", lambda account: {(2026, 10)})
    lines = [("9", "debit", 1000), ("8", "credit", 1000)]
    _in_razao(ready, _movement(ready, "TED ENVIADA", -1000), lines, "Transferência")
    _in_razao(ready, _movement(ready, "TED RECEBIDA", 1000, itau), lines, "Transferência")
    found = []
    for account, other in (
        (ready["source"].financial_account, (9, False)),
        (itau.financial_account, (8, False)),
    ):
        rows, _unlisted = ledger_entries(
            account, OCT, ledger_index(account), listed=set(), other_codes=[other]
        )
        found.append([row["history"] for row in rows])
    assert found == [["Transferência"], []]


def test_twins_already_in_the_razao_are_not_left_for_the_accountant(ready, monkeypatch):  # noqa: F811
    origin = "extrato 15/10/2026 -9,12"
    twins = [LeftOut(D15, "PIX LUANA", 912, BANK, origin, "sinalizado") for _ in range(2)]
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _empty_file(*twins))
    first, second = _movement(ready, "PIX 1", -912), _movement(ready, "PIX 2", -912)
    lines = [("4", "debit", 912), ("8", "credit", 912)]
    _in_razao(ready, first, lines)
    data = build_missing(_output(), ready["source"], has_reference=False)
    assert len(data["left_out"]) == 1  # só um dos dois está no Razão
    _in_razao(ready, second, lines)
    data = build_missing(_output(), ready["source"], has_reference=False)
    assert data["left_out"] == [] and data["already"] == 2


def test_month_page_says_what_stayed_out_by_account(ready, monkeypatch):  # noqa: F811
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    _summary(ready, build_missing(_output(), ready["source"], has_reference=True))
    html = ready["client"].get(_url(ready)).content.decode()
    left = html.split('class="month-left"')[1].split("</div>")[0]
    assert "1 item sem contrapartida certa" in left and "#month-missing-left" in left


def _exported_month(ready, monkeypatch):  # noqa: F811
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    _summary(ready, build_missing(_output(), ready["source"], has_reference=True))
    _action(ready, {"action": "post_all"})
    entries = list(JournalEntry.objects.filter(purpose="month_close"))
    export = _export(ready, entries)
    JournalEntry.objects.filter(pk__in=[e.pk for e in entries]).update(state="exported")
    return export


def test_discarding_the_file_frees_the_month(ready, monkeypatch):  # noqa: F811
    export = _exported_month(ready, monkeypatch)
    _action(ready, {"action": "undo_all"})
    missing = MonthSourcesSummary.objects.get(source_file=ready["source"]).summary["missing"]
    assert posted_state(missing)["exported"] == 3  # com o arquivo, o desfazer não passa

    url = reverse("hub:reconciliation-export-discard", args=[export.pk])
    html = ready["client"].get(_url(ready)).content.decode()
    assert f'action="{url}"' in html and "data-confirm=" in html
    assert ready["client"].get(url).status_code == 405
    response = ready["client"].post(url, {"next": _url(ready)})
    assert response["Location"] == _url(ready) + "#arquivo-dominio"
    assert "3 lançamentos voltaram" in str(list(get_messages(response.wsgi_request))[-1])
    export.refresh_from_db()
    assert export.state == "discarded" and export.content
    assert set(
        JournalEntry.objects.filter(purpose="month_close").values_list("state", flat=True)
    ) == {"approved"}
    download = reverse("hub:reconciliation-export-download", args=[export.pk])
    assert ready["client"].get(download).status_code == 404
    html = ready["client"].get(_url(ready)).content.decode()
    assert url not in html and download not in html
    history = ready["client"].get(reverse("hub:reconciliation")).content.decode()
    assert "Descartado" in history and download not in history

    _action(ready, {"action": "undo_all"})
    missing = MonthSourcesSummary.objects.get(source_file=ready["source"]).summary["missing"]
    assert posted_state(missing) is None


def test_a_file_that_may_be_in_dominio_is_not_discarded(ready, monkeypatch):  # noqa: F811
    export = _exported_month(ready, monkeypatch)
    user = ready["client"].get(_url(ready)).wsgi_request.user
    copy = _export(ready, [], reexport_of=export)
    for target in (export, copy):
        with pytest.raises(DiscardError, match="cópia"):
            discard_export(export=target, actor=user)
    AccountingExport.objects.filter(pk=copy.pk).update(state="failed")
    AccountingExport.objects.filter(pk=export.pk).update(state="confirmed")
    with pytest.raises(DiscardError, match="já foi importado"):
        discard_export(export=export, actor=user)
    AccountingExport.objects.filter(pk=export.pk).update(state="ready")
    monkeypatch.setattr(
        AccountingImportReceipt.objects,
        "filter",
        lambda *args, **kwargs: type("Found", (), {"exists": lambda self: True})(),
    )
    with pytest.raises(DiscardError, match="conferência"):
        discard_export(export=export, actor=user)
    assert JournalEntry.objects.filter(purpose="month_close", state="exported").count() == 3


def test_a_file_of_another_office_is_not_found(ready):  # noqa: F811
    other = Organization.objects.create(name="Outro", slug="outro-d511")
    company = ClientCompany.objects.create(organization=other, name="Alheia", dominio_code="X9")
    export = _export({"org": other, "company": company}, [])
    url = reverse("hub:reconciliation-export-discard", args=[export.pk])
    assert ready["client"].post(url).status_code == 404
    export.refresh_from_db()
    assert export.state == "ready"

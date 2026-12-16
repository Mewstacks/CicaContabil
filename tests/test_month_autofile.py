"""D-512: o arquivo do Domínio do mês sai sozinho depois da leitura. Dados fictícios."""

from __future__ import annotations

import io
from datetime import date

import pytest
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from openpyxl import Workbook
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_month_close import D15, OCT, office  # noqa: F401
from tests.test_month_missing import _month_file, _output, _summary, _user, ready  # noqa: F401

from apps.audit.models import AuditEvent
from apps.hub import month_autofile
from apps.hub.models import (
    AccountingExport,
    JournalEntry,
    MonthSourcesSummary,
    NormalizedMovement,
)
from apps.hub.month_autofile import generate_month_file, refresh_for_account
from apps.hub.month_missing import build_missing, posted_state
from apps.intelligence.models import EdgeAgent, NativeLedgerCollection


@pytest.fixture
def cnpj(ready):  # noqa: F811
    """O leiaute do Domínio leva o CNPJ da empresa."""
    ready["company"].dominio_registration_raw = "11222333000181"
    ready["company"].save(update_fields=["dominio_registration_raw"])


pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("cnpj")]


@pytest.fixture
def read(ready, monkeypatch):  # noqa: F811
    """O mês lido: 3 lançamentos faltam, 1 item fica de fora e a tarifa já está no Razão."""
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    summary = _summary(ready, build_missing(_output(), ready["source"], has_reference=True))
    summary.summary = {**summary.summary, "auto_file": True}
    summary.save()
    return ready


def _generate(ready, **options):  # noqa: F811
    return generate_month_file(company=ready["company"], month=OCT, actor=_user(ready), **options)


def _page(ready):  # noqa: F811
    url = reverse("hub:reconciliation-month", args=[ready["company"].pk, "2026-10"])
    return ready["client"].get(url).content.decode()


def _act(ready, data):  # noqa: F811
    url = reverse("hub:reconciliation-month-action", args=[ready["company"].pk, "2026-10"])
    response = ready["client"].post(url, data)
    return response, " ".join(str(item) for item in get_messages(response.wsgi_request))


def _download(ready, export):  # noqa: F811
    url = reverse("hub:reconciliation-export-download", args=[export.pk])
    response = ready["client"].get(url)
    return response, b"".join(response.streaming_content) if response.status_code == 200 else b""


def _queued(ready, month=OCT, state="queued"):  # noqa: F811
    agent = EdgeAgent.objects.create(
        organization=ready["org"], label="Agente", fingerprint=f"d512-{month}", status="active"
    )
    return NativeLedgerCollection.objects.create(
        organization=ready["org"],
        agent=agent,
        financial_account=ready["account"],
        scope={"period_start": month.isoformat()},
        scope_revision="d512",
        contract_hash="d512",
        state=state,
    )


def _no_ledger(monkeypatch):
    monkeypatch.setattr("apps.hub.direct_use._ledger_months", lambda account: set())


def _approved_entry(ready, history="Regra aprovada"):  # noqa: F811
    from apps.hub.models import JournalLine

    entry = JournalEntry.objects.create(
        organization=ready["org"],
        company=ready["company"],
        occurred_on=D15,
        history=history,
        state=JournalEntry.State.APPROVED,
    )
    for code, side in (("4", "debit"), ("8", "credit")):
        JournalLine.objects.create(
            organization=ready["org"], entry=entry, account_code=code, side=side, amount_cents=700
        )
    return entry


def test_reading_the_documents_generates_the_file_by_itself(ready, monkeypatch):  # noqa: F811
    """Um envio só: lê, confere com o Razão e entrega o arquivo, sem outro clique."""
    monkeypatch.setattr("apps.hub.multisource.month_file.build_month_file", _month_file())
    book = Workbook()
    book.active.title = "SICREDI"
    book.active.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    book.active.append([D15, "TARIFA", None, 43.22])
    stream = io.BytesIO()
    book.save(stream)
    monkeypatch.setattr(
        "apps.hub.month_missing.build_missing",
        lambda output, source, **kwargs: build_missing(_output(), source, has_reference=True),
    )
    response, text = _act(
        ready,
        {
            "month": "2026-10",
            "action": "simulate",
            "cashbook": SimpleUploadedFile("caixa.xlsx", stream.getvalue()),
        },
    )
    assert response["Location"].endswith("#arquivo-dominio")
    assert "Arquivo do Domínio pronto com 3 lançamentos" in text, text
    assert "Falta decidir 1 item, que não entrou no arquivo." in text
    export = AccountingExport.objects.get()
    assert len(export.entry_ids) == 3 and export.adapter_version == "dominio-lote-separador-v1"
    content = _download(ready, export)[1].decode()
    assert "LIQ COBRANCA" in content and "|TARIFA|" not in content  # a tarifa já está no Razão
    html = _page(ready)
    assert "Baixar arquivo" in html and "Pôr " not in html
    assert "Gerar o arquivo do mês" not in html


def test_the_same_month_again_changes_nothing(read):
    first = _generate(read)
    again = _generate(read)
    assert again.export == first.export and not again.changed
    assert AccountingExport.objects.count() == 1


def test_a_month_read_before_waits_for_one_click(read):
    """D-512 item 7: nada sai sozinho em mês antigo; um botão gera."""
    MonthSourcesSummary.objects.update(
        summary={**MonthSourcesSummary.objects.get().summary, "auto_file": False}
    )
    refresh_for_account(read["account"].pk)
    assert not AccountingExport.objects.exists()
    assert "3 lançamentos</strong> do mês ainda sem arquivo" in _page(read)
    _response, text = _act(read, {"action": "generate"})
    assert "pronto com 3 lançamentos" in text
    assert MonthSourcesSummary.objects.get().summary["auto_file"] is True


def test_waits_for_the_razao_and_generates_when_it_arrives(read, monkeypatch):
    _no_ledger(monkeypatch)
    job = _queued(read)
    result = _generate(read)
    assert result.state == "waiting" and result.waiting == [read["account"].name]
    assert not AccountingExport.objects.exists()
    assert not JournalEntry.objects.filter(purpose="month_close").exists()
    html = _page(read)
    assert "data-month-file-waiting" in html and "Gerar sem esperar" in html

    NativeLedgerCollection.objects.filter(pk=job.pk).update(state="imported")
    monkeypatch.setattr("apps.hub.direct_use._ledger_months", lambda account: {(2026, 10)})
    refresh_for_account(read["account"].pk)  # a rotina da conta, depois do Razão
    assert len(AccountingExport.objects.get().entry_ids) == 3
    assert "data-month-file-waiting" not in _page(read)


def test_another_month_or_a_failed_request_does_not_hold_the_file(read, monkeypatch):
    _no_ledger(monkeypatch)
    _queued(read, month=date(2026, 11, 1))
    _queued(read, state="failed", month=OCT)
    assert _generate(read).state == "file"
    html = _page(read)
    assert "Sem conferir" in html and read["account"].name in html


def test_the_person_may_generate_without_waiting(read, monkeypatch):
    _no_ledger(monkeypatch)
    _queued(read)
    _response, text = _act(read, {"action": "generate", "no_wait": "1"})
    assert "pronto com 3 lançamentos" in text and AccountingExport.objects.count() == 1


def test_what_the_office_booked_meanwhile_leaves_the_file(read, monkeypatch):
    """O Razão novo passou a ter o recebimento: o arquivo não baixado sai de novo sem ele."""
    first = _generate(read).export
    receipt = JournalEntry.objects.get(purpose="month_close", history="LIQ COBRANCA")
    monkeypatch.setattr(
        "apps.hub.month_missing._in_domain",
        lambda movement, index: movement is not None and movement.pk == receipt.movement_id,
    )
    refresh_for_account(read["account"].pk)
    first.refresh_from_db()
    receipt.refresh_from_db()
    assert first.state == "discarded" and receipt.state == "invalid"
    current = AccountingExport.objects.get(state="ready")
    assert len(current.entry_ids) == 2 and str(receipt.pk) not in current.entry_ids
    missing = MonthSourcesSummary.objects.get().summary["missing"]
    assert "LIQ COBRANCA" in [row["history"] for row in missing["already_entries"]]
    assert "LIQ COBRANCA" not in [row["history"] for row in missing["entries"]]


def test_booked_before_the_file_never_enters(read, monkeypatch):
    movement = NormalizedMovement.objects.get(description="LIQ COBRANCA")
    monkeypatch.setattr(
        "apps.hub.month_missing._in_domain",
        lambda item, index: item is not None and item.pk == movement.pk,
    )
    assert _generate(read).count == 2


def test_a_new_entry_replaces_the_file_nobody_downloaded(read):
    first = _generate(read).export
    _approved_entry(read)
    result = _generate(read)
    first.refresh_from_db()
    assert first.state == "discarded" and result.count == 4 and not result.complement
    assert AccountingExport.objects.filter(state="ready").count() == 1


def test_after_the_download_only_what_is_new_goes_in_another_file(read):
    first = _generate(read).export
    assert _download(read, first)[0].status_code == 200
    _approved_entry(read)
    result = _generate(read)
    first.refresh_from_db()
    assert first.state == "ready" and result.complement and result.count == 1
    ids = [set(item.entry_ids) for item in AccountingExport.objects.filter(state="ready")]
    assert not ids[0] & ids[1]
    html = _page(read)
    assert html.count(">Já baixado</span>") == 1 and html.count(">Pronto para importar</span>") == 1


def test_the_file_step_is_done_only_after_the_download(read):
    """Pronto e não baixado, o passo 3 ainda é o de agora; o Razão só vem depois."""
    export = _generate(read).export
    step = 'data-step-state="{}" id="arquivo-dominio"'
    html = _page(read)
    assert step.format("current") in html and "Pronto · um arquivo" in html
    url = reverse("hub:reconciliation-source-review", args=[read["source"].pk])

    def states():
        steps = read["client"].get(url).context["direct_use_summary"]["steps"]
        return [(item["state"], item["detail"]) for item in steps[2:]]

    assert states()[0] == ("current", "Pronto · 3 lançamentos") and states()[1][0] == "todo"
    _download(read, export)
    html = _page(read)
    assert step.format("done") in html and "Baixado · um arquivo" in html
    assert states()[0][0] == "done" and states()[1][0] == "current"


def test_a_replaced_file_cannot_be_downloaded(read):
    first = _generate(read).export
    _approved_entry(read)
    _generate(read)
    assert _download(read, first)[0].status_code == 404
    assert not AuditEvent.objects.filter(
        action=month_autofile.DOWNLOADED_ACTION, target_id=str(first.pk)
    ).exists()


def _send_again(ready):  # noqa: F811
    book = Workbook()
    book.active.title = "SICREDI"
    book.active.append(["DATA", "HISTÓRICO", "ENTRADA", "SAÍDA", "SALDO"])
    book.active.append([D15, "TARIFA", None, 43.22])
    stream = io.BytesIO()
    book.save(stream)
    return {
        "month": "2026-10",
        "action": "simulate",
        "cashbook": SimpleUploadedFile("caixa.xlsx", stream.getvalue()),
    }


def test_sending_the_documents_again_redoes_the_file(read, monkeypatch):
    monkeypatch.setattr(
        "apps.hub.month_missing.build_missing",
        lambda output, source, **kwargs: build_missing(_output(), source, has_reference=True),
    )
    first = _generate(read).export
    _response, text = _act(read, _send_again(read))
    first.refresh_from_db()
    assert first.state == "discarded" and "pronto com 3 lançamentos" in text
    states = JournalEntry.objects.filter(purpose="month_close").values_list("state", flat=True)
    assert sorted(states) == ["exported"] * 3 + ["invalid"] * 3


def test_sending_again_after_the_download_is_refused(read):
    first = _generate(read).export
    _download(read, first)
    for url in (
        reverse("hub:reconciliation-month-action", args=[read["company"].pk, "2026-10"]),
        reverse("hub:reconciliation-source-month-files", args=[read["source"].pk]),
    ):
        response = read["client"].post(url, _send_again(read))
        text = " ".join(str(item) for item in get_messages(response.wsgi_request))
        assert "já foi baixado" in text
    first.refresh_from_db()
    assert first.state == "ready"
    assert posted_state(MonthSourcesSummary.objects.get().summary["missing"])["exported"] == 3


def test_a_refused_form_keeps_the_file(read):
    first = _generate(read).export
    _response, text = _act(read, {"month": "2026-10", "action": "simulate"})
    first.refresh_from_db()
    assert "Selecione ao menos um arquivo" in text and first.state == "ready"


def test_other_options_redo_the_file_with_everything(read):
    read["company"].dominio_code = "101"  # o leiaute 19 leva o código da empresa
    read["company"].save()
    first = _generate(read).export
    _response, text = _act(read, {"action": "generate", "include_already": "1", "layout": "lote19"})
    assert "não foi gerado" not in text, text
    first.refresh_from_db()
    current = AccountingExport.objects.get(state="ready")
    assert first.state == "discarded" and current.adapter_version == "dominio-lote19-v1"
    assert len(current.entry_ids) == 5 and "entram em dobro" in text
    # Depois de baixado, as opções pedem o descarte antes.
    _download(read, current)
    for options in ({"include_already": "1"}, {"layout": "separador"}):
        _response, text = _act(read, {"action": "generate", **options})
        assert "já foi baixado" in text
    current.refresh_from_db()
    assert current.state == "ready" and AccountingExport.objects.count() == 2


def _discard(ready, export):  # noqa: F811
    url = reverse("hub:reconciliation-export-discard", args=[export.pk])
    response = ready["client"].post(url, {})
    return " ".join(str(item) for item in get_messages(response.wsgi_request))


def _flagged(export):
    return JournalEntry.objects.filter(pk__in=export.entry_ids, already_in_dominio=True).count()


def test_what_dominio_has_does_not_come_back_after_the_discard(read):
    """A escolha de levar os “já no Domínio” vale só para o arquivo em que foi feita."""
    chosen = _generate(read, include_already=True).export
    assert _flagged(chosen) == 2
    _download(read, chosen)
    text = _discard(read, chosen)
    assert "2 que já estavam no Domínio saíram" in text and "3 lançamentos voltaram" in text
    assert "3 lançamentos</strong> do mês ainda sem arquivo" in _page(read)
    _response, text = _act(read, {"action": "generate"})
    current = AccountingExport.objects.get(state="ready")
    assert len(current.entry_ids) == 3 and _flagged(current) == 0
    assert "entram em dobro" not in text
    # quem quiser pode escolher de novo
    again = _generate(read, include_already=True).export
    assert len(again.entry_ids) == 5 and _flagged(again) == 2


def test_a_file_only_with_what_dominio_has_leaves_nothing_to_generate(read):
    """O caso da SURIA: 3 de 3 já no Domínio; depois do descarte não sobra arquivo a gerar."""
    summary = MonthSourcesSummary.objects.get()
    missing = {**summary.summary["missing"], "entries": []}
    summary.summary = {**summary.summary, "missing": missing}
    summary.save()
    chosen = _generate(read, include_already=True).export
    assert len(chosen.entry_ids) == _flagged(chosen) == 2
    _download(read, chosen)
    assert "sem arquivo" not in _discard(read, chosen)
    assert "Gerar o arquivo do mês" not in _page(read)
    _response, text = _act(read, {"action": "generate"})
    assert "não há arquivo para gerar" in text
    assert not AccountingExport.objects.filter(state="ready").exists()


def test_the_unchecked_box_takes_them_out_and_an_update_keeps_them(read):
    chosen = _generate(read, include_already=True).export
    _approved_entry(read)
    updated = _generate(read)  # regra nova: o arquivo não baixado é refeito com a mesma escolha
    assert updated.export != chosen and _flagged(updated.export) == 2 and updated.with_already
    _response, text = _act(read, {"action": "generate", "layout": "separador"})
    current = AccountingExport.objects.get(state="ready")
    assert _flagged(current) == 0 and len(current.entry_ids) == 4, text


def test_an_error_leaves_the_month_as_it_was(read):
    """Sem o CNPJ o leiaute recusa: nenhum lançamento fica criado e a página diz o motivo."""
    read["company"].dominio_registration_raw = ""
    read["company"].save(update_fields=["dominio_registration_raw"])
    _response, text = _act(read, {"action": "generate"})
    assert "não foi gerado" in text and "CNPJ" in text
    assert not JournalEntry.objects.filter(purpose="month_close").exists()
    assert not AccountingExport.objects.exists()


def test_the_routine_never_raises_and_respects_who_discarded(read):
    export = _generate(read).export
    read["client"].post(reverse("hub:reconciliation-export-discard", args=[export.pk]), {})
    refresh_for_account(read["account"].pk)
    assert not AccountingExport.objects.filter(state="ready").exists()
    MonthSourcesSummary.objects.update(
        summary={**MonthSourcesSummary.objects.get().summary, "auto_file": True}
    )
    read["company"].dominio_registration_raw = ""
    read["company"].save(update_fields=["dominio_registration_raw"])
    refresh_for_account(read["account"].pk)  # recusa do leiaute só vai para o log


def test_outside_direct_use_the_routine_does_nothing(read, settings):
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    refresh_for_account(read["account"].pk)
    assert not AccountingExport.objects.exists()


def test_the_statement_page_has_the_file_before_the_razao(read):
    _generate(read)
    url = reverse("hub:reconciliation-source-review", args=[read["source"].pk])
    html = read["client"].get(url).content.decode()
    assert "Arquivo do Domínio pronto com 3 lançamentos" in html
    assert "Falta decidir 1 item do mês." in html
    assert html.index('id="arquivo-dominio"') < html.index('id="passo-razao"')
    # D-522: a lista fica no passo 2; D-527: o passo do arquivo não repete o aviso
    assert html.index('id="para-voce-decidir"') < html.index('id="arquivo-dominio"')
    assert "Decidir no passo 2" not in html and "não entrou no arquivo" not in html


def _statement_page(read):
    url = reverse("hub:reconciliation-source-review", args=[read["source"].pk])
    return read["client"].get(url).content.decode()


def _only_repeated(read):
    """O caso da SURIA: um arquivo só com o que o Domínio já tem."""
    summary = MonthSourcesSummary.objects.get()
    missing = {**summary.summary["missing"], "entries": []}
    summary.summary = {**summary.summary, "missing": missing}
    summary.save()
    return _generate(read, include_already=True).export


def test_a_file_with_what_dominio_has_says_not_to_import_it(read):
    """D-529: antes, o arquivo repetido aparecia como pronto para importar."""
    text = "Não importe este arquivo: os 2 lançamentos dele já estão no Domínio"
    export = _only_repeated(read)
    for _ in range(2):  # antes e depois de baixado
        html = _page(read)
        assert text in html and ">Não importar</span>" in html
        assert "Não importar: repete o que já está no Domínio" in html
        assert "Baixar arquivo" in html and "Pronto para importar" not in html
        html = _statement_page(read)
        assert text in html and "O arquivo tem lançamentos que já estão no Domínio" in html
        assert "Arquivo do Domínio pronto" not in html and "Baixe e importe" not in html
        assert "Não importar · 2 lançamentos" in html
        _download(read, export)
    html = read["client"].get(reverse("hub:reconciliation")).content.decode()
    assert text in html and "Pronto para importar no Domínio." not in html
    _discard(read, export)
    assert text not in _page(read)


def test_a_mixed_file_says_how_many_are_repeated(read):
    _generate(read, include_already=True)
    assert "2 dos 5 lançamentos já estão no Domínio e entrariam em dobro" in _page(read)


def test_a_file_without_repeats_has_no_warning(read):
    _generate(read)
    for html in (_page(read), _statement_page(read)):
        assert "Não importe" not in html and "Não importar" not in html
    assert "Pronto para importar" in _page(read)


def _similar(monkeypatch, *movements):
    monkeypatch.setattr(
        "apps.hub.double_booking.is_similar",
        lambda index, movement: not movements or movement.pk in movements,
    )


def _all_from_the_statement(read, export):
    """Todos os lançamentos do arquivo ligados a um movimento: dá para conferir cada um."""
    other = NormalizedMovement.objects.filter(source_file=read["source"]).exclude(
        pk__in=JournalEntry.objects.filter(movement__isnull=False).values("movement_id")
    )
    JournalEntry.objects.filter(pk__in=export.entry_ids, movement__isnull=True).update(
        movement=other.first()
    )


def test_an_imported_file_is_not_called_repeated(read, monkeypatch):
    """Baixado e, depois, no Razão: foi importado. Não é alerta, só “não importe de novo”."""
    export = _generate(read).export
    _all_from_the_statement(read, export)
    _download(read, export)
    _similar(monkeypatch)
    html = _page(read)
    assert "Os lançamentos deste arquivo já estão no Domínio. Não importe de novo." in html
    assert "Não importe este arquivo" not in html and ">Já no Domínio</span>" in html
    assert "No Domínio · 3 lançamentos" in _statement_page(read)


def test_what_cannot_be_checked_is_said(read, monkeypatch):
    """Baixa de título não tem movimento ligado: a tela não afirma que já está no Domínio."""
    export = _generate(read).export
    _download(read, export)
    _similar(monkeypatch)
    html = _page(read)
    assert "1 dos 3 lançamentos já está no Domínio; os outros a CICA não consegue conferir" in html
    assert ">Já no Domínio</span>" not in html and ">Já baixado</span>" in html


def test_part_booked_by_the_office_after_the_download_is_a_warning(read, monkeypatch):
    export = _generate(read).export
    receipt = JournalEntry.objects.get(purpose="month_close", history="LIQ COBRANCA")
    _all_from_the_statement(read, export)
    _download(read, export)
    _similar(monkeypatch, receipt.movement_id)
    assert "1 dos 3 lançamentos já está no Domínio e entraria em dobro" in _page(read)

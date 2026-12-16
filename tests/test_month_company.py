"""D-506: a importação é uma só por empresa e mês, com um arquivo do Domínio. Dados fictícios."""

from __future__ import annotations

import io

import pytest
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from openpyxl import Workbook
from tests.test_depara_ledger import setup  # noqa: F401  (fixture reuse)
from tests.test_month_close import D15, office  # noqa: F401
from tests.test_month_missing import ready  # noqa: F401

import apps.hub.month_sources_step  # noqa: F401
from apps.hub.models import (
    FinancialAccount,
    JournalEntry,
    MonthSourcesSummary,
    ReconciliationSourceFile,
)
from apps.hub.month_company import month_url, shared_reader, statement_files
from apps.hub.reconciliation_service import create_source_file, process_run

pytestmark = pytest.mark.django_db
OCT = "2026-10"


def _second_statement(office):  # noqa: F811
    """Outra conta da empresa com extrato em outubro (Itaú fictício)."""
    account = FinancialAccount.objects.create(
        organization=office["org"],
        company=office["company"],
        name="Itaú",
        account_reference="341:999",
        ledger_code="9",
    )
    ofx = (
        "OFXHEADER:100\n<OFX><BANKID>341<ACCTID>999<BANKTRANLIST>"
        "<STMTTRN><DTPOSTED>20261020<TRNAMT>-12.00<FITID>i-1<MEMO>TARIFA ITAU</STMTTRN>"
        "</BANKTRANLIST></OFX>"
    )
    source, run, _ = create_source_file(
        organization=office["org"],
        company=office["company"],
        financial_account=account,
        filename="itau-out.ofx",
        content=ofx.encode(),
        origin="bank_statement",
    )
    process_run(str(run.pk))
    return ReconciliationSourceFile.objects.get(pk=source.pk)


def _url(ready):  # noqa: F811
    return reverse("hub:reconciliation-month", args=[ready["company"].pk, OCT])


def _action(ready, data):  # noqa: F811
    return ready["client"].post(
        reverse("hub:reconciliation-month-action", args=[ready["company"].pk, OCT]), data
    )


def _summary(ready, source, missing):  # noqa: F811
    return MonthSourcesSummary.objects.create(
        organization=ready["org"],
        source_file=source,
        company=ready["company"],
        month=ready["source"].movements.first().occurred_on.replace(day=1),
        summary={"total": 2, "statuses": [], "parts": {}, "missing": missing},
    )


def test_imports_tab_shows_one_import_per_company_and_month(ready):  # noqa: F811
    _second_statement(ready)
    html = ready["client"].get(reverse("hub:reconciliation")).content.decode()
    assert 'aria-label="Importações por empresa e mês"' in html
    assert "Outubro de 2026" in html and "2 extratos" in html
    assert f'href="{_url(ready)}"' in html and "Abrir o mês" in html
    # Os arquivos ficam dentro da importação do mês, com as ações de antes.
    assert "Arquivos (2)" in html and "extrato-c.ofx" in html and "itau-out.ofx" in html
    # O Razão enviado (origem contábil) não entra como importação do mês.
    assert "razao-c.csv" not in html.split('id="processamentos"')[1].split("</section>")[0]


def test_imports_tab_is_unchanged_outside_direct_use(office):  # noqa: F811
    html = office["client"].get(reverse("hub:reconciliation")).content.decode()
    assert "Importações por empresa e mês" not in html
    assert "processamento" in html


def test_month_page_needs_direct_use(office):  # noqa: F811
    response = office["client"].get(
        reverse("hub:reconciliation-month", args=[office["company"].pk, OCT])
    )
    assert response.status_code == 404


def test_month_page_lists_every_account_and_the_four_steps(ready):  # noqa: F811
    _second_statement(ready)
    response = ready["client"].get(_url(ready))
    assert response.status_code == 200
    html = response.content.decode()
    for text in (
        "Importação de outubro de 2026 · 2 extratos",
        "Extratos do mês",
        "Documentos do mês",
        "Arquivo do Domínio",
        "Sai sozinho depois dos documentos",
        "Conferência com o Razão",
        "Depois de importar o arquivo no Domínio",
        "Ler os documentos e gerar o arquivo",
    ):
        assert text in html, text
    assert "Banco" in html and "Itaú" in html
    # D-512: a conferência com o Razão é o último passo, e nada pede para “pôr no arquivo”.
    assert html.index('id="arquivo-dominio"') < html.index('id="conferencia-razao"')
    assert "Pôr " not in html
    # D-508: antes da leitura, o envio fica aberto e não há “Leitura concluída”.
    assert "Leitura concluída" not in html and "month-files-again" not in html
    # D-507: sem a tabela “Cada conta do mês” no passo 2.
    assert "Cada conta do mês" not in html
    assert "Documentos do mês ainda não lidos" not in html
    assert "month-read-warnings" not in html


def test_documents_are_read_with_every_statement_of_the_month(ready, monkeypatch):  # noqa: F811
    from apps.hub.multisource.suggested_accounts import Chart

    itau = _second_statement(ready)
    chart = Chart(
        [
            {"account_code": 8, "account_name_raw": "BANCO SICREDI", "account_type_raw": "A"},
            {"account_code": 9, "account_name_raw": "BANCO ITAU", "account_type_raw": "A"},
            {"account_code": 227, "account_name_raw": "DESPESAS", "account_type_raw": "A"},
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
    stream = io.BytesIO()
    book.save(stream)
    response = _action(
        ready,
        {
            "month": OCT,
            "action": "simulate",
            "cashbook": SimpleUploadedFile("caixa.xlsx", stream.getvalue()),
        },
    )
    assert response.status_code == 302 and response["Location"].endswith("#arquivo-dominio")
    text = " ".join(str(item) for item in get_messages(response.wsgi_request))
    assert "Documentos do mês lidos com 2 extratos: Banco, Itaú." in text
    sources = {summary.source_file_id for summary in MonthSourcesSummary.objects.all()}
    assert sources == {ready["source"].pk, itau.pk}
    html = ready["client"].get(_url(ready)).content.decode()
    assert "Lidos com 2 de 2 extratos" in html
    # D-508 item 2: a leitura acabou e o envio fica fechado em “Enviar os arquivos de novo”.
    assert "Leitura concluída</span> com os 2 extratos" in html
    assert 'href="#arquivo-dominio">Ver o arquivo no passo 3' in html
    form = html.split('class="multisource-manual month-files-again"')[1].split("</details>")[0]
    assert "Enviar os arquivos de novo" in form and "gerar o arquivo</button>" in form
    # D-510: o arquivo lido com os dois extratos aparece uma vez, com o nome e o que é.
    attached = html.split('id="month-attached-title"')[1].split("</section>")[0]
    assert "Arquivos anexados (1)" in attached and attached.count("caixa.xlsx") == 1
    assert "Caixa do cliente" in attached


def test_export_returns_to_the_month_page(ready):  # noqa: F811
    from apps.hub.views import _result_page_target

    request = ready["client"].get(_url(ready)).wsgi_request
    assert _result_page_target(request, _url(ready)) == _url(ready)
    assert _result_page_target(request, "/app/") == ""


def test_statement_files_leave_out_what_was_read_from_dominio(ready):  # noqa: F811
    from datetime import date

    files = statement_files(ready["org"], ready["company"], date(2026, 10, 1))
    assert [item.original_filename for item in files] == ["extrato-c.ofx"]
    url = month_url(ready["company"], date(2026, 10, 1))
    assert url.endswith(f"/mes/{ready['company'].pk}/2026-10/")


def test_each_scanned_page_goes_to_the_ai_once(ready, monkeypatch):  # noqa: F811
    calls = []

    def reader(image, **kwargs):
        calls.append((image, kwargs))
        return f"lido {kwargs['page']}"

    monkeypatch.setattr("apps.hub.month_sources_step._image_reader", lambda source: reader)
    once = shared_reader(ready["org"], ready["company"])
    assert once(b"pagina", source="boletos.pdf", page=1) == "lido 1"
    assert once(b"pagina", source="boletos.pdf", page=1) == "lido 1"
    assert once(b"outra", source="boletos.pdf", page=2) == "lido 2"
    assert len(calls) == 2
    monkeypatch.setattr("apps.hub.month_sources_step._image_reader", lambda source: None)
    assert shared_reader(ready["org"], ready["company"]) is None


def test_step_three_points_to_the_warnings_instead_of_saying_nothing_is_missing(ready):  # noqa: F811
    _summary(ready, ready["source"], {"error": "Ligue a conta do banco a uma conta contábil."})
    html = ready["client"].get(_url(ready)).content.decode()
    assert "1 conta com aviso no passo 2" in html
    assert "Ligue a conta do banco a uma conta contábil." in html
    # D-507 item 2: o aviso aparece com o nome da conta, sem a tabela.
    warnings = html.split('class="month-read-warnings"')[1].split("</ul>")[0]
    assert ready["source"].financial_account.name in warnings
    assert "Cada conta do mês" not in html
    assert "Nenhum lançamento pronto falta" not in html


def test_a_company_of_another_office_is_not_found(ready):  # noqa: F811
    """Isolamento (matriz: ACCEPTED_UNPAIRED): a empresa vem da carteira do escritório da sessão."""
    from apps.hub.models import ClientCompany
    from apps.organizations.models import Organization

    other = Organization.objects.create(name="Outro", slug="outro-d506")
    foreign = ClientCompany.objects.create(organization=other, name="Alheia", dominio_code="X9")
    page = reverse("hub:reconciliation-month", args=[foreign.pk, OCT])
    action = reverse("hub:reconciliation-month-action", args=[foreign.pk, OCT])
    assert ready["client"].get(page).status_code == 404
    response = ready["client"].post(action, {"action": "generate"})
    assert response.status_code == 404 and "Alheia" not in response.content.decode()
    assert ready["client"].get(_url(ready).replace(OCT, "2026-13")).status_code == 404
    assert not JournalEntry.objects.filter(purpose="month_close").exists()


def test_partial_read_says_how_many_statements(ready):  # noqa: F811
    """D-508 item 2: com um de dois extratos lidos, a página diz quantos."""
    _second_statement(ready)
    _summary(ready, ready["source"], {})
    html = ready["client"].get(_url(ready)).content.decode()
    assert "Leitura concluída</span> com 1 de 2 extratos" in html


def test_scanned_files_are_kept_by_name():
    """D-510 item 2: cada PDF escaneado com o nome e as páginas, sem guardar o arquivo."""
    from types import SimpleNamespace

    from apps.hub.month_sources_step import _files
    from apps.hub.multisource.browser_ocr import BrowserScan

    scans = [
        BrowserScan("boletos out.pdf", {1: ("", 0), 2: ("", 0)}, {}),
        BrowserScan("recibo.pdf", {1: ("", 0)}, {}),
    ]
    assert _files(SimpleNamespace(cleaned_data={"scans": scans})) == [
        {"label": "Escaneado lido neste computador · 2 páginas", "name": "boletos out.pdf"},
        {"label": "Escaneado lido neste computador · 1 página", "name": "recibo.pdf"},
    ]


def test_attached_files_join_the_statements_and_escape_the_name(ready):  # noqa: F811
    """D-510: arquivos diferentes por extrato aparecem juntos; leitura de outro mês não conta."""
    itau = _second_statement(ready)
    first = _summary(ready, ready["source"], {})
    second = _summary(ready, itau, {})
    shared = {"label": "Francesinha Sicredi (PDF)", "name": "francesinha <b>out</b>.pdf"}
    old = {"label": "Escaneados lidos neste computador", "name": "3 páginas"}
    MonthSourcesSummary.objects.filter(pk=first.pk).update(files=[shared])
    MonthSourcesSummary.objects.filter(pk=second.pk).update(files=[shared, old])
    html = ready["client"].get(_url(ready)).content.decode()
    attached = html.split('id="month-attached-title"')[1].split("</section>")[0]
    assert "Arquivos anexados (2)" in attached and "3 páginas" in attached
    assert attached.count("francesinha &lt;b&gt;out&lt;/b&gt;.pdf") == 1

    MonthSourcesSummary.objects.update(month="2026-09-01")
    assert "month-attached" not in ready["client"].get(_url(ready)).content.decode()


def test_scans_status_points_to_the_button_instead_of_saying_it_is_done():
    """D-508 item 1: a leitura no computador não diz “Leitura concluída” antes do envio."""
    from pathlib import Path

    script = (
        Path(__file__).resolve().parents[1] / "src/apps/hub/static/hub/multisource-scans.js"
    ).read_text()
    assert "Leitura concluída" not in script
    assert "Escaneados lidos neste computador" in script and "Falta enviar" in script


def _portfolio(ready, query=f"?month={OCT}"):  # noqa: F811
    return ready["client"].get(reverse("hub:reconciliation-portfolio") + query).content.decode()


def test_company_has_one_button_for_the_whole_month(ready):  # noqa: F811
    """D-528: duas contas com extrato, um botão só, que abre a página do mês."""
    source = _second_statement(ready)
    html = _portfolio(ready)
    assert html.count("Abrir conciliação") == 1 and f'href="{_url(ready)}"' in html
    assert "Itaú" in html and "itau-out.ofx" in html  # as contas continuam à vista
    for gone in ("Abrir conferência", "Próximo passo", "Enviar extrato", "Buscar Razão"):
        assert gone not in html
    assert reverse("hub:reconciliation-source-review", args=[source.pk]) not in html
    assert ready["client"].get(_url(ready)).status_code == 200
    one = _portfolio(ready, f"?month={OCT}&company={ready['company'].pk}")
    assert one.count("Abrir conciliação") == 1 and 'id="portfolio-account"' not in one


def test_company_without_statement_in_the_month_imports_and_comes_last(ready):  # noqa: F811
    from apps.hub.models import ClientCompany

    ClientCompany.objects.create(organization=ready["org"], name="AAA Sem extrato")
    html = _portfolio(ready)
    assert html.index("Abrir conciliação") < html.index("AAA Sem extrato")
    html = _portfolio(ready, "?month=2026-07")
    assert "Abrir conciliação" not in html and "Sem extrato no mês" in html
    assert f"open_upload=1&amp;upload_company={ready['company'].pk}" in html


def test_reconciliation_menu_opens_the_companies(ready, settings):  # noqa: F811
    portfolio = reverse("hub:reconciliation-portfolio")
    menu = f'href="{portfolio}" aria-current="'  # “page” na própria tela, “location” nas de dentro
    for url in (portfolio, _url(ready), reverse("hub:reconciliation")):
        assert menu in ready["client"].get(url).content.decode(), url
    page = ready["client"].get(_url(ready)).content.decode()
    assert f'href="{portfolio}?month={OCT}">Conciliação por empresa</a>' in page
    statement = reverse("hub:reconciliation-source-review", args=[ready["source"].pk])
    assert f'href="{_url(ready)}">Voltar ao mês</a>' in (
        ready["client"].get(statement).content.decode()
    )
    settings.CICA_DIRECT_USE_ORGANIZATION_IDS = []
    html = _portfolio(ready)
    assert "Abrir conciliação" not in html and "Próximo passo" in html
    assert f'href="{reverse("hub:reconciliation")}"' in html and menu not in html

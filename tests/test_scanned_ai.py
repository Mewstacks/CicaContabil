"""D-463 item 8: a IA lê a página escaneada que o OCR não entendeu. Sem chamada real."""

from __future__ import annotations

import base64
import json
from datetime import date
from types import SimpleNamespace

import pytest
from django.urls import reverse

from apps.hub.depara_ai_auto import DeparaAiUnavailable
from apps.hub.multisource import scanned_ai
from apps.hub.multisource.browser_ocr import MAX_AI_PAGES, parse_scans
from apps.hub.multisource.common import MultisourceError
from apps.hub.multisource.scanned_documents import ScannedDocument, pages_for_ai
from apps.hub.multisource.service import SimulationSources, _read_with_ai
from apps.intelligence.models import EgressAudit
from test_multisource_browser_ocr import BOLETO, RECEIPT_FIRST, REREAD, tsv
from test_multisource_screen import screen  # noqa: F401 - fixture

JPEG = b"\xff\xd8\xff\xe0" + b"0" * 64
IMAGE = "data:image/jpeg;base64," + base64.b64encode(JPEG).decode()


def _scan_payload(pages):
    return json.dumps({"version": 1, "files": [{"name": "boletos.pdf", "pages": pages}]})


def test_images_are_parsed_and_limited():
    scans = parse_scans(_scan_payload([{"page": 1, "tsv": tsv(BOLETO), "image": IMAGE}]))
    assert scans[0].images == {1: JPEG}
    with pytest.raises(MultisourceError, match="imagem"):
        parse_scans(_scan_payload([{"page": 1, "tsv": "", "image": "data:image/png;base64,AA"}]))
    many = [{"page": n, "tsv": "", "image": IMAGE} for n in range(1, MAX_AI_PAGES + 2)]
    with pytest.raises(MultisourceError, match="IA"):
        parse_scans(_scan_payload(many))


def test_pages_for_ai_are_the_unread_ones():
    from apps.hub.multisource.scanned_documents import _tsv_text

    first = {1: _tsv_text(tsv(BOLETO)), 2: _tsv_text(tsv(RECEIPT_FIRST)), 3: ("", 0)}
    assert pages_for_ai(first, {}) == [2, 3]


def _document(page, cents):
    return ScannedDocument("boletos.pdf", page, "recibo", cents, None, (), "", 90)


def test_only_pages_without_value_go_to_the_reader():
    calls = []

    def reader(image, *, source, page):
        calls.append(page)
        return _document(page, 65000)

    read = [_document(1, 18300), _document(2, None)]
    sources = SimulationSources(statement=b"", image_reader=reader)
    result, notes = _read_with_ai(read, {1: JPEG, 2: JPEG}, "boletos.pdf", sources)
    assert calls == [2]
    assert [d.amount_cents for d in result] == [18300, 65000]
    assert "lida(s) pela IA" in notes[0]

    def capped(image, *, source, page):
        raise DeparaAiUnavailable("teto de gasto da IA atingido")

    sources = SimulationSources(statement=b"", image_reader=capped)
    result, notes = _read_with_ai(read, {2: JPEG}, "boletos.pdf", sources)
    assert [d.amount_cents for d in result] == [18300, None]
    assert "teto de gasto" in notes[0]


@pytest.mark.django_db
def test_read_page_uses_the_d395_cap_and_audit(organization, settings, monkeypatch):
    settings.CICA_DEPARA_AI_DAILY_CENTS = 100
    answer = {
        "tipo": "boleto",
        "valor": "1.830,00",
        "vencimento": "2026-10-20",
        "cnpj_cpf": ["22.222.222/0001-22", "11.111.111/0001-11"],
        "numero": "0051845/01",
        "emitente": "FORNECEDOR ALFA LTDA",
    }
    sent = []

    def fake_post(payload):
        sent.append(payload)
        content = [{"type": "text", "text": json.dumps(answer)}]
        usage = {"input_tokens": 2000, "output_tokens": 80}
        return {"stop_reason": "end_turn", "content": content, "usage": usage}, 200, "req-1"

    monkeypatch.setattr(scanned_ai, "_post", fake_post)
    document = scanned_ai.read_page(
        JPEG,
        organization=organization,
        source="boletos.pdf",
        page=2,
        own_tax_id="11111111000111",
    )
    assert document.amount_cents == 183000 and document.due_on == date(2026, 10, 20)
    assert document.tax_ids == ("22222222000122",) and document.kind == "boleto"
    image = sent[0]["messages"][0]["content"][0]
    assert image["type"] == "image" and image["source"]["media_type"] == "image/jpeg"
    audit = EgressAudit.objects.get()
    assert audit.purpose == "depara_auto" and audit.call_state == "succeeded"
    answer["valor"] = None
    assert scanned_ai.read_page(JPEG, organization=organization, source="b", page=1) is None
    settings.CICA_DEPARA_AI_DAILY_CENTS = 0
    with pytest.raises(DeparaAiUnavailable):
        scanned_ai.read_page(JPEG, organization=organization, source="b", page=1)


def test_ai_stage_returns_nothing_when_ai_is_off(screen):  # noqa: F811
    body = {"pages": [{"page": 1, "tsv": tsv(RECEIPT_FIRST), "retry_tsv": tsv("nada")}]}
    response = screen["client"].post(
        reverse(REREAD) + "?stage=ai", json.dumps(body), content_type="application/json"
    )
    assert response.status_code == 200 and response.json() == {"pages": []}


def test_month_step_reader_only_when_ai_is_enabled(settings):
    from apps.hub.month_sources_step import _image_reader

    source = SimpleNamespace(organization=None, company=None)
    assert _image_reader(source) is None

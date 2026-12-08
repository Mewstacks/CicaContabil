"""Documentos escaneados lidos no navegador (D-434, PC-33).

O navegador faz o OCR e envia, por página, o TSV do Tesseract (palavras, posição e confiança).
Aqui o TSV é validado e convertido em texto pelo mesmo `_tsv_text` do comando; a interpretação é
a de `documents_from_pages`. Nada é guardado.
"""

from __future__ import annotations

import base64
import binascii
import json
import re
from dataclasses import dataclass, field
from typing import Any

from apps.hub.multisource.common import MultisourceError
from apps.hub.multisource.scanned_documents import MAX_PAGES, PageTexts, _tsv_text

MAX_FILES = 5
MAX_PAGE_TSV = 256 * 1024
MAX_TOTAL_TSV = 8 * 1024 * 1024
MAX_NAME = 120
MAX_AI_PAGES = 6  # D-463 item 8: páginas que vão à IA por envio
MAX_IMAGE_BYTES = 600 * 1024
IMAGE_PREFIX = "data:image/jpeg;base64,"
TSV_HEADER = "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num"


@dataclass(frozen=True)
class BrowserScan:
    name: str
    first: PageTexts
    second: PageTexts
    images: dict[int, bytes] = field(default_factory=dict)

    @property
    def pages(self) -> int:
        return len(self.first)


def _name(value: Any) -> str:
    if not isinstance(value, str):
        raise MultisourceError("Documentos escaneados: nome de arquivo inválido.")
    name = re.sub(r"[\x00-\x1f\x7f/\\]", "", value).strip()[:MAX_NAME]
    return name or "documento.pdf"


def _tsv(value: Any, total: list[int]) -> tuple[str, int]:
    if not isinstance(value, str):
        raise MultisourceError("Documentos escaneados: leitura de página inválida.")
    size = len(value.encode("utf-8"))
    if size > MAX_PAGE_TSV:
        raise MultisourceError("Documentos escaneados: leitura de uma página excede 256 KiB.")
    total[0] += size
    if total[0] > MAX_TOTAL_TSV:
        raise MultisourceError(
            "Documentos escaneados: a leitura excede 8 MiB; envie menos páginas."
        )
    if value and not value.startswith(TSV_HEADER):
        raise MultisourceError("Documentos escaneados: leitura fora do formato do OCR.")
    return _tsv_text(value)


def _image(value: Any, count: list[int]) -> bytes:
    if not isinstance(value, str) or not value.startswith(IMAGE_PREFIX):
        raise MultisourceError("Documentos escaneados: imagem de página inválida.")
    count[0] += 1
    if count[0] > MAX_AI_PAGES:
        raise MultisourceError(f"Documentos escaneados: até {MAX_AI_PAGES} páginas para a IA.")
    try:
        data = base64.b64decode(value[len(IMAGE_PREFIX) :], validate=True)
    except (binascii.Error, ValueError) as exc:
        raise MultisourceError("Documentos escaneados: imagem de página inválida.") from exc
    if len(data) > MAX_IMAGE_BYTES or not data.startswith(b"\xff\xd8"):
        raise MultisourceError("Documentos escaneados: imagem de página inválida.")
    return data


def _pages(raw: Any, total: list[int], *, allow_second: bool) -> tuple[PageTexts, PageTexts]:
    if not isinstance(raw, list) or len(raw) > MAX_PAGES:
        raise MultisourceError("Documentos escaneados: até 300 páginas por arquivo.")
    first: PageTexts = {}
    second: PageTexts = {}
    for item in raw:
        if not isinstance(item, dict):
            raise MultisourceError("Documentos escaneados: leitura de página inválida.")
        page = item.get("page")
        if isinstance(page, bool) or not isinstance(page, int) or not 1 <= page <= MAX_PAGES:
            raise MultisourceError("Documentos escaneados: número de página inválido.")
        if page in first:
            raise MultisourceError("Documentos escaneados: página repetida.")
        first[page] = _tsv(item.get("tsv"), total)
        if "retry_tsv" in item:
            if not allow_second:
                raise MultisourceError("Documentos escaneados: leitura de página inválida.")
            second[page] = _tsv(item["retry_tsv"], total)
    return first, second


def parse_scans(payload: str) -> list[BrowserScan]:
    """Campo oculto da tela: `{"version": 1, "files": [{"name", "pages": [{"page", "tsv",
    "retry_tsv"?}]}]}`. Vazio devolve lista vazia."""
    if not payload.strip():
        return []
    try:
        data = json.loads(payload)
    except ValueError as exc:
        raise MultisourceError("Documentos escaneados: leitura ilegível; leia de novo.") from exc
    if not isinstance(data, dict) or data.get("version") != 1:
        raise MultisourceError("Documentos escaneados: leitura ilegível; leia de novo.")
    files = data.get("files")
    if not isinstance(files, list) or len(files) > MAX_FILES:
        raise MultisourceError("Documentos escaneados: até 5 arquivos por simulação.")
    total = [0]
    count = [0]
    scans = []
    for item in files:
        if not isinstance(item, dict):
            raise MultisourceError("Documentos escaneados: leitura ilegível; leia de novo.")
        first, second = _pages(item.get("pages"), total, allow_second=True)
        images = {
            page["page"]: _image(page["image"], count)
            for page in item.get("pages")
            if isinstance(page, dict) and "image" in page
        }
        scans.append(BrowserScan(_name(item.get("name")), first, second, images))
    return scans


def parse_both_passes(payload: bytes) -> tuple[PageTexts, PageTexts]:
    """Corpo do pedido das páginas para a IA: `{"stage": "ai", "pages": [{"page", "tsv",
    "retry_tsv"?}]}` de um arquivo (D-463 item 8)."""
    if len(payload) > MAX_TOTAL_TSV + 64 * 1024:
        raise MultisourceError(
            "Documentos escaneados: a leitura excede 8 MiB; envie menos páginas."
        )
    try:
        data = json.loads(payload)
    except ValueError as exc:
        raise MultisourceError("Documentos escaneados: leitura ilegível.") from exc
    if not isinstance(data, dict):
        raise MultisourceError("Documentos escaneados: leitura ilegível.")
    return _pages(data.get("pages"), [0], allow_second=True)


def parse_first_pass(payload: bytes) -> PageTexts:
    """Corpo do pedido de releitura: `{"pages": [{"page", "tsv"}]}` de um arquivo."""
    if len(payload) > MAX_TOTAL_TSV + 64 * 1024:
        raise MultisourceError(
            "Documentos escaneados: a leitura excede 8 MiB; envie menos páginas."
        )
    try:
        data = json.loads(payload)
    except ValueError as exc:
        raise MultisourceError("Documentos escaneados: leitura ilegível.") from exc
    if not isinstance(data, dict):
        raise MultisourceError("Documentos escaneados: leitura ilegível.")
    first, _second = _pages(data.get("pages"), [0], allow_second=False)
    return first

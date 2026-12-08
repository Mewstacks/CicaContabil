"""D-458: reconhece pelo conteúdo cada arquivo enviado de uma vez no Fechamento do mês.

O navegador lê o texto das primeiras páginas de cada PDF (PDFium) e manda só esse texto; o `.xls`
vem inteiro, porque é pequeno e só o servidor o lê. Nada é guardado aqui: a resposta diz a qual
campo da tela cada arquivo vai, e a pessoa confere antes de simular.
"""

from __future__ import annotations

import calendar
import re
from dataclasses import dataclass
from datetime import date

from apps.hub.multisource.common import MAX_SOURCE_BYTES, MultisourceError

SCANS = "scans"
MAX_FILES = 40
MAX_TEXT = 64 * 1024

# Ordem importa: o Razão e o extrato vêm primeiro porque os históricos deles podem citar
# "fatura", "aplicação" ou "francesinha"; os cabeçalhos dos dois não aparecem nos demais.
PDF_MARKERS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("ledger", re.compile(r"^\s*RAZ[ÃA]O\s*$", re.M)),
    ("statement", re.compile(r"Extrato \(Per[íi]odo de")),
    ("collection", re.compile(r"Relat[óo]rio Financeiro Francesinha")),
    ("investment", re.compile(r"Extrato de Aplica[çc][ãa]o")),
    ("loan", re.compile(r"Parcelas do T[íi]tulo")),
    ("card", re.compile(r"Total (?:desta Fatura|fatura de)")),
)
NOTES = {
    "collection": "Relatório Financeiro Francesinha",
    "investment": "Extrato de Aplicação",
    "loan": "Parcelas do empréstimo",
    "card": "Fatura do cartão",
    "ledger": "Razão do Domínio",
    "statement": "Extrato Sicredi",
    "cashbook": "Caixa do cliente (planilha)",
    SCANS: "PDF sem texto; lido neste computador",
}
OPENING = {"receivable": "receivables", "payable": "payables"}
REFERENCE = {"receivable": "reference_receivables", "payable": "reference_payables"}
KIND_LABEL = {"receivable": "Contas a receber", "payable": "Contas a pagar"}


@dataclass(frozen=True)
class Entry:
    """Um arquivo da seleção: extensão e, conforme o tipo, o texto lido ou o conteúdo."""

    index: int
    extension: str
    text: str | None = None
    content: bytes | None = None


@dataclass(frozen=True)
class Position:
    index: int
    kind: str
    emitted_on: date | None


def classify_pdf_text(text: str) -> str:
    """Campo do PDF pelo texto das primeiras páginas; vazio = escaneado; "" = não reconhecido."""
    if not text.strip():
        return SCANS
    for field, marker in PDF_MARKERS:
        if marker.search(text):
            return field
    return ""


def _month_end(month: date) -> date:
    return month.replace(day=calendar.monthrange(month.year, month.month)[1])


def assign_positions(positions: list[Position], month: date | None) -> dict[int, tuple[str, str]]:
    """Abertura ou referência de cada posição de títulos (D-458 item 2)."""
    result: dict[int, tuple[str, str]] = {}
    for kind in OPENING:
        same = sorted(
            (p for p in positions if p.kind == kind),
            key=lambda p: (p.emitted_on is None, p.emitted_on or date.max, p.index),
        )
        for order, position in enumerate(same):
            emitted = position.emitted_on
            when = f", emitido em {emitted:%d/%m/%Y}" if emitted else ""
            if month is not None and emitted is not None:
                opening = emitted <= _month_end(month)
            else:
                opening = order == 0
            field = OPENING[kind] if opening else REFERENCE[kind]
            role = "abertura" if opening else "referência do próprio mês"
            result[position.index] = (field, f"{KIND_LABEL[kind]}, {role}{when}")
    return result


def _position(entry: Entry) -> Position | None:
    from apps.hub.multisource.title_position import read_title_position_xls

    try:
        parsed = read_title_position_xls(entry.content or b"")
    except MultisourceError:
        return None
    return Position(entry.index, parsed.kind, parsed.emitted_on)


def classify(entries: list[Entry], month: date | None) -> list[dict[str, str | int]]:
    """Destino de cada arquivo; um segundo arquivo para a mesma fonte fica de fora, avisado."""
    if len(entries) > MAX_FILES:
        raise MultisourceError(f"Envie no máximo {MAX_FILES} arquivos de uma vez.")
    found: dict[int, tuple[str, str]] = {}
    positions: list[Position] = []
    for entry in entries:
        extension = entry.extension.lower().lstrip(".")
        if extension == "pdf":
            text = entry.text or ""
            if len(text) > MAX_TEXT:
                raise MultisourceError("Texto do PDF grande demais para reconhecer.")
            field = classify_pdf_text(text)
            found[entry.index] = (field, NOTES.get(field, "PDF não reconhecido"))
        elif extension == "xls":
            if len(entry.content or b"") > MAX_SOURCE_BYTES:
                found[entry.index] = ("", "Planilha maior que 25 MiB")
                continue
            position = _position(entry)
            if position is None:  # D-467: .xls que não é posição vai para o caixa do cliente
                found[entry.index] = ("cashbook", NOTES["cashbook"])
            else:
                positions.append(position)
        elif extension == "xlsx":
            found[entry.index] = ("cashbook", NOTES["cashbook"])
        elif extension == "csv":
            found[entry.index] = ("ledger", "Razão em CSV")
        else:
            found[entry.index] = ("", "Formato não aceito")
    found.update(assign_positions(positions, month))
    taken: set[str] = set()
    result: list[dict[str, str | int]] = []
    for entry in sorted(entries, key=lambda e: e.index):
        field, note = found[entry.index]
        if field and field != SCANS:
            if field in taken:
                field, note = "", f"{note}; já há outro arquivo para esta fonte"
            else:
                taken.add(field)
        result.append({"index": entry.index, "field": field, "note": note})
    return result

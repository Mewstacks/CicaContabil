"""Planilha de caixa preparada pelo cliente (`.xlsx` ou `.xls`) — D-409 e D-467, PC-33.

Cada aba é uma conta (ex.: SICREDI, CAIXA, CEF). O formato fixo tem as colunas DATA, HISTÓRICO,
ENTRADA, SAÍDA e SALDO. Linhas sem entrada nem saída continuam o histórico da linha anterior (listas
longas de notas). O mês do cabeçalho da aba não é usado: só a data de cada linha. Referências (NF,
CT-e) são extraídas do histórico.

D-467: a aba fora do formato fixo é lida com um mapa de colunas (`ColumnMap`) que a IA monta a
partir de uma amostra; quem lê as linhas e confere o resultado é este módulo.
"""

from __future__ import annotations

import io
import re
import unicodedata
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

from apps.hub.multisource.common import (
    MAX_SOURCE_BYTES,
    MultisourceError,
    cents_from_number,
    parse_day,
)

LAYOUT = "client-cashbook-xlsx-v1"
MAX_ROWS = 100_000
HEADERS = {
    "DATA": "date",
    "HISTÓRICO": "history",
    "HISTORICO": "history",
    "ENTRADA": "inflow",
    "SAÍDA": "outflow",
    "SAIDA": "outflow",
    "SALDO": "balance",
}
TOKEN = re.compile(r"[A-ZÀ-Ú]+|\d+(?:/\d+)?")
KIND_WORDS = {
    "NF": "nf",
    "NFS": "nf",
    "NOTA": "nf",
    "NOTAS": "nf",
    "CTE": "cte",
    "CT": "cte",
    "FATURA": "doc",
    "DEBITO": "doc",
    "DÉBITO": "doc",
}


@dataclass(frozen=True)
class DocumentRef:
    kind: str  # "nf", "cte" ou "doc"
    number: str
    installment: str = ""

    def __str__(self) -> str:
        label = {"nf": "NF", "cte": "CT-e", "doc": "Doc."}[self.kind]
        return f"{label} {self.number}" + (f"/{self.installment}" if self.installment else "")


@dataclass(frozen=True)
class CashbookLine:
    sheet: str
    row: int
    occurred_on: date
    history: str
    inflow_cents: int
    outflow_cents: int
    balance_cents: int | None
    refs: tuple[DocumentRef, ...] = field(default=())

    @property
    def amount_cents(self) -> int:
        """Positivo para entrada, negativo para saída."""
        return self.inflow_cents - self.outflow_cents


@dataclass(frozen=True)
class CashbookSheet:
    name: str
    opening_cents: int
    lines: tuple[CashbookLine, ...]
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class Cashbook:
    sheets: tuple[CashbookSheet, ...]
    notes: tuple[str, ...] = ()  # D-467: abas lidas pela IA ou deixadas de fora, com o motivo

    def sheet(self, name: str) -> CashbookSheet:
        wanted = name.strip().upper()
        for sheet in self.sheets:
            if sheet.name.strip().upper() == wanted:
                return sheet
        raise MultisourceError(
            f"Caixa do cliente: aba {name!r} não encontrada; abas: "
            + ", ".join(s.name for s in self.sheets)
        )


def extract_refs(history: str) -> tuple[DocumentRef, ...]:
    """Extrai NF/CT-e do histórico: "FRANC NF 29740/03", "PAGTO XY (CTE 323599, 323808)".

    Um número só vira referência quando vem depois de uma palavra de documento (NF, CTE, FATURA...).
    "SERIE 200" é ignorado. Parcela só quando o sufixo tem até 2 dígitos.
    """
    refs: list[DocumentRef] = []
    kind = ""
    skip_next = False
    for piece in TOKEN.findall(history.upper()):
        if piece.isalpha():
            if piece == "SERIE":
                skip_next = True
            elif piece in KIND_WORDS:
                kind = KIND_WORDS[piece]
            elif piece not in {"E", "DE"}:
                kind = "" if len(piece) > 2 else kind
            continue
        if skip_next:
            skip_next = False
            continue
        if not kind:
            continue
        number, _, installment = piece.partition("/")
        if len(installment) > 2:
            number, installment = piece, ""
        ref = DocumentRef(kind, number.lstrip("0") or "0", installment)
        if ref not in refs:
            refs.append(ref)
    return tuple(refs)


def parse_cashbook_sheet(name: str, rows: list[list[object]]) -> CashbookSheet | None:
    """Interpreta uma aba; devolve None se a aba não tiver o cabeçalho de caixa."""
    columns: dict[str, int] = {}
    opening = 0
    lines: list[dict[str, object]] = []
    warnings: list[str] = []
    for number, row in enumerate(rows, 1):
        texts = [str(c).strip().upper() if c not in (None, "") else "" for c in row]
        if not columns:
            found = {HEADERS[t]: i for i, t in enumerate(texts) if t in HEADERS}
            if {"date", "history", "inflow", "outflow"} <= set(found):
                columns = found
            continue

        def cell(key: str, row: list[object] = row, columns: dict[str, int] = columns) -> object:
            index = columns.get(key, -1)
            return row[index] if 0 <= index < len(row) else None

        history = str(cell("history") or "").strip()
        inflow, outflow = cents_from_number(cell("inflow")), cents_from_number(cell("outflow"))
        if history.upper() == "SALDO ANTERIOR":
            opening = cents_from_number(cell("balance"))
            continue
        if not history and not inflow and not outflow:
            continue
        if inflow < 0 or outflow < 0 or (inflow and outflow):
            raise MultisourceError(
                f"Caixa do cliente: aba {name}, linha {number} com entrada e saída ao mesmo tempo "
                "ou valor negativo."
            )
        if not inflow and not outflow:
            if lines:
                lines[-1]["history"] = f"{lines[-1]['history']} {history}".strip()
            else:
                warnings.append(
                    f"Aba {name}, linha {number}: histórico sem valor antes do 1º movimento."
                )
            continue
        try:
            occurred = parse_day(cell("date"))
        except MultisourceError as exc:
            raise MultisourceError(f"Caixa do cliente: aba {name}, linha {number}: {exc}") from exc
        if occurred is None:
            raise MultisourceError(f"Caixa do cliente: aba {name}, linha {number} sem data.")
        balance = cell("balance")
        lines.append(
            {
                "row": number,
                "date": occurred,
                "history": history,
                "inflow": inflow,
                "outflow": outflow,
                "balance": cents_from_number(balance)
                if isinstance(balance, (int, float))
                else None,
            }
        )
        if len(lines) > MAX_ROWS:
            raise MultisourceError("Caixa do cliente: aba excede 100.000 linhas.")
    if not columns:
        return None
    running = opening
    result = []
    for item in lines:
        running += int(item["inflow"]) - int(item["outflow"])  # type: ignore[call-overload]
        reported = item["balance"]
        if reported is not None and reported != running:
            warnings.append(
                f"Aba {name}, linha {item['row']}: saldo da planilha difere do calculado "
                f"({int(reported) / 100:.2f} vs. {running / 100:.2f})."  # type: ignore[call-overload]
            )
        history = str(item["history"])
        result.append(
            CashbookLine(
                name,
                int(item["row"]),  # type: ignore[call-overload]
                item["date"],  # type: ignore[arg-type]
                history,
                int(item["inflow"]),  # type: ignore[call-overload]
                int(item["outflow"]),  # type: ignore[call-overload]
                reported,  # type: ignore[arg-type]
                extract_refs(history),
            )
        )
    return CashbookSheet(name, opening, tuple(result), tuple(warnings))


@dataclass(frozen=True)
class ColumnMap:
    """D-467: onde estão os campos numa aba fora do formato fixo (colunas a partir de 0)."""

    header_row: int  # linha do cabeçalho (a partir de 1); 0 quando os dados começam na 1ª linha
    date: int
    history: tuple[int, ...]
    inflow: int | None = None
    outflow: int | None = None
    amount: int | None = None  # valor único: com sinal ou com a coluna de tipo
    kind: int | None = None
    outflow_words: tuple[str, ...] = ()  # textos da coluna de tipo que indicam saída
    positive_is_outflow: bool = False
    balance: int | None = None


LayoutReader = Callable[[str, list[list[object]]], "ColumnMap | str | None"]
SKIP_WORDS = ("TOTAL", "SUBTOTAL", "SALDO", "SOMA")
OPENING_WORDS = ("SALDO ANTERIOR", "SALDO INICIAL", "SALDO DO MES ANTERIOR")


def plain(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", text).strip().upper()


def _money(value: object) -> int | None:
    """Valor de planilha em qualquer grafia usual; 0 para vazio, None quando não é valor."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return 0
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float, Decimal)):
        return cents_from_number(value)
    text = str(value).strip().upper().replace("R$", "").replace(" ", "")
    negative = text.startswith("(") and text.endswith(")")
    text = text.strip("()")
    if text.endswith(("D", "C")) and len(text) > 1:
        negative = negative or text.endswith("D")
        text = text[:-1]
    if text.startswith("-"):
        negative, text = True, text[1:]
    if not re.fullmatch(r"[\d.,]+", text) or not re.search(r"\d", text):
        return None
    if "," in text and (text.rfind(",") > text.rfind(".")):
        text = text.replace(".", "").replace(",", ".")
    else:
        text = text.replace(",", "")
    try:
        cents = int((Decimal(text) * 100).to_integral_value())
    except InvalidOperation:
        return None
    return -cents if negative else cents


def _day(value: object) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)) and not isinstance(value, bool) and 20_000 < value < 80_000:
        return date(1899, 12, 30) + timedelta(days=int(value))  # número de série do Excel
    if isinstance(value, str):
        text = value.strip()
        for fmt in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"):
            try:
                return datetime.strptime(text, fmt).date()
            except ValueError:
                continue
    return None


def parse_mapped_sheet(
    name: str, rows: list[list[object]], mapping: ColumnMap
) -> CashbookSheet | str:
    """Lê a aba com o mapa; devolve o motivo (texto) quando o mapa não se confirma nas linhas."""

    def cell(row: list[object], index: int | None) -> object:
        return row[index] if index is not None and 0 <= index < len(row) else None

    opening = 0
    good: list[dict[str, object]] = []
    bad = 0
    for number, row in enumerate(rows, 1):
        if number <= mapping.header_row:
            continue
        history = " ".join(
            str(cell(row, i)).strip() for i in mapping.history if str(cell(row, i) or "").strip()
        )
        label = plain(history)
        if mapping.amount is not None:
            value = _money(cell(row, mapping.amount))
            if value is None:
                bad += 1
                continue
            if mapping.kind is not None:
                kind = plain(cell(row, mapping.kind))
                words = {plain(w) for w in mapping.outflow_words if plain(w)}
                is_out = bool(kind) and (kind in words or bool(set(kind.split()) & words))
                value = -abs(value) if is_out else abs(value)
            elif mapping.positive_is_outflow:
                value = -value
            inflow, outflow = max(value, 0), max(-value, 0)
        else:
            raw_in, raw_out = _money(cell(row, mapping.inflow)), _money(cell(row, mapping.outflow))
            if raw_in is None or raw_out is None:
                bad += 1
                continue
            inflow, outflow = abs(raw_in), abs(raw_out)
            if inflow and outflow:
                bad += 1
                continue
        if label.startswith(OPENING_WORDS):
            balance = _money(cell(row, mapping.balance)) if mapping.balance is not None else None
            opening = balance if balance else inflow - outflow
            continue
        if label.startswith(SKIP_WORDS) or (not label and not inflow and not outflow):
            continue
        occurred = _day(cell(row, mapping.date))
        if not inflow and not outflow:
            if occurred is None and good:  # continuação do histórico da linha anterior
                good[-1]["history"] = f"{good[-1]['history']} {history}".strip()
            continue
        if occurred is None:
            bad += 1
            continue
        balance = _money(cell(row, mapping.balance)) if mapping.balance is not None else None
        good.append(
            {
                "row": number,
                "date": occurred,
                "history": history,
                "inflow": inflow,
                "outflow": outflow,
                "balance": balance if cell(row, mapping.balance) not in (None, "") else None,
            }
        )
        if len(good) > MAX_ROWS:
            raise MultisourceError("Caixa do cliente: aba excede 100.000 linhas.")
    if not good:
        return f"aba {name}: nenhum movimento com data e valor"
    if bad > len(good):
        return f"aba {name}: {bad} linha(s) sem data ou valor válidos pelo formato reconhecido"
    lines = []
    for item in good:
        history = str(item["history"])
        lines.append(
            CashbookLine(
                name,
                int(item["row"]),  # type: ignore[call-overload]
                item["date"],  # type: ignore[arg-type]
                history,
                int(item["inflow"]),  # type: ignore[call-overload]
                int(item["outflow"]),  # type: ignore[call-overload]
                item["balance"],  # type: ignore[arg-type]
                extract_refs(history),
            )
        )
    warnings = (
        (f"Aba {name}: {bad} linha(s) ignorada(s) por data ou valor ilegível.",) if bad else ()
    )
    return CashbookSheet(name, opening, tuple(lines), warnings)


def workbook_rows(content: bytes) -> list[tuple[str, list[list[object]]]]:
    """Abas de uma planilha `.xlsx` ou `.xls`, com os valores das células."""
    if len(content) > MAX_SOURCE_BYTES:
        raise MultisourceError("Caixa do cliente: arquivo maior que 25 MiB.")
    if content[:4] == b"\xd0\xcf\x11\xe0":
        import xlrd

        try:
            book = xlrd.open_workbook(file_contents=content, on_demand=True)
        except Exception as exc:  # xlrd levanta vários tipos para arquivo inválido
            raise MultisourceError("Caixa do cliente: planilha .xls ilegível.") from exc
        result = []
        try:
            for index in range(book.nsheets):
                sheet = book.sheet_by_index(index)
                rows = []
                for r in range(min(sheet.nrows, MAX_ROWS + 50)):
                    row: list[object] = []
                    for c in sheet.row(r):
                        if c.ctype == xlrd.XL_CELL_DATE:
                            row.append(xlrd.xldate.xldate_as_datetime(c.value, book.datemode))
                        elif c.ctype in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK):
                            row.append(None)
                        else:
                            row.append(c.value)
                    rows.append(row)
                result.append((sheet.name, rows))
        finally:
            book.release_resources()
        return result
    from openpyxl import load_workbook

    try:
        # data_only: usa o último valor calculado pelo Excel nas fórmulas de saldo.
        book = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    except Exception as exc:  # openpyxl levanta vários tipos para arquivo inválido
        raise MultisourceError(
            "Caixa do cliente: arquivo não é uma planilha .xlsx ou .xls legível."
        ) from exc
    try:
        return [
            (ws.title, [list(r) for r in ws.iter_rows(values_only=True)]) for ws in book.worksheets
        ]
    finally:
        book.close()


def read_client_cashbook(content: bytes, layout_reader: LayoutReader | None = None) -> Cashbook:
    """Formato fixo primeiro; as demais abas com movimento passam pelo `layout_reader` (D-467)."""
    sheets: list[CashbookSheet] = []
    notes: list[str] = []
    pending: list[tuple[str, list[list[object]]]] = []
    for name, rows in workbook_rows(content):
        parsed = parse_cashbook_sheet(name, rows)
        if parsed is not None:
            sheets.append(parsed)
        elif any(any(c not in (None, "") for c in row) for row in rows):
            pending.append((name, rows))
    stopped = ""
    for name, rows in pending:
        if layout_reader is None:
            notes.append(
                f"Caixa do cliente: aba {name} fora do formato DATA, HISTÓRICO, ENTRADA e SAÍDA, "
                "e a leitura com IA está desligada."
            )
            continue
        if stopped:
            notes.append(f"Caixa do cliente: aba {name} não lida ({stopped}).")
            continue
        try:
            mapping = layout_reader(name, rows)
        except Exception as exc:  # teto de gasto, provedor ou resposta fora do formato
            stopped = str(exc) or "IA indisponível"
            notes.append(f"Caixa do cliente: aba {name} não lida ({stopped}).")
            continue
        if mapping is None:
            continue  # a IA disse que a aba não é de movimentos (resumo, capa, cadastro)
        if isinstance(mapping, str):
            notes.append(f"Caixa do cliente: aba {name} não lida ({mapping}).")
            continue
        parsed_map = parse_mapped_sheet(name, rows, mapping)
        if isinstance(parsed_map, str):
            notes.append(f"Caixa do cliente: {parsed_map}; ficou de fora.")
            continue
        sheets.append(parsed_map)
        notes.append(
            f"Caixa do cliente: aba {name} lida pelo formato que a IA reconheceu "
            f"({len(parsed_map.lines)} movimento(s)); confira."
        )
    if not sheets:
        raise MultisourceError(
            "Caixa do cliente: nenhuma aba com movimentos lida."
            + (" " + " ".join(notes) if notes else "")
        )
    return Cashbook(tuple(sheets), tuple(notes))


def read_client_cashbook_xlsx(content: bytes) -> Cashbook:
    """Só o formato fixo (D-409), sem IA."""
    return read_client_cashbook(content)


def bank_match_count(sheet: CashbookSheet, bank_lines: Sequence[object], days: int = 3) -> int:
    """D-467: coincidências da aba com o extrato.

    Conta o movimento de valor e sentido iguais a um do extrato, até `days` dias, e depois, no
    mesmo dia, a soma de várias linhas de um lado igual a um movimento do outro (folha desdobrada no
    caixa, tarifas somadas no extrato). Cada movimento conta uma vez.
    """
    bank = [(line.occurred_on, int(line.amount_cents)) for line in bank_lines]  # type: ignore[attr-defined]
    cash = [(item.occurred_on, item.amount_cents) for item in sheet.lines]
    free_bank = list(range(len(bank)))
    free_cash: list[int] = []
    matched = 0
    for index, (when, amount) in enumerate(cash):
        options = [
            b for b in free_bank if bank[b][1] == amount and abs((bank[b][0] - when).days) <= days
        ]
        if options:
            free_bank.remove(min(options, key=lambda b: abs((bank[b][0] - when).days)))
            matched += 1
        else:
            free_cash.append(index)

    def grouped(
        singles: list[tuple[date, int]],
        free_singles: list[int],
        parts: list[tuple[date, int]],
        free_parts: list[int],
    ) -> int:
        found = 0
        for single in list(free_singles):
            when, amount = singles[single]
            same = [
                p for p in free_parts if parts[p][0] == when and (parts[p][1] > 0) == (amount > 0)
            ]
            if len(same) > 1 and sum(parts[p][1] for p in same) == amount:
                for p in same:
                    free_parts.remove(p)
                free_singles.remove(single)
                found += 1
        return found

    matched += grouped(bank, free_bank, cash, free_cash)
    matched += grouped(cash, free_cash, bank, free_bank)
    return matched


def split_accounts(
    cashbook: Cashbook, bank_lines: Sequence[object]
) -> tuple[CashbookSheet | None, list[CashbookSheet], list[str]]:
    """D-467 item 5: a aba que mais coincide com o extrato é a do banco; as outras, sem extrato."""
    scored = sorted(
        ((bank_match_count(sheet, bank_lines), sheet) for sheet in cashbook.sheets),
        key=lambda pair: -pair[0],
    )
    best_count, best = scored[0] if scored else (0, None)
    # Pelo menos 3 coincidências (todas, quando um dos lados tem menos de 3) e metade do menor lado.
    smaller = min(len(best.lines), len(bank_lines)) if best is not None else 0
    tied = len(scored) > 1 and scored[1][0] == best_count
    if best is None or best_count < min(3, smaller) or best_count * 2 < smaller or tied:
        names = ", ".join(sheet.name for sheet in cashbook.sheets)
        return (
            None,
            [],
            [
                f"Caixa do cliente ficou de fora: nenhuma aba ({names}) coincide com o "
                "extrato do mês."
            ],
        )
    others = [sheet for _count, sheet in scored[1:] if sheet.lines]
    note = (
        f"Caixa do cliente: aba {best.name} corresponde ao extrato ({best_count} coincidência(s))"
    )
    note += f"; sem extrato: {', '.join(s.name for s in others)}." if others else "."
    return best, others, [note]

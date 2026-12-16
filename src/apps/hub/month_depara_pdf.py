"""D-527: o DE-PARA do mês em PDF, com o mesmo conteúdo da página."""

from __future__ import annotations

import io
from html import escape
from typing import Any

from django.utils import timezone
from reportlab.lib import colors  # type: ignore[import-untyped]
from reportlab.lib.enums import TA_RIGHT  # type: ignore[import-untyped]
from reportlab.lib.pagesizes import A4, landscape  # type: ignore[import-untyped]
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet  # type: ignore[import-untyped]
from reportlab.lib.units import mm  # type: ignore[import-untyped]
from reportlab.platypus import (  # type: ignore[import-untyped]
    CondPageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

DARK, LINE, PALE, MUTED = (colors.HexColor(c) for c in ("#16352F", "#C7D3CF", "#F4F7F6", "#5E6E69"))
HEADERS = ("Histórico (DE)", "Sentido", "Débito (PARA)", "Crédito (PARA)", "Valor", "Situação")
WIDTHS = [width * mm for width in (74, 17, 63, 63, 24, 28)]


def _plural(count: int, one: str, many: str) -> str:
    return f"{count} {one if count == 1 else many}"


def _accounts(items: list[dict[str, str]]) -> str:
    return (
        "<br/>".join(
            f"<b>{escape(item['code'])}</b> {escape(item['name'])}"
            + (f" —\xa0R$\xa0{item['amount']}" if item["amount"] else "")
            for item in items
        )
        or "—"
    )


def depara_pdf(company_name: str, month_label: str, table: dict[str, Any]) -> bytes:
    base = getSampleStyleSheet()
    title = ParagraphStyle("title", parent=base["Title"], fontSize=15, leading=19, alignment=0)
    heading = ParagraphStyle(
        "heading", parent=base["Heading2"], fontSize=11, leading=14, textColor=DARK
    )
    text = ParagraphStyle("text", parent=base["Normal"], fontSize=8.5, leading=12)
    note = ParagraphStyle("note", parent=text, textColor=MUTED, spaceAfter=4)
    cell = ParagraphStyle("cell", parent=base["Normal"], fontSize=7.5, leading=9.5)
    head = ParagraphStyle("head", parent=cell, fontName="Helvetica-Bold", textColor=colors.white)
    amount = ParagraphStyle("amount", parent=cell, alignment=TA_RIGHT)
    name = f"DE-PARA de {month_label}"
    generated = timezone.localtime().strftime("%d/%m/%Y %H:%M")
    story: list[Any] = [
        Paragraph(escape(name), title),
        Paragraph(f"<b>{escape(company_name)}</b>", text),
        Paragraph(
            f"Movimentos: <b>{table['movements']}</b> · Com conta: <b>{table['defined']}</b> · "
            f"A aprovar: <b>{table['draft']}</b> · Sem conta: <b>{table['missing']}</b>",
            text,
        ),
    ]
    for section in table["sections"]:
        story += [
            Spacer(1, 5 * mm),
            # O título só desce junto se não couber com o começo da tabela.
            CondPageBreak(40 * mm),
            Paragraph(escape(section["account"].name), heading),
            Paragraph(
                _plural(section["movements"], "movimento", "movimentos")
                + " · "
                + _plural(section["contras"], "conta contábil", "contas contábeis"),
                note,
            ),
        ]
        rows: list[list[Any]] = [[Paragraph(label, head) for label in HEADERS]]
        for row in section["rows"]:
            many = f"<br/>{row['count']} movimentos" if row["count"] > 1 else ""
            rows.append(
                [
                    Paragraph(escape(row["description"]) + many, cell),
                    Paragraph(row["direction"], cell),
                    Paragraph(_accounts(row["debit"]), cell),
                    Paragraph(_accounts(row["credit"]), cell),
                    Paragraph(f"R$\xa0{row['total']}", amount),
                    Paragraph(row["label"], cell),
                ]
            )
        # splitInRow: um lançamento com dezenas de contas continua na página seguinte.
        grid = Table(rows, colWidths=WIDTHS, repeatRows=1, hAlign="LEFT", splitInRow=1)
        grid.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), DARK),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("GRID", (0, 0), (-1, -1), 0.25, LINE),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        story.append(grid)

    def footer(canvas: Any, document: Any) -> None:
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(MUTED)
        canvas.drawString(14 * mm, 8 * mm, f"CICA · gerado em {generated}")
        canvas.drawRightString(283 * mm, 8 * mm, f"Página {document.page}")
        canvas.restoreState()

    buffer = io.BytesIO()
    SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=12 * mm,
        bottomMargin=14 * mm,
        title=f"{name} - {company_name}",
        author="CICA",
    ).build(story, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()

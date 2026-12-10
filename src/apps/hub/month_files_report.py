"""D-479 (R-16): relatório do processamento do passo 3, montado só com o resumo guardado.

Os arquivos do mês não ficam guardados (D-462); o relatório mostra o que a CICA leu, o que
lançou ou vai lançar, o que já estava no Domínio e o que ficou para a contadora, com o motivo.
Nada é alterado.
"""

from __future__ import annotations

import csv
import io
from typing import Any

from django.utils import timezone

from apps.hub.models import MonthSourcesSummary, ReconciliationSourceFile

PARTS = (
    ("receivable", "Recebimentos baixados"),
    ("payable", "Pagamentos baixados"),
    ("interest", "Juros/multa a classificar"),
    ("investment", "Aplicações e resgates"),
    ("transfer", "Transferências entre contas"),
    ("credit", "Empréstimo e cartão"),
    ("nature", "Natureza pelo caixa"),
)
EXPLAINED = {"automatic", "identified"}
FORMULA_START = ("=", "+", "-", "@", "\t", "\r")


def _text(value: Any) -> str:
    """Texto vindo do banco ou dos arquivos nunca vira fórmula na planilha."""
    text = str(value or "")
    return "'" + text if text.startswith(FORMULA_START) else text


def report_context(
    source: ReconciliationSourceFile,
    summary: MonthSourcesSummary,
    missing: dict[str, Any] | None,
    *,
    data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """`missing` é a lista preparada para a tela (`_missing_view`), com datas e nomes de conta;
    `data`, o resumo com as regras DE-PARA ativas aplicadas (D-480)."""
    from apps.hub.month_missing import posted_state

    data = data if data is not None else (summary.summary or {})
    stored = data.get("missing") or {}
    user = summary.created_by
    movements = list(data.get("movements") or [])
    return {
        "month_report_source": source,
        "month_report_summary": summary,
        "month_report_period": data.get("period") or f"{summary.month:%m/%Y}",
        "month_report_read_at": timezone.localtime(summary.updated_at),
        "month_report_read_by": user.display_name if user is not None else "",
        "month_report_files": list(summary.files or []),
        "month_report_total": int(data.get("total") or 0),
        "month_report_statuses": list(data.get("statuses") or []),
        "month_report_parts": [
            {"label": label, "count": int((data.get("parts") or {}).get(key) or 0)}
            for key, label in PARTS
        ],
        "month_report_documents": data.get("documents") or None,
        "month_report_positions": list(data.get("positions") or []),
        "month_report_missing": missing,
        "month_report_posted": posted_state(stored),
        "month_report_flagged": list(data.get("flagged") or []),
        "month_report_explained": [row for row in movements if row.get("filter") in EXPLAINED],
        "month_report_rules": [row for row in movements if row.get("filter") == "rule"],
        "month_report_warnings": list(data.get("warnings") or []),
        "month_report_generated": timezone.localtime(),
    }


def _part(part: dict[str, Any]) -> str:
    text = f"{part.get('kind', '')}: {part.get('label', '')} · R$ {part.get('amount', '')}"
    return f"{text} ({part['source']})" if part.get("source") else text


def render_csv(context: dict[str, Any]) -> bytes:
    """Uma linha por item, para filtrar numa planilha."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(
        ["Seção", "Data", "Histórico", "Valor (R$)", "Situação", "Motivo ou explicação"]
    )
    missing = context["month_report_missing"] or {}
    for entry in missing.get("entries") or []:
        for line in entry["lines"]:
            writer.writerow(
                [
                    "Falta no Domínio",
                    f"{entry['date']:%d/%m/%Y}",
                    _text(entry["history"]),
                    line["amount"],
                    "No arquivo do Domínio" if context["month_report_posted"] else "A lançar",
                    _text(f"Débito {line['debit']}; crédito {line['credit']}"),
                ]
            )
    for row in missing.get("left_out") or []:
        writer.writerow(
            [
                "Fica para a contadora",
                f"{row['date']:%d/%m/%Y}",
                _text(row["history"]),
                row["amount"],
                "Para a contadora",
                _text(row["reason"]),
            ]
        )
    for row in context["month_report_flagged"]:
        writer.writerow(
            [
                "Para você decidir",
                row.get("date_label", ""),
                _text(row.get("description", "")),
                row.get("amount", ""),
                "Sinalizado",
                _text(" | ".join(row.get("reasons") or [])),
            ]
        )
    for row in context["month_report_explained"]:
        writer.writerow(
            [
                "Explicado pelos arquivos",
                row.get("date_label", ""),
                _text(row.get("description", "")),
                row.get("amount", ""),
                _text(row.get("status", "")),
                _text(" | ".join(_part(part) for part in row.get("parts") or [])),
            ]
        )
    for row in context["month_report_rules"]:  # D-480
        writer.writerow(
            [
                "Pela regra DE-PARA",
                row.get("date_label", ""),
                _text(row.get("description", "")),
                row.get("amount", ""),
                _text(row.get("status", "")),
                _text(" | ".join(_part(part) for part in row.get("parts") or [])),
            ]
        )
    for warning in context["month_report_warnings"]:
        writer.writerow(["Aviso das fontes", "", _text(warning), "", "", ""])
    return ("﻿" + buffer.getvalue()).encode("utf-8")

"""D-455: the reconciliation screens in the client's words. Display only; nothing stored changes."""

from __future__ import annotations

import re
from typing import Any

from django import template

register = template.Library()

MONTHS = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)
STATEMENT_FILE = re.compile(r"^dominio-extrato-\d+-\d+-(\d{4})-(\d{2})(?:-(\d+))?\.ofx$")
STATEMENT_ITEM = re.compile(r"^dominio:\d+:(\d+)(?::lancado)?$")
DECISION_CODE = re.compile(r"\s*\(D-\d+\)")
AUTOMATIC_AUTHOR = "CICA (automático)"


@register.filter
def nome_extrato(filename: Any) -> str:
    """`dominio-extrato-431-6-2026-10.ofx` → `Movimentos lidos do Domínio · outubro/2026`.

    D-494: não é o extrato do banco; o nome não pode confundir com ele."""
    text = str(filename or "")
    match = STATEMENT_FILE.match(text)
    if match is None or not 1 <= int(match[2]) <= 12:
        return text
    label = f"Movimentos lidos do Domínio · {MONTHS[int(match[2]) - 1]}/{match[1]}"
    return f"{label} · parte {match[3]}" if match[3] else label


@register.filter
def item_extrato(fitid: Any) -> str:
    """`dominio:64:134` → `Movimentos lidos do Domínio · item 134`; any other id stays as it was."""
    text = str(fitid or "")
    match = STATEMENT_ITEM.match(text)
    return f"Movimentos lidos do Domínio · item {match[1]}" if match else f"OFX {text}"


@register.filter
def sem_codigo_decisao(note: Any) -> str:
    """Drop the internal decision code from a stored note: `(D-451)`."""
    return DECISION_CODE.sub("", str(note or "")).strip()


@register.filter
def autor_decisao(decision: Any) -> str:
    """Automatic confirmations show the system as author, not who asked for the Razão."""
    evidence = getattr(decision, "evidence", None) or {}
    if isinstance(evidence, dict) and evidence.get("automatic"):
        return AUTOMATIC_AUTHOR
    actor = getattr(decision, "actor", None)
    return str(actor.display_name) if actor is not None else "Autor não registrado"

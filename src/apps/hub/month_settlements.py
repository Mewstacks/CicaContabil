"""D-476: baixas do mês lidas do Domínio provam a baixa de título emitido no mês (D-439).

A posição de títulos só tem títulos em aberto (Q-59) e o Razão do agente só os lotes do banco;
a leitura das baixas do mês (`contracts/settlements/`) traz, por nota, o número e as parcelas
baixadas. Esta regra só tira da lista do passo 3 o que o Domínio já baixou; nunca lança nada.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from apps.hub.multisource.common import abbreviation_match, names_match

SIDES = {"receivable": "receivable_settlements", "payable": "payable_settlements"}
SETTLING_TYPES = {1, 5}  # 1 = valor pago (D-394); 5 = quita o principal (D-433)

PROVEN = "proven"
ABSENT = "absent"
AMBIGUOUS = "ambiguous"

NOT_SETTLED = "título emitido no mês: nas baixas do Domínio deste mês falta a baixa desta NF"
UNDECIDED = (
    "título emitido no mês: nas baixas do Domínio a NF com este número é de outra parte ou se "
    "repete; confira"
)
NOT_READ = (
    "título emitido no mês: a posição do Domínio não mostra se já foi baixado; busque a posição "
    "de títulos do Domínio para a CICA ler as baixas do mês"
)


def document_number(value: str) -> str:
    """Só os dígitos do número do documento, sem zeros à esquerda ("NF 030129/2" → "30129")."""
    head = re.sub(r"^\s*(NF|CT-e|Doc\.)\s*", "", value or "", flags=re.IGNORECASE)
    digits = re.sub(r"\D", "", head.split("/", 1)[0])
    return digits.lstrip("0")


@dataclass
class SettledNote:
    party: str
    installments: set[int] = field(default_factory=set)


@dataclass
class SettledIndex:
    notes: dict[tuple[str, str], dict[int, SettledNote]] = field(default_factory=dict)

    def check(self, kind: str, document: str, party: str, needed: int = 1) -> str:
        """PROVEN: uma nota do lado com este número, da mesma parte, baixada em parcelas
        suficientes. AMBIGUOUS: o número aparece, mas não dá para dizer qual nota é a citada."""
        number = document_number(document)
        found = list(self.notes.get((kind, number), {}).values()) if number else []
        if not found:
            return ABSENT
        if party:
            found = [
                note
                for note in found
                if not note.party
                or names_match(party, note.party)
                or abbreviation_match(party, note.party)
            ]
        if len(found) != 1:
            return AMBIGUOUS
        return PROVEN if len(found[0].installments) >= max(needed, 1) else ABSENT


def settled_index(snapshot: dict[str, Any]) -> SettledIndex:
    index = SettledIndex()
    for kind, query in SIDES.items():
        for row in snapshot["queries"][query]:
            if row["payment_type"] not in SETTLING_TYPES:
                continue
            number = document_number(str(row["number"] or ""))
            if not number:
                continue
            notes = index.notes.setdefault((kind, number), {})
            note = notes.setdefault(row["note_id"], SettledNote(str(row["party_name"] or "")))
            note.installments.add(row["installment"])
    return index


def month_index(company: Any, month: date) -> SettledIndex | None:
    """Baixas do mês já recebidas do Domínio; None quando não há leitura válida."""
    from apps.hub.dominio_source_requests import (
        SourceRequestError,
        load_snapshot,
        month_settlements,
    )

    job = month_settlements(company, month)
    if job is None or job.state != "captured":
        return None
    try:
        return settled_index(load_snapshot(job))
    except SourceRequestError:
        return None


def needed_by_document(items: list[Any]) -> Counter[tuple[str, str]]:
    """Quantas baixas de título emitido no mês a CICA tem por (lado, número)."""
    return Counter(
        (item.issued[0], document_number(item.issued[1])) for item in items if item.issued
    )


__all__ = [
    "ABSENT",
    "AMBIGUOUS",
    "NOT_READ",
    "NOT_SETTLED",
    "PROVEN",
    "UNDECIDED",
    "SettledIndex",
    "document_number",
    "month_index",
    "needed_by_document",
    "settled_index",
]

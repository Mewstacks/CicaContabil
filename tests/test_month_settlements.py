"""D-476: baixas do mês lidas do Domínio provam a baixa de título emitido no mês (fictício)."""

from __future__ import annotations

from types import SimpleNamespace

from apps.hub.month_settlements import (
    ABSENT,
    AMBIGUOUS,
    PROVEN,
    document_number,
    needed_by_document,
    settled_index,
)


def _snapshot(*rows):
    queries = {"receivable_settlements": [], "payable_settlements": []}
    for side, note, installment, kind, number, party in rows:
        queries[f"{side}_settlements"].append(
            {
                "note_id": note,
                "installment": installment,
                "payment_type": kind,
                "number": number,
                "party_name": party,
            }
        )
    return {"queries": queries}


def test_document_number_keeps_only_the_digits():
    assert document_number("NF 30129") == "30129"
    assert document_number("NF 030129/2") == "30129"
    assert document_number("CT-e 1.234") == "1234"
    assert document_number("000") == "" and document_number("") == ""


def test_settled_note_of_the_same_side_and_party_is_proof():
    index = settled_index(
        _snapshot(
            ("receivable", 1, 1, 1, "30129", "PIAZZA FABRICA DE CALC E ART COURO LTDA"),
            ("receivable", 2, 1, 2, "30200", "CLIENTE JUROS"),  # só juros: não quita
            ("payable", 3, 1, 5, "0070862", "FORNECEDOR NOVO INDUSTRIA"),  # tipo 5 (D-433)
        )
    )
    assert index.check("receivable", "NF 30129", "PIAZZA FABRICA CALC E ART COURO") == PROVEN
    assert index.check("payable", "NF 30129", "PIAZZA FABRICA") == ABSENT  # outro lado
    assert index.check("receivable", "NF 30200", "CLIENTE JUROS") == ABSENT
    assert index.check("payable", "NF 70862", "FORNECEDOR NOVO INDU") == PROVEN
    assert index.check("receivable", "NF 30129", "OUTRA EMPRESA") == AMBIGUOUS
    # Duas baixas da CICA da mesma NF no mês exigem duas parcelas baixadas no Domínio.
    assert index.check("receivable", "NF 30129", "PIAZZA FABRICA", needed=2) == ABSENT


def test_same_number_for_two_parties_needs_the_name():
    index = settled_index(
        _snapshot(
            ("payable", 1, 1, 1, "1414", "BELLA ACESSORIOS LTDA"),
            ("payable", 2, 1, 1, "1414", "STAND ACESSORIOS LTDA"),
        )
    )
    assert index.check("payable", "NF 1414", "BELLA ACESS") == PROVEN
    assert index.check("payable", "NF 1414", "") == AMBIGUOUS
    assert index.check("payable", "NF 1414", "ACESSORIOS") == AMBIGUOUS


def test_needed_counts_only_settlements_of_titles_issued_in_the_month():
    items = [
        SimpleNamespace(issued=("receivable", "NF 9", "CLIENTE")),
        SimpleNamespace(issued=("receivable", "NF 09/2", "CLIENTE")),
        SimpleNamespace(issued=()),
    ]
    assert needed_by_document(items) == {("receivable", "9"): 2}

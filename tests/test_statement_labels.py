"""D-455: reconciliation screens in the client's words. Display only."""

from __future__ import annotations

from types import SimpleNamespace

from apps.hub.templatetags.statement_labels import (
    AUTOMATIC_AUTHOR,
    autor_decisao,
    item_extrato,
    nome_extrato,
    sem_codigo_decisao,
)


def test_statement_file_and_item_names():
    assert (
        nome_extrato("dominio-extrato-431-6-2026-10.ofx")
        == "Movimentos lidos do Domínio · outubro/2026"
    )
    assert nome_extrato("dominio-extrato-212-8-2026-03-2.ofx") == (
        "Movimentos lidos do Domínio · março/2026 · parte 2"
    )
    assert nome_extrato("OFX SICREDI (1).ofx") == "OFX SICREDI (1).ofx"
    assert nome_extrato("dominio-extrato-1-2-2026-13.ofx") == "dominio-extrato-1-2-2026-13.ofx"
    assert nome_extrato(None) == ""
    assert item_extrato("dominio:64:134") == "Movimentos lidos do Domínio · item 134"
    assert item_extrato("dominio:64:7:lancado") == "Movimentos lidos do Domínio · item 7"
    assert item_extrato("20261015001") == "OFX 20261015001"


def test_decision_code_and_author():
    note = "Confirmação automática (D-451): grupo do mesmo dia — soma ao centavo."
    assert (
        sem_codigo_decisao(note) == "Confirmação automática: grupo do mesmo dia — soma ao centavo."
    )
    assert sem_codigo_decisao("Sem código") == "Sem código"
    person = SimpleNamespace(display_name="Pessoa Sintética")
    assert autor_decisao(SimpleNamespace(evidence={"automatic": True}, actor=person)) == (
        AUTOMATIC_AUTHOR
    )
    assert autor_decisao(SimpleNamespace(evidence={"note": "x"}, actor=person)) == (
        "Pessoa Sintética"
    )
    assert autor_decisao(SimpleNamespace(evidence=None, actor=None)) == "Autor não registrado"

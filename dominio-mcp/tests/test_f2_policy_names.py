"""D-443: nome de pessoa e dado bancario reconhecidos tambem pelo nome da coluna (MCP-7)."""

from __future__ import annotations

import pytest

from dominio_mcp.policy import PolicyClass
from test_policy import col, one


@pytest.mark.parametrize(
    "name",
    [
        "nome_cli",
        "nome_for",
        "razao_cli",
        "razao_for",
        "nome_soc",
        "nome_socio",
        "nome_do_cliente",
        "nome_fornecedor",
        "nome_func",
        "nome_dep",
        "nome_resp_legal",
        "nome_contador",
        "nome_titular",
        "nome_mae",
        "nome_pai",
        "nome_conjuge",
        "nome_tom",
        "nome_tomador",
        "nome_prestador",
        "nome_dest",
        "nome_rem",
        "nome_motorista",
        "NOME_CLI",
        "nome_cli2",
    ],
)
def test_counterpart_names_are_personal_without_a_comment(name: str) -> None:
    policy = one(col(name, "varchar", 100))
    assert (policy.klass, policy.category) == (PolicyClass.PESSOAL, "nome"), policy


@pytest.mark.parametrize(
    "name",
    [
        "razao_emp",
        "nome_emp",
        "nome_cta",
        "nome_acu",
        "nome_contrato",
        "nome_destino",
        "nome_cidade",
    ],
)
def test_portfolio_company_account_and_other_names_are_not_personal(name: str) -> None:
    policy = one(col(name, "varchar", 60))
    assert policy.category != "nome", policy


@pytest.mark.parametrize(
    "name", ["agencia", "agencia_ban", "conta_corrente", "conta_bancaria", "chave_pix", "pix"]
)
def test_bank_data_by_column_name(name: str) -> None:
    policy = one(col(name, "varchar", 20))
    assert (policy.klass, policy.category) == (PolicyClass.PESSOAL, "bancario"), policy


@pytest.mark.parametrize("name", ["agenciamento", "pixel", "contas_correntes_total"])
def test_bank_pattern_needs_a_whole_word(name: str) -> None:
    assert one(col(name, "varchar", 20)).category != "bancario"


def test_accepting_never_unlocks_a_name_found_by_the_column_name() -> None:
    policy = one(col("nome_cli", "varchar", 100), accepted=True)
    assert policy.klass is PolicyClass.PESSOAL


def test_client_name_is_refused_end_to_end_in_a_structured_query(tmp_path) -> None:  # type: ignore[no-untyped-def]
    """Antes da D-443, `nome_cli` sem comentario era aceito como normal e saia sem mascara."""
    from test_server_contract import body, call, make_deps, run

    deps, _ = make_deps(tmp_path)
    consulta = {"consulta": {"tabela": "efclientes", "colunas": ["nome_cli"], "limite": 5}}
    result = run(lambda: call(deps, "consulta_estruturada", consulta))
    err = body(result)["erro"]
    assert result.is_error and err["codigo"] == "coluna_bloqueada"
    assert err["detalhes"]["motivo"] == "pessoal_nao_liberado:nome"

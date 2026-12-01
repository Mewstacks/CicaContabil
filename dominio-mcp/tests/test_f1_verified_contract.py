"""D-442: contrato das rotinas L1 entre o SQL escrito por nos e o que o YAML declara.

`tool_status` confere so as `dependencias` declaradas contra o pack. Se o SQL usar uma tabela ou
coluna que o YAML nao declara, ou se uma saida vier de uma coluna mais restrita do que a classe
declarada na saida, a mascara e a checagem ficam furadas sem nenhum erro. Este teste fecha isso:

1. as tabelas `bethadba.<t>` do SQL sao exatamente as declaradas;
2. todo identificador do SQL e palavra reservada, apelido, tabela ou coluna declarada;
3. uma saida que vem direto de `apelido.coluna AS saida` tem classe pelo menos tao restrita quanto
   a declarada para a coluna de origem.
"""

from __future__ import annotations

import re

import pytest

from dominio_mcp.verified import _RANK, Tool, load_shipped_tools, parse_tool

SQL_WORDS = frozenset(
    [
        "select",
        "top",
        "from",
        "left",
        "right",
        "outer",
        "inner",
        "cross",
        "join",
        "on",
        "where",
        "and",
        "or",
        "not",
        "null",
        "is",
        "as",
        "order",
        "by",
        "group",
        "having",
        "distinct",
        "case",
        "when",
        "then",
        "else",
        "end",
        "in",
        "between",
        "like",
        "exists",
        "union",
        "all",
        "asc",
        "desc",
        "over",
        "partition",
        "row_number",
        "rows",
        "row",
        "unbounded",
        "preceding",
        "following",
        "current",
        "count",
        "sum",
        "min",
        "max",
        "avg",
        "coalesce",
        "isnull",
        "cast",
        "date",
        "datetime",
        "year",
        "month",
        "day",
        "dateformat",
        "datediff",
        "dateadd",
        "integer",
        "int",
        "numeric",
        "decimal",
        "varchar",
        "char",
        "substr",
        "substring",
        "upper",
        "lower",
        "trim",
        "length",
        "if",
        "true",
        "false",
        "any",
        "some",
        "nullif",
        "abs",
        "round",
        "convert",
        "list",
        "limit",
        "start",
        "at",
        "days",
        "months",
        "years",
        "bethadba",
        "with",
    ]
)
_TABLE = re.compile(r"bethadba\.(\w+)(?:\s+(?:as\s+)?(\w+))?", re.IGNORECASE)
_DERIVED_ALIAS = re.compile(r"\)\s+(?:as\s+)?(\w+)", re.IGNORECASE)
_AS_ALIAS = re.compile(r"\bas\s+(\w+)", re.IGNORECASE)
_IDENT = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\b")


def _strip(sql: str) -> str:
    text = re.sub(r"'[^']*'", "", sql)  # literais
    text = re.sub(r"\{\?\w+:", "", text)  # trechos condicionais
    text = re.sub(r"\?\w+", "", text)  # parametros
    return re.sub(r"\{\w+\}", "", text)  # {top}


def contract_problems(tool: Tool) -> list[str]:
    problems: list[str] = []
    for key, variant in tool.variants.items():
        label = tool.name if key is None else f"{tool.name}[{key}]"
        sql = _strip(variant.sql)
        declared = {
            t.lower(): {c.lower(): k for c, k in cols.items()}
            for t, cols in variant.dependencias.items()
        }
        found = {m.group(1).lower() for m in _TABLE.finditer(sql)}
        for table in sorted(found - set(declared)):
            problems.append(f"{label}: tabela {table} no SQL sem estar em dependencias")
        for table in sorted(set(declared) - found):
            problems.append(f"{label}: tabela {table} declarada e nao usada")
        aliases = {m.group(2).lower() for m in _TABLE.finditer(sql) if m.group(2)}
        aliases |= {a.lower() for a in _DERIVED_ALIAS.findall(sql)}
        aliases |= {a.lower() for a in _AS_ALIAS.findall(sql)}
        columns = set().union(*declared.values()) if declared else set()
        for ident in sorted({i.lower() for i in _IDENT.findall(sql)}):
            if ident in SQL_WORDS or ident in found or ident in aliases or ident in columns:
                continue
            problems.append(f"{label}: {ident} no SQL nao e coluna declarada")
        by_alias = {
            (m.group(2) or m.group(1)).lower(): m.group(1).lower() for m in _TABLE.finditer(sql)
        }
        for out in tool.saidas:
            direct = re.search(
                rf"\b(\w+)\.(\w+)\s+AS\s+{re.escape(out.nome)}\b", sql, re.IGNORECASE
            )
            if direct is None or direct.group(1).lower() not in by_alias:
                continue  # agregado ou coluna de subconsulta: a checagem 2 ja cobre a origem
            table = by_alias[direct.group(1).lower()]
            source = declared.get(table, {}).get(direct.group(2).lower())
            if source is not None and _RANK[out.classe] < _RANK[source]:
                problems.append(
                    f"{label}: saida {out.nome} declarada {out.classe.value}, mas vem de "
                    f"{table}.{direct.group(2)} ({source.value})"
                )
    return problems


@pytest.mark.parametrize("name", sorted(load_shipped_tools()))
def test_every_shipped_routine_honours_its_declaration(name: str) -> None:
    assert contract_problems(load_shipped_tools()[name]) == []


BROKEN = """
version: 1
name: quebrada
titulo: Quebrada
descricao: teste
aviso: teste
parametros:
  - {nome: limite, tipo: int, padrao: 5, minimo: 1, maximo: 10, descricao: "linhas"}
dependencias:
  geempre: {codi_emp: normal, cgce_emp: documento}
  efsaidas: {codi_emp: normal}
sql: >-
  SELECT TOP {top} g.codi_emp AS codi_emp, g.cgce_emp AS cnpj, g.ende_emp AS endereco
  FROM bethadba.geempre g
  ORDER BY g.codi_emp
saidas:
  - {nome: codi_emp, tipo: int, classe: normal}
  - {nome: cnpj, tipo: text, classe: normal}
  - {nome: endereco, tipo: text, classe: normal}
"""


def test_the_contract_catches_undeclared_columns_and_weakened_outputs() -> None:
    problems = contract_problems(parse_tool(BROKEN))
    assert any("ende_emp no SQL nao e coluna declarada" in p for p in problems), problems
    assert any("saida cnpj declarada normal" in p for p in problems), problems
    assert any("efsaidas declarada e nao usada" in p for p in problems), problems

"""Aceite do catalogo por tabela, com lista revisada pelo dono (D-444, responde Q-70).

O aceite em massa (`--aceitar`) liberava de uma vez dezenas de milhares de colunas que nenhuma regra
classificou. Agora:

1. `build-pack --propor` constroi o pack como sempre e grava `aceite.yaml` na pasta de dados (ou
   `aceite-proposta.yaml`, se o dono ja tem um) com cada tabela que tem coluna sem regra, o
   modulo e uma sugestao: fiscal, contabil, cadastros gerais, lucro real e patrimonio aceitos;
   folha, ponto, honorarios, usuarios, auditoria e o resto fora;
2. o dono edita `aceitar: sim|nao` e roda `build-pack --aplicar-aceite`: so as colunas sem regra das
   tabelas marcadas passam a `normal`.

Coluna sensivel nunca e liberada por aceite (a politica classifica antes). O aceite continua gravado
no pack por coluna: coluna nova numa tabela ja aceita fica bloqueada ate o proximo
`--aplicar-aceite`.
O arquivo e do dono: nunca sai do computador.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

ACCEPTANCE_FILE = "aceite.yaml"
PROPOSAL_FILE = "aceite-proposta.yaml"
SUGGESTED_MODULES = frozenset({"ef", "ct", "ge", "lr", "la", "pm", "pa"})
_TRUE = frozenset({True, "sim", "s", "yes", "true"})
_FALSE = frozenset({False, "nao", "não", "n", "no", "false"})


class AcceptanceError(Exception):
    """`aceite.yaml` ausente ou malformado (o dono precisa corrigir antes de aplicar)."""


@dataclass(frozen=True, slots=True)
class TableProposal:
    table: str
    module: str
    module_name: str
    unclassified: int
    accepted: int
    suggest: bool


def module_of(table: str) -> str:
    return table[:2].lower()


def propose(
    unclassified: Iterable[tuple[str, str]],
    accepted: Iterable[tuple[str, str]],
    module_names: Mapping[str, str],
) -> list[TableProposal]:
    """Uma linha por tabela com coluna sem regra, na ordem modulo e nome."""
    pending: dict[str, int] = {}
    for table, _ in unclassified:
        pending[table] = pending.get(table, 0) + 1
    done: dict[str, int] = {}
    for table, _ in accepted:
        done[table] = done.get(table, 0) + 1
    tables = sorted(set(pending) | set(done), key=lambda t: (module_of(t), t))
    return [
        TableProposal(
            table=t,
            module=module_of(t),
            module_name=module_names.get(module_of(t), "sem modulo conhecido"),
            unclassified=pending.get(t, 0),
            accepted=done.get(t, 0),
            suggest=t in done or module_of(t) in SUGGESTED_MODULES,
        )
        for t in tables
    ]


def render(proposals: list[TableProposal], *, pack_version: str, generated_at: str) -> str:
    lines = [
        "# Aceite do catalogo do Dominio por tabela (D-444).",
        "# Troque `aceitar` para sim ou nao e rode `dominio-mcp build-pack --aplicar-aceite`.",
        "# Aceitar libera so as colunas que nenhuma regra classificou (as sensiveis ja ficaram",
        "# bloqueadas pela politica). Sugestao: fiscal, contabil, cadastros, lucro real,",
        "# patrimonio.",
        "# Folha, ponto, honorarios, usuarios e auditoria ficam fora: tem dado de pessoa.",
        "# Este arquivo e do escritorio: nao copie para fora deste computador.",
        f"# Gerado em {generated_at} sobre o pack {pack_version[:12]}.",
        "versao: 1",
        "tabelas:",
    ]
    current = None
    for p in proposals:
        if p.module != current:
            current = p.module
            lines.append(f"  # --- {p.module}: {p.module_name} ---")
        flag = "sim" if p.suggest else "nao"
        lines.append(
            f"  - {{tabela: {p.table}, aceitar: {flag}, sem_regra: {p.unclassified}, "
            f"ja_aceitas: {p.accepted}}}"
        )
    return "\n".join(lines) + "\n"


def write_proposal(home: Path, text: str) -> Path:
    """Grava em `aceite.yaml`; se o dono ja tem um, em `aceite-proposta.yaml` (nao sobrescreve)."""
    home.mkdir(parents=True, exist_ok=True)
    target = home / ACCEPTANCE_FILE
    if target.exists():
        target = home / PROPOSAL_FILE
    tmp = target.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(target)
    return target


def load_accepted_tables(home: Path) -> frozenset[str]:
    """As tabelas com `aceitar: sim` em `aceite.yaml`."""
    path = home / ACCEPTANCE_FILE
    try:
        data: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise AcceptanceError(
            f"nao ha {ACCEPTANCE_FILE} em {home}: rode `dominio-mcp build-pack --propor` antes"
        ) from None
    except (OSError, yaml.YAMLError) as exc:
        raise AcceptanceError(f"{ACCEPTANCE_FILE} ilegivel ({type(exc).__name__})") from None
    if not isinstance(data, dict) or data.get("versao") != 1:
        raise AcceptanceError(f"{ACCEPTANCE_FILE}: esperado `versao: 1`")
    rows = data.get("tabelas")
    if not isinstance(rows, list):
        raise AcceptanceError(f"{ACCEPTANCE_FILE}: esperado uma lista em `tabelas`")
    accepted: set[str] = set()
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict) or not isinstance(row.get("tabela"), str):
            raise AcceptanceError(f"{ACCEPTANCE_FILE}: item {index} sem `tabela`")
        flag = row.get("aceitar")
        value = flag.strip().lower() if isinstance(flag, str) else flag
        if value in _TRUE:
            accepted.add(row["tabela"].strip().lower())
        elif value not in _FALSE:
            raise AcceptanceError(
                f"{ACCEPTANCE_FILE}: item {index} ({row['tabela']}) com `aceitar` que nao e sim/nao"
            )
    return frozenset(accepted)

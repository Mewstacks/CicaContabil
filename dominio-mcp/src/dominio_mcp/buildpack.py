"""Comando de construcao do pack: `python -m dominio_mcp.buildpack [--propor|--aplicar-aceite]`.

Le o catalogo vivo numa unica admissao (uma conta no orcamento de frequencia), confere a
legibilidade de cada objeto, classifica as colunas pela politica e publica o pack por troca
atomica. A saida so tem numeros: nunca comentario, nome de coluna bloqueada nem valor de linha.

Aceite por tabela, com lista revisada pelo dono (D-443, `acceptance.py`): `--propor` grava
`aceite.yaml` com a sugestao por modulo; `--aplicar-aceite` libera como `normal` so as colunas sem
regra das tabelas marcadas. Sem aceite, coluna nova (ou o catalogo inteiro, na primeira construcao)
fica bloqueada como `nao_classificada`. Coluna sensivel (segredo, documento, pessoal, texto livre)
nunca e liberada por aceite. O aceite em massa (`--aceitar`) deixou de existir.
"""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

from dominio_mcp.acceptance import (
    AcceptanceError,
    load_accepted_tables,
    propose,
    render,
    write_proposal,
)
from dominio_mcp.budget import Busy, Quarantined, RateLimited
from dominio_mcp.catalog import (
    DEFAULT_OWNER,
    CatalogError,
    Runner,
    build_catalog,
    extract_raw,
)
from dominio_mcp.config import ConfigError, Settings, load_settings
from dominio_mcp.freshness import PackStale, read_probe, record_build
from dominio_mcp.odbc import (
    DbError,
    ExecutionUncertain,
    OdbcUnavailable,
    RawResult,
    build_session,
)
from dominio_mcp.overlay import Overlay, OverlayError, approved_views, load_overlay
from dominio_mcp.pack import (
    PackError,
    PackStore,
    build_pack,
    classify_for_pack,
    pack_store_for,
)
from dominio_mcp.policy import Policy, PolicyError, load_policy
from dominio_mcp.readable import ReadableProbeError, probe_readable
from dominio_mcp.watchdog import QueryTimeout

SERVER_INFO_SQL = "SELECT PROPERTY('ProductVersion'), DB_PROPERTY('Name')"


class BuildSlot(Protocol):
    def execute(
        self, sql: str, params: tuple[Any, ...] = (), *, max_rows: int, timeout: float | None = None
    ) -> RawResult: ...


class BuildSession(Protocol):
    def slot(self) -> AbstractContextManager[BuildSlot]: ...

    def execute_batch(
        self, statements: Sequence[str], *, timeout_each: float = 10.0
    ) -> list[RawResult | DbError | QueryTimeout]: ...


@dataclass(frozen=True, slots=True)
class BuildReport:
    version: str
    path: str
    size_bytes: int
    server: str
    tables: int
    columns: int
    foreign_keys: int
    classes: dict[str, int]
    unclassified: int
    unreadable: int
    accepted_total: int
    accepted_added: int
    seconds: dict[str, float]
    accepted_tables: int = 0
    proposal: str = ""

    def render(self) -> str:
        classes = ", ".join(f"{k} {v}" for k, v in sorted(self.classes.items()))
        lines = [
            f"pack {self.version[:12]} publicado ({self.size_bytes / 1_048_576:.1f} MB)",
            f"versao: {self.version}",
            f"servidor: {self.server or 'desconhecido'}",
            f"tabelas: {self.tables} | colunas: {self.columns} | chaves estrangeiras: "
            f"{self.foreign_keys}",
            f"colunas por classe: {classes}",
            f"colunas aceitas: {self.accepted_total} (novas neste pack: {self.accepted_added})",
            f"objetos ilegiveis para este usuario: {self.unreadable}",
        ]
        if self.accepted_tables:
            lines.append(
                f"aceite aplicado: {self.accepted_tables} tabela(s) marcadas em aceite.yaml"
            )
        if self.proposal:
            lines.append(
                f"proposta de aceite gravada em {self.proposal}: revise e rode "
                "`dominio-mcp build-pack --aplicar-aceite`"
            )
        if self.unclassified:
            lines.append(
                f"{self.unclassified} colunas sem classificacao ficaram BLOQUEADAS; para aceitar "
                "por tabela rode `--propor` e depois `--aplicar-aceite`"
            )
        s = self.seconds
        lines.append(
            f"tempo: leitura {s['extract']:.1f} s, legibilidade {s['probe']:.1f} s, "
            f"geracao {s['build']:.1f} s, total {s['total']:.1f} s"
        )
        return "\n".join(lines)


def _module_names(overlay: Overlay) -> dict[str, str]:
    modules = overlay.data("modules.yaml").get("modules") or {}
    return {
        str(code): str(info.get("nome", code)) if isinstance(info, dict) else str(code)
        for code, info in modules.items()
    }


def _server_info(execute: Runner) -> str:
    try:
        row = execute(SERVER_INFO_SQL, (), max_rows=2, timeout=10.0).rows
    except DbError:
        return ""
    if len(row) == 1 and len(row[0]) == 2:
        return f"{row[0][0]} / {row[0][1]}"
    return ""


def run_build(
    settings: Settings,
    session: BuildSession,
    *,
    accept_tables: frozenset[str] | None = None,
    propose_to: Path | None = None,
    policy: Policy | None = None,
    overlay: Overlay | None = None,
    store: PackStore | None = None,
) -> BuildReport:
    started = time.perf_counter()
    policy = policy or load_policy()
    overlay = overlay or load_overlay()
    store = store or pack_store_for(settings)
    approved = approved_views(overlay)

    previous: frozenset[tuple[str, str]] = frozenset()
    try:
        old = store.open_current()
    except PackError:
        old = None  # pack de outro formato: reconstroi do zero, sem herdar aceite
    if old is not None:
        previous = old.accepted()
        old.close()

    with session.slot() as slot:
        raw = extract_raw(slot.execute)
        baseline = read_probe(slot.execute)  # base da sonda de frescor, lida junto do catalogo
        server = _server_info(slot.execute)
    t_extract = time.perf_counter()
    catalog = build_catalog(raw, owner=DEFAULT_OWNER)

    readable = probe_readable(session.execute_batch, catalog)
    t_probe = time.perf_counter()

    existing = {(k, c.name.lower()) for k, t in catalog.tables.items() for c in t.columns}
    accepted = {key for key in previous if key in existing}
    classes = classify_for_pack(catalog, policy, accepted, approved)
    unclassified_keys = {k for k, cp in classes.items() if cp.rule == "sem_regra"}
    added = 0
    if accept_tables is not None:
        chosen = {key for key in unclassified_keys if key[0] in accept_tables}
        added = len(chosen - accepted)
        accepted |= chosen
        classes = classify_for_pack(catalog, policy, accepted, approved)

    built = store.new_build_path()
    meta = build_pack(
        built,
        catalog=catalog,
        policy=policy,
        overlay=overlay,
        accepted=frozenset(accepted),
        approved_views=approved,
        readable=readable,
        dsn=settings.dsn,
        server_info=server,
    )
    size = built.stat().st_size
    final = store.publish(built, meta)
    record_build(store, meta.version, baseline, time.time())  # o pack nasce verificado (D-442)
    proposal = ""
    if propose_to is not None:
        rows = propose(
            (k for k, cp in classes.items() if cp.rule == "sem_regra"),
            accepted,
            _module_names(overlay),
        )
        generated = datetime.now(UTC).isoformat(timespec="seconds")
        proposal = str(
            write_proposal(
                propose_to, render(rows, pack_version=meta.version, generated_at=generated)
            )
        )
    done = time.perf_counter()

    class_counts: dict[str, int] = {}
    for cp in classes.values():
        class_counts[cp.klass.value] = class_counts.get(cp.klass.value, 0) + 1
    return BuildReport(
        version=meta.version,
        path=str(final),
        size_bytes=size,
        server=server,
        tables=meta.counts["tables"],
        columns=meta.counts["columns"],
        foreign_keys=meta.counts["foreign_keys"],
        classes=class_counts,
        unclassified=sum(1 for cp in classes.values() if cp.rule == "sem_regra"),
        unreadable=len(readable.unreadable),
        accepted_total=len(accepted),
        accepted_added=added,
        accepted_tables=len(accept_tables or ()),
        proposal=proposal,
        seconds={
            "extract": t_extract - started,
            "probe": t_probe - t_extract,
            "build": done - t_probe,
            "total": done - started,
        },
    )


_EXPECTED = (
    ConfigError,
    PolicyError,
    OverlayError,
    AcceptanceError,
    CatalogError,
    PackStale,
    ReadableProbeError,
    DbError,
    OdbcUnavailable,
    ExecutionUncertain,
    QueryTimeout,
    Busy,
    Quarantined,
    RateLimited,
    PackError,
)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dominio-mcp build-pack", description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--propor",
        action="store_true",
        help="grava aceite.yaml com a sugestao por tabela para o dono revisar",
    )
    mode.add_argument(
        "--aplicar-aceite",
        action="store_true",
        help="libera as colunas sem regra das tabelas marcadas em aceite.yaml",
    )
    mode.add_argument("--aceitar", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.aceitar:
        print(
            "erro: o aceite em massa deixou de existir (D-443). Rode `dominio-mcp build-pack "
            "--propor`, revise o aceite.yaml e rode `dominio-mcp build-pack --aplicar-aceite`.",
            file=sys.stderr,
        )
        return 2
    try:
        settings = load_settings()
        tables = load_accepted_tables(settings.home) if args.aplicar_aceite else None
        session = build_session(settings)
        try:
            report = run_build(
                settings,
                session,
                accept_tables=tables,
                propose_to=settings.home if args.propor else None,
            )
        finally:
            close = getattr(session, "close", None)
            if close is not None:
                close()
    except _EXPECTED as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    print(report.render())
    return 0


if __name__ == "__main__":
    sys.exit(main())

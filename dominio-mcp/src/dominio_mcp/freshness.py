"""Frescor do pack (D-318, T2.8; D-443): detectar que o banco mudou e travar L1 e L2.

Tres camadas, da mais barata para a mais completa:

1. **Politica e overlay**: o pack foi gerado com outro `policy.yaml` ou outro overlay do que o
   codigo em execucao tem? Desatualizado na hora, sem tocar no banco (mudar a politica precisa
   valer).
2. **Sonda barata** (uma vez por minuto por processo, ~30 ms, dentro da chamada do usuario):
   contagens de `SYS.SYSTAB`, `SYSTABCOL`, `SYSFKEY`, `SYSIDX`, `SYSREMARK`, `SYSVIEW` e soma do
   tamanho das definicoes de view, comparadas com a base gravada. `MAX(last_modified_at)` ficou de
   fora: anda sem DDL (E13).
3. **Verificacao completa** (`refresh`): le o catalogo inteiro e compara os tres hashes (estrutura,
   views, comentarios) com os do pack. E o que pega comentario editado e coluna que mudou de tipo
   sem mudar contagem. **Nunca roda dentro da chamada do usuario** (D-443, MCP-8 e MCP-10): o
   `build-pack` ja e uma verificacao completa; depois, o `serve` repete em segundo plano a cada hora
   e o `dominio-mcp conferir-pack` faz sob pedido (o servico .NET agenda).

O estado (`frescor.json` na pasta do pack) e compartilhado entre processos: o `relay-job`, que vive
um trabalho so, herda a base e o "desatualizado" de quem veio antes. Desatualizado e "pegajoso": so
sai quando um pack novo e publicado. Falha de leitura do banco (`DbError`) NAO marca desatualizado:
propaga e a proxima chamada tenta de novo.

Os packs ficam em arquivos por versao e o ponteiro `current.json` e trocado por `os.replace`:
quem ja abriu o pack antigo continua nele ate a proxima chamada, que reabre o novo.
"""

from __future__ import annotations

import dataclasses
import json
import os
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from dominio_mcp.catalog import build_catalog, extract_raw
from dominio_mcp.odbc import RawResult
from dominio_mcp.pack import Pack, PackStore
from dominio_mcp.values import Cell

PROBE_SQL = (
    "SELECT (SELECT COUNT(*) FROM SYS.SYSTAB), (SELECT COUNT(*) FROM SYS.SYSTABCOL), "
    "(SELECT COUNT(*) FROM SYS.SYSFKEY), (SELECT COUNT(*) FROM SYS.SYSIDX), "
    "(SELECT COUNT(*) FROM SYS.SYSREMARK), (SELECT COUNT(*) FROM SYS.SYSVIEW), "
    "(SELECT COALESCE(SUM(LENGTH(view_def)), 0) FROM SYS.SYSVIEW)"
)
PROBE_KEYS = ("tables", "columns", "fkeys", "indexes", "remarks", "views", "view_def_chars")
PROBE_EVERY_SECONDS = 60.0
REHASH_EVERY_SECONDS = 3600.0


class PackMissing(Exception):
    """Nao ha pack publicado: rode `dominio-mcp build-pack`."""


class PackStale(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(
            f"pack desatualizado ({reason}): rode `dominio-mcp build-pack` antes de consultar"
        )
        self.reason = reason


class Executor(Protocol):
    def __call__(
        self, sql: str, params: tuple[Any, ...] = (), *, max_rows: int, timeout: float | None = None
    ) -> RawResult: ...


@dataclass(frozen=True, slots=True)
class Hashes:
    structure: str
    views: str
    comments: str


def read_probe(execute: Executor) -> dict[str, int]:
    result = execute(PROBE_SQL, (), max_rows=2)
    if len(result.rows) != 1 or len(result.rows[0]) != len(PROBE_KEYS):
        raise PackStale("sonda de frescor com resposta inesperada")
    return {k: _to_int(v) for k, v in zip(PROBE_KEYS, result.rows[0], strict=True)}


def _to_int(value: Cell) -> int:
    if value is None:
        return 0
    try:
        return int(value)
    except ValueError:
        raise PackStale("sonda de frescor com valor inesperado") from None


def make_rehasher(owner: str) -> Callable[[Executor], Hashes]:
    def rehash(execute: Executor) -> Hashes:
        catalog = build_catalog(extract_raw(execute), owner=owner)
        return Hashes(catalog.structure_hash(), catalog.views_hash(), catalog.comments_hash())

    return rehash


STATE_FILE = "frescor.json"


@dataclass(frozen=True, slots=True)
class FreshnessState:
    """O que um processo deixa para o proximo sobre o pack `version` (D-443)."""

    version: str
    baseline: dict[str, int] | None = None
    verified_at: float | None = None  # hora (epoch) da ultima verificacao completa sem diferenca
    stale: str | None = None


class FreshnessFile:
    """`frescor.json` na pasta do pack: lido a cada chamada (pequeno), gravado por troca atomica."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> FreshnessState | None:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            baseline = data.get("baseline")
            verified = data.get("verified_at")
            stale = data.get("stale")
            return FreshnessState(
                version=str(data["version"]),
                baseline=(
                    {k: int(baseline[k]) for k in PROBE_KEYS}
                    if isinstance(baseline, dict)
                    else None
                ),
                verified_at=float(verified) if verified is not None else None,
                stale=str(stale) if stale is not None else None,
            )
        except (OSError, ValueError, KeyError, TypeError):
            # ausente ou ilegivel: comeca do zero; a sonda refaz a base e volta a valer
            return None

    def save(self, state: FreshnessState) -> None:
        tmp = self.path.with_name(f"{self.path.stem}.{os.getpid()}.{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(dataclasses.asdict(state)), encoding="utf-8")
        os.replace(tmp, self.path)


class FreshnessGuard:
    def __init__(
        self,
        store: PackStore,
        *,
        policy_sha: str,
        overlay_sha: str,
        rehash: Callable[[Executor], Hashes],
        clock: Callable[[], float] = time.time,
        probe_every: float = PROBE_EVERY_SECONDS,
        rehash_every: float = REHASH_EVERY_SECONDS,
        state_file: FreshnessFile | None = None,
    ) -> None:
        self._store = store
        self._policy_sha = policy_sha
        self._overlay_sha = overlay_sha
        self._rehash = rehash
        self._clock = clock
        self._probe_every = probe_every
        self._rehash_every = rehash_every
        self._file = state_file or FreshnessFile(store.directory / STATE_FILE)
        self._lock = threading.RLock()
        self._pack: Pack | None = None
        # politica/overlay deste processo: nunca vai para o arquivo compartilhado
        self._code_stale: str | None = None
        self._last_probe: float | None = None

    @property
    def stale_reason(self) -> str | None:
        if self._code_stale is not None:
            return self._code_stale
        if self._pack is None:
            return None
        state = self._state(self._pack)
        return state.stale

    def pack(self) -> Pack:
        """O pack corrente (reabre se o ponteiro mudou), sem consultar o banco."""
        path = self._store.current_path()
        if path is None:
            raise PackMissing("nenhum pack publicado: rode `dominio-mcp build-pack`")
        with self._lock:
            if self._pack is None or self._pack.path != path:
                self._pack = Pack(path)
                self._code_stale = None
                self._last_probe = None
            pack = self._pack
            meta = pack.meta
            if self._code_stale is None and meta.policy_sha != self._policy_sha:
                self._code_stale = "a politica de dados mudou desde a geracao do pack"
            if self._code_stale is None and meta.overlay_sha != self._overlay_sha:
                self._code_stale = "o overlay mudou desde a geracao do pack"
            return pack

    def precheck(self) -> Pack:
        """O pack corrente, sem tocar no banco; levanta `PackStale` se ja se sabe desatualizado."""
        pack = self.pack()
        reason = self._code_stale or self._state(pack).stale
        if reason is not None:
            raise PackStale(reason)
        return pack

    def check(self, execute: Executor) -> Pack:
        """Caminho da chamada do usuario: so a sonda barata, nunca o catalogo inteiro."""
        pack = self.precheck()
        now = self._clock()
        if self._last_probe is not None and now - self._last_probe < self._probe_every:
            return pack
        current = read_probe(execute)
        with self._lock:
            self._last_probe = now
            state = self._state(pack)
            if state.stale is not None:
                raise PackStale(state.stale)
            if state.baseline is None:
                # pack sem base gravada (build antigo): a sonda de agora vira a base e a
                # verificacao completa fica pendente
                self._save(dataclasses.replace(state, baseline=current))
            elif current != state.baseline:
                reason = "as contagens do catalogo mudaram"
                self._save(dataclasses.replace(state, stale=reason))
                raise PackStale(reason)
        return pack

    def needs_refresh(self) -> bool:
        """Ha pack utilizavel cuja verificacao completa esta pendente ou com mais de 1 h?"""
        try:
            pack = self.precheck()
        except (PackMissing, PackStale):
            return False
        verified = self._state(pack).verified_at
        return verified is None or self._clock() - verified >= self._rehash_every

    def refresh(self, execute: Executor) -> str | None:
        """Verificacao completa (fora da chamada do usuario). Devolve o motivo se desatualizou."""
        pack = self.precheck()
        version = pack.meta.version
        hashes = self._rehash(execute)
        reason = _hash_mismatch(pack, hashes)
        baseline = None if reason is not None else read_probe(execute)
        with self._lock:
            if self._store.current_path() != pack.path:
                return None  # pack trocado durante a leitura: o novo ja nasce verificado
            state = self._state(pack)
            if reason is not None:
                self._save(dataclasses.replace(state, stale=reason))
                return reason
            if state.stale is not None:
                return state.stale
            self._save(
                FreshnessState(version=version, baseline=baseline, verified_at=self._clock())
            )
            self._last_probe = self._clock()
        return None

    def _state(self, pack: Pack) -> FreshnessState:
        loaded = self._file.load()
        if loaded is None or loaded.version != pack.meta.version:
            return FreshnessState(version=pack.meta.version)
        return loaded

    def _save(self, state: FreshnessState) -> None:
        self._file.save(state)


def record_build(store: PackStore, version: str, baseline: dict[str, int], at: float) -> None:
    """O `build-pack` acabou de ler o catalogo: o pack nasce verificado, com a base da sonda."""
    FreshnessFile(store.directory / STATE_FILE).save(
        FreshnessState(version=version, baseline=baseline, verified_at=at)
    )


def _hash_mismatch(pack: Pack, hashes: Hashes) -> str | None:
    meta = pack.meta
    if hashes.structure != meta.structure_hash:
        return "a estrutura do banco mudou (objetos, colunas, tipos, chaves ou indices)"
    if hashes.views != meta.views_hash:
        return "a definicao de alguma view mudou"
    if hashes.comments != meta.comments_hash:
        return "os comentarios do banco mudaram"
    return None

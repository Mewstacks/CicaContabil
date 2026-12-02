"""D-443 (MCP-8, MCP-10): verificacao completa fora da chamada, uma consulta por admissao."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from dominio_mcp import cli
from dominio_mcp import server as server_module
from dominio_mcp.budget import Busy
from dominio_mcp.freshness import FreshnessGuard, Hashes
from dominio_mcp.odbc import DbError, DbErrorKind, RawResult
from dominio_mcp.refresher import Refresher, per_statement
from test_freshness import make_guard


class StubSlot:
    def __init__(self, session: StubSession) -> None:
        self.session = session

    def execute(
        self, sql: str, params: tuple[Any, ...] = (), *, max_rows: int, timeout: float | None = None
    ) -> RawResult:
        self.session.timeouts.append(timeout)
        return RawResult(("n",), [[1]], False, 1.0, datetime.now(UTC))


class StubSession:
    def __init__(self) -> None:
        self.slots = 0
        self.timeouts: list[float | None] = []
        self.busy = False

    def default_timeout(self) -> float:
        return 30.0

    @contextmanager
    def slot(self) -> Iterator[StubSlot]:
        if self.busy:
            raise Busy("ocupado (teste)")
        self.slots += 1
        yield StubSlot(self)

    def close(self) -> None:
        return None


class Events:
    def __init__(self) -> None:
        self.items: list[tuple[str, dict[str, Any]]] = []

    def event(self, name: str, **fields: Any) -> None:
        self.items.append((name, fields))


def test_each_catalog_statement_gets_its_own_admission_and_the_normal_limit() -> None:
    session = StubSession()
    run = per_statement(session)  # type: ignore[arg-type]
    run("SELECT 1", (), max_rows=10, timeout=120.0)  # o catalogo pede 120 s
    run("SELECT 2", (), max_rows=10)
    assert session.slots == 2
    assert session.timeouts == [30.0, 30.0]


def test_refresher_verifies_when_due_and_then_waits(tmp_path: Path) -> None:
    guard, _, _, db, _ = make_guard(tmp_path)
    events = Events()
    refresher = Refresher(guard, StubSession(), events, check_every=60.0)  # type: ignore[arg-type]
    guard._rehash = db.rehash
    # o executor por consulta usa a sessao falsa; a sonda vem do StubDb
    import dominio_mcp.refresher as mod

    original = mod.per_statement
    mod.per_statement = lambda session, cap=None: db.execute  # type: ignore[assignment]
    try:
        assert refresher.step() == 60.0
        assert db.rehash_calls == 1
        assert events.items[-1] == ("frescor_verificado", {"resultado": "ok"})
        refresher.step()
        assert db.rehash_calls == 1, "verificado ha menos de 1 h: nao repete"
    finally:
        mod.per_statement = original


def test_refresher_backs_off_when_busy_and_on_failure(tmp_path: Path) -> None:
    guard, _, _, _, _ = make_guard(tmp_path)
    events = Events()
    session = StubSession()
    refresher = Refresher(
        guard,
        session,  # type: ignore[arg-type]
        events,
        busy_retry=15.0,
        failure_retry=600.0,
    )
    session.busy = True
    assert refresher.step() == 15.0
    session.busy = False

    def broken(execute: Any) -> Hashes:
        raise DbError(DbErrorKind.LOST, "08S01", None)

    guard._rehash = broken
    assert refresher.step() == 600.0
    assert events.items[-1] == ("frescor_falhou", {"tipo": "DbError"})
    assert guard.stale_reason is None, "falha de leitura nao marca desatualizado"


def test_refresher_thread_starts_and_stops(tmp_path: Path) -> None:
    guard, _, _, _, _ = make_guard(tmp_path)
    session = StubSession()
    session.busy = True
    refresher = Refresher(guard, session, None, busy_retry=0.01).start()  # type: ignore[arg-type]
    refresher.stop()
    assert refresher._thread is not None and not refresher._thread.is_alive()


@pytest.mark.parametrize(("stale", "code"), [(False, 0), (True, 2)])
def test_conferir_pack_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stale: bool, code: int
) -> None:
    guard, _, meta, db, _ = make_guard(tmp_path)
    if stale:
        db.hashes = Hashes("x" * 64, meta.views_hash, meta.comments_hash)
    deps = SimpleNamespace(guard=guard, session=StubSession(), auditor=Events())
    monkeypatch.setattr(server_module, "build_deps", lambda settings: deps)
    monkeypatch.setattr(cli, "load_settings", lambda **kw: None)
    import dominio_mcp.refresher as mod

    monkeypatch.setattr(mod, "per_statement", lambda session, cap=None: db.execute)
    guard._rehash = db.rehash
    assert cli.main(["conferir-pack"]) == code
    assert isinstance(guard, FreshnessGuard)

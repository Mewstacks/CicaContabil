"""D-443, MCP-9: sem o driver ODBC o servidor sobe e o que so le o pack continua funcionando."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from dominio_mcp import odbc
from dominio_mcp.config import Limits, Profile, Settings
from dominio_mcp.odbc import LazyDriver, OdbcUnavailable, build_session
from dominio_mcp.server import build_deps
from fake_odbc import FakeDriver
from test_server_contract import body, call, make_deps, run


def _missing() -> Any:
    raise OdbcUnavailable("pyodbc ausente (teste)")


def test_build_deps_does_not_load_the_driver(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(odbc, "load_driver", _missing)
    settings = Settings(dsn="contabil", home=tmp_path, limits=Limits(), profile=Profile.REMOTE)
    deps = build_deps(settings)  # antes: OdbcUnavailable na partida
    assert deps.session.connected is False


def test_schema_tools_work_and_db_tools_report_odbc_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(odbc, "load_driver", _missing)
    deps, _ = make_deps(tmp_path)
    deps.session._drivers = LazyDriver()  # como em producao: nada carregado ainda

    mapa = run(lambda: call(deps, "mapa_do_banco", {}))
    assert not mapa.is_error

    consulta = {"consulta": {"tabela": "geempre", "colunas": ["codi_emp"], "limite": 5}}
    result = run(lambda: call(deps, "consulta_estruturada", consulta))
    assert result.is_error
    assert body(result)["erro"]["codigo"] == "odbc_indisponivel"


def test_driver_is_loaded_once_on_first_query(tmp_path: Path) -> None:
    calls: list[int] = []
    fake = FakeDriver()

    def loader() -> Any:
        calls.append(1)
        return fake

    lazy = LazyDriver(loader=loader)
    assert not lazy.loaded and calls == []
    assert lazy.get() is fake and lazy.get() is fake
    assert calls == [1]
    settings = Settings(dsn="contabil", home=tmp_path, limits=Limits())
    session = build_session(settings, lock_wait_seconds=0.3)
    assert session.connected is False

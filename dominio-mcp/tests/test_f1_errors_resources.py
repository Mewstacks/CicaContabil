"""D-442: pack ilegivel com codigo proprio, recursos auditados e ponteiro do pack contido."""

from __future__ import annotations

import json
from pathlib import Path

import anyio
from mcp.client import Client

from dominio_mcp.pack import PackError, PackStore
from dominio_mcp.server import build_server, to_error
from test_server_contract import make_deps


def test_unreadable_pack_has_its_own_code() -> None:
    code, message, details = to_error(PackError("formato 3, esperado 4"))
    assert code == "pack_ilegivel" and "build-pack" in message and details == {}
    assert "formato 3" not in message  # o texto interno nao vai para o modelo


def test_resources_are_audited_like_tools(tmp_path: Path) -> None:
    deps, _ = make_deps(tmp_path)

    async def go() -> None:
        async with Client(build_server(deps)) as client:
            await client.read_resource("dominio://mapa")
            await client.read_resource("dominio://glossario")

    anyio.run(go)
    events = [
        json.loads(line)
        for line in (tmp_path / "audit" / "audit.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    read = [(e.get("recurso"), e.get("resultado")) for e in events if e.get("evento") == "recurso"]
    assert read == [("dominio://mapa", "ok"), ("dominio://glossario", "ok")], events


def test_pack_pointer_only_names_a_file_in_its_own_folder(tmp_path: Path) -> None:
    store = PackStore(tmp_path / "packs")
    store.directory.mkdir(parents=True)
    outside = tmp_path / "fora.sqlite3"
    outside.write_bytes(b"x")
    inside = store.directory / "pack-a.sqlite3"
    inside.write_bytes(b"x")
    for bad in (str(outside), "../fora.sqlite3", "..", ""):
        store.pointer.write_text(json.dumps({"file": bad}), encoding="utf-8")
        assert store.current_path() is None, bad
    store.pointer.write_text(json.dumps({"file": "pack-a.sqlite3"}), encoding="utf-8")
    assert store.current_path() == inside

"""D-443 (Q-70): aceite do catalogo por tabela, com lista revisada pelo dono."""

from __future__ import annotations

from pathlib import Path

import pytest

from dominio_mcp import buildpack
from dominio_mcp.acceptance import (
    ACCEPTANCE_FILE,
    PROPOSAL_FILE,
    AcceptanceError,
    load_accepted_tables,
    propose,
    render,
    write_proposal,
)
from dominio_mcp.buildpack import run_build
from dominio_mcp.policy import PolicyClass
from test_buildpack import StubSession, open_pack, raw, settings

NAMES = {"ef": "Escrita fiscal", "fo": "Folha de pagamento", "ge": "Cadastros gerais"}


def test_proposal_suggests_by_module_and_keeps_what_was_accepted() -> None:
    rows = propose(
        [("efsaidas", "a"), ("efsaidas", "b"), ("foempregados", "x"), ("zzoutra", "y")],
        [("fobase", "z")],  # aceita antes pelo dono: continua sugerida
        NAMES,
    )
    by_table = {r.table: r for r in rows}
    assert by_table["efsaidas"].suggest and by_table["efsaidas"].unclassified == 2
    assert not by_table["foempregados"].suggest
    assert not by_table["zzoutra"].suggest
    assert by_table["fobase"].suggest and by_table["fobase"].accepted == 1
    assert [r.table for r in rows] == ["efsaidas", "fobase", "foempregados", "zzoutra"]
    text = render(rows, pack_version="a" * 64, generated_at="2026-12-01T10:00:00+00:00")
    assert "# --- fo: Folha de pagamento ---" in text
    assert "{tabela: foempregados, aceitar: nao, sem_regra: 1, ja_aceitas: 0}" in text


def test_round_trip_and_never_overwriting_the_owner_file(tmp_path: Path) -> None:
    rows = propose([("efsaidas", "a"), ("foempregados", "x")], [], NAMES)
    text = render(rows, pack_version="b" * 64, generated_at="agora")
    first = write_proposal(tmp_path, text)
    assert first.name == ACCEPTANCE_FILE
    assert load_accepted_tables(tmp_path) == frozenset({"efsaidas"})
    second = write_proposal(tmp_path, text.replace("aceitar: nao", "aceitar: sim"))
    assert second.name == PROPOSAL_FILE, "o aceite.yaml do dono nao e sobrescrito"
    assert load_accepted_tables(tmp_path) == frozenset({"efsaidas"})


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ("tabelas: []\n", "versao: 1"),
        ("versao: 1\ntabelas: x\n", "lista"),
        ("versao: 1\ntabelas:\n  - {aceitar: sim}\n", "sem `tabela`"),
        ("versao: 1\ntabelas:\n  - {tabela: efsaidas, aceitar: talvez}\n", "sim/nao"),
        ("versao: 1\ntabelas: [\n", "ilegivel"),
    ],
)
def test_malformed_acceptance_is_refused(tmp_path: Path, body: str, message: str) -> None:
    (tmp_path / ACCEPTANCE_FILE).write_text(body, encoding="utf-8")
    with pytest.raises(AcceptanceError, match=message):
        load_accepted_tables(tmp_path)


def test_missing_acceptance_points_to_propor(tmp_path: Path) -> None:
    with pytest.raises(AcceptanceError, match="--propor"):
        load_accepted_tables(tmp_path)


def test_only_the_marked_tables_are_accepted(tmp_path: Path) -> None:
    run_build(settings(tmp_path), StubSession(raw()), accept_tables=frozenset({"efsaidas"}))  # type: ignore[arg-type]
    pack = open_pack(tmp_path)
    accepted = pack.column("efsaidas", "vcon_sai")
    assert accepted is not None and accepted.klass is PolicyClass.NORMAL
    other_tables = {t for t, _ in pack.accepted()}
    assert other_tables == {"efsaidas"}
    sensitive = pack.column("geempre", "cgce_emp")
    assert sensitive is not None and sensitive.klass is PolicyClass.DOCUMENTO


def test_propose_then_apply_from_the_command_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("DOMINIO_MCP_HOME", str(tmp_path))
    monkeypatch.setattr(buildpack, "build_session", lambda s: StubSession(raw()))
    assert buildpack.main(["--propor"]) == 0
    owner_file = tmp_path / ACCEPTANCE_FILE
    assert owner_file.is_file()
    assert open_pack(tmp_path).accepted() == frozenset(), "propor nao aceita nada sozinho"
    edited = owner_file.read_text(encoding="utf-8").replace(
        "{tabela: geempre, aceitar: sim", "{tabela: geempre, aceitar: nao"
    )
    owner_file.write_text(edited, encoding="utf-8")
    capsys.readouterr()
    assert buildpack.main(["--aplicar-aceite"]) == 0
    tables = {t for t, _ in open_pack(tmp_path).accepted()}
    assert "geempre" not in tables and "efsaidas" in tables


def test_mass_acceptance_is_gone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("DOMINIO_MCP_HOME", str(tmp_path))
    assert buildpack.main(["--aceitar"]) == 2
    assert "--propor" in capsys.readouterr().err
    assert not (tmp_path / "packs").exists()

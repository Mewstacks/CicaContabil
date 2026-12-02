"""CLI do dominio-mcp: `serve`, `build-pack`, `doctor`, `reset` e `version` (T6.4).

- `serve --http [--port N]`: o mesmo servidor em HTTP no loopback, com token (`http_app.py`);
  sempre perfil `remote`;
- `http-token`: mostra o token do HTTP (cria na primeira vez);
- `serve [--profile remote|local]`: servidor MCP por stdio. O perfil so vem daqui (D-326): o padrao
  `remote` vale para tunel, gateway e qualquer processo iniciado por terceiro;
- `build-pack [--propor|--aplicar-aceite]`: gera o pack do catalogo vivo e o aceite por tabela
  (`buildpack.py`, `acceptance.py`, D-444);
- `doctor [--completo]`: confere DSN, driver, versao do servidor, legibilidade, pack e quarentena.
  Nunca imprime credencial nem valor de linha;
- `relay-job`: repasse pelo agente (Fase 2, D-332): um trabalho `{contrato, id, ferramenta,
  argumentos}` no stdin vira uma chamada das onze ferramentas L0 a L2 e um envelope no stdout;
- `conferir-pack`: verificacao completa do frescor do pack, fora de qualquer chamada (D-443); o
  `serve` faz o mesmo em segundo plano a cada hora e o servico .NET agenda este comando;
- `reset`: libera a quarentena de execucao incerta, depois de o dono conferir no servidor.

Saida do console so em ASCII: o terminal do Windows nem sempre desenha acento.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import os
import platform
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from dominio_mcp import __version__
from dominio_mcp import buildpack as buildpack_cli
from dominio_mcp.agent import AgentError
from dominio_mcp.budget import Busy, Quarantined, RateLimited, quarantine_for
from dominio_mcp.catalog import CatalogError
from dominio_mcp.config import ConfigError, Profile, Settings, legacy_home, load_settings
from dominio_mcp.freshness import PackMissing, PackStale
from dominio_mcp.http_app import (
    DEFAULT_PORT,
    MCP_PATH,
    HttpConfigError,
    check_bind,
    check_port,
    load_or_create_token,
    serve_http,
    token_path,
)
from dominio_mcp.odbc import DbError, ExecutionUncertain, OdbcUnavailable, build_session
from dominio_mcp.overlay import load_overlay
from dominio_mcp.pack import PackError, pack_store_for
from dominio_mcp.policy import load_policy
from dominio_mcp.readable import CONTROL_SQL
from dominio_mcp.watchdog import QueryTimeout

USER_SQL = "SELECT CONNECTION_PROPERTY('Userid')"
SAMPLE_SQL = 'SELECT * FROM "bethadba"."geempre" WHERE 1=0'


@dataclass(slots=True)
class DoctorReport:
    lines: list[str]
    problems: int

    @property
    def ok(self) -> bool:
        return self.problems == 0

    def render(self) -> str:
        return "\n".join(self.lines)


def _driver_line() -> str:
    try:
        return f"pyodbc {importlib.metadata.version('pyodbc')} (instalado)"
    except importlib.metadata.PackageNotFoundError:
        return "pyodbc NAO instalado"


def run_doctor(
    settings: Settings,
    *,
    session: Any | None = None,
    full: bool = False,
    env: Mapping[str, str] | None = None,
) -> DoctorReport:
    policy, overlay = load_policy(), load_overlay()
    problems = 0
    lines = [
        f"dominio-mcp {__version__} | Python {platform.python_version()} | perfil padrao: "
        f"{Profile.REMOTE.value}",
        f"configuracao: {settings.config_file or '(nenhum arquivo; valores padrao)'}",
        f"DSN: {settings.dsn} | raw_sql: {'ligado' if settings.raw_sql else 'desligado'} | "
        f"allow_pii: {', '.join(sorted(settings.allow_pii)) or '(nenhum)'}",
        f"pasta de dados: {settings.home}",
        f"politica {policy.sha[:12]} | overlay {overlay.sha[:12]}",
        f"driver: {_driver_line()}",
    ]
    sess = session
    try:
        if sess is None:
            sess = build_session(settings)
        with sess.slot() as slot:
            info = slot.execute(
                "SELECT PROPERTY('ProductVersion'), DB_PROPERTY('Name')", (), max_rows=2, timeout=10
            )
            user = slot.execute(USER_SQL, (), max_rows=2, timeout=10)
        version = f"{info.rows[0][0]} / {info.rows[0][1]}" if info.rows else "?"
        who = user.rows[0][0] if user.rows else "?"
        lines.append(f"conexao: OK (servidor {version}, usuario do banco {who})")
        outcomes = sess.execute_batch([CONTROL_SQL, SAMPLE_SQL])
        control_denied = isinstance(outcomes[0], DbError)
        sample_ok = not isinstance(outcomes[1], DbError | Exception)
        if control_denied and sample_ok:
            lines.append("legibilidade: controle negado como esperado e geempre legivel")
        else:
            problems += 1
            lines.append(
                "legibilidade: PROBLEMA (controle "
                f"{'negado' if control_denied else 'NAO negado'}; geempre "
                f"{'legivel' if sample_ok else 'ILEGIVEL'})"
            )
    except (DbError, OdbcUnavailable) as exc:
        problems += 1
        lines.append(f"conexao: FALHOU ({type(exc).__name__}: {exc})")
    except Exception as exc:
        problems += 1
        lines.append(f"conexao: FALHOU ({type(exc).__name__})")

    pack_line, pack_problem = _pack_line(settings, policy.sha, overlay.sha)
    lines.append(pack_line)
    problems += int(pack_problem)
    legacy_lines, legacy_problems = _legacy_lines(settings, os.environ if env is None else env)
    lines += legacy_lines
    problems += legacy_problems
    quarantine = quarantine_for(settings.home / "state", settings.dsn)
    state = quarantine.state()
    if state is None:
        lines.append("quarentena: nenhuma")
    else:
        problems += 1
        lines.append(
            f"quarentena: ATIVA desde {state.since} ({state.reason}); depois de conferir no "
            "servidor rode `dominio-mcp reset`"
        )
    if full:
        lines.append("--completo: a legibilidade de todos os objetos e conferida em `build-pack`")
    lines.append(f"auditoria: {settings.home / 'audit' / 'audit.jsonl'}")
    if sess is not None and session is None:
        sess.close()
    return DoctorReport(lines, problems)


def _legacy_lines(settings: Settings, env: Mapping[str, str]) -> tuple[list[str], int]:
    """A pasta padrao mudou para a da maquina (D-443): avisa do que ficou na pasta antiga."""
    legacy = legacy_home(env)
    if legacy is None or legacy == settings.home or not legacy.is_dir():
        return [], 0
    lines: list[str] = []
    problems = 0
    if (legacy / "config.toml").is_file() and settings.config_file is None:
        problems += 1
        lines.append(
            f"configuracao: ha um config.toml na pasta antiga {legacy}; copie para "
            f"{settings.home} (a pasta padrao mudou)"
        )
    if (legacy / "packs").is_dir():
        lines.append(
            f"pasta antiga: {legacy} tem um pack de antes; o pack valido agora fica em "
            f"{settings.home} (rode `dominio-mcp build-pack` se ele estiver ausente)"
        )
    return lines, problems


def _pack_line(settings: Settings, policy_sha: str, overlay_sha: str) -> tuple[str, bool]:
    try:
        pack = pack_store_for(settings).open_current()
    except PackError as exc:
        return f"pack: ILEGIVEL ({exc}); rode `dominio-mcp build-pack`", True
    if pack is None:
        return "pack: AUSENTE; rode `dominio-mcp build-pack`", True
    meta = pack.meta
    stale = meta.policy_sha != policy_sha or meta.overlay_sha != overlay_sha
    note = (
        " | DESATUALIZADO (politica ou overlay mudaram): rode `dominio-mcp build-pack`"
        if stale
        else ""
    )
    accepted = len(pack.accepted())
    return (
        f"pack: {meta.short} gerado em {meta.built_at} | {meta.counts.get('tables')} tabelas, "
        f"{meta.counts.get('columns')} colunas, {accepted} colunas aceitas{note}",
        stale,
    )


def cmd_doctor(args: argparse.Namespace) -> int:
    report = run_doctor(load_settings(), full=args.completo)
    print(report.render())
    return 0 if report.ok else 1


def cmd_reset(_args: argparse.Namespace) -> int:
    settings = load_settings()
    quarantine = quarantine_for(settings.home / "state", settings.dsn)
    state = quarantine.state()
    if state is None:
        print("nao havia quarentena")
        return 0
    quarantine.reset()
    print(
        f"quarentena liberada (estava desde {state.since}: {state.reason}). Confira no servidor "
        "do Dominio que nenhuma consulta antiga segue rodando."
    )
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    from dominio_mcp.server import build_deps, build_server

    profile = Profile(args.profile)
    if args.http and profile is not Profile.REMOTE:
        raise ConfigError("o HTTP so existe no perfil remote (L3 nunca passa por HTTP)")
    settings = load_settings(profile=profile)
    deps = build_deps(settings)
    try:
        pack = deps.guard.pack()
        age = datetime.now(UTC) - datetime.fromisoformat(pack.meta.built_at)
        print(
            f"dominio-mcp: pack {pack.meta.short} ({age.days} dia(s)); perfil {profile.value}",
            file=sys.stderr,
        )
    except Exception as exc:
        print(f"dominio-mcp: {exc}", file=sys.stderr)
    server = build_server(deps, profile)
    from dominio_mcp.refresher import Refresher

    Refresher(deps.guard, deps.session, deps.auditor).start()  # re-hash fora da chamada (D-443)
    if args.http:
        host = check_bind(args.host)
        port = check_port(args.port)
        token = load_or_create_token(token_path(settings.home))
        print(
            f"dominio-mcp: HTTP em http://{host}:{port}{MCP_PATH} (token: dominio-mcp http-token)",
            file=sys.stderr,
        )
        serve_http(server, host=host, port=port, token=token)
        return 0
    server.run(transport="stdio")
    return 0


def cmd_conferir_pack(_args: argparse.Namespace) -> int:
    """Verificacao completa do frescor (o catalogo inteiro), uma consulta por admissao."""
    from dominio_mcp.refresher import refresh_once
    from dominio_mcp.server import build_deps

    deps = build_deps(load_settings(profile=Profile.REMOTE))
    try:
        reason = refresh_once(deps.guard, deps.session, deps.auditor)
    finally:
        deps.session.close()
    if reason is not None:
        print(f"pack desatualizado: {reason}; rode `dominio-mcp build-pack`", file=sys.stderr)
        return 2
    print("pack conferido: igual ao catalogo do banco")
    return 0


def cmd_http_token(_args: argparse.Namespace) -> int:
    settings = load_settings()
    path = token_path(settings.home)
    print(load_or_create_token(path))
    print(f"arquivo: {path}", file=sys.stderr)
    return 0


def cmd_relay_job(_args: argparse.Namespace) -> int:
    """Um trabalho do gateway (JSON no stdin) vira um envelope JSON no stdout; perfil remote."""
    import json

    from dominio_mcp.relay import MAX_JOB_BYTES, RelayRefused, refusal_envelope, run_job
    from dominio_mcp.server import build_deps

    data = sys.stdin.buffer.read(MAX_JOB_BYTES + 1)
    if len(data) > MAX_JOB_BYTES:
        envelope = refusal_envelope(
            None, RelayRefused("trabalho_grande_demais", "o trabalho passa do teto")
        )
    else:
        deps = build_deps(load_settings(profile=Profile.REMOTE))
        envelope = run_job(deps, data)
    # bytes UTF-8: com o stdout num pipe o Windows usaria a pagina de codigo (cp1252) e um nome fora
    # dela derrubaria o repasse; o servico .NET le o envelope em UTF-8 (D-447)
    line = json.dumps(envelope, ensure_ascii=False, separators=(",", ":")) + "\n"
    sys.stdout.flush()
    sys.stdout.buffer.write(line.encode("utf-8"))
    sys.stdout.buffer.flush()
    return 0


def _agent_home() -> Any:
    import os

    from dominio_mcp.config import default_home

    return default_home(os.environ)


DIAGNOSTIC_ONLY = (
    "o agente Python e so diagnostico (D-442, D-447): em producao o repasse roda no agente CICA "
    "(.NET) a partir da versao 1.0.15; para diagnosticar, repita com --diagnostico"
)


def _diagnostic_only(args: argparse.Namespace) -> bool:
    if getattr(args, "diagnostico", False):
        return True
    print(f"ERRO: {DIAGNOSTIC_ONLY}", file=sys.stderr)
    return False


def cmd_agent_enroll(args: argparse.Namespace) -> int:
    """Troca o codigo do CICA pela identidade deste computador e guarda protegida."""
    from dominio_mcp.agent import enroll, save_config

    if not _diagnostic_only(args):
        return 2

    config = enroll(
        hub_url=args.hub,
        code=args.codigo,
        label=args.nome,
        client_cert=args.cert,
        client_key=args.chave,
        ca_file=args.ca,
    )
    path = save_config(_agent_home(), config)
    print(f"pareado: agente {config.agent_id} em {config.hub_url} ({path})")
    return 0


def cmd_agent_run(args: argparse.Namespace) -> int:
    """Laco do agente em primeiro plano, so para diagnostico (o repasse e do servico .NET)."""
    import threading

    from dominio_mcp.agent import Agent, load_config, relay_runner

    if not _diagnostic_only(args):
        return 2

    config = load_config(_agent_home())
    stop = threading.Event()
    agent = Agent(config, relay_runner(), log=lambda m: print(f"agente: {m}", file=sys.stderr))
    print(f"agente: conectado a {config.hub_url}; Ctrl+C encerra", file=sys.stderr)
    try:
        agent.run(stop)
    except KeyboardInterrupt:
        stop.set()
    return 0


def cmd_agent_status(_args: argparse.Namespace) -> int:
    from dominio_mcp.agent import load_config

    config = load_config(_agent_home())
    print(f"agente {config.agent_id} -> {config.hub_url}")
    return 0


def cmd_version(_args: argparse.Namespace) -> int:
    print(__version__)
    return 0


def _build_pack(args: argparse.Namespace) -> int:
    flags = [
        flag
        for flag, on in (
            ("--propor", args.propor),
            ("--aplicar-aceite", args.aplicar_aceite),
            ("--aceitar", args.aceitar),
        )
        if on
    ]
    return buildpack_cli.main(flags)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dominio-mcp", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    serve = sub.add_parser("serve", help="inicia o servidor MCP por stdio")
    serve.add_argument(
        "--profile",
        choices=[p.value for p in Profile],
        default=Profile.REMOTE.value,
        help="remote (padrao) para tunel e gateway; local so em stdio do proprio computador",
    )
    serve.add_argument(
        "--http", action="store_true", help="HTTP em 127.0.0.1 com token, em vez de stdio"
    )
    serve.add_argument("--host", default="127.0.0.1", help="so 127.0.0.1 ou ::1")
    serve.add_argument("--port", type=int, default=DEFAULT_PORT, help="porta do HTTP")
    serve.set_defaults(func=cmd_serve)
    token = sub.add_parser("http-token", help="mostra o token do HTTP (cria na primeira vez)")
    token.set_defaults(func=cmd_http_token)
    build = sub.add_parser("build-pack", help="gera o pack do catalogo do banco")
    build_mode = build.add_mutually_exclusive_group()
    build_mode.add_argument(
        "--propor", action="store_true", help="grava aceite.yaml com a sugestao por tabela"
    )
    build_mode.add_argument(
        "--aplicar-aceite",
        action="store_true",
        help="libera as colunas sem regra das tabelas marcadas em aceite.yaml",
    )
    build_mode.add_argument("--aceitar", action="store_true", help=argparse.SUPPRESS)
    build.set_defaults(func=_build_pack)
    doctor = sub.add_parser("doctor", help="confere DSN, driver, legibilidade, pack e quarentena")
    doctor.add_argument(
        "--completo", action="store_true", help="mostra o que a checagem completa faz"
    )
    doctor.set_defaults(func=cmd_doctor)
    conferir = sub.add_parser(
        "conferir-pack", help="confere o pack contra o catalogo inteiro do banco (frescor)"
    )
    conferir.set_defaults(func=cmd_conferir_pack)
    reset = sub.add_parser("reset", help="libera a quarentena depois de conferir no servidor")
    reset.set_defaults(func=cmd_reset)
    relay = sub.add_parser(
        "relay-job", help="executa um trabalho do gateway (JSON no stdin, JSON no stdout)"
    )
    relay.set_defaults(func=cmd_relay_job)
    enroll_cmd = sub.add_parser(
        "agent-enroll", help="pareia este computador com o CICA (diagnostico)"
    )
    enroll_cmd.add_argument("--hub", required=True, help="endereco https do CICA")
    enroll_cmd.add_argument("--codigo", required=True, help="codigo gerado na tela Conector MCP")
    enroll_cmd.add_argument("--nome", default="", help="nome deste computador na tela do CICA")
    enroll_cmd.add_argument(
        "--cert", default="", help="certificado de cliente (so se o Hub exigir)"
    )
    enroll_cmd.add_argument("--chave", default="", help="chave do certificado de cliente")
    enroll_cmd.add_argument("--ca", default="", help="CA do Hub (so se o Hub exigir)")
    enroll_cmd.add_argument(
        "--diagnostico", action="store_true", help="confirma o uso so para diagnostico"
    )
    enroll_cmd.set_defaults(func=cmd_agent_enroll)
    run_cmd = sub.add_parser("agent-run", help="roda o agente em primeiro plano (diagnostico)")
    run_cmd.add_argument(
        "--diagnostico", action="store_true", help="confirma o uso so para diagnostico"
    )
    run_cmd.set_defaults(func=cmd_agent_run)
    status_cmd = sub.add_parser("agent-status", help="mostra o pareamento (sem segredo)")
    status_cmd.set_defaults(func=cmd_agent_status)
    version = sub.add_parser("version", help="mostra a versao")
    version.set_defaults(func=cmd_version)
    return parser


_EXPECTED = (
    ConfigError,
    HttpConfigError,
    DbError,
    OdbcUnavailable,
    CatalogError,
    PackError,
    PackStale,
    PackMissing,
    AgentError,
    Busy,
    Quarantined,
    RateLimited,
    QueryTimeout,
    ExecutionUncertain,
)


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args))
    except _EXPECTED as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

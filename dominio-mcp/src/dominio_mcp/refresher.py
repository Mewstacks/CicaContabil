"""Verificacao completa do pack fora da chamada do usuario (D-442, MCP-8 e MCP-10).

A leitura do catalogo inteiro (sete consultas, 20 a 33 s no banco real) nao pode ficar dentro de
uma chamada: estourava o limite de 30 s e prendia a trava do DSN. Aqui ela roda:

- em segundo plano no `serve` (stdio e HTTP), na partida e a cada hora;
- sob pedido em `dominio-mcp conferir-pack` (o servico .NET agenda, porque o `relay-job` vive um
  trabalho so e nunca fica tempo suficiente para isso).

Cada consulta do catalogo pede a sua propria admissao: entre uma e outra o usuario passa. O limite
de cada consulta e o limite normal (30 s), nao o do `build-pack`.
"""

from __future__ import annotations

import threading
from typing import Any, Protocol

from dominio_mcp.budget import Busy, RateLimited
from dominio_mcp.freshness import Executor, FreshnessGuard, PackMissing, PackStale
from dominio_mcp.odbc import RawResult, Session

CHECK_EVERY_SECONDS = 60.0
BUSY_RETRY_SECONDS = 15.0
FAILURE_RETRY_SECONDS = 600.0


class Auditor(Protocol):
    def event(self, name: str, **fields: Any) -> None: ...


def per_statement(session: Session, *, cap: float | None = None) -> Executor:
    """Executor que pede uma admissao por consulta e nunca passa do limite normal."""
    limit_cap = session.default_timeout() if cap is None else cap

    def run(
        sql: str, params: tuple[Any, ...] = (), *, max_rows: int, timeout: float | None = None
    ) -> RawResult:
        limit = limit_cap if timeout is None else min(float(timeout), limit_cap)
        with session.slot() as slot:
            return slot.execute(sql, params, max_rows=max_rows, timeout=limit)

    return run


def refresh_once(guard: FreshnessGuard, session: Session, auditor: Auditor | None) -> str | None:
    """Uma verificacao completa; devolve o motivo se o pack ficou desatualizado."""
    reason = guard.refresh(per_statement(session))
    _audit(auditor, "frescor_verificado", resultado="desatualizado" if reason else "ok")
    return reason


def _audit(auditor: Auditor | None, name: str, **fields: Any) -> None:
    if auditor is None:
        return
    try:
        auditor.event(name, **fields)
    except Exception:  # auditoria que falha nao derruba a verificacao
        return


class Refresher:
    """Thread de fundo do `serve`: verifica quando `needs_refresh` diz que esta na hora."""

    def __init__(
        self,
        guard: FreshnessGuard,
        session: Session,
        auditor: Auditor | None = None,
        *,
        check_every: float = CHECK_EVERY_SECONDS,
        busy_retry: float = BUSY_RETRY_SECONDS,
        failure_retry: float = FAILURE_RETRY_SECONDS,
    ) -> None:
        self._guard = guard
        self._session = session
        self._auditor = auditor
        self._check_every = check_every
        self._busy_retry = busy_retry
        self._failure_retry = failure_retry
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> Refresher:
        self._thread = threading.Thread(target=self._loop, name="dominio-mcp-frescor", daemon=True)
        self._thread.start()
        return self

    def stop(self, timeout: float = 5.0) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout)

    def step(self) -> float:
        """Uma volta do laco; devolve quantos segundos esperar ate a proxima."""
        try:
            if self._guard.needs_refresh():
                refresh_once(self._guard, self._session, self._auditor)
        except (Busy, RateLimited):
            return self._busy_retry  # o usuario esta usando: tenta logo depois
        except (PackMissing, PackStale):
            return self._check_every
        except Exception as exc:  # banco fora, tempo esgotado, quarentena: tenta mais tarde
            _audit(self._auditor, "frescor_falhou", tipo=type(exc).__name__)
            return self._failure_retry
        return self._check_every

    def _loop(self) -> None:
        while not self._stop.is_set():
            wait = self.step()
            self._stop.wait(wait)

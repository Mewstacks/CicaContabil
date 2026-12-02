"""Expediente do CICA: fora dele o compute do Neon só acorda se uma pessoa usar o sistema.

Dois consumidores mantinham o banco ligado 24 h (0,25 CU mínimo, ~900 CU-s por hora):

* o agente Windows do Domínio, que a cada ciclo autentica e lê o banco;
* as tarefas de recuperação do beat, de 15 em 15 minutos.

O Neon Launch suspende o compute depois de 5 minutos sem consulta e esse tempo não é configurável.
Então o corte tem de vir antes do banco: o portão responde 503 às rotas do agente sem consultar nada
(o agente trata 503 como erro temporário e retoma sozinho) e as tarefas de recuperação rodam uma vez
por hora. Gente usando o sistema reabre tudo por 30 minutos. Desligado por padrão
(`OFFHOURS_GATE_ENABLED`); o cache fora do ar nunca derruba nada: sem saber se há gente, tudo passa.
"""

from __future__ import annotations

import time
from datetime import datetime
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

HUMAN_KEY = "offhours:human-active"
AGENT_PREFIX = "/api/agent/v2/"
# Pareamento acontece quando o técnico instala o agente, a qualquer hora.
AGENT_OPEN_PATHS = frozenset({"/api/agent/v2/enroll"})
HUMAN_IGNORED_PREFIXES = (
    "/api/agent/",
    "/api/v1/health",
    "/static/",
    "/media/",
    "/favicon",
    "/robots.txt",
)
# Tarefas de recuperação e despacho do beat (de 15 em 15 minutos). Quem o usuário dispara
# enfileira direto, com outro nome, e nunca passa por aqui.
THROTTLED_TASKS = frozenset(
    {
        "hub.dispatch_active_nfse_syncs",
        "hub.refresh_nfse_facts",
        "hub.recover_reconciliation_runs",
        "hub.dispatch_waiting_reconciliation_runs",
        "hub.recover_financial_report_exports",
        "hub.dispatch_waiting_financial_report_exports",
        "triage.recover_pipeline",
        "triage.dispatch_active_mailboxes",
        "intelligence.retry_pending_attachments",
        "intelligence.reconcile_claude_attempts",
        "crosscheck.recover_runs",
    }
)

_last_mark = 0.0


def current_time() -> datetime:
    return timezone.now()


def enabled() -> bool:
    return bool(getattr(settings, "OFFHOURS_GATE_ENABLED", False))


def in_window(now: datetime) -> bool:
    """Segunda a sábado, de OFFHOURS_START_HOUR (inclusive) a OFFHOURS_END_HOUR (exclusive)."""
    local = now.astimezone(ZoneInfo(getattr(settings, "OFFHOURS_TIMEZONE", "America/Sao_Paulo")))
    if local.weekday() == 6:
        return False
    return int(settings.OFFHOURS_START_HOUR) <= local.hour < int(settings.OFFHOURS_END_HOUR)


def human_recently_active() -> bool:
    """Há gente no sistema? Cache fora do ar conta como "sim": nunca barra por engano."""
    try:
        return bool(cache.get(HUMAN_KEY))
    except Exception:
        return True


def mark_human_active() -> None:
    """Marca uso humano no cache (1 escrita/min por processo); falha de cache é ignorada."""
    global _last_mark
    mono = time.monotonic()
    if mono - _last_mark < 60:
        return
    _last_mark = mono
    try:
        cache.set(HUMAN_KEY, 1, int(settings.OFFHOURS_HUMAN_GRACE_MINUTES) * 60)
    except Exception:
        return


def is_human_request(path: str, cookies: dict[str, str]) -> bool:
    """Quem navega no sistema: tem cookie de sessão e não é health, estático nem agente."""
    if path.startswith(HUMAN_IGNORED_PREFIXES):
        return False
    return bool(cookies.get(settings.SESSION_COOKIE_NAME))


def agent_gate_closed(now: datetime | None = None) -> bool:
    if not enabled():
        return False
    moment = now or current_time()
    return not in_window(moment) and not human_recently_active()


def skip_background(task_name: str, now: datetime | None = None) -> bool:
    """Fora do expediente e sem ninguém no sistema, a recuperação roda só na virada da hora."""
    if not enabled() or task_name not in THROTTLED_TASKS:
        return False
    moment = (now or current_time()).astimezone(
        ZoneInfo(getattr(settings, "OFFHOURS_TIMEZONE", "America/Sao_Paulo"))
    )
    if in_window(moment) or human_recently_active():
        return False
    return moment.minute >= 15

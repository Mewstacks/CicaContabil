"""Fila de trabalhos do escritorio (Fase 2, peca 3, D-332; D-445).

O gateway nunca fala com o banco do Dominio. Ele enfileira um trabalho (`ferramenta` e
`argumentos`, o contrato do `dominio-mcp relay-job`) e o agente do computador do escritorio,
que so faz conexao de saida, puxa so a fila do proprio escritorio, executa e devolve o envelope.

Limites, todos com teste: so as onze ferramentas do arquivo `dominio_tools.json`; argumentos
<= 16 KB e 8 niveis; ate 5 trabalhos abertos por escritorio; trabalho parado na fila por mais de
60 s ou em execucao por mais de 120 s expira; so o agente que pegou o trabalho entrega o
resultado, uma vez, com o `id` e o contrato conferidos.

D-445: a chave do escritorio desligada para tudo (nada e pego e o que estava na fila expira); as
ferramentas so aparecem para quem acessa todas as empresas (D-444) e so com um agente puxando ESTA
fila; quem espera olha uma chave de versao no cache e so vai ao banco quando ela muda (ou a cada
3 s); cada passo do trabalho vira evento de auditoria.
"""

from __future__ import annotations

import asyncio
import functools
import json
import time
from datetime import timedelta
from pathlib import Path
from typing import Any

from asgiref.sync import sync_to_async
from django.core.cache import cache
from django.db import transaction
from django.utils import timezone

from apps.audit.services import record_event
from apps.hub.controlplane import company_queryset_for_membership
from apps.hub.models import ClientCompany
from apps.intelligence.models import EdgeAgent
from apps.mcpgateway.models import McpAgentPresence, McpJob, McpSetting
from apps.organizations.models import Membership, Organization

RELAY_CONTRACT = 1
MAX_ARGUMENT_BYTES = 16 * 1024
MAX_ARGUMENT_DEPTH = 8
MAX_OPEN_JOBS = 5
MAX_ENVELOPE_BYTES = 20 * 1024
QUEUE_TTL = timedelta(seconds=60)
RUN_TTL = timedelta(seconds=120)
AGENT_ONLINE_WINDOW = timedelta(seconds=120)
CALL_TIMEOUT_SECONDS = 40  # o Dominio pode levar 30 s numa consulta; o resto e fila e rede
POLL_INTERVAL = 0.3
DB_FALLBACK_SECONDS = 3.0  # sem cache compartilhado, o banco ainda e conferido de tempos em tempos
SWEEP_EVERY_SECONDS = 15
_TOOLS_FILE = Path(__file__).with_name("dominio_tools.json")
_TERMINAL = frozenset({McpJob.Status.DONE, McpJob.Status.FAILED, McpJob.Status.EXPIRED})


class JobError(Exception):
    """Falha esperada: a mensagem vai para a pessoa, em portugues, sem detalhe interno."""


@functools.cache
def _tool_definitions() -> tuple[dict[str, Any], ...]:
    return tuple(json.loads(_TOOLS_FILE.read_text(encoding="utf-8")))


def dominio_tools() -> list[dict[str, Any]]:
    return [dict(tool) for tool in _tool_definitions()]


def dominio_tool_names() -> frozenset[str]:
    return frozenset(str(tool["name"]) for tool in _tool_definitions())


def _org_id(organization: Organization | Any) -> Any:
    """O id do escritorio (UUID), venha o objeto ou o proprio id."""
    return organization.pk if isinstance(organization, Organization) else organization


def is_enabled(organization: Organization | Any) -> bool:
    org_id = _org_id(organization)
    return McpSetting.objects.filter(organization_id=org_id, enabled=True).exists()


def sees_every_company(membership: Membership) -> bool:
    """D-444: as ferramentas do Dominio leem a carteira inteira, entao so para quem a ve inteira."""
    every = set(
        ClientCompany.objects.filter(
            organization=membership.organization, active=True
        ).values_list("pk", flat=True)
    )
    if not every:
        # sem empresa cadastrada "todas" e vazio e qualquer um passaria: so dono e administrador
        return membership.role in {Membership.Role.OWNER, Membership.Role.ADMIN}
    allowed = set(company_queryset_for_membership(membership).values_list("pk", flat=True))
    return every <= allowed


def active_agents(organization: Organization) -> Any:
    return EdgeAgent.objects.filter(organization=organization, status=EdgeAgent.Status.ACTIVE)


def relay_agents(organization: Organization) -> Any:
    """Agentes ativos que puxaram a fila do MCP nos ultimos 2 minutos."""
    since = timezone.now() - AGENT_ONLINE_WINDOW
    return active_agents(organization).filter(mcp_presence__last_claim_at__gte=since)


def agent_online(organization: Organization) -> bool:
    return bool(relay_agents(organization).exists())


def tools_visible(organization: Organization) -> bool:
    """Ferramentas do Dominio so com a chave ligada e um agente puxando esta fila."""
    return is_enabled(organization) and agent_online(organization)


def offered_to(membership: Membership) -> bool:
    return tools_visible(membership.organization) and sees_every_company(membership)


def _depth(value: Any, level: int = 0) -> int:
    if level > MAX_ARGUMENT_DEPTH:
        return level
    if isinstance(value, dict):
        return max((_depth(v, level + 1) for v in value.values()), default=level + 1)
    if isinstance(value, list):
        return max((_depth(v, level + 1) for v in value), default=level + 1)
    return level


def _version_key(org_id: Any) -> str:
    return f"mcpgateway:fila:{org_id}"


def bump(org_id: Any) -> None:
    """Avisa quem espera que a fila deste escritorio mudou (cache, nao banco)."""
    try:
        cache.set(_version_key(org_id), time.time_ns(), 600)
    except Exception:  # cache fora: quem espera cai no banco a cada 3 s
        return


def _version(org_id: Any) -> Any:
    try:
        return cache.get(_version_key(org_id))
    except Exception:
        return None


def _audit(action: str, job: McpJob, **metadata: Any) -> None:
    record_event(
        action=action,
        actor=None,
        organization=job.organization,
        target=job,
        metadata={"tool": job.tool, **metadata},
    )


def sweep(organization: Organization | Any, *, force: bool = True) -> int:
    """Expira o que ficou parado ou o que nao pode mais rodar (chave desligada).

    Sem `force`, roda no maximo a cada 15 s por escritorio (a tarefa agendada passa a cada minuto).
    """
    org_id = _org_id(organization)
    if not force:
        try:
            due = cache.add(f"mcpgateway:varredura:{org_id}", 1, SWEEP_EVERY_SECONDS)
        except Exception:  # cache fora: varre (mais banco, nunca menos seguranca)
            due = True
        if not due:
            return 0
    now = timezone.now()
    open_q = McpJob.objects.filter(organization_id=org_id)
    expired = list(
        open_q.filter(status=McpJob.Status.PENDING, created_at__lt=now - QUEUE_TTL).values_list(
            "pk", flat=True
        )
    )
    running = list(
        open_q.filter(status=McpJob.Status.CLAIMED, claimed_at__lt=now - RUN_TTL).values_list(
            "pk", flat=True
        )
    )
    switched_off = (
        []
        if is_enabled(org_id)
        else list(open_q.filter(status=McpJob.Status.PENDING).values_list("pk", flat=True))
    )
    changed = 0
    for ids, code in (
        (expired, "fila_expirada"),
        (running, "execucao_expirada"),
        (switched_off, "conector_desligado"),
    ):
        if not ids:
            continue
        for job in McpJob.objects.select_related("organization").filter(
            pk__in=ids, status__in=[McpJob.Status.PENDING, McpJob.Status.CLAIMED]
        ):
            McpJob.objects.filter(pk=job.pk, status=job.status).update(
                status=McpJob.Status.EXPIRED, error_code=code, finished_at=now
            )
            _audit("mcpgateway.job_expired", job, reason=code)
            changed += 1
    if changed:
        bump(org_id)
    return changed


def enqueue(
    *, organization: Organization, user: Any, tool: str, arguments: dict[str, Any], request: Any
) -> McpJob:
    if tool not in dominio_tool_names():
        raise JobError("Ferramenta não disponível neste conector.")
    if not is_enabled(organization):
        raise JobError("O conector MCP está desligado neste escritório.")
    encoded = json.dumps(arguments, ensure_ascii=False, separators=(",", ":"), default=str)
    if len(encoded.encode("utf-8")) > MAX_ARGUMENT_BYTES or _depth(arguments) > MAX_ARGUMENT_DEPTH:
        raise JobError("Argumentos grandes demais.")
    if not agent_online(organization):
        raise JobError(
            "O computador do escritório não está conectado. Confira o serviço no servidor."
        )
    with transaction.atomic():
        # serializa por escritorio: sem isso duas chamadas juntas furam o teto de trabalhos
        Organization.objects.select_for_update().filter(pk=organization.pk).first()
        sweep(organization)
        open_jobs = McpJob.objects.filter(
            organization=organization, status__in=[McpJob.Status.PENDING, McpJob.Status.CLAIMED]
        ).count()
        if open_jobs >= MAX_OPEN_JOBS:
            raise JobError("Há consultas demais em andamento neste escritório. Tente em instantes.")
        job = McpJob.objects.create(
            organization=organization,
            requested_by=user,
            tool=tool,
            arguments=arguments,
        )
    bump(organization.pk)
    record_event(
        action="mcpgateway.job_requested",
        actor=user,
        organization=organization,
        target=job,
        request=request,
        metadata={"tool": tool},
    )
    return job


def relay_payload(job: McpJob) -> dict[str, Any]:
    """O corpo que o agente entrega ao `relay-job`: sem campo de SQL, contrato 1."""
    return {
        "contrato": RELAY_CONTRACT,
        "id": job.id.hex,
        "ferramenta": job.tool,
        "argumentos": job.arguments,
    }


def touch_agent(agent: EdgeAgent) -> None:
    now = timezone.now()
    agent.last_seen_at = now
    agent.save(update_fields=["last_seen_at", "updated_at"])
    McpAgentPresence.objects.update_or_create(
        agent=agent, defaults={"organization_id": agent.organization_id, "last_claim_at": now}
    )


def try_claim(agent: EdgeAgent) -> McpJob | None:
    """Uma tentativa, curta e atomica; quem espera e o chamador (sem travar o processo)."""
    sweep(agent.organization, force=False)
    if not is_enabled(agent.organization):
        sweep(agent.organization)  # chave desligada: o que estava na fila expira agora
        return None
    with transaction.atomic():
        job = (
            McpJob.objects.select_for_update(skip_locked=True)
            .filter(organization=agent.organization, status=McpJob.Status.PENDING)
            .order_by("created_at")
            .first()
        )
        if job is not None:
            job.status = McpJob.Status.CLAIMED
            job.agent = agent
            job.claimed_at = timezone.now()
            job.save(update_fields=["status", "agent", "claimed_at"])
    if job is not None:
        bump(agent.organization_id)
        _audit("mcpgateway.job_claimed", job, agent=str(agent.pk))
    return job


async def claim(agent: EdgeAgent, *, wait_seconds: float = 0) -> McpJob | None:
    """Long-poll sem travar: o Hub roda em ASGI e as views sincronas dividem UMA thread por
    processo, entao a espera e `asyncio.sleep` e o banco so e lido quando a fila muda."""
    deadline = time.monotonic() + max(0.0, wait_seconds)
    await sync_to_async(touch_agent)(agent)
    seen = await sync_to_async(_version)(agent.organization_id)
    last_db = 0.0
    while True:
        now = time.monotonic()
        current = await sync_to_async(_version)(agent.organization_id)
        if last_db == 0.0 or current != seen or now - last_db >= DB_FALLBACK_SECONDS:
            seen, last_db = current, now
            job = await sync_to_async(try_claim)(agent)
            if job is not None:
                return job
        if time.monotonic() >= deadline:
            return None
        await asyncio.sleep(POLL_INTERVAL)


def finish(*, agent: EdgeAgent, job_id: str, envelope: Any) -> McpJob:
    if not isinstance(envelope, dict) or not isinstance(envelope.get("ok"), bool):
        raise JobError("Envelope inválido.")
    if len(json.dumps(envelope, default=str).encode("utf-8")) > MAX_ENVELOPE_BYTES:
        raise JobError("Envelope grande demais.")
    with transaction.atomic():
        job = (
            McpJob.objects.select_for_update()
            .select_related("organization")
            .filter(
                id=job_id,
                organization=agent.organization,
                agent=agent,
                status=McpJob.Status.CLAIMED,
            )
            .first()
        )
        if job is None:
            raise JobError("Trabalho desconhecido ou já encerrado.")
        if envelope.get("contrato") != RELAY_CONTRACT or envelope.get("id") != job.id.hex:
            raise JobError("Envelope de outro trabalho.")
        job.finished_at = timezone.now()
        if envelope["ok"]:
            body = envelope.get("resultado")
            if not isinstance(body, dict):
                raise JobError("Envelope sem resultado.")
            job.status, job.result = McpJob.Status.DONE, body
        else:
            error = envelope.get("erro")
            error = error if isinstance(error, dict) else {}
            job.status, job.result = McpJob.Status.FAILED, {"erro": error}
            job.error_code = str(error.get("codigo", "recusado"))[:64]
        job.save(update_fields=["status", "result", "error_code", "finished_at"])
    bump(job.organization_id)
    if job.status == McpJob.Status.DONE:
        _audit("mcpgateway.job_done", job)
    else:
        _audit("mcpgateway.job_failed", job, code=job.error_code)
    return job


def _refresh(job: McpJob) -> McpJob:
    job.refresh_from_db()
    return job


def _expire(job: McpJob) -> McpJob:
    changed = McpJob.objects.filter(
        pk=job.pk, status__in=[McpJob.Status.PENDING, McpJob.Status.CLAIMED]
    ).update(status=McpJob.Status.EXPIRED, error_code="sem_resposta", finished_at=timezone.now())
    job = _refresh(job)
    if changed:
        bump(job.organization_id)
        _audit("mcpgateway.job_expired", job, reason="sem_resposta")
    return job


async def await_result(job: McpJob, *, timeout: float = CALL_TIMEOUT_SECONDS) -> McpJob:
    deadline = time.monotonic() + timeout
    org_id = job.organization_id
    seen = await sync_to_async(_version)(org_id)
    last_db = 0.0
    while True:
        now = time.monotonic()
        current = await sync_to_async(_version)(org_id)
        if last_db == 0.0 or current != seen or now - last_db >= DB_FALLBACK_SECONDS:
            seen, last_db = current, now
            job = await sync_to_async(_refresh)(job)
            if job.status in _TERMINAL:
                return job
        if time.monotonic() >= deadline:
            return await sync_to_async(_expire)(job)
        await asyncio.sleep(POLL_INTERVAL)

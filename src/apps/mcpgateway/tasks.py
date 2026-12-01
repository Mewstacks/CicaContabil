"""Tarefas agendadas do conector MCP (D-445): expirar trabalhos parados e limpar o que nao serve.

- `mcpgateway.sweep_jobs` (a cada minuto): expira trabalho parado na fila ou em execucao e o que
  ficou na fila de escritorio com a chave desligada; quem espera nao precisa varrer a cada volta.
- `mcpgateway.purge` (diaria): argumentos e resultado (dado do Dominio) somem 24 h depois do fim do
  trabalho e a linha some em 30 dias; `cleartokens` do DOT; cliente cadastrado dinamicamente sem
  consentimento, token ou codigo some depois de 7 dias.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from celery import shared_task
from django.core.management import call_command
from django.db.models import Q
from django.utils import timezone
from oauth2_provider.models import (
    get_access_token_model,
    get_application_model,
    get_grant_model,
    get_refresh_token_model,
)

from apps.mcpgateway import jobs
from apps.mcpgateway.models import McpConsent, McpJob

PAYLOAD_RETENTION = timedelta(hours=24)
ROW_RETENTION = timedelta(days=30)
STALE_CLIENT_AGE = timedelta(days=7)


@shared_task(name="mcpgateway.sweep_jobs")  # type: ignore[untyped-decorator]
def sweep_jobs() -> int:
    open_orgs = (
        McpJob.objects.filter(status__in=[McpJob.Status.PENDING, McpJob.Status.CLAIMED])
        .values_list("organization_id", flat=True)
        .distinct()
    )
    return sum(jobs.sweep(org_id) for org_id in open_orgs)


def purge_jobs(now: Any = None) -> dict[str, int]:
    now = now or timezone.now()
    finished = McpJob.objects.exclude(finished_at__isnull=True)
    cleared = (
        finished.filter(finished_at__lt=now - PAYLOAD_RETENTION)
        .filter(~Q(arguments={}) | Q(result__isnull=False))
        .update(arguments={}, result=None)
    )
    _, per_model = McpJob.objects.filter(created_at__lt=now - ROW_RETENTION).delete()
    return {"limpos": cleared, "apagados": int(per_model.get(McpJob._meta.label, 0))}


def purge_stale_clients(now: Any = None) -> int:
    """Cliente do cadastro dinamico (publico, sem dono) que ninguem usou em 7 dias."""
    now = now or timezone.now()
    application = get_application_model()
    stale = (
        application.objects.filter(
            user__isnull=True,
            client_type=application.CLIENT_PUBLIC,
            created__lt=now - STALE_CLIENT_AGE,
        )
        .exclude(pk__in=McpConsent.objects.values("application_id"))
        # o DOT grava um token de gerencia do proprio cadastro (RFC 7592, sem pessoa): nao conta
        .exclude(
            pk__in=get_access_token_model()
            .objects.filter(user__isnull=False)
            .values("application_id")
        )
        .exclude(
            pk__in=get_refresh_token_model()
            .objects.filter(user__isnull=False)
            .values("application_id")
        )
        .exclude(pk__in=get_grant_model().objects.values("application_id"))
    )
    _, per_model = stale.delete()  # o token de gerencia do cadastro vai junto, em cascata
    return int(per_model.get(application._meta.label, 0))


@shared_task(name="mcpgateway.purge")  # type: ignore[untyped-decorator]
def purge() -> dict[str, int]:
    result = purge_jobs()
    call_command("cleartokens")
    result["clientes"] = purge_stale_clients()
    return result

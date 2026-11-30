"""Agent queue for the closing-month sources read from the Domínio (D-432)."""

from __future__ import annotations

import base64
import binascii
import hashlib
from typing import Any

from django.core.files.base import ContentFile
from django.db import transaction
from django.http import HttpRequest, JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.audit.services import record_event
from apps.hub.models import ClientCompany
from apps.intelligence.agent_scope import ACTIVE_PORTFOLIO_VERSION
from apps.intelligence.agent_v2 import agent_error, authenticated_agent
from apps.intelligence.dominio_sources_contract import (
    MAX_BYTES,
    VERSION,
    canonical_hash,
    contract_hash,
    strict_json,
    summary,
    validate_scope,
    validate_snapshot,
)
from apps.intelligence.models import DominioSourceCollection, EdgeAgent

AGENT_PROTOCOL_VERSION = "1.0.14"
FAILURE_CODES = {"source_changed", "source_contract", "source_unavailable"}


def _payload(request: HttpRequest, limit: int) -> dict[str, Any] | None:
    try:
        return strict_json(request.body, limit)
    except ValueError:
        return None


def _official(request: HttpRequest) -> EdgeAgent | None:
    agent = authenticated_agent(request, lock=True)
    if (
        agent is None
        or not agent.is_official
        or agent.status != EdgeAgent.Status.ACTIVE
        or not isinstance(agent.sync_scope, dict)
        or agent.sync_scope.get("version") != ACTIVE_PORTFOLIO_VERSION
    ):
        return None
    return agent


def valid_job(job: DominioSourceCollection, agent: EdgeAgent) -> bool:
    from apps.hub.dominio_source_requests import requester_allowed

    try:
        scope = validate_scope(job.scope)
    except ValueError:
        return False
    company = job.company
    return (
        job.agent_id == agent.id
        and job.organization_id == agent.organization_id
        and company.organization_id == agent.organization_id
        and company.dominio_code == str(scope["company_code"])
        and scope["kind"] == job.kind
        and str(job.id) == scope["capture_id"]
        and job.scope_revision == canonical_hash(scope)
        and job.contract_hash == contract_hash()
        and requester_allowed(company, job.requested_by)
    )


def _locked_job(job_id: str, agent: EdgeAgent) -> DominioSourceCollection | None:
    job = (
        DominioSourceCollection.objects.filter(
            pk=job_id, agent=agent, organization=agent.organization
        )
        .only("company_id")
        .first()
    )
    if job is None:
        return None
    if (
        not ClientCompany.objects.select_for_update()
        .filter(pk=job.company_id, organization_id=agent.organization_id)
        .exists()
    ):
        return None
    return (
        DominioSourceCollection.objects.select_for_update(of=("self",))
        .select_related("company", "requested_by")
        .filter(pk=job_id, agent=agent, organization=agent.organization)
        .first()
    )


@csrf_exempt
@require_POST
@transaction.atomic
def next_job(request: HttpRequest) -> JsonResponse:
    agent = _official(request)
    if agent is None:
        return agent_error("Agente não autorizado.", 401)
    if _payload(request, 1024) != {"version": AGENT_PROTOCOL_VERSION}:
        return agent_error("Versão de coleta de fontes incompatível.", 400)
    result: dict[str, Any] = {"job": None}
    queued = DominioSourceCollection.objects.filter(
        agent=agent, organization=agent.organization, state=DominioSourceCollection.State.QUEUED
    ).order_by("created_at", "id")
    for candidate in queued.iterator():
        job = _locked_job(str(candidate.pk), agent)
        if job is None or job.state != DominioSourceCollection.State.QUEUED:
            continue
        if not valid_job(job, agent):
            # A request whose requester lost access or whose contract changed never runs.
            job.state = DominioSourceCollection.State.REVIEW
            job.error_code = "scope_invalid"
            job.save(update_fields=["state", "error_code", "updated_at"])
            continue
        if job.claimed_at is None:
            job.claimed_at = timezone.now()
            job.save(update_fields=["claimed_at", "updated_at"])
        result["job"] = {
            "id": str(job.id),
            "version": VERSION,
            "scope": job.scope,
            "scope_revision": job.scope_revision,
            "contract_hash": job.contract_hash,
        }
        break
    response = JsonResponse(result)
    response["Cache-Control"] = "no-store"
    return response


@csrf_exempt
@require_POST
@transaction.atomic
def complete_job(request: HttpRequest, job_id: str) -> JsonResponse:
    agent = _official(request)
    if agent is None:
        return agent_error("Agente não autorizado.", 401)
    payload = _payload(request, (MAX_BYTES + 2) // 3 * 4 + 4096)
    if payload is None or set(payload) != {
        "scope_revision",
        "contract_hash",
        "content_sha256",
        "content_base64",
    }:
        return agent_error("Fonte do Domínio inválida.", 400)
    job = _locked_job(job_id, agent)
    if job is None:
        return agent_error("Coleta não encontrada.", 404)
    if (
        not valid_job(job, agent)
        or payload["scope_revision"] != job.scope_revision
        or payload["contract_hash"] != job.contract_hash
    ):
        return agent_error("Escopo ou contrato da coleta incompatível.", 409)
    try:
        encoded = payload["content_base64"]
        if not isinstance(encoded, str) or len(encoded) > (MAX_BYTES + 2) // 3 * 4:
            raise ValueError
        content = base64.b64decode(encoded, validate=True)
        digest = hashlib.sha256(content).hexdigest()
        if digest != payload["content_sha256"]:
            raise ValueError
        snapshot = validate_snapshot(content, job.scope)
    except (ValueError, TypeError, binascii.Error):
        return agent_error("Fonte fora do contrato.", 400)
    if job.state != DominioSourceCollection.State.QUEUED:
        if job.state == DominioSourceCollection.State.CAPTURED and job.content_hash == digest:
            return JsonResponse({"state": job.state, "result": job.result})
        return agent_error("Coleta encerrada ou divergente.", 409)
    job.content.save(f"dominio-fontes-{job.id}.json", ContentFile(content), save=False)
    try:
        job.content_hash = digest
        job.size_bytes = len(content)
        job.state = DominioSourceCollection.State.CAPTURED
        job.completed_at = timezone.now()
        job.error_code = ""
        job.result = summary(snapshot)
        job.save(
            update_fields=[
                "content",
                "content_hash",
                "size_bytes",
                "state",
                "completed_at",
                "error_code",
                "result",
                "updated_at",
            ]
        )
        record_event(
            action="intelligence.dominio_source_captured",
            organization=agent.organization,
            actor=job.requested_by,
            target=job,
            request=request,
            metadata={
                "kind": job.kind,
                "content_hash": digest,
                "scope_revision": job.scope_revision,
            },
        )
    except Exception:
        job.content.delete(save=False)
        raise
    return JsonResponse({"state": job.state, "result": job.result})


@csrf_exempt
@require_POST
@transaction.atomic
def fail_job(request: HttpRequest, job_id: str) -> JsonResponse:
    agent = _official(request)
    if agent is None:
        return agent_error("Agente não autorizado.", 401)
    payload = _payload(request, 2048)
    if (
        payload is None
        or set(payload) != {"scope_revision", "contract_hash", "code"}
        or payload["code"] not in FAILURE_CODES
    ):
        return agent_error("Diagnóstico de coleta inválido.", 400)
    job = _locked_job(job_id, agent)
    if job is None:
        return agent_error("Coleta não encontrada.", 404)
    if (
        payload["scope_revision"] != job.scope_revision
        or payload["contract_hash"] != job.contract_hash
    ):
        return agent_error("Escopo ou contrato da coleta incompatível.", 409)
    if job.state == DominioSourceCollection.State.QUEUED:
        job.error_code = payload["code"]
        job.state = (
            DominioSourceCollection.State.REVIEW
            if payload["code"] == "source_contract"
            else DominioSourceCollection.State.FAILED
        )
        job.completed_at = timezone.now()
        job.save(update_fields=["error_code", "state", "completed_at", "updated_at"])
    return JsonResponse({"state": job.state})

"""Requests and reading of the month-close sources the agent brings from the Domínio (D-432)."""

from __future__ import annotations

import hashlib
import re
from datetime import date
from typing import Any, cast
from uuid import uuid4

from django.core.exceptions import PermissionDenied
from django.db import transaction

from apps.accounts.models import User
from apps.audit.services import record_event
from apps.hub.models import ClientCompany
from apps.hub.title_requests import authorize_title_company
from apps.intelligence import dominio_notes_contract as notes_contract
from apps.intelligence import dominio_settlements_contract as settlements_contract
from apps.intelligence.agent_scope import ACTIVE_PORTFOLIO_VERSION
from apps.intelligence.dominio_sources import contract_for
from apps.intelligence.dominio_sources_contract import build_scope, canonical_hash
from apps.intelligence.models import DominioSourceCollection, EdgeAgent

Kind = DominioSourceCollection.Kind
State = DominioSourceCollection.State


class SourceRequestError(ValueError):
    pass


def requester_allowed(company: ClientCompany, actor: User) -> bool:
    try:
        authorize_title_company(company, actor)
    except PermissionDenied:
        return False
    return True


def _code(company: ClientCompany) -> int:
    value = company.dominio_code
    if (
        not isinstance(value, str)
        or not re.fullmatch(r"[1-9][0-9]{0,9}", value)
        or int(value) > 2_147_483_647
    ):
        raise SourceRequestError(f"Confira o código da empresa {company.name} no Domínio.")
    return int(value)


def _next_month(value: date) -> date:
    return date(value.year + value.month // 12, value.month % 12 + 1, 1)


def planned_jobs(month: date) -> list[tuple[str, date, date]]:
    """(kind, reference month, scope month) for one month close.

    The opening position is the one at the end of the previous month (cut = first day of the
    month); the reference position closes the month (cut = first day of the next month).
    D-476: the settlements of the month come with the title positions.
    D-500: so do the notes posted in the month (agent 1.0.16).
    """
    month = date(month.year, month.month, 1)
    return [
        (Kind.STATEMENT, month, month),
        (Kind.TITLE_POSITION, month, month),
        (Kind.TITLE_POSITION, _next_month(month), _next_month(month)),
        (Kind.SETTLEMENTS, month, month),
        (Kind.ISSUED_NOTES, month, month),
    ]


def _scope(*, capture_id: str, company_code: int, kind: str, month: date) -> dict[str, Any]:
    if kind == Kind.SETTLEMENTS:
        return settlements_contract.build_scope(
            capture_id=capture_id, company_code=company_code, month=month
        )
    if kind == Kind.ISSUED_NOTES:
        return notes_contract.build_scope(
            capture_id=capture_id, company_code=company_code, month=month
        )
    return build_scope(capture_id=capture_id, company_code=company_code, kind=kind, month=month)


def _official_agent(organization: Any) -> EdgeAgent:
    agent = (
        EdgeAgent.objects.select_for_update()
        .filter(organization=organization, is_official=True, status="active")
        .first()
    )
    if (
        agent is None
        or not isinstance(agent.sync_scope, dict)
        or agent.sync_scope.get("version") != ACTIVE_PORTFOLIO_VERSION
    ):
        raise SourceRequestError(
            "Ative o agente oficial da carteira para buscar as fontes do Domínio."
        )
    return agent


def _reusable(job: DominioSourceCollection, *, refresh: bool) -> bool:
    """D-444: waiting jobs are always reused; a received one only without `refresh`, and never a
    statement capture in which the Domínio had no statement at all."""
    if job.state == State.QUEUED:
        return True
    if refresh:
        return False
    return not (job.kind == Kind.STATEMENT and not (job.result or {}).get("statements"))


@transaction.atomic
def request_month_sources(
    *,
    company: ClientCompany,
    actor: User,
    month: date,
    request: Any = None,
    refresh: bool = False,
    kinds: frozenset[str] | None = None,
    only: set[tuple[str, date]] | None = None,
    background: bool = False,
) -> list[DominioSourceCollection]:
    """Queue what is missing for the month; a source already received or waiting is reused
    (D-432), except an empty statement or, with `refresh`, anything already received (D-444).
    `kinds` limits the request to some sources (D-448: only the statement is asked again); `only`
    names the exact (kind, reference month) pairs of an automatic request (D-530). `background`
    requests leave the queue after the others; one that somebody asks for is promoted (D-531)."""
    authorize_title_company(company, actor)
    if type(month) is not date or month < date(2026, 1, 1):
        raise SourceRequestError("Escolha uma competência a partir de janeiro de 2026.")
    company = ClientCompany.objects.select_for_update().get(pk=company.pk)
    agent = _official_agent(company.organization)
    code = _code(company)
    jobs: list[DominioSourceCollection] = []
    created: list[DominioSourceCollection] = []
    for kind, reference, scope_month in planned_jobs(month):
        if kinds is not None and kind not in kinds:
            continue
        if only is not None and (str(kind), reference) not in only:
            continue
        retained_hash = contract_for(kind).contract_hash()
        current = (
            DominioSourceCollection.objects.filter(
                organization=company.organization,
                company=company,
                kind=kind,
                reference_month=reference,
                contract_hash=retained_hash,
                state__in=[State.QUEUED, State.CAPTURED],
            )
            .order_by("-created_at")
            .first()
        )
        if current is not None and _reusable(current, refresh=refresh):
            if current.background and not background and current.state == State.QUEUED:
                current.background = False
                current.save(update_fields=["background", "updated_at"])
            jobs.append(current)
            continue
        identifier = uuid4()
        scope = _scope(capture_id=str(identifier), company_code=code, kind=kind, month=scope_month)
        job = DominioSourceCollection.objects.create(
            pk=identifier,
            organization=company.organization,
            company=company,
            agent=agent,
            requested_by=actor,
            kind=kind,
            reference_month=reference,
            scope=scope,
            scope_revision=canonical_hash(scope),
            contract_hash=retained_hash,
            background=background,
        )
        jobs.append(job)
        created.append(job)
    if created:
        record_event(
            action="hub.reconciliation.dominio_sources_requested",
            actor=actor,
            organization=company.organization,
            target=created[0],
            request=request,
            metadata={
                "company_id": str(company.pk),
                "month": month.isoformat(),
                "jobs": [str(job.pk) for job in created],
                "refresh": refresh,
                "automatic": only is not None,
            },
        )
    return jobs


def month_sources(company: ClientCompany, month: date) -> dict[str, DominioSourceCollection | None]:
    """Latest collection of each source needed for the month close, any state.

    D-530: a received title position stays valid while a newer one waits or fails."""
    month = date(month.year, month.month, 1)
    wanted = {
        "statement": (Kind.STATEMENT, month),
        "opening_position": (Kind.TITLE_POSITION, month),
        "closing_position": (Kind.TITLE_POSITION, _next_month(month)),
    }
    result: dict[str, DominioSourceCollection | None] = {}
    for label, (kind, reference) in wanted.items():
        result[label] = _latest(company, reference, kind, received=kind != Kind.STATEMENT)
    return result


def positions_pending(company: ClientCompany, month: date) -> str:
    """D-530: "queued" se há leitura nova da posição ou das baixas a caminho; "failed" se a última
    tentativa de alguma não deu certo; vazio se a mais recente de cada uma já chegou."""
    states = set()
    for kind, reference, _scope_month in planned_jobs(month):
        if kind in {Kind.TITLE_POSITION, Kind.SETTLEMENTS}:
            job = _latest(company, reference, kind, received=False)
            if job is not None:
                states.add(job.state)
    if State.QUEUED in states:
        return "queued"
    return "failed" if states & {State.FAILED, State.REVIEW} else ""


def month_settlements(company: ClientCompany, month: date) -> DominioSourceCollection | None:
    """Latest settlements collection of the month (D-476); a received one first (D-530)."""
    return _latest(company, month, Kind.SETTLEMENTS)


def month_issued_notes(company: ClientCompany, month: date) -> DominioSourceCollection | None:
    """Latest collection of the notes posted in the month (D-500); a received one first (D-530)."""
    return _latest(company, month, Kind.ISSUED_NOTES)


def _latest(
    company: ClientCompany, month: date, kind: str, *, received: bool = True
) -> DominioSourceCollection | None:
    jobs = DominioSourceCollection.objects.filter(
        organization=company.organization,
        company=company,
        kind=kind,
        reference_month=date(month.year, month.month, 1),
    ).order_by("-created_at")
    captured = jobs.filter(state=State.CAPTURED).first() if received else None
    return captured or jobs.first()


def latest_captured_statement(
    company: ClientCompany, month: date
) -> DominioSourceCollection | None:
    """Latest received statement collection of the month (D-448), even while a newer one waits."""
    return (
        DominioSourceCollection.objects.filter(
            organization=company.organization,
            company=company,
            kind=Kind.STATEMENT,
            reference_month=date(month.year, month.month, 1),
            state=State.CAPTURED,
        )
        .order_by("-completed_at", "-created_at")
        .first()
    )


def load_snapshot(job: DominioSourceCollection) -> dict[str, Any]:
    """Re-validate the private file against its hash and contract before any use."""
    if job.state != State.CAPTURED or not job.content:
        raise SourceRequestError("A fonte do Domínio ainda não foi recebida.")
    with job.content.open("rb") as stream:
        content = stream.read(job.size_bytes + 1)
    if len(content) != job.size_bytes or hashlib.sha256(content).hexdigest() != job.content_hash:
        raise SourceRequestError("A fonte do Domínio recebida não confere; peça de novo.")
    try:
        return cast(dict[str, Any], contract_for(job.kind).validate_snapshot(content, job.scope))
    except ValueError:
        raise SourceRequestError("A fonte do Domínio recebida não confere; peça de novo.") from None

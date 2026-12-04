"""D-453: empresas novas entram sozinhas no ciclo quando o Domínio tiver extrato importado.

A partir do dia 16, pede ao agente o extrato da competência anterior das empresas do escritório em
uso direto que ainda não têm conta no ciclo (D-446/D-450) nem conta vinculada ao Razão, uma vez por
empresa e competência e no máximo `BATCH` por passagem. Quando a coleta chega com itens, cada conta
contábil com extrato é vinculada pelo caminho da D-446; o ciclo da D-448 assume a conta depois.
Nada é escrito no Domínio.
"""

from __future__ import annotations

import logging
import re
from collections import Counter
from datetime import date, timedelta
from typing import Any

from django.db.models import Q
from django.utils import timezone

from apps.hub.models import ClientCompany, FinancialAccount, ReconciliationLedgerMapping

logger = logging.getLogger(__name__)

START_DAY = 16
BATCH = 20
CODE = re.compile(r"[1-9][0-9]{0,9}")


def discovery_month(today: date) -> date | None:
    """Competência anterior, só a partir do dia 16 (D-453 item 2)."""
    if today.day < START_DAY:
        return None
    return (date(today.year, today.month, 1) - timedelta(days=1)).replace(day=1)


def candidates(office: Any) -> list[ClientCompany]:
    """Empresas ativas, com código, sem conta no ciclo e sem conta vinculada ao Razão."""
    taken = set(
        FinancialAccount.objects.filter(organization=office, active=True)
        .filter(
            Q(account_reference__startswith="dominio-extrato:")
            | Q(dominio_statement_from__isnull=False)
            | Q(ledger_mapping__isnull=False)
        )
        .values_list("company_id", flat=True)
    )
    return [
        company
        for company in ClientCompany.objects.filter(organization=office, active=True).order_by(
            "dominio_code", "pk"
        )
        if company.pk not in taken and CODE.fullmatch(company.dominio_code or "")
    ]


def office_actor(office: Any) -> Any:
    """Quem revisou por último um vínculo de conta do ciclo no escritório (D-453 item 5)."""
    mapping = (
        ReconciliationLedgerMapping.objects.filter(
            organization=office, financial_account__active=True
        )
        .filter(
            Q(financial_account__account_reference__startswith="dominio-extrato:")
            | Q(financial_account__dominio_statement_from__isnull=False)
        )
        .select_related("reviewed_by")
        .order_by("-reviewed_at")
        .first()
    )
    return mapping.reviewed_by if mapping is not None else None


def _accounts_with_items(job: Any) -> list[int]:
    from apps.hub.dominio_source_requests import load_snapshot

    if not (job.result or {}).get("items"):
        return []
    queries = load_snapshot(job)["queries"]
    by_statement = {
        row["statement_id"]: int(row["account_code"]) for row in queries["statement_headers"]
    }
    counts = Counter(
        by_statement[row["statement_id"]]
        for row in queries["statement_items"]
        if row["statement_id"] in by_statement
    )
    return sorted(code for code, total in counts.items() if total > 0)


def _link(
    office: Any, company: ClientCompany, job: Any, month: date, actor: Any
) -> tuple[list[str], list[str]]:
    """Contas vinculadas agora e contas com extrato que ficaram de fora (plano ou revisão)."""
    from apps.hub.account_auto_link import AutoLinkError
    from apps.hub.dominio_statement_link import link_from_dominio_statement

    linked: list[str] = []
    refused: list[str] = []
    for code in _accounts_with_items(job):
        try:
            link_from_dominio_statement(
                office=office,
                company=company,
                account_code=code,
                months=[month.strftime("%Y-%m")],
                actor=actor,
                authorized_companies=ClientCompany.objects.filter(organization=office),
            )
        except AutoLinkError as exc:
            logger.warning(
                "Descoberta D-453: empresa %s conta %s fora do vínculo (%s)",
                company.dominio_code,
                code,
                exc,
            )
            refused.append(f"{company.dominio_code}/{code}")
            continue
        linked.append(f"{company.dominio_code}/{code}")
    return linked, refused


def run_discovery(office: Any, month: date, *, actor: Any, limit: int = BATCH) -> dict[str, Any]:
    """Uma passagem: vincula o que já chegou com extrato e pede o que falta, até `limit`."""
    from apps.hub.dominio_source_requests import (
        SourceRequestError,
        latest_captured_statement,
        request_month_sources,
    )
    from apps.intelligence.models import DominioSourceCollection

    report: dict[str, Any] = {
        "pedidos": 0,
        "vinculadas": [],
        "fora_do_vinculo": [],
        "sem_extrato": 0,
        "aguardando": 0,
    }
    for company in candidates(office):
        try:
            captured = latest_captured_statement(company, month)
            if captured is not None:
                linked, refused = _link(office, company, captured, month, actor)
                report["vinculadas"] += linked
                report["fora_do_vinculo"] += refused
                if not linked and not refused:
                    report["sem_extrato"] += 1
                continue
            asked = DominioSourceCollection.objects.filter(
                organization=office,
                company=company,
                kind=DominioSourceCollection.Kind.STATEMENT,
                reference_month=month,
            )
            if asked.exists():
                if asked.filter(state=DominioSourceCollection.State.QUEUED).exists():
                    report["aguardando"] += 1
                continue  # uma vez por empresa e competência (D-453 item 2)
            if report["pedidos"] >= limit:
                continue
            request_month_sources(
                company=company,
                actor=actor,
                month=month,
                kinds=frozenset({DominioSourceCollection.Kind.STATEMENT}),
            )
            report["pedidos"] += 1
        except SourceRequestError as exc:
            logger.warning(
                "Descoberta D-453: empresa %s sem pedido (%s)", company.dominio_code, exc
            )
        except Exception:
            logger.exception("Descoberta D-453 falhou na empresa %s", company.dominio_code)
    return report


def run_all(today: date | None = None) -> list[dict[str, Any]]:
    """Todas as passagens do dia para os escritórios em uso direto; nunca levanta."""
    from apps.hub.direct_use import direct_use_enabled
    from apps.organizations.models import Organization

    today = today or timezone.localdate()
    month = discovery_month(today)
    if month is None:
        return []
    reports = []
    for office in Organization.objects.filter(is_active=True, is_demo=False):
        if not direct_use_enabled(office):
            continue
        actor = office_actor(office)
        if actor is None:
            continue
        try:
            report = run_discovery(office, month, actor=actor)
        except Exception:
            logger.exception("Descoberta D-453 falhou no escritório %s", office.pk)
            continue
        logger.info("Descoberta D-453 (%s) no escritório %s: %s", month, office.pk, report)
        reports.append({"escritorio": str(office.pk), "competencia": month.isoformat(), **report})
    return reports

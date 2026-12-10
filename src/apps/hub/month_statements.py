"""D-493/D-494: quadro “Extratos importados no mês” do passo 1 da linha do tempo.

Lista todos os extratos da empresa com movimento na competência, de todas as contas, para a
contadora ver o que já entrou antes de cruzar os documentos. O extrato do banco prevalece
(D-494): os itens lidos do Domínio substituídos por ele aparecem como tal.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from django.db.models import Count, Max, Min, Q
from django.urls import reverse

from apps.hub.models import NormalizedMovement, ReconciliationSourceFile


def _month_end(month: date) -> date:
    following = date(month.year + month.month // 12, month.month % 12 + 1, 1)
    return following - timedelta(days=1)


def _is_dominio(source: ReconciliationSourceFile) -> bool:
    return source.original_filename.startswith("dominio-extrato-")


def month_statements(source: ReconciliationSourceFile, month: date | None) -> list[dict[str, Any]]:
    from apps.hub.templatetags.statement_labels import nome_extrato

    if month is None:
        return []
    ignored = NormalizedMovement.ReviewState.IGNORED
    rows = (
        NormalizedMovement.objects.filter(
            organization_id=source.organization_id,
            company_id=source.company_id,
            occurred_on__gte=month,
            occurred_on__lte=_month_end(month),
        )
        .values("source_file_id")
        .annotate(
            first=Min("occurred_on"),
            last=Max("occurred_on"),
            total=Count("id"),
            ignored=Count("id", filter=Q(review_state=ignored)),
        )
    )
    stats = {str(row["source_file_id"]): row for row in rows}
    files = (
        ReconciliationSourceFile.objects.filter(pk__in=list(stats))
        .select_related("financial_account")
        .order_by("financial_account__name", "-created_at")
    )
    result: list[dict[str, Any]] = []
    for item in files:
        row = stats[str(item.pk)]
        active = row["total"] - row["ignored"]
        dominio = _is_dominio(item)
        result.append(
            {
                "account": getattr(item.financial_account, "name", "") or "Sem conta",
                "file": nome_extrato(item.original_filename),
                "origin": "Lido do Domínio (conferência)" if dominio else "Arquivo do banco",
                "is_dominio": dominio,
                "first": row["first"],
                "last": row["last"],
                "count": active,
                "ignored": row["ignored"],
                "replaced": dominio and active == 0,
                "current": item.pk == source.pk,
                "href": reverse("hub:reconciliation-source-review", args=[item.pk]),
            }
        )
    return result

"""D-456: contas com extrato enviado à mão (OFX ou PDF) têm o Razão relido sozinho.

O OFX enviado pela tela pede o Razão dos meses dele uma vez, no envio (D-386/D-396); o PDF não pede.
Aqui, na passagem do ciclo do extrato do Domínio (D-448), a conta fora desse ciclo pede o Razão,
no máximo uma vez por dia por competência, dos meses em que tem movimento do extrato: a janela da
D-448, os meses com item em aberto (D-451) e o mês cujo Razão nunca foi pedido. Nada de extrato é
pedido nem importado; o Razão que chega segue o processamento de sempre. Nada é escrito no Domínio.
"""

from __future__ import annotations

import logging
from datetime import date, datetime
from typing import Any

from django.db import transaction
from django.utils import timezone

from apps.hub.models import FinancialAccount, NormalizedMovement

logger = logging.getLogger(__name__)


def _statement_movements(account: FinancialAccount) -> Any:
    from apps.hub.dominio_statement_cycle import FIRST_MONTH

    return (
        NormalizedMovement.objects.filter(
            financial_account=account,
            source_file__origin="bank_statement",
            occurred_on__gte=FIRST_MONTH,
        )
        .exclude(amount_cents=0)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
    )


def manual_accounts() -> list[FinancialAccount]:
    """Contas com conta contábil e vínculo ao Razão, fora do ciclo do Domínio, em uso direto."""
    from apps.hub.direct_use import direct_use_enabled
    from apps.hub.dominio_statement_cycle import _in_cycle

    candidates = (
        FinancialAccount.objects.filter(active=True, ledger_mapping__isnull=False)
        .exclude(ledger_code="")
        .exclude(_in_cycle())
        .select_related("company", "organization")
        .order_by("company__dominio_code", "ledger_code")
    )
    return [
        account
        for account in candidates
        if direct_use_enabled(account.organization) and _statement_movements(account).exists()
    ]


def statement_months(account: FinancialAccount) -> list[date]:
    return sorted(_statement_movements(account).dates("occurred_on", "month"))


def _ever_requested(account: FinancialAccount, month: date) -> bool:
    from apps.intelligence.models import NativeLedgerCollection

    return (
        NativeLedgerCollection.objects.filter(
            financial_account=account, scope__period_start=month.isoformat()
        )
        .exclude(state=NativeLedgerCollection.State.FAILED)
        .exists()
    )


def run_manual_account(account: FinancialAccount, *, now: datetime | None = None) -> dict[str, Any]:
    """Uma passagem na conta com extrato enviado à mão; devolve o que fez por competência."""
    from apps.hub.dominio_statement_cycle import (
        _actor,
        _request_ledger,
        open_item_months,
        window_months,
    )
    from apps.hub.ledger_requests import _mapping_month_allowed

    now = now or timezone.now()
    today = timezone.localdate(now)
    actor = _actor(account)
    if actor is None:
        return {"conta": "sem responsável pelo vínculo"}
    window = set(window_months(today))
    open_months = set(open_item_months(account, today))
    current = date(today.year, today.month, 1)
    report: dict[str, Any] = {}
    for month in statement_months(account):
        if month > current:
            continue
        if month in window:
            reason = "competência da janela"
        elif month in open_months:
            reason = "itens em aberto"
        elif not _ever_requested(account, month):
            reason = "Razão nunca pedido"
        else:
            continue
        label = month.strftime("%Y-%m")
        if not _mapping_month_allowed(account, label):
            report[label] = {"Razão": "vínculo do mês pendente", "motivo": reason}
            continue
        with transaction.atomic():
            report[label] = {
                "Razão": _request_ledger(account, actor, month, today),
                "motivo": reason,
            }
    return report


def run_manual_account_safely(account_id: Any) -> dict[str, Any]:
    """Nunca levanta: a falha de uma conta fica no log e não para as outras."""
    try:
        account = FinancialAccount.objects.select_related("company", "organization").get(
            pk=account_id, active=True
        )
        report = run_manual_account(account)
    except Exception:
        logger.exception("Razão do extrato enviado à mão (D-456) falhou na conta %s", account_id)
        return {"erro": True}
    logger.info("Razão do extrato enviado à mão (D-456) na conta %s: %s", account_id, report)
    return report

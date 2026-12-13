"""D-493/D-494: quadro “Extratos importados no mês” do passo 1 da linha do tempo.

Lista todos os extratos da empresa com movimento na competência, de todas as contas, para a
contadora ver o que já entrou antes de cruzar os documentos. O extrato do banco prevalece
(D-494): os itens lidos do Domínio substituídos por ele aparecem como tal.

D-498: cada extrato mostra o saldo inicial e final do mês quando o arquivo traz saldo (OFX com
saldo final, PDF com saldo por linha, aba de caixa com saldo anterior) e diz se os movimentos
fecham a diferença; “Retirar do mês” ignora os movimentos do arquivo no mês (reversível, nada é
apagado) e “Substituir” retira e abre o envio na mesma conta.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from django.core.cache import cache
from django.db import transaction
from django.db.models import Count, Max, Min, Q, Sum
from django.urls import reverse

from apps.hub.models import JournalEntry, NormalizedMovement, ReconciliationSourceFile

REMOVED_FROM_MONTH = "removed_from_month"
BALANCE_CACHE_SECONDS = 6 * 3600


class StatementActionError(Exception):
    """Ação do quadro recusada, com a mensagem para a contadora."""


def _month_end(month: date) -> date:
    following = date(month.year + month.month // 12, month.month % 12 + 1, 1)
    return following - timedelta(days=1)


def _is_dominio(source: ReconciliationSourceFile) -> bool:
    return source.original_filename.startswith("dominio-extrato-")


def _month_movements(item: ReconciliationSourceFile, month: date) -> Any:
    return NormalizedMovement.objects.filter(
        organization_id=item.organization_id,
        source_file=item,
        occurred_on__gte=month,
        occurred_on__lte=_month_end(month),
    )


def _reported(movements: list[NormalizedMovement]) -> tuple[int, int] | None:
    """Saldo por linha (PDF do Sicredi, da CEF, da aplicação): antes do 1º e depois do último."""

    def order(movement: NormalizedMovement) -> tuple[Any, ...]:
        reference = movement.source_reference or {}
        return (
            movement.occurred_on,
            int(reference.get("page") or 0),
            int(reference.get("line") or reference.get("row") or 0),
        )

    rows = sorted(movements, key=order)
    balances = [(m.source_reference or {}).get("reported_balance_cents") for m in rows]
    if not rows or any(not isinstance(value, int) for value in balances):
        return None
    return int(balances[0]) - rows[0].amount_cents, int(balances[-1])


def _ofx(item: ReconciliationSourceFile, month: date) -> tuple[int, int] | None:
    from apps.hub.reconciliation import read_ofx_statement_balance
    from apps.hub.reconciliation_service import _source_bytes

    balance = read_ofx_statement_balance(_source_bytes(item))
    # D-502 item 2: o Sicredi exporta LEDGERBAL 0,00; saldo zero é tratado como não informado.
    if balance is None or balance.balance_cents == 0:
        return None
    start = max(month, balance.period_start)
    end = min(_month_end(month), balance.as_of)
    return balance.balances_for(start, end)


def _cash_tab(item: ReconciliationSourceFile, month: date) -> tuple[int, int] | None:
    from apps.hub.multisource.client_cashbook import read_client_cashbook_xlsx
    from apps.hub.multisource.common import MultisourceError
    from apps.hub.reconciliation_service import _source_bytes, cashbook_tab_for

    if item.financial_account is None:
        return None
    try:
        cashbook = read_client_cashbook_xlsx(_source_bytes(item))
        sheet = cashbook.sheet(
            cashbook_tab_for(item.financial_account.name, [s.name for s in cashbook.sheets])
        )
    except (MultisourceError, ValueError, KeyError, TypeError):
        return None
    opening = sheet.opening_cents + sum(
        line.amount_cents for line in sheet.lines if line.occurred_on < month
    )
    inside = sum(
        line.amount_cents for line in sheet.lines if month <= line.occurred_on <= _month_end(month)
    )
    return opening, opening + inside


def statement_balances(
    item: ReconciliationSourceFile, month: date, movements: list[NormalizedMovement]
) -> tuple[int, int] | None:
    """Saldo inicial e final do mês segundo o próprio arquivo; None quando ele não informa."""
    from apps.hub.reconciliation_service import CASHBOOK_TAB_LAYOUT

    if item.kind == ReconciliationSourceFile.Kind.OFX:
        key = f"hub:month-statement-balance:v2:{item.content_hash}:{month:%Y-%m}"
        cached = cache.get(key)
        if cached is None:
            try:
                found = _ofx(item, month)
            except Exception:  # arquivo ilegível não derruba o quadro
                found = None
            cached = list(found) if found else []
            cache.set(key, cached, BALANCE_CACHE_SECONDS)
        return (int(cached[0]), int(cached[1])) if cached else None
    reported = _reported(movements)
    if reported is not None:
        return reported
    layouts = {(m.source_reference or {}).get("layout") for m in movements}
    if CASHBOOK_TAB_LAYOUT in layouts:
        key = (
            f"hub:month-statement-balance:{item.content_hash}:"
            f"{item.financial_account_id}:{month:%Y-%m}"
        )
        cached = cache.get(key)
        if cached is None:
            found = _cash_tab(item, month)
            cached = list(found) if found else []
            cache.set(key, cached, BALANCE_CACHE_SECONDS)
        return (int(cached[0]), int(cached[1])) if cached else None
    return None


def _origin(item: ReconciliationSourceFile, dominio: bool) -> str:
    if dominio:
        return "Lido do Domínio (conferência)"
    if item.original_filename.lower().endswith((".xlsx", ".xls")):
        return "Planilha da cliente"  # D-502 item 3
    return "Arquivo do banco"


def _money(cents: int) -> str:
    text = f"{abs(cents) / 100:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"-{text}" if cents < 0 else text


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
            removed=Count(
                "id",
                filter=Q(
                    review_state=ignored,
                    confidence_details__ignored_reason=REMOVED_FROM_MONTH,
                ),
            ),
            net=Sum("amount_cents"),
        )
    )
    stats = {str(row["source_file_id"]): row for row in rows}
    files = (
        ReconciliationSourceFile.objects.filter(pk__in=list(stats))
        .select_related("financial_account")
        .order_by("financial_account__name", "-created_at")
    )
    upload = reverse("hub:reconciliation")
    result: list[dict[str, Any]] = []
    for item in files:
        row = stats[str(item.pk)]
        active = row["total"] - row["ignored"]
        dominio = _is_dominio(item)
        removed = bool(row["removed"]) and active == 0
        balances = None
        if not dominio:
            balances = statement_balances(item, month, list(_month_movements(item, month)))
        checked = None
        if balances is not None:
            checked = balances[1] - balances[0] == int(row["net"] or 0)
        account_id = item.financial_account_id
        result.append(
            {
                "id": str(item.pk),
                "account": getattr(item.financial_account, "name", "") or "Sem conta",
                "file": nome_extrato(item.original_filename),
                "origin": _origin(item, dominio),
                "is_dominio": dominio,
                "first": row["first"],
                "last": row["last"],
                "count": active,
                "ignored": row["ignored"],
                "replaced": dominio and active == 0 and not removed,
                "removed": removed,
                "current": item.pk == source.pk,
                "href": reverse("hub:reconciliation-source-review", args=[item.pk]),
                "opening": _money(balances[0]) if balances else "",
                "closing": _money(balances[1]) if balances else "",
                "balance_checked": checked,
                "can_remove": not dominio and active > 0,
                "can_restore": removed,
                "replace_href": (
                    f"{upload}?open_upload=1&upload_company={item.company_id}"
                    + (f"&upload_account={account_id}" if account_id else "")
                ),
            }
        )
    return result


def _statement(source: ReconciliationSourceFile, statement_id: str) -> ReconciliationSourceFile:
    item = (
        ReconciliationSourceFile.objects.filter(
            organization_id=source.organization_id,
            company_id=source.company_id,
            origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
            pk=statement_id,
        )
        .select_related("financial_account")
        .first()
    )
    if item is None or _is_dominio(item):
        raise StatementActionError("Extrato não encontrado nesta empresa.")
    return item


@transaction.atomic
def remove_from_month(
    source: ReconciliationSourceFile, statement_id: str, month: date
) -> tuple[ReconciliationSourceFile, int]:
    """Ignora os movimentos do extrato no mês, guardando o estado anterior. Recusa se algum já
    tem lançamento da CICA. Os itens do Domínio que ele tinha substituído (D-494) voltam."""
    item = _statement(source, statement_id)
    movements = list(
        _month_movements(item, month)
        .select_for_update()
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
    )
    if not movements:
        raise StatementActionError("Este extrato não tem movimentos ativos no mês.")
    posted = (
        JournalEntry.objects.filter(movement__in=movements)
        .exclude(state=JournalEntry.State.INVALID)
        .count()
    )
    if posted:
        raise StatementActionError(
            f"{posted} movimento(s) deste extrato já têm lançamento da CICA. Desfaça esses "
            "lançamentos antes de retirar o extrato; nada mudou."
        )
    for movement in movements:
        movement.confidence_details = {
            **(movement.confidence_details or {}),
            "ignored_reason": REMOVED_FROM_MONTH,
            "previous_review_state": movement.review_state,
        }
        movement.review_state = NormalizedMovement.ReviewState.IGNORED
        movement.save(update_fields=["review_state", "confidence_details", "updated_at"])
    _restore_replaced(item, month)
    return item, len(movements)


def _restore_replaced(item: ReconciliationSourceFile, month: date) -> None:
    from apps.hub.reconciliation_service import REPLACED_BY_BANK_FILE

    if item.financial_account_id is None:
        return
    for movement in NormalizedMovement.objects.select_for_update().filter(
        organization_id=item.organization_id,
        financial_account_id=item.financial_account_id,
        review_state=NormalizedMovement.ReviewState.IGNORED,
        occurred_on__gte=month,
        occurred_on__lte=_month_end(month),
        confidence_details__ignored_reason=REPLACED_BY_BANK_FILE,
        confidence_details__replaced_by_file=item.original_filename,
    ):
        _back(movement)


def _back(movement: NormalizedMovement) -> None:
    details = dict(movement.confidence_details or {})
    movement.review_state = details.pop(
        "previous_review_state", NormalizedMovement.ReviewState.PENDING
    )
    details.pop("ignored_reason", None)
    details.pop("replaced_by_file", None)
    movement.confidence_details = details
    movement.save(update_fields=["review_state", "confidence_details", "updated_at"])


@transaction.atomic
def restore_to_month(
    source: ReconciliationSourceFile, statement_id: str, month: date
) -> tuple[ReconciliationSourceFile, int]:
    """Desfaz o “Retirar do mês”. Recusa se outro extrato ativo da conta cobre os mesmos dias."""
    item = _statement(source, statement_id)
    movements = list(
        _month_movements(item, month)
        .select_for_update()
        .filter(
            review_state=NormalizedMovement.ReviewState.IGNORED,
            confidence_details__ignored_reason=REMOVED_FROM_MONTH,
        )
    )
    if not movements:
        raise StatementActionError("Este extrato não foi retirado do mês.")
    days = [m.occurred_on for m in movements if m.occurred_on]
    if item.financial_account_id and days:
        other = (
            NormalizedMovement.objects.filter(
                organization_id=item.organization_id,
                financial_account_id=item.financial_account_id,
                source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
                occurred_on__range=(min(days), max(days)),
            )
            .exclude(source_file=item)
            .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
            .exclude(source_file__original_filename__startswith="dominio-extrato-")
            .values_list("source_file__original_filename", flat=True)
            .first()
        )
        if other:
            raise StatementActionError(
                f"A conta já tem outro extrato do banco nesses dias ({other}). Retire aquele "
                "antes de voltar este, para nada contar duas vezes."
            )
    if days:
        _replace_again(item, min(days), max(days))
    for movement in movements:
        _back(movement)
    return item, len(movements)


def _replace_again(item: ReconciliationSourceFile, start: date, end: date) -> None:
    """Na volta, os itens do extrato do Domínio dos mesmos dias saem de novo (D-494)."""
    from apps.hub.reconciliation_service import REPLACED_BY_BANK_FILE, _is_dominio_item

    if item.financial_account_id is None:
        return
    candidates = [
        movement
        for movement in NormalizedMovement.objects.select_for_update()
        .filter(
            organization_id=item.organization_id,
            financial_account_id=item.financial_account_id,
            source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
            occurred_on__range=(start, end),
        )
        .exclude(source_file=item)
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        if _is_dominio_item(movement.source_reference)
    ]
    if (
        JournalEntry.objects.filter(movement__in=candidates)
        .exclude(state=JournalEntry.State.INVALID)
        .exists()
    ):
        raise StatementActionError(
            "Itens do extrato do Domínio desses dias já têm lançamento da CICA. Desfaça esses "
            "lançamentos antes de voltar este extrato; nada mudou."
        )
    for movement in candidates:
        movement.confidence_details = {
            **(movement.confidence_details or {}),
            "ignored_reason": REPLACED_BY_BANK_FILE,
            "replaced_by_file": item.original_filename,
            "previous_review_state": movement.review_state,
        }
        movement.review_state = NormalizedMovement.ReviewState.IGNORED
        movement.save(update_fields=["review_state", "confidence_details", "updated_at"])

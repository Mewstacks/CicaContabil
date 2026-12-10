"""D-447: o extrato importado no Domínio entra no uso direto como extrato da conta vinculada.

A coleta do extrato (D-432) vira um OFX gerado pelo CICA, com a identidade da conta vinculada pela
D-446 (`dominio-extrato:<empresa>:<conta>`), e segue o processamento de qualquer extrato no uso
direto (D-393): conferência com o Razão, regras DE-PARA, títulos e lançamento do que falta. Item
que o Domínio já liga a um lançamento leva `:lancado` no FITID e nunca é lançado de novo. A cada
nova coleta do mesmo mês, só entram os itens ainda não importados (D-448). Conta vinculada pelo OFX
entra a partir da competência ligada pela D-450, com a identificação do OFX dela.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from apps.hub.models import FinancialAccount, NormalizedMovement, ReconciliationSourceFile
from apps.hub.multisource.common import MultisourceError
from apps.hub.multisource.dominio_sources import DIRECTION_SIGN, _cents, _text

POSTED_SUFFIX = ":lancado"


def _plain(value: str) -> str:
    """O leitor de OFX corta o valor no próximo `<` e não desfaz escapes: só tira os sinais."""
    return value.replace("<", " ").replace(">", " ").strip()


def already_posted_in_dominio(movement: NormalizedMovement) -> bool:
    """O item do extrato do Domínio já tem lançamento lá (D-447 item 3)."""
    fitid = str((movement.source_reference or {}).get("fitid", ""))
    return fitid.startswith("dominio:") and fitid.endswith(POSTED_SUFFIX)


def item_key(fitid: str) -> str:
    """Identidade estável do item do Domínio: `dominio:<extrato>:<item>`, sem o `:lancado`."""
    return fitid[: -len(POSTED_SUFFIX)] if fitid.endswith(POSTED_SUFFIX) else fitid


def imported_items(account: FinancialAccount) -> set[str]:
    """Itens do extrato do Domínio já importados na conta, em qualquer arquivo (D-448)."""
    keys = set()
    for reference in NormalizedMovement.objects.filter(
        financial_account=account, source_file__origin="bank_statement"
    ).values_list("source_reference", flat=True):
        fitid = str((reference or {}).get("fitid", ""))
        if fitid.startswith("dominio:"):
            keys.add(item_key(fitid))
    return keys


def has_bank_file(account: FinancialAccount, month: date) -> bool:
    """D-494: a conta já tem, no mês, movimento vindo de um extrato do banco (não do Domínio)."""
    from calendar import monthrange

    end = date(month.year, month.month, monthrange(month.year, month.month)[1])
    return any(
        not str((reference or {}).get("fitid", "")).startswith("dominio:")
        for reference in NormalizedMovement.objects.filter(
            financial_account=account,
            source_file__origin="bank_statement",
            occurred_on__range=(date(month.year, month.month, 1), end),
        )
        .exclude(review_state=NormalizedMovement.ReviewState.IGNORED)
        .values_list("source_reference", flat=True)
    )


def ofx_identity(account: FinancialAccount) -> tuple[str, str, str]:
    """BANKID, BRANCHID e ACCTID cujo OFX o importador aceita nesta conta.

    Conta da D-446: `dominio-extrato:<empresa>:<conta>`. Conta vinculada pelo OFX e ligada pela
    D-450: a própria identificação do OFX, que o leitor monta juntando os campos não vazios.
    """
    reference = account.account_reference.strip()
    parts = reference.split(":")
    if reference.startswith("dominio-extrato:"):
        if len(parts) != 3 or parts[2] != str(account.ledger_code):
            raise MultisourceError("A conta não foi vinculada pelo extrato do Domínio.")
        return parts[0], parts[1], parts[2]
    if account.dominio_statement_from is None or not reference or not account.ledger_code:
        raise MultisourceError("A conta não foi vinculada pelo extrato do Domínio.")
    if len(parts) == 1:
        return "", "", parts[0]
    if len(parts) == 2:
        return parts[0], "", parts[1]
    return parts[0], parts[1], ":".join(parts[2:])


def statement_ofx(
    snapshot: dict[str, Any],
    account: FinancialAccount,
    *,
    skip: frozenset[str] | set[str] = frozenset(),
) -> tuple[date, bytes | None]:
    """OFX da conta `account` a partir da coleta do extrato do mês, sem os itens em `skip`;
    `None` quando todos já foram importados."""
    bank, branch, account_id = ofx_identity(account)
    number = str(account.ledger_code)
    queries = snapshot["queries"]
    headers = [r for r in queries["statement_headers"] if str(r["account_code"]) == number]
    if not headers:
        raise MultisourceError(f"O Domínio não tem extrato importado da conta {number} no mês.")
    statements = {r["statement_id"] for r in headers}
    first = min(date.fromisoformat(r["competence"]) for r in headers)
    month = date(first.year, first.month, 1)
    start = account.dominio_statement_from
    if start is not None and month < date(start.year, start.month, 1):
        raise MultisourceError(
            f"A conta recebe o extrato pelo Domínio só desde {start:%m/%Y} (D-450)."
        )
    rows = sorted(
        (r for r in queries["statement_items"] if r["statement_id"] in statements),
        key=lambda r: (r["date"], r["statement_id"], r["item_id"]),
    )
    if not rows:
        raise MultisourceError(f"O extrato da conta {number} no Domínio está vazio no mês.")
    transactions = []
    for row in rows:
        sign = DIRECTION_SIGN.get(row["direction"])
        cents = _cents(row["amount"])
        if sign is None or cents <= 0:
            raise MultisourceError("O extrato do Domínio tem um item fora do formato esperado.")
        fitid = f"dominio:{row['statement_id']}:{row['item_id']}"
        if fitid in skip:
            continue
        if int(row.get("linked_postings") or 0) > 0:
            fitid += POSTED_SUFFIX
        text = _text(row["description"]) or "SEM HISTORICO"
        document = _text(row["document"])
        transactions.append(
            "<STMTTRN>"
            f"<TRNTYPE>{'CREDIT' if sign > 0 else 'DEBIT'}"
            f"<DTPOSTED>{date.fromisoformat(row['date']):%Y%m%d}"
            f"<TRNAMT>{Decimal(sign * cents) / 100:.2f}"
            f"<FITID>{fitid}"
            + (f"<CHECKNUM>{_plain(document)}" if _plain(document) else "")
            + f"<MEMO>{_plain(text) or 'SEM HISTORICO'}"
            "</STMTTRN>"
        )
    if not transactions:
        return month, None
    content = (
        "OFXHEADER:100\nDATA:OFXSGML\nVERSION:102\nCHARSET:UTF-8\n\n<OFX><BANKMSGSRSV1><STMTTRNRS>"
        "<STMTRS><CURDEF>BRL<BANKACCTFROM>"
        + (f"<BANKID>{bank}" if bank else "")
        + (f"<BRANCHID>{branch}" if branch else "")
        + f"<ACCTID>{account_id}"
        "</BANKACCTFROM><BANKTRANLIST>" + "".join(transactions) + "</BANKTRANLIST></STMTRS>"
        "</STMTTRNRS></BANKMSGSRSV1></OFX>\n"
    )
    return month, content.encode("utf-8")


def import_dominio_statement(*, job: Any, account: FinancialAccount, actor: Any) -> dict[str, Any]:
    """Importa a coleta no uso direto da conta e roda conferência, regras e lançamento (D-447)."""
    from apps.hub.auto_confirm import auto_confirm_exact
    from apps.hub.direct_use import run_for_account
    from apps.hub.dominio_source_requests import load_snapshot
    from apps.hub.reconciliation_service import create_source_file, process_run

    month, content = statement_ofx(load_snapshot(job), account, skip=imported_items(account))
    if content is None:  # D-448: nada novo desde a última importação
        return {"created": False, "new": 0, "month": month.isoformat()}
    if has_bank_file(account, month):  # D-494: o extrato do banco do mês prevalece
        return {"created": False, "new": 0, "month": month.isoformat(), "bank_file": True}
    new = content.count(b"<STMTTRN>")
    part = ReconciliationSourceFile.objects.filter(
        financial_account=account, origin="bank_statement"
    ).count()
    source, run, created = create_source_file(
        organization=account.organization,
        company=account.company,
        financial_account=account,
        filename=f"dominio-extrato-{account.company.dominio_code}-{account.ledger_code}-"
        f"{month:%Y-%m}" + (f"-{part + 1}" if part else "") + ".ofx",
        content=content,
        origin="bank_statement",
        actor=actor,
    )
    if created:
        process_run(str(run.pk))
    confirmed = auto_confirm_exact(source=source, month=month, actor=actor)
    result = run_for_account(account)
    return {
        "created": created,
        "new": new,
        "confirmed": confirmed,
        "month": month.isoformat(),
        **result,
    }


ENABLED_ACTION = "hub.reconciliation.dominio_statement_enabled"


def use_dominio_statement(*, account: FinancialAccount, start: date, actor: Any) -> bool:
    """D-450: a conta vinculada pelo OFX passa a receber o extrato do Domínio desde `start`.

    Devolve False quando já estava ligada na mesma competência. Recusa o que poderia duplicar
    movimentos: conta sem vínculo ao Razão, escritório sem uso direto, competência diferente da
    já ligada e movimento de OFX do banco na competência inicial ou depois.
    """
    from django.db import transaction
    from django.utils import timezone

    from apps.audit.services import record_event
    from apps.hub.direct_use import direct_use_enabled
    from apps.hub.models import BankTransaction, ReconciliationLedgerMapping

    start = date(start.year, start.month, 1)
    with transaction.atomic():
        account = FinancialAccount.objects.select_for_update().get(pk=account.pk)
        if account.account_reference.startswith("dominio-extrato:"):
            raise MultisourceError("A conta já foi vinculada pelo extrato do Domínio (D-446).")
        if not account.active or not account.account_reference or not account.ledger_code:
            raise MultisourceError("A conta precisa estar ativa, com OFX e conta contábil.")
        if not ReconciliationLedgerMapping.objects.filter(financial_account=account).exists():
            raise MultisourceError("Vincule a conta ao Razão antes de ligar o extrato do Domínio.")
        if not direct_use_enabled(account.organization):
            raise MultisourceError("O escritório não está no uso direto (D-393).")
        if account.dominio_statement_from is not None:
            if account.dominio_statement_from == start:
                return False
            since = account.dominio_statement_from
            raise MultisourceError(f"A conta já recebe o extrato do Domínio desde {since:%m/%Y}.")
        bank_after = [
            reference
            for reference in NormalizedMovement.objects.filter(
                financial_account=account,
                source_file__origin=ReconciliationSourceFile.Origin.BANK_STATEMENT,
                occurred_on__gte=start,
            ).values_list("source_reference", flat=True)
            if not str((reference or {}).get("fitid", "")).startswith("dominio:")
        ]
        legacy_after = BankTransaction.objects.filter(
            organization=account.organization,
            statement__company=account.company,
            statement__account_reference=account.account_reference,
            occurred_on__gte=start,
        ).exclude(external_id__startswith="dominio:")
        bank_after += [str(pk) for pk in legacy_after.values_list("pk", flat=True)]
        if bank_after:
            raise MultisourceError(
                f"A conta tem {len(bank_after)} movimento(s) de OFX do banco em {start:%m/%Y} ou "
                "depois. Escolha a competência seguinte ao último OFX."
            )
        account.dominio_statement_from = start
        account.review_history = [
            *account.review_history,
            {
                "at": timezone.now().isoformat(),
                "by": str(getattr(actor, "pk", "")),
                "change": "dominio_statement_from",
                "value": start.isoformat(),
                "decision": "D-450",
            },
        ]
        account.save(update_fields=["dominio_statement_from", "review_history", "updated_at"])
        record_event(
            action=ENABLED_ACTION,
            actor=actor,
            organization=account.organization,
            target=account,
            metadata={"from": start.isoformat(), "ledger_code": account.ledger_code},
        )
    return True

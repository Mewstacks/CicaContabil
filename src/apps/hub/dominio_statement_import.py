"""D-447: o extrato importado no Domínio entra no uso direto como extrato da conta vinculada.

A coleta do extrato (D-432) vira um OFX gerado pelo CICA, com a identidade da conta vinculada pela
D-446 (`dominio-extrato:<empresa>:<conta>`), e segue o processamento de qualquer extrato no uso
direto (D-393): conferência com o Razão, regras DE-PARA, títulos e lançamento do que falta. Item
que o Domínio já liga a um lançamento leva `:lancado` no FITID e nunca é lançado de novo. A cada
nova coleta do mesmo mês, só entram os itens ainda não importados (D-448).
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


def statement_ofx(
    snapshot: dict[str, Any],
    account: FinancialAccount,
    *,
    skip: frozenset[str] | set[str] = frozenset(),
) -> tuple[date, bytes | None]:
    """OFX da conta `account` a partir da coleta do extrato do mês, sem os itens em `skip`;
    `None` quando todos já foram importados."""
    try:
        bank, branch, number = account.account_reference.split(":", 2)
    except ValueError:
        raise MultisourceError("A conta não foi vinculada pelo extrato do Domínio.") from None
    if bank != "dominio-extrato" or number != str(account.ledger_code):
        raise MultisourceError("A conta não foi vinculada pelo extrato do Domínio.")
    queries = snapshot["queries"]
    headers = [r for r in queries["statement_headers"] if str(r["account_code"]) == number]
    if not headers:
        raise MultisourceError(f"O Domínio não tem extrato importado da conta {number} no mês.")
    statements = {r["statement_id"] for r in headers}
    first = min(date.fromisoformat(r["competence"]) for r in headers)
    month = date(first.year, first.month, 1)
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
        f"<STMTRS><CURDEF>BRL<BANKACCTFROM><BANKID>{bank}<BRANCHID>{branch}<ACCTID>{number}"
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

"""D-512: o arquivo do Domínio do mês sai sozinho depois da leitura dos documentos.

A CICA confere com o Razão o que falta de todas as contas lidas, põe no arquivo e gera. Se o Razão
de alguma conta ainda está sendo buscado, espera e gera quando ele chega (rotina da conta, D-392).
Enquanto ninguém baixou o arquivo, ele é trocado por um completo; depois de baixado ele pode já
estar no Domínio, e só o que surgiu depois vai em outro arquivo. Nada é escrito no Domínio."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from django.db import transaction
from django.db.models import Q

from apps.audit.models import AuditEvent
from apps.audit.services import record_event
from apps.hub.models import (
    AccountingExport,
    AccountingImportReceipt,
    ClientCompany,
    FinancialAccount,
    JournalEntry,
    MonthSourcesSummary,
    MovementReconciliation,
    ReconciliationSourceFile,
)
from apps.organizations.models import Organization

logger = logging.getLogger(__name__)
DECISION = "D-512"
DOWNLOADED_ACTION = "hub.reconciliation.export_downloaded"
WITHDRAWN_ACTION = "hub.reconciliation.direct_use_withdrawn"
AUTO_KEY = "auto_file"  # no resumo da leitura: a CICA cuida do arquivo deste mês
DOWNLOADED = (
    "O arquivo deste mês já foi baixado. Se ele não foi importado no Domínio, descarte-o e gere "
    "de novo."
)
FILE, WAITING, NOTHING = "file", "waiting", "nothing"


class AutoFileError(ValueError):
    """O arquivo não saiu; a mensagem é para a contadora e nada foi alterado."""


@dataclass
class FileResult:
    state: str
    export: AccountingExport | None = None
    changed: bool = False
    with_already: bool = False  # a pessoa pediu também o que já está no Domínio (D-509)
    complement: bool = False  # já havia arquivo baixado: este leva só o que surgiu depois
    waiting: list[str] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.export.entry_ids or []) if self.export is not None else 0


def _name(account: FinancialAccount | None) -> str:
    return account.name if account is not None else ""


def _accounts(files: list[ReconciliationSourceFile]) -> list[FinancialAccount]:
    accounts = {item.financial_account_id: item.financial_account for item in files}
    return [account for account in accounts.values() if account is not None]


def _has_ledger(account: FinancialAccount, month: date) -> bool:
    from apps.hub.direct_use import _ledger_months

    return (month.year, month.month) in _ledger_months(account)


def waiting_accounts(files: list[ReconciliationSourceFile], month: date) -> list[str]:
    """Contas cujo Razão do mês foi pedido, ainda não voltou e nunca tinha chegado."""
    from apps.intelligence.models import NativeLedgerCollection

    accounts = _accounts(files)
    queued = set(
        NativeLedgerCollection.objects.filter(
            financial_account__in=accounts,
            scope__period_start=month.isoformat(),
            state=NativeLedgerCollection.State.QUEUED,
        ).values_list("financial_account_id", flat=True)
    )
    return [
        _name(account)
        for account in accounts
        if account.pk in queued and not _has_ledger(account, month)
    ]


def unchecked_accounts(files: list[ReconciliationSourceFile], month: date) -> list[str]:
    """Contas sem o Razão do mês: os lançamentos delas não foram comparados com o Domínio."""
    return [_name(account) for account in _accounts(files) if not _has_ledger(account, month)]


def was_downloaded(export: AccountingExport) -> bool:
    return AuditEvent.objects.filter(
        organization_id=export.organization_id,
        action=DOWNLOADED_ACTION,
        target_id=str(export.pk),
    ).exists()


def month_exports(company: ClientCompany, month: date) -> list[AccountingExport]:
    """Os arquivos do Domínio valendo que tocam o mês, do mais novo para o mais antigo."""
    from apps.hub.month_company import month_end

    return list(
        AccountingExport.objects.filter(
            organization_id=company.organization_id,
            company=company,
            target=AccountingExport.Target.DOMINIO,
            state__in=[AccountingExport.State.READY, AccountingExport.State.CONFIRMED],
            period_start__lte=month_end(month),
            period_end__gte=month,
        ).order_by("-created_at", "-id")
    )


def chosen_counts(exports: list[AccountingExport]) -> dict[Any, int]:
    """D-529: por arquivo, quantos lançamentos a pessoa levou sabendo que já estão no Domínio."""
    ids = {str(pk) for export in exports for pk in export.entry_ids or []}
    flagged = {
        str(pk)
        for pk in JournalEntry.objects.filter(
            organization_id__in={export.organization_id for export in exports},
            pk__in=ids,
            already_in_dominio=True,
        ).values_list("pk", flat=True)
    }
    return {
        export.pk: sum(1 for pk in export.entry_ids or [] if str(pk) in flagged)
        for export in exports
    }


def _in_ledger_now(exports: list[AccountingExport]) -> tuple[set[str], set[str]]:
    """Lançamentos que o Razão tem agora e os que dá para conferir (com movimento do extrato)."""
    from apps.hub.double_booking import is_similar, ledger_index

    entries = list(
        JournalEntry.objects.filter(
            organization_id__in={export.organization_id for export in exports},
            pk__in={str(pk) for export in exports for pk in export.entry_ids or []},
            movement__financial_account__isnull=False,
            already_in_dominio=False,
        ).select_related("movement", "movement__financial_account")
    )
    confirmed = set(
        MovementReconciliation.objects.filter(
            movement_id__in={entry.movement_id for entry in entries},
            state=MovementReconciliation.State.CONFIRMED,
        ).values_list("movement_id", flat=True)
    )
    indexes: dict[Any, Any] = {}
    booked = set()
    for entry in entries:
        movement = entry.movement
        account = movement.financial_account if movement is not None else None
        if movement is None or account is None:
            continue
        if account.pk not in indexes:
            indexes[account.pk] = ledger_index(account)
        index = indexes[account.pk]
        if movement.pk in index.yields:  # o total do mês só cobre o dia quando não falta nada
            found = not index.yields[movement.pk].difference
        else:
            found = movement.pk in confirmed or is_similar(index, movement)
        if found:
            booked.add(str(entry.pk))
    return booked, {str(entry.pk) for entry in entries}


def mark_repeated(rows: list[dict[str, Any]]) -> None:
    """D-529: diz, em cada arquivo ainda sem recibo, se ele tem o que o Domínio já tem.

    `repeated`: importar dobraria. `booked`: baixado e, depois, no Razão; foi importado."""
    live = [row["export"] for row in rows if row["export"].state == AccountingExport.State.READY]
    chosen = chosen_counts(live) if live else {}
    booked, checked = _in_ledger_now(live) if live else (set(), set())
    for row in rows:
        ids = [str(pk) for pk in row["export"].entry_ids or []] if row["export"] in live else []
        known = chosen.get(row["export"].pk, 0)
        now = sum(1 for pk in ids if pk in booked)
        imported = bool(
            now and not known and row["downloaded"] and now == sum(1 for pk in ids if pk in checked)
        )
        row["booked"] = now if imported else 0
        row["repeated"] = 0 if imported else known + now
        if row["repeated"]:
            row["notice"] = repeated_text(row["repeated"], len(ids))
        else:
            row["notice"] = booked_text(now, len(ids)) if imported else ""


def booked_text(booked: int, total: int) -> str:
    """O arquivo baixado que o Razão já tem; sem afirmar o que não dá para conferir."""
    if booked < total:
        return (
            f"{booked} dos {total} lançamentos já {'estão' if booked != 1 else 'está'} no Domínio; "
            "os outros a CICA não consegue conferir. Se já importou este arquivo, não importe de "
            "novo."
        )
    return "Os lançamentos deste arquivo já estão no Domínio. Não importe de novo."


def repeated_text(repeated: int, total: int) -> str:
    if repeated >= total:
        what = (
            f"os {total} lançamentos dele já estão no Domínio e entrariam em dobro"
            if total != 1
            else "o lançamento dele já está no Domínio e entraria em dobro"
        )
        return f"Não importe este arquivo: {what}. Se ainda não importou, descarte-o."
    what = (
        f"{repeated} dos {total} lançamentos já estão no Domínio e entrariam em dobro"
        if repeated != 1
        else f"1 dos {total} lançamentos já está no Domínio e entraria em dobro"
    )
    return (
        f"Não importe este arquivo: {what}. Se ainda não importou, descarte-o e gere outro só com "
        "o que falta."
    )


def _replaceable(company: ClientCompany, month: date) -> list[AccountingExport]:
    """Arquivos só deste mês que ninguém baixou: com certeza não estão no Domínio.

    A trava da linha é a mesma do download: ou o download já ficou registrado, ou ele espera e
    encontra o arquivo descartado."""
    from apps.hub.month_company import month_end

    candidates = AccountingExport.objects.select_for_update(of=("self",)).filter(
        organization_id=company.organization_id,
        company=company,
        target=AccountingExport.Target.DOMINIO,
        state=AccountingExport.State.READY,
        reexport_of__isnull=True,
        period_start__gte=month,
        period_end__lte=month_end(month),
    )
    return [
        export
        for export in candidates.order_by("-created_at", "-id")
        if not was_downloaded(export)
        and not export.reexports.exists()
        and not AccountingImportReceipt.objects.filter(
            Q(export=export) | Q(submitted_export=export)
        ).exists()
    ]


def _summaries(
    files: list[ReconciliationSourceFile], month: date
) -> list[tuple[ReconciliationSourceFile, MonthSourcesSummary]]:
    by_source = {
        summary.source_file_id: summary
        for summary in MonthSourcesSummary.objects.filter(source_file__in=files, month=month)
    }
    return [(item, by_source[item.pk]) for item in files if item.pk in by_source]


def _missing(summary: MonthSourcesSummary) -> dict[str, Any]:
    return dict((summary.summary or {}).get("missing") or {})


def _approved(company: ClientCompany, month: date) -> Any:
    from apps.hub.month_company import month_end

    return JournalEntry.objects.filter(
        organization_id=company.organization_id,
        company=company,
        state=JournalEntry.State.APPROVED,
        occurred_on__gte=month,
        occurred_on__lte=month_end(month),
    ).exclude(purpose="source_ledger")


def unfiled_count(company: ClientCompany, month: date) -> int:
    """Lançamentos aprovados do mês que ainda não estão em nenhum arquivo."""
    return int(_approved(company, month).count())


def _booked_meanwhile(entries: list[JournalEntry]) -> list[JournalEntry]:
    """Lançamentos da CICA cujo movimento o Razão passou a ter (fora os levados por escolha)."""
    from apps.hub.double_booking import ledger_index
    from apps.hub.month_missing import _in_domain

    indexes: dict[Any, Any] = {}
    booked = []
    for entry in entries:
        movement = entry.movement
        account = movement.financial_account if movement is not None else None
        if entry.already_in_dominio or account is None:
            continue
        if account.pk not in indexes:
            indexes[account.pk] = ledger_index(account)
        if _in_domain(movement, indexes[account.pk]):
            booked.append(entry)
    return booked


def _withdraw_booked(company: ClientCompany, month: date, actor: Any) -> None:
    entries = list(
        _approved(company, month)
        .filter(purpose="month_close", movement__isnull=False)
        .select_related("movement", "movement__financial_account")
    )
    for entry in _booked_meanwhile(entries):
        JournalEntry.objects.filter(pk=entry.pk, state=JournalEntry.State.APPROVED).update(
            state=JournalEntry.State.INVALID
        )
        record_event(
            action=WITHDRAWN_ACTION,
            actor=actor,
            organization=company.organization,
            target=entry,
            metadata={"decision": DECISION, "reason": "ja_no_razao"},
        )


def _drop_chosen(company: ClientCompany, month: date, actor: Any) -> int:
    """Tira os “já no Domínio” que estão sem arquivo: a escolha de levá-los valia só para o arquivo
    em que foi feita (os de um arquivo que continua valendo estão “exportados” e não mudam)."""
    entries = list(_approved(company, month).filter(purpose="month_close", already_in_dominio=True))
    for entry in entries:
        JournalEntry.objects.filter(pk=entry.pk, state=JournalEntry.State.APPROVED).update(
            state=JournalEntry.State.INVALID
        )
        record_event(
            action=WITHDRAWN_ACTION,
            actor=actor,
            organization=company.organization,
            target=entry,
            metadata={"decision": DECISION, "reason": "escolha_de_outro_arquivo"},
        )
    return len(entries)


def _layout(exports: list[AccountingExport]) -> str:
    from apps.hub.reconciliation_service import DOMINIO_LAYOUTS

    versions = {adapter.version: key for key, adapter in DOMINIO_LAYOUTS.items()}
    return next((versions[e.adapter_version] for e in exports if e.adapter_version in versions), "")


def _lock(company: ClientCompany) -> None:
    """Na ordem do create_export e do discard_export."""
    Organization.objects.select_for_update(no_key=True).get(pk=company.organization_id)
    ClientCompany.objects.select_for_update().get(
        pk=company.pk, organization_id=company.organization_id
    )


def release_for_reading(
    *,
    company: ClientCompany,
    month: date,
    files: list[ReconciliationSourceFile],
    actor: Any,
    request: Any = None,
) -> list[ReconciliationSourceFile]:
    """Libera os extratos para ler os documentos de novo e devolve os que continuam presos a um
    arquivo já baixado (que pode estar no Domínio)."""
    from apps.hub.export_discard import discard_export
    from apps.hub.month_left import in_open_file
    from apps.hub.month_missing import posted_state, undo_missing

    held: list[ReconciliationSourceFile] = []
    with transaction.atomic():
        _lock(company)
        posted = [
            item for item, summary in _summaries(files, month) if posted_state(_missing(summary))
        ]
        by_hand = any(
            in_open_file(_missing(summary)) for _item, summary in _summaries(files, month)
        )
        if not posted and not by_hand:  # D-516: o resolvido à mão também sai do arquivo aberto
            return held
        for export in _replaceable(company, month):
            discard_export(export=export, actor=actor, request=request)
        for item, summary in _summaries(posted, month):
            state = posted_state(_missing(summary))
            if state is not None and state["exported"]:
                held.append(item)
            elif state is not None:
                undo_missing(source=item, actor=actor, request=request)
    return held


def generate_month_file(
    *,
    company: ClientCompany,
    month: date,
    actor: Any,
    request: Any = None,
    wait: bool = True,
    include_already: bool = False,
    layout: str = "",
) -> FileResult:
    """Confere, põe no arquivo o que falta no Domínio e gera o arquivo do mês, tudo ou nada."""
    from apps.hub.direct_use import direct_use_enabled
    from apps.hub.double_booking import check_export
    from apps.hub.export_discard import DiscardError, discard_export
    from apps.hub.month_company import month_end, statement_files
    from apps.hub.month_left import settle
    from apps.hub.month_missing import (
        MissingError,
        move_booked,
        post_missing,
        posted_state,
        undo_missing,
    )
    from apps.hub.reconciliation_service import ReconciliationError, create_export

    office = company.organization
    if not direct_use_enabled(office):
        raise AutoFileError("O arquivo do mês só sai sozinho no uso direto.")
    files = statement_files(office, company, month)
    read = _summaries(files, month)
    if wait and (waiting := waiting_accounts([item for item, _summary in read], month)):
        return FileResult(WAITING, waiting=waiting)
    end = month_end(month)
    try:
        with transaction.atomic():
            _lock(company)
            read = _summaries(files, month)
            loose = _replaceable(company, month)
            layout_key = layout or _layout(loose) or "separador"
            rebuild = include_already or bool(layout)
            if not rebuild:
                _drop_chosen(company, month, actor)
            if rebuild:
                for export in loose:
                    discard_export(export=export, actor=actor, request=request)
                for item, summary in read:
                    state = posted_state(_missing(summary))
                    if state is None or not include_already:
                        continue
                    if state["exported"]:
                        raise AutoFileError(DOWNLOADED)
                    undo_missing(source=item, actor=actor, request=request)
                if not include_already:
                    _drop_chosen(company, month, actor)
            for item, _old in read:
                move_booked(item)
                settle(item, actor)  # D-516
                data = _missing(MonthSourcesSummary.objects.get(source_file=item))
                if data.get("error") or posted_state(data):
                    continue
                if data.get("entries") or (include_already and data.get("already_entries")):
                    try:
                        post_missing(
                            source=item,
                            actor=actor,
                            request=request,
                            include_already=include_already,
                        )
                    except MissingError as exc:
                        raise AutoFileError(f"{_name(item.financial_account)}: {exc}") from exc
            in_loose = list(
                JournalEntry.objects.filter(
                    organization_id=office.pk,
                    pk__in=[pk for export in loose for pk in export.entry_ids or []],
                ).select_related("movement", "movement__financial_account")
            )
            if not rebuild:
                if not _approved(company, month).exists() and not _booked_meanwhile(in_loose):
                    current = loose[0] if loose else None
                    _keep_auto(read)
                    return FileResult(FILE if current else NOTHING, export=current)
                for export in loose:
                    discard_export(export=export, actor=actor, request=request)
            _withdraw_booked(company, month, actor)
            check_export(organization=office, company=company, start=month, end=end, withdraw=True)
            _keep_auto(read)
            if not _approved(company, month).exists():
                if rebuild and month_exports(company, month):
                    raise AutoFileError(DOWNLOADED)
                return FileResult(NOTHING, changed=bool(loose))
            complement = bool(month_exports(company, month))
            export = create_export(
                organization=office,
                company=company,
                start=month,
                end=end,
                actor=actor,
                request=request,
                layout=layout_key,
            )
            return FileResult(
                FILE,
                export=export,
                changed=True,
                with_already=JournalEntry.objects.filter(
                    organization_id=office.pk,
                    pk__in=export.entry_ids or [],
                    already_in_dominio=True,
                ).exists(),
                complement=complement,
            )
    except (ReconciliationError, DiscardError, MissingError) as exc:
        raise AutoFileError(str(exc)) from exc


def _set_auto(summaries: list[MonthSourcesSummary], value: bool) -> None:
    for summary in summaries:
        locked = MonthSourcesSummary.objects.select_for_update().get(pk=summary.pk)
        if bool((locked.summary or {}).get(AUTO_KEY)) != value:
            locked.summary = {**(locked.summary or {}), AUTO_KEY: value}
            locked.save(update_fields=["summary", "updated_at"])


def _keep_auto(read: list[tuple[ReconciliationSourceFile, MonthSourcesSummary]]) -> None:
    _set_auto([summary for _item, summary in read], True)


@transaction.atomic
def after_discard(company: ClientCompany, start: date, end: date, actor: Any) -> int:
    """Quem descarta decide quando gerar de novo: a rotina não refaz sozinha. Devolve quantos
    “já no Domínio” saíram junto com o arquivo."""
    _lock(company)
    summaries = list(MonthSourcesSummary.objects.filter(company=company, month__range=(start, end)))
    _set_auto(summaries, False)
    return sum(
        _drop_chosen(company, month, actor) for month in {summary.month for summary in summaries}
    )


def refresh_for_account(account_id: Any) -> None:
    """Depois da rotina da conta (Razão novo, regra nova): atualiza os arquivos dos meses lidos.

    Nunca levanta; só os meses que a CICA já cuida (`auto_file`, marcado na leitura)."""
    from apps.hub.direct_use import direct_use_enabled

    summaries = MonthSourcesSummary.objects.filter(
        source_file__financial_account_id=account_id,
        source_file__financial_account__active=True,
    ).select_related("company", "company__organization", "created_by")
    done: set[date] = set()
    for summary in summaries.order_by("month"):
        if summary.month in done or not (summary.summary or {}).get(AUTO_KEY):
            continue
        done.add(summary.month)
        if not direct_use_enabled(summary.company.organization):
            continue
        try:
            generate_month_file(
                company=summary.company, month=summary.month, actor=summary.created_by
            )
        except AutoFileError as exc:
            logger.info("Arquivo de %s não gerado sozinho: %s", summary.month, exc)
        except Exception:
            logger.exception("Arquivo do mês não gerado sozinho (%s)", summary.pk)


def result_text(result: FileResult, *, left: int = 0) -> str:
    """O que dizer depois da leitura ou do “Gerar”."""
    many = result.count != 1
    if result.state == WAITING:
        return (
            "A CICA está conferindo com o Domínio o que já foi lançado em "
            + ", ".join(result.waiting)
            + " e gera o arquivo assim que terminar."
        )
    if result.state == NOTHING:
        text = "Nenhum lançamento pronto falta no Domínio: não há arquivo para gerar."
    elif not result.changed:
        text = f"O arquivo do mês continua o mesmo: {result.count} lançamento{'s' if many else ''}."
    elif result.with_already:
        text = (
            f"Arquivo com {result.count} lançamento{'s' if many else ''}, inclusive os que já "
            "estão no Domínio: se importar, esses entram em dobro."
        )
    elif result.complement:
        text = (
            f"Novo arquivo com {result.count} lançamento{'s' if many else ''} que não "
            f"estava{'m' if many else ''} no arquivo já baixado."
        )
    else:
        text = (
            f"Arquivo do Domínio pronto com {result.count} lançamento{'s' if many else ''} que "
            f"ainda não est{'ão' if many else 'á'} no Domínio."
        )
    if left == 1:
        text += " Falta decidir 1 item, que não entrou no arquivo."
    elif left:
        text += f" Falta decidir {left} itens, que não entraram no arquivo."
    return text


__all__ = [
    "AutoFileError",
    "FileResult",
    "after_discard",
    "generate_month_file",
    "month_exports",
    "refresh_for_account",
    "release_for_reading",
    "result_text",
    "unchecked_accounts",
    "unfiled_count",
    "waiting_accounts",
    "was_downloaded",
]

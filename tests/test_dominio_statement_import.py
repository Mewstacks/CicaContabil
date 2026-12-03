"""D-447: o extrato importado no Domínio entra no uso direto como extrato da conta. Sintético."""

from __future__ import annotations

from datetime import date

import pytest
from tests.test_dominio_sources import complete, source_office, statement_snapshot  # noqa: F401

from apps.hub.dominio_source_requests import load_snapshot, request_month_sources
from apps.hub.dominio_statement_import import (
    already_posted_in_dominio,
    import_dominio_statement,
    statement_ofx,
)
from apps.hub.models import FinancialAccount, NormalizedMovement, ReconciliationSourceFile
from apps.hub.multisource.common import MultisourceError
from apps.hub.reconciliation import parse_ofx

pytestmark = pytest.mark.django_db


@pytest.fixture
def captured(source_office):  # noqa: F811
    agent, company, user = source_office
    job = request_month_sources(company=company, actor=user, month=date(2026, 10, 1))[0]
    assert complete(agent, job, statement_snapshot(job.scope)).status_code == 200
    job.refresh_from_db()
    account = FinancialAccount.objects.create(
        organization=company.organization,
        company=company,
        name="Banco (extrato do Domínio)",
        bank_code="dominio",
        account_reference="dominio-extrato:37:8",
        ledger_code="8",
    )
    return job, account, user


def test_statement_becomes_an_ofx_of_the_linked_account(captured):
    job, account, _user = captured
    month, content = statement_ofx(load_snapshot(job), account)
    parsed = parse_ofx(content)
    assert month == date(2026, 10, 1)
    assert parsed.account_reference == "dominio-extrato:37:8"
    assert [(t.occurred_on.day, t.amount_cents, t.description) for t in parsed.transactions] == [
        (1, -500, "TARIFA"),
        (2, 10_000, "PIX RECEBIDO CLIENTE A"),
    ]
    # O item 1 do extrato sintético já tem lançamento no Domínio.
    assert [t.external_id for t in parsed.transactions] == ["dominio:1:2", "dominio:1:1:lancado"]
    other = FinancialAccount(
        organization=account.organization,
        company=account.company,
        account_reference="748:0101:123",
        ledger_code="8",
    )
    with pytest.raises(MultisourceError, match="não foi vinculada pelo extrato"):
        statement_ofx(load_snapshot(job), other)
    nine = FinancialAccount(
        organization=account.organization,
        company=account.company,
        account_reference="dominio-extrato:37:9",
        ledger_code="9",
    )
    with pytest.raises(MultisourceError, match="da conta 9"):
        statement_ofx(load_snapshot(job), nine)


def test_import_feeds_direct_use_once_and_marks_what_the_dominio_already_posted(captured):
    job, account, user = captured
    first = import_dominio_statement(job=job, account=account, actor=user)
    assert first["created"] is True and first["month"] == "2026-10-01"
    source = ReconciliationSourceFile.objects.get(financial_account=account)
    assert source.origin == ReconciliationSourceFile.Origin.BANK_STATEMENT
    movements = {m.description: m for m in NormalizedMovement.objects.filter(source_file=source)}
    assert set(movements) == {"TARIFA", "PIX RECEBIDO CLIENTE A"}
    assert already_posted_in_dominio(movements["PIX RECEBIDO CLIENTE A"])
    assert not already_posted_in_dominio(movements["TARIFA"])
    again = import_dominio_statement(job=job, account=account, actor=user)
    assert again["created"] is False
    assert ReconciliationSourceFile.objects.filter(financial_account=account).count() == 1


def test_a_new_collection_imports_only_the_new_items(captured):
    """D-448: o mesmo item do Domínio nunca entra duas vezes, mesmo depois de lançado lá."""
    job, account, user = captured
    import_dominio_statement(job=job, account=account, actor=user)
    later = request_month_sources(
        company=account.company, actor=user, month=date(2026, 10, 1), refresh=True
    )[0]
    items = [
        ("2026-10-02", "PIX RECEBIDO CLIENTE A", "100.00", "D", 1),
        ("2026-10-01", "TARIFA", "5.00", "C", 1),  # agora ligado a lançamento no Domínio
        ("2026-10-03", "PIX RECEBIDO CLIENTE B", "40.00", "D", 0),
    ]
    agent = job.agent
    assert complete(agent, later, statement_snapshot(later.scope, items=items)).status_code == 200
    later.refresh_from_db()
    result = import_dominio_statement(job=later, account=account, actor=user)
    assert result["created"] is True and result["new"] == 1
    descriptions = sorted(
        NormalizedMovement.objects.filter(financial_account=account).values_list(
            "description", flat=True
        )
    )
    assert descriptions == ["PIX RECEBIDO CLIENTE A", "PIX RECEBIDO CLIENTE B", "TARIFA"]
    assert ReconciliationSourceFile.objects.filter(financial_account=account).count() == 2
    nothing = import_dominio_statement(job=later, account=account, actor=user)
    assert nothing == {"created": False, "new": 0, "month": "2026-10-01"}

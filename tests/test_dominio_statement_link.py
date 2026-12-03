"""D-446: conta bancária vinculada pelo extrato importado no Domínio, sem OFX. Dados sintéticos."""

from __future__ import annotations

import pytest

from apps.hub.account_auto_link import AutoLinkError
from apps.hub.dominio_statement_link import EVIDENCE, link_from_dominio_statement
from apps.hub.ledger_requests import discovery_mapping_month_allowed
from apps.hub.models import ClientCompany, FinancialAccount, ReconciliationLedgerMapping
from test_account_discovery import discovered as discovered_fixture
from test_account_discovery import sources as sources_fixture
from test_account_discovery_navigation import web as web_fixture
from test_discovery_ofx_suggest import discovered_profile as profile_fixture

sources = sources_fixture
discovered_profile = profile_fixture
discovered = discovered_fixture
web = web_fixture
pytestmark = pytest.mark.django_db


def _link(web, organization, account_code=901, months=("2026-09",)):
    company = web["coverage"].company
    return link_from_dominio_statement(
        office=organization,
        company=company,
        account_code=account_code,
        months=list(months),
        actor=web["membership"].user,
        authorized_companies=ClientCompany.objects.filter(pk=company.pk),
    )


def test_statement_account_is_linked_to_the_razao_without_ofx(web, organization):
    account, months = _link(web, organization)
    assert months == ["2026-09"]
    company = web["coverage"].company
    assert (account.ledger_code, account.bank_code) == ("901", "dominio")
    assert account.account_reference == f"dominio-extrato:{company.dominio_code}:901"
    mapping = ReconciliationLedgerMapping.objects.get(financial_account=account)
    assert mapping.scope["bank_account_code"] == 901
    assert discovery_mapping_month_allowed(account, mapping, "2026-09")
    assert EVIDENCE in str(mapping.provenance)
    # Repetir não cria outra conta nem confirma de novo o mesmo mês.
    again, months = _link(web, organization)
    assert again.pk == account.pk and months == []
    assert FinancialAccount.objects.count() == 1


def test_account_outside_the_company_chart_is_refused(web, organization):
    with pytest.raises(AutoLinkError, match="não está no plano"):
        _link(web, organization, account_code=999999)
    assert not FinancialAccount.objects.exists()


def test_command_links_and_reports_what_it_could_not_request(web, organization):
    import io

    from django.core.management import call_command

    company = web["coverage"].company
    out = io.StringIO()
    call_command(
        "ampliar_carteira_dominio",
        "--ator",
        str(web["membership"].user.pk),
        "--vinculo",
        f"{company.dominio_code}:901:2026-09",
        "--vinculo",
        "99999:1:2026-09",
        "--competencia",
        "2026-09",
        stdout=out,
    )
    text = out.getvalue()
    assert f"EMPRESA {company.dominio_code} CONTA 901: vinculada, meses confirmados 2026-09" in text
    assert "EMPRESA 99999: sem cadastro no CICA" in text
    # Sem agente oficial ativo, nada vai para a fila, e o comando diz isso.
    assert "fontes não pedidas" in text and "Razão não pedido" in text
    assert FinancialAccount.objects.filter(ledger_code="901").count() == 1


def test_retry_survives_a_deadlock_with_the_agent_queue(monkeypatch):
    from django.db import OperationalError

    from apps.hub.management.commands import ampliar_carteira_dominio as command

    monkeypatch.setattr("time.sleep", lambda _seconds: None)
    calls = []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise OperationalError("deadlock detected")
        return "ok"

    assert command._retry(flaky) == "ok" and len(calls) == 3
    calls.clear()
    with pytest.raises(OperationalError):
        command._retry(lambda: (_ for _ in ()).throw(OperationalError("deadlock detected")))

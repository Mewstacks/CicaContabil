"""D-432: statement and title position read from the Domínio by the agent."""

from __future__ import annotations

import base64
import hashlib
import json
from datetime import date
from uuid import uuid4

import pytest
from django.core.files.base import ContentFile
from django.urls import reverse

from apps.hub.dominio_source_requests import (
    SourceRequestError,
    load_snapshot,
    month_sources,
    planned_jobs,
    request_month_sources,
)
from apps.hub.models import ClientCompany, ProductModule
from apps.hub.multisource.common import MultisourceError
from apps.hub.multisource.dominio_sources import (
    bank_lines_from_statement,
    position_from_snapshot,
)
from apps.hub.multisource.title_position import PAYABLE, RECEIVABLE
from apps.intelligence.agent_scope import build_portfolio_scope
from apps.intelligence.dominio_sources_contract import (
    VERSION,
    build_scope,
    canonical_hash,
    contract_hash,
    manifest,
    summary,
    validate_scope,
    validate_snapshot,
)
from apps.intelligence.models import DominioSourceCollection, EdgeAgent
from apps.organizations.models import Membership
from apps.platform.models import TenantContract
from test_native_ledger import post

pytestmark = pytest.mark.django_db


def statement_snapshot(scope, *, items=None, accounts=(8,)):
    headers = [
        {
            "company_code": scope["company_code"],
            "statement_id": index,
            "competence": scope["period_start"],
            "account_code": account,
            "opening_balance": "-10.50",
            "nature": "D",
            "origin_code": 1,
        }
        for index, account in enumerate(accounts, 1)
    ]
    if items is None:
        items = [
            ("2026-10-02", "PIX RECEBIDO CLIENTE A", "100.00", "D", 1),
            ("2026-10-01", "TARIFA", "5.00", "C", 0),
        ]
    rows = [
        {
            "company_code": scope["company_code"],
            "statement_id": 1,
            "item_id": index,
            "date": day,
            "description": text,
            "document": None if index == 1 else "123",
            "amount": amount,
            "direction": direction,
            "origin": "I",
            "layout_version": 2,
            "linked_postings": linked,
        }
        for index, (day, text, amount, direction, linked) in enumerate(items, 1)
    ]
    return {
        "version": VERSION,
        "scope_revision": canonical_hash(scope),
        "kind": "statement",
        "coverage": manifest()["coverage"],
        "queries": {"statement_headers": headers, "statement_items": rows},
    }


def settlements_snapshot(scope, rows=None):
    """D-476: baixas do mês; `rows` = (lado, nota, parcela, tipo, número, parte)."""
    from apps.intelligence import dominio_settlements_contract as contract

    if rows is None:
        rows = [("receivable", 20, 1, 1, "30129", "PIAZZA FABRICA DE CALC E ART COURO LTDA")]
    queries = {name: [] for name in contract.QUERIES}
    for side, note, installment, kind, number, party in rows:
        queries[f"{side}_settlements"].append(
            {
                "company_code": scope["company_code"],
                "note_id": note,
                "installment": installment,
                "paid_on": scope["period_start"][:8] + "15",
                "payment_type": kind,
                "amount": "1793.70",
                "payment_number": 1,
                "number": number,
                "posted_on": scope["period_start"][:8] + "07",
                "party_code": note,
                "party_name": party,
            }
        )
    return {
        "version": contract.VERSION,
        "scope_revision": canonical_hash(scope),
        "kind": "settlements",
        "coverage": contract.manifest()["coverage"],
        "queries": queries,
    }


def notes_snapshot(scope, rows=None):
    """D-500: notas do mês; `rows` = (lado, nota, parcela, número, parte, valor, vencimento)."""
    from apps.intelligence import dominio_notes_contract as contract

    if rows is None:
        rows = [("receivable", 40, 1, "31001", "CLIENTE NOVO LTDA", "500.00", "15")]
    queries = {name: [] for name in contract.QUERIES}
    for side, note, installment, number, party, amount, due in rows:
        queries[f"{side}_issued"].append(
            {
                "company_code": scope["company_code"],
                "note_id": note,
                "installment": installment,
                "due_date": scope["period_start"][:8] + due,
                "net_amount": amount,
                "gross_amount": amount,
                "number": number,
                "posted_on": scope["period_start"][:8] + "05",
                "issued_on": scope["period_start"][:8] + "05",
                "party_code": note,
                "party_name": party,
                "party_document": None,
                "situation": "0",
            }
        )
    return {
        "version": contract.VERSION,
        "scope_revision": canonical_hash(scope),
        "kind": "issued_notes",
        "coverage": contract.manifest()["coverage"],
        "queries": queries,
    }


def snapshot_for(job):
    if job.kind == "statement":
        return statement_snapshot(job.scope)
    if job.kind == "settlements":
        return settlements_snapshot(job.scope)
    if job.kind == "issued_notes":
        return notes_snapshot(job.scope)
    return position_snapshot(job.scope)


def position_snapshot(scope):
    company = scope["company_code"]
    queries = {}
    for side in ("receivable", "payable"):
        queries[f"{side}_installments"] = [
            # open, partially paid with interest inside cash (C02)
            {
                "company_code": company,
                "note_id": 10,
                "installment": 1,
                "due_date": "2026-09-10",
                "net_amount": "1000.00",
                "gross_amount": "1000.00",
                "title_number": None,
            },
            {
                "company_code": company,
                "note_id": 10,
                "installment": 2,
                "due_date": "2026-10-10",
                "net_amount": "1000.00",
                "gross_amount": None,
                "title_number": "T2",
            },
            # settled by cash plus discount: superset row that the CICA drops
            {
                "company_code": company,
                "note_id": 11,
                "installment": 1,
                "due_date": "2026-09-05",
                "net_amount": "300.00",
                "gross_amount": "300.00",
                "title_number": None,
            },
            # settled only by type 5 (D-433): superset row that the CICA drops
            {
                "company_code": company,
                "note_id": 11,
                "installment": 2,
                "due_date": "2026-09-20",
                "net_amount": "150.00",
                "gross_amount": "150.00",
                "title_number": None,
            },
        ]
        queries[f"{side}_payments"] = [
            {
                "company_code": company,
                "note_id": 10,
                "installment": 1,
                "paid_on": "2026-09-12",
                "payment_type": 1,
                "amount": "410.00",
                "payment_number": 1,
            },
            {
                "company_code": company,
                "note_id": 10,
                "installment": 1,
                "paid_on": "2026-09-12",
                "payment_type": 2,
                "amount": "10.00",
                "payment_number": 1,
            },
            {
                "company_code": company,
                "note_id": 11,
                "installment": 1,
                "paid_on": "2026-09-06",
                "payment_type": 1,
                "amount": "290.00",
                "payment_number": 1,
            },
            {
                "company_code": company,
                "note_id": 11,
                "installment": 1,
                "paid_on": "2026-09-06",
                "payment_type": 4,
                "amount": "10.00",
                "payment_number": 1,
            },
            # type 5 settles principal (D-433): partial on 10/2, full on 11/2
            {
                "company_code": company,
                "note_id": 10,
                "installment": 2,
                "paid_on": "2026-09-15",
                "payment_type": 5,
                "amount": "200.00",
                "payment_number": 1,
            },
            {
                "company_code": company,
                "note_id": 11,
                "installment": 2,
                "paid_on": "2026-09-18",
                "payment_type": 5,
                "amount": "150.00",
                "payment_number": 1,
            },
        ]
        queries[f"{side}_notes"] = [
            {
                "company_code": company,
                "note_id": 10,
                "number": "29740",
                "series": "1",
                "posted_on": "2026-09-01",
                "issued_on": "2026-09-01",
                "party_code": 501,
                "situation": "0",
            },
            {
                "company_code": company,
                "note_id": 11,
                "number": "29741",
                "series": "1",
                "posted_on": "2026-09-01",
                "issued_on": None,
                "party_code": 999,
                "situation": "0",
            },
        ]
        queries[f"{side}_parties"] = [
            {
                "company_code": company,
                "party_code": 501,
                # CHAR do SQL Anywhere com controle de preenchimento, como no Domínio real (V-492).
                "name": "CLIENTE A\x00\x1a",
                "document": "00000000000191",
            },
        ]
    return {
        "version": VERSION,
        "scope_revision": canonical_hash(scope),
        "kind": "title_position",
        "coverage": manifest()["coverage"],
        "queries": queries,
    }


def encode(data):
    return json.dumps(data, ensure_ascii=False).encode()


def test_manifest_and_scopes():
    assert manifest()["version"] == VERSION and len(contract_hash()) == 64
    scope = build_scope(
        capture_id=str(uuid4()), company_code=37, kind="statement", month=date(2026, 12, 9)
    )
    assert scope["period_start"] == "2026-12-01" and scope["period_end_exclusive"] == "2027-01-01"
    position = build_scope(
        capture_id=str(uuid4()), company_code=37, kind="title_position", month=date(2026, 10, 1)
    )
    assert position["cut_exclusive"] == "2026-10-01" and set(position) == {
        "capture_id",
        "company_code",
        "kind",
        "cut_exclusive",
    }
    for broken in (
        dict(scope, period_end_exclusive="2027-02-01"),
        dict(scope, company_code=True),
        dict(position, cut_exclusive="2026-10-15"),
        dict(position, kind="payroll"),
        {**position, "period_start": "2026-10-01"},
    ):
        with pytest.raises(ValueError):
            validate_scope(broken)


def test_statement_snapshot_validation_and_bank_lines():
    scope = build_scope(
        capture_id=str(uuid4()), company_code=37, kind="statement", month=date(2026, 10, 1)
    )
    data = statement_snapshot(scope)
    checked = validate_snapshot(encode(data), scope)
    assert summary(checked) == {
        "kind": "statement",
        "statements": 1,
        "accounts": [8],
        "items": 2,
        "linked_items": 1,
    }
    period, lines = bank_lines_from_statement(checked)
    assert period == date(2026, 10, 1)
    assert [(line.occurred_on.day, line.amount_cents) for line in lines] == [(1, -500), (2, 10_000)]
    assert lines[1].description == "PIX RECEBIDO CLIENTE A" and lines[1].document == ""
    for mutate in (
        lambda d: d["queries"]["statement_items"].append(dict(d["queries"]["statement_items"][0])),
        lambda d: d["queries"]["statement_items"][0].update(statement_id=9),
        lambda d: d["queries"]["statement_items"][0].update(company_code=38),
        lambda d: d["queries"]["statement_headers"][0].update(competence="2026-11-01"),
        lambda d: d["queries"]["statement_items"][0].update(amount="1.0"),
        lambda d: d["queries"]["statement_items"][0].pop("origin"),
        lambda d: d.update(scope_revision="0" * 64),
    ):
        broken = json.loads(encode(data))
        mutate(broken)
        with pytest.raises(ValueError):
            validate_snapshot(encode(broken), scope)
    two = validate_snapshot(encode(statement_snapshot(scope, accounts=(8, 9))), scope)
    with pytest.raises(MultisourceError, match="mais de uma conta"):
        bank_lines_from_statement(two)
    odd = statement_snapshot(scope, items=[("2026-10-02", "X", "1.00", "S", 0)])
    with pytest.raises(MultisourceError, match="fora do formato"):
        bank_lines_from_statement(validate_snapshot(encode(odd), scope))


def test_position_balance_follows_d394_and_drops_settled_rows():
    scope = build_scope(
        capture_id=str(uuid4()), company_code=37, kind="title_position", month=date(2026, 10, 1)
    )
    checked = validate_snapshot(encode(position_snapshot(scope)), scope)
    assert summary(checked)["receivable"] == {
        "installments": 4,
        "payments": 6,
        "notes": 2,
        "parties": 1,
        "notes_without_party": 1,
    }
    for kind in (RECEIVABLE, PAYABLE):
        position = position_from_snapshot(
            checked,
            kind,
            company_name="Empresa",
            company_cnpj="11222333000181",
            cut=date(2026, 10, 1),
        )
        assert position.kind == kind and position.emitted_on == date(2026, 9, 30)
        rows = [
            (i.document, i.ordinal, i.count, i.balance_cents, i.status)
            for i in position.installments
        ]
        # 410 cash includes 10 of interest: principal 400, balance 600; note 29741 is settled.
        # 200 of type 5 (D-433) settle principal of 29740/2; 29741/2 is settled only by type 5.
        assert rows == [("29740", 1, 2, 60_000, "Parcial"), ("29740", 2, 2, 80_000, "Parcial")]
        assert position.installments[1].returned_cents == 20_000
        first = position.installments[0]
        assert (first.party_code, first.party_name, first.paid_cents, first.interest_cents) == (
            "501",
            "CLIENTE A",
            41_000,
            1_000,
        )
        assert position.reported_balance_cents == 140_000 and position.warnings == ()
        # D-440: o bruto vem da fonte (igual ao líquido: sem retenção); bruto nulo fica 0.
        assert [i.gross_cents for i in position.installments] == [100_000, 0]
        assert [i.withheld_cents for i in position.installments] == [0, 0]


def test_position_contract_refuses_orphans_and_future_rows():
    scope = build_scope(
        capture_id=str(uuid4()), company_code=37, kind="title_position", month=date(2026, 10, 1)
    )
    data = position_snapshot(scope)
    for mutate in (
        lambda d: d["queries"]["receivable_payments"][0].update(paid_on="2026-10-01"),
        lambda d: d["queries"]["receivable_payments"][0].update(installment=7),
        lambda d: d["queries"]["receivable_notes"].pop(),
        lambda d: d["queries"]["payable_notes"][0].update(posted_on="2026-10-02"),
        lambda d: d["queries"]["payable_parties"][0].update(party_code=777),
        lambda d: d["queries"].pop("payable_parties"),
    ):
        broken = json.loads(encode(data))
        mutate(broken)
        with pytest.raises(ValueError):
            validate_snapshot(encode(broken), scope)


@pytest.fixture
def source_office(organization, user, membership, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "private"
    settings.EDGE_AGENT_MTLS_REQUIRED = False
    ProductModule.objects.create(organization=organization, code="reconciliation", enabled=True)
    TenantContract.objects.create(
        organization=organization, status="active", selected_modules=["reconciliation"]
    )
    company = ClientCompany.objects.create(
        organization=organization,
        name="Sintética",
        dominio_code="37",
        cnpj_masked="11.222.333/0001-81",
    )
    agent = EdgeAgent.objects.create(
        organization=organization,
        label="Sintético",
        fingerprint="test",
        shared_secret="synthetic-sources-only",
        is_official=True,
        sync_scope=build_portfolio_scope(
            organization=organization,
            start=date(2026, 9, 1),
            end=date(2026, 9, 30),
            company_status_map={"A": True},
            active_only=True,
        ),
    )
    return agent, company, user


def complete(agent, job, data):
    content = encode(data)
    return post(
        agent,
        "agent-v2-sources-complete",
        {
            "scope_revision": job.scope_revision,
            "contract_hash": job.contract_hash,
            "content_sha256": hashlib.sha256(content).hexdigest(),
            "content_base64": base64.b64encode(content).decode(),
        },
        job=job,
    )


def test_request_queue_capture_and_reuse(source_office):
    agent, company, user = source_office
    jobs = request_month_sources(company=company, actor=user, month=date(2026, 10, 1))
    assert [(job.kind, job.reference_month) for job in jobs] == [
        ("statement", date(2026, 10, 1)),
        ("title_position", date(2026, 10, 1)),
        ("title_position", date(2026, 11, 1)),
        ("settlements", date(2026, 10, 1)),  # D-476
        ("issued_notes", date(2026, 10, 1)),  # D-500
    ]
    assert [
        job.pk
        for job in request_month_sources(company=company, actor=user, month=date(2026, 10, 1))
    ] == [job.pk for job in jobs]
    # November reuses October's closing position as its opening position.
    november = request_month_sources(company=company, actor=user, month=date(2026, 11, 1))
    assert november[1].pk == jobs[2].pk and DominioSourceCollection.objects.count() == 9
    assert planned_jobs(date(2026, 12, 1))[2][1] == date(2027, 1, 1)

    old = post(agent, "agent-v2-sources-next", {"version": "1.0.13"})
    assert old.status_code == 400
    queued = post(agent, "agent-v2-sources-next", {"version": "1.0.14"})
    assert queued.status_code == 200, queued.content
    statement = jobs[0]
    assert queued.json()["job"] == {
        "id": str(statement.pk),
        "version": VERSION,
        "scope": statement.scope,
        "scope_revision": statement.scope_revision,
        "contract_hash": contract_hash(),
    }
    data = statement_snapshot(statement.scope)
    response = complete(agent, statement, data)
    assert response.status_code == 200, response.content
    assert response.json()["result"]["items"] == 2
    statement.refresh_from_db()
    assert statement.state == "captured" and statement.size_bytes == len(encode(data))
    assert complete(agent, statement, data).status_code == 200  # idempotent retry
    assert (
        load_snapshot(statement)["queries"]["statement_items"][0]["description"]
        == "PIX RECEBIDO CLIENTE A"
    )
    assert month_sources(company, date(2026, 10, 1))["statement"].pk == statement.pk

    wrong = statement_snapshot(statement.scope)
    wrong["queries"]["statement_items"][0]["amount"] = "1.00"
    assert complete(agent, statement, wrong).status_code == 409

    opening = jobs[1]
    failed = post(
        agent,
        "agent-v2-sources-failure",
        {
            "scope_revision": opening.scope_revision,
            "contract_hash": opening.contract_hash,
            "code": "source_unavailable",
        },
        job=opening,
    )
    assert failed.status_code == 200 and failed.json()["state"] == "failed"
    with pytest.raises(SourceRequestError, match="ainda não foi recebida"):
        load_snapshot(DominioSourceCollection.objects.get(pk=opening.pk))
    again = request_month_sources(company=company, actor=user, month=date(2026, 10, 1))
    assert again[1].pk != opening.pk and again[1].state == "queued"


def test_request_needs_official_agent_and_tampered_file_is_refused(source_office):
    agent, company, user = source_office
    agent.is_official = False
    agent.save(update_fields=["is_official"])
    with pytest.raises(SourceRequestError, match="agente oficial"):
        request_month_sources(company=company, actor=user, month=date(2026, 10, 1))
    agent.is_official = True
    agent.save(update_fields=["is_official"])
    job = request_month_sources(company=company, actor=user, month=date(2026, 10, 1))[0]
    assert complete(agent, job, statement_snapshot(job.scope)).status_code == 200
    job.refresh_from_db()
    job.content.save(job.content.name.rsplit("/", 1)[-1], ContentFile(b"{}"), save=True)
    with pytest.raises(SourceRequestError, match="não confere"):
        load_snapshot(job)


def test_requester_without_access_never_reaches_the_agent(source_office):
    agent, company, user = source_office
    job = request_month_sources(company=company, actor=user, month=date(2026, 10, 1))[0]
    Membership.objects.filter(user=user).update(is_active=False)
    response = post(agent, "agent-v2-sources-next", {"version": "1.0.14"})
    assert response.status_code == 200 and response.json()["job"] is None
    job.refresh_from_db()
    assert job.state == "review" and job.error_code == "scope_invalid"


def test_month_close_screen_uses_dominio_sources(source_office, client):
    agent, company, user = source_office
    client.force_login(user)
    url = reverse("hub:reconciliation-multisource")
    requested = client.post(
        url, {"company": company.pk, "month": "2026-10", "action": "request_dominio"}
    )
    assert requested.status_code == 200, requested.content.decode()[:500]
    page = requested.content.decode()
    assert "Pedido enviado ao agente: 5 fontes na fila" in page and "Aguardando o agente" in page
    missing = client.post(
        url, {"company": company.pk, "month": "2026-10", "use_dominio": "on", "action": "simulate"}
    )
    assert missing.status_code == 400 and "ainda não recebido" in missing.content.decode()
    for job in DominioSourceCollection.objects.order_by("created_at"):
        data = snapshot_for(job)
        assert complete(agent, job, data).status_code == 200
    simulated = client.post(
        url, {"company": company.pk, "month": "2026-10", "use_dominio": "on", "action": "simulate"}
    )
    body = simulated.content.decode()
    assert simulated.status_code == 200, body[:800]
    assert "Resultado de 10/2026" in body and "2 movimentos" in body
    no_statement = client.post(url, {"company": company.pk, "action": "simulate"})
    assert (
        no_statement.status_code == 400
        and "Envie o extrato ou use o extrato" in no_statement.content.decode()
    )


def test_command_reads_exported_dominio_sources(tmp_path):
    """V-509: o comando usa as coletas exportadas no lugar do PDF e dos .xls (D-432)."""
    from django.core.management import call_command
    from django.core.management.base import CommandError

    from apps.hub.management.commands.simular_multifontes import _dominio_sources

    exported = {}
    for label, kind, month in (
        ("statement", "statement", date(2026, 10, 1)),
        ("opening_position", "title_position", date(2026, 10, 1)),
        ("closing_position", "title_position", date(2026, 11, 1)),
    ):
        scope = build_scope(capture_id=str(uuid4()), company_code=37, kind=kind, month=month)
        data = statement_snapshot(scope) if kind == "statement" else position_snapshot(scope)
        snapshot = validate_snapshot(encode(data), scope)
        exported[label] = {"meta": {"reference_month": str(month)}, "snapshot": snapshot}
        (tmp_path / f"{label}.json").write_text(json.dumps(exported[label], default=str))
    sources = _dominio_sources(tmp_path, "11222333000181")
    assert sources["period_start"] == date(2026, 10, 1)
    assert [line.amount_cents for line in sources["bank_lines"]] == [-500, 10_000]
    assert set(sources["positions"]) == {
        "receivables",
        "payables",
        "reference_receivables",
        "reference_payables",
    }
    assert sources["positions"]["reference_payables"].emitted_on == date(2026, 10, 31)
    out = tmp_path / "saida"
    with pytest.raises(CommandError, match="um dos dois"):
        call_command("simular_multifontes", "--saida", str(out))
    with pytest.raises(CommandError, match="tire os"):
        call_command(
            "simular_multifontes",
            "--fontes-dominio",
            str(tmp_path),
            "--receber",
            str(tmp_path / "x.xls"),
            "--saida",
            str(out),
        )
    (tmp_path / "statement.json").write_text("{")
    with pytest.raises(CommandError, match="inválida"):
        _dominio_sources(tmp_path, "")


def test_empty_statement_is_asked_again_and_refresh_renews_received_sources(source_office):
    """D-444: extrato vazio não é reaproveitado; `refresh` busca de novo o que já chegou."""
    agent, company, user = source_office
    jobs = request_month_sources(company=company, actor=user, month=date(2026, 10, 1))
    statement, opening, closing, _settlements, _notes = jobs
    empty = statement_snapshot(statement.scope, items=[], accounts=())
    assert complete(agent, statement, empty).status_code == 200
    for job in (opening, closing):
        assert complete(agent, job, position_snapshot(job.scope)).status_code == 200
    again = request_month_sources(company=company, actor=user, month=date(2026, 10, 1))
    assert again[0].pk != statement.pk and again[0].state == "queued"  # extrato vazio
    assert [job.pk for job in again[1:3]] == [opening.pk, closing.pk]  # posições reaproveitadas
    assert month_sources(company, date(2026, 10, 1))["statement"].pk == again[0].pk
    # O pedido ainda na fila é reaproveitado, com ou sem `refresh`.
    renewed = request_month_sources(
        company=company, actor=user, month=date(2026, 10, 1), refresh=True
    )
    assert renewed[0].pk == again[0].pk
    assert renewed[1].pk != opening.pk and renewed[2].pk != closing.pk
    assert {job.state for job in renewed} == {"queued"}
    assert DominioSourceCollection.objects.filter(company=company).count() == 8


def test_month_close_screen_refreshes_sources_and_guards_the_test_company(source_office, client):
    """D-444/D-445: “Buscar de novo” pela tela; arquivo de teste nunca na empresa real."""
    agent, company, user = source_office
    client.force_login(user)
    url = reverse("hub:reconciliation-multisource")
    client.post(url, {"company": company.pk, "month": "2026-10", "action": "request_dominio"})
    for job in DominioSourceCollection.objects.order_by("created_at"):
        data = snapshot_for(job)
        assert complete(agent, job, data).status_code == 200
    page = client.get(url).content.decode()
    assert "Buscar de novo" in page and "Arquivo para a empresa de teste" in page
    again = client.post(
        url, {"company": company.pk, "month": "2026-10", "action": "refresh_dominio"}
    )
    assert "5 fontes na fila" in again.content.decode()
    assert DominioSourceCollection.objects.filter(company=company).count() == 10
    base = {"company": company.pk, "month": "2026-10", "use_dominio": "on", "action": "zip"}
    real = client.post(url, {**base, "test_company": "37"})
    assert real.status_code == 400 and "Esta é a empresa real" in real.content.decode()
    for job in DominioSourceCollection.objects.filter(state="queued").order_by("created_at"):
        data = snapshot_for(job)
        assert complete(agent, job, data).status_code == 200
    no_chart = client.post(url, {**base, "test_company": "9037", "bank_account": "8"})
    assert no_chart.status_code == 400
    assert "exige o plano de contas" in no_chart.content.decode()


def test_statement_with_two_accounts_is_read_by_the_chosen_account():
    """D-446: com mais de uma conta no mês, a conta contábil escolhe o extrato."""
    scope = build_scope(
        capture_id=str(uuid4()), company_code=37, kind="statement", month=date(2026, 10, 1)
    )
    two = validate_snapshot(encode(statement_snapshot(scope, accounts=(8, 9))), scope)
    with pytest.raises(MultisourceError, match="informe a conta contábil"):
        bank_lines_from_statement(two)
    _period, lines = bank_lines_from_statement(two, account=8)
    assert [line.amount_cents for line in lines] == [-500, 10_000]  # itens do extrato da conta 8
    _period, other = bank_lines_from_statement(two, account=9)
    assert other == []
    with pytest.raises(MultisourceError, match="na conta 7"):
        bank_lines_from_statement(two, account=7)


def test_settlements_contract_and_queue_by_agent_version(source_office):
    """D-476: baixas do mês com contrato próprio; o agente 1.0.14 nunca recebe essa leitura."""
    from apps.hub.dominio_source_requests import month_settlements
    from apps.intelligence import dominio_settlements_contract as settlements

    agent, company, user = source_office
    assert len(settlements.contract_hash()) == 64 and settlements.contract_hash() != contract_hash()
    jobs = request_month_sources(
        company=company,
        actor=user,
        month=date(2026, 10, 1),
        kinds=frozenset({"title_position", "settlements"}),
    )
    job = jobs[-1]
    assert job.kind == "settlements" and job.scope["period_start"] == "2026-10-01"
    assert job.contract_hash == settlements.contract_hash()
    for broken in (
        dict(job.scope, period_end_exclusive="2026-12-01"),
        dict(job.scope, kind="statement"),
        {**job.scope, "cut_exclusive": "2026-10-01"},
    ):
        with pytest.raises(ValueError):
            settlements.validate_scope(broken)

    seen = []
    for _ in range(3):  # 1.0.14 takes the two positions and then nothing
        response = post(agent, "agent-v2-sources-next", {"version": "1.0.14"})
        found = response.json()["job"]
        if found is None:
            break
        seen.append(found["id"])
        current = DominioSourceCollection.objects.get(pk=found["id"])
        assert complete(agent, current, position_snapshot(current.scope)).status_code == 200
    assert str(job.pk) not in seen and len(seen) == 2
    job.refresh_from_db()
    assert job.state == "queued"

    response = post(agent, "agent-v2-sources-next", {"version": "1.0.15"})
    assert response.json()["job"] == {
        "id": str(job.pk),
        "version": settlements.VERSION,
        "scope": job.scope,
        "scope_revision": job.scope_revision,
        "contract_hash": settlements.contract_hash(),
    }
    wrong = settlements_snapshot(job.scope)
    wrong["queries"]["receivable_settlements"][0]["paid_on"] = "2026-11-02"
    assert complete(agent, job, wrong).status_code == 400
    mixed = settlements_snapshot(
        job.scope,
        [("payable", 7, 1, 1, "55", "FORNECEDOR A"), ("payable", 7, 2, 1, "56", "FORNECEDOR A")],
    )
    assert complete(agent, job, mixed).status_code == 400  # same note, two numbers
    data = settlements_snapshot(job.scope)
    response = complete(agent, job, data)
    assert response.status_code == 200, response.content
    assert response.json()["result"]["receivable"] == {"payments": 1, "notes": 1}
    job.refresh_from_db()
    assert month_settlements(company, date(2026, 10, 1)).pk == job.pk
    assert load_snapshot(job)["queries"]["receivable_settlements"][0]["number"] == "30129"
    # Received: asked again, it is reused like the positions (D-432).
    again = request_month_sources(
        company=company, actor=user, month=date(2026, 10, 1), kinds=frozenset({"settlements"})
    )
    assert [item.pk for item in again] == [job.pk]

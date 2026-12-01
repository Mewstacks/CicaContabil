"""F3 do MCP do Dominio (D-444, D-445): o que a auditoria de 01/12 achou no gateway, com teste."""

from __future__ import annotations

import json
import secrets
from datetime import timedelta
from typing import Any
from unittest.mock import patch

import pytest
from django.test import Client
from django.utils import timezone
from oauth2_provider.models import get_application_model

from apps.accounts.models import User
from apps.audit.models import AuditEvent
from apps.hub.models import ClientCompany, CompanyAccessGrant
from apps.intelligence.models import EdgeAgent
from apps.mcpgateway import jobs, signing, tasks
from apps.mcpgateway.models import McpJob, McpSetting
from apps.organizations.models import Membership, Organization
from mcp_gateway_support import (
    PASSWORD,
    authorize_params,
    browser,
    full_flow,
    make_user,
    pkce,
    register,
    rpc,
)
from test_mcp_connector_queue import (
    CLAIM,
    RESULT,
    enable,
    envelope,
    make_agent,
    make_job,
    seen,
    signed,
)

pytestmark = pytest.mark.django_db(databases=["default", "knowledge"])

# o mesmo vetor fixo do agente Python (`dominio-mcp/tests/test_agent.py`) e do .NET (F4)
VECTOR_SIGNATURE = "e6f7bfbebe994f6c9b27d302d2c6a9712b045156f3e56d0f409d7381c9a9df36"


@pytest.fixture
def gateway(settings: Any) -> None:
    from mcp_gateway_support import configure

    configure(settings)


def tool_names(client: Client, token: str) -> set[str]:
    return {t["name"] for t in rpc(client, token, "tools/list").json()["result"]["tools"]}


def member_token(org: Organization, companies: list[ClientCompany], role: str) -> str:
    user = User.objects.create_user(email=f"{role}@x.test", password=PASSWORD, full_name=role)
    membership = Membership.objects.create(organization=org, user=user, role=role)
    for company in companies:
        CompanyAccessGrant.objects.create(
            organization=org,
            membership=membership,
            company=company,
            capabilities=["read"],
            modules=[],
        )
    _cid, token, _r = full_flow(browser(user), org)
    return token


class TestCompanyScope:
    """D-444 (MCP-4): as ferramentas do Dominio leem a carteira inteira."""

    def setup_office(self) -> tuple[Organization, list[ClientCompany]]:
        org = Organization.objects.create(name="A", slug="a")
        enable(org)
        companies = [
            ClientCompany.objects.create(organization=org, name=f"Empresa {n}") for n in (1, 2)
        ]
        agent, _ = make_agent(org)
        seen(agent)
        return org, companies

    def test_partial_member_sees_cica_tools_but_not_dominio_tools(self, gateway: None) -> None:
        org, companies = self.setup_office()
        token = member_token(org, companies[:1], Membership.Role.OPERATOR)
        names = tool_names(Client(), token)
        assert "list_obligations" in names
        assert not names & jobs.dominio_tool_names()
        reply = rpc(Client(), token, "tools/call", {"name": "empresas", "arguments": {}})
        assert reply.json()["error"]["code"] == -32602
        assert McpJob.objects.count() == 0

    def test_member_with_every_company_sees_them(self, gateway: None) -> None:
        org, companies = self.setup_office()
        token = member_token(org, companies, Membership.Role.OPERATOR)
        assert len(tool_names(Client(), token) & jobs.dominio_tool_names()) == 11

    def test_owner_sees_them(self, gateway: None) -> None:
        org, _ = self.setup_office()
        _cid, token, _r = full_flow(browser(make_user("dono@x.test", org)), org)
        assert len(tool_names(Client(), token) & jobs.dominio_tool_names()) == 11

    def test_office_without_companies_is_not_a_free_pass_for_members(self, gateway: None) -> None:
        org = Organization.objects.create(name="A", slug="a")
        membership_user = User.objects.create_user(
            email="m@x.test", password=PASSWORD, full_name="m"
        )
        membership = Membership.objects.create(
            organization=org, user=membership_user, role=Membership.Role.OPERATOR
        )
        assert not jobs.sees_every_company(membership)
        owner = Membership.objects.create(
            organization=org,
            user=User.objects.create_user(email="d@x.test", password=PASSWORD, full_name="d"),
            role=Membership.Role.OWNER,
        )
        assert jobs.sees_every_company(owner)


class TestSwitchOnTheAgentSide:
    def test_switch_off_hands_out_nothing_and_expires_the_queue(self, gateway: None) -> None:
        org = Organization.objects.create(name="A", slug="a")
        agent, secret = make_agent(org)
        job = make_job(org)  # chave nunca ligada
        assert signed(Client(), CLAIM, agent, secret, {}).json() == {"job": None}
        job.refresh_from_db()
        assert job.status == McpJob.Status.EXPIRED and job.error_code == "conector_desligado"


class TestSignatureV2:
    def test_contract_vector(self) -> None:
        assert (
            signing.sign(
                "segredo-de-teste",
                method="post",
                path="/api/agent/v2/mcp/claim",
                agent_id="7f1c9a52-0d7e-4b8a-9c3e-2a6f0b1d4e55",
                timestamp="1764600000",
                nonce="nonce-de-teste-0123456789",
                body=b'{"wait":10}',
            )
            == VECTOR_SIGNATURE
        )

    def test_a_replayed_request_is_refused(self, gateway: None) -> None:
        org = Organization.objects.create(name="A", slug="a")
        enable(org)
        agent, secret = make_agent(org)
        nonce = secrets.token_urlsafe(24)
        assert signed(Client(), CLAIM, agent, secret, {}, nonce=nonce).status_code == 200
        assert signed(Client(), CLAIM, agent, secret, {}, nonce=nonce).status_code == 401

    def test_a_signature_for_another_path_is_refused(self, gateway: None) -> None:
        org = Organization.objects.create(name="A", slug="a")
        agent, secret = make_agent(org)
        reply = signed(Client(), CLAIM, agent, secret, {}, sign_path=RESULT)
        assert reply.status_code == 401

    def test_the_old_v1_signature_alone_is_refused(self, gateway: None) -> None:
        import hashlib
        import hmac

        org = Organization.objects.create(name="A", slug="a")
        agent, secret = make_agent(org)
        ts = str(int(timezone.now().timestamp()))
        v1 = hmac.new(secret.encode(), ts.encode() + b".{}", hashlib.sha256).hexdigest()
        reply = Client().post(
            CLAIM,
            b"{}",
            content_type="application/json",
            headers={
                "X-Hub-Agent-ID": str(agent.id),
                "X-Hub-Agent-Timestamp": ts,
                "X-Hub-Agent-Signature": v1,
            },
        )
        assert reply.status_code == 401

    def test_the_old_routes_are_gone(self, gateway: None) -> None:
        assert Client().post("/api/agent/mcp/claim", b"{}", "application/json").status_code == 404


class TestResultEndpoint:
    def test_invalid_job_id_is_400_not_500(self, gateway: None) -> None:
        org = Organization.objects.create(name="A", slug="a")
        agent, secret = make_agent(org)
        reply = signed(Client(), RESULT, agent, secret, {"id": "nao-e-uuid", "envelope": {}})
        assert reply.status_code == 400

    def test_job_lifecycle_is_audited(self, gateway: None) -> None:
        org = Organization.objects.create(name="A", slug="a")
        enable(org)
        agent, secret = make_agent(org)
        job = make_job(org)
        signed(Client(), CLAIM, agent, secret, {})
        signed(Client(), RESULT, agent, secret, {"id": str(job.id), "envelope": envelope(job)})
        actions = list(
            AuditEvent.objects.filter(action__startswith="mcpgateway.job_")
            .order_by("occurred_at")
            .values_list(
                "action", flat=True
            )
        )
        assert actions == ["mcpgateway.job_claimed", "mcpgateway.job_done"]


class TestConnectorScreen:
    def test_the_official_agent_is_not_disconnected_from_the_mcp_screen(
        self, gateway: None
    ) -> None:
        org = Organization.objects.create(name="A", slug="a")
        owner = make_user("dono@x.test", org)
        agent, _ = make_agent(org)
        EdgeAgent.objects.filter(pk=agent.pk).update(is_official=True)
        web = browser(owner)
        web.post("/app/conector-mcp/", {"action": "revogar-agente", "id": str(agent.id)})
        agent.refresh_from_db()
        assert agent.status == EdgeAgent.Status.ACTIVE and agent.is_official


class TestConsentScreen:
    def test_no_office_with_the_switch_on_means_no_authorize_button(self, gateway: None) -> None:
        org = Organization.objects.create(name="A", slug="a")
        web = browser(make_user("dono@x.test", org, switch_on=False))
        _verifier, challenge = pkce()
        page = web.get("/oauth/authorize/", authorize_params(register(Client()), challenge))
        html = page.content.decode()
        assert page.status_code == 200
        assert "Nenhum escritório seu está com o conector MCP ligado" in html
        assert 'name="allow"' not in html

    def test_posting_an_office_with_the_switch_off_issues_no_code(self, gateway: None) -> None:
        on = Organization.objects.create(name="Ligado", slug="ligado")
        off = Organization.objects.create(name="Desligado", slug="desligado")
        person = make_user("dono@x.test", on, off)
        McpSetting.objects.filter(organization=off).update(enabled=False)
        from mcp_gateway_support import consent

        reply = consent(browser(person), register(Client()), off)
        assert getattr(reply, "status_code", None) == 200  # formulario recusado, sem codigo


class TestHousekeeping:
    def test_payload_is_cleared_after_a_day_and_rows_after_thirty(self) -> None:
        org = Organization.objects.create(name="A", slug="a")
        now = timezone.now()
        old = McpJob.objects.create(
            organization=org,
            tool="empresas",
            arguments={"limite": 3},
            status=McpJob.Status.DONE,
            result={"linhas": [[1, "ACME"]]},
            finished_at=now - timedelta(hours=25),
        )
        fresh = McpJob.objects.create(
            organization=org,
            tool="empresas",
            arguments={"limite": 3},
            status=McpJob.Status.DONE,
            result={"linhas": [[1, "ACME"]]},
            finished_at=now - timedelta(hours=1),
        )
        ancient = make_job(org)
        McpJob.objects.filter(pk=ancient.pk).update(created_at=now - timedelta(days=31))
        assert tasks.purge_jobs(now) == {"limpos": 1, "apagados": 1}
        old.refresh_from_db()
        fresh.refresh_from_db()
        assert old.arguments == {} and old.result is None
        assert fresh.result == {"linhas": [[1, "ACME"]]}
        assert not McpJob.objects.filter(pk=ancient.pk).exists()

    def test_unused_dynamic_clients_are_removed_after_a_week(self, gateway: None) -> None:
        application = get_application_model()
        client_id = register(Client())
        app = application.objects.get(client_id=client_id)
        assert tasks.purge_stale_clients() == 0
        application.objects.filter(pk=app.pk).update(created=timezone.now() - timedelta(days=8))
        assert tasks.purge_stale_clients() == 1

    def test_used_clients_stay(self, gateway: None) -> None:
        org = Organization.objects.create(name="A", slug="a")
        client_id, _token, _r = full_flow(browser(make_user("dono@x.test", org)), org)
        application = get_application_model()
        application.objects.filter(client_id=client_id).update(
            created=timezone.now() - timedelta(days=30)
        )
        assert tasks.purge_stale_clients() == 0

    def test_scheduled_sweep_expires_stale_jobs(self) -> None:
        org = Organization.objects.create(name="A", slug="a")
        enable(org)
        job = make_job(org)
        McpJob.objects.filter(pk=job.pk).update(created_at=timezone.now() - timedelta(minutes=5))
        assert tasks.sweep_jobs() == 1
        job.refresh_from_db()
        assert job.status == McpJob.Status.EXPIRED


def test_rate_limit_window_is_shared_across_processes() -> None:
    """Com `time.monotonic` cada processo (zero diferente) contava a propria janela."""
    from apps.common.ratelimit import rate_limited

    with patch("apps.common.ratelimit.time.time", return_value=1_764_600_000.0):
        with patch("apps.common.ratelimit.time.monotonic", return_value=10.0):
            assert not rate_limited("f3-teste", limit=1, window_seconds=60)
        with patch("apps.common.ratelimit.time.monotonic", return_value=99_999.0):
            assert rate_limited("f3-teste", limit=1, window_seconds=60)


def test_registration_is_audited_without_the_client_id(gateway: None) -> None:
    client_id = register(Client())
    event = AuditEvent.objects.get(action="mcpgateway.client_registered")
    assert client_id not in json.dumps(event.metadata)

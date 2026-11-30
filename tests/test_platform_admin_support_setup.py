"""O admin da plataforma, em sessão de suporte, faz o setup do escritório como um dono faria.

Cobre o que ficava barrado por `support_session is None`: enviar e revogar o e-CNPJ, pedir
procurações, parear o agente do Domínio e salvar o mapa DRE. Os outros papéis da plataforma
continuam sem nada disso, e a assinatura (cobrança) continua fora do suporte.
"""

from __future__ import annotations

import pytest
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse

from apps.audit.models import AuditEvent
from apps.hub.models import NfseSync, OfficeCertificate
from apps.organizations.models import Membership
from apps.platform.models import PlatformAccess, SupportSession
from pki_support import make_pfx
from test_nfse_procuracao import OFFICE_CNPJ
from test_nfse_procuracao_views import PASSWORD, SETTINGS, URL, World
from test_platform_admin_support_full_view import _open, _platform_client

pytestmark = pytest.mark.django_db


def _admin_in_support(world: World, email: str = "admin@setup.test") -> tuple[Client, object]:
    client, admin = _platform_client(PlatformAccess.Role.ADMIN, email)
    _open(client, world.office)
    return client, admin


def _upload(client: Client, **extra: object) -> object:
    return client.post(
        reverse(SETTINGS),
        {
            "action": "upload-certificate",
            "pfx": SimpleUploadedFile("e.pfx", make_pfx(password=PASSWORD, cnpj=OFFICE_CNPJ)),
            "password": extra.pop("password", PASSWORD),
        },
        follow=True,
    )


def test_admin_support_sees_the_e_cnpj_actions() -> None:
    world = World()
    client, _ = _admin_in_support(world)

    page = client.get(reverse(SETTINGS)).content.decode()

    assert 'data-modal-open="ecnpj-upload"' in page
    assert "Enviar e-CNPJ" in client.get(reverse(URL)).content.decode()


def test_admin_support_uploads_and_revokes_the_e_cnpj_and_it_is_audited() -> None:
    world = World()
    client, admin = _admin_in_support(world)

    response = _upload(client)

    assert response.status_code == 200
    certificate = OfficeCertificate.objects.get(organization=world.office)
    assert certificate.uploaded_by == admin
    assert AuditEvent.objects.filter(
        action="hub.office_certificate.uploaded", actor=admin, organization=world.office
    ).exists()
    assert not Membership.objects.filter(user=admin).exists()

    client.post(reverse(SETTINGS), {"action": "revoke-certificate"})
    certificate.refresh_from_db()
    assert certificate.revoked_at is not None


def test_admin_support_asks_for_procuracoes() -> None:
    world = World()
    client, _ = _admin_in_support(world)
    client.get(reverse(URL))
    NfseSync.objects.filter(company=world.padaria).update(
        procuracao_status=NfseSync.ProcuracaoStatus.OK
    )

    response = client.post(reverse(URL), {"action": "request-pending"})

    assert response.status_code in {200, 302}
    assert [message.to for message in mail.outbox] == [["mercado@example.test"]]


@pytest.mark.parametrize("role", [PlatformAccess.Role.SUPPORT, PlatformAccess.Role.COMMERCIAL])
def test_other_platform_roles_still_cannot_touch_the_e_cnpj(role: str) -> None:
    world = World()
    client, _ = _platform_client(role, f"{role}@setup.test")
    client.post(
        reverse("platform:start-support", args=[world.office.id]),
        {"justification": "Suporte do dono da plataforma"},
    )

    _upload(client)

    assert not OfficeCertificate.objects.filter(organization=world.office).exists()
    assert "Enviar e-CNPJ" not in client.get(reverse(URL)).content.decode()


def test_admin_support_does_not_open_the_subscription() -> None:
    world = World()
    client, _ = _admin_in_support(world)

    assert client.get(reverse("hub:subscription")).status_code == 403


def test_admin_support_pairs_the_dominio_agent() -> None:
    world = World()
    client, admin = _admin_in_support(world)

    response = client.post(reverse("hub:dominio-agent-enrollment"))

    assert response.status_code == 302
    assert client.session.get("dominio_enrollment_code")
    assert AuditEvent.objects.filter(actor=admin, organization=world.office).exists()


def test_other_platform_roles_cannot_pair_the_dominio_agent() -> None:
    world = World()
    client, _ = _platform_client(PlatformAccess.Role.SUPPORT, "pair@setup.test")
    client.post(
        reverse("platform:start-support", args=[world.office.id]),
        {"justification": "Suporte do dono da plataforma"},
    )

    response = client.post(reverse("hub:dominio-agent-enrollment"))

    assert response.status_code in {403, 404}
    assert not client.session.get("dominio_enrollment_code")


def test_admin_support_restricted_to_some_companies_cannot_do_office_wide_setup() -> None:
    world = World()
    client, admin = _admin_in_support(world)
    SupportSession.objects.filter(support_user=admin).update(company_ids=[str(world.padaria.pk)])

    assert 'data-modal-open="ecnpj-upload"' not in client.get(reverse(SETTINGS)).content.decode()
    _upload(client)
    response = client.post(reverse("hub:dominio-agent-enrollment"))

    assert not OfficeCertificate.objects.filter(organization=world.office).exists()
    assert response.status_code == 403
    assert not client.session.get("dominio_enrollment_code")

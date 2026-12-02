"""Auditoria do lado OAuth do conector (D-446): cadastro de cliente e emissao de token."""

from __future__ import annotations

import hashlib
from typing import Any

from django.db.models.signals import post_save
from oauth2_provider.models import get_application_model
from oauth2_provider.signals import app_authorized

from apps.audit.services import record_event
from apps.mcpgateway.models import McpConsent


def _client_ref(client_id: str) -> str:
    return hashlib.sha256(client_id.encode()).hexdigest()[:16]


def client_registered(sender: Any, instance: Any, created: bool, **kwargs: Any) -> None:
    if not created:
        return
    record_event(
        action="mcpgateway.client_registered",
        metadata={"client_ref": _client_ref(instance.client_id), "client_name": instance.name[:80]},
    )


def token_issued(sender: Any, request: Any, token: Any, **kwargs: Any) -> None:
    application = getattr(token, "application", None)
    user = getattr(token, "user", None)
    if application is None or user is None:
        return
    consent = (
        McpConsent.objects.select_related("organization")
        .filter(user=user, application=application)
        .first()
    )
    record_event(
        action="mcpgateway.token_issued",
        actor=user,
        organization=consent.organization if consent else None,
        metadata={"client_ref": _client_ref(application.client_id)},
    )


def connect() -> None:
    post_save.connect(
        client_registered, sender=get_application_model(), dispatch_uid="mcp-client-registered"
    )
    app_authorized.connect(token_issued, dispatch_uid="mcp-token-issued")

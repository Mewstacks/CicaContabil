"""Assinatura v2 dos pontos do agente no repasse MCP (D-446).

A v1 (`intelligence.agents.verify_agent_signature`) assina so `timestamp.corpo`: um pedido
capturado vale por 5 minutos e em qualquer outro ponto do agente que aceite o mesmo corpo. A v2
amarra o pedido ao metodo, ao caminho, ao agente e a um nonce que o Hub nao aceita de novo:

    linhas unidas por "\\n":
    cica-agent-v2 | METODO | caminho | id do agente | timestamp | nonce | sha256(corpo) em hex

HMAC-SHA256 com o segredo do agente, em hex minusculo, no cabecalho `X-Hub-Agent-Signature-V2`,
junto de `X-Hub-Agent-ID`, `X-Hub-Agent-Timestamp` (segundos Unix) e `X-Hub-Agent-Nonce` (16 a 64
caracteres de `A-Z a-z 0-9 _ -`). O vetor fixo de `tests/test_mcp_agent_signing.py` e o contrato que
o agente Python e o .NET (F4) tambem testam.

O nonce fica no cache por 10 minutos (o dobro da janela). Sem cache compartilhado entre maquinas a
recusa de repeticao vale por processo (limite registrado na D-446).
"""

from __future__ import annotations

import hashlib
import hmac
import re

from django.core.cache import cache
from django.http import HttpRequest
from django.utils import timezone

from apps.intelligence.models import EdgeAgent

PREFIX = "cica-agent-v2"
WINDOW_SECONDS = 300
NONCE_TTL_SECONDS = 600
_NONCE = re.compile(r"[A-Za-z0-9_-]{16,64}")
_HEX64 = re.compile(r"[0-9a-f]{64}")


def canonical(
    *, method: str, path: str, agent_id: str, timestamp: str, nonce: str, body: bytes
) -> bytes:
    return "\n".join(
        (
            PREFIX,
            method.upper(),
            path,
            agent_id,
            timestamp,
            nonce,
            hashlib.sha256(body).hexdigest(),
        )
    ).encode("utf-8")


def sign(
    secret: str, *, method: str, path: str, agent_id: str, timestamp: str, nonce: str, body: bytes
) -> str:
    message = canonical(
        method=method, path=path, agent_id=agent_id, timestamp=timestamp, nonce=nonce, body=body
    )
    return hmac.new(secret.encode("utf-8"), message, hashlib.sha256).hexdigest()


def verify(request: HttpRequest, agent: EdgeAgent) -> bool:
    """Assinatura v2 valida, dentro da janela e com nonce nunca visto para este agente."""
    timestamp = request.headers.get("X-Hub-Agent-Timestamp", "")
    nonce = request.headers.get("X-Hub-Agent-Nonce", "")
    signature = request.headers.get("X-Hub-Agent-Signature-V2", "")
    if agent.status != EdgeAgent.Status.ACTIVE:
        return False
    if not _NONCE.fullmatch(nonce) or not _HEX64.fullmatch(signature):
        return False
    try:
        moment = int(timestamp)
    except ValueError:
        return False
    if abs(int(timezone.now().timestamp()) - moment) > WINDOW_SECONDS:
        return False
    expected = sign(
        agent.shared_secret,
        method=request.method or "",
        path=request.path,
        agent_id=str(agent.pk),
        timestamp=timestamp,
        nonce=nonce,
        body=request.body,
    )
    if not hmac.compare_digest(expected, signature):
        return False
    # so depois da assinatura: quem nao tem o segredo nao consegue gastar nonces alheios
    try:
        return bool(cache.add(f"mcpgateway:nonce:{agent.pk}:{nonce}", 1, NONCE_TTL_SECONDS))
    except Exception:
        return False  # sem como garantir que o nonce e novo, recusa

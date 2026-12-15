"""D-395/D-487: shared pieces of the DE-PARA with Claude Haiku 5.5 for direct-use offices.

The table itself is built by ``depara_ai_complete`` (D-487): every AI line starts as a draft and
only the accountant activates it. Here: the provider call with the spend cap reserved in
``EgressAudit`` before the request, pattern keys, and the retirement of AI rules the Razão
contradicts.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import re
from collections import defaultdict
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.audit.services import record_event
from apps.hub.models import (
    FinancialAccount,
    NormalizedMovement,
    ReconciliationRule,
)
from apps.organizations.models import Organization

logger = logging.getLogger(__name__)
DECISION = "D-395"
RULE_PREFIX = "DE-PARA IA"
PURPOSE = "depara_auto"
ASKED_ACTION = "hub.reconciliation.depara_ai_asked"
SUGGESTED_ACTION = "hub.reconciliation.depara_ai_suggested"
STATE_ACTION = "hub.reconciliation.rule.state_changed"
MESSAGES_URL = "https://api.anthropic.com/v1/messages"
MAX_TOKENS = 4000
INPUT_CENTS_PER_MTOK = 10  # claude-haiku-5-5: US$ 0,10 / 1M input tokens (prompts up to 100K)
OUTPUT_CENTS_PER_MTOK = 50  # US$ 0,50 / 1M output tokens
NONE = "nenhuma"


class DeparaAiUnavailable(RuntimeError):
    pass


def ai_enabled(organization: Organization | None) -> bool:
    from apps.hub.direct_use import direct_use_enabled

    return bool(
        direct_use_enabled(organization)
        and organization is not None
        and str(organization.pk) in getattr(settings, "CICA_DEPARA_AI_ORGANIZATION_IDS", [])
        and str(getattr(settings, "CICA_CLAUDE_API_KEY", "") or "").strip()
    )


def ai_stopped(organization: Organization | None) -> dict[str, Any] | None:
    """D-515 item 4: since when, and why, the provider refuses the calls of this office.

    Only a refusal counts (expired key, no credit, invalid request): network failures, rate limits
    and provider errors are retried on the next pass and never reach the screen."""
    from apps.intelligence.models import EgressAudit

    if organization is None or not ai_enabled(organization):
        return None
    calls = EgressAudit.objects.filter(
        organization=organization, provider="anthropic", purpose=PURPOSE, allowed=True
    ).exclude(call_state=EgressAudit.CallState.RESERVED)
    last = calls.order_by("-created_at").first()
    status = last.provider_http_status if last is not None else None
    if (
        last is None
        or last.call_state == EgressAudit.CallState.SUCCEEDED
        or status is None
        or not 400 <= status < 500
        or status in {408, 409, 429}
    ):
        return None
    answered = (
        calls.filter(call_state=EgressAudit.CallState.SUCCEEDED)
        .order_by("-created_at")
        .values_list("created_at", flat=True)
        .first()
    )
    refused = calls.filter(provider_http_status__gte=400)
    if answered is not None:
        refused = refused.filter(created_at__gt=answered)
    since = refused.order_by("created_at").values_list("created_at", flat=True).first()
    return {
        "since": since or last.created_at,
        "reason": (
            "a chave de acesso foi recusada (pode ter vencido)"
            if status in {401, 403}
            else f"o provedor recusou o pedido (erro {status})"
        ),
    }


def _model() -> str:
    model = str(getattr(settings, "CICA_DEPARA_AI_MODEL", "") or "claude-haiku-5-5")
    if not re.fullmatch(r"claude-[a-z0-9._-]{1,72}", model):
        raise DeparaAiUnavailable("Modelo de IA inválido.")
    return model


def pattern_key(movement: NormalizedMovement) -> tuple[str, str] | None:
    from apps.hub.depara_ledger import _words

    words = _words(movement.description or "")
    if not words:
        return None
    return movement.direction, " ".join(words)[:80]


def _fingerprint(account: FinancialAccount, key: tuple[str, str]) -> str:
    return hashlib.sha256(f"{account.pk}|{key[0]}|{key[1]}".encode()).hexdigest()[:32]


# --- provider call ------------------------------------------------------------------------


def _spent(*, since_day: bool) -> int:
    from apps.intelligence.models import EgressAudit

    today = timezone.localdate()
    query = EgressAudit.objects.filter(provider="anthropic", purpose=PURPOSE, allowed=True)
    query = (
        query.filter(created_at__date=today)
        if since_day
        else query.filter(created_at__date__gte=today.replace(day=1))
    )
    return int(query.aggregate(total=Sum("estimated_cost_cents"))["total"] or 0)


def _cents(input_tokens: int, output_tokens: int) -> int:
    cost = (input_tokens * INPUT_CENTS_PER_MTOK + output_tokens * OUTPUT_CENTS_PER_MTOK) / 1e6
    return max(1, math.ceil(cost))


def _post(payload: dict[str, Any]) -> tuple[dict[str, Any] | None, int, str]:
    """One request; returns (json, http status, request id). Isolated for tests."""
    request = Request(
        MESSAGES_URL,
        data=json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode(),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "x-api-key": str(settings.CICA_CLAUDE_API_KEY),
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=90) as response:  # noqa: S310 - fixed Anthropic API URL
            status = response.status if type(getattr(response, "status", None)) is int else 200
            request_id = str(response.headers.get("request-id") or "")[:120]
            return json.loads(response.read(200_000)), status, request_id
    except HTTPError as exc:
        return None, exc.code, str(exc.headers.get("request-id") or "")[:120]
    except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None, 0, ""


def call(*, organization: Organization, payload: dict[str, Any]) -> Any:
    """One budgeted request (D-395 caps reserved first); returns the parsed JSON answer."""
    from apps.intelligence.models import EgressAudit

    body = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    estimate = _cents(len(body) // 3 + 50, int(payload.get("max_tokens") or MAX_TOKENS))
    daily = int(getattr(settings, "CICA_DEPARA_AI_DAILY_CENTS", 100))
    monthly = int(getattr(settings, "CICA_DEPARA_AI_MONTHLY_CENTS", 500))
    with transaction.atomic():
        Organization.objects.select_for_update().get(pk=organization.pk)
        if (
            _spent(since_day=True) + estimate > daily
            or _spent(since_day=False) + estimate > monthly
        ):
            raise DeparaAiUnavailable(
                "Teto de gasto da IA atingido; nova tentativa no próximo período."
            )
        egress = EgressAudit.objects.create(
            organization=organization,
            provider="anthropic",
            purpose=PURPOSE,
            payload_hash=hashlib.sha256(body.encode()).hexdigest(),
            actor=None,
            role="sistema",
            allowed=True,
            estimated_cost_cents=estimate,
            model=payload["model"][:80],
            call_state=EgressAudit.CallState.RESERVED,
        )
    result, status, request_id = _post(payload)
    usage = (result or {}).get("usage") if isinstance(result, dict) else None
    usage = usage if isinstance(usage, dict) else {}

    def tokens(field: str) -> int:
        value = usage.get(field)
        return value if type(value) is int and 0 <= value <= 100_000_000 else 0

    succeeded = isinstance(result, dict) and result.get("stop_reason") == "end_turn"
    EgressAudit.objects.filter(pk=egress.pk).update(
        call_state=(
            EgressAudit.CallState.SUCCEEDED if succeeded else EgressAudit.CallState.UNKNOWN
        ),
        provider_http_status=status or None,
        provider_request_id=request_id,
        input_tokens=tokens("input_tokens"),
        output_tokens=tokens("output_tokens"),
        cache_creation_input_tokens=tokens("cache_creation_input_tokens"),
        cache_read_input_tokens=tokens("cache_read_input_tokens"),
        # Keep the reservation when the provider result is unknown; otherwise the real cost.
        estimated_cost_cents=(
            _cents(
                tokens("input_tokens")
                + tokens("cache_creation_input_tokens")
                + tokens("cache_read_input_tokens"),
                tokens("output_tokens"),
            )
            if succeeded
            else estimate
        ),
        completed_at=timezone.now(),
    )
    if not succeeded:
        raise DeparaAiUnavailable(f"IA sem resposta válida (HTTP {status}).")
    assert isinstance(result, dict)
    text = "".join(
        str(block.get("text", ""))
        for block in result.get("content", [])
        if isinstance(block, dict) and block.get("type") == "text"
    )
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise DeparaAiUnavailable("Resposta da IA fora do formato.") from exc


# --- measurement, suggestions and retirement ----------------------------------------------


def _examples_by_pattern(account: FinancialAccount) -> tuple[dict[tuple[str, str], Any], list[Any]]:
    from apps.hub.depara_ledger import ledger_examples

    examples, _others = ledger_examples(account)
    groups: dict[tuple[str, str], list[Any]] = defaultdict(list)
    for example in examples:
        key = pattern_key(example.movement)
        if key:
            groups[key].append(example)
    return groups, examples


def _contra(example: Any, account: FinancialAccount) -> str:
    return str(example.credit if example.debit == account.ledger_code else example.debit)


def _ai_rules(account: FinancialAccount) -> list[ReconciliationRule]:
    ids = {
        event.target_id
        for event in AuditEvent.objects.filter(
            action=SUGGESTED_ACTION, metadata__financial_account_id=str(account.pk)
        )
    }
    return list(
        ReconciliationRule.objects.filter(
            organization_id=account.organization_id,
            company_id=account.company_id,
            name__startswith=RULE_PREFIX,
            pk__in=[i for i in ids if i],
        )
    )


def contradicted(account: FinancialAccount, rules: list[ReconciliationRule]) -> set[Any]:
    """AI rules that match a confirmed Razão fact booked elsewhere: another contra (D-395) or
    several contras at once (D-520)."""
    from apps.hub.depara_ledger import _matches, split_movements

    rules = [rule for rule in rules if rule.name.startswith(RULE_PREFIX)]
    if not rules:
        return set()
    _groups, examples = _examples_by_pattern(account)
    split = split_movements(account)
    found = set()
    for rule in rules:
        action = (rule.actions.get("debit_account_code"), rule.actions.get("credit_account_code"))
        if any(
            _matches(rule.all_conditions, example.movement) and example.action != action
            for example in examples
        ) or any(_matches(rule.all_conditions, movement) for movement in split):
            found.add(rule.pk)
    return found


def retire_contradicted(account: FinancialAccount) -> int:
    """An AI rule that matches a confirmed Razão fact with another contra is withdrawn."""
    from apps.hub.direct_use import routine_owns

    rules = [rule for rule in _ai_rules(account) if routine_owns(rule)]
    refused = contradicted(account, rules)
    retired = 0
    for rule in rules:
        if rule.pk in refused:
            rule.state = ReconciliationRule.State.DISABLED
            rule.save(update_fields=["state", "updated_at"])
            record_event(
                action=STATE_ACTION,
                actor=None,
                organization=account.organization,
                target=rule,
                metadata={
                    "state": "disabled",
                    "reason": "contradita_pelo_razao",
                    "decision": DECISION,
                },
            )
            from apps.hub.direct_use import withdraw_rule_entries

            withdraw_rule_entries(rule)  # D-396
            retired += 1
    return retired

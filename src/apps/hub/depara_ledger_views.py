"""D-391/D-487: the account's DE-PARA — Razão rules and the AI lines the accountant approves."""

from __future__ import annotations

import re
from typing import Any, cast

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from apps.accounts.models import User
from apps.hub import depara_ai_complete as ai_complete
from apps.hub.depara_ai_auto import RULE_PREFIX as AI_PREFIX
from apps.hub.depara_ai_auto import ai_enabled, ai_stopped
from apps.hub.depara_ledger import LEVEL_LABELS, RULE_PREFIX, discard_suggestion, ledger_rules
from apps.hub.models import ReconciliationRule
from apps.hub.postable_accounts import account_names
from apps.hub.title_ui import private_response, title_workspace
from apps.hub.views import office_required, refuse

DIRECTION_LABELS = {"inflow": "Entrada", "outflow": "Saída"}
# D-485 item 1: where each rule came from.
ORIGIN_LEDGER = "Razão"
ORIGIN_BOTH = "Razão e documentos do mês"
ORIGIN_FILES = "Documentos do mês"
ORIGIN_AI = "IA"  # D-487


@office_required
@require_http_methods(["GET", "POST"])
def depara_ledger_review(request: HttpRequest, account_id: str) -> HttpResponse:
    context, account = title_workspace(request, account_id)
    if account is None:
        raise Http404
    back = reverse("hub:reconciliation-depara-ledger", args=[account.pk])
    if request.method == "POST":
        if not context["title_can_write"]:
            return refuse(request, "Seu perfil pode consultar, mas não alterar as regras.")
        action = request.POST.get("action", "")
        if action in ("approve_ai", "build"):
            return _table_action(request, account, action, back)
        rule = (
            ReconciliationRule.objects.filter(
                pk=str(request.POST.get("rule_id", "")),
                organization=context["office"],
                company=account.company,
                name__startswith=(AI_PREFIX if action.startswith("ai_") else RULE_PREFIX),
            ).first()
            if _is_uuid(request.POST.get("rule_id", ""))
            else None
        )
        if rule is None:
            raise Http404
        from apps.hub.depara_rule_activation import set_reconciliation_rule_state

        try:
            with transaction.atomic():
                if action == "ai_approve":
                    ai_complete.approve(rule=rule, actor=cast(User, request.user), request=request)
                    messages.success(request, "Linha aprovada.")
                elif action == "ai_discard":
                    ai_complete.discard(rule=rule, actor=cast(User, request.user), request=request)
                    messages.success(request, "Linha descartada.")
                elif action == "discard":
                    discard_suggestion(rule=rule, actor=cast(User, request.user), request=request)
                    messages.success(request, "Sugestão descartada.")
                else:
                    expected = request.POST.get("expected_state", "")
                    updated = set_reconciliation_rule_state(
                        rule=rule,
                        actor=cast(User, request.user),
                        expected_state=expected,
                        request=request,
                    )
                    messages.success(
                        request,
                        # D-489 item 3: a draft is approved; a discarded rule is reactivated.
                        ("Regra aprovada." if expected == "draft" else "Regra reativada.")
                        if updated.state == "active"
                        else "Regra desativada.",
                    )
        except (ValueError, PermissionDenied) as exc:
            messages.error(request, str(exc))
        return redirect(back)
    from apps.hub.depara_approval import pending_table_rules

    rows = ledger_rules(account)
    ai_rows = ai_complete.ai_rule_rows(account)
    _pending, pending_types = pending_table_rules(account)
    context.update(
        page_title="DE-PARA da conta",
        depara_ledger_account=account,
        depara_ledger_rows=ledger_rule_rows(account, rows),
        depara_ai_rows=ai_rows,
        depara_ai_drafts=sum(row["rule"].state == "draft" for row in ai_rows),
        depara_pending=pending_types,
        depara_coverage=ai_complete.coverage(account),
        depara_ai_on=ai_enabled(account.organization),
        ai_stopped=ai_stopped(account.organization),
        depara_ledger_back=reverse("hub:reconciliation-depara"),
    )
    return private_response(render(request, "hub/reconciliation_depara_ledger.html", context))


def _table_action(request: HttpRequest, account: Any, action: str, back: str) -> HttpResponse:
    """D-487 item 6 / D-489 item 2: approve everything pending at once, or queue the pass now."""
    if action == "build":
        from apps.hub.depara_ledger import refresh_ledger_suggestions

        with transaction.atomic():
            refresh_ledger_suggestions(account.pk)
        if ai_stopped(account.organization):  # D-515: pede de novo, sem prometer
            messages.warning(
                request,
                "Pedido feito de novo, mas a IA está parada. Se o aviso continuar na página, a "
                "chave de acesso ainda precisa ser trocada.",
            )
        else:
            messages.success(
                request, "A IA vai montar o que falta. Atualize a página em instantes."
            )
        return redirect(back)
    from apps.hub.depara_approval import approve_table

    # D-489 item 2: one approval for everything the page shows as “A aprovar”.
    approved, refused = approve_table(account, actor=cast(User, request.user), request=request)
    if approved:
        messages.success(
            request,
            f"Linhas aprovadas: {approved}.",
        )
    if refused:
        messages.error(
            request,
            f"Não aprovadas: {refused}. Confira a conta ou a regra conflitante na linha.",
        )
    return redirect(back)


def _without_replaced(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """D-485 item 3: equal rules (same pattern, direction and accounts) appear once — the live one
    when there is one (D-481/D-392 replaced rules with the same text)."""

    def key(row: dict[str, Any]) -> tuple[str, str, str, str]:
        return (row["pattern"], row["direction"], str(row["debit"]), str(row["credit"]))

    disabled = ReconciliationRule.State.DISABLED
    live = {key(row) for row in rows if row["rule"].state != disabled}
    shown: set[tuple[str, str, str, str]] = set()
    result = []
    for row in rows:
        if row["rule"].state == disabled and key(row) in live | shown:
            continue
        shown.add(key(row))
        result.append(row)
    return result


def ledger_rule_rows(account: Any, rows: list[Any] | None = None) -> list[dict[str, Any]]:
    """Razão-derived rules of one bank account, ready for display (also used by D-406)."""
    if rows is None:
        rows = ledger_rules(account)
    codes = {
        code
        for rule, _evidence in rows
        for code in (
            rule.actions.get("debit_account_code"),
            rule.actions.get("credit_account_code"),
        )
        if code
    }
    names = account_names(account.company, codes)
    return _without_replaced(
        [
            {
                "rule": rule,
                # D-485 item 1: one Razão example confirmed by the month files (D-483).
                "origin": ORIGIN_BOTH if evidence.get("confirmed_by_files") else ORIGIN_LEDGER,
                "in_step3": False,
                "pattern": f"{LEVEL_LABELS.get(evidence.get('level', ''), 'Padrão')} "
                f"“{evidence.get('label', '')}”",
                "direction": DIRECTION_LABELS.get(evidence.get("direction", ""), "—"),
                "debit": rule.actions.get("debit_account_code", ""),
                "debit_name": names.get(str(rule.actions.get("debit_account_code", "")), ""),
                "credit": rule.actions.get("credit_account_code", ""),
                "credit_name": names.get(str(rule.actions.get("credit_account_code", "")), ""),
                "support": evidence.get("support", 0),
                "months": [f"{m[5:]}/{m[:4]}" for m in evidence.get("months", [])],
            }
            for rule, evidence in rows
        ]
    )


def _words(pattern: str) -> str:
    """The words of a D-464 condition (``\\bW1\\b.*\\bW2\\b``), for display."""
    inner = pattern.removeprefix(r"\b").removesuffix(r"\b")
    return " ".join(re.sub(r"\\(.)", r"\1", word) for word in inner.split(r"\b.*\b") if word)


def month_file_rule_rows(account: Any) -> list[dict[str, Any]]:
    """D-485 item 2: the D-464 suggestions of this account (drafts or active), for the panel."""
    from apps.audit.models import AuditEvent
    from apps.hub.month_files_depara import RULE_PREFIX as FILES_PREFIX
    from apps.hub.month_files_depara import SUGGESTED_ACTION as FILES_ACTION

    rules = {
        str(rule.pk): rule
        for rule in ReconciliationRule.objects.filter(
            organization_id=account.organization_id,
            company_id=account.company_id,
            name__startswith=FILES_PREFIX,
            state__in=[ReconciliationRule.State.DRAFT, ReconciliationRule.State.ACTIVE],
        ).order_by("created_at", "id")
    }
    if not rules:
        return []
    evidence: dict[str, dict[str, Any]] = {}
    for event in AuditEvent.objects.filter(
        organization_id=account.organization_id,
        action=FILES_ACTION,
        target_type="hub.reconciliationrule",
        target_id__in=list(rules),
    ).order_by("occurred_at"):
        if (event.metadata or {}).get("financial_account_id") == str(account.pk):
            evidence[event.target_id] = event.metadata or {}
    chosen = [rules[pk] for pk in rules if pk in evidence]
    codes = {
        str(rule.actions.get(key) or "")
        for rule in chosen
        for key in ("debit_account_code", "credit_account_code")
    } - {""}
    names = account_names(account.company, codes)
    result = []
    for rule in chosen:
        conditions = {c.get("field"): c.get("value") for c in rule.all_conditions or []}
        words = conditions.get("description") or ""
        debit = str(rule.actions.get("debit_account_code") or "")
        credit = str(rule.actions.get("credit_account_code") or "")
        result.append(
            {
                "rule": rule,
                "origin": ORIGIN_FILES,
                "in_step3": True,
                "pattern": f"{LEVEL_LABELS['palavras']} “{_words(str(words))}”",
                "direction": DIRECTION_LABELS.get(str(conditions.get("direction") or ""), "—"),
                "debit": debit,
                "debit_name": names.get(debit, ""),
                "credit": credit,
                "credit_name": names.get(credit, ""),
                "support": len(evidence[str(rule.pk)].get("movement_ids") or []),
                "months": [],
            }
        )
    return result


def _is_uuid(value: str) -> bool:
    from uuid import UUID

    try:
        UUID(value)
    except (ValueError, TypeError, AttributeError):
        return False
    return True

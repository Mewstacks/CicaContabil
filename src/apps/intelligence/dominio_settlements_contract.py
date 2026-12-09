"""Baixas de títulos do mês lidas do Domínio pelo agente (D-476).

Raw evidence only: each payment row of receivable (``efsaidaspag``) and payable (``efentradaspag``)
titles dated in the month, with the note number, posting date and party. Its own contract, so the
D-432 sources contract (statement and title position) and the agent 1.0.14 stay unchanged.
"""

from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any
from uuid import UUID

from apps.intelligence.dominio_sources_contract import (
    MAX_BYTES,
    _iso,
    _next_month,
    _rows,
    _unique,
    strict_json,
)
from apps.intelligence.native_ledger_contract import canonical_hash

ROOT = Path(__file__).resolve().parents[3] / "contracts" / "settlements"
VERSION = "dominio-settlements-snapshot-v1"
KIND = "settlements"
QUERIES = ("receivable_settlements", "payable_settlements")
SCOPE_FIELDS = frozenset(
    {"capture_id", "company_code", "kind", "period_start", "period_end_exclusive"}
)


def manifest() -> dict[str, Any]:
    value: dict[str, Any] = json.loads((ROOT / "manifest.json").read_bytes())
    if value.get("version") != VERSION or value.get("maximum_bytes") != MAX_BYTES:
        raise ValueError("settlements_contract_invalid")
    if {kind: tuple(names) for kind, names in value.get("kinds", {}).items()} != {KIND: QUERIES}:
        raise ValueError("settlements_contract_invalid")
    if set(value["queries"]) != set(QUERIES):
        raise ValueError("settlements_contract_invalid")
    for name, spec in value["queries"].items():
        content = (ROOT / f"{name}.sql").read_bytes()
        if (
            spec["file"] != f"{name}.sql"
            or hashlib.sha256(content).hexdigest() != spec["sha256"]
            or content.count(b"?") != len(spec["parameters"])
            or spec["parameters"] != ["company", "start", "end"]
            or b";" in content
            or not 1 <= spec["row_limit"] <= 50_000
        ):
            raise ValueError("settlements_contract_invalid")
    return value


def contract_hash() -> str:
    manifest()
    return hashlib.sha256((ROOT / "manifest.json").read_bytes()).hexdigest()


def validate_scope(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("kind") != KIND or set(value) != SCOPE_FIELDS:
        raise ValueError("settlements_scope_invalid")
    try:
        capture = value["capture_id"]
        if not isinstance(capture, str) or str(UUID(capture)) != capture:
            raise ValueError
        start = _iso(value["period_start"])
        if _iso(value["period_end_exclusive"]) != _next_month(start):
            raise ValueError
    except (ValueError, AttributeError, TypeError):
        raise ValueError("settlements_scope_invalid") from None
    company = value["company_code"]
    if type(company) is not int or not 1 <= company <= 2_147_483_647:
        raise ValueError("settlements_scope_invalid")
    return value


def build_scope(*, capture_id: str, company_code: int, month: date) -> dict[str, Any]:
    month = date(month.year, month.month, 1)
    return validate_scope(
        {
            "capture_id": capture_id,
            "company_code": company_code,
            "kind": KIND,
            "period_start": month.isoformat(),
            "period_end_exclusive": _next_month(month).isoformat(),
        }
    )


def validate_snapshot(content: bytes, scope: dict[str, Any]) -> dict[str, Any]:
    scope = validate_scope(scope)
    data = strict_json(content)
    spec = manifest()
    if set(data) != {"version", "scope_revision", "kind", "coverage", "queries"}:
        raise ValueError("settlements_snapshot_shape")
    if (
        data["version"] != VERSION
        or data["scope_revision"] != canonical_hash(scope)
        or data["kind"] != KIND
        or data["coverage"] != spec["coverage"]
        or not isinstance(data["queries"], dict)
        or set(data["queries"]) != set(QUERIES)
    ):
        raise ValueError("settlements_snapshot_shape")
    start, end = scope["period_start"], scope["period_end_exclusive"]
    for name in QUERIES:
        rows = _rows(data["queries"][name], spec["queries"][name])
        if any(row["company_code"] != scope["company_code"] for row in rows):
            raise ValueError("sources_company_mismatch")
        if any(not start <= row["paid_on"] < end for row in rows):
            raise ValueError("sources_period_mismatch")
        _unique(rows, "note_id", "installment", "paid_on", "payment_type", "payment_number")
        notes: dict[int, tuple[Any, ...]] = {}
        for row in rows:
            header = (row["number"], row["posted_on"], row["party_code"], row["party_name"])
            if notes.setdefault(row["note_id"], header) != header:
                raise ValueError("sources_note_mismatch")
    return data


def summary(snapshot: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {"kind": KIND}
    for name in QUERIES:
        rows = snapshot["queries"][name]
        result[name.removesuffix("_settlements")] = {
            "payments": len(rows),
            "notes": len({row["note_id"] for row in rows}),
        }
    return result

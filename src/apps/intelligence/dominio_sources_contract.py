"""Closing-month sources read from the Domínio by the agent (D-432).

Raw evidence only: the imported bank statement of a competence and a superset of the
title installments not paid in cash before a cut date. Balances and meaning are computed
by the CICA readers, never by the agent query.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from pathlib import Path
from typing import Any
from uuid import UUID

from apps.intelligence.native_ledger_contract import canonical_hash as canonical_hash

ROOT = Path(__file__).resolve().parents[3] / "contracts" / "sources"
VERSION = "dominio-sources-snapshot-v1"
MAX_BYTES = 6_000_000
KINDS = {
    "statement": ("statement_headers", "statement_items"),
    "title_position": tuple(
        f"{side}_{part}"
        for side in ("receivable", "payable")
        for part in ("installments", "payments", "notes", "parties")
    ),
}
SCOPE_FIELDS = {
    "statement": frozenset(
        {"capture_id", "company_code", "kind", "period_start", "period_end_exclusive"}
    ),
    "title_position": frozenset({"capture_id", "company_code", "kind", "cut_exclusive"}),
}
FIRST_MONTH = date(2026, 1, 1)


def manifest() -> dict[str, Any]:
    value: dict[str, Any] = json.loads((ROOT / "manifest.json").read_bytes())
    if value.get("version") != VERSION or value.get("maximum_bytes") != MAX_BYTES:
        raise ValueError("sources_contract_invalid")
    if {kind: tuple(names) for kind, names in value.get("kinds", {}).items()} != KINDS:
        raise ValueError("sources_contract_invalid")
    expected = {name for names in KINDS.values() for name in names}
    if set(value["queries"]) != expected:
        raise ValueError("sources_contract_invalid")
    for name, spec in value["queries"].items():
        content = (ROOT / f"{name}.sql").read_bytes()
        if (
            spec["file"] != f"{name}.sql"
            or hashlib.sha256(content).hexdigest() != spec["sha256"]
            or content.count(b"?") != len(spec["parameters"])
            or b";" in content
            or not 1 <= spec["row_limit"] <= 50_000
        ):
            raise ValueError("sources_contract_invalid")
    return value


def contract_hash() -> str:
    manifest()
    return hashlib.sha256((ROOT / "manifest.json").read_bytes()).hexdigest()


def _iso(value: Any) -> date:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("sources_scope_invalid")
    parsed = date.fromisoformat(value)
    if (
        parsed.isoformat() != value
        or parsed.day != 1
        or not FIRST_MONTH <= parsed <= date(2099, 12, 1)
    ):
        raise ValueError("sources_scope_invalid")
    return parsed


def _next_month(value: date) -> date:
    return date(value.year + value.month // 12, value.month % 12 + 1, 1)


def validate_scope(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("kind") not in SCOPE_FIELDS:
        raise ValueError("sources_scope_invalid")
    if set(value) != SCOPE_FIELDS[value["kind"]]:
        raise ValueError("sources_scope_invalid")
    try:
        capture = value["capture_id"]
        if not isinstance(capture, str) or str(UUID(capture)) != capture:
            raise ValueError
    except (ValueError, AttributeError, TypeError):
        raise ValueError("sources_scope_invalid") from None
    company = value["company_code"]
    if type(company) is not int or not 1 <= company <= 2_147_483_647:
        raise ValueError("sources_scope_invalid")
    if value["kind"] == "statement":
        start = _iso(value["period_start"])
        if _iso(value["period_end_exclusive"]) != _next_month(start):
            raise ValueError("sources_scope_invalid")
    else:
        _iso(value["cut_exclusive"])
    return value


def build_scope(*, capture_id: str, company_code: int, kind: str, month: date) -> dict[str, Any]:
    """`month` is the competence (statement) or the first day after the position date."""
    month = date(month.year, month.month, 1)
    scope: dict[str, Any] = {"capture_id": capture_id, "company_code": company_code, "kind": kind}
    if kind == "statement":
        scope |= {
            "period_start": month.isoformat(),
            "period_end_exclusive": _next_month(month).isoformat(),
        }
    else:
        scope["cut_exclusive"] = month.isoformat()
    return validate_scope(scope)


def strict_json(content: bytes, maximum: int = MAX_BYTES) -> dict[str, Any]:
    if not isinstance(content, bytes) or not 1 <= len(content) <= maximum:
        raise ValueError("sources_snapshot_bytes")

    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, item in pairs:
            if key in result:
                raise ValueError("sources_snapshot_json")
            result[key] = item
        return result

    try:
        value = json.loads(
            content.decode("utf-8"),
            object_pairs_hook=unique,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
        )
    except (ValueError, UnicodeError, RecursionError):
        raise ValueError("sources_snapshot_json") from None
    if not isinstance(value, dict):
        raise ValueError("sources_snapshot_json")
    return value


def _field(value: Any, spec: dict[str, Any]) -> None:
    if value is None:
        if spec["nullable"]:
            return
        raise ValueError("sources_field_null")
    kind = spec["type"]
    valid = False
    if kind == "int":
        valid = type(value) is int and spec["minimum"] <= value <= spec["maximum"]
    elif kind == "text":
        valid = isinstance(value, str) and len(value) <= spec["maximum_length"]
    elif kind == "decimal":
        pattern = rf"-?[0-9]{{1,{spec['integer_digits']}}}\.[0-9]{{{spec['scale']}}}"
        valid = isinstance(value, str) and re.fullmatch(pattern, value) is not None
    elif kind == "date":
        try:
            valid = (
                isinstance(value, str)
                and bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value))
                and date.fromisoformat(value).isoformat() == value
            )
        except ValueError:
            valid = False
    if not valid:
        raise ValueError("sources_field_invalid")


def _rows(value: Any, spec: dict[str, Any]) -> list[dict[str, Any]]:
    if not isinstance(value, list) or len(value) > spec["row_limit"]:
        raise ValueError("sources_rows_invalid")
    names = {column["name"] for column in spec["columns"]}
    for row in value:
        if not isinstance(row, dict) or set(row) != names:
            raise ValueError("sources_fields_invalid")
        for column in spec["columns"]:
            _field(row[column["name"]], column)
    return value


def _unique(rows: list[dict[str, Any]], *fields: str) -> set[tuple[Any, ...]]:
    keys = [tuple(row[field] for field in fields) for row in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("sources_duplicate_rows")
    return set(keys)


def validate_snapshot(content: bytes, scope: dict[str, Any]) -> dict[str, Any]:
    scope = validate_scope(scope)
    data = strict_json(content)
    spec = manifest()
    kind = scope["kind"]
    if set(data) != {"version", "scope_revision", "kind", "coverage", "queries"}:
        raise ValueError("sources_snapshot_shape")
    if (
        data["version"] != VERSION
        or data["scope_revision"] != canonical_hash(scope)
        or data["kind"] != kind
        or data["coverage"] != spec["coverage"]
        or not isinstance(data["queries"], dict)
        or set(data["queries"]) != set(KINDS[kind])
    ):
        raise ValueError("sources_snapshot_shape")
    rows = {name: _rows(data["queries"][name], spec["queries"][name]) for name in KINDS[kind]}
    company = scope["company_code"]
    if any(row["company_code"] != company for values in rows.values() for row in values):
        raise ValueError("sources_company_mismatch")
    if kind == "statement":
        start, end = scope["period_start"], scope["period_end_exclusive"]
        headers = _unique(rows["statement_headers"], "statement_id")
        if any(not start <= row["competence"] < end for row in rows["statement_headers"]):
            raise ValueError("sources_period_mismatch")
        _unique(rows["statement_items"], "statement_id", "item_id")
        if any((row["statement_id"],) not in headers for row in rows["statement_items"]):
            raise ValueError("sources_orphan_rows")
    else:
        cut = scope["cut_exclusive"]
        for side in ("receivable", "payable"):
            installments = _unique(rows[f"{side}_installments"], "note_id", "installment")
            notes = _unique(rows[f"{side}_notes"], "note_id")
            parties = _unique(rows[f"{side}_parties"], "party_code")
            _unique(
                rows[f"{side}_payments"],
                "note_id",
                "installment",
                "paid_on",
                "payment_type",
                "payment_number",
            )
            if any(
                (row["note_id"], row["installment"]) not in installments or row["paid_on"] >= cut
                for row in rows[f"{side}_payments"]
            ):
                raise ValueError("sources_orphan_rows")
            if {(note,) for note, _ in installments} != notes:
                raise ValueError("sources_orphan_rows")
            if any(row["posted_on"] >= cut for row in rows[f"{side}_notes"]):
                raise ValueError("sources_period_mismatch")
            referenced = {
                (row["party_code"],)
                for row in rows[f"{side}_notes"]
                if row["party_code"] is not None
            }
            if not parties <= referenced:
                raise ValueError("sources_orphan_rows")
    return data


def summary(snapshot: dict[str, Any]) -> dict[str, Any]:
    queries = snapshot["queries"]
    if snapshot["kind"] == "statement":
        items = queries["statement_items"]
        return {
            "kind": "statement",
            "statements": len(queries["statement_headers"]),
            "accounts": sorted({row["account_code"] for row in queries["statement_headers"]}),
            "items": len(items),
            "linked_items": sum(1 for row in items if row["linked_postings"] > 0),
        }
    result: dict[str, Any] = {"kind": "title_position"}
    for side in ("receivable", "payable"):
        notes = queries[f"{side}_notes"]
        known = {row["party_code"] for row in queries[f"{side}_parties"]}
        result[side] = {
            "installments": len(queries[f"{side}_installments"]),
            "payments": len(queries[f"{side}_payments"]),
            "notes": len(notes),
            "parties": len(known),
            "notes_without_party": sum(
                1 for row in notes if row["party_code"] is None or row["party_code"] not in known
            ),
        }
    return result

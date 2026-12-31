"""Read-only, demand-driven catalogue of declared executable capabilities.

This is an aggregation layer over existing engine declarations, not a second
hand-maintained list of subject capabilities. It inspects one subject at a time
and never imports optional scientific packages.
"""
from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
import hashlib
import json
from typing import Any

from src.engines.engine_registry import build_default_registry
from src.engines.global_core import GlobalCore


CATALOG_SCHEMA_VERSION = "1.0"


@lru_cache(maxsize=25)
def _subject_declarations(subject: str) -> tuple[str, str, tuple[dict[str, Any], ...]]:
    """Cache one subject's declarations and canonical alias resolution."""
    result = GlobalCore().capability_manifest(subject)
    if not result.get("ok"):
        raise KeyError(subject)
    canonical_subject = str(result.get("subject") or subject)
    rows = []
    for item in result.get("capabilities", []):
        if not isinstance(item, dict):
            continue
        capability_id = item.get("capability_id")
        if not isinstance(capability_id, str) or not capability_id.strip():
            continue
        required = item.get("required_fields", [])
        optional = item.get("optional_fields", [])
        rows.append({
            "id": f"{canonical_subject}:{capability_id}",
            "name": capability_id,
            "scope": "subject",
            "subject": canonical_subject,
            "version": str(item.get("version") or "unknown"),
            "description": str(item.get("description") or ""),
            "state": str(item.get("state") or "declared"),
            "adapter_binding": str(item.get("adapter_binding") or "unresolved"),
            "input_schema": {
                "type": "object",
                "required": list(required) if isinstance(required, list) else [],
                "optional": list(optional) if isinstance(optional, list) else [],
                "field_types": "not_declared",
            },
            "output_schema": {"type": "not_declared"},
            "execution": {
                "current_target": "in_process",
                "lazy_handler": True,
                "resource_profile": deepcopy(item.get("resource_profile") or {}),
                "resource_admission": "bounded_json_input_output_and_process_concurrency",
                "timeout_policy": "not_enforced",
            },
            "verification": {"status": "not_assessed_by_catalog"},
            "source": "subject_engine.capability_manifest",
        })
    version = str(result.get("engine_version") or "unknown")
    return canonical_subject, version, tuple(rows)


@lru_cache(maxsize=1)
def _shared_declarations() -> tuple[dict[str, Any], ...]:
    """Use callable shared registry entries; descriptive candidates are excluded."""
    rows = []
    for item in build_default_registry().list_capabilities():
        if item.get("executable") is not True:
            continue
        name = str(item.get("name") or "").strip()
        if not name:
            continue
        rows.append({
            "id": f"shared:{name}",
            "name": name,
            "scope": "shared",
            "subject": None,
            "version": str(item.get("version") or "unknown"),
            "description": str(item.get("description") or ""),
            "state": "registered_callable",
            "input_schema": {
                "type": "object",
                "required": list(item.get("input_fields") or []),
                "field_types": "not_declared",
            },
            "output_schema": {
                "type": "object",
                "required": list(item.get("output_fields") or []),
                "field_types": "not_declared",
            },
            "execution": {
                "current_target": "in_process",
                "lazy_handler": True,
                "resource_profile": deepcopy(item.get("resource_profile") or {}),
                "resource_admission": "bounded_json_input_output_and_process_concurrency",
                "timeout_policy": "not_enforced",
            },
            "verification": {"status": "validator_policy_applies_check_per_capability"},
            "source": "EngineRegistry.list_capabilities",
        })
    return tuple(rows)


def capability_catalog(subject: str, *, include_shared: bool = True) -> dict[str, Any]:
    """Return one subject's declared capabilities plus optional shared callables.

    Subject must be explicit to avoid loading/constructing all 25 engines during
    a catalogue request. Optional package readiness is deliberately not mixed
    into executable capability declarations.
    """
    selected = str(subject or "").strip().lower()
    if not selected:
        return {"ok": False, "status": "subject_required"}
    core = GlobalCore()
    canonical_subject = selected
    engine_version = "global-ai"
    subject_rows: tuple[dict[str, Any], ...] = ()

    if selected not in core.global_ai_subjects:
        try:
            canonical_subject, engine_version, subject_rows = _subject_declarations(selected)
        except KeyError:
            return {"ok": False, "status": "unknown_subject", "subject": selected,
                    "supported_subjects": list(core.subjects) + list(core.global_ai_subjects)}

    rows = deepcopy(list(subject_rows))
    if include_shared:
        rows.extend(deepcopy(_shared_declarations()))
    rows.sort(key=lambda item: item["id"])

    digest_payload = {
        "schema_version": CATALOG_SCHEMA_VERSION,
        "subject": canonical_subject,
        "engine_version": engine_version,
        "capabilities": rows,
    }
    canonical = json.dumps(digest_payload, sort_keys=True, separators=(",", ":"))
    return {
        "ok": True,
        "status": "declarations_only",
        "schema_version": CATALOG_SCHEMA_VERSION,
        "subject": canonical_subject,
        "subject_engine_version": engine_version,
        "manifest_hash": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "capabilities": rows,
        "capability_count": len(rows),
        "evidence_limits": [
            "A declaration does not prove successful execution or learner-facing quality.",
            "Input/output field names are not typed schemas until engine contracts declare types.",
            "Subject engines and shared EngineRegistry callables enforce JSON input/output bounds and process-local concurrency through the same admission primitives; CPU/RAM measurement, hard deadlines and cancellation are not yet enforced.",
            "Optional package discoverability is tracked separately and does not imply adapter integration.",
        ],
    }

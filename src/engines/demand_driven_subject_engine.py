"""Demand-driven capability lifecycle for unified subject engines.

A subject remains one engine. Capabilities are internal implementation units,
loaded only when requested. Missing capabilities become build proposals; they
are never generated and executed automatically in production.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import json
from math import isfinite
from threading import BoundedSemaphore, RLock
from typing import Any, Callable


CapabilityHandler = Callable[[dict[str, Any]], dict[str, Any]]
CapabilityLoader = Callable[[], CapabilityHandler]


class CapabilityState(str, Enum):
    AVAILABLE = "available"
    LOADED = "loaded"
    BUILD_REQUIRED = "build_required"
    DISABLED = "disabled"


@dataclass(frozen=True)
class CapabilityResourceProfile:
    """Conservative per-capability JSON and concurrency admission limits."""

    max_input_bytes: int = 65_536
    max_input_nodes: int = 16_384
    max_input_depth: int = 16
    max_input_string_chars: int = 16_000
    max_output_bytes: int = 262_144
    max_output_nodes: int = 32_768
    max_output_depth: int = 20
    max_output_string_chars: int = 65_536
    max_concurrency: int = 2
    admission_wait_seconds: float = 0.05

    def __post_init__(self) -> None:
        integer_fields = (
            "max_input_bytes", "max_input_nodes", "max_input_depth",
            "max_input_string_chars", "max_output_bytes", "max_output_nodes",
            "max_output_depth", "max_output_string_chars", "max_concurrency",
        )
        for field_name in integer_fields:
            value = getattr(self, field_name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{field_name} must be a positive integer.")
        wait = self.admission_wait_seconds
        if isinstance(wait, bool) or not isinstance(wait, (int, float)) or not isfinite(wait) or wait < 0 or wait > 5:
            raise ValueError("admission_wait_seconds must be between 0 and 5 seconds.")


_GLOBAL_CAPABILITY_SEMAPHORE = BoundedSemaphore(6)


def _json_resource_error(
    value: Any, *, max_bytes: int, max_nodes: int, max_depth: int, max_string_chars: int
) -> str | None:
    """Bound structure before serialization, then verify the exact JSON byte size."""
    stack: list[tuple[Any, int]] = [(value, 0)]
    node_count = 0
    estimated_bytes = 0

    while stack:
        current, depth = stack.pop()
        node_count += 1
        if node_count > max_nodes:
            return "payload_node_limit_exceeded"
        if depth > max_depth:
            return "payload_nesting_exceeds_limit"

        if isinstance(current, str):
            if len(current) > max_string_chars:
                return "payload_string_limit_exceeded"
            estimated_bytes += len(current.encode("utf-8")) + 2
            estimated_bytes += sum(1 for char in current if char in ('"', "\\"))
            estimated_bytes += 5 * sum(1 for char in current if ord(char) < 0x20)
        elif isinstance(current, dict):
            if node_count + len(stack) + len(current) > max_nodes:
                return "payload_node_limit_exceeded"
            estimated_bytes += 2 + max(0, len(current) - 1)
            for key, item in current.items():
                if not isinstance(key, str):
                    return "payload_not_json_compatible"
                if len(key) > max_string_chars:
                    return "payload_string_limit_exceeded"
                estimated_bytes += len(key.encode("utf-8")) + 3
                estimated_bytes += sum(1 for char in key if char in ('"', "\\"))
                estimated_bytes += 5 * sum(1 for char in key if ord(char) < 0x20)
                stack.append((item, depth + 1))
        elif isinstance(current, list):
            if node_count + len(current) > max_nodes:
                return "payload_node_limit_exceeded"
            estimated_bytes += 2 + max(0, len(current) - 1)
            stack.extend((item, depth + 1) for item in current)
        elif current is None:
            estimated_bytes += 4
        elif isinstance(current, bool):
            estimated_bytes += 5 if current else 5
        elif isinstance(current, int):
            if current.bit_length() > max_bytes * 4:
                return "payload_too_large"
            estimated_bytes += len(str(current))
        elif isinstance(current, float):
            if not isfinite(current):
                return "payload_not_json_compatible"
            estimated_bytes += len(repr(current))
        else:
            return "payload_not_json_compatible"

        if estimated_bytes > max_bytes:
            return "payload_too_large"

    try:
        encoded_size = len(json.dumps(
            value, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).encode("utf-8"))
    except (TypeError, ValueError, OverflowError, RecursionError):
        return "payload_not_json_compatible"
    return "payload_too_large" if encoded_size > max_bytes else None


@dataclass(frozen=True)
class CapabilitySpec:
    capability_id: str
    description: str
    loader: CapabilityLoader
    required_fields: tuple[str, ...] = ()
    version: str = "1.0"
    optional_fields: tuple[str, ...] = ()
    resource_profile: CapabilityResourceProfile = CapabilityResourceProfile()


@dataclass(frozen=True)
class BuildProposal:
    subject_id: str
    capability_id: str
    reason: str
    required_evidence: tuple[str, ...]
    status: str = "approval_required"


class DemandDrivenSubjectEngine:
    """One subject-facing engine with lazy, validated internal capabilities."""

    def __init__(self, subject_id: str, display_name: str, version: str = "1.0") -> None:
        if not isinstance(subject_id, str) or not subject_id.strip():
            raise ValueError("subject_id must be non-empty text.")
        normalized = subject_id.strip().lower().replace(" ", "_")
        if normalized != subject_id:
            raise ValueError("subject_id must be normalized.")
        if not isinstance(display_name, str) or not display_name.strip():
            raise ValueError("display_name must be non-empty text.")
        if not isinstance(version, str) or not version.strip():
            raise ValueError("version must be non-empty text.")
        self.subject_id = normalized
        self.display_name = display_name.strip()
        self.version = version.strip()
        self._specs: dict[str, CapabilitySpec] = {}
        self._loaded: dict[str, CapabilityHandler] = {}
        self._disabled: set[str] = set()
        self._semaphores: dict[str, BoundedSemaphore] = {}
        self._lock = RLock()

    def declare_capability(self, spec: CapabilitySpec) -> None:
        if not isinstance(spec, CapabilitySpec):
            raise TypeError("spec must be a CapabilitySpec.")
        if not isinstance(spec.capability_id, str):
            raise TypeError("capability_id must be text.")
        key = spec.capability_id.strip().lower()
        if not key or key != spec.capability_id:
            raise ValueError("capability_id must be normalized.")
        if not isinstance(spec.description, str) or not spec.description.strip():
            raise ValueError("description must be non-empty text.")
        if not callable(spec.loader):
            raise TypeError("Capability loader must be callable.")
        if (not isinstance(spec.required_fields, tuple)
            or any(not isinstance(field, str) or not field.strip()
                   for field in spec.required_fields)):
            raise TypeError("required_fields must be a tuple of non-empty text fields.")
        if len(set(spec.required_fields)) != len(spec.required_fields):
            raise ValueError("required_fields must not contain duplicates.")
        if (not isinstance(spec.optional_fields, tuple)
            or any(not isinstance(field, str) or not field.strip()
                   for field in spec.optional_fields)):
            raise TypeError("optional_fields must be a tuple of non-empty text fields.")
        if len(set(spec.optional_fields)) != len(spec.optional_fields):
            raise ValueError("optional_fields must not contain duplicates.")
        if set(spec.required_fields) & set(spec.optional_fields):
            raise ValueError("required_fields and optional_fields must be disjoint.")
        if not isinstance(spec.version, str) or not spec.version.strip():
            raise ValueError("version must be non-empty text.")
        if not isinstance(spec.resource_profile, CapabilityResourceProfile):
            raise TypeError("resource_profile must be a CapabilityResourceProfile.")
        with self._lock:
            if key in self._specs:
                raise ValueError(f"Capability already declared: {key}")
            self._specs[key] = spec

    def _resolve_adapter_binding(self, loader: CapabilityLoader) -> str:
        """Resolve the callable target referenced by a zero-argument loader without invoking it."""
        code = getattr(loader, "__code__", None)
        if code is None:
            return "unresolved"
        for name in code.co_names:
            if name == "self":
                continue
            bound = getattr(self, name, None)
            if callable(bound):
                return f"{self.__class__.__module__}.{self.__class__.__name__}.{name}"
            candidate = getattr(loader, "__globals__", {}).get(name)
            if callable(candidate):
                module = getattr(candidate, "__module__", self.__class__.__module__)
                qualified = getattr(candidate, "__qualname__", name)
                return f"{module}.{qualified}"
        captured = list(getattr(loader, "__defaults__", ()) or ())
        closure = getattr(loader, "__closure__", None) or ()
        for cell in closure:
            try:
                captured.append(cell.cell_contents)
            except ValueError:
                continue
        for candidate in captured:
            if callable(candidate):
                module = getattr(candidate, "__module__", self.__class__.__module__)
                qualified = getattr(candidate, "__qualname__", getattr(candidate, "__name__", "callable"))
                return f"{module}.{qualified}"
        return "unresolved"

    def capability_manifest(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = []
            for key, spec in sorted(self._specs.items()):
                state = (CapabilityState.DISABLED if key in self._disabled else
                         CapabilityState.LOADED if key in self._loaded else
                         CapabilityState.AVAILABLE)
                rows.append({"capability_id": key, "state": state.value,
                             "version": spec.version, "description": spec.description,
                             "required_fields": list(spec.required_fields),
                             "optional_fields": list(spec.optional_fields),
                             "resource_profile": asdict(spec.resource_profile),
                             "adapter_binding": self._resolve_adapter_binding(spec.loader)})
            return rows

    def plan(self, capability_id: str) -> dict[str, Any]:
        if not isinstance(capability_id, str) or not capability_id.strip():
            return {"ok": False, "status": "invalid_input",
                    "error": "capability_id_must_be_text"}
        key = capability_id.strip().lower()
        with self._lock:
            if key in self._disabled:
                return {"ok": False, "status": "capability_disabled"}
            if key in self._specs:
                return {"ok": True, "status": "ready_to_load",
                        "subject": self.subject_id, "capability": key}
        proposal = BuildProposal(
            self.subject_id, key,
            "No approved implementation is registered for this requested capability.",
            ("subject-matter specification", "trusted source material",
             "acceptance tests", "security review", "human approval"),
        )
        return {"ok": False, "status": "build_required", "proposal": {
            "subject": proposal.subject_id, "capability": proposal.capability_id,
            "reason": proposal.reason, "required_evidence": list(proposal.required_evidence),
            "status": proposal.status,
        }}

    def execute(self, capability_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(capability_id, str) or not capability_id.strip():
            return {"ok": False, "status": "invalid_input",
                    "error": "capability_id_must_be_text"}
        key = capability_id.strip().lower()
        if not isinstance(payload, dict):
            return {"ok": False, "status": "invalid_input",
                    "error": "Capability input must be an object."}

        with self._lock:
            if key in self._disabled:
                return {"ok": False, "status": "capability_disabled"}
            spec = self._specs.get(key)
            if spec is None:
                return self.plan(key)
            missing = [name for name in spec.required_fields if name not in payload]
            if missing:
                return {"ok": False, "status": "invalid_input", "missing_fields": missing}
            allowed_fields = set(spec.required_fields) | set(spec.optional_fields)
            unexpected = sorted(set(payload) - allowed_fields)
            if unexpected:
                return {"ok": False, "status": "invalid_input",
                        "unexpected_fields": unexpected}
            profile = spec.resource_profile
            semaphore = self._semaphores.get(key)
            if semaphore is None:
                semaphore = BoundedSemaphore(profile.max_concurrency)
                self._semaphores[key] = semaphore

        input_error = _json_resource_error(
            payload,
            max_bytes=profile.max_input_bytes,
            max_nodes=profile.max_input_nodes,
            max_depth=profile.max_input_depth,
            max_string_chars=profile.max_input_string_chars,
        )
        if input_error:
            return {"ok": False, "status": "resource_limit", "error": input_error}

        if not _GLOBAL_CAPABILITY_SEMAPHORE.acquire(timeout=profile.admission_wait_seconds):
            return {"ok": False, "status": "resource_limit",
                    "error": "global_capability_concurrency_limit"}
        if not semaphore.acquire(timeout=profile.admission_wait_seconds):
            _GLOBAL_CAPABILITY_SEMAPHORE.release()
            return {"ok": False, "status": "resource_limit",
                    "error": "capability_concurrency_limit"}

        try:
            with self._lock:
                if key in self._disabled:
                    return {"ok": False, "status": "capability_disabled"}
                handler = self._loaded.get(key)
                if handler is None:
                    try:
                        candidate = spec.loader()
                        if not callable(candidate):
                            return {"ok": False, "status": "load_failed",
                                    "error": "Loader did not return a callable handler."}
                        self._loaded[key] = candidate
                        handler = candidate
                    except Exception as exc:
                        return {"ok": False, "status": "load_failed",
                                "error": type(exc).__name__}
            try:
                result = handler(payload)
            except Exception as exc:
                return {"ok": False, "status": "execution_error",
                        "error": type(exc).__name__}
            if not isinstance(result, dict) or not isinstance(result.get("ok"), bool):
                return {"ok": False, "status": "invalid_engine_output"}
            output_error = _json_resource_error(
                result,
                max_bytes=profile.max_output_bytes,
                max_nodes=profile.max_output_nodes,
                max_depth=profile.max_output_depth,
                max_string_chars=profile.max_output_string_chars,
            )
            if output_error:
                return {"ok": False, "status": "resource_limit",
                        "error": "capability_output_" + output_error}
            return {"ok": result["ok"], "status": "executed" if result["ok"] else "execution_failed",
                    "subject": self.subject_id, "subject_version": self.version,
                    "capability": key, "capability_version": spec.version, "result": result}
        finally:
            semaphore.release()
            _GLOBAL_CAPABILITY_SEMAPHORE.release()

    def disable(self, capability_id: str) -> None:
        if not isinstance(capability_id, str) or not capability_id.strip():
            raise ValueError("capability_id must be non-empty text.")
        key = capability_id.strip().lower()
        with self._lock:
            self._disabled.add(key)
            self._loaded.pop(key, None)

    def enable(self, capability_id: str) -> None:
        if not isinstance(capability_id, str) or not capability_id.strip():
            raise ValueError("capability_id must be non-empty text.")
        key = capability_id.strip().lower()
        with self._lock:
            if key not in self._specs:
                raise KeyError(f"Unknown declared capability: {key}")
            self._disabled.discard(key)

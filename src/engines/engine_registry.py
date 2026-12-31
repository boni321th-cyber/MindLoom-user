"""Typed registry for MindLoom's callable engine capabilities.

Only capabilities with an explicit handler are executable. Descriptive candidates
must not be registered as runnable engines.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from threading import BoundedSemaphore, RLock
from typing import Any, Callable

from src.engines.runtime_admission import (
    CapabilityResourceProfile,
    GLOBAL_CAPABILITY_SEMAPHORE,
    json_resource_error,
)


EngineHandler = Callable[[dict[str, Any]], dict[str, Any]]


@dataclass(frozen=True)
class EngineCapability:
    name: str
    version: str
    description: str
    subjects: tuple[str, ...]
    input_fields: tuple[str, ...]
    output_fields: tuple[str, ...]
    handler: EngineHandler
    resource_profile: CapabilityResourceProfile = CapabilityResourceProfile()


class EngineRegistry:
    """In-memory registry with duplicate protection and explicit execution lookup."""

    def __init__(self) -> None:
        self._engines: dict[str, EngineCapability] = {}
        self._semaphores: dict[str, BoundedSemaphore] = {}
        self._lock = RLock()

    def register(self, capability: EngineCapability) -> None:
        if not isinstance(capability, EngineCapability):
            raise TypeError("Only EngineCapability instances can be registered.")
        if not isinstance(capability.name, str):
            raise ValueError("Capability name must be text.")
        name = capability.name.strip()
        if not name or name != capability.name:
            raise ValueError("Capability name must be non-empty and normalized.")
        if not callable(capability.handler):
            raise TypeError("An executable capability requires a callable handler.")
        if not isinstance(capability.resource_profile, CapabilityResourceProfile):
            raise TypeError("resource_profile must be a CapabilityResourceProfile.")
        with self._lock:
            if name in self._engines:
                raise ValueError(f"Capability already registered: {name}")
            self._engines[name] = capability
            self._semaphores[name] = BoundedSemaphore(capability.resource_profile.max_concurrency)

    def get(self, name: str) -> EngineCapability | None:
        with self._lock:
            return self._engines.get(str(name or "").strip())

    def supports(self, name: str, subject: str | None = None) -> bool:
        capability = self.get(name)
        return bool(
            capability
            and (subject is None or not capability.subjects or subject in capability.subjects)
        )

    def list_capabilities(self) -> list[dict[str, Any]]:
        with self._lock:
            capabilities = sorted(self._engines.values(), key=lambda value: value.name)
        return [
            {
                "name": item.name,
                "version": item.version,
                "description": item.description,
                "subjects": list(item.subjects),
                "input_fields": list(item.input_fields),
                "output_fields": list(item.output_fields),
                "executable": True,
                "resource_profile": asdict(item.resource_profile),
                "resource_admission": "bounded_json_input_output_and_process_concurrency",
            }
            for item in capabilities
        ]

    def execute(self, name: str, payload: dict[str, Any], subject: str | None = None) -> dict[str, Any]:
        capability = self.get(name)
        if capability is None:
            return {"ok": False, "status": "capability_unavailable", "error": f"Unknown capability: {name}"}
        if subject and capability.subjects and subject not in capability.subjects:
            return {"ok": False, "status": "subject_not_supported", "error": f"{name} does not support {subject}."}
        if not isinstance(payload, dict):
            return {"ok": False, "status": "invalid_input", "error": "Engine input must be an object."}
        missing = [field for field in capability.input_fields if field not in payload]
        if missing:
            return {
                "ok": False,
                "status": "invalid_input",
                "missing_fields": missing,
                "error": "Required engine input fields are missing.",
            }

        profile = capability.resource_profile
        input_error = json_resource_error(
            payload,
            max_bytes=profile.max_input_bytes,
            max_nodes=profile.max_input_nodes,
            max_depth=profile.max_input_depth,
            max_string_chars=profile.max_input_string_chars,
        )
        if input_error:
            return {"ok": False, "status": "resource_limit", "error": input_error}

        with self._lock:
            semaphore = self._semaphores[name]
        if not GLOBAL_CAPABILITY_SEMAPHORE.acquire(timeout=profile.admission_wait_seconds):
            return {"ok": False, "status": "resource_limit",
                    "error": "global_capability_concurrency_limit"}
        if not semaphore.acquire(timeout=profile.admission_wait_seconds):
            GLOBAL_CAPABILITY_SEMAPHORE.release()
            return {"ok": False, "status": "resource_limit",
                    "error": "capability_concurrency_limit"}
        try:
            try:
                result = capability.handler(payload)
            except Exception as exc:
                return {"ok": False, "status": "execution_error",
                        "capability": name, "error": f"Engine execution failed: {type(exc).__name__}"}
            if not isinstance(result, dict) or not isinstance(result.get("ok"), bool):
                return {"ok": False, "status": "invalid_engine_output",
                        "error": f"{name} returned an invalid result."}
            output_error = json_resource_error(
                result,
                max_bytes=profile.max_output_bytes,
                max_nodes=profile.max_output_nodes,
                max_depth=profile.max_output_depth,
                max_string_chars=profile.max_output_string_chars,
            )
            if output_error:
                return {"ok": False, "status": "resource_limit",
                        "error": "capability_output_" + output_error}
            return {
                "ok": bool(result["ok"]),
                "status": "executed" if result["ok"] else "execution_failed",
                "capability": name,
                "result": result,
            }
        finally:
            semaphore.release()
            GLOBAL_CAPABILITY_SEMAPHORE.release()


def build_default_registry() -> EngineRegistry:
    """Register only currently callable, bounded engines; imports stay lazy."""

    registry = EngineRegistry()

    def arithmetic(data):
        from src.engines.safe_math_executor import SafeMathExecutor
        return SafeMathExecutor().evaluate(data.get("expression", ""))

    def symbolic(data):
        from src.engines.symbolic_math_executor import SymbolicMathExecutor
        return SymbolicMathExecutor().solve(data.get("equation", ""))

    def graph(data):
        from src.engines.graph_lesson import graph_lesson_steps
        expression = str(data.get("graph_expression") or "")
        expression = expression.replace("²", "**2").replace("³", "**3")
        steps = graph_lesson_steps(expression)
        return {"ok": bool(steps), "steps": steps or [], "engine": "SymPy graph engine"}

    definitions = [
        EngineCapability("safe_arithmetic", "1.0", "Restricted AST numeric arithmetic; reusable across domains.", (), ("expression",), ("value",), arithmetic),
        EngineCapability("symbolic_math", "1.0", "Bounded one-variable polynomial solving with substitution checks; reusable across domains.", (), ("equation",), ("solutions", "verification"), symbolic),
        EngineCapability("graph_engine", "1.0", "Validated single-variable function visualization.", (), ("graph_expression",), ("steps",), graph),
    ]
    for definition in definitions:
        registry.register(definition)
    return registry

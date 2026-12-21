"""Question-route execution coordinator with mandatory output validation."""
from __future__ import annotations
from typing import Any
from src.engines.engine_registry import EngineRegistry, build_default_registry
from src.engines.output_validator import EngineOutputValidator
from src.engines.task_planner import TaskPlanner


class ExecutionOrchestrator:
    """Execute registered capabilities and validate every successful result."""
    def __init__(self, registry: EngineRegistry | None = None, validator: EngineOutputValidator | None = None) -> None:
        self.registry = registry or build_default_registry()
        self.validator = validator or EngineOutputValidator()

    @staticmethod
    def _validate_plan(route: dict[str, Any], plan: dict[str, Any]) -> tuple[bool, str, set[str]]:
        """Ensure the supplied plan describes exactly the executable candidates in this route."""
        requested_subject = str(route.get("subject") or "general").strip().lower()
        from src.engines.capability_catalog import capability_catalog
        catalogue = capability_catalog(requested_subject)
        if not catalogue.get("ok"):
            return False, "No trusted capability catalogue is available for this route.", set()
        subject = catalogue["subject"]
        question = str(route.get("original_question") or route.get("topic") or "").strip()
        if not isinstance(plan, dict) or plan.get("ok") is not True:
            return False, "A successful execution plan is required.", set()
        if str(plan.get("subject") or "").strip().lower() != subject:
            return False, "The plan subject does not match the validated route.", set()
        if plan.get("manifest_hash") != catalogue.get("manifest_hash"):
            return False, "The plan capability manifest is stale or does not match the current catalogue.", set()
        if str(plan.get("question") or "").strip() != question:
            return False, "The plan question does not match the validated route.", set()

        actions = plan.get("actions")
        capabilities = plan.get("capabilities")
        if not isinstance(actions, list) or not isinstance(capabilities, list):
            return False, "The plan action/capability declarations are malformed.", set()
        action_names = []
        for action in actions:
            if not isinstance(action, dict):
                return False, "The plan contains a malformed action.", set()
            name = action.get("capability")
            if not isinstance(name, str) or not name.strip():
                return False, "Every planned action must name a capability.", set()
            action_names.append(name.strip().lower())
        if len(action_names) != len(set(action_names)):
            return False, "The plan contains duplicate capability actions.", set()
        if any(not isinstance(name, str) or not name.strip() for name in capabilities):
            return False, "The plan capability list is malformed.", set()
        declared = {name.strip().lower() for name in capabilities}
        if declared != set(action_names):
            return False, "The plan capability list does not match its actions.", set()
        if "response_generation" not in declared:
            return False, "The plan is missing its response-generation action.", set()

        # Derive the exact set of executable candidates from the already validated route.
        expected = set()
        raw_intent = route.get("intent")
        if raw_intent is None or not str(raw_intent).strip():
            raw_intent = "calculate" if route.get("expression") else (
                "solve" if route.get("equation") else "explain"
            )
        intent = str(raw_intent).strip().lower()
        if intent in {"solve", "calculate", "prove"}:
            if route.get("expression"):
                expected.add("safe_arithmetic")
            if route.get("equation"):
                expected.add("symbolic_math")
        engine_capability = str(route.get("engine_capability") or "").strip().lower()
        if engine_capability == "linear_equation":
            expected.discard("symbolic_math")
        if route.get("graph_expression"):
            expected.add("graph_engine")
        if engine_capability and isinstance(route.get("engine_payload"), dict) and route["engine_payload"]:
            expected.add(engine_capability)
        planned_executable = declared - {"response_generation"}
        catalogue_names = {
            item["id"].split(":", 1)[1]
            for item in catalogue.get("capabilities", [])
            if isinstance(item, dict) and isinstance(item.get("id"), str)
        }
        if not planned_executable.issubset(catalogue_names):
            return False, "The plan contains a capability absent from the current catalogue.", set()
        if planned_executable != expected:
            return False, "The plan does not exactly match the executable candidates in the route.", set()
        return True, "", planned_executable

    def execute(self, route: dict[str, Any], plan: dict[str, Any] | None = None) -> dict[str, Any]:
        if not isinstance(route, dict) or not route.get("ok"):
            return {"ok": False, "status": "invalid_route", "error": "A successful question route is required.", "executions": []}
        subject = str(route.get("subject") or "general").strip().lower()
        question = str(route.get("original_question") or route.get("topic") or "").strip()
        if not question:
            return {"ok": False, "status": "invalid_route", "error": "The student question is missing.", "executions": []}

        # Compatibility callers may omit a plan, but execution still goes through the planner.
        selected_plan = plan if plan is not None else TaskPlanner().plan(route)
        plan_valid, plan_error, planned = self._validate_plan(route, selected_plan)
        if not plan_valid:
            return {"ok": False, "status": "invalid_plan", "error": plan_error,
                    "subject": subject, "question": question, "executions": []}

        candidates: list[tuple[str, dict[str, Any]]] = []
        # Execute only actions explicitly present in the validated plan.
        if "safe_arithmetic" in planned:
            candidates.append(("safe_arithmetic", {"expression": route["expression"]}))
        if "symbolic_math" in planned:
            candidates.append(("symbolic_math", {"equation": route["equation"]}))
        if "graph_engine" in planned:
            candidates.append(("graph_engine", {"graph_expression": route["graph_expression"]}))
        executions = []
        for name, payload in candidates:
            result = self.registry.execute(name, payload, subject=subject)
            if result.get("ok"):
                validation = self.validator.validate(name, result.get("result"), payload)
                result["validation"] = validation
                result["release_status"] = validation["release_decision"]
                if not validation.get("display_allowed"):
                    result["ok"] = False
                    result["status"] = "blocked_invalid_output"
            executions.append(result)

        # Subject-specific computation is dispatched only if the validated plan contains it.
        engine_capability = str(route.get("engine_capability") or "").strip().lower()
        engine_payload = route.get("engine_payload")
        if engine_capability in planned and isinstance(engine_payload, dict):
            from src.engines.global_core import get_global_core
            subject_result = get_global_core().route(subject, engine_capability, engine_payload)
            if subject_result.get("ok"):
                validation = self.validator.validate(engine_capability, subject_result.get("result"), engine_payload)
                subject_result["validation"] = validation
                subject_result["release_status"] = validation["release_decision"]
                if not validation.get("display_allowed"):
                    subject_result["ok"] = False
                    subject_result["status"] = "blocked_invalid_output"
            executions.append(subject_result)
        succeeded = [item for item in executions if item.get("ok")]
        failed = [item for item in executions if not item.get("ok")]
        if not executions:
            status = "no_matching_capability"
        elif succeeded and failed:
            status = "partially_executed"
        elif succeeded:
            status = "executed"
        else:
            status = "execution_failed"
        return {"ok": bool(succeeded), "status": status, "plan_status": "validated_and_executed",
                "subject": subject, "question": question, "executions": executions,
                "available_capabilities": [item["name"] for item in self.registry.list_capabilities()]}

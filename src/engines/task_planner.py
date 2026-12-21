"""Question-driven, manifest-bound planning for MindLoom.

The model may help interpret a question, but only declared capabilities can enter
an executable plan. Planning is bounded and does not execute tools.
"""
from __future__ import annotations

from src.engines.capability_catalog import capability_catalog


class TaskPlanner:
    """Build a small plan bound to the current capability catalogue."""

    def plan(self, route: dict) -> dict:
        if not isinstance(route, dict) or not route.get("ok"):
            return {"ok": False, "error": "A successful question route is required."}

        question = str(route.get("original_question") or route.get("topic") or "").strip()
        if not question:
            return {"ok": False, "error": "The student's question is missing."}

        requested_subject = str(route.get("subject") or "general").strip().lower()
        catalogue = capability_catalog(requested_subject)
        if not catalogue.get("ok"):
            return {
                "ok": False,
                "status": "catalog_unavailable",
                "error": "No trusted capability catalogue is available for this subject.",
            }
        subject = catalogue["subject"]
        declared = {
            item["id"].split(":", 1)[1]
            for item in catalogue.get("capabilities", [])
            if isinstance(item, dict) and isinstance(item.get("id"), str)
        }

        raw_intent = route.get("intent")
        if raw_intent is None or not str(raw_intent).strip():
            # Compatibility for validated legacy routes: an explicitly extracted
            # numeric expression is a calculation request, not an explanation.
            raw_intent = "calculate" if route.get("expression") else (
                "solve" if route.get("equation") else "explain"
            )
        intent = str(raw_intent).strip().lower()
        if intent not in {
            "explain", "solve", "calculate", "prove", "compare",
            "analyze", "summarize", "translate", "create", "other",
        }:
            intent = "other"

        actions = [{
            "capability": "response_generation",
            "purpose": "Prepare a response grounded in the submitted question.",
            "status": "planned",
        }]
        capabilities = {"response_generation"}

        def add_candidate(name: str, purpose: str) -> dict | None:
            if name not in declared:
                return {
                    "ok": False,
                    "status": "capability_not_declared",
                    "error": f"Requested capability is not declared for this subject: {name}",
                }
            actions.append({"capability": name, "purpose": purpose, "status": "planned"})
            capabilities.add(name)
            return None

        if intent in {"solve", "calculate", "prove"}:
            if route.get("equation") and route.get("engine_capability") != "linear_equation":
                error = add_candidate(
                    "symbolic_math",
                    "Solve the verbatim single-variable polynomial equation with a restricted parser and substitution checks.",
                )
                if error:
                    return error
            if route.get("expression"):
                error = add_candidate(
                    "safe_arithmetic",
                    "Evaluate the extracted numeric expression with a restricted arithmetic parser.",
                )
                if error:
                    return error

        engine_capability = str(route.get("engine_capability") or "").strip().lower()
        engine_payload = route.get("engine_payload")
        if engine_capability and isinstance(engine_payload, dict) and engine_payload:
            error = add_candidate(
                engine_capability,
                f"Execute the {subject} subject engine using explicit inputs extracted from the question.",
            )
            if error:
                return error

        if route.get("graph_expression"):
            error = add_candidate(
                "graph_engine",
                "Build a graph lesson from the verbatim function expression using the existing graph engine.",
            )
            if error:
                return error

        return {
            "ok": True,
            "subject": subject,
            "intent": intent,
            "question": question,
            "actions": actions,
            "capabilities": sorted(capabilities),
            "manifest_hash": catalogue["manifest_hash"],
            "manifest_schema_version": catalogue["schema_version"],
            "execution_status": "plan_created_not_executed",
            "limitations": [
                "The plan is bound to the current declaration hash; execution must re-check it.",
                "A declaration does not prove that a capability is correct, measured, or learner-evaluated.",
                "Only the orchestrator may execute actions after policy and input validation.",
            ],
        }

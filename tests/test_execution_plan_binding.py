import unittest
from unittest.mock import Mock

from src.engines.engine_registry import build_default_registry
from src.engines.execution_orchestrator import ExecutionOrchestrator
from src.engines.task_planner import TaskPlanner


class ExecutionPlanBindingTests(unittest.TestCase):
    def setUp(self):
        self.route = {
            "ok": True,
            "subject": "biology",
            "intent": "calculate",
            "original_question": "Calculate 12 * 3",
            "expression": "12 * 3",
        }

    def test_orchestrator_executes_only_the_planned_shared_capability(self):
        plan = TaskPlanner().plan(self.route)
        result = ExecutionOrchestrator().execute(self.route, plan=plan)

        self.assertTrue(result["ok"])
        self.assertEqual(result["status"], "executed")
        self.assertEqual(result["plan_status"], "validated_and_executed")
        self.assertEqual([item.get("capability") for item in result["executions"]], ["safe_arithmetic"])
        self.assertEqual(result["executions"][0]["result"]["value"], 36)

    def test_stale_manifest_hash_fails_before_any_tool_execution(self):
        plan = TaskPlanner().plan(self.route)
        plan["manifest_hash"] = "stale-manifest-hash"
        registry = Mock(wraps=build_default_registry())
        result = ExecutionOrchestrator(registry=registry).execute(self.route, plan=plan)

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "invalid_plan")
        self.assertIn("manifest", result["error"])
        registry.execute.assert_not_called()

    def test_mismatched_plan_question_fails_before_any_tool_execution(self):
        plan = TaskPlanner().plan(self.route)
        plan["question"] = "A different question"
        registry = Mock(wraps=build_default_registry())
        result = ExecutionOrchestrator(registry=registry).execute(self.route, plan=plan)

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "invalid_plan")
        registry.execute.assert_not_called()

    def test_explanation_intent_does_not_execute_an_unplanned_arithmetic_candidate(self):
        route = {
            "ok": True,
            "subject": "mathematics",
            "intent": "explain",
            "original_question": "Explain why 12 * 3 gives 36",
            "expression": "12 * 3",
        }
        plan = TaskPlanner().plan(route)
        result = ExecutionOrchestrator().execute(route, plan=plan)

        self.assertTrue(result["plan_status"] == "validated_and_executed")
        self.assertEqual(result["status"], "no_matching_capability")
        self.assertEqual(result["executions"], [])

    def test_plan_cannot_omit_a_route_candidate(self):
        plan = TaskPlanner().plan(self.route)
        plan["actions"] = [
            {"capability": "response_generation", "purpose": "Prepare the response."}
        ]
        plan["capabilities"] = ["response_generation"]
        registry = Mock(wraps=build_default_registry())
        result = ExecutionOrchestrator(registry=registry).execute(self.route, plan=plan)

        self.assertEqual(result["status"], "invalid_plan")
        registry.execute.assert_not_called()

    def test_plan_action_and_capability_lists_must_match(self):
        plan = TaskPlanner().plan(self.route)
        plan["capabilities"] = ["response_generation"]
        registry = Mock(wraps=build_default_registry())
        result = ExecutionOrchestrator(registry=registry).execute(self.route, plan=plan)

        self.assertEqual(result["status"], "invalid_plan")
        registry.execute.assert_not_called()

    def test_subject_equation_solver_is_not_duplicated_as_shared_symbolic_tool(self):
        route = {
            "ok": True,
            "subject": "mathematics",
            "intent": "solve",
            "original_question": "Solve x = 2",
            "equation": "x = 2",
            "engine_capability": "linear_equation",
            "engine_payload": {"equation": "x = 2"},
        }
        plan = TaskPlanner().plan(route)
        names = {item["capability"] for item in plan["actions"]}

        self.assertIn("linear_equation", names)
        self.assertNotIn("symbolic_math", names)
        self.assertEqual(
            ExecutionOrchestrator._validate_plan(route, plan),
            (True, "", {"linear_equation"}),
        )

    def test_legacy_call_still_uses_a_planner_generated_plan(self):
        result = ExecutionOrchestrator().execute(self.route)

        self.assertTrue(result["ok"])
        self.assertEqual(result["plan_status"], "validated_and_executed")
        self.assertEqual(result["executions"][0]["capability"], "safe_arithmetic")


if __name__ == "__main__":
    unittest.main()

"""Tests for passing validated subject-engine calculations into teacher lessons."""
import json
import unittest

from src.ai_engine import AIEngine, format_engine_context


class EngineLessonContextTests(unittest.TestCase):
    def _execution(self, *, status="ready_with_checks", allowed=True, ok=True, result=None):
        return {
            "subject": "physics",
            "executions": [{
                "ok": ok,
                "name": "linear_kinematics",
                "result": result or {"ok": True, "final_velocity_m_s": 10.0, "displacement_m": 25.0},
                "release_status": status,
                "validation": {
                    "display_allowed": allowed,
                    "release_decision": status,
                    "checks": ["kinematics_recomputed"],
                    "warning": "Independent recomputation passed; general factual truth is not established.",
                },
            }],
        }

    def test_only_successful_display_allowed_engine_outputs_are_formatted(self):
        encoded = format_engine_context(self._execution())
        self.assertTrue(encoded)
        payload = json.loads(encoded)
        self.assertEqual(payload[0]["capability"], "linear_kinematics")
        self.assertEqual(payload[0]["result"]["final_velocity_m_s"], 10.0)

    def test_failed_or_blocked_engine_outputs_are_never_passed_to_the_teacher(self):
        self.assertEqual(format_engine_context(self._execution(ok=False)), "")
        self.assertEqual(format_engine_context(self._execution(allowed=False)), "")
        self.assertEqual(format_engine_context({"executions": [{"ok": True, "result": {"x": 1}}]}), "")

    def test_context_is_bounded_and_rejects_non_finite_values(self):
        self.assertEqual(format_engine_context(self._execution(), max_chars=10), "")
        self.assertEqual(format_engine_context(self._execution(result={"value": float("nan")})), "")

    def test_review_status_and_warning_are_preserved_for_transparent_teaching(self):
        payload = json.loads(format_engine_context(self._execution(status="needs_review")))
        self.assertEqual(payload[0]["release_status"], "needs_review")
        self.assertIn("not established", payload[0]["warning"])

    def test_prompt_receives_computation_as_non_citation_context(self):
        context = format_engine_context(self._execution())
        _, prompt = AIEngine()._build_prompt(
            "physics", "calculate final velocity", "Bengali", "beginner",
            engine_context=context,
        )
        self.assertIn("VALIDATED SUBJECT-ENGINE COMPUTATION", prompt)
        self.assertIn("not a source citation", prompt)
        self.assertIn("kinematics_recomputed", prompt)
        self.assertIn("do not invent sources", prompt.lower())

    def test_prompt_warns_when_domain_result_needs_review(self):
        context = format_engine_context(self._execution(status="needs_review"))
        _, prompt = AIEngine()._build_prompt(
            "physics", "explain this result", "English", "intermediate",
            engine_context=context,
        )
        self.assertIn("needs_review", prompt)
        self.assertIn("not been independently verified", prompt)
    def test_explicit_subject_selection_executes_each_of_the_25_engines_before_lesson_generation(self):
        from unittest.mock import Mock, patch
        from api.index import LessonRequest, _create_lesson
        from src.engines.execution_orchestrator import ExecutionOrchestrator
        from src.engines.global_core import GlobalCore, _CORE_ENGINE_FACTORIES

        lesson = {
            "title": "Domain lesson",
            "steps": [
                {"say": "First.", "draw": {"type": "text", "content": "First"}},
                {"say": "Next.", "draw": {"type": "text", "content": "Next"}},
                {"say": "Try it.", "draw": {"type": "text", "content": "Practice"}},
            ],
        }
        question = "Explain one foundational idea."
        with patch("src.engines.rag_knowledge_base.get_shared_rag_knowledge_base") as rag_class:
            rag_class.return_value.retrieve.return_value = {"matches": [], "status": "empty"}
            for subject in _CORE_ENGINE_FACTORIES:
                with self.subTest(subject=subject):
                    ai = Mock()
                    ai.generate_lesson.return_value = dict(lesson)
                    route = {
                        "ok": True, "subject": subject, "topic": question,
                        "original_question": question, "language": "English",
                        "level": "beginner", "intent": "explain",
                    }
                    core = GlobalCore()
                    with patch("api.index._ai", return_value=ai), \
                         patch("api.index.QuestionRouter") as router_class, \
                         patch("api.index._orchestrator", return_value=ExecutionOrchestrator()), \
                         patch("src.engines.global_core.get_global_core", return_value=core):
                        router_class.return_value.understand.return_value = route
                        response = _create_lesson(LessonRequest(
                            question=question, subject=subject, level="beginner",
                        ))
                    self.assertTrue(response["ok"], response)
                    self.assertEqual(response["engine_execution"]["status"], "executed")
                    execution = response["engine_execution"]["executions"][0]
                    self.assertEqual(execution["subject"], subject)
                    self.assertEqual(execution["capability"], "domain_query")
                    self.assertEqual(json.loads(ai.generate_lesson.call_args.kwargs["engine_context"])[0]["capability"], "domain_query")
                    self.assertEqual(core.health()["instantiated_subjects"], [subject])

    def test_api_passes_validated_engine_context_into_live_lesson_generation(self):
        from unittest.mock import Mock, patch
        from api.index import LessonRequest, _create_lesson

        ai = Mock()
        ai.generate_lesson.return_value = {
            "title": "Kinematics", "steps": [
                {"say": "First.", "draw": {"type": "text", "content": "u = 0"}},
                {"say": "Then.", "draw": {"type": "text", "content": "v = u + at"}},
                {"say": "Try it.", "draw": {"type": "text", "content": "Practice"}},
            ],
        }
        route = {
            "ok": True, "subject": "physics", "topic": "kinematics",
            "language": "English", "level": "beginner", "intent": "calculate",
            "original_question": "Calculate final velocity",
            "engine_capability": "linear_kinematics",
            "engine_payload": {"initial_velocity_m_s": 0, "acceleration_m_s2": 2, "time_s": 5},
        }
        orchestrator = Mock()
        orchestrator.execute.return_value = self._execution()
        with patch("api.index._ai", return_value=ai), \
             patch("api.index.QuestionRouter") as router_cls, \
             patch("api.index.TaskPlanner") as planner_cls, \
             patch("api.index._orchestrator", return_value=orchestrator):
            router_cls.return_value.understand.return_value = route
            planner_cls.return_value.plan.return_value = {"steps": []}
            response = _create_lesson(LessonRequest(
                question="Calculate final velocity", subject="general", level="beginner"
            ))
        self.assertTrue(response["ok"])
        orchestrator.execute.assert_called_once_with(route, plan={"steps": []})
        kwargs = ai.generate_lesson.call_args.kwargs
        self.assertIn("linear_kinematics", kwargs["engine_context"])
        self.assertIn("final_velocity_m_s", kwargs["engine_context"])
        self.assertEqual(kwargs["model_token_budgets"]["qwen/qwen3.8-27b"], 900)
        self.assertEqual(kwargs["model_token_budgets"]["openai/gpt-oss-120b"], 3500)


if __name__ == "__main__":
    unittest.main()
import json
import unittest

from src.learner_context import build_learner_context
from src.teaching_strategy import (
    STRATEGY_POLICY_VERSION,
    format_strategy_context,
    select_teaching_strategy,
)


class TeachingStrategyTests(unittest.TestCase):
    def test_task_intent_selects_distinct_general_strategy_families(self):
        expected = {
            "explain": "concept_first",
            "solve": "worked_example",
            "prove": "guided_inquiry",
            "compare": "contrastive_comparison",
            "summarize": "retrieval_summary",
            "translate": "meaning_preserving_language",
            "create": "guided_creation",
        }
        for intent, strategy in expected.items():
            with self.subTest(intent=intent):
                decision = select_teaching_strategy(intent=intent)
                self.assertEqual(decision["strategy_id"], strategy)
                self.assertEqual(decision["policy_version"], STRATEGY_POLICY_VERSION)
                self.assertIn(f"intent:{intent}", decision["reason_codes"])

    def test_low_mastery_prerequisite_signal_selects_bridge(self):
        context = build_learner_context("mathematics", [
            {"subject": "mathematics", "skill_key": "skill-opaque-1",
             "mastery_score": 40, "attempts_total": 3}
        ], [])
        decision = select_teaching_strategy("explain", "beginner", context)
        self.assertEqual(decision["strategy_id"], "prerequisite_bridge")
        self.assertIn("prerequisite_support_signal", decision["reason_codes"])

    def test_recurring_error_is_a_hypothesis_not_a_diagnosis(self):
        context = build_learner_context("mathematics", [], [
            {"subject": "mathematics", "skill_key": "skill-opaque-1",
             "error_code": "concept", "occurrences": 3}
        ])
        decision = select_teaching_strategy("solve", "beginner", context)
        self.assertEqual(decision["strategy_id"], "misconception_repair")
        self.assertIn("not a diagnosis", decision["limitations"][0].lower())
        self.assertIn("Investigate the learner's reasoning", decision["rationale"])

    def test_explicit_confusion_signal_takes_priority_over_intent(self):
        decision = select_teaching_strategy("calculate", response_signal="confused")
        self.assertEqual(decision["strategy_id"], "misconception_repair")

    def test_unknown_prerequisite_or_malformed_history_uses_safe_default(self):
        decision = select_teaching_strategy(
            "explain", "unknown", "{not-json", prerequisite_status="unknown"
        )
        self.assertEqual(decision["strategy_id"], "concept_first")
        self.assertEqual(decision["level"], "beginner")
        self.assertEqual(decision["confidence"], "rule_based")

    def test_advanced_confident_learner_gets_transfer_not_fixed_learning_style(self):
        context = build_learner_context("mathematics", [
            {"subject": "mathematics", "skill_key": "skill-opaque-2",
             "mastery_score": 92, "attempts_total": 5}
        ], [])
        decision = select_teaching_strategy("explain", "advanced", context)
        self.assertEqual(decision["strategy_id"], "challenge_transfer")

    def test_decision_has_a_checkpoint_fallback_and_auditable_rationale(self):
        decision = select_teaching_strategy("compare")
        self.assertTrue(decision["sequence"])
        self.assertTrue(decision["checkpoint"])
        self.assertTrue(decision["fallback"])
        self.assertTrue(decision["reason_codes"])
        self.assertEqual(decision["confidence"], "rule_based")

    def test_strategy_context_is_bounded_and_version_checked(self):
        decision = select_teaching_strategy("solve")
        encoded = format_strategy_context(decision)
        self.assertLessEqual(len(encoded), 2400)
        self.assertEqual(json.loads(encoded)["strategy_id"], "worked_example")
        self.assertEqual(format_strategy_context({"policy_version": "other"}), "")


    def test_lesson_prompt_receives_versioned_strategy_decision(self):
        from src.ai_engine import AIEngine
        decision = select_teaching_strategy("solve", "beginner")
        context = format_strategy_context(decision)
        _, prompt = AIEngine.__new__(AIEngine)._build_prompt(
            "mathematics", "A runtime-provided question", "Bengali", "beginner",
            strategy_context=context,
        )
        self.assertIn("TEACHING STRATEGY DECISION", prompt)
        self.assertIn('"strategy_id":"worked_example"', prompt)
        self.assertIn("Treat rationale and learner-history signals as limited evidence", prompt)


    def test_generate_lesson_uses_selector_in_real_provider_request_path(self):
        from types import SimpleNamespace
        from src.ai_engine import AIEngine

        lesson = {
            "title": "Runtime lesson",
            "steps": [
                {"say": "We begin with the known values. This gives us a clear starting point.",
                 "draw": {"type": "text", "content": "Known values"}},
                {"say": "Now we apply the relevant relationship. Each substitution follows from the given information.",
                 "draw": {"type": "text", "content": "Formula → substitution"}},
                {"say": "We check the result against the original question. That check helps catch an arithmetic slip.",
                 "draw": {"type": "text", "content": "Check the result"}},
            ],
        }
        captured = {}
        engine = AIEngine.__new__(AIEngine)
        engine.client = object()
        engine.models = ["test-model"]

        def provider_call(**kwargs):
            captured.update(kwargs)
            message = SimpleNamespace(content=json.dumps(lesson))
            choice = SimpleNamespace(message=message, finish_reason="stop")
            return SimpleNamespace(choices=[choice])

        result = engine.generate_lesson(
            "mathematics", "Runtime-provided question", "English", "beginner",
            reference="", intent="solve", provider_call=provider_call,
        )
        self.assertEqual(result.get("_reason"), None)
        prompt = captured["messages"][1]["content"]
        self.assertIn("TEACHING STRATEGY DECISION", prompt)
        self.assertIn('"strategy_id":"worked_example"', prompt)

    def test_selector_is_topic_independent(self):
        first = select_teaching_strategy("explain", "beginner")
        second = select_teaching_strategy("explain", "beginner")
        self.assertEqual(first, second)
        self.assertNotIn("topic", first)
        self.assertNotIn("chapter", first)


if __name__ == "__main__":
    unittest.main()

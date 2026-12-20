"""Tests for privacy-bounded adaptive learner context."""
import json
import unittest
from src.learner_context import build_learner_context

class LearnerContextTests(unittest.TestCase):
    def test_subject_filter_and_repeated_signals(self):
        result = json.loads(build_learner_context("mathematics", [
            {"subject":"mathematics","skill_key":"fractions","mastery_score":40,"attempts_total":4},
            {"subject":"physics","skill_key":"vectors","mastery_score":20,"attempts_total":5},
            {"subject":"mathematics","skill_key":"strong","mastery_score":90,"attempts_total":8},
            {"subject":"mathematics","skill_key":"single","mastery_score":20,"attempts_total":1},
        ], [
            {"subject":"mathematics","skill_key":"fractions","error_code":"concept","occurrences":3},
            {"subject":"physics","skill_key":"vectors","error_code":"unit","occurrences":8},
        ]))
        self.assertEqual(result["revisit_gently"], [{"skill":"fractions","mastery_percent":40,"attempts":4}])
        self.assertEqual(result["recurring_misconceptions"], [{"skill":"fractions","pattern":"concept","occurrences":3}])
        self.assertEqual(result["already_confident"], [
            {"skill": "strong", "mastery_percent": 90.0, "attempts": 8}
        ])

    def test_empty_history_returns_empty_and_strong_history_is_recognized(self):
        self.assertEqual(build_learner_context("math", [], []), "")
        result = json.loads(build_learner_context("math", [
            {"subject":"math","skill_key":"algebra","mastery_score":90,"attempts_total":4}
        ], []))
        self.assertEqual(result["already_confident"], [
            {"skill":"algebra","mastery_percent":90,"attempts":4}
        ])

    def test_rejects_nonfinite_and_boolean_counts(self):
        result = json.loads(build_learner_context("math", [
            {"subject":"math","skill_key":"nan","mastery_score":float("nan"),"attempts_total":9},
            {"subject":"math","skill_key":"bad","mastery_score":10,"attempts_total":True},
            {"subject":"math","skill_key":"good","mastery_score":30,"attempts_total":2},
        ], [{"subject":"math","skill_key":"x","error_code":"logic","occurrences":float("inf")}]))
        self.assertEqual([item["skill"] for item in result["revisit_gently"]], ["good"])
        self.assertEqual(result["recurring_misconceptions"], [])

    def test_bounds_count_and_label_length(self):
        rows = [{"subject":"math","skill_key":"x"*500,"mastery_score":20,"attempts_total":2} for _ in range(30)]
        result = json.loads(build_learner_context("math", rows, []))
        self.assertLessEqual(len(result["revisit_gently"]), 5)
        self.assertLessEqual(len(result["revisit_gently"][0]["skill"]), 80)

    def test_prompt_uses_history_as_nonjudgmental_signal(self):
        from src.ai_engine import AIEngine
        _, prompt = AIEngine()._build_prompt("math", "temporary test concept", "Bengali", "beginner", learner_context='{"subject":"math"}')
        self.assertIn("RECENT LEARNING SIGNALS", prompt)
        self.assertIn("not a diagnosis or a fixed label", prompt)
        self.assertIn("Never let history override the student's current question", prompt)

if __name__ == "__main__":
    unittest.main()

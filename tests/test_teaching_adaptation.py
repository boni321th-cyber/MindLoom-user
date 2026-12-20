"""Tests for response-aware assessment teaching moves."""
import unittest

from src.teaching_adaptation import build_assessment_teaching_adaptation


class AssessmentTeachingAdaptationTests(unittest.TestCase):
    def test_correct_answer_prompts_transfer_without_overpraise(self):
        result = build_assessment_teaching_adaptation(
            is_correct=True, explanation="The relationship follows from the definition."
        )
        self.assertEqual(result["mode"], "extend")
        self.assertEqual(result["reason"], "verified_correct_answer")
        self.assertIn("নিজের ভাষায়", result["teacher_move"])
        self.assertEqual(result["explanation"], "The relationship follows from the definition.")

    def test_incorrect_answer_returns_gentle_rebuild_move(self):
        result = build_assessment_teaching_adaptation(
            is_correct=False, explanation="Check the sign before substituting."
        )
        self.assertEqual(result["mode"], "rebuild")
        self.assertEqual(result["reason"], "verified_incorrect_answer")
        self.assertIn("একটু থামি", result["teacher_move"])
        self.assertEqual(result["explanation"], "Check the sign before substituting.")

    def test_does_not_claim_to_identify_a_misconception(self):
        result = build_assessment_teaching_adaptation(is_correct=False, explanation="")
        self.assertNotIn("misconception", result["reason"])
        self.assertEqual(result["explanation"], "")

    def test_bounds_untrusted_explanation_length(self):
        result = build_assessment_teaching_adaptation(
            is_correct=True, explanation="x" * 5000
        )
        self.assertEqual(len(result["explanation"]), 1600)

    def test_rejects_unverified_correctness_value(self):
        with self.assertRaises(ValueError):
            build_assessment_teaching_adaptation(is_correct="true", explanation="")


if __name__ == "__main__":
    unittest.main()

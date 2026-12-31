import unittest

from src.engines.lesson_output_quality import (
    audit_biology_sequence, audit_computer_science_source, detect_repetition,
    evaluate_lesson_quality, verify_math_equation, verify_physics_kinematics,
)


class LessonOutputQualityTests(unittest.TestCase):
    def test_repeated_sentence_is_flagged_without_rewriting(self):
        text = "একই নিয়ম দুই পাশে প্রয়োগ করো। একই নিয়ম দুই পাশে প্রয়োগ করো।"
        result = detect_repetition(text, min_words=4)
        self.assertEqual(result["status"], "flags_found")
        self.assertEqual(result["repeated_sentences"][0]["occurrences"], 2)

    def test_mathematics_solver_returns_substitution_checked_solution(self):
        result = verify_math_equation("2*x + 4 = 10")
        self.assertEqual(result["status"], "independently_checked")
        self.assertIn("3", [item["exact"] for item in result["verified_solutions"]])

    def test_physics_recomputes_outputs_and_detects_wrong_claim(self):
        values = {"initial_velocity_m_s": 2, "acceleration_m_s2": 3, "time_s": 4,
                  "final_velocity_m_s": 14, "displacement_m": 32}
        self.assertEqual(verify_physics_kinematics(values)["status"], "independently_checked")
        values["final_velocity_m_s"] = 15
        self.assertEqual(verify_physics_kinematics(values)["status"], "mismatch")

    def test_biology_sequence_arithmetic_is_recomputed(self):
        result = audit_biology_sequence("ACGTN")
        self.assertEqual(result["status"], "independently_checked")
        self.assertEqual(result["base_counts"], {"A": 1, "C": 1, "G": 1, "T": 1, "N": 1})
        self.assertEqual(result["reverse_complement"], "NACGT")

    def test_computer_science_syntax_is_not_semantic_proof(self):
        result = audit_computer_science_source("def add(a, b):\n    return a + b\n")
        self.assertEqual(result["status"], "syntax_checked_not_semantically_verified")
        self.assertEqual(audit_computer_science_source("def broken(:")["status"], "mismatch")

    def test_report_does_not_mutate_original_lesson(self):
        lesson = {"steps": [{"say": "Repeat this sentence.", "draw": {"content": "Board"},
                             "sequence": [{"pronounce": "Repeat this sentence.", "explain": "Why this works."}]}]}
        before = repr(lesson)
        report = evaluate_lesson_quality(lesson, "mathematics")
        self.assertFalse(report["original_lesson_mutated"])
        self.assertEqual(repr(lesson), before)


if __name__ == "__main__":
    unittest.main()

"""Regression tests preventing fallback/status payloads from becoming lessons."""
import unittest

from src.engines.lesson_quality_gate import is_usable_generated_lesson
from src.ai_engine import AIEngine


def valid_lesson():
    return {
        "_model": "provider-model",
        "title": "A generated lesson",
        "steps": [
            {"say": "First explanation.", "draw": {"type": "text", "content": "First"}},
            {"say": "Second explanation.", "draw": {"type": "text", "content": "Second"}},
            {"say": "Third explanation.", "draw": {"type": "text", "content": "Third"}},
        ],
    }


class LessonQualityGateTests(unittest.TestCase):
    def test_accepts_a_real_structurally_valid_lesson(self):
        self.assertTrue(is_usable_generated_lesson(valid_lesson()))

    def test_rejects_explicit_ai_fallback_even_with_three_steps(self):
        lesson = valid_lesson()
        lesson["_model"] = "fallback"
        lesson["_reason"] = "generation_failed"
        self.assertFalse(is_usable_generated_lesson(lesson))

    def test_rejects_any_failure_reason_even_without_fallback_model_label(self):
        lesson = valid_lesson()
        lesson["_reason"] = "provider_unavailable"
        self.assertFalse(is_usable_generated_lesson(lesson))

    def test_rejects_non_list_or_too_few_steps(self):
        self.assertFalse(is_usable_generated_lesson({"steps": "abc"}))
        lesson = valid_lesson()
        lesson["steps"] = lesson["steps"][:2]
        self.assertFalse(is_usable_generated_lesson(lesson))

    def test_rejects_malformed_step_and_board_payload(self):
        lesson = valid_lesson()
        lesson["steps"][1]["say"] = {"text": "not spoken text"}
        self.assertFalse(is_usable_generated_lesson(lesson))
        lesson = valid_lesson()
        lesson["steps"][1]["draw"] = "not a board object"
        self.assertFalse(is_usable_generated_lesson(lesson))

    def test_rejects_invalid_graph_expression_and_unsupported_board_type(self):
        lesson = valid_lesson()
        lesson["steps"][0]["draw"] = {"type": "graph", "content": "", "expression": ""}
        self.assertFalse(is_usable_generated_lesson(lesson))
        lesson = valid_lesson()
        lesson["steps"][0]["draw"] = {"type": "html", "content": "script"}
        self.assertFalse(is_usable_generated_lesson(lesson))

    def test_ai_engine_returns_empty_failure_payload_without_provider(self):
        engine = AIEngine.__new__(AIEngine)
        engine.client = None
        result = engine.generate_lesson("mathematics", "Explain a real question", reference="")
        self.assertEqual(result["_model"], "fallback")
        self.assertEqual(result["_reason"], "generation_failed")
        self.assertEqual(result["steps"], [])
        self.assertFalse(is_usable_generated_lesson(result))

    def test_rejects_unhashable_board_type(self):
        lesson = valid_lesson()
        lesson["steps"][0]["draw"]["type"] = {"unexpected": "object"}
        self.assertFalse(is_usable_generated_lesson(lesson))


if __name__ == "__main__":
    unittest.main()

"""Regression tests for fail-closed lesson and board-content validation."""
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

    def test_rejects_empty_or_missing_board_content(self):
        for content in ("", "   ", "\n\t", None):
            with self.subTest(content=content):
                lesson = valid_lesson()
                lesson["steps"][1]["draw"]["content"] = content
                self.assertFalse(is_usable_generated_lesson(lesson))
        lesson = valid_lesson()
        del lesson["steps"][1]["draw"]["content"]
        self.assertFalse(is_usable_generated_lesson(lesson))

    def test_rejects_board_content_outside_four_short_lines(self):
        lesson = valid_lesson()
        lesson["steps"][0]["draw"]["content"] = "one\ntwo\nthree\nfour\nfive"
        self.assertFalse(is_usable_generated_lesson(lesson))
        lesson = valid_lesson()
        lesson["steps"][0]["draw"]["content"] = "x" * 241
        self.assertFalse(is_usable_generated_lesson(lesson))

    def test_accepts_a_graph_only_with_expression_and_caption(self):
        lesson = valid_lesson()
        lesson["steps"][0]["draw"] = {
            "type": "graph", "expression": "x**2", "content": "পরাবৃত্তের গ্রাফ"
        }
        self.assertTrue(is_usable_generated_lesson(lesson))
        lesson["steps"][0]["draw"]["content"] = ""
        self.assertFalse(is_usable_generated_lesson(lesson))

    def test_rejects_invalid_graph_expression_and_unsupported_board_type(self):
        lesson = valid_lesson()
        lesson["steps"][0]["draw"] = {"type": "graph", "content": "caption", "expression": ""}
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

    def test_ai_normalization_rejects_steps_without_meaningful_board_content(self):
        lesson = {
            "title": "Board contract",
            "steps": [
                {"say": "Explain first.", "draw": {"type": "text", "content": "First"}},
                {"say": "Explain second.", "draw": {"type": "text", "content": "   "}},
                {"say": "Explain third.", "draw": {"type": "text", "content": "Third"}},
            ],
        }
        self.assertIsNone(AIEngine._normalize(lesson))

    def test_ai_normalization_rejects_board_content_over_four_lines(self):
        lesson = {
            "title": "Board contract",
            "steps": [
                {"say": "Explain this.", "draw": {
                    "type": "text", "content": "one\ntwo\nthree\nfour\nfive"
                }}
                for _ in range(3)
            ],
        }
        self.assertIsNone(AIEngine._normalize(lesson))


    def test_ai_normalization_rejects_a_malformed_step_instead_of_silently_dropping_it(self):
        lesson = {
            "title": "Narration and board alignment",
            "steps": [
                {"say": "Explain first.", "draw": {"type": "text", "content": "First"}},
                {"say": "This spoken step has no board.", "draw": {"type": "text", "content": "   "}},
                {"say": "Explain third.", "draw": {"type": "text", "content": "Third"}},
                {"say": "Explain fourth.", "draw": {"type": "text", "content": "Fourth"}},
            ],
        }
        self.assertIsNone(AIEngine._normalize(lesson))


if __name__ == "__main__":
    unittest.main()

import unittest
from unittest.mock import patch

from src.ai_engine import AIEngine


class LessonGenerationFailureTests(unittest.TestCase):
    def test_empty_question_returns_failure_without_a_synthetic_lesson(self):
        result = AIEngine().generate_lesson("mathematics", "   ")
        self.assertIs(result.get("ok"), False)
        self.assertEqual(result.get("reason"), "missing_question")
        self.assertNotIn("steps", result)

    def test_provider_unavailable_returns_failure_without_placeholder_steps(self):
        engine = AIEngine()
        engine.client = None
        with patch("src.ai_engine.load_reference", return_value=None):
            result = engine.generate_lesson("mathematics", "Explain a derivative")
        self.assertIs(result.get("ok"), False)
        self.assertEqual(result.get("reason"), "generation_failed")
        self.assertNotIn("steps", result)
        self.assertNotEqual(result.get("_model"), "fallback")


if __name__ == "__main__":
    unittest.main()

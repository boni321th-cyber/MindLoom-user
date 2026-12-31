"""Regression tests for compact lesson JSON and privacy-safe validation diagnostics."""
import json
import unittest
from types import SimpleNamespace

from src.ai_engine import AIEngine


def canonical_lesson():
    return {
        "title": "Stepwise lesson",
        "steps": [
            {
                "say": f"Step {index}: we do this because it establishes the next relationship.",
                "draw": {"type": "text", "content": f"x = {index}"},
                "sequence": [
                    {"write": "x", "pronounce": "এক্স", "explain": "This is the unknown value."},
                    {"write": "=", "pronounce": "সমান", "explain": "Both sides have equal value."},
                    {"write": str(index), "pronounce": "এক", "explain": "This is the stated value."},
                ],
            }
            for index in range(1, 9)
        ],
    }


class LessonOutputDiagnosticsTests(unittest.TestCase):
    def test_compact_json_aliases_normalize_to_unchanged_canonical_lesson(self):
        lesson = canonical_lesson()
        compact_steps = []
        for step in lesson["steps"]:
            compact_units = []
            for unit in step["sequence"]:
                compact_units.append({
                    "w": unit["write"],
                    "p": unit["pronounce"],
                    "e": unit["explain"],
                })
            compact_steps.append({
                "s": step["say"],
                "d": {"t": step["draw"]["type"], "c": step["draw"]["content"]},
                "q": compact_units,
            })

        compact_payload = {"title": lesson["title"], "steps": compact_steps}
        normalized = AIEngine._normalize(compact_payload, level="beginner")
        self.assertIsNotNone(normalized)
        self.assertEqual(normalized["steps"], lesson["steps"])

        verbose_size = len(json.dumps(lesson, ensure_ascii=False, separators=(",", ":")))
        compact_size = len(json.dumps(compact_payload, ensure_ascii=False, separators=(",", ":")))
        self.assertLess(compact_size, verbose_size)

    def test_rejected_lesson_records_bounded_shape_diagnostics_without_raw_text(self):
        invalid = {
            "PRIVATE SENTENCE SHOULD NOT LEAK": "secret payload",
            "title": "A lesson title",
            "steps": [{
                "s": "A private or long spoken sentence is not retained.",
                "d": {"t": "text", "c": "alpha beta"},
                "q": [{"w": "alpha", "p": "alpha", "e": "one fragment"}],
            }],
        }

        class InvalidCompletions:
            def __init__(self):
                self.responses = [json.dumps(invalid), json.dumps(invalid)]

            def create(self, **kwargs):
                return SimpleNamespace(
                    choices=[SimpleNamespace(
                        finish_reason="stop",
                        message=SimpleNamespace(content=self.responses.pop(0)),
                    )]
                )

        engine = AIEngine.__new__(AIEngine)
        engine.client = SimpleNamespace(chat=SimpleNamespace(completions=InvalidCompletions()))
        engine.models = ["test-model"]
        result = engine.generate_lesson(
            "biology", "cell transport", voice_lang="English", level="beginner",
            reference="", include_diagnostics=True, model_token_budgets={"test-model": 700},
        )

        attempt = result["generation_attempts"][0]
        shape = attempt["validation_shape"]
        self.assertEqual(attempt["reason"], "invalid_lesson_or_sequence_contract")
        self.assertEqual(shape["step_count"], 1)
        self.assertEqual(shape["expected_step_count"], 8)
        self.assertFalse(shape["steps"][0]["board_reconstruction_matches"])
        self.assertEqual(shape["steps"][0]["units"][0]["write_token_count"], 1)
        self.assertNotIn("A private or long spoken sentence", repr(shape))
        self.assertNotIn("PRIVATE SENTENCE SHOULD NOT LEAK", repr(shape))
        self.assertNotIn("secret payload", repr(shape))


if __name__ == "__main__":
    unittest.main()

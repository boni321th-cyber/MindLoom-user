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
                "kind": "example",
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
            compact_step = {
                "s": step["say"],
                "d": {"t": step["draw"]["type"], "c": step["draw"]["content"]},
                "q": compact_units,
            }
            if "kind" in step:
                compact_step["kind"] = step["kind"]
            if "source" in step:
                compact_step["source"] = step["source"]
            compact_steps.append(compact_step)

        compact_payload = {"title": lesson["title"], "steps": compact_steps}
        normalized = AIEngine._normalize(compact_payload, level="beginner")
        self.assertIsNotNone(normalized)
        self.assertEqual(normalized["steps"], lesson["steps"])

        verbose_size = len(json.dumps(lesson, ensure_ascii=False, separators=(",", ":")))
        compact_size = len(json.dumps(compact_payload, ensure_ascii=False, separators=(",", ":")))
        self.assertLess(compact_size, verbose_size)

    def test_targeted_step_repair_repairs_only_invalid_steps_and_preserves_valid_lesson(self):
        original = canonical_lesson()
        invalid = json.loads(json.dumps(original, ensure_ascii=False))
        invalid["steps"][6]["sequence"][-1]["write"] = "8"
        invalid["steps"][7]["draw"]["content"] = "x = 8 in cell"
        invalid["steps"][7]["sequence"] = [{
            "write": "x = 8 in cell",
            "pronounce": "এক্স সমান আট ইন সেল",
            "explain": "This is too much for one writing unit.",
        }]

        repair = {
            "repairs": [
                {
                    "i": 7,
                    "step": {
                        "s": original["steps"][6]["say"],
                        "d": {"t": "text", "c": "x = 7"},
                        "q": [
                            {"w": "x", "p": "এক্স", "e": "This is the unknown value."},
                            {"w": "=", "p": "সমান", "e": "Both sides have equal value."},
                            {"w": "7", "p": "সাত", "e": "This is the stated value."},
                        ],
                    },
                },
                {
                    "i": 8,
                    "step": {
                        "s": original["steps"][7]["say"],
                        "d": {"t": "text", "c": "x = 8 in cell"},
                        "q": [
                            {
                                "w": "x =", "p": "এক্স সমান", "e": "Name the variable and relation.",
                                "r": [{"w": "x", "s": "এক্স"}, {"w": "=", "s": "সমান"}],
                            },
                            {
                                "w": "8 in cell", "p": "আট ইন সেল", "e": "Finish the short board phrase.",
                                "r": [{"w": "8", "s": "আট"}, {"w": "in", "s": "ইন"}, {"w": "cell", "s": "সেল"}],
                            },
                        ],
                    },
                },
            ]
        }

        class RepairCompletions:
            def __init__(self):
                self.responses = [json.dumps(invalid, ensure_ascii=False), json.dumps(repair, ensure_ascii=False)]
                self.calls = []

            def create(self, **kwargs):
                self.calls.append(kwargs)
                return SimpleNamespace(
                    choices=[SimpleNamespace(
                        finish_reason="stop",
                        message=SimpleNamespace(content=self.responses.pop(0)),
                    )]
                )

        engine = AIEngine.__new__(AIEngine)
        completions = RepairCompletions()
        engine.client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
        engine.models = ["test-model"]
        result = engine.generate_lesson(
            "mathematics", "linear equations", voice_lang="English", level="beginner",
            reference="", include_diagnostics=True, model_token_budgets={"test-model": 700},
        )

        self.assertEqual(len(completions.calls), 2)
        self.assertIn("steps", result)
        self.assertEqual(len(result["steps"]), 8)
        self.assertEqual(result["steps"][6]["draw"]["content"], "x = 7")
        self.assertEqual(result["steps"][7]["draw"]["content"], "x = 8 in cell")
        self.assertEqual(len(result["steps"][7]["sequence"]), 2)
        attempt = result["_generation_attempts"][0]
        self.assertEqual(attempt["status"], "repaired")
        self.assertEqual(attempt["repair_mode"], "targeted_step_repair")
        self.assertEqual(attempt["repair_target_steps"], [7, 8])
        repair_prompt = completions.calls[1]["messages"][1]["content"]
        self.assertIn("Repair only invalid lesson steps", repair_prompt)
        self.assertIn('"i":7', repair_prompt)
        self.assertIn('"i":8', repair_prompt)
        self.assertNotIn('"c":"x = 1"', repair_prompt)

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
            "mathematics", "linear equations", voice_lang="English", level="beginner",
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

import json
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from src.ai_engine import AIEngine


def response(content, finish_reason="stop"):
    return SimpleNamespace(choices=[SimpleNamespace(
        finish_reason=finish_reason,
        message=SimpleNamespace(content=content),
    )])


def valid_model_lesson():
    pairs = [
        ("x", "এক্স"), ("=", "সমান"), ("2", "দুই"),
        ("Check", "যাচাই"), ("the", "দি"), ("value", "মান"),
        ("again", "আবার"), ("Practice?", "অনুশীলন"),
    ]
    steps = []
    for index, (write, pronounce) in enumerate(pairs):
        steps.append({
            "say": "We identify the unknown and explain the next small step.",
            "draw": {"type": "math", "content": write},
            "sequence": [{
                "write": write,
                "pronounce": pronounce,
                "explain": "এই অংশটি সমাধানের একটি ছোট ধাপ।",
            }],
        })
    return {"title": "Solve the equation", "steps": steps}


class LessonGenerationDiagnosticsTests(unittest.TestCase):
    def test_benchmark_diagnostics_capture_rejected_primary_then_accepted_fallback(self):
        engine = AIEngine()
        engine.client = MagicMock()
        engine.models = ["qwen/qwen3.8-27b", "fallback-model"]
        engine.client.chat.completions.create.side_effect = [
            response("not json"),
            response("still not json"),
            response(json.dumps(valid_model_lesson(), ensure_ascii=False)),
        ]
        with patch.object(engine, "_build_prompt", return_value=("system", "prompt")), \
             patch("src.ai_engine.load_reference", return_value=None):
            lesson = engine.generate_lesson(
                "mathematics", "Solve x = 2", include_diagnostics=True
            )

        self.assertEqual(lesson["_model"], "fallback-model")
        self.assertEqual(
            engine.client.chat.completions.create.call_args_list[0].kwargs["reasoning_format"],
            "hidden",
        )
        self.assertEqual(
            lesson["_generation_attempts"],
            [
                {"model": "qwen/qwen3.8-27b", "status": "rejected", "reason": "invalid_json",
                 "repair_mode": "full_regeneration"},
                {"model": "fallback-model", "status": "accepted", "reason": "lesson_contract_valid"},
            ],
        )

    def test_generation_diagnostics_are_opt_in(self):
        engine = AIEngine()
        engine.client = None
        with patch("src.ai_engine.load_reference", return_value=None):
            lesson = engine.generate_lesson("mathematics", "Solve x = 2")
        self.assertNotIn("generation_attempts", lesson)


if __name__ == "__main__":
    unittest.main()

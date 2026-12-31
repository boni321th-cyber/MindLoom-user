import json
import unittest
from types import SimpleNamespace

from src.ai_engine import AIEngine


def _valid_lesson():
    return {
        "title": "ধাপে ধাপে সমাধান",
        "steps": [
            {
                "say": f"ধাপ {index}: আগের ফল থেকে এই কাজটি করছি, কারণ এতে পরের সম্পর্কটি পরিষ্কার হবে।",
                "draw": {"type": "text", "content": f"x = {index}"},
                "sequence": [
                    {"write": "x", "pronounce": "এক্স", "explain": "এটি অজানা মান।"},
                    {"write": "=", "pronounce": "সমান", "explain": "দুই পাশের মান সমান।"},
                    {"write": str(index), "pronounce": ["এক", "দুই", "তিন", "চার", "পাঁচ", "ছয়", "সাত", "আট"][index - 1],
                     "explain": "এটাই নির্দিষ্ট মান।"},
                ],
            }
            for index in (1, 2, 3, 4, 5, 6, 7, 8)
        ],
    }


class _Completions:
    def __init__(self):
        self.calls = []
        self.responses = [
            '{"title":"অসম্পূর্ণ","steps":[]}',
            json.dumps(_valid_lesson(), ensure_ascii=False),
        ]

    def create(self, **kwargs):
        self.calls.append(kwargs)
        content = self.responses.pop(0)
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    finish_reason="stop",
                    message=SimpleNamespace(content=content),
                )
            ]
        )


class _Client:
    def __init__(self):
        self.completions = _Completions()
        self.chat = SimpleNamespace(completions=self.completions)


def test_lesson_generation_retries_once_when_schema_validation_fails():
    engine = AIEngine.__new__(AIEngine)
    engine.client = _Client()
    engine.models = ["test-model"]

    provider_request_marks = []
    result = engine.generate_lesson(
        "math",
        "x = 1",
        voice_lang="Bengali",
        level="beginner",
        reference="",
        include_diagnostics=True,
        before_provider_request=lambda: provider_request_marks.append("request"),
    )

    assert result["title"] == "ধাপে ধাপে সমাধান"
    assert len(result["steps"]) == 8
    assert len(engine.client.completions.calls) == 2
    assert len(provider_request_marks) == 2
    assert "CORRECTION REQUIRED" in engine.client.completions.calls[1]["messages"][1]["content"]
    assert any(item["status"] == "repaired" for item in result["_generation_attempts"])


class LessonGenerationDiagnosticsTests(unittest.TestCase):
    def test_rejected_lesson_records_bounded_shape_diagnostics_without_raw_text(self):
        invalid = {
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

        attempt = result["_generation_attempts"][0]
        shape = attempt["validation_shape"]
        self.assertEqual(attempt["reason"], "invalid_lesson_or_sequence_contract")
        self.assertEqual(shape["step_count"], 1)
        self.assertEqual(shape["expected_step_count"], 8)
        self.assertFalse(shape["steps"][0]["board_reconstruction_matches"])
        self.assertEqual(shape["steps"][0]["units"][0]["write_token_count"], 1)
        self.assertNotIn("A private or long spoken sentence", repr(shape))

    def test_compact_json_aliases_normalize_to_the_unchanged_canonical_lesson(self):
        lesson = _valid_lesson()
        compact_steps = []
        for step in lesson["steps"]:
            compact_units = []
            for unit in step["sequence"]:
                compact = {"w": unit["write"], "p": unit["pronounce"], "e": unit["explain"]}
                if "reveal" in unit:
                    compact["r"] = [{"w": item["write"], "s": item["spoken"]} for item in unit["reveal"]]
                compact_units.append(compact)
            compact_steps.append({
                "s": step["say"],
                "d": {"t": step["draw"]["type"], "c": step["draw"]["content"]},
                "q": compact_units,
            })
        normalized = AIEngine._normalize({"title": lesson["title"], "steps": compact_steps}, level="beginner")
        self.assertIsNotNone(normalized)
        self.assertEqual(normalized["steps"], lesson["steps"])


def test_truncated_output_does_not_repeat_the_large_prompt_or_raise_its_budget():
    class TruncatedCompletions:
        def __init__(self):
            self.calls = []

        def create(self, **kwargs):
            self.calls.append(kwargs)
            return SimpleNamespace(
                choices=[SimpleNamespace(
                    finish_reason="length",
                    message=SimpleNamespace(content='{"title":"cut off"'),
                )]
            )

    engine = AIEngine.__new__(AIEngine)
    engine.client = SimpleNamespace(chat=SimpleNamespace(completions=TruncatedCompletions()))
    engine.models = ["test-model"]

    result = engine.generate_lesson(
        "math", "x = 1", voice_lang="Bengali", level="beginner",
        reference="", include_diagnostics=True,
        model_token_budgets={"test-model": 700},
    )

    assert result["ok"] is False
    assert result["generation_attempts"][0]["reason"] == "output_truncated"
    assert "অসম্পূর্ণ" in result["error"]
    assert len(engine.client.chat.completions.calls) == 1
    assert engine.client.chat.completions.calls[0]["max_completi.pop()
        assert AIEngine._normalize(lesson, level=level) is None


def test_lesson_normalizer_accepts_compact_json_aliases_without_changing_board_sequence():
    lesson = _valid_lesson()
    compact_steps = []
    for step in lesson["steps"]:
        compact_units = []
        for unit in step["sequence"]:
            compact = {"w": unit["write"], "p": unit["pronounce"], "e": unit["explain"]}
            if "reveal" in unit:
                compact["r"] = [{"w": item["write"], "s": item["spoken"]} for item in unit["reveal"]]
            compact_units.append(compact)
        compact_steps.append({
            "s": step["say"],
            "d": {"t": step["draw"]["type"], "c": step["draw"]["content"]},
            "q": compact_units,
        })
    normalized = AIEngine._normalize({"title": lesson["title"], "steps": compact_steps}, level="beginner")
    assert normalized is not None
    assert normalized["steps"] == lesson["steps"]


def test_lesson_normalizer_rejects_raw_equations_in_spoken_fields():
    lesson = _valid_lesson()
    lesson["steps"][0]["say"] = "এখন আমরা x + 2 = 5 সমীকরণটি সমাধান করব।"
    assert AIEngine._normalize(lesson) is None

    lesson = _valid_lesson()
    lesson["steps"][0]["sequence"][0]["pronounce"] = "x + 2 = 5"
    assert AIEngine._normalize(lesson) is None


def test_lesson_normalizer_accepts_verbalized_math_in_spoken_fields():
    lesson = _valid_lesson()
    lesson["steps"][0]["say"] = "এবার অজানা রাশিটির সঙ্গে দুই যোগ করার ফল পাঁচের সমান।"
    lesson["steps"][0]["sequence"][0]["pronounce"] = "এক্সের সঙ্গে এক যোগ করলে দুই হয়"
    lesson["steps"][0]["sequence"][0]["reveal"] = [
        {"write": "x", "spoken": "এক্সের সঙ্গে এক যোগ করলে দুই হয়"}
    ]
    normalized = AIEngine._normalize(lesson)
    assert normalized is not None
    assert len(normalized["steps"]) == 8


def test_lesson_normalizer_rejects_latin_variables_inside_bengali_speech():
    lesson = _valid_lesson()
    lesson["steps"][0]["say"] = "ধরো তোমার কাছে xটি আপেল আছে।"
    assert AIEngine._normalize(lesson) is None



def test_lesson_normalizer_keeps_reveal_map_optional_but_validates_maps_when_present():
    lesson = _valid_lesson()
    normalized = AIEngine._normalize(lesson)
    assert normalized is not None
    assert "reveal" not in normalized["steps"][0]["sequence"][0]

    lesson = _valid_lesson()
    lesson["steps"][0]["sequence"][0]["reveal"] = [
        {"write": "x", "spoken": "এক্স"},
    ]
    normalized = AIEngine._normalize(lesson)
    assert normalized is not None
    assert normalized["steps"][0]["sequence"][0]["reveal"] == lesson["steps"][0]["sequence"][0]["reveal"]

    lesson["steps"][0]["sequence"][0]["reveal"][0]["spoken"] = "ওয়াই"
    assert AIEngine._normalize(lesson) is None

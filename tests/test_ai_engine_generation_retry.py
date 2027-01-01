import json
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
                    {
                        "write": f"x = {index}",
                        "pronounce": f"এক্স সমান {index}",
                        "explain": "এই মানটি আগের ধাপের ফলকে পরের ধাপে নিয়ে যায়।",
                    }
                ],
            }
            for index in (1, 2, 3)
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

    result = engine.generate_lesson(
        "math",
        "x = 1",
        voice_lang="Bengali",
        level="beginner",
        reference="",
        include_diagnostics=True,
    )

    assert result["title"] == "ধাপে ধাপে সমাধান"
    assert len(result["steps"]) == 3
    assert len(engine.client.completions.calls) == 2
    assert "CORRECTION REQUIRED" in engine.client.completions.calls[1]["messages"][1]["content"]
    assert any(item["status"] == "repaired" for item in result["_generation_attempts"])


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
    assert engine.client.chat.completions.calls[0]["max_completion_tokens"] <= 700



def test_each_model_gets_one_compact_retry_after_truncation():
    class MultiModelCompletions:
        def __init__(self):
            self.calls = []
            self.responses = [
                ("length", '{"title":"cut off"'),
                ("length", '{"title":"still cut off"'),
                ("length", '{"title":"cut off"'),
                ("stop", json.dumps(_valid_lesson(), ensure_ascii=False)),
            ]

        def create(self, **kwargs):
            self.calls.append(kwargs)
            finish_reason, content = self.responses.pop(0)
            return SimpleNamespace(
                choices=[SimpleNamespace(
                    finish_reason=finish_reason,
                    message=SimpleNamespace(content=content),
                )]
            )

    completions = MultiModelCompletions()
    engine = AIEngine.__new__(AIEngine)
    engine.client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    engine.models = ["first-model", "second-model"]

    result = engine.generate_lesson(
        "math", "x = 1", voice_lang="Bengali", level="beginner",
        reference="", include_diagnostics=True,
    )

    assert result["ok"] is True
    assert result["title"] == "ধাপে ধাপে সমাধান"
    assert len(completions.calls) == 4
    assert "COMPACT COMPLETION RETRY" in completions.calls[1]["messages"][1]["content"]
    assert "COMPACT COMPLETION RETRY" in completions.calls[3]["messages"][1]["content"]

def test_compact_retry_reduces_prompt_and_preserves_source_and_engine_context():
    engine = AIEngine.__new__(AIEngine)
    _system, prompt = engine._build_prompt(
        "math", "quadratic equations", "Bengali", "beginner",
        reference="A quadratic equation has degree two.",
        engine_context='{"capability":"linear_equation","result":{"verified":true}}',
    )
    compact = engine._compact_retry_prompt(prompt)

    assert len(compact) < len(prompt)
    assert "quadratic equations" in compact
    assert "A quadratic equation has degree two." in compact
    assert '"verified":true' in compact
    assert '"title": "Lesson title"' in compact
    assert "exactly 3 steps" in compact
    assert "at most 450 output words" in compact
    assert "say must be one natural sentence of 5–9 words" in compact


def test_bengali_lesson_prompt_requires_teacher_style_reasoning_not_symbol_reading():
    engine = AIEngine.__new__(AIEngine)
    system, prompt = engine._build_prompt("math", "x^2", "Bengali", "beginner")
    assert "natural, expressive teacher speech" in system
    assert "raw formulas" in system
    assert "caret powers" in system
    assert "1-2 complete, natural teacher sentences" in prompt
    assert "Connect to the previous step" in prompt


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
    normalized = AIEngine._normalize(lesson)
    assert normalized is not None
    assert len(normalized["steps"]) == 3


def test_lesson_normalizer_rejects_latin_variables_inside_bengali_speech():
    lesson = _valid_lesson()
    lesson["steps"][0]["say"] = "ধরো তোমার কাছে xটি আপেল আছে।"
    assert AIEngine._normalize(lesson) is None

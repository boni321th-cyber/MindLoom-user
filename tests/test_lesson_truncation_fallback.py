from types import SimpleNamespace

from src.ai_engine import AIEngine
from src.ai_provider_policy import model_request_options


MODELS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
]


def _response(finish_reason, body=""):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason=finish_reason,
                message=SimpleNamespace(content=body),
            )
        ]
    )


def _valid_compact_lesson():
    return {
        "title": "A short lesson",
        "steps": [
            {
                "say": "First, let us understand the main idea.",
                "draw": {"type": "text", "content": "Main idea"},
                "sequence": [
                    {
                        "write": "Main idea",
                        "pronounce": "Main idea",
                        "explain": "This introduces the topic.",
                    }
                ],
            },
            {
                "say": "Now apply the idea with one method.",
                "draw": {"type": "text", "content": "One method"},
                "sequence": [
                    {
                        "write": "One method",
                        "pronounce": "One method",
                        "explain": "This shows how it works.",
                    }
                ],
            },
            {
                "say": "Finally, review and try this question.",
                "draw": {"type": "text", "content": "Practice: explain the idea"},
                "sequence": [
                    {
                        "write": "Practice: explain the idea",
                        "pronounce": "Practice question",
                        "explain": "Try it without looking back.",
                    }
                ],
            },
        ],
    }


class _FakeCompletions:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self.responses.pop(0)


def _engine_with_fake(responses):
    engine = AIEngine.__new__(AIEngine)
    engine.client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=_FakeCompletions(responses)
        )
    )
    engine.models = list(MODELS)
    engine._build_prompt = lambda *args, **kwargs: ("compact system", "original prompt")
    return engine


def test_all_models_truncating_get_one_global_compact_retry():
    engine = _engine_with_fake(
        [
            _response("length"),
            _response("length"),
            _response("length"),
            _response("length"),
        ]
    )

    result = engine.generate_lesson(
        subject="science",
        topic="simple machines",
        voice_lang="English",
        reference="",
        include_diagnostics=True,
        model_token_budgets={model: 500 for model in MODELS},
    )

    assert result["ok"] is False
    assert result["reason"] == "generation_failed"
    assert result["error"] == "The generated lesson was cut off. Please try again."
    assert len(engine.client.chat.completions.calls) == 4
    assert [call["model"] for call in engine.client.chat.completions.calls] == [
        MODELS[0], MODELS[0], MODELS[1], MODELS[2]
    ]
    compact_prompt = engine.client.chat.completions.calls[1]["messages"][1]["content"]
    assert "exactly 3 complete steps" in compact_prompt
    assert "exact sequence-to-board matching" in compact_prompt


def test_compact_retry_can_return_a_valid_three_step_lesson():
    import json

    engine = _engine_with_fake(
        [
            _response("length"),
            _response("stop", json.dumps(_valid_compact_lesson())),
        ]
    )

    result = engine.generate_lesson(
        subject="science",
        topic="simple machines",
        voice_lang="English",
        reference="",
        include_diagnostics=True,
        model_token_budgets={model: 500 for model in MODELS},
    )

    assert "steps" in result
    assert len(result["steps"]) == 3
    assert result["_model"] == MODELS[0]
    assert len(engine.client.chat.completions.calls) == 2
    assert "exactly 3 complete steps" in engine.client.chat.completions.calls[1]["messages"][1]["content"]


def test_qwen_uses_low_reasoning_effort_to_reserve_completion_budget():
    assert model_request_options("qwen/qwen3.8-27b") == {
        "reasoning_format": "hidden",
        "reasoning_effort": "low",
    }

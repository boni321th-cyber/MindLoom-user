import json

from src.ai_provider_policy import model_token_budgets


def test_qwen_budget_never_exceeds_observed_1000_otpm(monkeypatch):
    monkeypatch.delenv("MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS", raising=False)
    for level in ("beginner", "intermediate", "advanced"):
        assert model_token_budgets(level)["qwen/qwen3.8-27b"] <= 1000


def test_model_budgets_are_lower_for_more_concise_levels(monkeypatch):
    monkeypatch.delenv("MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS", raising=False)
    beginner = model_token_budgets("beginner")
    intermediate = model_token_budgets("intermediate")
    advanced = model_token_budgets("advanced")
    for model in beginner:
        assert beginner[model] > intermediate[model] > advanced[model]


def test_environment_override_cannot_exceed_model_hard_ceiling(monkeypatch):
    monkeypatch.setenv(
        "MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS",
        json.dumps({
            "qwen/qwen3.8-27b": 2800,
            "openai/gpt-oss-120b": 3800,
            "openai/gpt-oss-20b": 3200,
        }),
    )
    budgets = model_token_budgets("beginner")
    assert budgets == {
        "openai/gpt-oss-120b": 1800,
        "openai/gpt-oss-20b": 1500,
        "qwen/qwen3.8-27b": 1000,
    }


def test_invalid_and_boolean_overrides_are_ignored(monkeypatch):
    monkeypatch.setenv(
        "MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS",
        json.dumps({"qwen/qwen3.8-27b": True, "openai/gpt-oss-120b": 200}),
    )
    budgets = model_token_budgets("beginner")
    assert budgets["qwen/qwen3.8-27b"] == 1000
    assert budgets["openai/gpt-oss-120b"] == 1800

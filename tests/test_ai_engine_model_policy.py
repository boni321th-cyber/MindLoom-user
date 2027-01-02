import json
import unittest
from unittest.mock import patch

from src.ai_engine import AIEngine
from src.ai_provider_policy import classify_provider_error, configured_groq_models, fit_completion_budget, model_request_options, model_token_budgets


class FakeMessage:
    content = "{}"


class FakeChoice:
    finish_reason = "stop"
    message = FakeMessage()


class FakeResponse:
    choices = [FakeChoice()]


class FakeError(Exception):
    status_code = 429

    def __init__(self, message, retry_after="9"):
        super().__init__(message)
        headers = {} if retry_after is None else {"retry-after": str(retry_after)}
        self.response = type("Response", (), {"status_code": 429, "headers": headers})()


class FakeCompletions:
    def __init__(self, failures=None):
        self.failures = failures or {}
        self.responses = []
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        model = kwargs["model"]
        if model in self.failures:
            raise self.failures[model]
        if self.responses:
            return self.responses.pop(0)
        return FakeResponse()


class FakeClient:
    def __init__(self, failures=None):
        self.chat = type("Chat", (), {})()
        self.chat.completions = FakeCompletions(failures)


def configured_engine(models, failures=None):
    engine = AIEngine.__new__(AIEngine)
    engine.client = FakeClient(failures)
    engine.models = models
    engine._build_prompt = lambda *args, **kwargs: ("system", "prompt")
    engine._parse_json = lambda content: {}
    engine._normalize = lambda payload, level=None: {
        "title": "Validated lesson",
        "steps": [{"say": "A", "draw": {"content": "A"}}],
    }
    return engine


class AIEngineModelPolicyTests(unittest.TestCase):
    def test_benchmark_model_order_is_allowlisted_and_deduplicated(self):
        with patch.dict("os.environ", {
            "MINDLOOM_GROQ_MODELS": "qwen/qwen3.8-27b,openai/gpt-oss-120b,qwen/qwen3.8-27b,unknown/model"
        }):
            self.assertEqual(
                configured_groq_models(),
                ["qwen/qwen3.8-27b", "openai/gpt-oss-120b"],
            )

    def test_invalid_model_override_preserves_default_chain(self):
        with patch.dict("os.environ", {"MINDLOOM_GROQ_MODELS": "unknown/model"}):
            self.assertEqual(
                configured_groq_models(),
                ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"],
            )

    def test_per_model_token_budget_is_sent_to_the_matching_model(self):
        engine = configured_engine(["model-a"])
        engine.generate_lesson(
            "mathematics", "runtime input", include_diagnostics=True,
            model_token_budgets={"model-a": 777},
        )
        self.assertEqual(engine.client.chat.completions.calls[0]["max_completion_tokens"], 777)

    def test_blocked_model_is_skipped_without_provider_call(self):
        engine = configured_engine(["model-a", "model-b"])
        result = engine.generate_lesson(
            "mathematics", "runtime input", blocked_models={"model-a"},
            model_token_budgets={"model-b": 888}, include_diagnostics=True,
        )
        self.assertEqual([call["model"] for call in engine.client.chat.completions.calls], ["model-b"])
        self.assertEqual(result["_model"], "model-b")
        self.assertEqual(engine.client.chat.completions.calls[0]["max_completion_tokens"], 888)
        self.assertEqual(result["_generation_attempts"][0]["reason"], "model_quota_blocked")

    def test_output_truncation_stops_costly_fallback_chain(self):
        engine = configured_engine(["model-a", "model-b"])
        engine._parse_json = lambda content: None
        with patch.object(FakeChoice, "finish_reason", "length"):
            result = engine.generate_lesson(
                "mathematics", "long lesson request", include_diagnostics=True,
                model_token_budgets={"model-a": 1800, "model-b": 1800},
            )
        self.assertFalse(result["ok"])
        self.assertEqual([call["model"] for call in engine.client.chat.completions.calls], ["model-a"])
        self.assertEqual(result["generation_attempts"][0]["reason"], "output_truncated")

    def test_qwen_continues_truncated_json_in_separately_paced_sub_limit_requests(self):
        def response(content, finish_reason):
            message = type("Message", (), {"content": content})()
            choice = type("Choice", (), {"message": message, "finish_reason": finish_reason})()
            return type("Response", (), {"choices": [choice]})()

        engine = configured_engine(["qwen/qwen3.8-27b"])
        engine.client.chat.completions.responses = [
            response('{"title":', "length"),
            response('"ok"}', "stop"),
        ]
        parsed = []
        def parse_json(content):
            parsed.append(content)
            try:
                return json.loads(content)
            except ValueError:
                return None
        engine._parse_json = parse_json
        pacing_calls = []
        result = engine.generate_lesson(
            "mathematics", "runtime input", include_diagnostics=True,
            model_token_budgets={"qwen/qwen3.8-27b": 900},
            before_provider_request=lambda model, tokens: pacing_calls.append((model, tokens)),
        )
        self.assertEqual(result["_model"], "qwen/qwen3.8-27b")
        self.assertEqual(parsed[-1], '{"title":"ok"}')
        self.assertEqual(len(engine.client.chat.completions.calls), 2)
        self.assertEqual(
            [call["max_completion_tokens"] for call in engine.client.chat.completions.calls],
            [900, 900],
        )
        self.assertEqual(len(pacing_calls), 2)
        continuation_messages = engine.client.chat.completions.calls[1]["messages"]
        self.assertEqual(continuation_messages[2]["content"], '{"title":')
        self.assertIn("Continue the exact JSON", continuation_messages[3]["content"])
        self.assertEqual(result["_generation_attempts"][-1]["continuation_requests"], 1)

    def test_qwen_restarted_json_continuation_replaces_incomplete_prefix_instead_of_duplicating(self):
        def response(content, finish_reason):
            message = type("Message", (), {"content": content})()
            choice = type("Choice", (), {"message": message, "finish_reason": finish_reason})()
            return type("Response", (), {"choices": [choice]})()

        engine = configured_engine(["qwen/qwen3.8-27b"])
        engine.client.chat.completions.responses = [
            response('{"title":', "length"),
            response('{"title":"complete"}', "stop"),
        ]
        parsed = []
        def parse_json(content):
            parsed.append(content)
            try:
                return json.loads(content)
            except ValueError:
                return None
        engine._parse_json = parse_json
        valid = {"title": "complete", "steps": [
            {"say": "First.", "draw": {"type": "text", "content": "First"}},
            {"say": "Next.", "draw": {"type": "text", "content": "Next"}},
            {"say": "Try it.", "draw": {"type": "text", "content": "Practice"}},
        ]}
        engine._normalize = lambda parsed, level: valid
        result = engine.generate_lesson(
            "mathematics", "runtime input", include_diagnostics=True,
            model_token_budgets={"qwen/qwen3.8-27b": 900},
        )
        self.assertEqual(parsed[-1], '{"title":"complete"}')
        self.assertEqual(result["_generation_attempts"][-1]["continuation_modes"], ["restarted"])

    def test_qwen_accepts_complete_json_when_provider_stops_at_token_limit(self):
        message = type("Message", (), {"content": '{"title":"complete"}'})()
        choice = type("Choice", (), {"message": message, "finish_reason": "length"})()
        response = type("Response", (), {"choices": [choice]})()
        engine = configured_engine(["qwen/qwen3.8-27b"])
        engine.client.chat.completions.responses = [response]
        engine._parse_json = lambda content: {"title": "complete"}
        valid = {"title": "complete", "steps": [
            {"say": "First.", "draw": {"type": "text", "content": "First"}},
            {"say": "Next.", "draw": {"type": "text", "content": "Next"}},
            {"say": "Try it.", "draw": {"type": "text", "content": "Practice"}},
        ]}
        engine._normalize = lambda parsed, level: valid
        result = engine.generate_lesson(
            "mathematics", "runtime input", include_diagnostics=True,
            model_token_budgets={"qwen/qwen3.8-27b": 900},
        )
        self.assertEqual(result["_model"], "qwen/qwen3.8-27b")
        self.assertEqual(len(engine.client.chat.completions.calls), 1)
        self.assertNotIn("continuation_requests", result["_generation_attempts"][-1])

    def test_qwen_repeated_truncation_stops_after_one_no_progress_continuation(self):
        def response(content):
            message = type("Message", (), {"content": content})()
            choice = type("Choice", (), {"message": message, "finish_reason": "length"})()
            return type("Response", (), {"choices": [choice]})()

        engine = configured_engine(["qwen/qwen3.8-27b", "openai/gpt-oss-120b"])
        engine._parse_json = lambda content: None
        engine.client.chat.completions.responses = [
            response('{"steps":['),
            response('{"steps":['),
        ]
        result = engine.generate_lesson(
            "mathematics", "runtime input", include_diagnostics=True,
            model_token_budgets={"qwen/qwen3.8-27b": 900, "openai/gpt-oss-120b": 3000},
        )
        self.assertFalse(result["ok"])
        self.assertEqual([call["model"] for call in engine.client.chat.completions.calls],
                         ["qwen/qwen3.8-27b", "qwen/qwen3.8-27b"])
        # A no-progress truncated response stops this generation instead of
        # immediately retrying another model against the same shared TPM window.
        attempt = result["generation_attempts"][0]
        self.assertEqual(attempt["reason"], "output_truncated")
        self.assertEqual(attempt["continuation_requests"], 1)
        self.assertTrue(attempt["continuation_no_progress"])
        self.assertEqual(attempt["continuation_modes"], ["restarted_no_progress"])
        self.assertEqual(len(attempt["continuation_fragment_hashes"]), 1)
        self.assertEqual(len(attempt["continuation_fragment_hashes"][0]), 16)
        prompt = engine.client.chat.completions.calls[0]["messages"][1]["content"]
        self.assertIn("QWEN LOW-OUTPUT TEACHING MODE", prompt)
        self.assertIn("one short board token per step", prompt)
        self.assertEqual(engine.client.chat.completions.calls[0]["temperature"], 0.0)

    def test_rate_limit_stops_fallback_until_retry_after_is_respected(self):
        engine = configured_engine(
            ["model-a", "model-b"],
            failures={"model-a": FakeError("tokens per minute quota exceeded", retry_after=30)},
        )
        result = engine.generate_lesson(
            "mathematics", "lesson request", include_diagnostics=True,
            model_token_budgets={"model-a": 500, "model-b": 600},
        )
        self.assertFalse(result["ok"])
        self.assertEqual([call["model"] for call in engine.client.chat.completions.calls], ["model-a"])
        self.assertEqual(result["generation_attempts"][0]["reason"], "minute_token_limit")

    def test_provider_org_identifier_is_redacted_from_benchmark_error_metadata(self):
        error = FakeError("TPD tokens per day quota exceeded")
        error.body = {"error": {"message": "TPD tokens per day quota exceeded for org_secret123"}}
        result = classify_provider_error(error)
        self.assertNotIn("org_secret123", result["provider_message"])
        self.assertIn("[REDACTED_ORG]", result["provider_message"])

    def test_daily_quota_is_classified_and_fallback_continues(self):
        engine = configured_engine(
            ["model-a", "model-b"],
            failures={"model-a": FakeError("TPD tokens per day quota exceeded")},
        )
        result = engine.generate_lesson(
            "mathematics", "runtime input", include_diagnostics=True,
            model_token_budgets={"model-a": 500, "model-b": 600},
        )
        attempts = result["_generation_attempts"]
        self.assertEqual(attempts[0]["reason"], "daily_quota_exhausted")
        self.assertEqual(attempts[0]["quota_scope"], "daily")
        self.assertEqual(attempts[0]["retry_after_seconds"], 9)
        self.assertEqual(result["_model"], "model-b")
        self.assertEqual([call["model"] for call in engine.client.chat.completions.calls], ["model-a", "model-b"])

    def test_minute_rate_limit_returns_an_actionable_bengali_message(self):
        engine = configured_engine(
            ["model-a"],
            failures={"model-a": FakeError("tokens per minute quota exceeded")},
        )
        result = engine.generate_lesson(
            "mathematics", "runtime input", voice_lang="Bengali",
            include_diagnostics=True,
        )
        self.assertFalse(result["ok"])
        self.assertIn("৯ সেকেন্ড", result["error"])
        self.assertNotIn("৩০–৬০ সেকেন্ড", result["error"])
        self.assertEqual(result["generation_attempts"][0]["reason"], "minute_token_limit")

    def test_long_retry_after_uses_bengali_minute_digits(self):
        engine = configured_engine(
            ["model-a"],
            failures={"model-a": FakeError("rate limit exceeded", retry_after=90)},
        )
        result = engine.generate_lesson(
            "mathematics", "runtime input", voice_lang="Bengali",
            include_diagnostics=True,
        )
        self.assertIn("প্রায় ২ মিনিট", result["error"])
        self.assertNotIn("2 মিনিট", result["error"])

    def test_rate_limit_without_retry_after_does_not_invent_a_wait_time(self):
        engine = configured_engine(
            ["model-a"],
            failures={"model-a": FakeError("rate limit exceeded", retry_after=None)},
        )
        result = engine.generate_lesson(
            "mathematics", "runtime input", voice_lang="Bengali",
            include_diagnostics=True,
        )
        self.assertFalse(result["ok"])
        self.assertIn("কিছুক্ষণ পরে", result["error"])
        self.assertNotIn("সেকেন্ড", result["error"])
        self.assertEqual(result["generation_attempts"][0]["reason"], "rate_limit")

    def test_rate_limit_retry_after_over_one_hour_uses_non_numeric_guidance(self):
        engine = configured_engine(
            ["model-a"],
            failures={"model-a": FakeError("rate limit exceeded", retry_after=7200)},
        )
        result = engine.generate_lesson(
            "mathematics", "runtime input", voice_lang="Bengali",
            include_diagnostics=True,
        )
        self.assertIn("কিছুক্ষণ পরে", result["error"])
        self.assertNotIn("১২০ মিনিট", result["error"])
    def test_gpt_oss_uses_low_reasoning_effort_to_reserve_completion_tokens_for_the_lesson(self):
        for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b"):
            with self.subTest(model=model):
                self.assertEqual(
                    model_request_options(model),
                    {"include_reasoning": False, "reasoning_effort": "low"},
                )

    def test_qwen_disables_optional_reasoning_tokens_for_structured_lesson_output(self):
        self.assertEqual(
            model_request_options("qwen/qwen3.8-27b"),
            {"reasoning_format": "hidden", "reasoning_effort": "none"},
        )

    def test_default_model_budgets_give_each_fallback_room_for_a_lesson(self):
        budgets = model_token_budgets("beginner")
        self.assertEqual(budgets["openai/gpt-oss-120b"], 3500)
        self.assertEqual(budgets["openai/gpt-oss-20b"], 3000)
        self.assertEqual(budgets["qwen/qwen3.8-27b"], 900)

    def test_qwen_uses_a_lesson_sized_budget_within_its_model_ceiling(self):
        for level in ("beginner", "intermediate", "advanced"):
            with self.subTest(level=level):
                self.assertEqual(model_token_budgets(level)["qwen/qwen3.8-27b"], 900)

    def test_benchmark_budget_overrides_are_bounded_by_model_specific_ceilings(self):
        settings = '{"openai/gpt-oss-120b":3200,"openai/gpt-oss-20b":2800,"qwen/qwen3.8-27b":1200}'
        with patch.dict("os.environ", {"MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS": settings}):
            budgets = model_token_budgets("beginner")
        self.assertEqual(budgets["openai/gpt-oss-120b"], 3200)
        self.assertEqual(budgets["openai/gpt-oss-20b"], 2800)
        self.assertEqual(budgets["qwen/qwen3.8-27b"], 900)

    def test_truncated_lesson_message_does_not_blame_student_question_length(self):
        engine = configured_engine(["model-a"])
        engine._parse_json = lambda content: None
        with patch.object(FakeChoice, "finish_reason", "length"):
            result = engine.generate_lesson(
                "mathematics", "short question", voice_lang="Bengali",
                include_diagnostics=True, model_token_budgets={"model-a": 777},
            )
        self.assertFalse(result["ok"])
        self.assertIn("পাঠটি সম্পূর্ণ হয়নি", result["error"])
        self.assertNotIn("প্রশ্নটি একটু সংক্ষিপ্ত", result["error"])
        self.assertEqual(result["generation_attempts"][0]["reason"], "output_truncated")

    def test_invalid_token_budget_is_rejected_before_provider_call(self):
        engine = configured_engine(["model-a"])
        result = engine.generate_lesson(
            "mathematics", "runtime input", include_diagnostics=True,
            model_token_budgets={"model-a": 99999},
        )
        self.assertEqual(engine.client.chat.completions.calls, [])
        self.assertEqual(result["reason"], "generation_failed")
        self.assertEqual(result["generation_attempts"][0]["reason"], "invalid_model_token_budget")


    def test_generation_budget_counts_system_and_user_prompt_tokens(self):
        engine = configured_engine(["model-a"])
        with patch("src.ai_engine.fit_completion_budget", wraps=fit_completion_budget) as fit:
            engine.generate_lesson("mathematics", "runtime input")
        fit.assert_called_once_with("system\nprompt", 4096)

    def test_prompt_aware_budget_reserves_tpm_headroom(self):
        budget = fit_completion_budget("x" * 2500, 1800, tpm_limit=3000, reserve_tokens=500)
        self.assertEqual(budget, 1500)

    def test_prompt_aware_budget_skips_request_when_prompt_is_too_large(self):
        budget = fit_completion_budget("x" * 7000, 1800, tpm_limit=3000, reserve_tokens=500)
        self.assertEqual(budget, 0)

    def test_prompt_aware_budget_never_exceeds_configured_model_cap(self):
        budget = fit_completion_budget("short prompt", 777, tpm_limit=10000, reserve_tokens=500)
        self.assertEqual(budget, 777)


if __name__ == "__main__":
    unittest.main()

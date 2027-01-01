import unittest
from unittest.mock import patch

from src.ai_engine import AIEngine
from src.ai_provider_policy import fit_completion_budget, model_request_options, model_token_budgets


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
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        model = kwargs["model"]
        if model in self.failures:
            raise self.failures[model]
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
    engine._normalize = lambda payload: {
        "title": "Validated lesson",
        "steps": [{"say": "A", "draw": {"content": "A"}}],
    }
    return engine


class AIEngineModelPolicyTests(unittest.TestCase):
    def test_gpt_oss_uses_low_reasoning_to_reserve_completion_tokens_for_lesson(self):
        for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b"):
            with self.subTest(model=model):
                self.assertEqual(
                    model_request_options(model),
                    {"include_reasoning": False, "reasoning_effort": "low"},
                )

    def test_qwen_disables_reasoning_for_schema_constrained_lesson_generation(self):
        self.assertEqual(
            model_request_options("qwen/qwen3.8-27b"),
            {"reasoning_format": "hidden", "reasoning_effort": "none"},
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
    def test_default_model_budgets_give_each_fallback_room_for_a_lesson(self):
        budgets = model_token_budgets("beginner")
        self.assertEqual(budgets["openai/gpt-oss-120b"], 1800)
        self.assertEqual(budgets["openai/gpt-oss-20b"], 1500)
        self.assertEqual(budgets["qwen/qwen3.8-27b"], 1000)

    def test_truncated_lesson_message_does_not_blame_student_question_length(self):
        engine = configured_engine(["model-a"])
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




    def test_truncated_completion_compact_retry_succeeds_for_each_configured_model(self):
        import json

        lesson_payload = {
            "title": "সংক্ষিপ্ত পাঠ",
            "steps": [
                {
                    "say": "প্রথমে একটি পরিচিত উদাহরণ থেকে মূল ধারণাটি বুঝি।",
                    "draw": {"type": "text", "content": "পরিচিত উদাহরণ"},
                    "sequence": [
                        {"write": "পরিচিত উদাহরণ", "pronounce": "পরিচিত উদাহরণ",
                         "explain": "এটি নতুন ধারণার সঙ্গে পরিচয় করায়।"}
                    ],
                },
                {
                    "say": "এবার মূল নিয়মটি ছোট ধাপে প্রয়োগ করি।",
                    "draw": {"type": "text", "content": "মূল নিয়ম"},
                    "sequence": [
                        {"write": "মূল নিয়ম", "pronounce": "মূল নিয়ম",
                         "explain": "নিয়মটি সমাধানের পদ্ধতি দেখায়।"}
                    ],
                },
                {
                    "say": "শেষে সারাংশ মনে রেখে নিজে একটি প্রশ্ন চেষ্টা করো।",
                    "draw": {"type": "text", "content": "অনুশীলন: একটি উদাহরণ দাও"},
                    "sequence": [
                        {"write": "অনুশীলন: একটি উদাহরণ দাও", "pronounce": "একটি উদাহরণ দাও",
                         "explain": "নিজে প্রয়োগ করলে বোঝা যাচাই হবে।"}
                    ],
                },
            ],
        }

        class QueuedCompletions:
            def __init__(self):
                self.calls = []

            def create(self, **kwargs):
                self.calls.append(kwargs)
                if len(self.calls) == 1:
                    choice = type("Choice", (), {
                        "finish_reason": "length",
                        "message": type("Message", (), {"content": ""})(),
                    })()
                else:
                    choice = type("Choice", (), {
                        "finish_reason": "stop",
                        "message": type("Message", (), {
                            "content": json.dumps(lesson_payload, ensure_ascii=False)
                        })(),
                    })()
                return type("Response", (), {"choices": [choice]})()

        for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"):
            with self.subTest(model=model):
                engine = configured_engine([model])
                queued = QueuedCompletions()
                engine.client.chat.completions = queued
                engine._parse_json = AIEngine._parse_json
                engine._normalize = AIEngine._normalize

                result = engine.generate_lesson(
                    "mathematics", "সংক্ষিপ্ত প্রশ্ন", voice_lang="Bengali",
                    model_token_budgets={model: 777},
                )

                self.assertTrue(result.get("ok", True) is not False)
                self.assertEqual(result["_model"], model)
                self.assertEqual(len(queued.calls), 2)
                self.assertIn("COMPACT COMPLETION RETRY", queued.calls[1]["messages"][1]["content"])
                self.assertEqual(queued.calls[0]["max_completion_tokens"], 777)
                self.assertEqual(queued.calls[1]["max_completion_tokens"], 777)
                self.assertEqual(len(result["steps"]), 3)


if __name__ == "__main__":
    unittest.main()

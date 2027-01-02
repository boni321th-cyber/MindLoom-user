import unittest

from scripts.groq_rate_limit_probe import rate_limit_summary, response_summary


class GroqRateLimitProbeTests(unittest.TestCase):
    def test_only_documented_rate_limit_headers_are_selected(self):
        headers = {
            "x-ratelimit-limit-tokens": "8000",
            "x-ratelimit-remaining-tokens": "7990",
            "x-ratelimit-reset-tokens": "4.5s",
            "set-cookie": "private-session=value",
            "authorization": "Bearer secret",
        }
        summary = rate_limit_summary(headers)
        self.assertEqual(summary["x-ratelimit-limit-tokens"], "8000")
        self.assertEqual(summary["x-ratelimit-remaining-tokens"], "7990")
        self.assertNotIn("set-cookie", summary)
        self.assertNotIn("authorization", summary)

    def test_success_summary_contains_only_safe_usage_and_quota_fields(self):
        summary = response_summary(
            "openai/gpt-oss-20b",
            200,
            {"x-ratelimit-limit-tokens": "8000", "x-ratelimit-remaining-tokens": "7990"},
            {
                "usage": {"prompt_tokens": 10, "completion_tokens": 1, "total_tokens": 11},
                "choices": [{"message": {"content": "1"}}],
            },
        )
        self.assertTrue(summary["quota_available"])
        self.assertEqual(summary["usage"]["total_tokens"], 11)
        self.assertNotIn("choices", summary)
        self.assertNotIn("content", str(summary))

    def test_rate_limit_response_is_a_valid_probe_result(self):
        summary = response_summary(
            "qwen/qwen3.8-27b",
            429,
            {
                "x-ratelimit-limit-tokens": "1000",
                "x-ratelimit-remaining-tokens": "0",
                "retry-after": "6",
            },
            {"error": {"code": "rate_limit_exceeded", "message": "private provider detail"}},
        )
        self.assertFalse(summary["quota_available"])
        self.assertEqual(summary["rate_limits"]["retry-after"], "6")
        self.assertEqual(summary["provider_error_code"], "rate_limit_exceeded")
        self.assertNotIn("private provider detail", str(summary))

    def test_missing_usage_does_not_fail_or_expose_body(self):
        summary = response_summary(
            "openai/gpt-oss-120b",
            429,
            {},
            {"error": {"message": "secret-like detail"}},
        )
        self.assertIsNone(summary["usage"]["total_tokens"])
        self.assertNotIn("secret-like detail", str(summary))


if __name__ == "__main__":
    unittest.main()

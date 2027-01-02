import unittest

from scripts.groq_rate_limit_probe import (
    classify_http_status,
    probe_failure_reason,
    rate_limit_summary,
    response_summary,
)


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

    def test_http_statuses_are_classified_without_overclaiming(self):
        expected = {
            200: "success",
            401: "authentication_error",
            403: "permission_or_access_denied",
            404: "model_or_endpoint_not_found",
            429: "rate_limit_or_quota_exceeded",
            503: "provider_server_error",
            422: "request_rejected",
            None: "network_error",
        }
        for status, classification in expected.items():
            with self.subTest(status=status):
                self.assertEqual(classify_http_status(status), classification)

    def test_success_summary_contains_only_safe_usage_and_quota_fields(self):
        summary = response_summary(
            "openai/gpt-oss-20b", 200,
            {"x-ratelimit-limit-tokens": "8000", "x-ratelimit-remaining-tokens": "7990"},
            {
                "usage": {"prompt_tokens": 10, "completion_tokens": 1, "total_tokens": 11},
                "choices": [{"message": {"content": "1"}}],
            },
        )
        self.assertTrue(summary["quota_available"])
        self.assertEqual(summary["classification"], "success")
        self.assertEqual(summary["usage"]["total_tokens"], 11)
        self.assertNotIn("choices", summary)
        self.assertNotIn("content", str(summary))

    def test_nested_error_identifiers_are_extracted_but_message_is_not(self):
        summary = response_summary(
            "qwen/qwen3.8-27b", 429,
            {"x-ratelimit-limit-tokens": "1000", "x-ratelimit-remaining-tokens": "0", "retry-after": "6"},
            {"error": {"code": "rate_limit_exceeded", "type": "invalid_request_error",
                       "message": "private provider detail"}},
        )
        self.assertEqual(summary["classification"], "rate_limit_or_quota_exceeded")
        self.assertEqual(summary["rate_limits"]["retry-after"], "6")
        self.assertEqual(summary["provider_error_code"], "rate_limit_exceeded")
        self.assertEqual(summary["provider_error_type"], "invalid_request_error")
        self.assertNotIn("private provider detail", str(summary))

    def test_top_level_error_format_is_supported_safely(self):
        summary = response_summary(
            "openai/gpt-oss-120b", 403, {},
            {"code": "model_access_denied", "type": "permission_error",
             "message": "do not log this detail"},
        )
        self.assertEqual(summary["classification"], "permission_or_access_denied")
        self.assertEqual(summary["provider_error_code"], "model_access_denied")
        self.assertEqual(summary["provider_error_type"], "permission_error")
        self.assertNotIn("do not log this detail", str(summary))

    def test_untrusted_error_strings_and_identifiers_are_not_exposed(self):
        summary = response_summary(
            "openai/gpt-oss-120b", 403, {},
            {"error": "private text", "code": "secret token value",
             "type": "provider says private details"},
        )
        self.assertIsNone(summary["provider_error_code"])
        self.assertIsNone(summary["provider_error_type"])
        self.assertNotIn("private", str(summary))

    def test_missing_usage_does_not_fail_or_expose_body(self):
        summary = response_summary(
            "openai/gpt-oss-120b", 429, {},
            {"error": {"message": "secret-like detail"}},
        )
        self.assertIsNone(summary["usage"]["total_tokens"])
        self.assertNotIn("secret-like detail", str(summary))

    def test_any_429_fails_preflight_even_when_quota_headers_exist(self):
        results = [{
            "model": "qwen/qwen3.8-27b",
            "http_status": 429,
            "classification": "rate_limit_or_quota_exceeded",
            "rate_limits": {
                "x-ratelimit-limit-tokens": "1000",
                "x-ratelimit-remaining-tokens": "0",
            },
        }]
        self.assertIn("Do not run production lesson smoke", probe_failure_reason(results))

    def test_non_200_permission_error_fails_preflight(self):
        results = [{
            "model": "openai/gpt-oss-120b",
            "http_status": 403,
            "classification": "permission_or_access_denied",
            "rate_limits": {},
        }]
        self.assertIn("permission_or_access_denied", probe_failure_reason(results))

    def test_all_models_need_success_and_token_limit_headers(self):
        results = [{
            "model": "openai/gpt-oss-20b",
            "http_status": 200,
            "classification": "success",
            "rate_limits": {
                "x-ratelimit-limit-tokens": "8000",
                "x-ratelimit-remaining-tokens": "7990",
            },
        }]
        self.assertIsNone(probe_failure_reason(results))
        results[0]["rate_limits"]["x-ratelimit-remaining-tokens"] = None
        self.assertIn("token-limit headers", probe_failure_reason(results))


if __name__ == "__main__":
    unittest.main()

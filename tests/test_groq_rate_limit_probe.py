import unittest

from scripts.groq_rate_limit_probe import (
    classify_http_status,
    failed_models,
    model_catalog_summary,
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
            200: "success", 401: "authentication_error",
            403: "permission_or_access_denied", 404: "model_or_endpoint_not_found",
            429: "rate_limit_or_quota_exceeded", 503: "provider_server_error",
            422: "request_rejected", None: "network_error",
        }
        for status, classification in expected.items():
            with self.subTest(status=status):
                self.assertEqual(classify_http_status(status), classification)

    def test_model_catalog_reports_required_model_visibility_without_body(self):
        summary = model_catalog_summary(200, {
            "data": [{"id": "openai/gpt-oss-120b"}, {"id": "another-model"}],
            "secret": "must-not-appear",
        })
        self.assertTrue(summary["required_models"]["openai/gpt-oss-120b"])
        self.assertFalse(summary["required_models"]["openai/gpt-oss-20b"])
        self.assertEqual(summary["model_count"], 2)
        self.assertNotIn("secret", str(summary))

    def test_model_catalog_does_not_claim_models_on_auth_failure(self):
        summary = model_catalog_summary(403, {"data": [{"id": "openai/gpt-oss-120b"}]})
        self.assertEqual(summary["classification"], "permission_or_access_denied")
        self.assertIsNone(summary["required_models"]["openai/gpt-oss-120b"])

    def test_success_summary_contains_only_safe_usage_and_quota_fields(self):
        summary = response_summary(
            "openai/gpt-oss-20b", 200,
            {"x-ratelimit-limit-tokens": "8000", "x-ratelimit-remaining-tokens": "7990"},
            {"usage": {"prompt_tokens": 10, "completion_tokens": 1, "total_tokens": 11},
             "choices": [{"message": {"content": "1"}}]},
        )
        self.assertTrue(summary["quota_available"])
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

    def test_preflight_fails_closed_for_rate_limited_model(self):
        self.assertEqual(failed_models([
            {"model": "model-a", "http_status": 200},
            {"model": "model-b", "http_status": 429},
            {"model": "model-c", "http_status": 200},
        ]), ["model-b"])

    def test_preflight_fails_closed_for_permission_and_network_errors(self):
        self.assertEqual(failed_models([
            {"model": "model-a", "http_status": 403},
            {"model": "model-b", "http_status": None},
        ]), ["model-a", "model-b"])

    def test_preflight_passes_only_when_every_model_returns_http_200(self):
        self.assertEqual(failed_models([
            {"model": "model-a", "http_status": 200},
            {"model": "model-b", "http_status": 200},
        ]), [])


if __name__ == "__main__":
    unittest.main()

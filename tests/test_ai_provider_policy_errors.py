import unittest
from types import SimpleNamespace

from src.ai_provider_policy import classify_provider_error


class ProviderPolicyErrorTests(unittest.TestCase):
    def test_http_statuses_have_distinct_actionable_categories(self):
        cases = [
            (401, "authentication_error", "credentials"),
            (403, "permission_or_access_denied", "permissions"),
            (404, "model_or_endpoint_not_found", "configuration"),
            (400, "request_rejected", "request"),
            (422, "request_rejected", "request"),
            (429, "rate_limit", "unknown"),
            (503, "provider_server_error", "provider"),
        ]
        for status, category, scope in cases:
            with self.subTest(status=status):
                exc = RuntimeError("private provider detail")
                exc.status_code = status
                result = classify_provider_error(exc)
                self.assertEqual(result["http_status"], status)
                self.assertEqual(result["category"], category)
                self.assertEqual(result["quota_scope"], scope)
                self.assertNotIn("private provider detail", str(result))

    def test_403_extracts_only_safe_provider_error_identifiers(self):
        exc = RuntimeError("Forbidden")
        exc.status_code = 403
        exc.body = {"error": {
            "code": "model_access_denied",
            "type": "permission_error",
            "message": "do not persist this provider message",
        }}
        result = classify_provider_error(exc)
        self.assertEqual(result["category"], "permission_or_access_denied")
        self.assertEqual(result["provider_code"], "model_access_denied")
        self.assertEqual(result["provider_type"], "permission_error")
        self.assertNotIn("message", result)
        self.assertNotIn("do not persist", str(result))

    def test_429_daily_quota_is_distinguished_from_minute_limit(self):
        daily = RuntimeError("tokens per day quota exceeded")
        daily.status_code = 429
        minute = RuntimeError("tokens per minute quota exceeded")
        minute.status_code = 429
        self.assertEqual(classify_provider_error(daily)["category"], "daily_quota_exhausted")
        self.assertEqual(classify_provider_error(minute)["category"], "minute_token_limit")

    def test_status_is_read_from_response_when_exception_has_no_status(self):
        response = SimpleNamespace(status_code=403, headers={"retry-after": "5"})
        exc = RuntimeError("Forbidden")
        exc.response = response
        result = classify_provider_error(exc)
        self.assertEqual(result["http_status"], 403)
        self.assertEqual(result["category"], "permission_or_access_denied")
        self.assertEqual(result["retry_after_seconds"], 5)


if __name__ == "__main__":
    unittest.main()

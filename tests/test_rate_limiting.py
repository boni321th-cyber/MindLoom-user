import os
import unittest
from unittest.mock import patch

from fastapi import HTTPException
from fastapi.testclient import TestClient

from api.index import _consume_rate_limit, app
from src.api_rate_limit import (
    Limit, assessment_limits, client_ip, guest_bucket, lesson_limits,
    rate_limit_mode, user_bucket,
)

USER = {"id": "11111111-1111-1111-1111-111111111111"}
ALLOW = {"allowed": True, "hits": 1, "limit": 3, "retry_after": 30}
DENY = {"allowed": False, "hits": 4, "limit": 3, "retry_after": 42}


class RateLimitConfigurationTests(unittest.TestCase):
    def test_lesson_defaults_and_bounded_environment_overrides(self):
        with patch.dict(os.environ, {
            "MINDLOOM_LESSON_GUEST_PER_MINUTE": "",
            "MINDLOOM_LESSON_USER_PER_DAY": "",
        }):
            self.assertEqual([(x.window_seconds, x.limit) for x in lesson_limits(False)], [(60, 3), (86400, 20)])
            self.assertEqual([(x.window_seconds, x.limit) for x in lesson_limits(True)], [(60, 6), (86400, 100)])
        with patch.dict(os.environ, {"MINDLOOM_LESSON_GUEST_PER_MINUTE": "9999999"}):
            self.assertEqual(lesson_limits(False)[0].limit, 1_000_000)

    def test_assessment_cooldown_and_daily_limit(self):
        with patch.dict(os.environ, {
            "MINDLOOM_ASSESSMENT_COOLDOWN_SECONDS": "0",
            "MINDLOOM_ASSESSMENT_PER_DAY": "7",
        }):
            self.assertEqual([(x.scope, x.limit) for x in assessment_limits()], [("day", 7)])

    def test_rate_limit_mode_defaults_to_fail_closed(self):
        with patch.dict(os.environ, {"MINDLOOM_RATE_LIMIT_MODE": ""}):
            self.assertEqual(rate_limit_mode(), "enforce")
        with patch.dict(os.environ, {"MINDLOOM_RATE_LIMIT_MODE": "invalid"}):
            self.assertEqual(rate_limit_mode(), "enforce")

    def test_trusted_proxy_chain_ignores_client_controlled_left_prefix(self):
        with patch.dict(os.environ, {"MINDLOOM_TRUSTED_PROXY_HOPS": "1"}):
            self.assertEqual(client_ip("6.6.6.6, 203.0.113.9", "10.0.0.1"), "203.0.113.9")
        with patch.dict(os.environ, {"MINDLOOM_TRUSTED_PROXY_HOPS": "2"}):
            self.assertEqual(client_ip("6.6.6.6, 203.0.113.9, 172.16.0.4", "10.0.0.1"), "203.0.113.9")
            self.assertEqual(client_ip("6.6.6.6", "10.0.0.1"), "10.0.0.1")

    def test_ipv6_grouping_and_hashed_guest_bucket(self):
        a = client_ip("2001:db8:1:2::1", None)
        b = client_ip("2001:db8:1:2:ffff:ffff:ffff:ffff", None)
        self.assertEqual(a, b)
        bucket = guest_bucket("203.0.113.9")
        self.assertNotIn("203.0.113.9", bucket)
        self.assertEqual(bucket, guest_bucket("203.0.113.9"))
        self.assertEqual(user_bucket("lesson", "abc"), "lesson:user:abc")

    def test_database_counter_uses_service_role_only_rpc(self):
        with patch("api.index._sb_request", return_value=(ALLOW, None)) as request:
            result = _consume_rate_limit("bucket", Limit(60, 3, "minute"))
        self.assertEqual(result, ALLOW)
        self.assertEqual(request.call_args.args[0], "/rest/v1/rpc/consume_rate_limit")
        self.assertTrue(request.call_args.kwargs["service"])
        self.assertEqual(request.call_args.kwargs["body"], {
            "p_bucket": "bucket", "p_window_seconds": 60, "p_limit": 3,
        })


class LessonRateLimitEndpointTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.body = {"question": "Explain a concept"}

    def test_guest_rate_limit_denial_prevents_ai_and_guest_quota_work(self):
        with patch.dict(os.environ, {"MINDLOOM_RATE_LIMIT_MODE": "enforce"}), \
             patch("api.index._ai", return_value=type("AI", (), {"client": object()})()), \
             patch("api.index._consume_rate_limit", return_value=DENY), \
             patch("api.index.consume_guest_lesson") as guest_quota, \
             patch("api.index._create_lesson") as generate:
            response = self.client.post("/api/lesson", json=self.body)
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.headers["retry-after"], "42")
        guest_quota.assert_not_called()
        generate.assert_not_called()

    def test_guest_rate_limit_uses_hashed_trusted_ip(self):
        seen = []
        with patch.dict(os.environ, {
            "MINDLOOM_RATE_LIMIT_MODE": "enforce", "MINDLOOM_TRUSTED_PROXY_HOPS": "1",
        }), patch("api.index._ai", return_value=type("AI", (), {"client": object()})()), \
             patch("api.index._consume_rate_limit", side_effect=lambda b, l: seen.append(b) or ALLOW), \
             patch("api.index.consume_guest_lesson", return_value={"allowed": True, "limit": 2, "used": 1, "retry_after": 0}), \
             patch("api.index._create_lesson", return_value={"ok": True, "lesson": {"steps": []}}):
            response = self.client.post(
                "/api/lesson", json=self.body, headers={"X-Forwarded-For": "1.1.1.1, 203.0.113.9"}
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(seen), {guest_bucket("203.0.113.9")})
        self.assertTrue(all("203.0.113.9" not in value for value in seen))

    def test_authenticated_lesson_limit_uses_student_id(self):
        seen = []
        with patch.dict(os.environ, {"MINDLOOM_RATE_LIMIT_MODE": "enforce"}), \
             patch("api.index._ai", return_value=type("AI", (), {"client": object()})()), \
             patch("api.index._authenticated_user", return_value=(USER, "verified-jwt")), \
             patch("api.index._consume_rate_limit", side_effect=lambda b, l: seen.append((b, l.limit)) or ALLOW), \
             patch("api.index._free_tier_quota", return_value={"allowed": True}), \
             patch("api.index._create_lesson", return_value={"ok": True}):
            response = self.client.post(
                "/api/lesson", json=self.body,
                headers={"Authorization": "Bearer verified-jwt", "X-Forwarded-For": "203.0.113.9"},
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual({bucket for bucket, _ in seen}, {user_bucket("lesson", USER["id"])})
        self.assertEqual([limit for _, limit in seen], [6, 100])

    def test_rate_limit_store_failure_fails_closed_before_generation(self):
        with patch.dict(os.environ, {"MINDLOOM_RATE_LIMIT_MODE": "enforce"}), \
             patch("api.index._ai", return_value=type("AI", (), {"client": object()})()), \
             patch("api.index._consume_rate_limit", side_effect=HTTPException(503, "store down")), \
             patch("api.index._create_lesson") as generate:
            response = self.client.post("/api/lesson", json=self.body)
        self.assertEqual(response.status_code, 503)
        generate.assert_not_called()

    def test_explicit_fail_open_mode_allows_request_if_rate_store_is_down(self):
        with patch.dict(os.environ, {"MINDLOOM_RATE_LIMIT_MODE": "fail_open"}), \
             patch("api.index._ai", return_value=type("AI", (), {"client": object()})()), \
             patch("api.index._consume_rate_limit", side_effect=HTTPException(503, "store down")), \
             patch("api.index.consume_guest_lesson", return_value={"allowed": True, "limit": 2, "used": 1, "retry_after": 0}), \
             patch("api.index._create_lesson", return_value={"ok": True}):
            response = self.client.post("/api/lesson", json=self.body)
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()

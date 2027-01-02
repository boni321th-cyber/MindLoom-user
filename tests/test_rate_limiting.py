import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.index import app
from src.api_rate_limit import (
    assessment_limits, client_ip, guest_bucket, lesson_limits, rate_limit_mode, user_bucket,
)

USER = {"id": "11111111-1111-1111-1111-111111111111"}
OK = {"allowed": True, "hits": 1, "limit": 3, "retry_after": 30}
DENIED = {"allowed": False, "hits": 4, "limit": 3, "retry_after": 42}


class RateLimitConfigTests(unittest.TestCase):
    def env(self, **values):
        patcher = patch.dict(os.environ, values)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_defaults_and_overrides(self):
        self.env(MINDLOOM_LESSON_GUEST_PER_MINUTE="", MINDLOOM_LESSON_USER_PER_DAY="")
        guest, user = lesson_limits(False), lesson_limits(True)
        self.assertEqual([(l.window_seconds, l.limit) for l in guest], [(60, 3), (86400, 20)])
        self.assertEqual([(l.window_seconds, l.limit) for l in user], [(60, 6), (86400, 100)])
        self.env(MINDLOOM_LESSON_GUEST_PER_MINUTE="9", MINDLOOM_LESSON_USER_PER_DAY="250")
        self.assertEqual(lesson_limits(False)[0].limit, 9)
        self.assertEqual(lesson_limits(True)[1].limit, 250)

    def test_invalid_numbers_fall_back_to_defaults(self):
        self.env(MINDLOOM_LESSON_GUEST_PER_MINUTE="abc", MINDLOOM_LESSON_GUEST_PER_DAY="-5")
        guest = lesson_limits(False)
        self.assertEqual(guest[0].limit, 3)
        self.assertEqual(guest[1].limit, 1)  # clamped to the minimum, never zero or negative

    def test_mode_defaults_to_enforce_and_rejects_unknown_values(self):
        self.env(MINDLOOM_RATE_LIMIT_MODE="")
        self.assertEqual(rate_limit_mode(), "enforce")
        self.env(MINDLOOM_RATE_LIMIT_MODE="disabled-by-typo")
        self.assertEqual(rate_limit_mode(), "enforce")
        self.env(MINDLOOM_RATE_LIMIT_MODE="FAIL_OPEN")
        self.assertEqual(rate_limit_mode(), "fail_open")

    def test_assessment_limits_and_cooldown_can_be_disabled(self):
        self.env(MINDLOOM_ASSESSMENT_COOLDOWN_SECONDS="", MINDLOOM_ASSESSMENT_PER_DAY="")
        self.assertEqual([(l.scope, l.window_seconds, l.limit) for l in assessment_limits()],
                         [("cooldown", 30, 1), ("day", 86400, 20)])
        self.env(MINDLOOM_ASSESSMENT_COOLDOWN_SECONDS="0", MINDLOOM_ASSESSMENT_PER_DAY="5")
        self.assertEqual([(l.scope, l.limit) for l in assessment_limits()], [("day", 5)])


class ClientIpTests(unittest.TestCase):
    def setUp(self):
        patcher = patch.dict(os.environ, {"MINDLOOM_TRUSTED_PROXY_HOPS": ""})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_uses_address_added_by_the_trusted_proxy_not_client_supplied_prefix(self):
        self.assertEqual(client_ip("6.6.6.6, 203.0.113.9", "10.0.0.1"), "203.0.113.9")

    def test_single_entry_header(self):
        self.assertEqual(client_ip("203.0.113.9", "10.0.0.1"), "203.0.113.9")

    def test_two_trusted_hops_skip_the_inner_proxy(self):
        with patch.dict(os.environ, {"MINDLOOM_TRUSTED_PROXY_HOPS": "2"}):
            self.assertEqual(client_ip("6.6.6.6, 203.0.113.9, 172.16.0.4", "10.0.0.1"), "203.0.113.9")
            # Header shorter than the trusted chain cannot be trusted: use the socket peer.
            self.assertEqual(client_ip("6.6.6.6", "10.0.0.1"), "10.0.0.1")

    def test_zero_hops_ignores_the_header_entirely(self):
        with patch.dict(os.environ, {"MINDLOOM_TRUSTED_PROXY_HOPS": "0"}):
            self.assertEqual(client_ip("6.6.6.6", "127.0.0.1"), "127.0.0.1")

    def test_missing_header_uses_peer(self):
        self.assertEqual(client_ip(None, "198.51.100.7"), "198.51.100.7")

    def test_garbage_is_not_an_unbounded_bucket_key(self):
        self.assertEqual(client_ip("not-an-ip", None), "unknown")
        self.assertEqual(client_ip("x" * 5000, None), "unknown")

    def test_ipv4_with_port_is_normalized(self):
        self.assertEqual(client_ip("203.0.113.9:51234", None), "203.0.113.9")

    def test_ipv6_clients_are_grouped_by_slash_64(self):
        a = client_ip("2001:db8:1:2::1", None)
        b = client_ip("2001:db8:1:2:ffff:ffff:ffff:ffff", None)
        c = client_ip("2001:db8:1:3::1", None)
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_ipv4_mapped_ipv6_matches_plain_ipv4(self):
        self.assertEqual(client_ip("::ffff:203.0.113.9", None), "203.0.113.9")

    def test_guest_bucket_does_not_contain_raw_ip(self):
        bucket = guest_bucket("203.0.113.9")
        self.assertNotIn("203.0.113.9", bucket)
        self.assertLessEqual(len(bucket), 200)
        self.assertEqual(bucket, guest_bucket("203.0.113.9"))
        self.assertNotEqual(bucket, guest_bucket("203.0.113.10"))

    def test_user_bucket_is_length_bounded(self):
        self.assertEqual(user_bucket("lesson", "abc"), "lesson:user:abc")
        self.assertLessEqual(len(user_bucket("assessment", "z" * 500)), 200)


class LessonRateLimitEndpointTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {
            "MINDLOOM_RATE_LIMIT_MODE": "enforce", "MINDLOOM_TRUSTED_PROXY_HOPS": "1",
            "ENVIRONMENT": "development", "MINDLOOM_LOCAL_GUEST_MODE": "1",
            "MINDLOOM_LESSON_GUEST_PER_MINUTE": "", "MINDLOOM_LESSON_GUEST_PER_DAY": "",
            "MINDLOOM_LESSON_USER_PER_MINUTE": "", "MINDLOOM_LESSON_USER_PER_DAY": "",
        })
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(app, client=("127.0.0.1", 12345))
        self.body = {"question": "Explain a concept"}

    def test_guest_over_limit_gets_429_with_bengali_message_and_no_ai_call(self):
        with patch("api.index._consume_rate_limit", return_value=DENIED), \
             patch("api.index._create_lesson") as create_lesson:
            response = self.client.post("/api/lesson", json=self.body)
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.headers["retry-after"], "42")
        self.assertIn("অনুরোধ", response.json()["detail"])
        create_lesson.assert_not_called()

    def test_guest_within_limit_is_served_and_keyed_by_hashed_trusted_ip(self):
        seen = []
        def consume(bucket, limit):
            seen.append((bucket, limit.scope))
            return OK
        with patch("api.index._consume_rate_limit", side_effect=consume), \
             patch("api.index._create_lesson", return_value={"ok": True}):
            response = self.client.post("/api/lesson", json=self.body,
                                        headers={"X-Forwarded-For": "6.6.6.6, 203.0.113.9"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([scope for _, scope in seen], ["minute", "day"])
        self.assertEqual({bucket for bucket, _ in seen}, {guest_bucket("203.0.113.9")})
        self.assertTrue(all("203.0.113.9" not in bucket for bucket, _ in seen))

    def test_spoofing_a_fresh_left_most_address_does_not_change_the_bucket(self):
        buckets = []
        with patch("api.index._consume_rate_limit",
                   side_effect=lambda b, l: buckets.append(b) or OK), \
             patch("api.index._create_lesson", return_value={"ok": True}):
            for spoof in ("1.1.1.1", "2.2.2.2", "3.3.3.3"):
                self.client.post("/api/lesson", json=self.body,
                                 headers={"X-Forwarded-For": f"{spoof}, 203.0.113.9"})
        self.assertEqual(len(set(buckets)), 1)

    def test_different_guests_get_different_buckets(self):
        buckets = []
        with patch("api.index._consume_rate_limit",
                   side_effect=lambda b, l: buckets.append(b) or OK), \
             patch("api.index._create_lesson", return_value={"ok": True}):
            for ip in ("203.0.113.9", "203.0.113.10"):
                self.client.post("/api/lesson", json=self.body, headers={"X-Forwarded-For": ip})
        self.assertEqual(len(set(buckets)), 2)

    def test_authenticated_users_are_limited_by_user_id_not_ip(self):
        seen = []
        with patch("api.index._authenticated_user", return_value=(USER, "jwt")), \
             patch("api.index._consume_rate_limit",
                   side_effect=lambda b, l: seen.append((b, l.limit)) or OK), \
             patch("api.index._create_lesson", return_value={"ok": True}):
            response = self.client.post("/api/lesson", json=self.body,
                                        headers={"Authorization": "Bearer jwt",
                                                 "X-Forwarded-For": "203.0.113.9"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual({bucket for bucket, _ in seen}, {f"lesson:user:{USER['id']}"})
        self.assertEqual([limit for _, limit in seen], [6, 100])  # signed-in limits, not guest

    def test_minute_denial_does_not_consume_the_daily_counter(self):
        calls = []
        def consume(bucket, limit):
            calls.append(limit.scope)
            return DENIED
        with patch("api.index._consume_rate_limit", side_effect=consume), \
             patch("api.index._create_lesson"):
            response = self.client.post("/api/lesson", json=self.body)
        self.assertEqual(response.status_code, 429)
        self.assertEqual(calls, ["minute"])

    def test_daily_denial_uses_the_daily_message(self):
        def consume(bucket, limit):
            return DENIED if limit.scope == "day" else OK
        with patch("api.index._consume_rate_limit", side_effect=consume), \
             patch("api.index._create_lesson"):
            response = self.client.post("/api/lesson", json=self.body)
        self.assertEqual(response.status_code, 429)
        self.assertIn("আজকের", response.json()["detail"])

    def test_invalid_bearer_token_is_rejected_before_any_rate_limit_work(self):
        with patch("api.index._consume_rate_limit") as consume, \
             patch("api.index._sb_request", side_effect=__import__("fastapi").HTTPException(401, "x")):
            response = self.client.post("/api/lesson", json=self.body,
                                        headers={"Authorization": "Bearer bad"})
        self.assertEqual(response.status_code, 401)
        consume.assert_not_called()

    def test_store_failure_fails_closed_by_default(self):
        from fastapi import HTTPException
        with patch("api.index._consume_rate_limit", side_effect=HTTPException(503, "down")), \
             patch("api.index._create_lesson") as create_lesson:
            response = self.client.post("/api/lesson", json=self.body)
        self.assertEqual(response.status_code, 503)
        create_lesson.assert_not_called()

    def test_store_failure_can_fail_open_when_explicitly_configured(self):
        from fastapi import HTTPException
        with patch.dict(os.environ, {"MINDLOOM_RATE_LIMIT_MODE": "fail_open"}), \
             patch("api.index._consume_rate_limit", side_effect=HTTPException(503, "down")), \
             patch("api.index._create_lesson", return_value={"ok": True}):
            response = self.client.post("/api/lesson", json=self.body)
        self.assertEqual(response.status_code, 200)

    def test_off_mode_skips_the_store_entirely(self):
        with patch.dict(os.environ, {"MINDLOOM_RATE_LIMIT_MODE": "off"}), \
             patch("api.index._consume_rate_limit") as consume, \
             patch("api.index._create_lesson", return_value={"ok": True}):
            response = self.client.post("/api/lesson", json=self.body)
        self.assertEqual(response.status_code, 200)
        consume.assert_not_called()

    def test_validation_errors_do_not_consume_quota(self):
        with patch("api.index._consume_rate_limit") as consume:
            response = self.client.post("/api/lesson", json={"question": "   "})
        self.assertEqual(response.status_code, 422)
        consume.assert_not_called()

    def test_rpc_call_goes_to_service_role_only_function_with_expected_body(self):
        from src.api_rate_limit import Limit
        from api.index import _consume_rate_limit
        with patch("api.index._sb_request", return_value=(OK, None)) as sb:
            self.assertEqual(_consume_rate_limit("b", Limit(60, 3, "minute")), OK)
        args, kwargs = sb.call_args
        self.assertEqual(args[0], "/rest/v1/rpc/consume_rate_limit")
        self.assertTrue(kwargs["service"])
        self.assertEqual(kwargs["body"], {"p_bucket": "b", "p_window_seconds": 60, "p_limit": 3})

    def test_malformed_rpc_result_is_treated_as_store_failure(self):
        from fastapi import HTTPException
        from src.api_rate_limit import Limit
        from api.index import _consume_rate_limit
        with patch("api.index._sb_request", return_value=({"allowed": "yes"}, None)):
            with self.assertRaises(HTTPException):
                _consume_rate_limit("b", Limit(60, 3, "minute"))


if __name__ == "__main__":
    unittest.main()

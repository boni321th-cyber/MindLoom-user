import json
import os
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from api.index import app

USER = {"id": "11111111-1111-1111-1111-111111111111"}
SESSION_ID = "22222222-2222-2222-2222-222222222222"
OK = {"allowed": True, "hits": 1, "limit": 1, "retry_after": 30}
DENIED = {"allowed": False, "hits": 2, "limit": 1, "retry_after": 17}
SESSION = {"id": SESSION_ID, "subject": "physics", "topic_key": "newton-laws",
           "topic_title": "Newton", "level": "beginner",
           "lesson_content": {"title": "Newton", "steps": [{"say": "F = ma"}]}}


def generated_questions():
    return {"questions": [
        {"question": f"Q{i}?", "options": [f"a{i}", f"b{i}", f"c{i}", f"d{i}"],
         "answer": "B", "explanation": f"because {i}", "error_code": "concept"}
        for i in range(5)
    ]}


def fake_ai():
    create = MagicMock(return_value=SimpleNamespace(choices=[SimpleNamespace(
        finish_reason="stop", message=SimpleNamespace(content=json.dumps(generated_questions())))]))
    ai = SimpleNamespace(client=SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))),
                         models=["test-model"])
    return ai, create


class AssessmentGenerationLimitTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {
            "MINDLOOM_RATE_LIMIT_MODE": "enforce",
            "MINDLOOM_ASSESSMENT_COOLDOWN_SECONDS": "", "MINDLOOM_ASSESSMENT_PER_DAY": "",
        })
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(app)
        self.headers = {"Authorization": "Bearer jwt"}
        self.body = {"session_id": SESSION_ID}
        for target, value in (("api.index._authenticated_user", (USER, "jwt")),
                              ("api.index._rest_rows", [SESSION]),
                              ("api.index._service_key", "server-key")):
            patcher = patch(target, return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def post(self):
        return self.client.post("/api/assessment/generate", json=self.body, headers=self.headers)

    def test_existing_open_questions_are_returned_without_generating_or_consuming_quota(self):
        existing = [{"id": f"q{i}", "question": f"Q{i}?", "options": ["a", "b", "c", "d"]} for i in range(3)]
        ai, create = fake_ai()
        with patch("api.index._service_rows", return_value=existing), \
             patch("api.index._ai", return_value=ai), \
             patch("api.index._consume_rate_limit") as consume, \
             patch("api.index._sb_request") as sb:
            response = self.post()
        data = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["reused"])
        self.assertEqual([q["id"] for q in data["questions"]], ["q0", "q1", "q2"])
        create.assert_not_called()
        consume.assert_not_called()
        sb.assert_not_called()

    def test_reuse_query_is_scoped_to_owner_session_skill_unsubmitted_and_unexpired(self):
        with patch("api.index._service_rows", return_value=[{"id": "q", "question": "Q", "options": []}]) as rows, \
             patch("api.index._consume_rate_limit"):
            self.body["skill_key"] = "বল-ও-গতি"
            self.post()
        table, query, limit = rows.call_args.args
        self.assertEqual(table, "assessment_questions")
        self.assertIn(f"student_id=eq.{USER['id']}", query)
        self.assertIn(f"session_id=eq.{SESSION_ID}", query)
        self.assertIn("skill_key=eq.%E0%A6%AC", query)  # percent-encoded Bengali skill key
        self.assertIn("submitted_at=is.null", query)
        self.assertIn("expires_at=gt.", query)
        self.assertEqual(limit, 5)

    def test_reuse_query_never_selects_the_answer_key(self):
        with patch("api.index._service_rows", return_value=[]) as rows, \
             patch("api.index._consume_rate_limit", return_value=DENIED):
            self.post()
        select = rows.call_args.args[1].split("&")[0]
        self.assertEqual(select, "select=id,question,options")

    def test_expired_questions_are_filtered_by_the_query_timestamp(self):
        with patch("api.index._service_rows", return_value=[]) as rows, \
             patch("api.index._consume_rate_limit", return_value=DENIED):
            self.post()
        query = rows.call_args.args[1]
        stamp = query.split("expires_at=gt.")[1].split("&")[0].replace("%3A", ":")
        parsed = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        self.assertLess(abs(datetime.now(timezone.utc) - parsed), timedelta(seconds=30))

    def test_cooldown_blocks_a_new_generation_before_any_ai_call_or_write(self):
        ai, create = fake_ai()
        with patch("api.index._service_rows", return_value=[]), \
             patch("api.index._ai", return_value=ai), \
             patch("api.index._consume_rate_limit", return_value=DENIED), \
             patch("api.index._sb_request") as sb:
            response = self.post()
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.headers["retry-after"], "17")
        self.assertIn("অপেক্ষা", response.json()["detail"])
        create.assert_not_called()
        sb.assert_not_called()

    def test_daily_cap_blocks_with_the_daily_message(self):
        ai, create = fake_ai()
        scopes = []
        def consume(bucket, limit):
            scopes.append((bucket, limit.scope))
            return DENIED if limit.scope == "day" else OK
        with patch("api.index._service_rows", return_value=[]), \
             patch("api.index._ai", return_value=ai), \
             patch("api.index._consume_rate_limit", side_effect=consume):
            response = self.post()
        self.assertEqual(response.status_code, 429)
        self.assertIn("আজকের", response.json()["detail"])
        self.assertEqual(scopes, [(f"assessment:user:{USER['id']}", "cooldown"),
                                  (f"assessment:user:{USER['id']}", "day")])
        create.assert_not_called()

    def test_allowed_generation_still_saves_five_questions_and_hides_answers(self):
        ai, create = fake_ai()
        saved = [{"id": f"id{i}", "question": f"Q{i}?", "options": ["a", "b", "c", "d"]} for i in range(5)]
        with patch("api.index._service_rows", return_value=[]), \
             patch("api.index._ai", return_value=ai), \
             patch("api.index._consume_rate_limit", return_value=OK), \
             patch("api.index._sb_request", return_value=(saved, None)) as sb:
            response = self.post()
        data = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertFalse(data["reused"])
        self.assertEqual(len(data["questions"]), 5)
        create.assert_called_once()
        self.assertTrue(sb.call_args.kwargs["service"])
        self.assertEqual(len(sb.call_args.kwargs["body"]), 5)
        self.assertEqual(sb.call_args.kwargs["body"][0]["student_id"], USER["id"])
        text = json.dumps(data)
        for secret in ("correct_option", "explanation", "because", "answer"):
            self.assertNotIn(secret, text)

    def test_missing_storage_configuration_fails_before_any_ai_call(self):
        ai, create = fake_ai()
        with patch("api.index._service_key", return_value=""), \
             patch("api.index._ai", return_value=ai):
            response = self.post()
        self.assertEqual(response.status_code, 503)
        create.assert_not_called()

    def test_foreign_session_is_still_not_found(self):
        with patch("api.index._rest_rows", return_value=[]), \
             patch("api.index._service_rows") as rows:
            response = self.post()
        self.assertEqual(response.status_code, 404)
        rows.assert_not_called()

    def test_off_mode_disables_limits_but_reuse_still_applies(self):
        existing = [{"id": "q0", "question": "Q", "options": ["a", "b", "c", "d"]}]
        with patch.dict(os.environ, {"MINDLOOM_RATE_LIMIT_MODE": "off"}), \
             patch("api.index._service_rows", return_value=existing), \
             patch("api.index._consume_rate_limit") as consume:
            response = self.post()
        self.assertTrue(response.json()["reused"])
        consume.assert_not_called()


class AssessmentSubmitProtectionTests(unittest.TestCase):
    """Guards that existing submission protections were not weakened."""

    def setUp(self):
        self.client = TestClient(app)
        self.body = {"question_id": "33333333-3333-3333-3333-333333333333", "selected_option": "B"}
        patcher = patch("api.index._authenticated_user", return_value=(USER, "jwt"))
        patcher.start()
        self.addCleanup(patcher.stop)

    def question(self, **overrides):
        row = {"id": self.body["question_id"], "student_id": USER["id"], "session_id": SESSION_ID,
               "subject": "physics", "topic_key": "t", "skill_key": "s", "correct_option": "B",
               "explanation": "e", "error_code": "concept", "difficulty": "beginner",
               "expires_at": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
               "submitted_at": None}
        row.update(overrides)
        return [row]

    def submit(self, rows):
        with patch("api.index._service_rows", return_value=rows), \
             patch("api.index._sb_request", return_value=({"mastery_score": 1}, None)) as sb:
            return self.client.post("/api/assessment/submit", json=self.body,
                                    headers={"Authorization": "Bearer jwt"}), sb

    def test_already_submitted_question_is_rejected(self):
        response, sb = self.submit(self.question(submitted_at="2026-12-20T00:00:00Z"))
        self.assertEqual(response.status_code, 409)
        sb.assert_not_called()

    def test_expired_question_is_rejected(self):
        past = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
        response, sb = self.submit(self.question(expires_at=past))
        self.assertEqual(response.status_code, 410)
        sb.assert_not_called()

    def test_other_students_question_is_not_found(self):
        response, sb = self.submit([])
        self.assertEqual(response.status_code, 404)
        sb.assert_not_called()

    def test_valid_submission_still_records_through_the_service_only_rpc(self):
        response, sb = self.submit(self.question())
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["is_correct"])
        rpc_call = sb.call_args_list[0]
        self.assertEqual(rpc_call.args[0], "/rest/v1/rpc/record_assessment_result")
        self.assertTrue(rpc_call.kwargs["service"])


if __name__ == "__main__":
    unittest.main()

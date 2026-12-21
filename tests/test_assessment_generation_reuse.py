import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.index import app

USER = {"id": "11111111-1111-1111-1111-111111111111"}
SESSION_ID = "22222222-2222-2222-2222-222222222222"
# Assessment fixtures must represent a completed lesson with board-backed steps.
SESSION = {
    "id": SESSION_ID, "subject": "physics", "topic_key": "newton-laws",
    "topic_title": "Newton's laws", "level": "beginner", "status": "completed",
    "lesson_content": {
        "title": "Newton",
        "steps": [
            {"say": "A force can change an object's motion.", "draw": {"type": "text", "content": "Force → change in motion"}},
            {"say": "The net force determines the acceleration.", "draw": {"type": "text", "content": "F_net = ma"}},
            {"say": "If the net force is zero, velocity stays constant.", "draw": {"type": "text", "content": "F_net = 0  ⇒  a = 0"}},
        ],
    },
}
USAGE = {"plan": "free", "action": "assessments", "allowed": True}


class AssessmentGenerationReuseTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.headers = {"Authorization": "Bearer verified-jwt"}
        self.body = {"session_id": SESSION_ID}

    def test_open_unsubmitted_questions_are_reused_without_ai_or_quota_debit(self):
        existing = [
            {"id": f"question-{i}", "question": f"Question {i}?", "options": ["A", "B", "C", "D"]}
            for i in range(4)
        ]
        with patch("api.index._authenticated_user", return_value=(USER, "verified-jwt")), \
             patch("api.index._service_key", return_value="server-key"), \
             patch("api.index._service_rows", side_effect=[[SESSION], existing]) as rows, \
             patch("api.index._free_tier_quota", return_value=USAGE) as quota, \
             patch("api.index._enforce_rate_limits") as rate_limit, \
             patch("api.index._ai") as ai:
            response = self.client.post(
                "/api/assessment/generate", headers=self.headers, json=self.body
            )
        data = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["reused"])
        self.assertEqual(len(data["questions"]), 4)
        self.assertEqual([item["id"] for item in data["questions"]], [f"question-{i}" for i in range(4)])
        query = rows.call_args_list[1].args[1]
        self.assertIn("submitted_at=is.null", query)
        self.assertIn("expires_at=gt.", query)
        self.assertIn("select=id,question,options", query)
        self.assertNotIn("correct_option", query)
        quota.assert_called_once_with("verified-jwt", "assessments", consume=False)
        rate_limit.assert_not_called()
        ai.assert_not_called()

    def test_incomplete_session_is_rejected_before_reusing_questions_or_consuming_quota(self):
        incomplete = {**SESSION, "status": "started"}
        with patch("api.index._authenticated_user", return_value=(USER, "verified-jwt")), \
             patch("api.index._service_key", return_value="server-key"), \
             patch("api.index._service_rows", return_value=[incomplete]) as rows, \
             patch("api.index._free_tier_quota") as quota, \
             patch("api.index._enforce_rate_limits") as rate_limit, \
             patch("api.index._ai") as ai:
            response = self.client.post(
                "/api/assessment/generate", headers=self.headers, json=self.body
            )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(rows.call_count, 1)
        quota.assert_not_called()
        rate_limit.assert_not_called()
        ai.assert_not_called()

    def test_new_generation_requires_provider_before_consuming_assessment_quota(self):
        with patch("api.index._authenticated_user", return_value=(USER, "verified-jwt")), \
             patch("api.index._service_key", return_value="server-key"), \
             patch("api.index._service_rows", side_effect=[[SESSION], []]), \
             patch("api.index._enforce_rate_limits"), \
             patch("api.index._ai", return_value=type("AI", (), {"client": None})()), \
             patch("api.index._free_tier_quota") as quota:
            response = self.client.post(
                "/api/assessment/generate", headers=self.headers, json=self.body
            )
        self.assertEqual(response.status_code, 503)
        quota.assert_not_called()


if __name__ == "__main__":
    unittest.main()

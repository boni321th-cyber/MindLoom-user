import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.index import app


USER = {"id": "11111111-1111-1111-1111-111111111111"}
QUESTION_ID = "33333333-3333-3333-3333-333333333333"
QUESTION = {
    "id": QUESTION_ID,
    "student_id": USER["id"],
    "session_id": "22222222-2222-2222-2222-222222222222",
    "subject": "physics",
    "topic_key": "newton-laws",
    "skill_key": "force",
    "correct_option": "B",
    "explanation": "A net force changes an object's motion.",
    "error_code": "reasoning",
    "difficulty": "beginner",
    "expires_at": "2099-01-01T00:00:00+00:00",
    "submitted_at": None,
}


class AssessmentSubmissionFeedbackTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.headers = {"Authorization": "Bearer verified-jwt"}

    def test_saved_grade_is_returned_when_secondary_activity_logging_fails(self):
        def sb_request(path, token, **kwargs):
            if path == "/rest/v1/rpc/record_assessment_result":
                return ({
                    "attempts_total": 1,
                    "correct_total": 1,
                    "mastery_score": 100,
                }, None)
            if path == "/rest/v1/activity_events":
                raise RuntimeError("analytics database unavailable")
            self.fail(f"Unexpected Supabase path: {path}")

        with patch("api.index._authenticated_user", return_value=(USER, "verified-jwt")), \
             patch("api.index._service_rows", return_value=[QUESTION]), \
             patch("api.index._sb_request", side_effect=sb_request):
            response = self.client.post(
                "/api/assessment/submit",
                headers=self.headers,
                json={"question_id": QUESTION_ID, "selected_option": "B"},
            )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["ok"])
        self.assertTrue(data["is_correct"])
        self.assertEqual(data["explanation"], QUESTION["explanation"])
        self.assertEqual(data["mastery"]["mastery_score"], 100)
        self.assertFalse(data["activity_recorded"])

    def test_concurrent_duplicate_submission_returns_conflict_without_activity_event(self):
        def sb_request(path, token, **kwargs):
            if path == "/rest/v1/rpc/record_assessment_result":
                return ({"already_submitted": True}, None)
            self.fail(f"Unexpected Supabase path: {path}")

        with patch("api.index._authenticated_user", return_value=(USER, "verified-jwt")), \
             patch("api.index._service_rows", return_value=[QUESTION]), \
             patch("api.index._sb_request", side_effect=sb_request) as request:
            response = self.client.post(
                "/api/assessment/submit",
                headers=self.headers,
                json={"question_id": QUESTION_ID, "selected_option": "B"},
            )

        self.assertEqual(response.status_code, 409)
        self.assertIn("আগেই জমা", response.json()["detail"])
        self.assertEqual(request.call_count, 1)


if __name__ == "__main__":
    unittest.main()

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import api.index as api


class RenderApiCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app)

    def test_lesson_request_accepts_global_subjects(self):
        self.assertEqual(
            api.LessonRequest(question="Explain gravity", subject="general").subject,
            "general",
        )
        self.assertEqual(
            api.LessonRequest(question="Explain ecosystems", subject="science").subject,
            "science",
        )

    def test_legacy_progress_endpoint_maps_roadmap_to_workspace_contract(self):
        roadmap = {
            "sessions": [
                {"id": "s1", "subject": "physics", "topic_key": "gravity", "status": "completed"}
            ],
            "mastery": [
                {"subject": "physics", "skill_key": "gravity", "mastery_score": 80}
            ],
            "recurring_errors": [
                {"subject": "physics", "skill_key": "gravity", "error_code": "unit", "occurrences": 2}
            ],
            "recommendations": [
                {"subject": "physics", "skill_key": "gravity", "recommendation_type": "review"}
            ],
            "summary": {
                "sessions_total": 1,
                "sessions_completed": 1,
                "skills_tracked": 1,
                "attempts_total": 2,
            },
        }
        with patch("api.index._verified_student", return_value={"id": "student-1"}):
            with patch("api.index._load_roadmap", return_value=roadmap):
                response = self.client.get(
                    "/api/progress",
                    headers={"Authorization": "Bearer test-token"},
                )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(
            payload["stats"],
            {"sessions": 1, "completed": 1, "completion_rate": 100.0, "skills_tracked": 1},
        )
        self.assertEqual(payload["sessions"][0]["topic_title"], "gravity")
        self.assertEqual(payload["mastery"][0]["mastery_score"], 80)
        self.assertEqual(payload["weaknesses"][0]["error_code"], "unit")
        self.assertEqual(payload["recommendations"][0]["recommendation_type"], "review")


if __name__ == "__main__":
    unittest.main()

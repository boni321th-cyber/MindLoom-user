from fastapi.testclient import TestClient

import api.index as api


def test_lesson_request_accepts_global_subjects():
    assert api.LessonRequest(question="Explain gravity", subject="general").subject == "general"
    assert api.LessonRequest(question="Explain ecosystems", subject="science").subject == "science"


def test_legacy_progress_endpoint_maps_roadmap_to_workspace_contract(monkeypatch):
    monkeypatch.setattr(api, "_verified_student", lambda authorization: {"id": "student-1"})
    monkeypatch.setattr(api, "_load_roadmap", lambda student_id: {
        "sessions": [{"id": "s1", "subject": "physics", "topic_key": "gravity", "status": "completed"}],
        "mastery": [{"subject": "physics", "skill_key": "gravity", "mastery_score": 80}],
        "recurring_errors": [{"subject": "physics", "skill_key": "gravity", "error_code": "unit", "occurrences": 2}],
        "recommendations": [{"subject": "physics", "skill_key": "gravity", "recommendation_type": "review"}],
        "summary": {"sessions_total": 1, "sessions_completed": 1, "skills_tracked": 1, "attempts_total": 2},
    })
    response = TestClient(api.app).get("/api/progress", headers={"Authorization": "Bearer test-token"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["stats"] == {"sessions": 1, "completed": 1, "completion_rate": 100.0, "skills_tracked": 1}
    assert payload["sessions"][0]["topic_title"] == "gravity"
    assert payload["mastery"][0]["mastery_score"] == 80
    assert payload["weaknesses"][0]["error_code"] == "unit"
    assert payload["recommendations"][0]["recommendation_type"] == "review"

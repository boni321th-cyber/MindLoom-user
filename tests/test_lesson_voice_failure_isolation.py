import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import index


class LessonVoiceFailureIsolationTests(unittest.TestCase):
    def test_voice_provider_failure_does_not_destroy_generated_lesson(self):
        lesson = {
            "ok": True,
            "lesson": {
                "title": "A lesson that remains readable",
                "steps": [{
                    "say": "The lesson text remains available.",
                    "draw": {"type": "text", "content": "Core idea"},
                    "sequence": [{
                        "write": "Core idea",
                        "pronounce": "কোর আইডিয়া",
                        "explain": "এটি পাঠের মূল ধারণা।",
                    }],
                }] * 3,
            },
        }

        class FailedVoice:
            def generate_voice_with_alignment(self, text, language):
                return None

        client = TestClient(index.app)
        with patch.object(index, "_authenticated_user",
                          return_value=({"id": "11111111-1111-4111-8111-111111111111"}, "verified-test-token")), \
             patch.object(index, "_enforce_rate_limits"), \
             patch.object(index, "_create_lesson", return_value=lesson), \
             patch.object(index, "_voice_engine", return_value=FailedVoice()):
            lesson_response = client.post("/api/lesson", json={"question": "Explain the core idea"})
            voice_response = client.post(
                "/api/lesson/voice",
                json={"text": "কোর আইডিয়া", "language": "bengali"},
                headers={"Authorization": "Bearer verified-test-token"},
            )

        self.assertEqual(lesson_response.status_code, 200)
        self.assertEqual(lesson_response.json()["lesson"]["steps"][0]["draw"]["content"], "Core idea")
        self.assertEqual(voice_response.status_code, 503)
        detail = voice_response.json()["detail"]
        self.assertIn("লেখা পড়া যাবে", detail["message"])
        self.assertEqual(detail["reason"], "voice_provider_error")


if __name__ == "__main__":
    unittest.main()

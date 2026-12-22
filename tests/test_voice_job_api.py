import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import index


class VoiceJobApiTests(unittest.TestCase):
    def test_long_voice_request_returns_job_then_completed_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "voice.mp3"
            audio.write_bytes(b"ID3-test-audio")

            class Engine:
                last_provider = "piper"
                last_model = "bn_BD-google-medium"
                last_error = None

                def generate_voice_with_alignment(self, text, language):
                    return audio, [{
                        "text": "হ্যালো", "offset": 0, "duration": 100,
                        "source_start": 0, "source_end": 5,
                    }], True

            client = TestClient(index.app)
            with patch.object(index, "_enforce_rate_limits"), patch.object(index, "_voice_engine", return_value=Engine()):
                queued = client.post("/api/lesson/voice/jobs", json={
                    "text": "বাংলা পাঠের বাক্য। " * 80, "language": "bengali",
                })
                self.assertEqual(queued.status_code, 202)
                job_id = queued.json()["job_id"]
                self.assertEqual(queued.json()["status"], "queued")
                completed = client.get(f"/api/lesson/voice/jobs/{job_id}")

        self.assertEqual(completed.status_code, 200)
        self.assertTrue(completed.json()["ok"])
        self.assertEqual(completed.json()["voice_provider"], "piper")
        self.assertEqual(completed.json()["voice_model"], "bn_BD-google-medium")
        self.assertEqual(len(completed.json()["word_boundaries"]), 1)

    def test_failed_voice_job_returns_safe_error(self):
        class Engine:
            last_error = "provider offline"

            def generate_voice_with_alignment(self, text, language):
                return None

        client = TestClient(index.app)
        with patch.object(index, "_enforce_rate_limits"), patch.object(index, "_voice_engine", return_value=Engine()):
            queued = client.post("/api/lesson/voice/jobs", json={
                "text": "বাংলা পাঠের বাক্য। " * 80, "language": "bengali",
            })
            self.assertEqual(queued.status_code, 202)
            failed = client.get(f"/api/lesson/voice/jobs/{queued.json()['job_id']}")

        self.assertEqual(failed.status_code, 503)
        self.assertEqual(failed.json()["detail"]["reason"], "voice_provider_unreachable")

    def test_unknown_voice_job_is_not_found(self):
        client = TestClient(index.app)
        response = client.get("/api/lesson/voice/jobs/00000000-0000-0000-0000-000000000000")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()

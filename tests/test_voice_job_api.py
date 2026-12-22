import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import index


def fake_voice_job_store():
    rows = {}

    def request(path, token, *, method="GET", body=None, service=False, prefer=None):
        if method == "DELETE":
            return None, None
        if method == "POST":
            row = dict(body or {})
            rows[row["id"]] = row
            return None, None
        if method == "PATCH":
            job_id = path.split("id=eq.", 1)[1].split("&", 1)[0]
            rows.setdefault(job_id, {}).update(body or {})
            return None, None
        if method == "GET":
            job_id = path.split("id=eq.", 1)[1].split("&", 1)[0]
            row = rows.get(job_id)
            return ([dict(row)] if row else []), None
        raise AssertionError(f"Unexpected voice job store method: {method}")

    return request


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
            with patch.object(index, "_enforce_rate_limits"), \
                 patch.object(index, "_voice_engine", return_value=Engine()), \
                 patch.object(index, "_sb_request", side_effect=fake_voice_job_store()):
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
            last_error = "network offline"

            def generate_voice_with_alignment(self, text, language):
                return None

        client = TestClient(index.app)
        with patch.object(index, "_enforce_rate_limits"), \
             patch.object(index, "_voice_engine", return_value=Engine()), \
             patch.object(index, "_sb_request", side_effect=fake_voice_job_store()):
            queued = client.post("/api/lesson/voice/jobs", json={
                "text": "বাংলা পাঠের বাক্য। " * 80, "language": "bengali",
            })
            self.assertEqual(queued.status_code, 202)
            failed = client.get(f"/api/lesson/voice/jobs/{queued.json()['job_id']}")

        self.assertEqual(failed.status_code, 503)
        self.assertEqual(failed.json()["detail"]["reason"], "voice_provider_unreachable")

    def test_processing_job_poll_returns_accepted_without_audio(self):
        client = TestClient(index.app)
        job_id = "00000000-0000-0000-0000-000000000001"
        with patch.object(index, "_get_voice_job", return_value={"status": "processing"}):
            response = client.get(f"/api/lesson/voice/jobs/{job_id}")
        self.assertEqual(response.status_code, 202)
        self.assertEqual(response.json(), {"ok": True, "job_id": job_id, "status": "processing"})

    def test_worker_persists_processing_then_completed_transitions(self):
        audio = Path(tempfile.gettempdir()) / "mindloom-job-transition.mp3"
        audio.write_bytes(b"ID3-transition-audio")

        class Engine:
            last_provider = "piper"
            last_model = "bn_BD-google-medium"
            last_error = None

            def generate_voice_with_alignment(self, text, language):
                return audio, [], True

        transitions = []
        with patch.object(index, "_update_voice_job",
                          side_effect=lambda job_id, values: transitions.append(dict(values))):
            with patch.object(index, "_voice_engine", return_value=Engine()):
                with patch.object(index, "_voice_result_payload",
                                  return_value={"ok": True, "audio_base64": "YXVkaW8="}):
                    index._run_voice_job("job-transition", "বাংলা পাঠ", "bengali")

        self.assertEqual([item["status"] for item in transitions], ["processing", "completed"])
        self.assertTrue(transitions[-1]["result"]["ok"])
        self.assertIsNone(transitions[-1]["error"])
        audio.unlink(missing_ok=True)

    def test_unknown_voice_job_is_not_found(self):
        client = TestClient(index.app)
        with patch.object(index, "_sb_request", return_value=([], None)):
            response = client.get("/api/lesson/voice/jobs/00000000-0000-0000-0000-000000000000")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()

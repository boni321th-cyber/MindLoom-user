import base64
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import index as api


class StubAlignedVoice:
    def __init__(self, result=None, last_error=None):
        self.result = result
        self.last_error = last_error

    def generate_voice_with_alignment(self, text, language):
        return self.result


class LessonVoiceRouteTests(unittest.TestCase):
    def test_lesson_voice_returns_audio_and_provider_timestamps(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = b"\xff\xfb\x90\x64" + bytes(413)
            path = Path(directory) / "lesson.mp3"
            path.write_bytes(audio)
            engine = StubAlignedVoice((
                path,
                [{"text": "বাংলা", "offset": 0, "duration": 2_000_000,
                  "source_start": 0, "source_end": 5}],
                True,
            ))
            with patch.object(api, "_voice", return_value=engine):
                response = TestClient(api.app).post(
                    "/api/lesson/voice",
                    json={"text": "বাংলা", "language": "bengali"},
                )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(base64.b64decode(payload["audio_base64"]), audio)
        self.assertEqual(payload["audio_mime"], "audio/mpeg")
        self.assertTrue(payload["alignment_complete"])
        self.assertEqual(payload["word_boundaries"][0]["start"], 0)
        self.assertEqual(payload["word_boundaries"][0]["end"], 0.2)
        self.assertEqual(payload["word_boundaries"][0]["source_start"], 0)
        self.assertEqual(payload["voice_locale"], "bn-BD")

    def test_provider_timeout_is_reported_as_unavailable_not_fake_audio(self):
        engine = StubAlignedVoice(result=None, last_error="voice_generation_timeout")
        with patch.object(api, "_voice", return_value=engine):
            response = TestClient(api.app).post(
                "/api/lesson/voice",
                json={"text": "A longer lesson", "language": "english"},
            )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["detail"]["reason"], "voice_generation_timeout")
        self.assertNotIn("audio_base64", response.json())

    def test_invalid_language_is_rejected_before_provider_call(self):
        engine = StubAlignedVoice(result=None, last_error="must not be called")
        with patch.object(api, "_voice", return_value=engine):
            response = TestClient(api.app).post(
                "/api/lesson/voice",
                json={"text": "Hello", "language": "unknown"},
            )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()

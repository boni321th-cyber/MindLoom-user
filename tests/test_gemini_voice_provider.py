import hashlib
import io
import os
import tempfile
import unittest
import wave
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src.engines.voice_engine import VoiceEngine


class GeminiVoiceProviderTests(unittest.TestCase):
    def test_bengali_settings_select_a_teacher_style_and_supported_model(self):
        with patch.dict(os.environ, {}, clear=True):
            model, voice, location, style = VoiceEngine.gemini_tts_settings("bn-BD")
        self.assertEqual(model, "gemini-3.8-flash-tts")
        self.assertEqual(voice, "Kore")
        self.assertEqual(location, "global")
        self.assertIn("Bangladeshi Bengali", style)
        self.assertIn("moderately-slow pace", style)

    def test_invalid_model_is_replaced_with_supported_default(self):
        with patch.dict(os.environ, {"MINDLOOM_GEMINI_TTS_MODEL": "retired-model"}):
            model, _, _, _ = VoiceEngine.gemini_tts_settings("English")
        self.assertEqual(model, "gemini-3.8-flash-lite-tts")

    def test_flash_tts_request_uses_documented_audio_schema(self):
        audio_buffer = io.BytesIO()
        with wave.open(audio_buffer, "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(24000)
            output.writeframes(b"\\0\\0" * 480)
        audio_bytes = audio_buffer.getvalue()
        fake_client = Mock()
        fake_client.models.generate_content.return_value = SimpleNamespace(
            candidates=[SimpleNamespace(
                content=SimpleNamespace(parts=[SimpleNamespace(
                    inline_data=SimpleNamespace(data=audio_bytes)
                )])
            )]
        )
        with patch.dict(os.environ, {
            "GOOGLE_CLOUD_PROJECT": "mindloom-test-project",
            "GOOGLE_CLOUD_LOCATION": "global",
            "MINDLOOM_GEMINI_TTS_VOICE": "Kore",
        }, clear=True), patch("google.genai.Client", return_value=fake_client):
            with tempfile.TemporaryDirectory() as folder:
                engine = VoiceEngine(folder)
                path, boundaries, complete = engine._generate_gemini_tts(
                    "আজ আমরা ধাপে ধাপে শিখব।", "bn-BD"
                )
                self.assertTrue(path.is_file())
                self.assertEqual(path.read_bytes(), audio_bytes)
                self.assertEqual(boundaries, [])
                self.assertFalse(complete)
                self.assertEqual(engine.last_model, "gemini-3.8-flash-tts")
        kwargs = fake_client.models.generate_content.call_args.kwargs
        self.assertEqual(kwargs["model"], "gemini-3.8-flash-tts")
        self.assertEqual(kwargs["config"]["response_modalities"], ["AUDIO"])
        self.assertEqual(kwargs["config"]["speech_config"]["voice_config"]["voice"], "Kore")
        self.assertIn("Bangladeshi Bengali", kwargs["contents"][0]["parts"][0]["speech_metadata"]["style"])
    def test_valid_cached_wav_is_returned_without_loading_cloud_sdk(self):
        text = "আজ আমরা ধাপে ধাপে শিখব।"
        lang = "bn-BD"
        settings = {
            "GOOGLE_CLOUD_PROJECT": "mindloom-test-project",
            "GOOGLE_CLOUD_LOCATION": "global",
            "MINDLOOM_GEMINI_TTS_MODEL": "gemini-3.8-flash-lite-tts",
            "MINDLOOM_GEMINI_TTS_VOICE": "Kore",
            "MINDLOOM_GEMINI_TTS_STYLE": "Warm Bangladeshi Bengali teacher voice.",
        }
        with patch.dict(os.environ, settings, clear=True), tempfile.TemporaryDirectory() as folder:
            model, voice, location, style = VoiceEngine.gemini_tts_settings(lang)
            identity = "\0".join((text, lang, model, voice, location, style))
            key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
            cached_path = os.path.join(folder, key + ".wav")
            with wave.open(cached_path, "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(24000)
                output.writeframes(b"\0\0" * 240)
            engine = VoiceEngine(folder)
            path, boundaries, complete = engine._generate_gemini_tts(text, lang)
            self.assertEqual(path, __import__("pathlib").Path(cached_path))
            self.assertEqual(boundaries, [])
            self.assertFalse(complete)
            self.assertEqual(engine.last_provider, "google-gemini-tts")

    def test_missing_google_project_fails_before_provider_initialization(self):
        with patch.dict(os.environ, {"GOOGLE_CLOUD_PROJECT": ""}, clear=True):
            with tempfile.TemporaryDirectory() as folder:
                engine = VoiceEngine(folder)
                with self.assertRaisesRegex(RuntimeError, "google_cloud_project_missing"):
                    engine._generate_gemini_tts("Hello", "en-US")


if __name__ == "__main__":
    unittest.main()

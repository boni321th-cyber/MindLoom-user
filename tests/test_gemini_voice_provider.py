import hashlib
import os
import tempfile
import unittest
import wave
from unittest.mock import patch

from src.engines.voice_engine import VoiceEngine


class GeminiVoiceProviderTests(unittest.TestCase):
    def test_bengali_settings_select_a_teacher_style_and_supported_model(self):
        with patch.dict(os.environ, {}, clear=True):
            model, voice, location, style = VoiceEngine.gemini_tts_settings("bn-BD")
        self.assertEqual(model, "gemini-3.8-flash-lite-tts")
        self.assertEqual(voice, "Kore")
        self.assertEqual(location, "global")
        self.assertIn("Bangladeshi Bengali", style)
        self.assertIn("moderately-slow pace", style)

    def test_invalid_model_is_replaced_with_supported_default(self):
        with patch.dict(os.environ, {"MINDLOOM_GEMINI_TTS_MODEL": "retired-model"}):
            model, _, _, _ = VoiceEngine.gemini_tts_settings("English")
        self.assertEqual(model, "gemini-3.8-flash-lite-tts")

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

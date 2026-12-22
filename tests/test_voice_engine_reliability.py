import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.engines.voice_engine import VoiceEngine


class VoiceEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.engine = VoiceEngine(self.temp.name, timeout=2)

    def tearDown(self):
        self.temp.cleanup()

    def test_empty_text_is_rejected(self):
        self.assertIsNone(self.engine.generate_voice("   "))
        self.assertEqual(self.engine.last_error, "empty_text")

    def test_bengali_and_english_voice_selection(self):
        self.assertEqual(self.engine.voices["bengali"], "bn-BD-NabanitaNeural")
        self.assertEqual(self.engine.voices["english"], "en-US-AriaNeural")

    def test_prepare_text(self):
        self.assertIn("সমান", self.engine.prepare_text("x = 2"))
        self.assertEqual(self.engine.prepare_text("  বিয়োগ  "), "বিয়োগ")

    def test_cache_key_uses_sha256_and_returns_cached_audio(self):
        fake = Path(self.temp.name) / "fake.mp3"
        fake.write_bytes(b"ID3-fake-audio")
        with patch.object(self.engine, "_generate", side_effect=lambda text, voice, path: path.write_bytes(b"ID3-fake-audio")) as generate:
            first = self.engine.generate_voice("Hello", "english")
            second = self.engine.generate_voice("Hello", "english")
        self.assertEqual(first, second)
        self.assertEqual(first.suffix, ".mp3")
        self.assertEqual(first.stat().st_size, len(b"ID3-fake-audio"))
        generate.assert_called_once()

    def test_provider_failure_is_reported_and_not_cached(self):
        with patch.object(self.engine, "_generate", side_effect=RuntimeError("provider offline")):
            self.assertIsNone(self.engine.generate_voice("Hello", "english"))
        self.assertIn("provider offline", self.engine.last_error)
        self.assertEqual(list(Path(self.temp.name).glob("*.mp3")), [])


    def test_missing_bangla_voice_retries_supported_alternate(self):
        calls = []
        def synthesize(text, voice, destination):
            calls.append(voice)
            if voice == "bn-BD-NabanitaNeural":
                raise RuntimeError("Voice not found")
            destination.write_bytes(b"ID3-fallback")
            return [
                {"text": "প্রথমে", "offset": 0, "duration": 10},
                {"text": "কারণটি", "offset": 10, "duration": 10},
                {"text": "বুঝি।", "offset": 20, "duration": 10},
            ]
        with patch.object(self.engine, "_generate_with_alignment", side_effect=synthesize):
            result = self.engine.generate_voice_with_alignment("প্রথমে কারণটি বুঝি।", "bengali")
        self.assertIsNotNone(result)
        self.assertEqual(calls, ["bn-BD-NabanitaNeural", "bn-BD-PradeepNeural"])
        self.assertEqual(self.engine.last_voice, "bn-BD-PradeepNeural")
        self.assertIsNone(self.engine.last_error_code)

    def test_voice_not_found_is_classified_without_exposing_provider_message(self):
        self.assertEqual(
            self.engine._error_code(RuntimeError("Voice not found: bn-BD-NabanitaNeural")),
            "voice_not_found",
        )

    def test_language_aliases(self):
        with patch.object(self.engine, "_generate", side_effect=lambda text, voice, path: path.write_bytes(b"audio")) as generate:
            self.engine.generate_voice("হ্যালো", "বাংলা")
        self.assertEqual(generate.call_args.args[1], "bn-BD-NabanitaNeural")


if __name__ == "__main__":
    unittest.main()

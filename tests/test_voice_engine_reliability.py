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

    def test_language_aliases(self):
        with patch.object(self.engine, "_generate", side_effect=lambda text, voice, path: path.write_bytes(b"audio")) as generate:
            self.engine.generate_voice("হ্যালো", "বাংলা")
        self.assertEqual(generate.call_args.args[1], "bn-BD-NabanitaNeural")


    def test_english_math_symbols_use_english_pronunciation(self):
        with patch.object(self.engine, "_generate",
                          side_effect=lambda text, voice, path: path.write_bytes(b"ID3-audio")) as generate:
            self.engine.generate_voice("x = 2", "english")
        self.assertIn("equals", generate.call_args.args[0])
        self.assertNotIn("সমান", generate.call_args.args[0])
        self.assertEqual(generate.call_args.args[1], "en-US-AriaNeural")

    def test_provider_metadata_is_set_for_edge_tts_fallback(self):
        with patch.object(self.engine, "_generate_with_alignment",
                          side_effect=lambda text, voice, path: (path.write_bytes(b"ID3-audio") and
                          [{"text": "Hello", "offset": 0, "duration": 100}])):
            generated = self.engine.generate_voice_with_alignment("Hello", "english")
        self.assertIsNotNone(generated)
        self.assertEqual(self.engine.last_provider, "edge-tts")
        self.assertEqual(self.engine.last_model, "en-US-AriaNeural")

    def test_provider_metadata_is_reset_when_text_is_empty(self):
        self.engine.last_provider = "piper"
        self.engine.last_model = "bn_BD-google-medium"
        self.assertIsNone(self.engine.generate_voice_with_alignment(" ", "bengali"))
        self.assertIsNone(self.engine.last_provider)
        self.assertIsNone(self.engine.last_model)


    def test_piper_provider_metadata_is_reported_on_success(self):
        audio = Path(self.temp.name) / "piper.mp3"
        audio.write_bytes(b"ID3-piper-audio")
        with patch.object(self.engine, "_generate_piper_with_alignment",
                          return_value=(audio, [{"text": "হ্যালো", "offset": 0,
                                                 "duration": 100}], True)):
            generated = self.engine.generate_voice_with_alignment("হ্যালো", "bengali")
        self.assertIsNotNone(generated)
        self.assertEqual(self.engine.last_provider, "piper")
        self.assertEqual(self.engine.last_model, "bn_BD-google-medium")



    def test_long_bengali_narration_uses_chunked_edge_and_global_timestamps(self):
        import re
        import wave

        audio = Path(self.temp.name) / "piper-chunk.wav"

        def fake_piper_chunk(text):
            words = list(re.finditer(r"\S+", text))
            frames = max(1, len(words) * 2400)
            with wave.open(str(audio), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(24000)
                output.writeframes(bytes(frames * 2))
            boundaries = [
                {"text": match.group(), "offset": index * 1_000_000,
                 "duration": 800_000, "source_start": match.start(), "source_end": match.end()}
                for index, match in enumerate(words)
            ]
            return audio, boundaries, True

        long_text = "বাংলা পাঠের বাক্য। " * 70
        direct_piper_path = Path(self.temp.name) / "direct-merged-piper.mp3"
        with patch.dict("os.environ", {
            "PIPER_MAX_TEXT_CHARS": "200",
            "PIPER_CHUNK_CHARS": "250",
        }), patch.object(self.engine, "_generate_piper_with_alignment",
                         side_effect=fake_piper_chunk):
            try:
                self.engine._generate_chunked_piper_with_alignment(long_text, direct_piper_path)
            except Exception as exc:
                self.fail(f"chunked Piper helper failed: {type(exc).__name__}: {exc}")

        def fake_edge_chunk(text, voice, destination):
            Path(destination).write_bytes(b"edge-chunked-audio" * 20)
            words = list(re.finditer(r"\\S+", text))
            return [
                {"text": match.group(), "offset": index * 1_000_000,
                 "duration": 800_000}
                for index, match in enumerate(words)
            ]

        with patch.dict("os.environ", {
            "PIPER_MAX_TEXT_CHARS": "200",
            "EDGE_TTS_CHUNK_CHARS": "250",
        }), patch.object(self.engine, "_generate_piper_with_alignment",
                         side_effect=fake_piper_chunk) as piper, \
             patch.object(self.engine, "_generate_chunked_piper_with_alignment") as piper_chunked, \
             patch.object(self.engine, "_generate_chunked_edge_with_alignment",
                          side_effect=fake_edge_chunk) as edge_chunked:
            generated = self.engine.generate_voice_with_alignment(long_text, "bengali")

        self.assertIsNotNone(generated, self.engine.last_error)
        piper.assert_not_called()
        piper_chunked.assert_not_called()
        edge_chunked.assert_called_once()
        self.assertEqual(self.engine.last_provider, "edge-tts")
        self.assertEqual(self.engine.last_model, self.engine._language_voice("bengali"))
        audio_path, boundaries, complete = generated
        self.assertGreater(audio_path.stat().st_size, 100)
        self.assertTrue(complete)
        self.assertEqual(len(boundaries), len(long_text.strip().split()))
        self.assertEqual(boundaries, sorted(boundaries, key=lambda item: item["offset"]))
        self.assertTrue(all(item["source_start"] is not None and item["source_end"] > item["source_start"]
                            for item in boundaries))

        # Independently decode the real chunked-Piper helper output; provider
        # selection above intentionally uses Edge for complete browser word events.
        import miniaudio
        merged_info = miniaudio.get_file_info(str(direct_piper_path))
        self.assertGreater(merged_info.sample_rate, 0)
        self.assertGreater(merged_info.nchannels, 0)
        merged = miniaudio.decode_file(
            str(direct_piper_path), output_format=miniaudio.SampleFormat.SIGNED16,
            nchannels=1, sample_rate=24000,
        )
        self.assertEqual(merged.sample_rate, 24000)
        self.assertEqual(merged.nchannels, 1)
        self.assertGreater(len(merged.samples), 24000)
        self.assertGreater(merged.duration, 1.0)

        # Chunk-local timestamps must be translated to the cumulative audio timeline.
        self.assertGreater(boundaries[-1]["offset"], boundaries[0]["offset"])
        self.assertTrue(all(
            right["offset"] >= left["offset"]
            for left, right in zip(boundaries, boundaries[1:])
        ))


if __name__ == "__main__":
    unittest.main()

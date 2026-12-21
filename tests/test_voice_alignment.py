import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from src.engines.voice_engine import VoiceEngine
from api.index import _utf16_code_unit_offset


class FakeCommunicate:
    def __init__(self, text, voice, **kwargs):
        self.text, self.voice, self.kwargs = text, voice, kwargs

    async def stream(self):
        yield {"type": "audio", "data": b"ID3-fake"}
        yield {"type": "WordBoundary", "offset": 0, "duration": 4_000_000, "text": "প্রথমে"}
        yield {"type": "WordBoundary", "offset": 4_000_000, "duration": 3_000_000, "text": "কারণটি"}
        yield {"type": "WordBoundary", "offset": 7_000_000, "duration": 5_000_000, "text": "বুঝি।"}


class VoiceAlignmentTests(unittest.TestCase):
    def test_python_codepoint_offsets_convert_to_browser_utf16_offsets(self):
        source = "A😀বাংলা"
        self.assertEqual(_utf16_code_unit_offset(source, 0), 0)
        self.assertEqual(_utf16_code_unit_offset(source, 2), 3)
        self.assertEqual(_utf16_code_unit_offset(source, 3), 4)
        self.assertIsNone(_utf16_code_unit_offset(source, -1))
        self.assertIsNone(_utf16_code_unit_offset(source, len(source) + 1))
    def test_stream_uses_word_boundary_mode_and_writes_audio(self):
        fake_module = types.SimpleNamespace(Communicate=FakeCommunicate)
        with tempfile.TemporaryDirectory() as root:
            destination = Path(root) / "lesson.mp3"
            engine = VoiceEngine(root)
            with patch.dict(sys.modules, {"edge_tts": fake_module}):
                boundaries = engine._generate_with_alignment("প্রথমে কারণটি বুঝি।", "bn-BD-NabanitaNeural", destination)
            self.assertEqual(destination.read_bytes(), b"ID3-fake")
            self.assertEqual([item["text"] for item in boundaries], ["প্রথমে", "কারণটি", "বুঝি।"])

    def test_bengali_boundaries_map_to_exact_source_spans(self):
        source = "প্রথমে কারণটি বুঝি।"
        raw = [
            {"text": "প্রথমে", "offset": 0, "duration": 10},
            {"text": "কারণটি", "offset": 10, "duration": 10},
            {"text": "বুঝি।", "offset": 20, "duration": 10},
        ]
        mapped, complete = VoiceEngine._map_word_boundaries(source, raw)
        self.assertTrue(complete)
        self.assertEqual([(item["source_start"], item["source_end"]) for item in mapped], [(0, 6), (7, 13), (14, 19)])

    def test_unmatched_provider_word_has_no_fabricated_source_span(self):
        mapped, complete = VoiceEngine._map_word_boundaries("x = 2", [
            {"text": "x", "offset": 0, "duration": 10},
            {"text": "সমান", "offset": 10, "duration": 10},
            {"text": "2", "offset": 20, "duration": 10},
        ])
        self.assertFalse(complete)
        self.assertIsNone(mapped[1]["source_start"])
        self.assertEqual(mapped[0]["source_start"], 0)
        self.assertEqual(mapped[2]["source_start"], 4)

    def test_audio_and_word_metadata_are_cached_together(self):
        fake_module = types.SimpleNamespace(Communicate=FakeCommunicate)
        with tempfile.TemporaryDirectory() as root:
            engine = VoiceEngine(root)
            with patch.dict(sys.modules, {"edge_tts": fake_module}):
                first = engine.generate_voice_with_alignment("প্রথমে কারণটি বুঝি।", "bengali")
                second = engine.generate_voice_with_alignment("প্রথমে কারণটি বুঝি।", "bengali")
            self.assertIsNotNone(first)
            self.assertEqual(first[0], second[0])
            self.assertTrue(first[2])
            self.assertEqual(first[1], second[1])
            self.assertEqual(len(list(Path(root).glob("*.mp3"))), 1)
            self.assertEqual(len(list(Path(root).glob("*.json"))), 1)

    def test_api_exposes_separate_lesson_voice_route(self):
        from api.index import app
        self.assertIn("/api/lesson/voice", {getattr(route, "path", "") for route in app.routes})


if __name__ == "__main__":
    unittest.main()

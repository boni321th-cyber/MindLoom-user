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

    def test_bengali_vowel_marks_are_preserved_when_matching_provider_words(self):
        self.assertNotEqual(
            VoiceEngine._normalise_word("কলা"),
            VoiceEngine._normalise_word("কুলা"),
        )
        self.assertNotEqual(
            VoiceEngine._normalise_word("বাংলা"),
            VoiceEngine._normalise_word("বাঙলা"),
        )
        mapped, complete = VoiceEngine._map_word_boundaries("কলা কুলা", [
            {"text": "কুলা", "offset": 100, "duration": 50},
        ])
        self.assertFalse(complete)
        self.assertEqual((mapped[0]["source_start"], mapped[0]["source_end"]), (4, 8))

    def test_prepared_math_symbols_keep_exact_original_source_spans(self):
        engine = VoiceEngine(tempfile.mkdtemp())
        source = "x = 2"
        prepared, spans = engine._prepare_text_with_source_spans(source)
        self.assertIn("সমান", prepared)
        raw = [
            {"text": "x", "offset": 0, "duration": 10},
            {"text": "সমান", "offset": 10, "duration": 10},
            {"text": "2", "offset": 20, "duration": 10},
        ]
        mapped, complete = engine._map_prepared_word_boundaries(prepared, spans, raw, source)
        self.assertTrue(complete)
        self.assertEqual(
            [(item["source_start"], item["source_end"]) for item in mapped],
            [(0, 1), (2, 3), (4, 5)],
        )

    def test_english_math_symbols_use_english_speech_and_keep_source_spans(self):
        engine = VoiceEngine(tempfile.mkdtemp())
        prepared, spans = engine._prepare_text_with_source_spans("x = 2", lang="english")
        self.assertIn("equals", prepared)
        self.assertNotIn("সমান", prepared)
        mapped, complete = engine._map_prepared_word_boundaries(prepared, spans, [
            {"text": "x", "offset": 0, "duration": 10},
            {"text": "equals", "offset": 10, "duration": 10},
            {"text": "2", "offset": 20, "duration": 10},
        ])
        self.assertTrue(complete)
        self.assertEqual(
            [(item["source_start"], item["source_end"]) for item in mapped],
            [(0, 1), (2, 3), (4, 5)],
        )

    def test_expanded_speech_for_unspaced_formula_is_not_claimed_exact(self):
        engine = VoiceEngine(tempfile.mkdtemp())
        source = "x=2"
        prepared, spans = engine._prepare_text_with_source_spans(source)
        raw = [
            {"text": "x", "offset": 0, "duration": 10},
            {"text": "সমান", "offset": 10, "duration": 10},
            {"text": "2", "offset": 20, "duration": 10},
        ]
        mapped, complete = engine._map_prepared_word_boundaries(prepared, spans, raw, source)
        self.assertFalse(complete)
        self.assertEqual(
            [(item["source_start"], item["source_end"]) for item in mapped],
            [(0, 1), (1, 2), (2, 3)],
        )

    def test_prepared_boundary_offsets_preserve_leading_source_whitespace(self):
        engine = VoiceEngine(tempfile.mkdtemp())
        source = "  x = 2"
        trimmed = source.strip()
        prepared, spans = engine._prepare_text_with_source_spans(trimmed, source_offset=2)
        raw = [
            {"text": "x", "offset": 0, "duration": 10},
            {"text": "সমান", "offset": 10, "duration": 10},
            {"text": "2", "offset": 20, "duration": 10},
        ]
        mapped, complete = engine._map_prepared_word_boundaries(prepared, spans, raw)
        self.assertTrue(complete)
        self.assertEqual(
            [(item["source_start"], item["source_end"]) for item in mapped],
            [(2, 3), (4, 5), (6, 7)],
        )

    def test_short_bengali_piper_synthesizes_prepared_text_and_maps_operator(self):
        engine = VoiceEngine(tempfile.mkdtemp())
        audio = Path(engine.cache_dir) / "fake.mp3"
        prepared, spans = engine._prepare_text_with_source_spans("x = 2")
        raw = [
            {"text": "x", "offset": 0, "duration": 10},
            {"text": "সমান", "offset": 10, "duration": 10},
            {"text": "2", "offset": 20, "duration": 10},
        ]
        with patch.object(engine, "_generate_piper_with_alignment",
                          return_value=(audio, raw, True)) as synthesize:
            result = engine.generate_voice_with_alignment("x = 2", "bengali")
        self.assertIsNotNone(result)
        synthesize.assert_called_once_with(prepared)
        self.assertTrue(result[2])
        self.assertEqual(
            [(item["source_start"], item["source_end"]) for item in result[1]],
            [(0, 1), (2, 3), (4, 5)],
        )

    def test_incomplete_short_piper_alignment_falls_back_to_edge_for_exact_words(self):
        source = "প্রথমে কারণটি বুঝি।"
        with tempfile.TemporaryDirectory() as root:
            engine = VoiceEngine(root)
            piper_audio = Path(root) / "piper.mp3"
            piper_audio.write_bytes(b"piper-audio")
            piper_boundaries = [
                {"text": "প্রথমে", "offset": 0, "duration": 10},
            ]
            edge_boundaries = [
                {"text": "প্রথমে", "offset": 0, "duration": 10},
                {"text": "কারণটি", "offset": 10, "duration": 10},
                {"text": "বুঝি।", "offset": 20, "duration": 10},
            ]

            def synthesize_edge(text, voice, destination):
                Path(destination).write_bytes(b"edge-audio")
                return edge_boundaries

            with patch.object(
                engine, "_generate_piper_with_alignment",
                return_value=(piper_audio, piper_boundaries, False),
            ), patch.object(
                engine, "_generate_with_alignment", side_effect=synthesize_edge,
            ):
                result = engine.generate_voice_with_alignment(source, "bengali")

            self.assertIsNotNone(result)
            self.assertEqual(result[0].read_bytes(), b"edge-audio")
            self.assertTrue(result[2])
            self.assertEqual(engine.last_provider, "edge-tts")

    def test_piper_incomplete_provider_flag_forces_edge_even_with_full_word_map(self):
        source = "প্রথমে কারণটি বুঝি।"
        complete_boundaries = [
            {"text": "প্রথমে", "offset": 0, "duration": 10},
            {"text": "কারণটি", "offset": 10, "duration": 10},
            {"text": "বুঝি।", "offset": 20, "duration": 10},
        ]
        with tempfile.TemporaryDirectory() as root:
            engine = VoiceEngine(root)
            piper_audio = Path(root) / "piper.mp3"
            piper_audio.write_bytes(b"piper-audio")

            def synthesize_edge(text, voice, destination):
                Path(destination).write_bytes(b"edge-audio")
                return complete_boundaries

            with patch.object(
                engine, "_generate_piper_with_alignment",
                return_value=(piper_audio, complete_boundaries, False),
            ), patch.object(
                engine, "_generate_with_alignment", side_effect=synthesize_edge,
            ) as edge:
                result = engine.generate_voice_with_alignment(source, "bengali")

            self.assertIsNotNone(result)
            self.assertTrue(result[2])
            self.assertEqual(engine.last_provider, "edge-tts")
            edge.assert_called_once()

    def test_incomplete_piper_audio_is_retained_if_edge_fallback_fails(self):
        source = "প্রথমে কারণটি বুঝি।"
        with tempfile.TemporaryDirectory() as root:
            engine = VoiceEngine(root)
            piper_audio = Path(root) / "piper.mp3"
            piper_audio.write_bytes(b"piper-audio")
            piper_boundaries = [
                {"text": "প্রথমে", "offset": 0, "duration": 10},
            ]
            with patch.object(
                engine, "_generate_piper_with_alignment",
                return_value=(piper_audio, piper_boundaries, False),
            ), patch.object(
                engine, "_generate_with_alignment",
                side_effect=RuntimeError("edge_tts_unavailable"),
            ):
                result = engine.generate_voice_with_alignment(source, "bengali")

            self.assertIsNotNone(result)
            self.assertEqual(result[0], piper_audio)
            self.assertFalse(result[2])
            self.assertEqual(engine.last_provider, "piper")
            self.assertIn("edge_tts_fallback_failed", engine.last_error)

    def test_long_bengali_narration_uses_chunked_edge_alignment(self):
        source = "বাংলা " * 170
        tokens = list(__import__("re").finditer(r"\S+", source))
        boundaries = [
            {"text": token.group(), "offset": index * 10_000_000, "duration": 5_000_000}
            for index, token in enumerate(tokens)
        ]
        with tempfile.TemporaryDirectory() as root:
            engine = VoiceEngine(root)

            def synthesize_edge(text, voice, destination):
                Path(destination).write_bytes(b"chunked-edge-audio")
                return boundaries

            with patch.object(engine, "_generate_piper_with_alignment") as piper_short, patch.object(
                engine, "_generate_chunked_piper_with_alignment"
            ) as piper_chunked, patch.object(
                engine, "_generate_chunked_edge_with_alignment", side_effect=synthesize_edge
            ) as edge_chunked:
                result = engine.generate_voice_with_alignment(source, "bengali")

            self.assertIsNotNone(result)
            self.assertTrue(result[2])
            self.assertEqual(engine.last_provider, "edge-tts")
            edge_chunked.assert_called_once()
            piper_short.assert_not_called()
            piper_chunked.assert_not_called()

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

import unittest

from src.engines.speech_plan import (
    PronunciationOverride,
    build_speech_plan,
    detect_language_spans,
)


class SpeechPlanTests(unittest.TestCase):
    def test_detects_bengali_and_english_runs_with_original_offsets(self):
        text = "এখন Linear Equation সমাধান করি"
        spans = detect_language_spans(text)
        self.assertEqual(
            [(span.language, span.text) for span in spans],
            [("bn-BD", "এখন"), ("en", "Linear Equation"), ("bn-BD", "সমাধান করি")],
        )
        for span in spans:
            self.assertEqual(text[span.start:span.end], span.text)

    def test_mixed_script_token_is_not_guessed(self):
        spans = detect_language_spans("Python-এ কাজ")
        self.assertEqual(spans[0].language, "und")
        self.assertEqual(spans[0].confidence, "mixed-script")

    def test_digits_inherit_nearest_language_context(self):
        spans = detect_language_spans("বাংলা 123 তারপর English 456")
        self.assertEqual(spans[0].language, "bn-BD")
        self.assertEqual(spans[1].language, "bn-BD")
        self.assertEqual(spans[-1].language, "en")

    def test_unchanged_text_has_character_source_map(self):
        text = "বাংলা lesson"
        plan = build_speech_plan(text)
        self.assertEqual(plan.spoken_text, text)
        self.assertEqual(len(plan.source_map), len(text))
        self.assertEqual(plan.source_map[0], (0, 1))

    def test_explicit_pronunciation_override_maps_to_original_source_span(self):
        visible = "এটি SQL query"
        start = visible.index("SQL")
        end = start + len("SQL")
        override = PronunciationOverride(start, end, "এস কিউ এল", "technical-term")
        plan = build_speech_plan(
            visible,
            spoken_text="এটি এস কিউ এল query",
            pronunciation_overrides=[override],
        )
        self.assertEqual(plan.spoken_text, "এটি এস কিউ এল query")
        self.assertEqual(plan.source_map[start:start + len("এস কিউ এল")],
                         tuple([(start, end)] * len("এস কিউ এল")))

    def test_transformation_without_source_map_or_override_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "requires_source_map"):
            build_speech_plan("x=2", spoken_text="x সমান 2")

    def test_overlapping_overrides_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "overlap"):
            build_speech_plan(
                "linear equation",
                pronunciation_overrides=[
                    PronunciationOverride(0, 6, "linear", "term"),
                    PronunciationOverride(4, 12, "equation", "term"),
                ],
            )

    def test_invalid_source_map_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "length_mismatch"):
            build_speech_plan("বাংলা", spoken_text="Bangla", source_map=[(0, 1)])

    def test_intent_and_pace_are_validated(self):
        with self.assertRaisesRegex(ValueError, "intent_invalid"):
            build_speech_plan("বাংলা", teaching_intent="teach-chemistry")
        with self.assertRaisesRegex(ValueError, "pace_invalid"):
            build_speech_plan("বাংলা", pace="extreme")


if __name__ == "__main__":
    unittest.main()

import unittest

from benchmarks.voice.validate_corpus import validate_record


class VoiceCorpusValidationTests(unittest.TestCase):
    def _record(self):
        spoken = ("এখন আমরা সমীকরণের ধাপটি বুঝব এবং কেন দুই পাশে একই কাজ করতে হয় তা দেখব। "
                  "প্রতিটি ধাপ মনোযোগ দিয়ে অনুসরণ করো।")
        visible = ("সমীকরণ: 3x + 5 = 20। উভয় পাশ থেকে ৫ বিয়োগ করলে 3x = 15। "
                  "এখন উভয় পাশকে ৩ দিয়ে ভাগ করলে x = 5 পাওয়া যায়। "
                  "যাচাই: 3(5) + 5 = 20, তাই সমাধানটি সঠিক।")
        return {
            "id": "ml-test-record",
            "source_ref_sha256": "a" * 64,
            "source_kind": "mindloom_generated_lesson",
            "source_permission": "project_owned",
            "visible_text": visible,
            "spoken_text": spoken,
            "language_spans": [
                {"start": 0, "end": len(spoken), "language": "bn-BD", "text": spoken}
            ],
            "language_span_method": "test-only structural contract",
            "tags": [],
            "review": {"status": "pending"},
            "provenance": {
                "generator": "MindLoom /api/lesson",
                "api_origin": "http://127.0.0.1:8000",
                "api_version": "1.0",
                "generator_revision": "test-revision",
                "lesson_model": "test-model",
                "generated_at": "2026-12-31T00:00:00+00:00",
                "requested_subject": "mathematics",
                "requested_topic": "linear equations",
                "requested_level": "beginner",
                "routed_subject": "mathematics",
                "engine_execution_status": "completed",
                "engine_names": [],
                "lesson_title": "সমীকরণ",
                "lesson_sha256": "b" * 64,
            },
        }

    def test_visible_board_and_spoken_narration_may_differ(self):
        record = self._record()
        self.assertNotEqual(record["visible_text"], record["spoken_text"])
        self.assertEqual(validate_record(record, 1), [])

    def test_quality_signals_are_optional_but_validated_when_present(self):
        record = self._record()
        self.assertEqual(validate_record(record, 1), [])
        record["quality_signals"] = {
            "status": "review_required",
            "subject": "mathematics",
            "repetition": {"status": "no_exact_repetition_found"},
            "spoken_characters": len(record["spoken_text"]),
            "visible_characters": len(record["visible_text"]),
            "domain_verification": "not_run_without_explicit_structured_claims",
            "original_lesson_mutated": False,
            "warning": "Signals only; human review required.",
        }
        self.assertEqual(validate_record(record, 1), [])

    def test_language_spans_are_aligned_to_spoken_text_not_board_text(self):
        record = self._record()
        record["language_spans"][0]["text"] = record["visible_text"]
        errors = validate_record(record, 1)
        self.assertTrue(any("does not match spoken_text offsets" in error for error in errors))


if __name__ == "__main__":
    unittest.main()

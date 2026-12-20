import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.engines import diagram_lesson


VALID_SPEC = {
    "title": "জলচক্র",
    "intro": "আজ আমরা জলচক্রের প্রধান ধাপগুলো সহজভাবে দেখব।",
    "overview": "চিত্রে দেখো পানি কীভাবে বাষ্প হয়ে মেঘ তৈরি করে।",
    "nodes": [
        {"id": "sea", "label": "সমুদ্র", "icon": "sea"},
        {"id": "vapor", "label": "জলীয় বাষ্প", "icon": "vapor"},
        {"id": "cloud", "label": "মেঘ", "icon": "cloud"},
    ],
    "edges": [
        {"from": "sea", "to": "vapor", "label": "বাষ্পীভবন", "step": 1},
        {"from": "vapor", "to": "cloud", "label": "ঘনীভবন", "step": 2},
    ],
    "steps": [
        {"step": 1, "say": "সূর্যের তাপে সমুদ্রের পানি বাষ্পে পরিণত হয়।"},
        {"step": 2, "say": "জলীয় বাষ্প ঠান্ডা হয়ে মেঘ তৈরি করে।"},
    ],
    "summary": {
        "say": "এই ধাপগুলো মনে রাখলেই জলচক্রের শুরুটা পরিষ্কার হবে।",
        "lines": ["সমুদ্র → বাষ্প", "বাষ্প → মেঘ"],
    },
}


class DiagramReviewReliabilityTests(unittest.TestCase):
    def test_review_failure_is_warned_and_warning_survives_cache(self):
        class StubAI:
            client = object()
            models = ["test-model"]

        with tempfile.TemporaryDirectory() as directory:
            with patch.object(diagram_lesson, "_CACHE", Path(directory)), \
                 patch.object(diagram_lesson, "_call",
                              return_value=json.dumps(VALID_SPEC, ensure_ascii=False)), \
                 patch.object(diagram_lesson, "_review",
                              side_effect=RuntimeError("review service unavailable")):
                first = diagram_lesson.generate_spec(
                    "জলচক্র", "beginner", StubAI(), use_cache=True
                )

            self.assertTrue(first["warnings"])
            self.assertIn("পর্যালোচনা সম্পন্ন হয়নি", first["warnings"][0])

            with patch.object(diagram_lesson, "_CACHE", Path(directory)), \
                 patch.object(diagram_lesson, "_call",
                              side_effect=AssertionError("cache should be used")):
                cached = diagram_lesson.generate_spec(
                    "জলচক্র", "beginner", StubAI(), use_cache=True
                )

            self.assertEqual(cached["warnings"], first["warnings"])

    def test_review_warning_is_visible_in_the_rendered_lesson(self):
        spec = diagram_lesson.validate(VALID_SPEC)
        spec["warnings"] = ["স্বয়ংক্রিয় তথ্য-পর্যালোচনা সম্পন্ন হয়নি; তথ্য যাচাই করা বাকি।"]
        with patch.object(diagram_lesson, "generate_spec", return_value=spec):
            lesson = diagram_lesson.diagram_lesson("জলচক্র", "beginner", ai=object())

        self.assertIsNotNone(lesson)
        self.assertIn("যাচাই বাকি", lesson["steps"][-1]["text"])
        self.assertIn("পুরোপুরি যাচাই করা যায়নি", lesson["steps"][-1]["say"])


if __name__ == "__main__":
    unittest.main()

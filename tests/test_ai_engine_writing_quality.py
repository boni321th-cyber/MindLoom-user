import unittest

from src.ai_engine import AIEngine


class LessonWritingQualityPromptTests(unittest.TestCase):
    def setUp(self):
        self.engine = AIEngine()

    def test_bengali_lesson_prompt_requires_editorial_quality(self):
        _, prompt = self.engine._build_prompt(
            "math", "linear equations", "Bengali", "beginner"
        )
        self.assertIn("PROFESSIONAL WRITING AND EDITORIAL QUALITY", prompt)
        self.assertIn("standard contemporary Bangladesh Bengali", prompt)
        self.assertIn("চলিতভাষা", prompt)
        self.assertIn("natural spoken rhythm", prompt)
        self.assertIn("Never add unsupported claims", prompt)

    def test_reveal_pair_format_is_compact_and_normalizes_to_legacy_objects(self):
        raw = {
            "title": "একটি ছোট উদাহরণ",
            "steps": [
                {
                    "say": "প্রথমে অজানা মানটি বোর্ডে লিখি।",
                    "draw": {"type": "text", "content": "x = 2"},
                    "sequence": [{
                        "write": "x = 2", "pronounce": "এক্স সমান দুই",
                        "explain": "অজানা মানটির মান দুই।",
                        "reveal": [["x", "এক্স"], ["=", "সমান"], ["2", "দুই"]],
                    }],
                },
                {
                    "say": "এবার দ্বিতীয় মানটি একইভাবে লিখি।",
                    "draw": {"type": "text", "content": "y = 3"},
                    "sequence": [{
                        "write": "y = 3", "pronounce": "ওয়াই সমান তিন",
                        "explain": "দ্বিতীয় মানটির মান তিন।",
                        "reveal": [["y", "ওয়াই"], ["=", "সমান"], ["3", "তিন"]],
                    }],
                },
                {
                    "say": "শেষে দুটি মান যোগ করে দেখি।",
                    "draw": {"type": "text", "content": "x + y = 5"},
                    "sequence": [{
                        "write": "x + y = 5", "pronounce": "এক্স যোগ ওয়াই সমান পাঁচ",
                        "explain": "দুটি মানের যোগফল পাঁচ।",
                        "reveal": [["x", "এক্স"], ["+", "যোগ"], ["y", "ওয়াই"], ["=", "সমান"], ["5", "পাঁচ"]],
                    }],
                },
            ],
        }
        lesson = self.engine._normalize(raw)
        self.assertIsNotNone(lesson)
        reveal = lesson["steps"][0]["sequence"][0]["reveal"]
        self.assertEqual(reveal[0], {"write": "x", "spoken": "এক্স"})
        self.assertEqual(reveal[-1], {"write": "2", "spoken": "দুই"})

    def test_writing_quality_does_not_remove_teaching_contract(self):
        _, prompt = self.engine._build_prompt(
            "physics", "speed and velocity", "English", "intermediate"
        )
        self.assertIn("exactly one \"say\", one \"draw\", and one \"sequence\"", prompt)
        self.assertIn("1-2 ordered board units per step", prompt)
        self.assertIn("Join the write values in order with single spaces", prompt)
        self.assertIn("each unit can be written, pronounced and explained naturally", prompt)
        self.assertIn("PROFESSIONAL WRITING AND EDITORIAL QUALITY", prompt)


if __name__ == "__main__":
    unittest.main()

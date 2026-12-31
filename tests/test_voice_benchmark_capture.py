import unittest

from benchmarks.voice.capture_mindloom_lessons import (
    _narration_from_lesson,
    _visible_text_from_lesson,
)


class VoiceBenchmarkCaptureContractTests(unittest.TestCase):
    def test_visible_board_text_is_not_replaced_by_spoken_narration(self):
        # A minimal structural fixture for the extraction contract, not a benchmark sample.
        lesson = {
            "title": "সমীকরণ শেখা",
            "steps": [
                {
                    "say": "প্রথমে সমীকরণের দুই পাশের সমতা বুঝে নিই।",
                    "draw": {"type": "math", "content": "3x + 5 = 20"},
                    "sequence": [
                        {
                            "write": "3x + 5 = 20",
                            "pronounce": "তিন এক্স প্লাস পাঁচ সমান বিশ",
                            "explain": "এটি সমান দুই পাশের একটি সমীকরণ।",
                        }
                    ],
                },
                {
                    "say": "এবার উভয় পাশ থেকে একই সংখ্যা বিয়োগ করি।",
                    "draw": {"type": "math", "content": "3x = 15"},
                    "sequence": [
                        {
                            "write": "3x = 15",
                            "pronounce": "তিন এক্স সমান পনেরো",
                            "explain": "একই কাজ করলে সমতা বজায় থাকে।",
                        }
                    ],
                },
                {
                    "say": "শেষে অজানা সংখ্যাটি আলাদা করে যাচাই করি।",
                    "draw": {"type": "math", "content": "x = 5"},
                    "sequence": [
                        {
                            "write": "x = 5",
                            "pronounce": "এক্স সমান পাঁচ",
                            "explain": "উত্তরটি মূল সমীকরণে বসিয়ে যাচাই করা যায়।",
                        }
                    ],
                },
            ],
        }

        visible = _visible_text_from_lesson(lesson)
        spoken = _narration_from_lesson(lesson)

        self.assertEqual(visible, "সমীকরণ শেখা 3x + 5 = 20 3x = 15 x = 5")
        self.assertIn("প্রথমে সমীকরণের দুই পাশের সমতা", spoken)
        self.assertIn("তিন এক্স প্লাস পাঁচ সমান বিশ", spoken)
        self.assertNotEqual(visible, spoken)

    def test_visible_text_rejects_missing_board_content(self):
        with self.assertRaisesRegex(ValueError, "visible draw.content"):
            _visible_text_from_lesson({
                "title": "একটি পাঠ",
                "steps": [{"say": "কথা", "draw": {"type": "text", "content": ""}}],
            })


if __name__ == "__main__":
    unittest.main()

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

    def test_reveal_map_is_required_for_multiword_fragments_but_not_one_to_one_units(self):
        _, prompt = self.engine._build_prompt(
            "biology", "cell membrane transport", "Bengali", "beginner"
        )
        self.assertIn("For a one-token write spoken as exactly one word, no reveal field is needed.", prompt)
        self.assertIn("include an exact reveal array", prompt)
        self.assertNotIn("A reveal map is OPTIONAL", prompt)

    def test_writing_quality_does_not_remove_teaching_contract(self):
        _, prompt = self.engine._build_prompt(
            "physics", "speed and velocity", "English", "intermediate"
        )
        self.assertIn("exactly one \"say\", one \"draw\", and one \"sequence\"", prompt)
        self.assertIn("2-4 small ordered board fragments", prompt)
        self.assertIn("A write unit may contain at most 3 whitespace-separated tokens", prompt)
        self.assertIn("Join write values in order with single spaces", prompt)
        self.assertIn("Split formulas and terms into meaningful fragments", prompt)
        self.assertIn("PROFESSIONAL WRITING AND EDITORIAL QUALITY", prompt)


if __name__ == "__main__":
    unittest.main()

import unittest

from src.ai_engine import AIEngine, _board_rhythm_guidance


class TeacherBoardRhythmTests(unittest.TestCase):
    def test_vocabulary_lesson_teaches_one_word_and_pronunciation_per_step(self):
        guidance = _board_rhythm_guidance(
            "english", "Teach me English vocabulary with pronunciation and meaning"
        )
        self.assertIn("exactly ONE new target word in each lesson step", guidance)
        self.assertIn("pronounce it slowly and clearly", guidance)
        self.assertIn("IPA only if certain", guidance)
        self.assertIn("next step introduces another word", guidance)

    def test_bangla_word_learning_uses_the_same_single_word_sequence(self):
        guidance = _board_rhythm_guidance("bangla", "শব্দের অর্থ ও উচ্চারণ শেখাও")
        self.assertIn("exactly ONE new target word in each lesson step", guidance)
        self.assertIn("meaning", guidance)

    def test_non_vocabulary_lessons_keep_a_one_idea_board_rhythm(self):
        guidance = _board_rhythm_guidance("mathematics", "Explain the chain rule")
        self.assertIn("one small meaningful unit at a time", guidance)
        self.assertIn("one valid transformation at a time", guidance)
        self.assertNotIn("exactly ONE new target word", guidance)

    def test_actual_lesson_prompt_includes_the_vocabulary_board_rhythm(self):
        _, prompt = AIEngine()._build_prompt(
            "english", "Teach five English words and their pronunciation",
            "Bengali", "beginner",
        )
        self.assertIn("WORD-BY-WORD LANGUAGE TEACHING", prompt)
        self.assertIn("Never dump a vocabulary list on the board", prompt)


if __name__ == "__main__":
    unittest.main()

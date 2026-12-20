import unittest

from src.ai_engine import (AIEngine, _board_rhythm_guidance, _valid_vocabulary_step)


class TeacherBoardRhythmTests(unittest.TestCase):
    def test_vocabulary_lesson_teaches_one_word_and_pronunciation_per_step(self):
        guidance = _board_rhythm_guidance(
            "english", "Teach me English vocabulary with pronunciation and meaning"
        )
        self.assertIn("exactly ONE new target word in each lesson step", guidance)
        self.assertIn("pronounce it slowly and clearly", guidance)
        self.assertIn("IPA only if certain", guidance)
        self.assertIn("উচ্চারণ:", guidance)
        self.assertIn("অর্থ:", guidance)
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

    def test_vocabulary_step_pairs_one_word_with_pronunciation_and_meaning(self):
        valid = {
            "say": "The word apple is pronounced slowly as অ্যাপল. It means আপেল.",
            "draw": {"type": "text", "content": "apple\nউচ্চারণ: অ্যাপল\nঅর্থ: আপেল"},
        }
        self.assertTrue(_valid_vocabulary_step(valid))

    def test_vocabulary_step_requires_spoken_pronunciation_and_meaning(self):
        pronunciation_not_spoken = {
            "say": "The word apple is useful. It means আপেল.",
            "draw": {"type": "text", "content": "apple\nউচ্চারণ: অ্যাপল\nঅর্থ: আপেল"},
        }
        meaning_not_spoken = {
            "say": "The word apple is pronounced অ্যাপল. Remember that sound.",
            "draw": {"type": "text", "content": "apple\nউচ্চারণ: অ্যাপল\nঅর্থ: আপেল"},
        }
        wrong_board_order = {
            "say": "The word apple is pronounced অ্যাপল. It means আপেল.",
            "draw": {"type": "text", "content": "apple\nঅর্থ: আপেল\nউচ্চারণ: অ্যাপল"},
        }
        self.assertFalse(_valid_vocabulary_step(pronunciation_not_spoken))
        self.assertFalse(_valid_vocabulary_step(meaning_not_spoken))
        self.assertFalse(_valid_vocabulary_step(wrong_board_order))

    def test_vocabulary_step_rejects_multiple_words_or_missing_pronunciation(self):
        multiple_words = {
            "say": "Apple and book are two words.",
            "draw": {"type": "text", "content": "apple book\nউচ্চারণ: অ্যাপল\nঅর্থ: আপেল"},
        }
        missing_pronunciation = {
            "say": "Apple means আপেল.",
            "draw": {"type": "text", "content": "apple\nঅর্থ: আপেল\nExample: I eat an apple."},
        }
        self.assertFalse(_valid_vocabulary_step(multiple_words))
        self.assertFalse(_valid_vocabulary_step(missing_pronunciation))

    def test_actual_lesson_prompt_includes_the_vocabulary_board_rhythm(self):
        _, prompt = AIEngine()._build_prompt(
            "english", "Teach five English words and their pronunciation",
            "Bengali", "beginner",
        )
        self.assertIn("WORD-BY-WORD LANGUAGE TEACHING", prompt)
        self.assertIn("Do not dump a vocabulary list on the board", prompt)
        self.assertIn("copy the returned IPA exactly onto the pronunciation board line", prompt)
        self.assertIn("Do not invent IPA", prompt)


if __name__ == "__main__":
    unittest.main()

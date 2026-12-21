import unittest

from tests.subject_topic_benchmark import assess_teaching_sequence


def valid_lesson():
    return {
        "title": "Equation",
        "steps": [
            {
                "say": "We identify the unknown first.",
                "draw": {"type": "math", "content": "x + 2 = 5"},
                "sequence": [
                    {"write": "x", "pronounce": "এক্স", "explain": "এটি অজানা মানকে বোঝায়।"},
                    {"write": " + 2", "pronounce": "যোগ দুই", "explain": "অজানা মানের সঙ্গে দুই যোগ হয়েছে।"},
                    {"write": " = 5", "pronounce": "সমান পাঁচ", "explain": "বাম পাশের মান পাঁচের সমান।"},
                ],
            }
            for _ in range(3)
        ],
    }


class SubjectTopicBenchmarkContractTests(unittest.TestCase):
    def test_accepts_a_complete_sequence_that_reconstructs_the_board(self):
        result = assess_teaching_sequence(valid_lesson())
        self.assertTrue(result["contract_valid"])

    def test_rejects_board_content_not_reconstructed_by_write_units(self):
        lesson = valid_lesson()
        lesson["steps"][0]["draw"]["content"] = "x + 2 = 6"
        result = assess_teaching_sequence(lesson)
        self.assertFalse(result["contract_valid"])
        self.assertFalse(result["step_results"][0]["checks"]["write_units_reconstruct_board_exactly"])

    def test_rejects_missing_pronunciation(self):
        lesson = valid_lesson()
        lesson["steps"][1]["sequence"][0]["pronounce"] = " "
        result = assess_teaching_sequence(lesson)
        self.assertFalse(result["contract_valid"])
        self.assertIn("pronounce", result["step_results"][1]["unit_field_failures"][0]["failed_fields"])

    def test_rejects_explanation_that_only_repeats_the_written_unit(self):
        lesson = valid_lesson()
        lesson["steps"][2]["sequence"][0]["explain"] = "x"
        result = assess_teaching_sequence(lesson)
        self.assertFalse(result["contract_valid"])
        self.assertFalse(result["step_results"][2]["checks"]["explanation_adds_meaning_not_verbatim_echo"])


if __name__ == "__main__":
    unittest.main()

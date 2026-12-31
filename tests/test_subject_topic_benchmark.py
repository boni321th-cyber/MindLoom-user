import unittest

from subject_topic_benchmark import assess_teaching_sequence, build_benchmark_cases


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
    def test_subject_subset_keeps_full_subject_prompt_and_stress_coverage(self):
        selected = build_benchmark_cases("mathematics,biology")
        self.assertEqual(set(selected), {"mathematics", "biology"})
        self.assertEqual(len(selected["mathematics"]), len(selected["biology"]))
        self.assertGreaterEqual(len(selected["mathematics"]), 10)
        self.assertTrue(any("বাংলায় শেখাও" in prompt for prompt in selected["mathematics"]))
        self.assertTrue(any("বাংলায় শেখাও" in prompt for prompt in selected["biology"]))

    def test_subject_subset_rejects_unknown_subject_names(self):
        with self.assertRaisesRegex(ValueError, "unknown_subjects"):
            build_benchmark_cases("mathematics,not_a_subject")

    def test_accepts_a_complete_sequence_that_reconstructs_the_board(self):
        result = assess_teaching_sequence(valid_lesson())
        self.assertTrue(result["contract_valid"])

    def test_reports_legacy_missing_reveal_maps_without_rejecting_old_lessons(self):
        result = assess_teaching_sequence(valid_lesson())
        self.assertTrue(result["contract_valid"])
        self.assertEqual(result["semantic_reveal_map"], {
            "valid_units": 0, "missing_units": 9, "invalid_units": 0,
            "total_units": 9, "coverage": 0.0,
        })

    def test_measures_valid_semantic_reveal_map_coverage(self):
        lesson = valid_lesson()
        maps = [
            [{"write": "x", "spoken": "এক্স"}],
            [{"write": "+", "spoken": "যোগ"}, {"write": "2", "spoken": "দুই"}],
            [{"write": "=", "spoken": "সমান"}, {"write": "5", "spoken": "পাঁচ"}],
        ]
        for step in lesson["steps"]:
            for unit, reveal in zip(step["sequence"], maps):
                unit["reveal"] = reveal
        result = assess_teaching_sequence(lesson)
        self.assertTrue(result["contract_valid"])
        self.assertEqual(result["semantic_reveal_map"]["valid_units"], 9)
        self.assertEqual(result["semantic_reveal_map"]["coverage"], 1.0)
        self.assertEqual(result["semantic_reveal_map"]["invalid_units"], 0)

    def test_rejects_invalid_semantic_reveal_map_but_reports_missing_separately(self):
        lesson = valid_lesson()
        lesson["steps"][0]["sequence"][0]["reveal"] = [
            {"write": "x", "spoken": "ওয়াই"}
        ]
        result = assess_teaching_sequence(lesson)
        self.assertFalse(result["contract_valid"])
        self.assertEqual(result["semantic_reveal_map"]["invalid_units"], 1)
        self.assertEqual(result["semantic_reveal_map"]["missing_units"], 8)
        self.assertFalse(
            result["step_results"][0]["checks"]["no_invalid_semantic_reveal_maps"]
        )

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

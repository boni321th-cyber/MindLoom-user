import unittest

from subject_topic_benchmark import assess_lesson_structure, assess_teaching_sequence, benchmark_language, build_benchmark_cases


def valid_lesson():
    return {
        "title": "Equation",
        "steps": [
            {
                "say": "We identify the unknown first.",
                "draw": {"type": "math", "content": "x + 2 = 5"},
                "sequence": [
                    {"write": "x", "pronounce": "এক্স", "explain": "এটি অজানা মানকে বোঝায়।"},
                    {"write": " + 2", "pronounce": "যোগ দুই", "explain": "অজানা মানের সঙ্গে দুই যোগ হয়েছে।",
                     "reveal": [{"write": "+", "spoken": "যোগ"}, {"write": "2", "spoken": "দুই"}]},
                    {"write": " = 5", "pronounce": "সমান পাঁচ", "explain": "বাম পাশের মান পাঁচের সমান।",
                     "reveal": [{"write": "=", "spoken": "সমান"}, {"write": "5", "spoken": "পাঁচ"}]},
                ],
            }
            for _ in range(3)
        ],
    }


class SubjectTopicBenchmarkContractTests(unittest.TestCase):
    def test_level_structure_requires_exact_beginner_step_count_and_practice_question(self):
        lesson = valid_lesson()
        lesson["steps"] = (lesson["steps"] * 3)[:8]
        lesson["steps"][-1]["say"] = "Which transport requires energy?"
        lesson["steps"][-1]["draw"]["content"] = "Practice: Which transport requires energy?"
        result = assess_lesson_structure(lesson, "beginner")
        self.assertTrue(result["checks"]["level_step_count"])
        self.assertTrue(result["checks"]["final_step_is_question"])

        lesson["steps"].pop()
        result = assess_lesson_structure(lesson, "beginner")
        self.assertFalse(result["checks"]["level_step_count"])

    def test_malformed_sequence_unit_fails_closed_without_crashing(self):
        lesson = valid_lesson()
        lesson["steps"][0]["sequence"][0] = None
        result = assess_teaching_sequence(lesson)
        self.assertFalse(result["contract_valid"])
        self.assertFalse(result["step_results"][0]["checks"]["board_is_split_into_small_progressive_units"])

    def test_benchmark_unit_limit_matches_generation_contract(self):
        lesson = valid_lesson()
        for step in lesson["steps"]:
            step["sequence"] = step["sequence"] * 2
        result = assess_teaching_sequence(lesson)
        self.assertFalse(result["contract_valid"])
        self.assertFalse(result["step_results"][0]["checks"]["sequence_present_and_bounded"])

    def test_subject_subset_keeps_full_subject_prompt_and_stress_coverage(self):
        selected = build_benchmark_cases("mathematics,biology")
        self.assertEqual(set(selected), {"mathematics", "biology"})
        self.assertEqual(len(selected["mathematics"]), len(selected["biology"]))
        self.assertGreaterEqual(len(selected["mathematics"]), 10)
        self.assertTrue(any("বাংলায় শেখাও" in prompt for prompt in selected["mathematics"]))
        self.assertTrue(any("বাংলায় শেখাও" in prompt for prompt in selected["biology"]))

    def test_bounded_subject_pilot_keeps_level_samples_and_final_stress_case(self):
        full = build_benchmark_cases("mathematics,biology")
        selected = build_benchmark_cases("mathematics,biology", cases_per_subject=3)
        self.assertEqual(set(selected), {"mathematics", "biology"})
        for subject in selected:
            self.assertEqual(len(selected[subject]), 3)
            self.assertEqual(selected[subject][:2], full[subject][:2])
            self.assertEqual(selected[subject][-1], full[subject][-1])

    def test_two_case_pilot_pairs_one_core_question_with_each_subjects_bengali_stress_case(self):
        full = build_benchmark_cases()
        selected = build_benchmark_cases(cases_per_subject=2)
        self.assertEqual(len(selected), 25)
        for subject, questions in selected.items():
            self.assertEqual(len(questions), 2)
            self.assertEqual(questions[0], full[subject][0])
            self.assertEqual(questions[1], full[subject][-1])
            self.assertIn("বাংলায় শেখাও", questions[1])

    def test_single_case_pilot_alternates_core_question_language_across_subjects(self):
        full = build_benchmark_cases()
        languages = [
            benchmark_language(subject, subject_index, 1, questions[0])
            for subject_index, (subject, questions) in enumerate(full.items())
        ]
        self.assertIn("English", languages)
        self.assertIn("Bengali", languages)
        self.assertEqual(languages[0], "English")
        self.assertEqual(languages[1], "Bengali")

    def test_final_notation_stress_case_is_always_bengali(self):
        full = build_benchmark_cases()
        for subject_index, (subject, questions) in enumerate(full.items()):
            self.assertEqual(
                benchmark_language(subject, subject_index, len(questions), questions[-1]),
                "Bengali",
            )

    def test_case_limit_applies_when_all_subjects_are_selected(self):
        selected = build_benchmark_cases(cases_per_subject=3)
        self.assertEqual(len(selected), 25)
        self.assertTrue(all(len(questions) == 3 for questions in selected.values()))

    def test_bounded_subject_pilot_rejects_nonpositive_case_limits(self):
        with self.assertRaisesRegex(ValueError, "cases_per_subject_must_be_positive_integer"):
            build_benchmark_cases("biology", cases_per_subject=0)

    def test_subject_subset_rejects_unknown_subject_names(self):
        with self.assertRaisesRegex(ValueError, "unknown_subjects"):
            build_benchmark_cases("mathematics,not_a_subject")

    def test_accepts_a_complete_sequence_that_reconstructs_the_board(self):
        result = assess_teaching_sequence(valid_lesson())
        self.assertTrue(result["contract_valid"])

    def test_reports_legacy_missing_required_reveal_maps_without_claiming_sync(self):
        lesson = valid_lesson()
        for step in lesson["steps"]:
            for unit in step["sequence"]:
                unit.pop("reveal", None)
        result = assess_teaching_sequence(lesson)
        self.assertFalse(result["contract_valid"])
        self.assertEqual(result["semantic_reveal_map"], {
            "valid_units": 0, "missing_units": 6, "invalid_units": 0,
            "not_required_units": 3, "required_units": 6,
            "total_units": 9, "coverage": 0.0,
        })
        self.assertFalse(
            result["step_results"][0]["checks"]["no_missing_required_semantic_reveal_maps"]
        )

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
        for step in lesson["steps"]:
            for unit in step["sequence"]:
                if len(unit["write"].split()) > 1 or len(unit["pronounce"].split()) > 1:
                    unit.pop("reveal", None)
        lesson["steps"][0]["sequence"][0]["reveal"] = [
            {"write": "x", "spoken": "ওয়াই"}
        ]
        result = assess_teaching_sequence(lesson)
        self.assertFalse(result["contract_valid"])
        self.assertEqual(result["semantic_reveal_map"]["invalid_units"], 1)
        self.assertEqual(result["semantic_reveal_map"]["missing_units"], 6)
        self.assertFalse(
            result["step_results"][0]["checks"]["no_invalid_semantic_reveal_maps"]
        )

    def test_rejects_full_board_line_in_one_write_unit(self):
        lesson = valid_lesson()
        for step in lesson["steps"]:
            step["sequence"] = [{
                "write": "x + 2 = 5",
                "pronounce": "এক্স যোগ দুই সমান পাঁচ",
                "explain": "সমীকরণটি সম্পূর্ণ দেখি।",
                "reveal": [{"write": "x + 2 = 5", "spoken": "এক্স যোগ দুই সমান পাঁচ"}],
            }]
        result = assess_teaching_sequence(lesson)
        self.assertFalse(result["contract_valid"])
        self.assertFalse(
            result["step_results"][0]["checks"]["board_is_split_into_small_progressive_units"]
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

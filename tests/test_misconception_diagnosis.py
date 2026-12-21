import unittest

from src.misconception_diagnosis import (
    BASELINE_HYPOTHESIS_ID,
    diagnose_misconceptions,
)


def hypotheses():
    return [
        {
            "id": BASELINE_HYPOTHESIS_ID,
            "label": "Slip, ambiguity, incomplete evidence or another cause",
            "prior": 0.5,
            "evidence_likelihoods": {"e1": 0.2, "e2": 0.8, "e3": 0.8},
            "probe_predictions": {"p1": {"yes": 0.5, "no": 0.5}},
        },
        {
            "id": "hypothesis_a",
            "label": "Candidate explanation A",
            "prior": 0.25,
            "evidence_likelihoods": {"e1": 0.9, "e2": 0.2, "e3": 0.1},
            "probe_predictions": {"p1": {"yes": 0.95, "no": 0.05}},
        },
        {
            "id": "hypothesis_b",
            "label": "Candidate explanation B",
            "prior": 0.25,
            "evidence_likelihoods": {"e1": 0.1, "e2": 0.9, "e3": 0.1},
            "probe_predictions": {"p1": {"yes": 0.05, "no": 0.95}},
        },
    ]


class MisconceptionDiagnosisTests(unittest.TestCase):
    def test_single_wrong_answer_never_becomes_a_diagnosis(self):
        result = diagnose_misconceptions(
            hypotheses(),
            [{"id": "e1", "observed": True}],
            [{"id": "p1", "question": "Which explanation fits this new case?",
              "outcomes": ["yes", "no"]}],
        )
        self.assertEqual(result["status"], "insufficient_evidence")
        self.assertIsNone(result["diagnosis"])
        self.assertFalse(result["baseline_supported"])

    def test_multiple_independent_observations_can_support_a_hypothesis(self):
        result = diagnose_misconceptions(
            hypotheses(),
            [
                {"id": "e1", "observed": True},
                {"id": "e2", "observed": False},
                {"id": "e3", "observed": True},
            ],
        )
        self.assertEqual(result["status"], "supported_hypothesis")
        self.assertEqual(result["diagnosis"], "hypothesis_a")
        self.assertGreater(result["posterior"][0]["probability"], 0.8)

    def test_counter_evidence_is_reported_not_discarded(self):
        result = diagnose_misconceptions(
            hypotheses(),
            [
                {"id": "e1", "observed": True},
                {"id": "e2", "observed": False},
                {"id": "e3", "observed": True},
            ],
        )
        self.assertIn("e1", result["evidence_for"])
        self.assertIn("e3", result["counter_evidence"])

    def test_baseline_can_win_without_forcing_a_misconception(self):
        result = diagnose_misconceptions(
            hypotheses(),
            [
                {"id": "e1", "observed": False},
                {"id": "e2", "observed": True},
                {"id": "e3", "observed": True},
            ],
        )
        self.assertEqual(result["status"], "no_stable_misconception_supported")
        self.assertIsNone(result["diagnosis"])
        self.assertTrue(result["baseline_supported"])

    def test_selects_question_with_expected_information_gain(self):
        result = diagnose_misconceptions(
            hypotheses(),
            [{"id": "e1", "observed": True}, {"id": "e2", "observed": False}],
            [
                {"id": "weak", "question": "A generic check?", "outcomes": ["yes", "no"]},
                {"id": "p1", "question": "Which explanation fits this new case?",
                 "outcomes": ["yes", "no"]},
            ],
        )
        self.assertEqual(result["next_probe"]["id"], "p1")
        self.assertGreater(result["next_probe"]["expected_information_gain_bits"], 0)

    def test_probe_is_not_selected_without_predictions_for_every_hypothesis(self):
        incomplete = hypotheses()
        incomplete[1]["probe_predictions"] = {}
        result = diagnose_misconceptions(
            incomplete,
            [{"id": "e1", "observed": True}, {"id": "e2", "observed": False}],
            [{"id": "p1", "question": "A discriminating check?", "outcomes": ["yes", "no"]}],
        )
        self.assertIsNone(result["next_probe"])

    def test_invalid_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            diagnose_misconceptions(
                hypotheses()[1:],
                [{"id": "e1", "observed": True}, {"id": "e2", "observed": False}],
            )
        with self.assertRaises(ValueError):
            diagnose_misconceptions(
                hypotheses(),
                [{"id": "e1", "observed": True}, {"id": "e1", "observed": False}],
            )
        with self.assertRaises(ValueError):
            bad = hypotheses()
            bad[0]["evidence_likelihoods"]["e1"] = 1.0
            diagnose_misconceptions(bad, [{"id": "e1", "observed": True}])

    def test_output_discloses_model_assumptions_and_calibration_limits(self):
        result = diagnose_misconceptions(
            hypotheses(),
            [{"id": "e1", "observed": True}, {"id": "e2", "observed": False}],
        )
        self.assertTrue(any("conditional independence" in item for item in result["limitations"]))
        self.assertTrue(any("not calibrated" in item for item in result["limitations"]))


if __name__ == "__main__":
    unittest.main()

import unittest
from src.engines.diagnostic_reasoning import diagnose_response_evidence, validate_diagnostic_hypotheses


class DiagnosticReasoningTests(unittest.TestCase):
    def test_one_wrong_answer_is_unresolved(self):
        result = diagnose_response_evidence(answer_correct=False)
        self.assertEqual(result["label"], "unresolved")
        self.assertFalse(result["is_final_diagnosis"])

    def test_slip_requires_supported_reasoning_and_recovery(self):
        result = diagnose_response_evidence(answer_correct=False, reasoning_supported=True,
                                            parallel_probe_correct=True)
        self.assertEqual(result["label"], "slip")

    def test_misconception_requires_repeated_rule_and_counter_probe(self):
        weak = diagnose_response_evidence(answer_correct=False, repeated_same_rule_evidence=3)
        strong = diagnose_response_evidence(answer_correct=False, repeated_same_rule_evidence=2,
                                            counter_probe_supports_rule=True)
        self.assertEqual(weak["label"], "unresolved")
        self.assertEqual(strong["label"], "misconception_candidate")

    def test_incomplete_knowledge_requires_targeted_probe(self):
        result = diagnose_response_evidence(answer_correct=False, prerequisite_evidence=True,
                                            targeted_probe_resolves_gap=False)
        self.assertEqual(result["label"], "incomplete_knowledge")

    def test_contradictory_evidence_blocks_diagnosis(self):
        result = diagnose_response_evidence(answer_correct=False, reasoning_supported=True,
            self_corrected=True, contradictory_evidence=True)
        self.assertEqual(result["label"], "unresolved")

    def test_engine_hypothesis_contract(self):
        valid = [{"hypothesis_id": "h1", "claim": "candidate", "evidence_basis": "observed",
            "discriminating_probe": "novel probe", "outcomes": {"A": "supports", "B": "weakens"},
            "capability_id": "domain_query", "provenance": "engine evidence"}]
        self.assertTrue(validate_diagnostic_hypotheses(valid)["ok"])
        self.assertFalse(validate_diagnostic_hypotheses([{"claim": "guess"}])["ok"])


if __name__ == "__main__":
    unittest.main()

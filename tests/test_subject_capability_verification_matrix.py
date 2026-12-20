"""The verification inventory must follow the actual manifests of every subject engine."""
import unittest

from scripts.report_subject_capability_coverage import collect_matrix, render_markdown
from src.engines.global_core import _CORE_ENGINE_FACTORIES


class SubjectCapabilityVerificationMatrixTests(unittest.TestCase):
    def test_inventory_covers_every_capability_of_all_25_subject_engines(self):
        matrix = collect_matrix()
        self.assertEqual(len(_CORE_ENGINE_FACTORIES), 25)
        self.assertEqual({row["subject"] for row in matrix}, set(_CORE_ENGINE_FACTORIES))
        self.assertEqual(len({(row["subject"], row["capability_id"]) for row in matrix}), len(matrix))
        self.assertGreater(len(matrix), 50)
        self.assertTrue(all(row["version"] and row["capability_id"] for row in matrix))

    def test_every_capability_has_an_explicit_honest_verification_status(self):
        matrix = collect_matrix()
        allowed = {
            "independent_oracle_present",
            "external_reference_required",
            "needs_independent_oracle",
            "source_provenance_only",
        }
        self.assertTrue(all(row["verification_status"] in allowed for row in matrix))
        for row in matrix:
            if row["verification_status"] == "independent_oracle_present":
                self.assertTrue(row["test_evidence"], row)
            if row["verification_status"] == "external_reference_required":
                self.assertTrue(row["external_reference"], row)
            if row["verification_status"] == "needs_independent_oracle":
                self.assertFalse(row["test_evidence"], row)

    def test_source_retrieval_is_not_mislabelled_as_a_factual_oracle(self):
        matrix = collect_matrix()
        source_rows = [row for row in matrix if row["capability_id"] in {"domain_query", "knowledge_search"}]
        self.assertEqual(len(source_rows), 50)
        self.assertTrue(all(row["verification_status"] == "source_provenance_only" for row in source_rows))

    def test_report_exposes_all_four_verification_states_and_limitations(self):
        report = render_markdown(collect_matrix())
        for label in (
            "Independent oracle test present",
            "External reference required",
            "Needs independent oracle",
            "Source provenance only",
            "attribution, hashes, and retrieval overlap are not proof",
        ):
            self.assertIn(label, report)


if __name__ == "__main__":
    unittest.main()

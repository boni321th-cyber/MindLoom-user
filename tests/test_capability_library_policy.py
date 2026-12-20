import unittest
from unittest.mock import patch

from src.engines.capability_library_policy import capability_library_selection, capability_library_manifest


class CapabilityLibraryPolicyTests(unittest.TestCase):
    def test_sympy_is_selected_only_for_the_symbolic_matrix_capability(self):
        with patch("src.engines.capability_library_policy.find_spec") as find_spec:
            find_spec.return_value = object()
            selected = capability_library_selection("mathematics", "linear_algebra")
            not_needed = capability_library_selection("mathematics", "domain_query")
        self.assertEqual(selected["status"], "selected")
        self.assertEqual(selected["package"], "sympy")
        self.assertTrue(selected["required"])
        self.assertFalse(not_needed["selected"])
        self.assertEqual(not_needed["status"], "no_external_library_required_or_mapped")

    def test_required_scientific_package_is_reported_missing(self):
        with patch("src.engines.capability_library_policy.find_spec", return_value=None):
            result = capability_library_selection("chemistry", "chemical_equilibrium")
        self.assertEqual(result["status"], "required_dependency_unavailable")
        self.assertEqual(result["package"], "cantera")
        self.assertFalse(result["selected"])

    def test_optional_biopython_adapter_declares_its_real_fallback(self):
        with patch("src.engines.capability_library_policy.find_spec", return_value=None):
            result = capability_library_selection("biology", "dna_sequence_analysis")
        self.assertEqual(result["status"], "optional_adapter_unavailable_fallback_allowed")
        self.assertTrue(result["fallback_allowed"])
        self.assertFalse(result["required"])

    def test_sql_analysis_selects_sqlglot_not_a_database_driver(self):
        with patch("src.engines.capability_library_policy.find_spec", return_value=object()):
            result = capability_library_selection("computer_science", "sql_static_analysis")
        self.assertEqual(result["package"], "sqlglot")
        self.assertEqual(result["purpose"], "SQL dialect parsing and structural AST inspection")

    def test_manifest_contains_only_capability_scoped_adapters(self):
        manifest = capability_library_manifest()
        self.assertGreaterEqual(len(manifest), 15)
        keys = {(item["subject"], item["capability"]) for item in manifest}
        self.assertIn(("mathematics", "numerical_ode"), keys)
        self.assertIn(("astronomy", "tle_satellite_observation"), keys)
        self.assertNotIn(("mathematics", "domain_query"), keys)


if __name__ == "__main__":
    unittest.main()

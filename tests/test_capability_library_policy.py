import unittest
from unittest.mock import patch

from src.engines.capability_library_policy import capability_library_selection, capability_library_manifest
from src.ai_engine import format_engine_context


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

    def test_selected_library_metadata_reaches_the_lesson_context(self):
        execution = {
            "subject": "mathematics",
            "executions": [{
                "ok": True,
                "capability": "linear_algebra",
                "subject": "mathematics",
                "release_status": "verified",
                "validation": {"display_allowed": True, "release_decision": "verified",
                               "checks": [], "warning": ""},
                "result": {"ok": True, "result": "2", "tool": "SymPy"},
                "library_selection": {"status": "selected", "selected": True,
                                      "package": "sympy", "required": True},
            }],
        }
        context = format_engine_context(execution)
        self.assertIn('"package":"sympy"', context)
        self.assertIn('"tool":"SymPy"', context)

    def test_required_missing_library_failure_is_not_dropped_from_lesson_context(self):
        execution = {
            "subject": "mathematics",
            "executions": [{
                "ok": False,
                "status": "execution_failed",
                "capability": "numerical_ode",
                "subject": "mathematics",
                "library_selection": {"status": "required_dependency_unavailable",
                                      "package": "scipy", "required": True,
                                      "selected": False},
            }],
        }
        context = format_engine_context(execution)
        self.assertIn("required_dependency_unavailable", context)
        self.assertIn('"package":"scipy"', context)

    def test_runtime_failure_after_package_discovery_reaches_lesson_context(self):
        execution = {
            "subject": "mathematics",
            "executions": [{
                "ok": False,
                "status": "execution_error",
                "error": "ImportError",
                "capability": "linear_algebra",
                "subject": "mathematics",
                "library_selection": {"status": "selected", "package": "sympy",
                                      "required": True, "selected": True},
            }],
        }
        context = format_engine_context(execution)
        self.assertIn("execution_error", context)
        self.assertIn("ImportError", context)
        self.assertIn('"package":"sympy"', context)

    def test_spacy_is_not_loaded_for_basic_text_profile_without_model_request(self):
        with patch("src.engines.capability_library_policy.find_spec") as find_spec:
            result = capability_library_selection(
                "english", "text_profile", {"text": "A short sentence."}
            )
        self.assertEqual(result["status"], "optional_adapter_not_requested")
        self.assertFalse(result["selected"])
        find_spec.assert_not_called()

    def test_spacy_is_selected_only_for_an_explicit_supported_model(self):
        with patch("src.engines.capability_library_policy.find_spec", return_value=object()) as find_spec:
            result = capability_library_selection(
                "english", "text_profile",
                {"text": "A short sentence.", "spacy_model": "en_core_web_sm"},
            )
        self.assertEqual(result["status"], "selected")
        self.assertEqual(result["model"], "en_core_web_sm")
        self.assertEqual(find_spec.call_count, 2)

    def test_geography_and_electronics_use_their_real_optional_science_adapters(self):
        with patch("src.engines.capability_library_policy.find_spec", return_value=object()):
            geodesic = capability_library_selection(
                "geography", "ellipsoidal_geodesic_distance"
            )
            response = capability_library_selection(
                "electronics", "rc_low_pass_response"
            )
        self.assertEqual(geodesic["package"], "geographiclib")
        self.assertEqual(response["package"], "scipy")

    def test_language_pronunciation_selects_dictionary_and_ipa_libraries(self):
        with patch("src.engines.capability_library_policy.find_spec", return_value=object()):
            english = capability_library_selection(
                "english", "word_pronunciation", {"word": "hello"}
            )
            bangla = capability_library_selection(
                "bangla", "word_pronunciation", {"word": "বাংলা"}
            )
        self.assertEqual(english["package"], "pronouncing")
        self.assertEqual(bangla["package"], "epitran")
        self.assertTrue(english["required"])
        self.assertTrue(bangla["required"])

    def test_manifest_contains_only_capability_scoped_adapters(self):
        manifest = capability_library_manifest()
        self.assertGreaterEqual(len(manifest), 15)
        keys = {(item["subject"], item["capability"]) for item in manifest}
        self.assertIn(("mathematics", "numerical_ode"), keys)
        self.assertIn(("astronomy", "tle_satellite_observation"), keys)
        self.assertNotIn(("mathematics", "domain_query"), keys)


if __name__ == "__main__":
    unittest.main()

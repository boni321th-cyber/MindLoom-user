import unittest

from scripts.audit_engine_dependencies import build_inventory, validate_inventory


class EngineDependencyAuditTests(unittest.TestCase):
    def test_inventory_covers_all_25_subject_engines(self):
        report = build_inventory()
        self.assertEqual(report["subject_engine_count"], 25)
        self.assertEqual(validate_inventory(report), [])
        self.assertEqual(validate_inventory(report), [])
        self.assertGreater(report["total_capability_declarations"], 25)

    def test_optional_chemistry_adapters_have_explicit_test_bindings(self):
        report = build_inventory()
        chemistry = next(item for item in report["subjects"]
                         if item["subject_id"] == "chemistry")
        by_id = {item["capability_id"]: item for item in chemistry["capabilities"]}
        expected = "tests/test_chemistry_optional_adapters.py"
        for capability_id in ("molecule_analysis", "chemical_equilibrium"):
            with self.subTest(capability=capability_id):
                self.assertIn(expected, by_id[capability_id]["test_bindings"])

    def test_inventory_maps_real_optional_packages_to_capability_adapters(self):
        report = build_inventory()
        by_subject = {
            subject["subject_id"]: {
                item["capability_id"]: item for item in subject["capabilities"]
            }
            for subject in report["subjects"]
        }
        expected = {
            ("english", "text_profile"): {"spacy"},
            ("mathematics", "linear_equation"): {"sympy"},
            ("chemistry", "molecule_analysis"): {"rdkit"},
            ("chemistry", "reaction_balance"): {"chempy", "sympy"},
            ("chemistry", "chemical_equilibrium"): {"cantera"},
            ("statistics", "probability_distribution"): {"scipy"},
            ("statistics", "hypothesis_test"): {"scipy"},
            ("statistics", "one_sample_t_test"): {"scipy"},
        }
        for (subject, capability), distributions in expected.items():
            with self.subTest(subject=subject, capability=capability):
                actual = {
                    item["distribution"]
                    for item in by_subject[subject][capability]["package_bindings"]
                }
                self.assertEqual(actual, distributions)

    def test_optional_adapter_dependencies_have_versioned_requirement_contracts(self):
        report = build_inventory()
        bindings = [
            binding
            for subject in report["subjects"]
            for capability in subject["capabilities"]
            for binding in capability["package_bindings"]
        ]
        self.assertEqual(len(bindings), 9)
        for binding in bindings:
            with self.subTest(distribution=binding["distribution"]):
                self.assertIn(binding["requirement_status"], {
                    "declared_base_runtime", "declared_optional",
                })
                self.assertIn(binding["requirement_file"], {
                    "requirements.txt",
                    "requirements-optional/chemistry.txt",
                    "requirements-optional/science-core.txt",
                    "requirements-optional/language-nlp.txt",
                })
                self.assertTrue(binding["requirement_specifier"])
                self.assertIn(binding["constraint_status"], {
                    "bounded_range", "lower_bound_only",
                })
                self.assertEqual(binding["runtime_validation"], "not_imported_in_base_ci")
                self.assertEqual(binding["platform_wheel_validation"], "not_run")
        rdkit = next(item for item in bindings if item["distribution"] == "rdkit")
        self.assertEqual(rdkit["constraint_status"], "lower_bound_only")

    def test_sympy_is_declared_in_base_runtime_for_math_and_chemistry_fallback(self):
        report = build_inventory()
        for subject_id, capability_id in (
            ("mathematics", "linear_equation"),
            ("chemistry", "reaction_balance"),
        ):
            subject = next(item for item in report["subjects"]
                           if item["subject_id"] == subject_id)
            capability = next(item for item in subject["capabilities"]
                              if item["capability_id"] == capability_id)
            sympy = next(item for item in capability["package_bindings"]
                         if item["distribution"] == "sympy")
            self.assertEqual(sympy["requirement_file"], "requirements.txt")
            self.assertEqual(sympy["requirement_status"], "declared_base_runtime")
            self.assertEqual(sympy["requirement_specifier"], ">=1.13,<2")

    def test_inventory_distinguishes_execution_tests_from_name_references(self):
        report = build_inventory()
        by_subject = {
            subject["subject_id"]: {
                item["capability_id"]: item for item in subject["capabilities"]
            }
            for subject in report["subjects"]
        }
        expected = {
            ("chemistry", "reaction_balance"): "tests/test_subject_engine_capability_matrix.py",
            ("chemistry", "molecule_analysis"): "tests/test_chemistry_optional_adapters.py",
            ("chemistry", "chemical_equilibrium"): "tests/test_chemistry_optional_adapters.py",
            ("mathematics", "linear_equation"): "tests/test_subject_engine_capability_matrix.py",
            ("statistics", "probability_distribution"): "tests/test_subject_engine_capability_matrix.py",
            ("statistics", "hypothesis_test"): "tests/test_subject_engine_capability_matrix.py",
            ("biology", "dna_sequence_analysis"): "tests/test_engine_edge_cases.py",
            ("engineering", "thermal_expansion"): "tests/test_engine_regression_200.py",
        }
        for (subject, capability), test_path in expected.items():
            with self.subTest(subject=subject, capability=capability):
                item = by_subject[subject][capability]
                self.assertEqual(item["execution_test_status"], "execution_test_source_found")
                self.assertIn(test_path, item["execution_test_bindings"])
        coverage = report["execution_test_coverage"]
        self.assertEqual(
            coverage["capabilities_with_execution_test_source"]
            + coverage["capabilities_without_execution_test_source"],
            report["total_capability_declarations"],
        )
        self.assertEqual(
            coverage["evidence_type"],
            "static_test_call_and_data_driven_case_analysis",
        )

    def test_inventory_keeps_unverified_worker_targets_explicit(self):
        report = build_inventory()
        self.assertEqual(
            report["runtime_topology"],
            "single_api_process_no_verified_background_workers",
        )
        for subject in report["subjects"]:
            for capability in subject["capabilities"]:
                self.assertIn(capability["package_binding_status"], {
                    "mapped_adapter_dependencies", "no_optional_external_package_binding",
                })
                self.assertNotEqual(capability["adapter_binding"], "unresolved")
                self.assertIn(capability["test_binding_status"], {
                    "test_source_reference_found", "no_test_source_reference",
                })
                self.assertIn(capability["execution_test_status"], {
                    "execution_test_source_found", "no_execution_test_source",
                })
            for group in subject["optional_package_groups"]:
                self.assertEqual(group["execution_location_status"], "declared_only_unverified")


if __name__ == "__main__":
    unittest.main()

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

    def test_inventory_does_not_claim_unverified_package_or_worker_bindings(self):
        report = build_inventory()
        self.assertEqual(
            report["runtime_topology"],
            "single_api_process_no_verified_background_workers",
        )
        for subject in report["subjects"]:
            for capability in subject["capabilities"]:
                self.assertEqual(capability["package_binding"], "subject_level_candidates_only")
                self.assertNotEqual(capability["adapter_binding"], "unresolved")
                self.assertIn(capability["test_binding_status"], {
                    "test_source_reference_found", "no_test_source_reference",
                })
            for group in subject["optional_package_groups"]:
                self.assertEqual(group["execution_location_status"], "declared_only_unverified")


if __name__ == "__main__":
    unittest.main()

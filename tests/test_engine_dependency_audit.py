import unittest

from scripts.audit_engine_dependencies import build_inventory, validate_inventory


class EngineDependencyAuditTests(unittest.TestCase):
    def test_inventory_covers_all_25_subject_engines(self):
        report = build_inventory()
        self.assertEqual(report["subject_engine_count"], 25)
        self.assertEqual(report["validation"] if "validation" in report else {"ok": not validate_inventory(report)}["ok"], True)
        self.assertEqual(validate_inventory(report), [])
        self.assertGreater(report["total_capability_declarations"], 25)

    def test_inventory_does_not_claim_unverified_package_or_worker_bindings(self):
        report = build_inventory()
        self.assertEqual(
            report["runtime_topology"],
            "single_api_process_no_verified_background_workers",
        )
        for subject in report["subjects"]:
            for capability in subject["capabilities"]:
                self.assertEqual(capability["package_binding"], "subject_level_candidates_only")
                self.assertEqual(capability["adapter_binding"], "not_declared")
            for group in subject["optional_package_groups"]:
                self.assertEqual(group["execution_location_status"], "declared_only_unverified")


if __name__ == "__main__":
    unittest.main()

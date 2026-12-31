import unittest

from src.engines.capability_catalog import capability_catalog


class CapabilityCatalogTests(unittest.TestCase):
    def test_subject_catalog_uses_real_declarations_and_shared_callables(self):
        result = capability_catalog("mathematics")

        self.assertTrue(result["ok"])
        self.assertEqual(result["status"], "declarations_only")
        ids = {item["id"] for item in result["capabilities"]}
        self.assertIn("mathematics:linear_equation", ids)
        self.assertIn("shared:safe_arithmetic", ids)
        self.assertIn("shared:symbolic_math", ids)
        self.assertIn("shared:graph_engine", ids)

    def test_subject_alias_resolves_to_canonical_engine_subject(self):
        result = capability_catalog("math")

        self.assertTrue(result["ok"])
        self.assertEqual(result["subject"], "mathematics")
        self.assertIn("mathematics:linear_equation",
                      {item["id"] for item in result["capabilities"]})

    def test_global_subjects_receive_only_shared_capabilities(self):
        result = capability_catalog("science")

        self.assertTrue(result["ok"])
        self.assertEqual(result["subject"], "science")
        self.assertTrue(all(item["scope"] == "shared"
                            for item in result["capabilities"]))

    def test_manifest_declares_optional_fields_for_subject_capabilities(self):
        result = capability_catalog("physics", include_shared=False)
        projectile = next(
            item for item in result["capabilities"]
            if item["name"] == "projectile_motion"
        )
        work_energy = next(
            item for item in result["capabilities"]
            if item["name"] == "work_and_energy"
        )
        self.assertEqual(
            projectile["input_schema"]["required"], ["speed_m_s", "angle_deg"]
        )
        self.assertEqual(
            projectile["input_schema"]["optional"], ["gravity_m_s2", "initial_height_m"]
        )
        self.assertEqual(work_energy["input_schema"]["optional"], ["angle_deg"])

    def test_catalog_can_exclude_shared_capabilities(self):
        result = capability_catalog("mathematics", include_shared=False)

        self.assertTrue(result["ok"])
        self.assertTrue(all(item["scope"] == "subject" for item in result["capabilities"]))

    def test_unknown_subject_fails_closed(self):
        result = capability_catalog("not_a_real_subject")

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "unknown_subject")

    def test_subject_is_required_to_prevent_eager_all_engine_scan(self):
        result = capability_catalog("")

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "subject_required")

    def test_manifest_hash_is_stable_for_same_declarations(self):
        first = capability_catalog("mathematics")
        second = capability_catalog("mathematics")

        self.assertEqual(first["manifest_hash"], second["manifest_hash"])
        self.assertEqual(first["capability_count"], len(first["capabilities"]))

    def test_catalog_exposes_enforced_subject_profiles_and_marks_shared_profiles_unmeasured(self):
        result = capability_catalog("chemistry")

        for item in result["capabilities"]:
            self.assertIn("status", item["verification"])
            if item["scope"] == "subject":
                profile = item["execution"]["resource_profile"]
                self.assertEqual(profile["max_input_bytes"], 65_536)
                self.assertEqual(profile["max_output_bytes"], 262_144)
                self.assertEqual(
                    item["execution"]["resource_admission"],
                    "bounded_json_input_output_and_process_concurrency",
                )
                self.assertEqual(item["execution"]["timeout_policy"], "not_enforced")
            else:
                self.assertEqual(item["execution"]["resource_profile"], "unmeasured")


if __name__ == "__main__":
    unittest.main()

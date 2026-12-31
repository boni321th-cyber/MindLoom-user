import unittest
from unittest.mock import patch

from src.engines.global_core import GlobalCore


class _ManifestOnlyEngine:
    version = "test-version"

    def capability_manifest(self):
        return [{
            "capability_id": "example",
            "state": "available",
            "version": "1.0",
            "description": "A declared capability.",
            "required_fields": ["value"],
        }]


class GlobalCoreManifestTests(unittest.TestCase):
    def test_manifest_is_discovered_on_demand_without_populating_runtime_cache(self):
        core = GlobalCore()
        with patch("src.engines.global_core._CORE_ENGINE_FACTORIES",
                   {"mathematics": _ManifestOnlyEngine}):
            result = core.capability_manifest("mathematics")

        self.assertTrue(result["ok"])
        self.assertEqual(result["subject"], "mathematics")
        self.assertEqual(result["capabilities"][0]["required_fields"], ["value"])
        self.assertEqual(core.health()["instantiated_subjects"], [])

    def test_manifest_lookup_normalizes_existing_subject_alias(self):
        core = GlobalCore()
        with patch("src.engines.global_core._CORE_ENGINE_FACTORIES",
                   {"mathematics": _ManifestOnlyEngine}):
            result = core.capability_manifest("math")

        self.assertTrue(result["ok"])
        self.assertEqual(result["subject"], "mathematics")

    def test_subject_resolution_uses_canonical_registry_and_aliases_without_loading(self):
        core = GlobalCore()
        self.assertEqual(core.resolve_subject("math"), "mathematics")
        self.assertEqual(core.resolve_subject("geo"), "geography")
        self.assertEqual(core.resolve_subject("science"), "science")
        self.assertEqual(core.resolve_subject("general"), "general")
        self.assertIsNone(core.resolve_subject("not-a-subject"))
        self.assertEqual(core.health()["instantiated_subjects"], [])

    def test_unknown_subject_fails_closed_without_factory_execution(self):
        core = GlobalCore()
        with patch("src.engines.global_core._CORE_ENGINE_FACTORIES", {}):
            result = core.capability_manifest("not-a-subject")

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "unknown_subject")
        self.assertEqual(core.health()["instantiated_subjects"], [])


if __name__ == "__main__":
    unittest.main()

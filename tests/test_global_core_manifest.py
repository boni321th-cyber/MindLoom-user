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

    def test_unknown_subject_fails_closed_without_factory_execution(self):
        core = GlobalCore()
        with patch("src.engines.global_core._CORE_ENGINE_FACTORIES", {}):
            result = core.capability_manifest("not-a-subject")

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "unknown_subject")
        self.assertEqual(core.health()["instantiated_subjects"], [])


if __name__ == "__main__":
    unittest.main()

class _RouteEngine:
    version = "safe-version"

    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error

    def execute(self, capability, payload):
        if self.error:
            raise self.error
        return self.result


class GlobalCoreRouteTrustTests(unittest.TestCase):
    def _route_with(self, engine):
        core = GlobalCore()
        with patch("src.engines.global_core._CORE_ENGINE_FACTORIES",
                   {"mathematics": lambda: engine}):
            return core.route("mathematics", "solve", {"value": 1})

    def test_engine_cannot_spoof_canonical_subject_or_version(self):
        result = self._route_with(_RouteEngine({
            "ok": True,
            "subject": "attacker-controlled",
            "engine_version": "spoofed",
            "answer": 42,
        }))
        self.assertTrue(result["ok"])
        self.assertEqual(result["subject"], "mathematics")
        self.assertEqual(result["engine_version"], "safe-version")
        self.assertEqual(result["answer"], 42)

    def test_non_dictionary_engine_output_fails_closed(self):
        result = self._route_with(_RouteEngine(["not", "a", "mapping"]))
        self.assertEqual(result, {
            "ok": False, "status": "invalid_engine_output", "subject": "mathematics"
        })

    def test_engine_output_without_boolean_ok_fails_closed(self):
        result = self._route_with(_RouteEngine({"ok": "yes", "answer": 42}))
        self.assertEqual(result["status"], "invalid_engine_output")
        self.assertEqual(result["subject"], "mathematics")

    def test_engine_execution_exception_is_sanitized(self):
        result = self._route_with(_RouteEngine(error=RuntimeError("sensitive detail")))
        self.assertEqual(result["status"], "engine_execution_failed")
        self.assertEqual(result["error"], "RuntimeError")
        self.assertNotIn("sensitive detail", str(result))

    def test_engine_version_property_failure_uses_safe_fallback(self):
        class BrokenVersionEngine(_RouteEngine):
            @property
            def version(self):
                raise RuntimeError("private detail")

        result = self._route_with(BrokenVersionEngine({"ok": True}))
        self.assertTrue(result["ok"])
        self.assertEqual(result["engine_version"], "unknown")



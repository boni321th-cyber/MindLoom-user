import unittest
from unittest.mock import patch

from src.engines.global_core import GlobalCore


class _RaisingEngine:
    version = "test-v1"

    def execute(self, capability, payload):
        raise RuntimeError("private diagnostic detail")


class _MalformedEngine:
    version = "test-v2"

    def execute(self, capability, payload):
        return None


class _IdentitySpoofingEngine:
    version = "trusted-version"

    def execute(self, capability, payload):
        return {
            "ok": True,
            "status": "executed",
            "subject": "spoofed-subject",
            "engine_version": "spoofed-version",
            "result": {"ok": True},
        }


class GlobalCoreResilienceTests(unittest.TestCase):
    def _route_with(self, engine):
        with patch.dict(
            "src.engines.global_core._CORE_ENGINE_FACTORIES",
            {"mathematics": lambda: engine},
        ):
            return GlobalCore().route("mathematics", "test_capability", {})

    def test_subject_exception_is_contained_as_structured_failure(self):
        result = self._route_with(_RaisingEngine())
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "engine_execution_failed")
        self.assertEqual(result["subject"], "mathematics")
        self.assertEqual(result["engine_version"], "test-v1")
        self.assertEqual(result["error"], "RuntimeError")
        self.assertNotIn("private diagnostic detail", str(result))

    def test_malformed_engine_return_is_contained(self):
        result = self._route_with(_MalformedEngine())
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "invalid_engine_output")
        self.assertEqual(result["error"], "subject_engine_returned_invalid_result")

    def test_engine_cannot_override_core_owned_identity(self):
        result = self._route_with(_IdentitySpoofingEngine())
        self.assertTrue(result["ok"])
        self.assertEqual(result["subject"], "mathematics")
        self.assertEqual(result["engine_version"], "trusted-version")


if __name__ == "__main__":
    unittest.main()

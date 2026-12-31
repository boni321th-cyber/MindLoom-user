import unittest

from benchmarks.measure_capability_resources import _json_bytes, _profile_dict, _summarize
from src.engines.runtime_admission import CapabilityResourceProfile


class CapabilityResourceBenchmarkTests(unittest.TestCase):
    def test_json_size_rejects_non_finite_values_without_raising(self):
        self.assertIsInstance(_json_bytes({"query": "lesson"}), int)
        self.assertIsNone(_json_bytes({"value": float("nan")}))

    def test_profile_export_contains_the_canonical_limits(self):
        profile = _profile_dict(CapabilityResourceProfile())
        self.assertEqual(profile["max_input_bytes"], 65_536)
        self.assertEqual(profile["max_output_bytes"], 262_144)
        self.assertEqual(profile["max_concurrency"], 2)

    def test_summary_aggregates_measured_calls_without_losing_profile(self):
        profile = _profile_dict(CapabilityResourceProfile())
        records = [
            {
                "engine_type": "subject", "subject": "mathematics",
                "capability": "safe_arithmetic", "ok": True, "status": "executed",
                "wall_ms": 10.0, "cpu_ms": 8.0, "python_peak_delta_bytes": 100,
                "input_json_bytes": 20, "output_json_bytes": 30,
                "resource_profile": profile,
            },
            {
                "engine_type": "subject", "subject": "mathematics",
                "capability": "safe_arithmetic", "ok": False, "status": "resource_limit",
                "wall_ms": 20.0, "cpu_ms": 12.0, "python_peak_delta_bytes": 200,
                "input_json_bytes": 40, "output_json_bytes": 10,
                "resource_profile": profile,
            },
        ]
        summary = _summarize(records)
        self.assertEqual(len(summary), 1)
        self.assertEqual(summary[0]["calls"], 2)
        self.assertEqual(summary[0]["successful_calls"], 1)
        self.assertEqual(summary[0]["failed_calls"], 1)
        self.assertEqual(summary[0]["wall_ms_median"], 15.0)
        self.assertEqual(summary[0]["wall_ms_max"], 20.0)
        self.assertEqual(summary[0]["python_peak_delta_bytes_max"], 200)
        self.assertEqual(summary[0]["resource_profile"], profile)


if __name__ == "__main__":
    unittest.main()

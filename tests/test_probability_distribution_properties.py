import math
import unittest

from src.engines.global_core import GlobalCore


class ProbabilityDistributionProperties(unittest.TestCase):
    def setUp(self):
        self.core = GlobalCore()

    def execute(self, operation, x=None):
        payload = {
            "distribution": "binom",
            "parameters": {"n": 20, "p": 0.3},
            "operation": operation,
        }
        if x is not None:
            payload["x"] = x
        result = self.core.route("statistics", "probability_distribution", payload)
        self.assertTrue(result.get("ok"), result)
        self.assertTrue(result["result"].get("ok"), result)
        return result["result"]

    def test_binomial_probability_mass_sums_to_one(self):
        result = self.execute("pmf", list(range(21)))
        self.assertTrue(math.isclose(sum(result["value"]), 1.0,
                                     rel_tol=1e-12, abs_tol=1e-12))

    def test_binomial_cdf_is_monotonic_and_bounded(self):
        result = self.execute("cdf", list(range(21)))
        values = result["value"]
        self.assertTrue(all(0 <= value <= 1 for value in values))
        self.assertTrue(all(left <= right for left, right in zip(values, values[1:])))
        self.assertAlmostEqual(values[0], 0.7 ** 20, places=12)
        self.assertAlmostEqual(values[-1], 1.0, places=12)

    def test_fractional_discrete_cdf_uses_floor_event_semantics(self):
        integer = self.execute("cdf", 4)["value"]
        fractional = self.execute("cdf", 4.9)["value"]
        self.assertAlmostEqual(integer, fractional, places=14)


if __name__ == "__main__":
    unittest.main()

"""Independent numerical and structural oracles for high-priority subject tools."""
import math
import unittest

from src.engines.global_core import GlobalCore


class SubjectEngineIndependentOracleTests(unittest.TestCase):
    def setUp(self):
        self.core = GlobalCore()

    def execute(self, subject, capability, payload):
        response = self.core.route(subject, capability, payload)
        self.assertTrue(response.get("ok"), (subject, capability, response))
        self.assertEqual(response.get("subject"), subject)
        self.assertEqual(response.get("status"), "executed")
        result = response.get("result")
        self.assertIsInstance(result, dict)
        self.assertTrue(result.get("ok"), (subject, capability, result))
        return result

    def test_quadratic_roots_match_independent_substitution_oracle(self):
        result = self.execute("mathematics", "linear_equation", {"equation": "x^2 - 4 = 0"})
        roots = sorted(float(value) for value in result["solutions"])
        self.assertEqual(roots, [-2.0, 2.0])
        for root in roots:
            self.assertAlmostEqual(root * root - 4.0, 0.0, places=12)
        self.assertEqual(result["degree"], 2)

    def test_descriptive_statistics_match_hand_calculated_values(self):
        result = self.execute("statistics", "descriptive_statistics", {"values": [1, 2, 3, 4, 5]})
        self.assertEqual(result["n"], 5)
        self.assertAlmostEqual(result["mean"], 3.0, places=12)
        self.assertAlmostEqual(result["median"], 3.0, places=12)
        self.assertAlmostEqual(result["population_variance"], 2.0, places=12)
        self.assertAlmostEqual(result["sample_variance"], 2.5, places=12)
        self.assertAlmostEqual(result["first_quartile"], 2.0, places=12)
        self.assertAlmostEqual(result["third_quartile"], 4.0, places=12)

    def test_frequency_table_matches_independent_counter(self):
        result = self.execute("statistics", "frequency_table", {"values": [1, 1, 2, 3]})
        self.assertEqual(
            [(row["value"], row["frequency"]) for row in result["table"]],
            [(1.0, 2), (2.0, 1), (3.0, 1)],
        )
        self.assertAlmostEqual(sum(row["relative_frequency"] for row in result["table"]), 1.0, places=12)

    def test_pearson_correlation_matches_hand_calculated_covariance(self):
        result = self.execute("statistics", "pearson_correlation", {"x": [1, 2, 3, 4], "y": [2, 4, 6, 8]})
        self.assertAlmostEqual(result["pearson_r"], 1.0, places=12)
        self.assertAlmostEqual(result["population_covariance"], 2.5, places=12)

    def test_one_sample_t_statistic_matches_independent_standard_error(self):
        values = [2, 3, 4, 5, 6]
        result = self.execute("statistics", "one_sample_t_test", {"values": values, "population_mean": 0})
        sample_mean = sum(values) / len(values)
        sample_variance = sum((value - sample_mean) ** 2 for value in values) / (len(values) - 1)
        expected_t = sample_mean / math.sqrt(sample_variance / len(values))
        self.assertEqual(result["degrees_of_freedom"], 4)
        self.assertAlmostEqual(result["sample_mean"], sample_mean, places=12)
        self.assertAlmostEqual(result["t_statistic"], expected_t, places=10)

    def test_binomial_pmf_matches_exact_combinatorial_probability(self):
        result = self.execute("statistics", "probability_distribution", {
            "distribution": "binom", "parameters": {"n": 10, "p": 0.5}, "operation": "pmf", "x": 5,
        })
        expected = math.comb(10, 5) * (0.5 ** 10)
        self.assertAlmostEqual(result["value"], expected, places=12)
        self.assertAlmostEqual(result["value"], 0.24609375, places=12)

    def test_constant_acceleration_matches_kinematic_equations(self):
        result = self.execute("physics", "linear_kinematics", {
            "initial_velocity_m_s": 2, "acceleration_m_s2": 3, "time_s": 4,
        })
        self.assertAlmostEqual(result["final_velocity_m_s"], 14.0, places=12)
        self.assertAlmostEqual(result["displacement_m"], 32.0, places=12)

    def test_projectile_motion_matches_independent_vector_decomposition(self):
        speed, angle_deg, gravity = 20.0, 45.0, 9.80665
        theta = math.radians(angle_deg)
        vx, vy = speed * math.cos(theta), speed * math.sin(theta)
        expected_time = 2 * vy / gravity
        result = self.execute("physics", "projectile_motion", {
            "speed_m_s": speed, "angle_deg": angle_deg, "gravity_m_s2": gravity,
        })
        self.assertAlmostEqual(result["flight_time_s"], expected_time, places=10)
        self.assertAlmostEqual(result["horizontal_range_m"], vx * expected_time, places=10)
        self.assertAlmostEqual(result["maximum_height_m"], vy ** 2 / (2 * gravity), places=10)

    def test_reaction_balance_conserves_each_element(self):
        result = self.execute("chemistry", "reaction_balance", {
            "reactants": ["H2", "O2"], "products": ["H2O"],
        })
        self.assertEqual(result["reactants"], {"H2": 2, "O2": 1})
        self.assertEqual(result["products"], {"H2O": 2})
        self.assertEqual(2 * result["reactants"]["H2"], 2 * result["products"]["H2O"])
        self.assertEqual(2 * result["reactants"]["O2"], result["products"]["H2O"])

    def test_dna_sequence_analysis_matches_independent_base_counts(self):
        result = self.execute("biology", "dna_sequence_analysis", {"sequence": "ACGTN"})
        self.assertEqual(result["length_bases"], 5)
        self.assertEqual(result["base_counts"], {"A": 1, "C": 1, "G": 1, "T": 1, "N": 1})
        self.assertEqual(result["known_bases"], 4)
        self.assertAlmostEqual(result["gc_percent_of_known_bases"], 50.0, places=12)
        self.assertEqual(result["complement"], "TGCAN")
        self.assertEqual(result["reverse_complement"], "NACGT")
        self.assertEqual(result["rna_transcript"], "ACGUN")

    def test_kepler_period_matches_independent_earth_orbit_reference(self):
        result = self.execute("astronomy", "kepler_orbital_period", {
            "semi_major_axis_au": 1, "central_mass_solar": 1,
        })
        self.assertAlmostEqual(result["orbital_period_days"], 365.256, delta=0.02)
        self.assertAlmostEqual(result["orbital_period_years"], 1.0, delta=0.001)

    def test_python_static_analysis_reports_structure_without_execution(self):
        result = self.execute("computer_science", "python_static_analysis", {
            "code": "def add(a, b):\n    return a + b\n",
        })
        self.assertTrue(result["valid_syntax"])
        self.assertEqual(result["metrics"]["function_count"], 1)
        self.assertEqual(result["metrics"]["decision_point_count"], 0)
        self.assertEqual(result["functions"][0]["name"], "add")
        self.assertEqual(result["risk_summary"]["finding_count"], 0)
        self.assertIn("no imports, execution", result["analysis_scope"].lower())

    def test_ohms_law_matches_independent_voltage_current_ratio(self):
        result = self.execute("electronics", "ohms_law", {
            "voltage_v": 12, "current_a": 2, "resistance_ohm": None,
        })
        self.assertAlmostEqual(result["resistance_ohm"], 6.0, places=12)
        self.assertAlmostEqual(result["voltage_v"], result["current_a"] * result["resistance_ohm"], places=12)


if __name__ == "__main__":
    unittest.main()

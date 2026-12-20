"""Independent circuit-law and transfer-function checks for ElectronicsEngine."""
import math
import unittest

from src.engines.electronics_engine import ElectronicsEngine


class ElectronicsEngineOracleTests(unittest.TestCase):
    def setUp(self):
        self.engine = ElectronicsEngine()

    def execute(self, capability, payload):
        result = self.engine.execute(capability, payload)
        self.assertTrue(result.get("ok"), result)
        return result["result"]

    def test_ohms_law_solves_each_missing_quantity_against_independent_equation(self):
        voltage = self.execute("ohms_law", {
            "voltage_v": 12.0, "resistance_ohm": 6.0, "current_a": None,
        })
        self.assertAlmostEqual(voltage["current_a"], 2.0, places=12)
        self.assertAlmostEqual(voltage["voltage_v"], voltage["current_a"] * voltage["resistance_ohm"], places=12)

        resistance = self.execute("ohms_law", {
            "voltage_v": 12.0, "current_a": 3.0, "resistance_ohm": None,
        })
        self.assertAlmostEqual(resistance["resistance_ohm"], 4.0, places=12)
        self.assertAlmostEqual(resistance["voltage_v"], resistance["current_a"] * resistance["resistance_ohm"], places=12)

        current = self.execute("ohms_law", {
            "voltage_v": None, "current_a": 2.0, "resistance_ohm": 5.0,
        })
        self.assertAlmostEqual(current["voltage_v"], 10.0, places=12)
        self.assertAlmostEqual(current["voltage_v"], current["current_a"] * current["resistance_ohm"], places=12)

    def test_rc_low_pass_cutoff_gain_and_phase_match_closed_form(self):
        resistance, capacitance = 1_000.0, 1e-6
        frequencies = [1.0, 1.0 / (2.0 * math.pi * resistance * capacitance), 100_000.0]
        result = self.execute("rc_low_pass_response", {
            "resistance_ohm": resistance,
            "capacitance_f": capacitance,
            "frequencies_hz": frequencies,
        })
        cutoff = 1.0 / (2.0 * math.pi * resistance * capacitance)
        self.assertAlmostEqual(result["time_constant_s"], resistance * capacitance, places=15)
        self.assertAlmostEqual(result["cutoff_frequency_hz"], cutoff, places=12)
        response = result["frequency_response"]
        self.assertEqual(len(response), len(frequencies))
        for row, frequency in zip(response, frequencies):
            omega_tau = 2.0 * math.pi * frequency * resistance * capacitance
            expected_gain_db = 20.0 * math.log10(1.0 / math.sqrt(1.0 + omega_tau ** 2))
            expected_phase_deg = -math.degrees(math.atan(omega_tau))
            self.assertAlmostEqual(row["gain_db"], expected_gain_db, places=8)
            self.assertAlmostEqual(row["phase_deg"], expected_phase_deg, places=8)
        self.assertAlmostEqual(response[1]["gain_db"], -3.0102999566, places=7)
        self.assertLess(response[2]["gain_db"], response[1]["gain_db"])


if __name__ == "__main__":
    unittest.main()

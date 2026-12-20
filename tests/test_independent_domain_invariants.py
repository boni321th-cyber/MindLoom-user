"""Independent domain invariants for deterministic subject-engine capabilities.

These tests use supplied inputs only; they do not seed production topic knowledge.
Expected relationships are calculated independently from the engine outputs.
"""
import math
import unittest

from src.engines.astronomy_engine import AstronomyEngine
from src.engines.biology_engine import BiologyEngine
from src.engines.chemistry_engine import ChemistryEngine
from src.engines.economics_engine import EconomicsEngine
from src.engines.electronics_engine import ElectronicsEngine
from src.engines.geography_engine import GeographyEngine
from src.engines.physics_engine import PhysicsEngine


def result(engine, capability, payload):
    response = engine.execute(capability, payload)
    assert response.get("ok") is True, response
    value = response.get("result")
    assert isinstance(value, dict) and value.get("ok") is True, response
    return value


class IndependentDomainInvariantTests(unittest.TestCase):
    def test_biology_reverse_complement_is_an_involution_and_counts_conserve_length(self):
        engine = BiologyEngine()
        sequence = "ACGTRYSWKMBDHVN"
        first = result(engine, "dna_sequence_analysis", {"sequence": sequence})
        second = result(engine, "dna_sequence_analysis", {"sequence": first["reverse_complement"]})
        self.assertEqual(second["reverse_complement"], sequence)
        self.assertEqual(sum(first["base_counts"].values()), len(sequence))
        self.assertEqual(first["known_bases"] + first["ambiguous_bases"], len(sequence))
        self.assertEqual(first["length_bases"], len(sequence))

    def test_chemistry_stoichiometry_conserves_each_element_independently(self):
        engine = ChemistryEngine()
        balanced = result(engine, "reaction_balance", {
            "reactants": ["C2H6", "O2"], "products": ["CO2", "H2O"],
        })
        coefficients = balanced["coefficients"]
        self.assertEqual(coefficients, [2, 7, 4, 6])
        # Independent atom ledger for the supplied formulae, not engine parser output.
        formula_atoms = [
            {"C": 2, "H": 6}, {"O": 2}, {"C": 1, "O": 2}, {"H": 2, "O": 1},
        ]
        for element in ("C", "H", "O"):
            left = sum(coefficients[i] * formula_atoms[i].get(element, 0) for i in (0, 1))
            right = sum(coefficients[i] * formula_atoms[i].get(element, 0) for i in (2, 3))
            self.assertEqual(left, right, element)
        self.assertEqual(math.gcd(*coefficients), 1)

    def test_economics_equilibrium_clears_both_markets_and_elasticity_is_direction_symmetric(self):
        engine = EconomicsEngine()
        market = result(engine, "market_equilibrium", {
            "demand_intercept": 100, "demand_slope": 2,
            "supply_intercept": 10, "supply_slope": 3,
        })
        price, quantity = market["equilibrium_price"], market["equilibrium_quantity"]
        self.assertAlmostEqual(quantity, 100 - 2 * price, places=10)
        self.assertAlmostEqual(quantity, 10 + 3 * price, places=10)
        forward = result(engine, "price_elasticity", {
            "quantity_initial": 10, "quantity_final": 8,
            "price_initial": 2, "price_final": 3,
        })
        reverse = result(engine, "price_elasticity", {
            "quantity_initial": 8, "quantity_final": 10,
            "price_initial": 3, "price_final": 2,
        })
        self.assertAlmostEqual(forward["arc_price_elasticity"], reverse["arc_price_elasticity"], places=12)

    def test_geography_distance_is_symmetric_and_invariant_to_common_longitude_rotation(self):
        engine = GeographyEngine()
        points = {"lat1": 12.0, "lon1": 30.0, "lat2": -8.0, "lon2": 75.0}
        forward = result(engine, "great_circle_distance", points)
        reverse = result(engine, "great_circle_distance", {
            "lat1": points["lat2"], "lon1": points["lon2"],
            "lat2": points["lat1"], "lon2": points["lon1"],
        })
        shifted = result(engine, "great_circle_distance", {
            **points, "lon1": points["lon1"] + 100, "lon2": points["lon2"] + 100,
        })
        self.assertAlmostEqual(forward["great_circle_distance_m"], reverse["great_circle_distance_m"], places=6)
        self.assertAlmostEqual(forward["great_circle_distance_m"], shifted["great_circle_distance_m"], places=6)
        self.assertGreaterEqual(forward["great_circle_distance_m"], 0)

    def test_physics_constant_acceleration_obeys_time_composition(self):
        engine = PhysicsEngine()
        whole = result(engine, "linear_kinematics", {
            "initial_velocity_m_s": 3, "acceleration_m_s2": 2, "time_s": 7,
        })
        first = result(engine, "linear_kinematics", {
            "initial_velocity_m_s": 3, "acceleration_m_s2": 2, "time_s": 3,
        })
        second = result(engine, "linear_kinematics", {
            "initial_velocity_m_s": first["final_velocity_m_s"],
            "acceleration_m_s2": 2, "time_s": 4,
        })
        self.assertAlmostEqual(whole["final_velocity_m_s"], second["final_velocity_m_s"], places=12)
        self.assertAlmostEqual(
            whole["displacement_m"],
            first["displacement_m"] + second["displacement_m"], places=12,
        )

    def test_electronics_ohms_law_solution_satisfies_voltage_current_resistance_identity(self):
        engine = ElectronicsEngine()
        solved = result(engine, "ohms_law", {"voltage_v": 24, "resistance_ohm": 8})
        self.assertAlmostEqual(solved["current_a"], 3, places=12)
        self.assertAlmostEqual(solved["voltage_v"], solved["current_a"] * solved["resistance_ohm"], places=12)

    def test_astronomy_kepler_period_has_expected_two_body_scaling(self):
        engine = AstronomyEngine()
        base = result(engine, "kepler_orbital_period", {
            "semi_major_axis_au": 1, "central_mass_solar": 1,
        })
        doubled_axis = result(engine, "kepler_orbital_period", {
            "semi_major_axis_au": 2, "central_mass_solar": 1,
        })
        doubled_mass = result(engine, "kepler_orbital_period", {
            "semi_major_axis_au": 1, "central_mass_solar": 2,
        })
        self.assertAlmostEqual(doubled_axis["orbital_period_seconds"] / base["orbital_period_seconds"],
                               2 ** 1.5, places=10)
        self.assertAlmostEqual(doubled_mass["orbital_period_seconds"] / base["orbital_period_seconds"],
                               2 ** -0.5, places=10)


if __name__ == "__main__":
    unittest.main()

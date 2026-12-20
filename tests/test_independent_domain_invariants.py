"""Independent domain invariants for deterministic subject-engine capabilities.

These tests use supplied inputs only; they do not seed production topic knowledge.
Expected relationships are calculated independently from the engine outputs.
"""
import ast
import math
import unittest

from src.engines.astronomy_engine import AstronomyEngine
from src.engines.accounting_finance_engine import AccountingFinanceEngine
from src.engines.arts_design_engine import ArtsDesignEngine
from src.engines.business_management_engine import BusinessManagementEngine
from src.engines.engineering_engine import EngineeringEngine
from src.engines.history_engine import HistoryEngine
from src.engines.ict_engine import ICTEngine
from src.engines.law_engine import LawEngine
from src.engines.music_engine import MusicEngine
from src.engines.political_science_engine import PoliticalScienceEngine
from src.engines.psychology_engine import PsychologyEngine
from src.engines.sociology_anthropology_engine import SociologyAnthropologyEngine
from src.engines.biology_engine import BiologyEngine
from src.engines.bangla_engine import BanglaEngine
from src.engines.computer_science_engine import ComputerScienceEngine
from src.engines.english_engine import EnglishEngine
from src.engines.chemistry_engine import ChemistryEngine
from src.engines.economics_engine import EconomicsEngine
from src.engines.electronics_engine import ElectronicsEngine
from src.engines.geography_engine import GeographyEngine
from src.engines.health_sports_science_engine import HealthSportsScienceEngine
from src.engines.physics_engine import PhysicsEngine
from src.engines.philosophy_ethics_engine import PhilosophyEthicsEngine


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


    def test_accounting_straight_line_depreciation_conserves_depreciable_amount(self):
        value = result(AccountingFinanceEngine(), "straight_line_depreciation", {
            "asset_cost": 125000, "salvage_value": 5000, "useful_life_years": 10,
        })
        self.assertAlmostEqual(value["annual_depreciation"] * 10, 120000, places=9)
        self.assertAlmostEqual(value["monthly_depreciation"] * 120, 120000, places=9)

    def test_arts_wcag_contrast_is_symmetric_and_black_white_is_twenty_one(self):
        engine = ArtsDesignEngine()
        black_white = result(engine, "color_contrast", {
            "foreground": "#000000", "background": "#FFFFFF",
        })
        reverse = result(engine, "color_contrast", {
            "foreground": "#FFFFFF", "background": "#000000",
        })
        same = result(engine, "color_contrast", {
            "foreground": "#777777", "background": "#777777",
        })
        self.assertAlmostEqual(black_white["contrast_ratio"], 21.0, places=4)
        self.assertAlmostEqual(black_white["contrast_ratio"], reverse["contrast_ratio"], places=4)
        self.assertAlmostEqual(same["contrast_ratio"], 1.0, places=4)

    def test_business_discounted_cash_flow_matches_independent_period_sum(self):
        value = result(BusinessManagementEngine(), "discounted_cash_flow", {
            "initial_investment": 1000, "cash_flows": [600, 600], "discount_rate": 0.1,
        })
        expected_periods = [600 / 1.1, 600 / (1.1 ** 2)]
        self.assertAlmostEqual(value["present_value_by_period"][0], expected_periods[0], places=10)
        self.assertAlmostEqual(value["present_value_by_period"][1], expected_periods[1], places=10)
        self.assertAlmostEqual(value["net_present_value"], sum(expected_periods) - 1000, places=10)

    def test_engineering_beam_reactions_balance_load_and_deflection_scales_linearly(self):
        engine = EngineeringEngine()
        inputs = {"point_load_n": 1000, "span_m": 2, "youngs_modulus_gpa": 200, "second_moment_mm4": 1e6}
        base = result(engine, "simply_supported_beam_center_load", inputs)
        doubled = result(engine, "simply_supported_beam_center_load", {**inputs, "point_load_n": 2000})
        self.assertAlmostEqual(2 * base["support_reaction_each_n"], inputs["point_load_n"], places=10)
        self.assertAlmostEqual(base["maximum_bending_moment_n_m"], inputs["point_load_n"] * inputs["span_m"] / 4, places=10)
        self.assertAlmostEqual(doubled["maximum_midspan_deflection_mm"], 2 * base["maximum_midspan_deflection_mm"], places=10)

    def test_engineering_thermal_expansion_is_linear_in_temperature_change(self):
        engine = EngineeringEngine()
        inputs = {"original_length_m": 12, "linear_expansion_per_c": 1.2e-5, "temperature_change_c": 25}
        base = result(engine, "thermal_expansion", inputs)
        doubled = result(engine, "thermal_expansion", {**inputs, "temperature_change_c": 50})
        self.assertAlmostEqual(base["length_change_m"], 12 * 1.2e-5 * 25, places=14)
        self.assertAlmostEqual(doubled["length_change_m"], 2 * base["length_change_m"], places=14)
        self.assertAlmostEqual(base["final_length_m"], 12 + base["length_change_m"], places=14)

    def test_history_timeline_elapsed_and_inclusive_days_obey_calendar_identity(self):
        value = result(HistoryEngine(), "timeline_interval_analysis", {
            "start_date": "2024-02-28", "end_date": "2024-03-01",
        })
        self.assertEqual(value["elapsed_days"], 2)
        self.assertEqual(value["inclusive_calendar_days"], 3)
        self.assertAlmostEqual(value["elapsed_weeks"], 2 / 7, places=14)

    def test_political_allocations_conserve_total_seats(self):
        parties = [
            {"name": "A", "votes": 1000},
            {"name": "B", "votes": 700},
            {"name": "C", "votes": 300},
        ]
        engine = PoliticalScienceEngine()
        dhondt = result(engine, "dhondt_seat_allocation", {"parties": parties, "seats": 17})
        hamilton = result(engine, "largest_remainder_allocation", {"parties": parties, "seats": 17})
        self.assertEqual(sum(row["seats"] for row in dhondt["results"]), 17)
        self.assertEqual(sum(row["seats"] for row in hamilton["results"]), 17)
        self.assertEqual(sum(row["votes"] for row in hamilton["results"]), 2000)

    def test_psychology_z_scores_have_zero_mean_unit_population_variance_and_scale_invariance(self):
        engine = PsychologyEngine()
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        base = result(engine, "z_score_standardization", {"values": values})
        shifted_scaled = result(engine, "z_score_standardization", {
            "values": [7 + 3 * value for value in values],
        })
        scores = base["z_scores"]
        self.assertAlmostEqual(sum(scores) / len(scores), 0.0, places=12)
        self.assertAlmostEqual(sum(score * score for score in scores) / len(scores), 1.0, places=12)
        for left, right in zip(scores, shifted_scaled["z_scores"]):
            self.assertAlmostEqual(left, right, places=12)

    def test_sociology_shannon_entropy_and_gini_obey_known_bounds_and_scale_invariance(self):
        engine = SociologyAnthropologyEngine()
        uniform = result(engine, "shannon_diversity", {"counts": {"A": 10, "B": 10, "C": 10, "D": 10}})
        concentrated = result(engine, "shannon_diversity", {"counts": {"A": 40, "B": 0, "C": 0, "D": 0}})
        gini = result(engine, "gini_coefficient", {"values": [0, 0, 10, 10]})
        scaled_gini = result(engine, "gini_coefficient", {"values": [0, 0, 1000, 1000]})
        self.assertAlmostEqual(uniform["shannon_entropy_nats"], math.log(4), places=12)
        self.assertAlmostEqual(uniform["effective_number_of_categories"], 4.0, places=12)
        self.assertAlmostEqual(concentrated["shannon_entropy_nats"], 0.0, places=12)
        self.assertAlmostEqual(gini["gini_coefficient"], 0.5, places=12)
        self.assertAlmostEqual(gini["gini_coefficient"], scaled_gini["gini_coefficient"], places=12)

    def test_ict_base_conversion_round_trip_preserves_integer_value(self):
        engine = ICTEngine()
        binary = result(engine, "base_conversion", {
            "value": "110101101", "source_base": 2, "target_base": 16,
        })
        back = result(engine, "base_conversion", {
            "value": binary["result"], "source_base": 16, "target_base": 2,
        })
        self.assertEqual(int(binary["result"], 16), int("110101101", 2))
        self.assertEqual(back["result"], "110101101")

    def test_music_midi_frequency_doubles_for_each_twelve_semitones(self):
        engine = MusicEngine()
        lower = result(engine, "midi_pitch_frequency", {"midi_note": 69})
        upper = result(engine, "midi_pitch_frequency", {"midi_note": 81})
        self.assertEqual(lower["note_name"], "A4")
        self.assertEqual(upper["note_name"], "A5")
        self.assertAlmostEqual(upper["frequency_hz"] / lower["frequency_hz"], 2.0, places=12)

    def test_law_citation_completeness_requires_identifier_without_claiming_validity(self):
        engine = LawEngine()
        valid_shape = result(engine, "legal_citation_completeness", {
            "jurisdiction": "Example jurisdiction", "court": "Example court",
            "year": "2020", "case_name": "Example v Example", "reporter": "Example Reports",
        })
        self.assertEqual(valid_shape["completeness"], "minimum_fields_present")
        missing_identifier = engine.execute("legal_citation_completeness", {
            "jurisdiction": "Example jurisdiction", "court": "Example court",
            "year": "2020", "case_name": "Example v Example",
        })["result"]
        self.assertFalse(missing_identifier["ok"])
        self.assertEqual(missing_identifier["error"], "at_least_one_citation_identifier_required")


    def test_health_training_load_summary_matches_independent_weekly_formula(self):
        daily = [100, 120, 80, 0, 150, 90, 60]
        value = result(HealthSportsScienceEngine(), "weekly_training_load_summary", {
            "daily_loads": daily,
        })
        mean = sum(daily) / 7
        deviation = math.sqrt(sum((item - mean) ** 2 for item in daily) / 7)
        expected_monotony = mean / deviation
        self.assertAlmostEqual(value["weekly_load"], sum(daily), places=12)
        self.assertAlmostEqual(value["mean_daily_load"], mean, places=12)
        self.assertAlmostEqual(value["training_monotony"], expected_monotony, places=12)
        self.assertAlmostEqual(value["training_strain"], sum(daily) * expected_monotony, places=10)

    def test_philosophy_tautology_truth_table_is_true_for_every_assignment(self):
        value = result(PhilosophyEthicsEngine(), "propositional_truth_table", {
            "expression": "A OR NOT A",
        })
        self.assertEqual(value["classification"], "tautology")
        self.assertEqual(len(value["rows"]), 2)
        self.assertTrue(all(row["result"] is True for row in value["rows"]))

    def test_bangla_unicode_normalization_is_idempotent_and_preserves_tokens(self):
        engine = BanglaEngine()
        raw = "  বাংলা   ভাষা\nশিখি।  "
        first = result(engine, "text_normalization_profile", {"text": raw})
        second = result(engine, "text_normalization_profile", {"text": first["normalized_text"]})
        self.assertEqual(second["normalized_text"], first["normalized_text"])
        self.assertFalse(second["changed"])
        self.assertEqual(first["bangla_token_count"], 3)
        self.assertEqual(first["unique_bangla_token_count"], 3)

    def test_english_flesch_score_matches_independent_monosyllable_reference(self):
        value = result(EnglishEngine(), "reading_level_estimate", {
            "text": "Cat sat. Dog ran.",
        })
        expected = 206.835 - 1.015 * (4 / 2) - 84.6 * (4 / 4)
        self.assertEqual(value["estimated_syllable_count"], 4)
        self.assertAlmostEqual(value["flesch_reading_ease"], round(expected, 2), places=2)
        self.assertEqual(value["reading_ease_band"], "very_easy")

    def test_computer_science_static_analysis_matches_independent_ast_counts_without_execution(self):
        code = "def add(a, b):\n    if a > 0:\n        return a + b\n    raise RuntimeError('analysis must not execute source')\n"
        expected_tree = ast.parse(code)
        expected_functions = sum(isinstance(node, ast.FunctionDef) for node in ast.walk(expected_tree))
        value = result(ComputerScienceEngine(), "python_static_analysis", {"code": code})
        self.assertEqual(value["metrics"]["function_count"], expected_functions)
        self.assertTrue(value["valid_syntax"])
        self.assertEqual(value["risk_summary"]["finding_count"], 0)


if __name__ == "__main__":
    unittest.main()

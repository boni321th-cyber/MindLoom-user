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

    def test_linear_algebra_matches_exact_matrix_oracle(self):
        result = self.execute("mathematics", "linear_algebra", {
            "matrix": [[1, 2], [3, 4]], "vector": [5, 11], "include_eigenvalues": True,
        })
        self.assertEqual(result["shape"], [2, 2])
        self.assertEqual(result["rank"], 2)
        self.assertEqual(result["determinant"], "-2")
        self.assertEqual(result["inverse"], [["-2", "1"], ["3/2", "-1/2"]])
        self.assertEqual(result["solution"], ["1", "2"])
        self.assertTrue(result["verification"]["matrix_times_inverse_is_identity"])
        self.assertTrue(result["verification"]["matrix_times_solution_equals_vector"])
        self.assertEqual(result["eigenvalues_status"], "computed")

    def test_symbolic_calculus_derivative_and_integrals_match_closed_form(self):
        derivative = self.execute("mathematics", "symbolic_calculus", {
            "expression": "x^3 + 2*x", "operation": "differentiate", "order": 1,
        })
        self.assertEqual(derivative["result_expression"], "3*x**2 + 2")
        self.assertIsNone(derivative["verification_passed"])
        self.assertEqual(3 * 2 ** 2 + 2, 14)

        antiderivative = self.execute("mathematics", "symbolic_calculus", {
            "expression": "x^2", "operation": "integrate",
        })
        self.assertEqual(antiderivative["result_expression"], "x**3/3")
        self.assertTrue(antiderivative["verification_passed"])

        definite = self.execute("mathematics", "symbolic_calculus", {
            "expression": "x", "operation": "integrate", "lower_limit": 0, "upper_limit": 1,
        })
        self.assertAlmostEqual(definite["numeric_value"], 0.5, places=12)

    def test_numerical_ode_matches_analytic_exponential_solution(self):
        result = self.execute("mathematics", "numerical_ode", {
            "rhs": "y", "x0": 0, "y0": 1, "x_end": 1, "samples": 11,
            "rtol": 1e-9, "atol": 1e-12,
        })
        self.assertEqual(len(result["points"]), 11)
        self.assertAlmostEqual(result["final_value"], math.e, delta=1e-7)
        self.assertLess(result["function_evaluations"], 20_000)
        self.assertEqual(result["method"], "SciPy solve_ivp RK45")

    def test_numerical_ode_rejects_code_execution_payloads(self):
        from src.engines.numerical_ode_executor import NumericalODEExecutor

        result = NumericalODEExecutor().solve(
            "__import__('os').system('id')", x0=0, y0=1, x_end=1,
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "invalid_input")

    def test_symbolic_calculus_rejects_arbitrary_function_calls(self):
        from src.engines.symbolic_calculus_executor import SymbolicCalculusExecutor

        result = SymbolicCalculusExecutor().compute(
            "__import__('os').system('id')", operation="differentiate",
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "parse_or_compute_error")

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

    def test_price_elasticity_matches_independent_midpoint_formula(self):
        result = self.execute("economics", "price_elasticity", {
            "quantity_initial": 100, "quantity_final": 80,
            "price_initial": 10, "price_final": 12,
        })
        expected = ((80 - 100) / ((100 + 80) / 2)) / ((12 - 10) / ((10 + 12) / 2))
        self.assertAlmostEqual(result["arc_price_elasticity"], expected, places=12)
        self.assertEqual(result["classification"], "elastic")
        self.assertEqual(result["method"], "midpoint")

    def test_ohms_law_matches_independent_voltage_current_ratio(self):
        result = self.execute("electronics", "ohms_law", {
            "voltage_v": 12, "current_a": 2, "resistance_ohm": None,
        })
        self.assertAlmostEqual(result["resistance_ohm"], 6.0, places=12)
        self.assertAlmostEqual(result["voltage_v"], result["current_a"] * result["resistance_ohm"], places=12)


    def test_ict_base_conversion_matches_integer_arithmetic(self):
        result = self.execute("ict", "base_conversion", {
            "value": "101101", "source_base": 2, "target_base": 10,
        })
        self.assertEqual(result["decimal"], 45)
        self.assertEqual(result["result"], "45")

    def test_geography_haversine_matches_one_degree_equatorial_reference(self):
        result = self.execute("geography", "great_circle_distance", {
            "lat1": 0, "lon1": 0, "lat2": 0, "lon2": 1,
        })
        expected_km = 6_371_008.8 * math.pi / 180 / 1000
        self.assertAlmostEqual(result["great_circle_distance_km"], expected_km, places=8)

    def test_music_midi_a4_matches_concert_pitch(self):
        result = self.execute("music", "midi_pitch_frequency", {"midi_note": 69})
        self.assertEqual(result["note_name"], "A4")
        self.assertAlmostEqual(result["frequency_hz"], 440.0, places=12)

    def test_economics_linear_market_equilibrium_matches_algebra(self):
        result = self.execute("economics", "market_equilibrium", {
            "demand_intercept": 100, "demand_slope": 2,
            "supply_intercept": 10, "supply_slope": 1,
        })
        self.assertAlmostEqual(result["equilibrium_price"], 30.0, places=12)
        self.assertAlmostEqual(result["equilibrium_quantity"], 40.0, places=12)
        self.assertAlmostEqual(result["consumer_surplus"], 400.0, places=12)
        self.assertAlmostEqual(result["producer_surplus"], 800.0, places=12)

    def test_accounting_ratios_match_independent_statement_arithmetic(self):
        result = self.execute("accounting_finance", "financial_ratios", {
            "current_assets": 200, "current_liabilities": 100,
            "total_liabilities": 300, "total_equity": 150,
            "revenue": 1000, "cost_of_goods_sold": 600,
            "operating_income": 100, "net_income": 80,
        })
        ratios = result["ratios"]
        self.assertAlmostEqual(ratios["current_ratio"], 2.0, places=12)
        self.assertAlmostEqual(ratios["debt_to_equity"], 2.0, places=12)
        self.assertAlmostEqual(ratios["gross_margin"], 0.4, places=12)
        self.assertAlmostEqual(ratios["operating_margin"], 0.1, places=12)
        self.assertAlmostEqual(ratios["net_margin"], 0.08, places=12)

    def test_arts_design_black_white_contrast_matches_wcag_reference(self):
        result = self.execute("arts_design", "color_contrast", {
            "foreground": "#000000", "background": "#FFFFFF",
        })
        self.assertAlmostEqual(result["contrast_ratio"], 21.0, places=4)
        self.assertTrue(result["wcag_aaa_normal_text"])

    def test_business_break_even_matches_contribution_margin_arithmetic(self):
        result = self.execute("business_management", "break_even_analysis", {
            "fixed_cost": 1000, "price_per_unit": 25, "variable_cost_per_unit": 15,
        })
        self.assertAlmostEqual(result["contribution_per_unit"], 10.0, places=12)
        self.assertAlmostEqual(result["break_even_units_exact"], 100.0, places=12)
        self.assertEqual(result["break_even_units_whole"], 100)
        self.assertAlmostEqual(result["break_even_revenue_at_whole_units"], 2500.0, places=12)

    def test_engineering_axial_member_matches_stress_strain_oracle(self):
        result = self.execute("engineering", "axial_member_analysis", {
            "axial_force_n": 10000, "cross_section_area_mm2": 100,
            "length_mm": 1000, "youngs_modulus_gpa": 200,
            "yield_strength_mpa": 250,
        })
        expected_stress_mpa = 10000 / 100
        expected_strain = expected_stress_mpa / (200 * 1000)
        self.assertAlmostEqual(result["axial_stress_mpa"], expected_stress_mpa, places=12)
        self.assertAlmostEqual(result["engineering_strain"], expected_strain, places=12)
        self.assertAlmostEqual(result["axial_extension_mm"], expected_strain * 1000, places=12)
        self.assertAlmostEqual(result["yield_safety_factor"], 2.5, places=12)

    def test_health_sports_session_load_matches_duration_times_rpe(self):
        result = self.execute("health_sports_science", "session_training_load", {
            "sessions": [{"duration_minutes": 60, "session_rpe": 5}],
        })
        self.assertEqual(result["session_count"], 1)
        self.assertAlmostEqual(result["total_session_load_arbitrary_units"], 300.0, places=12)

    def test_history_chronology_sorts_supplied_dates_without_claiming_fact_check(self):
        result = self.execute("history", "chronology_audit", {
            "events": [
                {"label": "Later event", "date": "2020-01-01", "source": "User-supplied source"},
                {"label": "Earlier event", "date": "2019-12-31", "source": "User-supplied source"},
            ],
        })
        self.assertEqual([event["label"] for event in result["events"]], ["Earlier event", "Later event"])
        self.assertEqual(result["duplicate_dates"], [])
        self.assertIn("does not verify", result["limitations"])

    def test_law_citation_tool_checks_fields_not_legal_authority(self):
        result = self.execute("law", "legal_citation_completeness", {
            "jurisdiction": "Example", "court": "Example Court", "year": "2020",
            "case_name": "A v B", "neutral_citation": "2020 EX 1",
        })
        self.assertEqual(result["completeness"], "minimum_fields_present")
        self.assertEqual(result["citation_record"]["neutral_citation"], "2020 EX 1")
        self.assertIn("does not", result["limitations"])

    def test_philosophy_argument_tool_checks_structure_not_validity(self):
        result = self.execute("philosophy_ethics", "argument_structure", {
            "premises": ["P1"], "conclusion": "C", "inferential_link": "P1 supports C",
        })
        self.assertTrue(result["structure_complete"])
        self.assertEqual(result["premise_count"], 1)
        self.assertIn("does not establish", result["limitations"])

    def test_dhondt_allocation_matches_highest_averages_sequence(self):
        result = self.execute("political_science", "dhondt_seat_allocation", {
            "parties": [{"name": "A", "votes": 100}, {"name": "B", "votes": 80}],
            "seats": 3,
        })
        seats = {row["name"]: row["seats"] for row in result["results"]}
        self.assertEqual(seats, {"A": 2, "B": 1})
        self.assertEqual([item["party"] for item in result["allocation_order"]], ["A", "B", "A"])

    def test_psychology_likert_reverse_scoring_matches_scale_arithmetic(self):
        result = self.execute("psychology", "likert_scale_score", {
            "items": [
                {"label": "Direct item", "response": 4},
                {"label": "Reverse item", "response": 4, "reverse": True},
            ],
        })
        self.assertEqual([item["score"] for item in result["scored_items"]], [4, 2])
        self.assertEqual(result["total_score"], 6)
        self.assertAlmostEqual(result["mean_score"], 3.0, places=12)
        self.assertIn("not a validated", result["limitations"])

    def test_sociology_crosstab_matches_independent_category_counts(self):
        result = self.execute("sociology_anthropology", "categorical_crosstab", {
            "row_field": "group", "column_field": "choice",
            "records": [
                {"group": "A", "choice": "yes"},
                {"group": "A", "choice": "no"},
                {"group": "B", "choice": "yes"},
            ],
        })
        self.assertEqual(result["total_records"], 3)
        rows = {row["category"]: row for row in result["rows"]}
        self.assertEqual(rows["A"]["cells"], {"no": 1, "yes": 1})
        self.assertEqual(rows["B"]["cells"], {"no": 0, "yes": 1})
        self.assertAlmostEqual(rows["A"]["row_percentages"]["yes"], 50.0, places=12)

    def test_english_text_profile_matches_independent_token_count(self):
        result = self.execute("english", "text_profile", {
            "text": "Clear explanations help learners understand ideas.",
        })
        self.assertEqual(result["word_count"], 6)
        self.assertEqual(result["sentence_count"], 1)
        self.assertEqual(result["unique_word_count"], 6)

    def test_bangla_text_profile_matches_unicode_word_count(self):
        result = self.execute("bangla", "text_profile", {
            "text": "বাংলা ভাষা সুন্দর। বাংলা শেখা আনন্দের।",
        })
        self.assertEqual(result["bangla_word_count"], 6)
        self.assertEqual(result["sentence_count"], 2)
        self.assertEqual(result["unique_word_count"], 5)


if __name__ == "__main__":
    unittest.main()

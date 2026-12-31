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


    def test_price_elasticity_matches_independent_midpoint_formula(self):
        result = self.execute("economics", "price_elasticity", {
            "quantity_initial": 100, "quantity_final": 80,
            "price_initial": 10, "price_final": 12,
        })
        expected = ((80 - 100) / ((100 + 80) / 2)) / ((12 - 10) / ((10 + 12) / 2))
        self.assertAlmostEqual(expected, -11 / 9, places=12)
        self.assertAlmostEqual(result["arc_price_elasticity"], expected, places=12)
        self.assertEqual(result["classification"], "elastic")

    def test_spherical_polygon_area_matches_independent_one_degree_rectangle(self):
        result = self.execute("geography", "spherical_polygon_area", {
            "coordinates": [[0, 0], [0, 1], [1, 1], [1, 0]],
        })
        radius = 6_371_008.8
        expected = radius ** 2 * math.radians(1) * math.sin(math.radians(1))
        self.assertAlmostEqual(result["area_m2"], expected, delta=1.0)
        self.assertAlmostEqual(result["area_km2"], expected / 1_000_000, places=8)

    def test_ict_xor_truth_table_matches_boolean_definition(self):
        result = self.execute("ict", "truth_table", {"operator": "XOR"})
        self.assertEqual(
            [(row["A"], row["B"], row["Y"]) for row in result["rows"]],
            [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)],
        )
        for row in result["rows"]:
            self.assertEqual(bool(row["Y"]), bool(row["A"]) != bool(row["B"]))

    def test_ict_expression_truth_table_matches_independent_assignments(self):
        result = self.execute("ict", "boolean_expression_truth_table", {
            "expression": "A AND NOT B",
        })
        self.assertEqual(result["variables"], ["A", "B"])
        self.assertEqual(result["row_count"], 4)
        self.assertEqual(
            [(row["A"], row["B"], row["Y"]) for row in result["rows"]],
            [(0, 0, 0), (0, 1, 0), (1, 0, 1), (1, 1, 0)],
        )

    def test_work_and_energy_match_independent_mechanical_definitions(self):
        result = self.execute("physics", "work_and_energy", {
            "force_n": 10, "displacement_m": 5, "mass_kg": 2, "speed_m_s": 3,
        })
        self.assertAlmostEqual(result["work_j"], 50.0, places=12)
        self.assertAlmostEqual(result["kinetic_energy_j"], 9.0, places=12)
        self.assertAlmostEqual(result["work_j"], 10 * 5 * math.cos(0), places=12)
        self.assertAlmostEqual(result["kinetic_energy_j"], 0.5 * 2 * 3 ** 2, places=12)

    def test_hypothesis_test_route_matches_independent_one_sample_t_statistic(self):
        values = [2, 3, 4, 5, 6]
        result = self.execute("statistics", "hypothesis_test", {
            "test": "one_sample_t", "values": values, "population_mean": 0,
        })
        sample_mean = sum(values) / len(values)
        sample_variance = sum((value - sample_mean) ** 2 for value in values) / (len(values) - 1)
        expected_t = sample_mean / math.sqrt(sample_variance / len(values))
        self.assertEqual(result["degrees_of_freedom"], 4)
        self.assertAlmostEqual(result["sample_mean"], sample_mean, places=12)
        self.assertAlmostEqual(result["statistic"], expected_t, places=10)
        self.assertGreaterEqual(result["p_value"], 0.0)
        self.assertLessEqual(result["p_value"], 1.0)

    def test_unit_economics_matches_independent_cac_ltv_and_payback(self):
        result = self.execute("business_management", "unit_economics", {
            "acquisition_spend": 1000, "new_customers": 100,
            "monthly_revenue_per_customer": 20,
            "monthly_variable_cost_per_customer": 8,
            "monthly_customer_churn_rate": 0.1,
        })
        self.assertAlmostEqual(result["customer_acquisition_cost"], 10.0, places=12)
        self.assertAlmostEqual(result["monthly_contribution_per_customer"], 12.0, places=12)
        self.assertAlmostEqual(result["simple_steady_state_ltv"], 120.0, places=12)
        self.assertAlmostEqual(result["ltv_to_cac_ratio"], 12.0, places=12)
        self.assertAlmostEqual(result["payback_months"], 10 / 12, places=12)

    def test_straight_line_depreciation_matches_cost_residual_and_life(self):
        result = self.execute("accounting_finance", "straight_line_depreciation", {
            "asset_cost": 10000, "salvage_value": 1000, "useful_life_years": 3,
        })
        self.assertEqual(result["depreciable_amount"], 9000)
        self.assertAlmostEqual(result["annual_depreciation"], 3000.0, places=12)
        self.assertAlmostEqual(result["monthly_depreciation"], 250.0, places=12)

    def test_hsl_harmony_matches_primary_color_rotations(self):
        result = self.execute("arts_design", "hsl_color_harmony", {"color": "#FF0000"})
        self.assertEqual(result["input"], "#FF0000")
        self.assertEqual(result["hsl"], {
            "hue_degrees": 0.0, "saturation_percent": 100.0, "lightness_percent": 50.0,
        })
        self.assertEqual(result["harmonies"]["complementary"], ["#00FFFF"])
        self.assertEqual(result["harmonies"]["triadic"], ["#00FF00", "#0000FF"])

    def test_discounted_cash_flow_matches_independent_present_value_sum(self):
        initial, flows, rate = 100.0, [60.0, 60.0], 0.1
        result = self.execute("business_management", "discounted_cash_flow", {
            "initial_investment": initial, "cash_flows": flows, "discount_rate": rate,
        })
        expected_periods = [flow / ((1 + rate) ** (index + 1)) for index, flow in enumerate(flows)]
        expected_npv = -initial + sum(expected_periods)
        self.assertEqual(len(result["present_value_by_period"]), 2)
        for actual, expected in zip(result["present_value_by_period"], expected_periods):
            self.assertAlmostEqual(actual, expected, places=12)
        self.assertAlmostEqual(result["net_present_value"], expected_npv, places=12)

    def test_center_loaded_beam_matches_euler_bernoulli_closed_form(self):
        force, span_mm, modulus_n_mm2, inertia = 1000.0, 2000.0, 200000.0, 1_000_000.0
        result = self.execute("engineering", "simply_supported_beam_center_load", {
            "point_load_n": force, "span_m": 2, "youngs_modulus_gpa": 200,
            "second_moment_mm4": inertia,
        })
        expected_deflection = force * span_mm ** 3 / (48 * modulus_n_mm2 * inertia)
        self.assertAlmostEqual(result["support_reaction_each_n"], force / 2, places=12)
        self.assertAlmostEqual(result["maximum_bending_moment_n_m"], force * 2 / 4, places=12)
        self.assertAlmostEqual(result["maximum_midspan_deflection_mm"], expected_deflection, places=12)
        self.assertAlmostEqual(expected_deflection, 5 / 6, places=12)

    def test_propositional_truth_table_classifies_tautology_by_exhaustive_rows(self):
        result = self.execute("philosophy_ethics", "propositional_truth_table", {
            "expression": "(A AND B) -> A",
        })
        self.assertEqual(result["variables"], ["A", "B"])
        self.assertEqual(len(result["rows"]), 4)
        self.assertTrue(all(row["result"] == ((not (row["A"] and row["B"])) or row["A"]) for row in result["rows"]))
        self.assertEqual(result["classification"], "tautology")

    def test_largest_remainder_allocation_matches_quota_remainders(self):
        result = self.execute("political_science", "largest_remainder_allocation", {
            "parties": [{"name": "A", "votes": 100}, {"name": "B", "votes": 80},
                        {"name": "C", "votes": 30}],
            "seats": 5,
        })
        seats = {row["name"]: row["seats"] for row in result["results"]}
        self.assertEqual(seats, {"A": 2, "B": 2, "C": 1})
        self.assertEqual(sum(seats.values()), 5)
        self.assertEqual(result["total_votes"], 210)

    def test_cronbach_alpha_matches_two_identical_item_sample_variances(self):
        result = self.execute("psychology", "cronbach_alpha", {
            "responses": [[1, 1], [2, 2], [3, 3], [4, 4]],
        })
        item_variance = 5 / 3
        total_variance = 20 / 3
        expected_alpha = 2 / 1 * (1 - (2 * item_variance) / total_variance)
        self.assertAlmostEqual(result["item_variances"][0], item_variance, places=12)
        self.assertAlmostEqual(result["total_score_variance"], total_variance, places=12)
        self.assertAlmostEqual(result["cronbach_alpha"], expected_alpha, places=12)
        self.assertAlmostEqual(result["cronbach_alpha"], 1.0, places=12)

    def test_shannon_diversity_matches_equal_category_entropy(self):
        result = self.execute("sociology_anthropology", "shannon_diversity", {
            "counts": {"A": 1, "B": 1},
        })
        self.assertEqual(result["total_observations"], 2)
        self.assertEqual(result["category_count"], 2)
        self.assertAlmostEqual(result["shannon_entropy_nats"], math.log(2), places=12)
        self.assertAlmostEqual(result["effective_number_of_categories"], 2.0, places=12)

    def test_weekly_training_summary_matches_independent_population_dispersion(self):
        loads = [100, 0, 100, 0, 100, 0, 100]
        result = self.execute("health_sports_science", "weekly_training_load_summary", {
            "daily_loads": loads,
        })
        mean_load = sum(loads) / 7
        population_sd = math.sqrt(sum((value - mean_load) ** 2 for value in loads) / 7)
        expected_monotony = mean_load / population_sd
        self.assertEqual(result["weekly_load"], 400)
        self.assertAlmostEqual(result["mean_daily_load"], mean_load, places=12)
        self.assertAlmostEqual(result["population_standard_deviation"], population_sd, places=12)
        self.assertAlmostEqual(result["training_monotony"], expected_monotony, places=12)
        self.assertAlmostEqual(result["training_strain"], 400 * expected_monotony, places=10)

    def test_timeline_interval_uses_leap_year_calendar_arithmetic(self):
        result = self.execute("history", "timeline_interval_analysis", {
            "start_date": "2024-02-28", "end_date": "2024-03-01",
        })
        self.assertEqual(result["elapsed_days"], 2)
        self.assertEqual(result["inclusive_calendar_days"], 3)
        self.assertAlmostEqual(result["elapsed_weeks"], 2 / 7, places=12)

    def test_irac_structure_counts_each_supplied_section_without_claiming_validity(self):
        result = self.execute("law", "irac_structure_check", {
            "issue": "What rule applies?", "rule": "The supplied rule text.",
            "application": "Apply each element to these facts.", "conclusion": "The issue is resolved.",
        })
        self.assertTrue(result["structure_complete"])
        self.assertEqual(result["word_counts"], {
            "issue": 3, "rule": 4, "application": 6, "conclusion": 4,
        })
        self.assertEqual(result["total_words"], 17)
        self.assertIn("does not", result["limitations"])

    def test_cash_conversion_cycle_matches_independent_operating_day_ratios(self):
        result = self.execute("accounting_finance", "cash_conversion_cycle", {
            "net_credit_sales": 3650, "cost_of_goods_sold": 3650,
            "average_receivables": 365, "average_inventory": 730,
            "average_payables": 365,
        })
        self.assertAlmostEqual(result["days_sales_outstanding"], 36.5, places=12)
        self.assertAlmostEqual(result["days_inventory_outstanding"], 73.0, places=12)
        self.assertAlmostEqual(result["days_payables_outstanding"], 36.5, places=12)
        self.assertAlmostEqual(result["cash_conversion_cycle_days"], 73.0, places=12)

    def test_palette_contrast_audit_matches_independent_wcag_luminance(self):
        result = self.execute("arts_design", "palette_contrast_audit", {
            "foregrounds": ["#000000", "#767676"], "background": "#FFFFFF",
        })
        def linear(channel):
            value = channel / 255
            return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
        def luminance(hex_color):
            channels = [int(hex_color[index:index + 2], 16) for index in (1, 3, 5)]
            return sum(weight * linear(channel) for weight, channel in zip((0.2126, 0.7152, 0.0722), channels))
        white = luminance("#FFFFFF")
        expected = [(white + 0.05) / (luminance(color) + 0.05) for color in ("#000000", "#767676")]
        self.assertEqual(len(result["results"]), 2)
        for row, ratio in zip(result["results"], expected):
            self.assertAlmostEqual(row["contrast_ratio"], ratio, places=4)
            self.assertTrue(row["wcag_aa_normal_text"])
        self.assertEqual(result["passing_aa_normal_text"], 2)

    def test_inventory_turnover_matches_average_inventory_ratio(self):
        result = self.execute("business_management", "inventory_turnover", {
            "cost_of_goods_sold": 1200, "opening_inventory": 100, "closing_inventory": 300,
        })
        self.assertAlmostEqual(result["average_inventory"], 200.0, places=12)
        self.assertAlmostEqual(result["inventory_turnover"], 6.0, places=12)
        self.assertAlmostEqual(result["days_inventory_outstanding"], 365 / 6, places=12)

    def test_thermal_expansion_matches_linear_delta_length_equation(self):
        result = self.execute("engineering", "thermal_expansion", {
            "original_length_m": 10, "linear_expansion_per_c": 0.000012,
            "temperature_change_c": 50,
        })
        self.assertAlmostEqual(result["length_change_m"], 0.006, places=12)
        self.assertAlmostEqual(result["length_change_mm"], 6.0, places=12)
        self.assertAlmostEqual(result["final_length_m"], 10.006, places=12)

    def test_propositional_argument_validity_matches_truth_functional_modus_ponens(self):
        result = self.execute("philosophy_ethics", "propositional_argument_validity", {
            "premises": ["A -> B", "A"], "conclusion": "B",
        })
        self.assertTrue(result["valid"])
        self.assertEqual(result["classification"], "valid")
        self.assertEqual(result["counterexamples"], [])

    def test_voter_turnout_matches_independent_count_ratios(self):
        result = self.execute("political_science", "voter_turnout", {
            "eligible_voters": 1000, "ballots_cast": 800, "invalid_ballots": 20,
        })
        self.assertAlmostEqual(result["turnout_percent"], 80.0, places=12)
        self.assertEqual(result["valid_ballots"], 780)
        self.assertAlmostEqual(result["valid_ballot_percent_of_cast"], 97.5, places=12)

    def test_z_scores_match_population_standardization_invariants(self):
        result = self.execute("psychology", "z_score_standardization", {"values": [1, 2, 3]})
        scores = result["z_scores"]
        self.assertAlmostEqual(result["mean"], 2.0, places=12)
        self.assertAlmostEqual(result["population_standard_deviation"], math.sqrt(2 / 3), places=12)
        self.assertAlmostEqual(sum(scores) / len(scores), 0.0, places=12)
        self.assertAlmostEqual(sum(score ** 2 for score in scores) / len(scores), 1.0, places=12)
        self.assertAlmostEqual(scores[0], -math.sqrt(1.5), places=12)
        self.assertAlmostEqual(scores[2], math.sqrt(1.5), places=12)

    def test_gini_coefficient_matches_sorted_weighted_sum_formula(self):
        values = [0, 0, 10, 10]
        result = self.execute("sociology_anthropology", "gini_coefficient", {"values": values})
        weighted_sum = sum((index + 1) * value for index, value in enumerate(sorted(values)))
        expected = 2 * weighted_sum / (len(values) * sum(values)) - (len(values) + 1) / len(values)
        self.assertAlmostEqual(result["gini_coefficient"], expected, places=12)
        self.assertAlmostEqual(result["gini_coefficient"], 0.5, places=12)



if __name__ == "__main__":
    unittest.main()

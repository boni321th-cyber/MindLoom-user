import unittest
from src.engines.engine_registry import EngineCapability, EngineRegistry
from src.engines.execution_orchestrator import ExecutionOrchestrator
from src.engines.output_validator import EngineOutputValidator


class EngineOutputValidatorTests(unittest.TestCase):
    def setUp(self): self.validator = EngineOutputValidator()
    def test_arithmetic_recomputed(self):
        result = self.validator.validate("safe_arithmetic", {"ok": True, "expression": "12 * 3", "value": 36})
        self.assertEqual(result["status"], "ready_with_checks")
        self.assertIn("arithmetic_recomputed", result["checks"])
        self.assertFalse(result["independent_truth_verification"])
    def test_wrong_arithmetic_blocked(self):
        result = self.validator.validate("safe_arithmetic", {"ok": True, "expression": "12 * 3", "value": 37})
        self.assertEqual(result["status"], "blocked_invalid_output")
        self.assertFalse(result["display_allowed"])
    def test_nonfinite_arithmetic_blocked(self):
        result = self.validator.validate("safe_arithmetic", {"ok": True, "expression": "1 / 0", "value": float("inf")})
        self.assertFalse(result["display_allowed"])
    def test_symbolic_shape_passes_without_truth_claim(self):
        result = self.validator.validate("symbolic_math", {"ok": True, "status": "solved", "equation": "x = 2",
            "solutions": [{"exact": "2", "decimal": "2.000000000"}], "verification": "Substitution residual is zero."})
        self.assertEqual(result["status"], "ready_with_checks")
        self.assertFalse(result["independent_truth_verification"])
    def test_malformed_symbolic_solution_blocked(self):
        result = self.validator.validate("symbolic_math", {"ok": True, "status": "solved", "equation": "x = 2",
            "solutions": [{"exact": "bad", "decimal": "NaN"}], "verification": "checked"})
        self.assertEqual(result["status"], "blocked_invalid_output")
    def test_invalid_graph_plot_blocked(self):
        result = self.validator.validate("graph_engine", {"ok": True,
            "steps": [{"say": "graph", "graph": {"xs": [0, 1], "ys": [0]}}]})
        self.assertFalse(result["display_allowed"])
    def test_subject_engine_output_is_bounded_and_marked_for_review(self):
        result = self.validator.validate("linear_kinematics", {
            "ok": True, "final_velocity_m_s": 12.0, "displacement_m": 30.0})
        self.assertEqual(result["status"], "needs_review")
        self.assertTrue(result["display_allowed"])
        self.assertFalse(result["independent_truth_verification"])

    def test_nonfinite_subject_engine_output_blocked(self):
        result = self.validator.validate("linear_kinematics", {
            "ok": True, "final_velocity_m_s": float("nan")})
        self.assertEqual(result["status"], "blocked_invalid_output")

    def test_unknown_capability_blocked(self):
        self.assertEqual(self.validator.validate("unknown", {"ok": True})["status"], "blocked_invalid_output")


    def test_kinematics_is_independently_recomputed(self):
        result = self.validator.validate("linear_kinematics", {
            "ok": True, "final_velocity_m_s": 19.0, "displacement_m": 57.5},
            {"initial_velocity_m_s": 4, "acceleration_m_s2": 3, "time_s": 5})
        self.assertEqual(result["release_decision"], "ready_with_checks")
        self.assertIn("kinematics_recomputed", result["checks"])

    def test_wrong_kinematics_output_is_blocked(self):
        result = self.validator.validate("linear_kinematics", {
            "ok": True, "final_velocity_m_s": 20.0, "displacement_m": 57.5},
            {"initial_velocity_m_s": 4, "acceleration_m_s2": 3, "time_s": 5})
        self.assertEqual(result["release_decision"], "blocked_invalid_output")

    def test_projectile_motion_is_independently_recomputed(self):
        from src.engines.physics_engine import PhysicsEngine
        output = PhysicsEngine().execute("projectile_motion", {
            "speed_m_s": 20, "angle_deg": 45})["result"]
        result = self.validator.validate("projectile_motion", output, {
            "speed_m_s": 20, "angle_deg": 45})
        self.assertEqual(result["release_decision"], "ready_with_checks")

    def test_market_equilibrium_is_independently_recomputed(self):
        result = self.validator.validate("market_equilibrium", {
            "ok": True, "equilibrium_price": 30.0, "equilibrium_quantity": 40.0},
            {"demand_intercept": 100, "demand_slope": 2,
             "supply_intercept": 10, "supply_slope": 1})
        self.assertEqual(result["release_decision"], "ready_with_checks")

    def test_geographic_distance_is_independently_recomputed(self):
        from src.engines.geography_engine import GeographyEngine
        inputs = {"lat1": 0, "lon1": 0, "lat2": 0, "lon2": 1}
        output = GeographyEngine().execute("great_circle_distance", inputs)["result"]
        result = self.validator.validate("great_circle_distance", output, inputs)
        self.assertEqual(result["release_decision"], "ready_with_checks")

    def test_base_conversion_is_independently_recomputed(self):
        result = self.validator.validate("base_conversion", {
            "ok": True, "decimal": 45, "result": "2D"},
            {"value": "101101", "source_base": 2, "target_base": 16})
        self.assertEqual(result["release_decision"], "ready_with_checks")

    def test_finance_capabilities_are_independently_recomputed(self):
        cases = [
            ("financial_ratios", {
                "ok": True, "ratios": {"current_ratio": 2.0, "debt_to_equity": 0.5,
                "gross_margin": 0.4, "operating_margin": 0.2, "net_margin": 0.1}},
             {"current_assets": 200, "current_liabilities": 100, "total_liabilities": 150,
              "total_equity": 300, "revenue": 500, "cost_of_goods_sold": 300,
              "operating_income": 100, "net_income": 50}),
            ("straight_line_depreciation", {"ok": True, "depreciable_amount": 1000,
             "annual_depreciation": 200, "monthly_depreciation": 200/12},
             {"asset_cost": 1200, "salvage_value": 200, "useful_life_years": 5}),
            ("discounted_cash_flow", {"ok": True, "net_present_value": -1000 + 600/1.1 + 600/1.21,
             "present_value_by_period": [600/1.1, 600/1.21]},
             {"initial_investment": 1000, "cash_flows": [600, 600], "discount_rate": 0.1}),
        ]
        for capability, output, inputs in cases:
            with self.subTest(capability=capability):
                result = self.validator.validate(capability, output, inputs)
                self.assertEqual(result["release_decision"], "ready_with_checks")
        wrong = dict(cases[0][1], ratios={**cases[0][1]["ratios"], "gross_margin": 0.9})
        self.assertEqual(self.validator.validate(cases[0][0], wrong, cases[0][2])["release_decision"],
                         "blocked_invalid_output")

    def test_engineering_capabilities_are_independently_recomputed(self):
        cases = [
            ("axial_member_analysis", {"ok": True, "axial_stress_mpa": 100.0,
             "engineering_strain": 0.0005, "axial_extension_mm": 0.5,
             "yield_safety_factor": 2.5},
             {"axial_force_n": 10000, "cross_section_area_mm2": 100, "length_mm": 1000,
              "youngs_modulus_gpa": 200, "yield_strength_mpa": 250}),
            ("simply_supported_beam_center_load", {"ok": True, "support_reaction_each_n": 500,
             "maximum_bending_moment_n_m": 500, "maximum_midspan_deflection_mm": 0.8333333333333334},
             {"point_load_n": 1000, "span_m": 2, "youngs_modulus_gpa": 200,
              "second_moment_mm4": 1_000_000}),
            ("thermal_expansion", {"ok": True, "length_change_m": 0.0012,
             "final_length_m": 2.0012, "length_change_mm": 1.2},
             {"original_length_m": 2, "linear_expansion_per_c": 0.000012,
              "temperature_change_c": 50}),
        ]
        for capability, output, inputs in cases:
            with self.subTest(capability=capability):
                result = self.validator.validate(capability, output, inputs)
                self.assertEqual(result["release_decision"], "ready_with_checks")
        wrong = dict(cases[1][1], maximum_midspan_deflection_mm=8.0)
        self.assertEqual(self.validator.validate(cases[1][0], wrong, cases[1][2])["release_decision"],
                         "blocked_invalid_output")

    def test_political_and_statistical_capabilities_are_independently_recomputed(self):
        turnout = self.validator.validate("voter_turnout", {
            "ok": True, "turnout_percent": 80.0, "valid_ballots": 760,
            "invalid_ballots": 40, "valid_ballot_percent_of_cast": 95.0},
            {"eligible_voters": 1000, "ballots_cast": 800, "invalid_ballots": 40})
        self.assertEqual(turnout["release_decision"], "ready_with_checks")
        zscores = self.validator.validate("z_score_standardization", {
            "ok": True, "mean": 2.0, "population_standard_deviation": (2/3)**0.5,
            "z_scores": [-1.224744871391589, 0.0, 1.224744871391589]},
            {"values": [1, 2, 3]})
        self.assertEqual(zscores["release_decision"], "ready_with_checks")
        gini = self.validator.validate("gini_coefficient", {
            "ok": True, "gini_coefficient": 2/3, "population_count": 3},
            {"values": [0, 0, 10]})
        self.assertEqual(gini["release_decision"], "ready_with_checks")
        dhondt = self.validator.validate("dhondt_seat_allocation", {
            "ok": True, "results": [
                {"name": "A", "votes": 100, "seats": 2},
                {"name": "B", "votes": 80, "seats": 1}],
            "allocation_order": [
                {"seat": 1, "party": "A", "quotient": {"numerator": 100, "denominator": 1}},
                {"seat": 2, "party": "B", "quotient": {"numerator": 80, "denominator": 1}},
                {"seat": 3, "party": "A", "quotient": {"numerator": 100, "denominator": 2}}]},
            {"parties": [{"name": "A", "votes": 100}, {"name": "B", "votes": 80}],
             "seats": 3})
        self.assertEqual(dhondt["release_decision"], "ready_with_checks")
        wrong = dict(turnout, turnout_percent=99.0)
        self.assertEqual(self.validator.validate("voter_turnout", wrong, {
            "eligible_voters": 1000, "ballots_cast": 800, "invalid_ballots": 40
        })["release_decision"], "blocked_invalid_output")

    def test_psychology_design_law_and_cashflow_validation(self):
        likert = self.validator.validate("likert_scale_score", {
            "ok": True, "scored_items": [
                {"label": "Item A", "raw_response": 1, "reverse_scored": True, "score": 5},
                {"label": "Item B", "raw_response": 4, "reverse_scored": False, "score": 4}],
            "answered_items": 2, "missing_items": 1, "total_score": 9,
            "mean_score": 4.5, "scale_minimum": 1, "scale_maximum": 5},
            {"items": [{"label": "Item A", "response": 1, "reverse": True},
                       {"label": "Item B", "response": 4},
                       {"label": "Item C", "response": None}]})
        self.assertEqual(likert["release_decision"], "ready_with_checks")
        cronbach = self.validator.validate("cronbach_alpha", {
            "ok": True, "cronbach_alpha": 1.0, "respondent_count": 4, "item_count": 2,
            "item_variances": [5/3, 5/3], "total_score_variance": 20/3},
            {"responses": [[1, 2], [2, 3], [3, 4], [4, 5]]})
        self.assertEqual(cronbach["release_decision"], "ready_with_checks")
        cash = self.validator.validate("cash_conversion_cycle", {
            "ok": True, "days_sales_outstanding": 36.5,
            "days_inventory_outstanding": 36.5, "days_payables_outstanding": 18.25,
            "cash_conversion_cycle_days": 54.75},
            {"net_credit_sales": 3650, "cost_of_goods_sold": 1825,
             "average_receivables": 365, "average_inventory": 182.5,
             "average_payables": 91.25, "period_days": 365})
        self.assertEqual(cash["release_decision"], "ready_with_checks")
        contrast = self.validator.validate("color_contrast", {
            "ok": True, "contrast_ratio": 21.0, "wcag_aa_normal_text": True,
            "wcag_aa_large_text": True, "wcag_aaa_normal_text": True,
            "wcag_aaa_large_text": True, "standard": "WCAG relative luminance contrast ratio"},
            {"foreground": "#000000", "background": "#FFFFFF"})
        self.assertEqual(contrast["release_decision"], "ready_with_checks")
        citation_inputs = {"jurisdiction": "US", "court": "Supreme Court",
            "year": "2020", "case_name": "Example v. Sample", "reporter": "123 U.S. 456"}
        citation = self.validator.validate("legal_citation_completeness", {
            "ok": True, "citation_record": citation_inputs,
            "completeness": "minimum_fields_present"}, citation_inputs)
        self.assertEqual(citation["release_decision"], "ready_with_checks")
        irac_inputs = {"issue": "Whether X applies.", "rule": "Rule Y applies.",
            "application": "Facts meet Y.", "conclusion": "Therefore X."}
        irac = self.validator.validate("irac_structure_check", {
            "ok": True, "structure": irac_inputs,
            "word_counts": {key: len(value.split()) for key, value in irac_inputs.items()},
            "total_words": sum(len(value.split()) for value in irac_inputs.values()),
            "structure_complete": True}, irac_inputs)
        self.assertEqual(irac["release_decision"], "ready_with_checks")
        bad = dict(contrast, contrast_ratio=4.5)
        self.assertEqual(self.validator.validate("color_contrast", bad, {
            "foreground": "#000000", "background": "#FFFFFF"
        })["release_decision"], "blocked_invalid_output")

    def test_sociology_and_design_capabilities_are_independently_recomputed(self):
        diversity = self.validator.validate("shannon_diversity", {
            "ok": True, "total_observations": 2, "category_count": 2,
            "shannon_entropy_nats": 0.6931471805599453,
            "effective_number_of_categories": 2.0,
            "proportions": {"A": 0.5, "B": 0.5}},
            {"counts": {"A": 1, "B": 1}})
        self.assertEqual(diversity["release_decision"], "ready_with_checks")
        records = [{"group": "A", "choice": "X"}, {"group": "A", "choice": "Y"},
                   {"group": "B", "choice": "X"}]
        crosstab = self.validator.validate("categorical_crosstab", {
            "ok": True, "row_field": "group", "column_field": "choice",
            "total_records": 3, "column_categories": ["X", "Y"],
            "rows": [
                {"category": "A", "count": 2, "cells": {"X": 1, "Y": 1},
                 "row_percentages": {"X": 50.0, "Y": 50.0}},
                {"category": "B", "count": 1, "cells": {"X": 1, "Y": 0},
                 "row_percentages": {"X": 100.0, "Y": 0.0}}]},
            {"records": records, "row_field": "group", "column_field": "choice"})
        self.assertEqual(crosstab["release_decision"], "ready_with_checks")
        harmony = self.validator.validate("hsl_color_harmony", {
            "ok": True, "input": "#FF0000",
            "hsl": {"hue_degrees": 0.0, "saturation_percent": 100.0, "lightness_percent": 50.0},
            "harmonies": {"complementary": ["#00FFFF"],
                          "analogous": ["#FF0080", "#FF8000"],
                          "triadic": ["#00FF00", "#0000FF"]}},
            {"color": "#FF0000"})
        self.assertEqual(harmony["release_decision"], "ready_with_checks")
        palette = self.validator.validate("palette_contrast_audit", {
            "ok": True, "background": "#FFFFFF",
            "results": [{"foreground": "#000000", "contrast_ratio": 21.0,
                         "wcag_aa_normal_text": True, "wcag_aa_large_text": True,
                         "wcag_aaa_normal_text": True}],
            "passing_aa_normal_text": 1},
            {"foregrounds": ["#000000"], "background": "#FFFFFF"})
        self.assertEqual(palette["release_decision"], "ready_with_checks")
        tampered = dict(harmony, harmonies={"complementary": ["#FFFFFF"]})
        self.assertEqual(self.validator.validate("hsl_color_harmony", tampered, {
            "color": "#FF0000"
        })["release_decision"], "blocked_invalid_output")

    def test_philosophy_logic_outputs_are_independently_recomputed(self):
        truth = self.validator.validate("propositional_truth_table", {
            "ok": True, "variables": ["P"],
            "rows": [{"P": False, "result": True},
                     {"P": True, "result": True}],
            "classification": "tautology"}, {"expression": "P OR NOT P"})
        self.assertEqual(truth["release_decision"], "ready_with_checks")
        argument_inputs = {"premises": ["P -> Q", "P"], "conclusion": "Q"}
        argument = self.validator.validate("propositional_argument_validity", {
            "ok": True, "valid": True, "classification": "valid",
            "variables": ["P", "Q"], "counterexamples": []}, argument_inputs)
        self.assertEqual(argument["release_decision"], "ready_with_checks")
        structure_inputs = {"premises": ["All humans are mortal.", "Socrates is human."],
                            "conclusion": "Socrates is mortal.",
                            "inferential_link": "Modus ponens with a universal premise."}
        structure = self.validator.validate("argument_structure", {
            "ok": True, "premises": structure_inputs["premises"],
            "conclusion": structure_inputs["conclusion"],
            "inferential_link": structure_inputs["inferential_link"],
            "premise_count": 2, "structure_complete": True}, structure_inputs)
        self.assertEqual(structure["release_decision"], "ready_with_checks")
        invalid = dict(argument, valid=False, classification="invalid",
                       counterexamples=[{"P": True, "Q": False,
                                         "premises": [True, True], "conclusion": False}])
        self.assertEqual(self.validator.validate("propositional_argument_validity", invalid, {
            "premises": ["P -> Q", "P"], "conclusion": "Q"
        })["release_decision"], "blocked_invalid_output")

    def test_weekly_training_and_inventory_turnover_recomputation(self):
        weekly = self.validator.validate("weekly_training_load_summary", {
            "ok": True, "daily_loads": [10, 20, 30, 40, 50, 60, 70],
            "weekly_load": 280.0, "mean_daily_load": 40.0,
            "population_standard_deviation": 20.0, "training_monotony": 2.0,
            "training_strain": 560.0},
            {"daily_loads": [10, 20, 30, 40, 50, 60, 70]})
        self.assertEqual(weekly["release_decision"], "ready_with_checks")
        inventory = self.validator.validate("inventory_turnover", {
            "ok": True, "average_inventory": 25.0, "inventory_turnover": 4.0,
            "days_inventory_outstanding": 91.25},
            {"cost_of_goods_sold": 100, "opening_inventory": 20,
             "closing_inventory": 30, "period_days": 365})
        self.assertEqual(inventory["release_decision"], "ready_with_checks")
        bad = dict(weekly, training_strain=100.0)
        self.assertEqual(self.validator.validate("weekly_training_load_summary", bad, {
            "daily_loads": [10, 20, 30, 40, 50, 60, 70]
        })["release_decision"], "blocked_invalid_output")

    def test_astronomy_and_music_frequency_outputs_are_independently_recomputed(self):
        orbit = self.validator.validate("kepler_orbital_period", {
            "ok": True, "orbital_period_seconds": 31557718.872965652,
            "orbital_period_days": 365.2513758445099, "orbital_period_years": 1.0000037668569743},
            {"semi_major_axis_au": 1.0, "central_mass_solar": 1.0})
        self.assertEqual(orbit["release_decision"], "ready_with_checks")
        midi = self.validator.validate("midi_pitch_frequency", {
            "ok": True, "midi_note": 69, "note_name": "A4",
            "frequency_hz": 440.0, "concert_a_hz": 440.0},
            {"midi_note": 69})
        self.assertEqual(midi["release_decision"], "ready_with_checks")
        tuned = self.validator.validate("midi_pitch_frequency", {
            "ok": True, "midi_note": 60, "note_name": "C4",
            "frequency_hz": 262.81477241560134, "concert_a_hz": 442.0},
            {"midi_note": 60, "concert_a_hz": 442.0})
        self.assertEqual(tuned["release_decision"], "ready_with_checks")
        bad = dict(midi, frequency_hz=432.0)
        self.assertEqual(self.validator.validate("midi_pitch_frequency", bad, {
            "midi_note": 69
        })["release_decision"], "blocked_invalid_output")

    def test_astronomy_icrs_galactic_rotation_is_independently_recomputed(self):
        galactic = self.validator.validate("celestial_coordinate_transform", {
            "ok": True, "source_frame": "icrs", "target_frame": "galactic",
            "longitude_deg": 96.33727234341765, "latitude_deg": -60.188553267593726},
            {"source_frame": "icrs", "target_frame": "galactic",
             "longitude_deg": 0.0, "latitude_deg": 0.0})
        self.assertEqual(galactic["release_decision"], "ready_with_checks")
        icrs = self.validator.validate("celestial_coordinate_transform", {
            "ok": True, "source_frame": "galactic", "target_frame": "icrs",
            "longitude_deg": 0.0, "latitude_deg": 0.0},
            {"source_frame": "galactic", "target_frame": "icrs",
             "longitude_deg": 96.33727234341765, "latitude_deg": -60.188553267593726})
        self.assertEqual(icrs["release_decision"], "ready_with_checks")
        unchanged = self.validator.validate("celestial_coordinate_transform", {
            "ok": True, "source_frame": "icrs", "target_frame": "icrs",
            "longitude_deg": 180.0, "latitude_deg": 45.0},
            {"source_frame": "icrs", "target_frame": "icrs",
             "longitude_deg": 180.0, "latitude_deg": 45.0})
        self.assertEqual(unchanged["release_decision"], "ready_with_checks")
        tampered = self.validator.validate("celestial_coordinate_transform", {
            "ok": True, "source_frame": "icrs", "target_frame": "galactic",
            "longitude_deg": 90.0, "latitude_deg": -60.188553267593726},
            {"source_frame": "icrs", "target_frame": "galactic",
             "longitude_deg": 0.0, "latitude_deg": 0.0})
        self.assertEqual(tampered["release_decision"], "blocked_invalid_output")

    def test_hamilton_largest_remainder_allocation_is_recomputed(self):
        inputs = {"parties": [
            {"name": "A", "votes": 100},
            {"name": "B", "votes": 80},
            {"name": "C", "votes": 20}],
            "seats": 7}
        output = {"ok": True, "method": "Hamilton largest remainder",
            "total_votes": 200, "results": [
                {"name": "A", "votes": 100, "seats": 3,
                 "remainder_numerator": 100, "remainder_denominator": 200},
                {"name": "B", "votes": 80, "seats": 3,
                 "remainder_numerator": 160, "remainder_denominator": 200},
                {"name": "C", "votes": 20, "seats": 1,
                 "remainder_numerator": 140, "remainder_denominator": 200}]}
        valid = self.validator.validate("largest_remainder_allocation", output, inputs)
        self.assertEqual(valid["release_decision"], "ready_with_checks")
        tie_inputs = {"parties": [{"name": "A", "votes": 1},
                                  {"name": "B", "votes": 1},
                                  {"name": "C", "votes": 1}], "seats": 2}
        tie_output = {"ok": True, "method": "Hamilton largest remainder",
            "total_votes": 3, "results": [
                {"name": "A", "votes": 1, "seats": 1,
                 "remainder_numerator": 2, "remainder_denominator": 3},
                {"name": "B", "votes": 1, "seats": 1,
                 "remainder_numerator": 2, "remainder_denominator": 3},
                {"name": "C", "votes": 1, "seats": 0,
                 "remainder_numerator": 2, "remainder_denominator": 3}]}
        self.assertEqual(self.validator.validate("largest_remainder_allocation",
            tie_output, tie_inputs)["release_decision"], "ready_with_checks")
        tampered = dict(output, results=[dict(row) for row in output["results"]])
        tampered["results"][0]["seats"] = 3
        self.assertEqual(self.validator.validate("largest_remainder_allocation",
            tampered, inputs)["release_decision"], "blocked_invalid_output")

    def test_business_management_unit_economics_recomputed(self):
        breakeven = self.validator.validate("break_even_analysis", {
            "ok": True, "contribution_per_unit": 40.0,
            "contribution_margin_ratio": 0.4, "break_even_units_exact": 25.0,
            "break_even_units_whole": 25,
            "break_even_revenue_at_whole_units": 2500.0},
            {"fixed_cost": 1000, "price_per_unit": 100,
             "variable_cost_per_unit": 60})
        self.assertEqual(breakeven["release_decision"], "ready_with_checks")
        economics = self.validator.validate("unit_economics", {
            "ok": True, "customer_acquisition_cost": 100.0,
            "monthly_contribution_per_customer": 50.0,
            "simple_steady_state_ltv": 500.0, "ltv_to_cac_ratio": 5.0,
            "ltv_status": "finite_under_constant_churn_assumption",
            "payback_months": 2.0},
            {"acquisition_spend": 1000, "new_customers": 10,
             "monthly_revenue_per_customer": 80,
             "monthly_variable_cost_per_customer": 30,
             "monthly_customer_churn_rate": 0.1})
        self.assertEqual(economics["release_decision"], "ready_with_checks")
        zero_churn = self.validator.validate("unit_economics", {
            "ok": True, "customer_acquisition_cost": 0.0,
            "monthly_contribution_per_customer": 50.0,
            "simple_steady_state_ltv": None, "ltv_to_cac_ratio": None,
            "ltv_status": "unbounded_when_churn_is_zero", "payback_months": 0.0},
            {"acquisition_spend": 0, "new_customers": 10,
             "monthly_revenue_per_customer": 80,
             "monthly_variable_cost_per_customer": 30,
             "monthly_customer_churn_rate": 0})
        self.assertEqual(zero_churn["release_decision"], "ready_with_checks")
        tampered = dict(economics, customer_acquisition_cost=90.0)
        self.assertEqual(self.validator.validate("unit_economics", tampered, {
            "acquisition_spend": 1000, "new_customers": 10,
            "monthly_revenue_per_customer": 80,
            "monthly_variable_cost_per_customer": 30,
            "monthly_customer_churn_rate": 0.1
        })["release_decision"], "blocked_invalid_output")

    def test_history_and_training_capabilities_are_independently_recomputed(self):
        chronology_inputs = {"events": [
            {"label": "Later", "date": "2020-02-01", "source": "Source B"},
            {"label": "Earlier", "date": "2020-01-01", "source": "Source A"},
            {"label": "Same day", "date": "2020-01-01", "source": "Source C"},
        ]}
        chronology_output = {"ok": True, "events": [
            {"label": "Earlier", "date": "2020-01-01", "source": "Source A"},
            {"label": "Same day", "date": "2020-01-01", "source": "Source C"},
            {"label": "Later", "date": "2020-02-01", "source": "Source B"},
        ], "event_count": 3, "duplicate_dates": ["2020-01-01"]}
        result = self.validator.validate("chronology_audit", chronology_output, chronology_inputs)
        self.assertEqual(result["release_decision"], "ready_with_checks")
        timeline = self.validator.validate("timeline_interval_analysis", {
            "ok": True, "start_date": "2020-01-01", "end_date": "2020-01-31",
            "elapsed_days": 30, "elapsed_weeks": 30/7, "inclusive_calendar_days": 31},
            {"start_date": "2020-01-01", "end_date": "2020-01-31"})
        self.assertEqual(timeline["release_decision"], "ready_with_checks")
        training = self.validator.validate("session_training_load", {
            "ok": True, "session_count": 2, "total_session_load_arbitrary_units": 600,
            "sessions": [
                {"session": 1, "duration_minutes": 60, "session_rpe": 5,
                 "load_arbitrary_units": 300},
                {"session": 2, "duration_minutes": 30, "session_rpe": 10,
                 "load_arbitrary_units": 300}]},
            {"sessions": [{"duration_minutes": 60, "session_rpe": 5},
                          {"duration_minutes": 30, "session_rpe": 10}]})
        self.assertEqual(training["release_decision"], "ready_with_checks")


class OrchestratorValidationIntegrationTests(unittest.TestCase):
    def test_successful_execution_has_validation(self):
        result = ExecutionOrchestrator().execute({"ok": True, "subject": "math",
            "original_question": "Calculate 12 * 3", "expression": "12 * 3"})
        execution = result["executions"][0]
        self.assertIn("validation", execution)
        self.assertEqual(execution["release_status"], "ready_with_checks")
    def test_subject_engine_receives_independent_input_verification(self):
        result = ExecutionOrchestrator().execute({
            "ok": True, "subject": "physics", "original_question": "u=4, a=3, t=5",
            "engine_capability": "linear_kinematics",
            "engine_payload": {"initial_velocity_m_s": 4,
                               "acceleration_m_s2": 3, "time_s": 5}})
        execution = result["executions"][0]
        self.assertEqual(execution["release_status"], "ready_with_checks")
        self.assertIn("kinematics_recomputed", execution["validation"]["checks"])

    def test_invalid_engine_output_is_not_released(self):
        registry = EngineRegistry()
        registry.register(EngineCapability("safe_arithmetic", "test", "bad result", ("math",),
            ("expression",), ("value",), lambda _: {"ok": True, "expression": "2+2", "value": 9}))
        result = ExecutionOrchestrator(registry=registry).execute({"ok": True, "subject": "math",
            "original_question": "2+2", "expression": "2+2"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["executions"][0]["status"], "blocked_invalid_output")


if __name__ == "__main__": unittest.main()

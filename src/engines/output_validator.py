"""Conservative validation of executable engine outputs before UI release.

Structural validation is not a proof of scientific or factual correctness.
Selected deterministic capabilities are recomputed from their original inputs;
other domain outputs remain marked for review unless a dedicated check exists.
"""
from __future__ import annotations
import math
import re
from typing import Any

_SUBJECT_ENGINE_CAPABILITIES = {
    # Shared reviewed-source retrieval capabilities.
    "domain_query", "knowledge_search",
    # Mathematics, Physics, Chemistry, Biology and Geography.
    "linear_equation", "symbolic_calculus", "numerical_ode", "linear_algebra", "projectile_motion", "linear_kinematics",
    "work_and_energy", "unit_conversion", "molecule_analysis",
    "reaction_balance", "chemical_equilibrium", "dna_sequence_analysis", "dna_translation",
    "great_circle_distance", "spherical_polygon_area",
    "ellipsoidal_geodesic_distance", "ellipsoidal_polygon_area",
    # ICT, Economics, Statistics, Electronics and Astronomy.
    "base_conversion", "truth_table", "boolean_expression_truth_table",
    "market_equilibrium", "price_elasticity", "descriptive_statistics",
    "frequency_table", "pearson_correlation", "one_sample_t_test",
    "probability_distribution", "hypothesis_test", "ohms_law", "rc_low_pass_response",
    "kepler_orbital_period", "celestial_coordinate_transform", "tle_satellite_observation",
    # Language, Music and Computer Science.
    "text_profile", "text_normalization_profile", "reading_level_estimate", "word_pronunciation", "midi_pitch_frequency", "python_static_analysis", "sql_static_analysis",
    # History, Business, Accounting, Psychology, Sociology, Politics,
    # Philosophy, Law, Engineering, Health/Sports and Arts/Design.
    "chronology_audit", "timeline_interval_analysis", "break_even_analysis", "project_critical_path", "ordinary_least_squares", "planar_polygon_topology", "music_chord_analysis",
    "unit_economics", "discounted_cash_flow", "inventory_turnover",
    "financial_ratios", "straight_line_depreciation", "cash_conversion_cycle",
    "likert_scale_score", "cronbach_alpha", "z_score_standardization",
    "categorical_crosstab", "shannon_diversity", "gini_coefficient",
    "dhondt_seat_allocation", "largest_remainder_allocation", "voter_turnout",
    "argument_structure", "propositional_truth_table",
    "propositional_argument_validity", "legal_citation_completeness",
    "irac_structure_check", "axial_member_analysis",
    "simply_supported_beam_center_load", "thermal_expansion",
    "session_training_load", "weekly_training_load_summary",
    "color_contrast", "hsl_color_harmony", "palette_contrast_audit",
    "kepler_orbital_period", "midi_pitch_frequency",
    "break_even_analysis", "unit_economics",
}


def _finite_product(*values: float) -> float:
    """Multiply finite values while combining exponents before materialization."""
    mantissa, exponent = 1.0, 0
    for value in values:
        if value == 0:
            return 0.0
        part, power = math.frexp(value)
        mantissa *= part
        exponent += power
        mantissa, adjustment = math.frexp(mantissa)
        exponent += adjustment
    return math.ldexp(mantissa, exponent)


def _safe_structure(value: Any, depth: int = 0, budget: list[int] | None = None) -> bool:
    """Bound total payload nodes, text bytes and nesting across every capability."""
    if budget is None:
        budget = [20000, 4_000_000]
    budget[0] -= 1
    if budget[0] < 0 or depth > 8:
        return False
    if value is None or isinstance(value, bool):
        return True
    if isinstance(value, int):
        return value.bit_length() <= 1024
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, str):
        budget[1] -= len(value)
        return 0 <= budget[1] and len(value) <= 2_000_000
    if isinstance(value, dict):
        if len(value) > 256:
            return False
        for key, item in value.items():
            if not isinstance(key, str) or len(key) > 128:
                return False
            budget[1] -= len(key)
            if budget[1] < 0 or not _safe_structure(item, depth + 1, budget):
                return False
        return True
    if isinstance(value, (list, tuple)):
        return len(value) <= 10000 and all(
            _safe_structure(item, depth + 1, budget) for item in value
        )
    return False


def _valid_step(step: Any) -> bool:
    if (not isinstance(step, dict)
            or not isinstance(step.get("say"), str)
            or not step["say"].strip() or len(step["say"]) > 12000):
        return False
    if "text" in step and (
            not isinstance(step.get("text"), str) or len(step["text"]) > 12000):
        return False
    graph = step.get("graph")
    if graph is not None:
        if not isinstance(graph, dict):
            return False
        xs, ys = graph.get("xs"), graph.get("ys")
        if xs is not None or ys is not None:
            if (not isinstance(xs, list) or not isinstance(ys, list)
                    or not 2 <= len(xs) <= 2000 or len(xs) != len(ys)
                    or any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(value) for value in xs + ys)):
                return False
    return _safe_structure(step)


class EngineOutputValidator:
    """Validates output shape and performs narrowly-scoped deterministic checks."""
    def validate(self, capability: str, payload: dict[str, Any],
                 input_payload: dict[str, Any] | None = None) -> dict[str, Any]:
        if (not isinstance(payload, dict) or payload.get("ok") is not True):
            return self._blocked("Engine output must be a successful object.")
        if not _safe_structure(payload):
            return self._blocked("Engine output exceeds the bounded structural contract.")
        checks = []
        domain_checked = False

        # Independently recompute deterministic subject calculations from the
        # original validated inputs. Shape checks alone are not enough.
        if input_payload is not None and isinstance(input_payload, dict):
            def close(field, expected):
                actual = payload.get(field)
                return (not isinstance(actual, bool) and isinstance(actual, (int, float))
                        and math.isfinite(float(actual))
                        and math.isclose(float(actual), float(expected), rel_tol=1e-9, abs_tol=1e-9))
            def close_frequency_value(actual, expected):
                return (not isinstance(actual, bool) and isinstance(actual, (int, float))
                        and math.isfinite(float(actual))
                        and math.isclose(float(actual), float(expected), rel_tol=1e-12, abs_tol=1e-12))
            def close_fraction(field, expected):
                actual = payload.get("mole_fractions", {}).get(field)
                return (not isinstance(actual, bool) and isinstance(actual, (int, float))
                        and math.isfinite(float(actual))
                        and math.isclose(float(actual), float(expected), rel_tol=1e-8, abs_tol=1e-12))
            try:
                if capability == "linear_algebra":
                    from src.engines.linear_algebra_executor import LinearAlgebraExecutor
                    recomputed = LinearAlgebraExecutor().execute(input_payload)
                    if recomputed.get("ok") is not True:
                        return self._blocked("SymPy could not recompute the submitted linear-algebra operation.")
                    for field in ("operation", "matrix", "result", "method", "scope"):
                        if payload.get(field) != recomputed.get(field):
                            return self._blocked(f"Linear-algebra field {field} does not match recomputation.")
                    checks.append("sympy_linear_algebra_recomputed_from_original_input")
                    domain_checked = True
                elif capability == "symbolic_calculus":
                    from src.engines.symbolic_calculus_executor import SymbolicCalculusExecutor
                    recomputed = SymbolicCalculusExecutor().execute(input_payload)
                    if recomputed.get("ok") is not True:
                        return self._blocked("SymPy could not recompute the submitted calculus operation.")
                    if recomputed.get("operation") == "definite_integral":
                        for field in ("operation", "expression", "variable", "lower_bound", "upper_bound",
                                      "function_evaluations", "method", "tool", "tool_version"):
                            if payload.get(field) != recomputed.get(field):
                                return self._blocked(f"Numerical calculus field {field} does not match recomputation.")
                        if not close("result", recomputed["result"]) or not close("estimated_error", recomputed["estimated_error"]):
                            return self._blocked("Numerical integral or its error estimate does not match recomputation.")
                        checks.append("scipy_definite_integral_recomputed_from_original_input")
                    else:
                        for field in ("operation", "expression", "variable", "result", "order", "point", "direction", "method"):
                            if payload.get(field) != recomputed.get(field):
                                return self._blocked(f"Symbolic calculus field {field} does not match recomputation.")
                        checks.append("sympy_calculus_recomputed_from_original_input")
                    domain_checked = True
                elif capability == "numerical_ode":
                    from src.engines.numerical_ode_executor import NumericalODEExecutor
                    recomputed = NumericalODEExecutor().execute(input_payload)
                    if recomputed.get("ok") is not True:
                        return self._blocked("SciPy could not recompute the submitted differential equation.")
                    for field in ("equation", "method", "initial_value", "t_start", "t_end",
                                  "sample_points", "function_evaluations", "evaluation_budget", "solver_status",
                                  "tool", "tool_version", "tolerances"):
                        if payload.get(field) != recomputed.get(field):
                            return self._blocked(f"Numerical ODE field {field} does not match recomputation.")
                    expected_time = recomputed.get("time", [])
                    expected_values = recomputed.get("value", [])
                    actual_time = payload.get("time")
                    actual_values = payload.get("value")
                    if (not isinstance(actual_time, list) or not isinstance(actual_values, list)
                            or len(actual_time) != len(expected_time)
                            or len(actual_values) != len(expected_values)
                            or not all(
                                not isinstance(actual, bool) and isinstance(actual, (int, float))
                                and math.isfinite(float(actual))
                                and math.isclose(float(actual), float(expected), rel_tol=1e-8, abs_tol=1e-10)
                                for actual, expected in zip(actual_time, expected_time)
                            )
                            or not all(
                                not isinstance(actual, bool) and isinstance(actual, (int, float))
                                and math.isfinite(float(actual))
                                and math.isclose(float(actual), float(expected), rel_tol=1e-8, abs_tol=1e-10)
                                for actual, expected in zip(actual_values, expected_values)
                            )):
                        return self._blocked("Numerical ODE trajectory does not match recomputation.")
                    checks.append("scipy_ode_trajectory_recomputed_from_original_input")
                    domain_checked = True
                elif capability == "chemical_equilibrium":
                    raw_temperature = input_payload.get("temperature_k")
                    raw_pressure = input_payload.get("pressure_atm")
                    composition = input_payload.get("composition")
                    mechanism = input_payload.get("mechanism", "gri30.yaml")
                    if (isinstance(raw_temperature, bool) or not isinstance(raw_temperature, (int, float))
                            or isinstance(raw_pressure, bool) or not isinstance(raw_pressure, (int, float))
                            or not isinstance(composition, str) or not composition.strip()
                            or len(composition.strip()) > 1000
                            or mechanism not in {"gri30.yaml", "h2o2.yaml", "air.yaml"}):
                        return self._blocked("Cantera equilibrium inputs are malformed.")
                    temperature = float(raw_temperature)
                    pressure_pa = float(raw_pressure) * 101325.0
                    if (not math.isfinite(temperature) or temperature <= 0
                            or not math.isfinite(pressure_pa) or pressure_pa <= 0):
                        return self._blocked("Cantera equilibrium inputs must be finite and positive.")
                    try:
                        import cantera as ct
                        independent_gas = ct.Solution(mechanism)
                        independent_gas.TPX = temperature, pressure_pa, composition.strip()
                        independent_gas.equilibrate("TP")
                        expected_fractions = {
                            name: float(independent_gas[name].X[0])
                            for name in independent_gas.species_names
                            if float(independent_gas[name].X[0]) > 1e-10
                        }
                        expected_pressure = float(independent_gas.P)
                        expected_temperature = float(independent_gas.T)
                    except Exception:
                        return self._blocked("Cantera could not independently recompute the submitted TP equilibrium.")
                    if (not math.isfinite(expected_temperature) or not math.isfinite(expected_pressure)
                            or not close("temperature_k", expected_temperature)
                            or not close("pressure_pa", expected_pressure)):
                        return self._blocked("Cantera equilibrium state does not match independent recomputation.")
                    fractions = payload.get("mole_fractions")
                    if (not isinstance(fractions, dict) or set(fractions) != set(expected_fractions)
                            or any(not isinstance(name, str) or not name.strip()
                                   or isinstance(value, bool) or not isinstance(value, (int, float))
                                   or not math.isfinite(float(value)) or not 0 <= float(value) <= 1
                                   for name, value in fractions.items())):
                        return self._blocked("Cantera mole-fraction output is malformed.")
                    if any(not close_fraction(name, value) for name, value in expected_fractions.items()):
                        return self._blocked("Cantera mole fractions do not match independent recomputation.")
                    if payload.get("tool") != "Cantera":
                        return self._blocked("Chemical-equilibrium tool provenance is invalid.")
                    checks.append("cantera_tp_equilibrium_recomputed_with_fresh_solution")
                    domain_checked = True
                elif capability == "unit_conversion":
                    raw_value = input_payload.get("value")
                    source_unit = input_payload.get("source_unit")
                    target_unit = input_payload.get("target_unit")
                    if (isinstance(raw_value, bool) or not isinstance(raw_value, (int, float))
                            or not math.isfinite(float(raw_value))
                            or not isinstance(source_unit, str) or not source_unit.strip()
                            or len(source_unit) > 80
                            or not isinstance(target_unit, str) or not target_unit.strip()
                            or len(target_unit) > 80):
                        return self._blocked("Unit-conversion inputs are malformed.")
                    try:
                        import pint
                        independent_registry = pint.UnitRegistry(autoconvert_offset_to_baseunit=True)
                        independently_converted = independent_registry.Quantity(
                            float(raw_value), source_unit.strip()
                        ).to(target_unit.strip())
                        expected_magnitude = float(independently_converted.magnitude)
                        expected_target = str(independently_converted.units)
                        expected_dimensions = str(independently_converted.dimensionality)
                    except Exception:
                        return self._blocked("Pint could not independently recompute the requested unit conversion.")
                    actual_magnitude = payload.get("converted_value")
                    if (not math.isfinite(expected_magnitude)
                            or isinstance(actual_magnitude, bool)
                            or not isinstance(actual_magnitude, (int, float))
                            or not math.isfinite(float(actual_magnitude))
                            or not math.isclose(float(actual_magnitude), expected_magnitude,
                                                rel_tol=1e-9, abs_tol=1e-9)
                            or not close("input_value", float(raw_value))
                            or payload.get("input_unit") != source_unit.strip()
                            or payload.get("target_unit") != expected_target
                            or payload.get("dimensionality") != expected_dimensions
                            or payload.get("tool") != "Pint"
                            or payload.get("tool_version") != pint.__version__):
                        return self._blocked("Unit-conversion output does not match independent Pint recomputation.")
                    checks.append("unit_conversion_recomputed_with_fresh_pint_registry")
                    domain_checked = True
                elif capability == "molecule_analysis":
                    smiles = input_payload.get("smiles")
                    if not isinstance(smiles, str) or not smiles.strip() or len(smiles.strip()) > 10000:
                        return self._blocked("RDKit molecule input is malformed.")
                    try:
                        from rdkit import Chem
                        from rdkit.Chem import Descriptors, rdMolDescriptors
                        molecule = Chem.MolFromSmiles(smiles.strip())
                        if molecule is None:
                            return self._blocked("RDKit could not parse the submitted SMILES.")
                        expected = {
                            "canonical_smiles": Chem.MolToSmiles(molecule),
                            "formula": rdMolDescriptors.CalcMolFormula(molecule),
                            "molar_mass_g_mol": float(Descriptors.MolWt(molecule)),
                            "atom_count": molecule.GetNumAtoms(),
                            "bond_count": molecule.GetNumBonds(),
                        }
                    except Exception:
                        return self._blocked("RDKit could not independently recompute molecule descriptors.")
                    if (payload.get("tool") != "RDKit"
                            or payload.get("canonical_smiles") != expected["canonical_smiles"]
                            or payload.get("formula") != expected["formula"]
                            or type(payload.get("atom_count")) is not int
                            or payload.get("atom_count") != expected["atom_count"]
                            or type(payload.get("bond_count")) is not int
                            or payload.get("bond_count") != expected["bond_count"]
                            or not close("molar_mass_g_mol", expected["molar_mass_g_mol"])):
                        return self._blocked("RDKit molecule descriptors do not match independent recomputation.")
                    checks.append("rdkit_molecule_descriptors_recomputed")
                    domain_checked = True
                elif capability == "reaction_balance":
                    from src.engines.chemistry_engine import _parse_formula
                    reactants = input_payload.get("reactants")
                    products = input_payload.get("products")
                    if (not isinstance(reactants, (list, tuple))
                            or not isinstance(products, (list, tuple))
                            or not reactants or not products
                            or len(reactants) + len(products) > 24
                            or any(not isinstance(item, str) or not item.strip()
                                   or len(item) > 120 for item in [*reactants, *products])):
                        return self._blocked("Reaction-balance inputs are malformed.")
                    left_expected, right_expected = set(reactants), set(products)
                    if (len(left_expected) != len(reactants) or len(right_expected) != len(products)
                            or left_expected & right_expected):
                        return self._blocked("Reaction-balance inputs contain duplicate or overlapping species.")
                    left = payload.get("reactants")
                    right = payload.get("products")
                    if (not isinstance(left, dict) or not isinstance(right, dict)
                            or set(left) != left_expected or set(right) != right_expected):
                        return self._blocked("Balanced reaction species do not match the submitted reaction.")
                    coefficients = []
                    for side in (left, right):
                        for formula, coefficient in side.items():
                            if type(coefficient) is not int or coefficient <= 0:
                                return self._blocked("Reaction coefficients must be positive integers.")
                            coefficients.append(coefficient)
                    atom_balance = {}
                    for side, sign in ((left, 1), (right, -1)):
                        for formula, coefficient in side.items():
                            for element, count in _parse_formula(formula).items():
                                atom_balance[element] = atom_balance.get(element, 0) + sign * count * coefficient
                    if any(total != 0 for total in atom_balance.values()):
                        return self._blocked("Balanced reaction does not conserve every element.")
                    divisor = math.gcd(*coefficients)
                    if divisor != 1:
                        return self._blocked("Reaction coefficients are not in lowest whole-number ratio.")
                    checks.append("reaction_stoichiometry_recomputed")
                    domain_checked = True
                elif capability == "dna_sequence_analysis":
                    raw_sequence = input_payload.get("sequence")
                    if not isinstance(raw_sequence, str) or not raw_sequence.isascii() or len(raw_sequence) > 4_000_000:
                        return self._blocked("DNA sequence input is outside the independent verification contract.")
                    sequence = "".join(raw_sequence.upper().split()).replace("U", "T")
                    alphabet = "ACGTRYSWKMBDHVN"
                    if not sequence or len(sequence) > 2_000_000 or any(base not in alphabet for base in sequence):
                        return self._blocked("DNA sequence input is invalid for independent verification.")
                    from collections import Counter
                    counts = {base: 0 for base in alphabet}
                    counts.update(Counter(sequence))
                    known = sum(counts[base] for base in "ACGT")
                    ambiguous = len(sequence) - known
                    gc_percent = ((counts["G"] + counts["C"]) / known * 100) if known else None
                    complement_map = str.maketrans(alphabet, "TGCAYRSWMKVHDBN")
                    complement = sequence.translate(complement_map)
                    expected_counts = counts
                    actual_counts = payload.get("base_counts")
                    if (not isinstance(actual_counts, dict)
                            or set(actual_counts) != set(alphabet)
                            or any(type(actual_counts.get(base)) is not int for base in alphabet)
                            or actual_counts != expected_counts
                            or payload.get("length_bases") != len(sequence)
                            or type(payload.get("length_bases")) is not int
                            or type(payload.get("known_bases")) is not int
                            or payload.get("known_bases") != known
                            or type(payload.get("ambiguous_bases")) is not int
                            or payload.get("ambiguous_bases") != ambiguous
                            or payload.get("complement") != complement
                            or payload.get("reverse_complement") != complement[::-1]
                            or payload.get("rna_transcript") != sequence.replace("T", "U")):
                        return self._blocked("DNA sequence output does not match independent recomputation.")
                    actual_gc = payload.get("gc_percent_of_known_bases")
                    if gc_percent is None:
                        if actual_gc is not None:
                            return self._blocked("GC percentage must be null when no canonical bases are present.")
                    elif (isinstance(actual_gc, bool) or not isinstance(actual_gc, (int, float))
                            or not math.isfinite(float(actual_gc))
                            or not math.isclose(float(actual_gc), round(gc_percent, 6), rel_tol=1e-9, abs_tol=1e-9)):
                        return self._blocked("GC percentage does not match independent recomputation.")
                    checks.append("dna_sequence_analysis_recomputed")
                    domain_checked = True
                elif capability == "financial_ratios":
                    fields = ("current_assets", "current_liabilities", "total_liabilities",
                              "total_equity", "revenue", "cost_of_goods_sold",
                              "operating_income", "net_income")
                    raw = [input_payload.get(key) for key in fields]
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Financial-ratio inputs are malformed.")
                    ca, cl, liabilities, equity, revenue, cogs, operating, net = map(float, raw)
                    if cl <= 0 or equity <= 0 or revenue <= 0 or min(ca, liabilities, cogs) < 0:
                        return self._blocked("Financial-ratio inputs violate the supported domain.")
                    expected = {
                        "current_ratio": ca / cl,
                        "debt_to_equity": liabilities / equity,
                        "gross_margin": (revenue - cogs) / revenue,
                        "operating_margin": operating / revenue,
                        "net_margin": net / revenue,
                    }
                    actual = payload.get("ratios")
                    if not isinstance(actual, dict) or any(
                            key not in actual or isinstance(actual[key], bool)
                            or not isinstance(actual[key], (int, float))
                            or not math.isfinite(float(actual[key]))
                            or not math.isclose(float(actual[key]), value, rel_tol=1e-9, abs_tol=1e-9)
                            for key, value in expected.items()):
                        return self._blocked("Financial ratios do not match recomputation.")
                    checks.append("financial_ratios_recomputed")
                    domain_checked = True
                elif capability == "straight_line_depreciation":
                    raw = [input_payload.get(key) for key in
                           ("asset_cost", "salvage_value", "useful_life_years")]
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Depreciation inputs are malformed.")
                    cost, salvage, life = map(float, raw)
                    if cost < 0 or salvage < 0 or salvage > cost or life <= 0:
                        return self._blocked("Depreciation inputs violate the supported domain.")
                    annual = (cost - salvage) / life
                    expected = {"depreciable_amount": cost - salvage,
                                "annual_depreciation": annual,
                                "monthly_depreciation": annual / 12}
                    if not all(math.isfinite(value) for value in expected.values()) or not all(
                            close(key, value) for key, value in expected.items()):
                        return self._blocked("Straight-line depreciation does not match recomputation.")
                    checks.append("straight_line_depreciation_recomputed")
                    domain_checked = True
                elif capability == "discounted_cash_flow":
                    initial = input_payload.get("initial_investment")
                    rate = input_payload.get("discount_rate")
                    flows = input_payload.get("cash_flows")
                    if (isinstance(initial, bool) or not isinstance(initial, (int, float))
                            or isinstance(rate, bool) or not isinstance(rate, (int, float))
                            or not math.isfinite(float(initial)) or not math.isfinite(float(rate))
                            or not isinstance(flows, list) or not 1 <= len(flows) <= 200
                            or any(isinstance(value, bool) or not isinstance(value, (int, float))
                                   or not math.isfinite(float(value)) for value in flows)):
                        return self._blocked("Discounted-cash-flow inputs are malformed.")
                    initial, rate = float(initial), float(rate)
                    values = [float(value) for value in flows]
                    if initial < 0 or not 0 <= rate <= 5:
                        return self._blocked("Discounted-cash-flow inputs violate the supported domain.")
                    discounted = [value / ((1 + rate) ** (index + 1))
                                  for index, value in enumerate(values)]
                    npv = math.fsum([-initial, *discounted])
                    actual_pv = payload.get("present_value_by_period")
                    if (not math.isfinite(npv) or not all(math.isfinite(value) for value in discounted)
                            or not isinstance(actual_pv, list) or len(actual_pv) != len(discounted)
                            or not close("net_present_value", npv)
                            or any(isinstance(actual, bool) or not isinstance(actual, (int, float))
                                   or not math.isfinite(float(actual))
                                   or not math.isclose(float(actual), expected, rel_tol=1e-9, abs_tol=1e-9)
                                   for actual, expected in zip(actual_pv, discounted))):
                        return self._blocked("Discounted cash flow does not match recomputation.")
                    checks.append("discounted_cash_flow_recomputed")
                    domain_checked = True
                elif capability == "simply_supported_beam_center_load":
                    raw = [input_payload.get(key) for key in
                           ("point_load_n", "span_m", "youngs_modulus_gpa", "second_moment_mm4")]
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Beam-analysis inputs are malformed.")
                    force, span, modulus, inertia = map(float, raw)
                    if force < 0 or span <= 0 or modulus <= 0 or inertia <= 0:
                        return self._blocked("Beam-analysis inputs violate the supported domain.")
                    span_mm, modulus_n_mm2 = span * 1000, modulus * 1000
                    expected = {
                        "support_reaction_each_n": force / 2,
                        "maximum_bending_moment_n_m": force * span / 4,
                        "maximum_midspan_deflection_mm":
                            force * span_mm ** 3 / (48 * modulus_n_mm2 * inertia),
                    }
                    if not all(math.isfinite(value) for value in expected.values()) or not all(
                            close(key, value) for key, value in expected.items()):
                        return self._blocked("Beam-analysis output does not match Euler-Bernoulli recomputation.")
                    checks.append("simply_supported_beam_center_load_recomputed")
                    domain_checked = True
                elif capability == "thermal_expansion":
                    raw = [input_payload.get(key) for key in
                           ("original_length_m", "linear_expansion_per_c", "temperature_change_c")]
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Thermal-expansion inputs are malformed.")
                    length, coefficient, delta_t = map(float, raw)
                    if length < 0 or coefficient < 0:
                        return self._blocked("Thermal-expansion inputs violate the supported domain.")
                    change = length * coefficient * delta_t
                    final = length + change
                    expected = {"length_change_m": change, "final_length_m": final,
                                "length_change_mm": change * 1000}
                    if (final < 0 or not all(math.isfinite(value) for value in expected.values())
                            or not all(close(key, value) for key, value in expected.items())):
                        return self._blocked("Thermal-expansion output does not match recomputation.")
                    checks.append("thermal_expansion_recomputed")
                    domain_checked = True
                elif capability == "axial_member_analysis":
                    raw = [input_payload.get(key) for key in
                           ("axial_force_n", "cross_section_area_mm2", "length_mm",
                            "youngs_modulus_gpa", "yield_strength_mpa")]
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Axial-member inputs are malformed.")
                    force, area, length, modulus, yield_strength = map(float, raw)
                    if area <= 0 or length < 0 or modulus <= 0 or yield_strength <= 0:
                        return self._blocked("Axial-member inputs violate the supported domain.")
                    stress = force / area
                    strain = stress / (modulus * 1000)
                    extension = strain * length
                    safety_factor = yield_strength / abs(stress) if stress else None
                    if (not all(math.isfinite(value) for value in (stress, strain, extension))
                            or (safety_factor is not None and not math.isfinite(safety_factor))
                            or not close("axial_stress_mpa", stress)
                            or not close("engineering_strain", strain)
                            or not close("axial_extension_mm", extension)
                            or payload.get("yield_safety_factor") != safety_factor):
                        return self._blocked("Axial-member output does not match linear-elastic recomputation.")
                    checks.append("axial_member_analysis_recomputed")
                    domain_checked = True
                elif capability == "session_training_load":
                    sessions = input_payload.get("sessions")
                    if not isinstance(sessions, list) or not 1 <= len(sessions) <= 500:
                        return self._blocked("Training sessions are malformed.")
                    expected_rows, total = [], 0.0
                    for index, session in enumerate(sessions):
                        if not isinstance(session, dict):
                            return self._blocked("Training session entry is malformed.")
                        duration, rpe = session.get("duration_minutes"), session.get("session_rpe")
                        if any(isinstance(value, bool) or not isinstance(value, (int, float))
                               or not math.isfinite(float(value)) for value in (duration, rpe)):
                            return self._blocked("Training session values are malformed.")
                        duration, rpe = float(duration), float(rpe)
                        if not 0 < duration <= 1440 or not 0 <= rpe <= 10:
                            return self._blocked("Training session values are outside supported bounds.")
                        load = duration * rpe
                        total += load
                        expected_rows.append({"session": index + 1, "duration_minutes": duration,
                                              "session_rpe": rpe, "load_arbitrary_units": load})
                    actual_rows = payload.get("sessions")
                    if (not math.isfinite(total) or not close("total_session_load_arbitrary_units", total)
                            or payload.get("session_count") != len(sessions)
                            or not isinstance(actual_rows, list) or len(actual_rows) != len(expected_rows)):
                        return self._blocked("Training-load summary does not match recomputation.")
                    for actual, expected in zip(actual_rows, expected_rows):
                        if (not isinstance(actual, dict) or actual.get("session") != expected["session"]
                                or not all(
                                    isinstance(actual.get(key), (int, float))
                                    and not isinstance(actual.get(key), bool)
                                    and math.isclose(float(actual[key]), value, rel_tol=1e-9, abs_tol=1e-9)
                                    for key, value in expected.items() if key != "session")):
                            return self._blocked("Training-load session row does not match recomputation.")
                    checks.append("session_training_load_recomputed")
                    domain_checked = True
                elif capability == "chronology_audit":
                    from datetime import date
                    events = input_payload.get("events")
                    if not isinstance(events, list) or not 1 <= len(events) <= 500:
                        return self._blocked("Chronology events are malformed.")
                    expected_rows = []
                    for index, event in enumerate(events):
                        if not isinstance(event, dict):
                            return self._blocked("Chronology event entry is malformed.")
                        label, raw_date, source = event.get("label"), event.get("date"), event.get("source")
                        if (not isinstance(label, str) or not label.strip() or len(label) > 240
                                or not isinstance(raw_date, str) or not isinstance(source, str)
                                or not source.strip() or len(source) > 500):
                            return self._blocked("Chronology event fields are malformed.")
                        parsed = date.fromisoformat(raw_date)
                        expected_rows.append({"label": label.strip(), "date": parsed.isoformat(),
                                              "source": source.strip(), "_ordinal": index})
                    ordered = sorted(expected_rows, key=lambda row: (row["date"], row["_ordinal"]))
                    duplicates = sorted({row["date"] for row in ordered
                                         if sum(other["date"] == row["date"] for other in ordered) > 1})
                    for row in ordered:
                        row.pop("_ordinal")
                    if payload.get("events") != ordered or payload.get("event_count") != len(ordered) or payload.get("duplicate_dates") != duplicates:
                        return self._blocked("Chronology order or duplicate-date report does not match recomputation.")
                    checks.append("chronology_audit_recomputed")
                    domain_checked = True
                elif capability == "timeline_interval_analysis":
                    from datetime import date
                    start_raw, end_raw = input_payload.get("start_date"), input_payload.get("end_date")
                    if not isinstance(start_raw, str) or not isinstance(end_raw, str):
                        return self._blocked("Timeline dates must be ISO date strings.")
                    start_date, end_date = date.fromisoformat(start_raw), date.fromisoformat(end_raw)
                    if end_date < start_date:
                        return self._blocked("Timeline end date precedes start date.")
                    days = (end_date - start_date).days
                    expected = {"elapsed_days": days, "elapsed_weeks": days / 7,
                                "inclusive_calendar_days": days + 1}
                    if (payload.get("start_date") != start_date.isoformat()
                            or payload.get("end_date") != end_date.isoformat()
                            or not all(close(key, value) for key, value in expected.items())):
                        return self._blocked("Timeline interval does not match calendar recomputation.")
                    checks.append("timeline_interval_recomputed")
                    domain_checked = True
                elif capability == "largest_remainder_allocation":
                    parties, seats = input_payload.get("parties"), input_payload.get("seats")
                    if (not isinstance(parties, list) or not 1 <= len(parties) <= 100
                            or type(seats) is not int or not 1 <= seats <= 10000):
                        return self._blocked("Largest-remainder allocation inputs are malformed.")
                    names, votes = set(), []
                    for party in parties:
                        if not isinstance(party, dict):
                            return self._blocked("Largest-remainder party entry is malformed.")
                        name, count = party.get("name"), party.get("votes")
                        if (not isinstance(name, str) or not name.strip() or len(name.strip()) > 120
                                or type(count) is not int or count < 0 or name.strip() in names):
                            return self._blocked("Party names or vote counts are invalid.")
                        name = name.strip()
                        names.add(name)
                        votes.append((name, count))
                    total = sum(count for _, count in votes)
                    if total <= 0:
                        return self._blocked("Largest-remainder allocation requires positive total votes.")
                    rows = []
                    for name, count in votes:
                        quotient, remainder = divmod(count * seats, total)
                        rows.append({"name": name, "votes": count, "seats": quotient,
                                     "remainder_numerator": remainder,
                                     "remainder_denominator": total})
                    remaining = seats - sum(row["seats"] for row in rows)
                    order = sorted(range(len(rows)),
                                   key=lambda index: (-rows[index]["remainder_numerator"], index))
                    for index in order[:remaining]:
                        rows[index]["seats"] += 1
                    if payload.get("total_votes") != total or payload.get("results") != rows:
                        return self._blocked("Hamilton allocation does not match exact quota and remainder recomputation.")
                    checks.append("largest_remainder_allocation_recomputed")
                    domain_checked = True
                elif capability == "voter_turnout":
                    eligible, cast = input_payload.get("eligible_voters"), input_payload.get("ballots_cast")
                    invalid = input_payload.get("invalid_ballots", 0)
                    if any(type(value) is not int or value < 0 for value in (eligible, cast, invalid)):
                        return self._blocked("Voter-turnout counts must be nonnegative integers.")
                    if eligible <= 0 or cast > eligible or invalid > cast:
                        return self._blocked("Voter-turnout counts are inconsistent.")
                    valid = cast - invalid
                    expected = cast / eligible * 100
                    if (not close("turnout_percent", expected)
                            or payload.get("valid_ballots") != valid
                            or payload.get("invalid_ballots") != invalid):
                        return self._blocked("Voter-turnout output does not match recomputation.")
                    expected_valid_pct = valid / cast * 100 if cast else None
                    actual_valid_pct = payload.get("valid_ballot_percent_of_cast")
                    if expected_valid_pct is None:
                        if actual_valid_pct is not None:
                            return self._blocked("Valid-ballot percentage must be null when no ballots were cast.")
                    elif not close("valid_ballot_percent_of_cast", expected_valid_pct):
                        return self._blocked("Valid-ballot percentage does not match recomputation.")
                    checks.append("voter_turnout_recomputed")
                    domain_checked = True
                elif capability == "z_score_standardization":
                    values = input_payload.get("values")
                    if (not isinstance(values, list) or not 2 <= len(values) <= 10000
                            or any(isinstance(value, bool) or not isinstance(value, (int, float))
                                   or not math.isfinite(float(value)) for value in values)):
                        return self._blocked("Z-score inputs are malformed.")
                    numbers = [float(value) for value in values]
                    scale = max(abs(value) for value in numbers)
                    if scale == 0:
                        return self._blocked("Z-score inputs have zero variance.")
                    scaled = [value / scale for value in numbers]
                    mean_scaled = math.fsum(scaled) / len(scaled)
                    variance_scaled = math.fsum((value - mean_scaled) ** 2 for value in scaled) / len(scaled)
                    deviation_scaled = math.sqrt(variance_scaled)
                    if deviation_scaled <= 0 or not math.isfinite(deviation_scaled):
                        return self._blocked("Z-score inputs have zero or invalid variance.")
                    expected_mean = mean_scaled * scale
                    expected_sd = deviation_scaled * scale
                    expected_scores = [(value - mean_scaled) / deviation_scaled for value in scaled]
                    actual_scores = payload.get("z_scores")
                    if (not math.isfinite(expected_mean) or not math.isfinite(expected_sd)
                            or not close("mean", expected_mean)
                            or not close("population_standard_deviation", expected_sd)
                            or not isinstance(actual_scores, list) or len(actual_scores) != len(expected_scores)
                            or any(isinstance(actual, bool) or not isinstance(actual, (int, float))
                                   or not math.isfinite(float(actual))
                                   or not math.isclose(float(actual), expected, rel_tol=1e-9, abs_tol=1e-9)
                                   for actual, expected in zip(actual_scores, expected_scores))):
                        return self._blocked("Z-score output does not match recomputation.")
                    checks.append("z_score_standardization_recomputed")
                    domain_checked = True
                elif capability == "gini_coefficient":
                    values = input_payload.get("values")
                    if (not isinstance(values, list) or not 2 <= len(values) <= 100000
                            or any(isinstance(value, bool) or not isinstance(value, (int, float))
                                   or not math.isfinite(float(value)) or float(value) < 0
                                   for value in values)):
                        return self._blocked("Gini inputs are malformed.")
                    ordered = sorted(float(value) for value in values)
                    scale = ordered[-1]
                    if scale <= 0:
                        return self._blocked("Gini inputs must have a positive total.")
                    normalized = [value / scale for value in ordered]
                    total_scaled = math.fsum(normalized)
                    n = len(normalized)
                    weighted = math.fsum((index + 1) * value
                                         for index, value in enumerate(normalized))
                    expected = min(1.0, max(0.0,
                        (2 * weighted) / (n * total_scaled) - (n + 1) / n))
                    if (not close("gini_coefficient", expected)
                            or payload.get("population_count") != n):
                        return self._blocked("Gini coefficient does not match recomputation.")
                    checks.append("gini_coefficient_recomputed")
                    domain_checked = True
                elif capability == "dhondt_seat_allocation":
                    parties, seats = input_payload.get("parties"), input_payload.get("seats")
                    if (not isinstance(parties, list) or not 1 <= len(parties) <= 100
                            or type(seats) is not int or not 1 <= seats <= 10000):
                        return self._blocked("D'Hondt inputs are malformed.")
                    rows, names = [], set()
                    for party in parties:
                        if not isinstance(party, dict):
                            return self._blocked("D'Hondt party entry is malformed.")
                        name, votes = party.get("name"), party.get("votes")
                        if (not isinstance(name, str) or not name.strip() or len(name) > 120
                                or type(votes) is not int or votes < 0 or name.strip() in names):
                            return self._blocked("D'Hondt party names or votes are invalid.")
                        names.add(name.strip())
                        rows.append({"name": name.strip(), "votes": votes, "seats": 0})
                    if not rows or not any(row["votes"] for row in rows):
                        return self._blocked("D'Hondt requires at least one party with votes.")
                    order = []
                    for seat_no in range(1, seats + 1):
                        winner = 0
                        for candidate in range(1, len(rows)):
                            left = rows[candidate]["votes"] * (rows[winner]["seats"] + 1)
                            right = rows[winner]["votes"] * (rows[candidate]["seats"] + 1)
                            if left > right:
                                winner = candidate
                        rows[winner]["seats"] += 1
                        order.append({"seat": seat_no, "party": rows[winner]["name"],
                                      "quotient": {"numerator": rows[winner]["votes"],
                                                   "denominator": rows[winner]["seats"]}})
                    if payload.get("results") != rows or payload.get("allocation_order") != order:
                        return self._blocked("D'Hondt allocation does not match exact quotient recomputation.")
                    checks.append("dhondt_seat_allocation_recomputed")
                    domain_checked = True
                elif capability == "likert_scale_score":
                    items = input_payload.get("items")
                    minimum, maximum = input_payload.get("minimum", 1), input_payload.get("maximum", 5)
                    if (type(minimum) is not int or type(maximum) is not int
                            or minimum >= maximum or maximum - minimum > 20
                            or not isinstance(items, list) or not 1 <= len(items) <= 200):
                        return self._blocked("Likert scoring inputs are malformed.")
                    scored, total = [], 0
                    for index, item in enumerate(items):
                        if not isinstance(item, dict):
                            return self._blocked("Likert item is malformed.")
                        label, response = item.get("label"), item.get("response")
                        reverse = item.get("reverse", False)
                        if (not isinstance(label, str) or not label.strip() or len(label) > 160
                                or not isinstance(reverse, bool)):
                            return self._blocked("Likert item fields are malformed.")
                        if response is None:
                            continue
                        if type(response) is not int or not minimum <= response <= maximum:
                            return self._blocked("Likert response is outside scale bounds.")
                        score = minimum + maximum - response if reverse else response
                        total += score
                        scored.append({"label": label.strip(), "raw_response": response,
                                       "reverse_scored": reverse, "score": score})
                    if not scored:
                        return self._blocked("Likert scale has no answered items.")
                    expected = {"scored_items": scored, "answered_items": len(scored),
                                "missing_items": len(items) - len(scored), "total_score": total,
                                "mean_score": total / len(scored), "scale_minimum": minimum,
                                "scale_maximum": maximum}
                    if any(payload.get(key) != value for key, value in expected.items()):
                        return self._blocked("Likert scoring does not match item-level recomputation.")
                    checks.append("likert_scale_score_recomputed")
                    domain_checked = True
                elif capability == "cronbach_alpha":
                    matrix = input_payload.get("responses")
                    if (not isinstance(matrix, list) or not 2 <= len(matrix) <= 10000
                            or any(not isinstance(row, list) or not 2 <= len(row) <= 200
                                   for row in matrix)):
                        return self._blocked("Cronbach alpha response matrix is malformed.")
                    width = len(matrix[0])
                    if any(len(row) != width for row in matrix):
                        return self._blocked("Cronbach alpha response matrix is not rectangular.")
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for row in matrix for value in row):
                        return self._blocked("Cronbach alpha responses must be finite numbers.")
                    numbers = [[float(value) for value in row] for row in matrix]
                    scale = max(abs(value) for row in numbers for value in row)
                    if scale == 0:
                        return self._blocked("Cronbach alpha total-score variance is zero.")
                    normalized = [[value / scale for value in row] for row in numbers]
                    def sample_variance(values):
                        mean = math.fsum(values) / len(values)
                        return math.fsum((value - mean) ** 2 for value in values) / (len(values) - 1)
                    totals = [math.fsum(row) for row in normalized]
                    total_var = sample_variance(totals)
                    if total_var <= 0 or not math.isfinite(total_var):
                        return self._blocked("Cronbach alpha total-score variance is invalid.")
                    item_vars = [sample_variance([row[index] for row in normalized])
                                 for index in range(width)]
                    alpha = width / (width - 1) * (1 - math.fsum(item_vars) / total_var)
                    total_sd = scale * math.sqrt(total_var)
                    total_variance = total_sd * total_sd
                    item_variances = []
                    for variance in item_vars:
                        sd = scale * math.sqrt(variance)
                        item_variances.append(sd * sd)
                    if (not all(math.isfinite(value) for value in [alpha, total_variance, *item_variances])
                            or not close("cronbach_alpha", alpha)
                            or payload.get("respondent_count") != len(matrix)
                            or payload.get("item_count") != width
                            or not close("total_score_variance", total_variance)
                            or not isinstance(payload.get("item_variances"), list)
                            or len(payload["item_variances"]) != width
                            or any(isinstance(actual, bool) or not isinstance(actual, (int, float))
                                   or not math.isfinite(float(actual))
                                   or not math.isclose(float(actual), expected, rel_tol=1e-9, abs_tol=1e-9)
                                   for actual, expected in zip(payload["item_variances"], item_variances))):
                        return self._blocked("Cronbach alpha output does not match sample-variance recomputation.")
                    checks.append("cronbach_alpha_recomputed")
                    domain_checked = True
                elif capability == "cash_conversion_cycle":
                    raw = [input_payload.get(key) for key in
                           ("net_credit_sales", "cost_of_goods_sold", "average_receivables",
                            "average_inventory", "average_payables")]
                    days = input_payload.get("period_days", 365)
                    if (any(isinstance(value, bool) or not isinstance(value, (int, float))
                            or not math.isfinite(float(value)) for value in raw + [days])):
                        return self._blocked("Cash-conversion inputs are malformed.")
                    sales, cogs, receivables, inventory, payables = map(float, raw)
                    days = float(days)
                    if (sales <= 0 or cogs <= 0 or min(receivables, inventory, payables) < 0
                            or not 1 <= days <= 366):
                        return self._blocked("Cash-conversion inputs violate the supported domain.")
                    expected = {"days_sales_outstanding": receivables / sales * days,
                                "days_inventory_outstanding": inventory / cogs * days,
                                "days_payables_outstanding": payables / cogs * days}
                    expected["cash_conversion_cycle_days"] = (
                        expected["days_sales_outstanding"] + expected["days_inventory_outstanding"]
                        - expected["days_payables_outstanding"])
                    if (not all(math.isfinite(value) for value in expected.values())
                            or not all(close(key, value) for key, value in expected.items())):
                        return self._blocked("Cash-conversion cycle does not match recomputation.")
                    checks.append("cash_conversion_cycle_recomputed")
                    domain_checked = True
                elif capability == "color_contrast":
                    def luminance(hex_color):
                        if (not isinstance(hex_color, str)
                                or not re.fullmatch(r"#[0-9a-fA-F]{6}", hex_color)):
                            raise ValueError("invalid_hex_color")
                        channels = [int(hex_color[index:index + 2], 16) / 255
                                    for index in (1, 3, 5)]
                        linear = [channel / 12.92 if channel <= 0.04045
                                  else ((channel + 0.055) / 1.055) ** 2.4
                                  for channel in channels]
                        return math.fsum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))
                    foreground = luminance(input_payload.get("foreground"))
                    background = luminance(input_payload.get("background"))
                    ratio = (max(foreground, background) + 0.05) / (min(foreground, background) + 0.05)
                    expected = {"contrast_ratio": round(ratio, 4),
                                "wcag_aa_normal_text": ratio >= 4.5,
                                "wcag_aa_large_text": ratio >= 3.0,
                                "wcag_aaa_normal_text": ratio >= 7.0,
                                "wcag_aaa_large_text": ratio >= 4.5}
                    if any(payload.get(key) != value for key, value in expected.items()):
                        return self._blocked("WCAG contrast output does not match relative-luminance recomputation.")
                    checks.append("wcag_color_contrast_recomputed")
                    domain_checked = True
                elif capability == "legal_citation_completeness":
                    required = ("jurisdiction", "court", "year", "case_name")
                    optional = ("reporter", "volume", "page", "neutral_citation", "docket_number")
                    record = {}
                    for field in required:
                        value = input_payload.get(field)
                        if not isinstance(value, str) or not value.strip() or len(value.strip()) > 240:
                            return self._blocked("Legal citation required fields are malformed.")
                        record[field] = value.strip()
                    if not re.fullmatch(r"(?:1[5-9]\d{2}|20\d{2}|21\d{2})", record["year"]):
                        return self._blocked("Legal citation year is outside the supported format.")
                    for field in optional:
                        value = input_payload.get(field)
                        if value is not None:
                            if not isinstance(value, str) or not value.strip() or len(value.strip()) > 240:
                                return self._blocked("Legal citation optional field is malformed.")
                            record[field] = value.strip()
                    if not any(record.get(field) for field in ("reporter", "neutral_citation", "docket_number")):
                        return self._blocked("Legal citation identifier is missing.")
                    if payload.get("citation_record") != record or payload.get("completeness") != "minimum_fields_present":
                        return self._blocked("Legal citation completeness output does not match supplied fields.")
                    checks.append("legal_citation_completeness_recomputed")
                    domain_checked = True
                elif capability == "irac_structure_check":
                    sections = {}
                    for field in ("issue", "rule", "application", "conclusion"):
                        value = input_payload.get(field)
                        if not isinstance(value, str) or not value.strip() or len(value.strip()) > 5000:
                            return self._blocked("IRAC section is malformed or empty.")
                        sections[field] = value.strip()
                    counts = {field: len(value.split()) for field, value in sections.items()}
                    if (payload.get("structure") != sections or payload.get("word_counts") != counts
                            or payload.get("total_words") != sum(counts.values())
                            or payload.get("structure_complete") is not True):
                        return self._blocked("IRAC structure output does not match section recomputation.")
                    checks.append("irac_structure_check_recomputed")
                    domain_checked = True
                elif capability == "shannon_diversity":
                    counts = input_payload.get("counts")
                    if not isinstance(counts, dict) or not 1 <= len(counts) <= 1000:
                        return self._blocked("Shannon diversity counts are malformed.")
                    clean = {}
                    for label, count in counts.items():
                        if (not isinstance(label, str) or not label.strip() or len(label.strip()) > 120
                                or type(count) is not int or count < 0):
                            return self._blocked("Shannon diversity category/count is invalid.")
                        clean[label.strip()] = count
                    total = sum(clean.values())
                    if total <= 0:
                        return self._blocked("Shannon diversity total must be positive.")
                    proportions = {key: value / total for key, value in clean.items() if value > 0}
                    entropy = -math.fsum(value * math.log(value) for value in proportions.values())
                    effective = math.exp(entropy)
                    if (payload.get("total_observations") != total
                            or payload.get("category_count") != len(proportions)
                            or not close("shannon_entropy_nats", entropy)
                            or not close("effective_number_of_categories", effective)
                            or payload.get("proportions") != proportions):
                        return self._blocked("Shannon diversity output does not match frequency recomputation.")
                    checks.append("shannon_diversity_recomputed")
                    domain_checked = True
                elif capability == "categorical_crosstab":
                    records = input_payload.get("records")
                    row_field, column_field = input_payload.get("row_field"), input_payload.get("column_field")
                    if (not isinstance(records, list) or not 1 <= len(records) <= 10000
                            or not isinstance(row_field, str) or not row_field.strip()
                            or not isinstance(column_field, str) or not column_field.strip()
                            or row_field == column_field):
                        return self._blocked("Categorical cross-tab inputs are malformed.")
                    counts, row_totals, columns = {}, {}, set()
                    for record in records:
                        if not isinstance(record, dict):
                            return self._blocked("Categorical cross-tab record is malformed.")
                        row, col = record.get(row_field), record.get(column_field)
                        if (not isinstance(row, str) or not row.strip() or len(row.strip()) > 120
                                or not isinstance(col, str) or not col.strip() or len(col.strip()) > 120):
                            return self._blocked("Categorical cross-tab categories are invalid.")
                        row, col = row.strip(), col.strip()
                        counts.setdefault(row, {})
                        counts[row][col] = counts[row].get(col, 0) + 1
                        row_totals[row] = row_totals.get(row, 0) + 1
                        columns.add(col)
                    ordered_columns = sorted(columns)
                    rows = []
                    for row in sorted(counts):
                        cells = {col: counts[row].get(col, 0) for col in ordered_columns}
                        rows.append({"category": row, "count": row_totals[row], "cells": cells,
                                     "row_percentages": {col: round(cells[col] / row_totals[row] * 100, 4)
                                                         for col in ordered_columns}})
                    if (payload.get("row_field") != row_field or payload.get("column_field") != column_field
                            or payload.get("total_records") != len(records)
                            or payload.get("column_categories") != ordered_columns
                            or payload.get("rows") != rows):
                        return self._blocked("Categorical cross-tab does not match raw-record recomputation.")
                    checks.append("categorical_crosstab_recomputed")
                    domain_checked = True
                elif capability == "hsl_color_harmony":
                    raw = input_payload.get("color")
                    if not isinstance(raw, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", raw):
                        return self._blocked("HSL harmony input must be a six-digit RGB hex color.")
                    red, green, blue = (int(raw[index:index + 2], 16) / 255
                                        for index in (1, 3, 5))
                    high, low = max(red, green, blue), min(red, green, blue)
                    light = (high + low) / 2
                    if high == low:
                        hue, saturation = 0.0, 0.0
                    else:
                        delta = high - low
                        saturation = delta / (1 - abs(2 * light - 1))
                        if high == red:
                            hue = ((green - blue) / delta) % 6
                        elif high == green:
                            hue = (blue - red) / delta + 2
                        else:
                            hue = (red - green) / delta + 4
                        hue *= 60
                    def hue_hex(angle):
                        chroma = (1 - abs(2 * light - 1)) * saturation
                        x = chroma * (1 - abs((angle / 60) % 2 - 1))
                        offset = light - chroma / 2
                        sector = int(angle // 60) % 6
                        parts = [(chroma, x, 0), (x, chroma, 0), (0, chroma, x),
                                 (0, x, chroma), (x, 0, chroma), (chroma, 0, x)][sector]
                        return "#" + "".join(f"{round((value + offset) * 255):02X}" for value in parts)
                    expected_hsl = {"hue_degrees": round(hue, 4),
                                    "saturation_percent": round(saturation * 100, 4),
                                    "lightness_percent": round(light * 100, 4)}
                    expected_harmonies = {
                        "complementary": [hue_hex((hue + 180) % 360)],
                        "analogous": [hue_hex((hue - 30) % 360), hue_hex((hue + 30) % 360)],
                        "triadic": [hue_hex((hue + 120) % 360), hue_hex((hue + 240) % 360)]}
                    if (payload.get("input") != raw.upper() or payload.get("hsl") != expected_hsl
                            or payload.get("harmonies") != expected_harmonies):
                        return self._blocked("HSL harmony output does not match hue-rotation recomputation.")
                    checks.append("hsl_color_harmony_recomputed")
                    domain_checked = True
                elif capability == "palette_contrast_audit":
                    foregrounds, background = input_payload.get("foregrounds"), input_payload.get("background")
                    if not isinstance(foregrounds, list) or not 1 <= len(foregrounds) <= 50:
                        return self._blocked("Palette foreground list is malformed.")
                    def relative_luminance(hex_color):
                        if not isinstance(hex_color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", hex_color):
                            raise ValueError("invalid_color")
                        channels = [int(hex_color[index:index + 2], 16) / 255
                                    for index in (1, 3, 5)]
                        linear = [value / 12.92 if value <= 0.04045
                                  else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
                        return math.fsum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))
                    bg_lum = relative_luminance(background)
                    rows = []
                    for foreground in foregrounds:
                        fg_lum = relative_luminance(foreground)
                        ratio = (max(fg_lum, bg_lum) + 0.05) / (min(fg_lum, bg_lum) + 0.05)
                        rows.append({"foreground": foreground, "contrast_ratio": round(ratio, 4),
                                     "wcag_aa_normal_text": ratio >= 4.5,
                                     "wcag_aa_large_text": ratio >= 3.0,
                                     "wcag_aaa_normal_text": ratio >= 7.0})
                    if (payload.get("background") != background or payload.get("results") != rows
                            or payload.get("passing_aa_normal_text") != sum(row["wcag_aa_normal_text"] for row in rows)):
                        return self._blocked("Palette contrast audit does not match per-color luminance recomputation.")
                    checks.append("palette_contrast_audit_recomputed")
                    domain_checked = True
                elif capability == "argument_structure":
                    premises = input_payload.get("premises")
                    conclusion = input_payload.get("conclusion")
                    link = input_payload.get("inferential_link")
                    if (not isinstance(premises, list) or not 1 <= len(premises) <= 50
                            or any(not isinstance(value, str) or not value.strip() or len(value.strip()) > 2000
                                   for value in premises)
                            or not isinstance(conclusion, str) or not conclusion.strip() or len(conclusion.strip()) > 2000
                            or not isinstance(link, str) or not link.strip() or len(link.strip()) > 2000):
                        return self._blocked("Argument-structure inputs are malformed.")
                    clean = [value.strip() for value in premises]
                    if (payload.get("premises") != clean or payload.get("conclusion") != conclusion.strip()
                            or payload.get("inferential_link") != link.strip()
                            or payload.get("premise_count") != len(clean)
                            or payload.get("structure_complete") is not True):
                        return self._blocked("Argument structure does not match supplied premises and conclusion.")
                    checks.append("argument_structure_recomputed")
                    domain_checked = True
                elif capability in {"propositional_truth_table", "propositional_argument_validity"}:
                    def parse_proposition(expression):
                        if not isinstance(expression, str) or not expression.strip() or len(expression) > 500:
                            raise ValueError("invalid_expression")
                        tokens = re.findall(r"\s*(<->|->|\bAND\b|\bOR\b|\bNOT\b|\bXOR\b|[A-Z]|\(|\))", expression.upper())
                        if "".join(tokens).replace(" ", "") != re.sub(r"\s+", "", expression.upper()):
                            raise ValueError("unsupported_token")
                        variables = sorted({token for token in tokens if re.fullmatch(r"[A-Z]", token)})
                        if not variables or len(variables) > 8:
                            raise ValueError("variable_limit")
                        position = 0
                        def atom():
                            nonlocal position
                            if position >= len(tokens):
                                raise ValueError("unexpected_end")
                            token = tokens[position]
                            if token == "NOT":
                                position += 1
                                return ("not", atom())
                            if token == "(":
                                position += 1
                                node = iff()
                                if position >= len(tokens) or tokens[position] != ")":
                                    raise ValueError("unclosed_parenthesis")
                                position += 1
                                return node
                            if re.fullmatch(r"[A-Z]", token):
                                position += 1
                                return ("var", token)
                            raise ValueError("expected_atom")
                        def conjunction():
                            nonlocal position
                            node = atom()
                            while position < len(tokens) and tokens[position] == "AND":
                                position += 1
                                node = ("and", node, atom())
                            return node
                        def exclusive_or():
                            nonlocal position
                            node = conjunction()
                            while position < len(tokens) and tokens[position] == "XOR":
                                position += 1
                                node = ("xor", node, conjunction())
                            return node
                        def disjunction():
                            nonlocal position
                            node = exclusive_or()
                            while position < len(tokens) and tokens[position] == "OR":
                                position += 1
                                node = ("or", node, exclusive_or())
                            return node
                        def implication():
                            nonlocal position
                            node = disjunction()
                            if position < len(tokens) and tokens[position] == "->":
                                position += 1
                                node = ("imp", node, implication())
                            return node
                        def iff():
                            nonlocal position
                            node = implication()
                            while position < len(tokens) and tokens[position] == "<->":
                                position += 1
                                node = ("iff", node, implication())
                            return node
                        tree = iff()
                        if position != len(tokens):
                            raise ValueError("unexpected_token")
                        def evaluate(node, environment):
                            op = node[0]
                            if op == "var": return environment[node[1]]
                            if op == "not": return not evaluate(node[1], environment)
                            left, right = evaluate(node[1], environment), evaluate(node[2], environment)
                            if op == "and": return left and right
                            if op == "or": return left or right
                            if op == "xor": return left != right
                            if op == "imp": return (not left) or right
                            return left == right
                        return variables, tree, evaluate
                    if capability == "propositional_truth_table":
                        variables, tree, evaluate = parse_proposition(input_payload.get("expression"))
                        expected_rows = []
                        for mask in range(1 << len(variables)):
                            env = {name: bool((mask >> (len(variables) - index - 1)) & 1)
                                   for index, name in enumerate(variables)}
                            expected_rows.append({**env, "result": evaluate(tree, env)})
                        outcomes = [row["result"] for row in expected_rows]
                        classification = ("tautology" if all(outcomes) else
                                          "contradiction" if not any(outcomes) else "contingency")
                        if (payload.get("variables") != variables or payload.get("rows") != expected_rows
                                or payload.get("classification") != classification):
                            return self._blocked("Propositional truth table does not match independent logical evaluation.")
                        checks.append("propositional_truth_table_recomputed")
                        domain_checked = True
                    else:
                        premises = input_payload.get("premises")
                        conclusion = input_payload.get("conclusion")
                        if not isinstance(premises, list) or not 1 <= len(premises) <= 10:
                            return self._blocked("Propositional argument premises are malformed.")
                        parsed = [parse_proposition(value) for value in premises + [conclusion]]
                        variables = sorted({name for names, _, _ in parsed for name in names})
                        if not 1 <= len(variables) <= 8:
                            return self._blocked("Propositional argument variable count is invalid.")
                        counterexamples = []
                        for mask in range(1 << len(variables)):
                            env = {name: bool((mask >> (len(variables) - index - 1)) & 1)
                                   for index, name in enumerate(variables)}
                            values = [evaluate(tree, env) for _, tree, evaluate in parsed]
                            if all(values[:-1]) and not values[-1]:
                                counterexamples.append({**env, "premises": values[:-1],
                                                        "conclusion": values[-1]})
                        if (payload.get("valid") is not (not counterexamples)
                                or payload.get("classification") != ("valid" if not counterexamples else "invalid")
                                or payload.get("variables") != variables
                                or payload.get("counterexamples") != counterexamples):
                            return self._blocked("Propositional argument validity does not match truth-assignment recomputation.")
                        checks.append("propositional_argument_validity_recomputed")
                        domain_checked = True
                elif capability == "weekly_training_load_summary":
                    loads = input_payload.get("daily_loads")
                    if (not isinstance(loads, list) or len(loads) != 7
                            or any(isinstance(value, bool) or not isinstance(value, (int, float))
                                   or not math.isfinite(float(value)) or float(value) < 0
                                   for value in loads)):
                        return self._blocked("Weekly training loads must contain seven finite nonnegative values.")
                    values = [float(value) for value in loads]
                    total = math.fsum(values)
                    mean = total / 7
                    scale = max(values)
                    if scale == 0:
                        deviation = 0.0
                    else:
                        scaled = [value / scale for value in values]
                        scaled_mean = math.fsum(scaled) / 7
                        variance = math.fsum((value - scaled_mean) ** 2 for value in scaled) / 7
                        deviation = scale * math.sqrt(variance)
                    monotony = mean / deviation if deviation > 0 else None
                    strain = total * monotony if monotony is not None else None
                    expected = {"daily_loads": values, "weekly_load": total,
                                "mean_daily_load": mean, "population_standard_deviation": deviation,
                                "training_monotony": monotony, "training_strain": strain}
                    if (not all(math.isfinite(value) for value in (total, mean, deviation))
                            or (monotony is not None and
                                (not math.isfinite(monotony) or not math.isfinite(strain)))
                            or any(payload.get(key) != value for key, value in expected.items())):
                        return self._blocked("Weekly training summary does not match seven-day recomputation.")
                    checks.append("weekly_training_load_summary_recomputed")
                    domain_checked = True
                elif capability == "inventory_turnover":
                    cogs = input_payload.get("cost_of_goods_sold")
                    opening = input_payload.get("opening_inventory")
                    closing = input_payload.get("closing_inventory")
                    days = input_payload.get("period_days", 365)
                    raw = (cogs, opening, closing, days)
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Inventory turnover inputs must be finite numbers.")
                    cogs, opening, closing, days = map(float, raw)
                    average = opening / 2 + closing / 2
                    if cogs < 0 or min(opening, closing) < 0 or average <= 0 or not 1 <= days <= 366:
                        return self._blocked("Inventory turnover inputs violate the supported domain.")
                    turnover = cogs / average
                    days_inventory = days / turnover if turnover > 0 else None
                    if (not math.isfinite(turnover)
                            or (days_inventory is not None and not math.isfinite(days_inventory))
                            or not close("average_inventory", average)
                            or not close("inventory_turnover", turnover)
                            or (days_inventory is None and payload.get("days_inventory_outstanding") is not None)
                            or (days_inventory is not None and not close("days_inventory_outstanding", days_inventory))):
                        return self._blocked("Inventory turnover does not match recomputation.")
                    checks.append("inventory_turnover_recomputed")
                    domain_checked = True
                elif capability == "celestial_coordinate_transform":
                    source, target = input_payload.get("source_frame"), input_payload.get("target_frame")
                    longitude, latitude = input_payload.get("longitude_deg"), input_payload.get("latitude_deg")
                    if (source not in ("icrs", "galactic") or target not in ("icrs", "galactic")
                            or any(isinstance(value, bool) or not isinstance(value, (int, float))
                                   or not math.isfinite(float(value)) for value in (longitude, latitude))
                            or not 0 <= float(longitude) < 360 or not -90 <= float(latitude) <= 90):
                        return self._blocked("Celestial coordinate inputs are outside the supported static-frame domain.")
                    angle_lon, angle_lat = math.radians(float(longitude)), math.radians(float(latitude))
                    vector = [math.cos(angle_lat) * math.cos(angle_lon),
                              math.cos(angle_lat) * math.sin(angle_lon), math.sin(angle_lat)]
                    # ICRS -> Galactic rotation; inverse is the transpose.
                    matrix = ((-0.0548755604162154, -0.8734370902348850, -0.4838350155487132),
                              (0.4941094278755837, -0.4448296299600112, 0.7469822444972189),
                              (-0.8676661490190047, -0.1980763734312015, 0.4559837761750669))
                    if source == "icrs" and target == "galactic":
                        transformed = [sum(matrix[row][col] * vector[col] for col in range(3))
                                       for row in range(3)]
                    elif source == "galactic" and target == "icrs":
                        transformed = [sum(matrix[row][col] * vector[row] for row in range(3))
                                       for col in range(3)]
                    else:
                        transformed = vector
                    norm = math.sqrt(sum(value * value for value in transformed))
                    if not math.isfinite(norm) or norm <= 0:
                        return self._blocked("Celestial rotation produced an invalid vector.")
                    transformed = [value / norm for value in transformed]
                    expected_lon = math.degrees(math.atan2(transformed[1], transformed[0])) % 360.0
                    expected_lat = math.degrees(math.asin(max(-1.0, min(1.0, transformed[2]))))
                    actual_lon, actual_lat = payload.get("longitude_deg"), payload.get("latitude_deg")
                    if (payload.get("source_frame") != source or payload.get("target_frame") != target
                            or isinstance(actual_lon, bool) or not isinstance(actual_lon, (int, float))
                            or isinstance(actual_lat, bool) or not isinstance(actual_lat, (int, float))
                            or not math.isfinite(float(actual_lon)) or not math.isfinite(float(actual_lat))
                            or not 0 <= float(actual_lon) < 360 or not -90 <= float(actual_lat) <= 90):
                        return self._blocked("Celestial coordinate output is malformed.")
                    actual_lon_rad, actual_lat_rad = math.radians(float(actual_lon)), math.radians(float(actual_lat))
                    actual_vector = [math.cos(actual_lat_rad) * math.cos(actual_lon_rad),
                                     math.cos(actual_lat_rad) * math.sin(actual_lon_rad),
                                     math.sin(actual_lat_rad)]
                    dot = max(-1.0, min(1.0, sum(a * b for a, b in zip(transformed, actual_vector))))
                    angular_error_deg = math.degrees(math.acos(dot))
                    if not math.isfinite(angular_error_deg) or angular_error_deg > 1e-5:
                        return self._blocked("Celestial frame transformation does not match independent ICRS/Galactic rotation.")
                    checks.append("celestial_coordinate_rotation_recomputed")
                    domain_checked = True
                elif capability == "kepler_orbital_period":
                    axis, mass = input_payload.get("semi_major_axis_au"), input_payload.get("central_mass_solar")
                    if (any(isinstance(value, bool) or not isinstance(value, (int, float))
                            or not math.isfinite(float(value)) or float(value) <= 0
                            for value in (axis, mass))):
                        return self._blocked("Kepler inputs must be finite positive semi-major axis and central mass.")
                    log_period = (math.log(2 * math.pi)
                                  + 1.5 * (math.log(float(axis)) + math.log(149_597_870_700.0))
                                  - 0.5 * (math.log(6.67430e-11) + math.log(float(mass))
                                           + math.log(1.98847e30)))
                    try:
                        period = math.exp(log_period)
                    except OverflowError:
                        return self._blocked("Kepler period exceeds the finite output range.")
                    days, years = period / 86400.0, period / (365.25 * 86400.0)
                    if (not all(math.isfinite(value) and value > 0 for value in (period, days, years))
                            or not close("orbital_period_seconds", period)
                            or not close("orbital_period_days", days)
                            or not close("orbital_period_years", years)):
                        return self._blocked("Kepler orbital period does not match independent Newtonian recomputation.")
                    checks.append("kepler_orbital_period_recomputed")
                    domain_checked = True
                elif capability == "midi_pitch_frequency":
                    note, tuning = input_payload.get("midi_note"), input_payload.get("concert_a_hz", 440.0)
                    if (isinstance(note, bool) or not isinstance(note, (int, float))
                            or not math.isfinite(float(note)) or not float(note).is_integer()
                            or not 0 <= int(note) <= 127
                            or isinstance(tuning, bool) or not isinstance(tuning, (int, float))
                            or not math.isfinite(float(tuning)) or float(tuning) <= 0):
                        return self._blocked("MIDI pitch inputs are outside the supported domain.")
                    note, tuning = int(note), float(tuning)
                    frequency = tuning * (2 ** ((note - 69) / 12))
                    names = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
                    expected_name = f"{names[note % 12]}{note // 12 - 1}"
                    if (not math.isfinite(frequency) or payload.get("midi_note") != note
                            or payload.get("note_name") != expected_name
                            or not close_frequency_value(payload.get("frequency_hz"), frequency)
                            or not close_frequency_value(payload.get("concert_a_hz"), tuning)):
                        return self._blocked("MIDI pitch output does not match equal-tempered frequency recomputation.")
                    checks.append("midi_pitch_frequency_recomputed")
                    domain_checked = True
                elif capability == "break_even_analysis":
                    fixed, price, variable = (input_payload.get("fixed_cost"),
                                              input_payload.get("price_per_unit"),
                                              input_payload.get("variable_cost_per_unit"))
                    raw = (fixed, price, variable)
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Break-even inputs must be finite numbers.")
                    fixed, price, variable = map(float, raw)
                    if fixed < 0 or price <= 0 or variable < 0 or price <= variable:
                        return self._blocked("Break-even inputs are outside the supported positive-contribution domain.")
                    contribution = price - variable
                    exact_units = fixed / contribution
                    whole_units = math.ceil(exact_units)
                    revenue = whole_units * price
                    margin = contribution / price
                    if (not all(math.isfinite(value) for value in (exact_units, revenue, margin))
                            or not close("contribution_per_unit", contribution)
                            or not close("contribution_margin_ratio", margin)
                            or not close("break_even_units_exact", exact_units)
                            or payload.get("break_even_units_whole") != whole_units
                            or not close("break_even_revenue_at_whole_units", revenue)):
                        return self._blocked("Break-even analysis does not match independent unit-economics recomputation.")
                    checks.append("break_even_analysis_recomputed")
                    domain_checked = True
                elif capability == "unit_economics":
                    spend = input_payload.get("acquisition_spend")
                    customers = input_payload.get("new_customers")
                    revenue = input_payload.get("monthly_revenue_per_customer")
                    variable = input_payload.get("monthly_variable_cost_per_customer")
                    churn = input_payload.get("monthly_customer_churn_rate")
                    raw = (spend, customers, revenue, variable, churn)
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Unit-economics inputs must be finite numbers.")
                    spend, customers, revenue, variable, churn = map(float, raw)
                    contribution = revenue - variable
                    if (spend < 0 or customers <= 0 or not customers.is_integer()
                            or revenue < 0 or variable < 0 or contribution <= 0
                            or not 0 <= churn <= 1):
                        return self._blocked("Unit-economics inputs are outside the supported domain.")
                    cac = spend / customers
                    ltv = contribution / churn if churn > 0 else None
                    ratio = ltv / cac if ltv is not None and cac > 0 else None
                    payback = cac / contribution
                    if (not all(math.isfinite(value) for value in (cac, contribution, payback))
                            or (ltv is not None and not math.isfinite(ltv))
                            or (ratio is not None and not math.isfinite(ratio))
                            or not close("customer_acquisition_cost", cac)
                            or not close("monthly_contribution_per_customer", contribution)
                            or not close("payback_months", payback)
                            or (ltv is None and payload.get("simple_steady_state_ltv") is not None)
                            or (ltv is not None and not close("simple_steady_state_ltv", ltv))
                            or (ratio is None and payload.get("ltv_to_cac_ratio") is not None)
                            or (ratio is not None and not close("ltv_to_cac_ratio", ratio))
                            or payload.get("ltv_status") != ("finite_under_constant_churn_assumption"
                                                              if churn > 0 else "unbounded_when_churn_is_zero")):
                        return self._blocked("Unit-economics outputs do not match independent recomputation.")
                    checks.append("unit_economics_recomputed")
                    domain_checked = True
                elif capability == "linear_kinematics":
                    from fractions import Fraction
                    raw = tuple(input_payload[k] for k in
                                ("initial_velocity_m_s", "acceleration_m_s2", "time_s"))
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Kinematics inputs must be finite numeric values.")
                    u, a, t = (float(value) for value in raw)
                    if t < 0:
                        return self._blocked("Kinematics time cannot be negative.")
                    exact_u, exact_a, exact_t = (
                        Fraction.from_float(value) for value in (u, a, t)
                    )
                    final_velocity = float(exact_u + exact_a * exact_t)
                    displacement = float(exact_u * exact_t + exact_a * exact_t * exact_t / 2)
                    if not math.isfinite(final_velocity) or not math.isfinite(displacement):
                        return self._blocked("Kinematics recomputation is outside the finite numeric range.")
                    expected = {"final_velocity_m_s": final_velocity, "displacement_m": displacement}
                    if t and "average_velocity_m_s" in payload:
                        average = displacement / t
                        if not math.isfinite(average):
                            return self._blocked("Kinematics average velocity is outside the finite numeric range.")
                        expected["average_velocity_m_s"] = average
                    elif not t and "average_velocity_m_s" in payload and payload["average_velocity_m_s"] is not None:
                        return self._blocked("Average velocity must be null when elapsed time is zero.")
                    if not all(close(k, v) for k, v in expected.items()):
                        return self._blocked("Kinematics output does not match independent recomputation.")
                    checks.append("kinematics_recomputed")
                    domain_checked = True
                elif capability == "projectile_motion":
                    raw = (
                        input_payload["speed_m_s"], input_payload["angle_deg"],
                        input_payload.get("gravity_m_s2", 9.80665),
                        input_payload.get("initial_height_m", 0.0),
                    )
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Projectile inputs must be finite numeric values.")
                    speed, angle, gravity, height = (float(value) for value in raw)
                    if speed < 0 or not 0 <= angle <= 90 or gravity <= 0 or height < 0:
                        return self._blocked("Projectile inputs violate the supported physical domain.")
                    theta = math.radians(angle)
                    vx, vy = speed * math.cos(theta), speed * math.sin(theta)
                    vertical_time = vy / gravity
                    height_time = math.sqrt(2.0) * math.sqrt(height) / math.sqrt(gravity) if height else 0.0
                    flight = vertical_time + math.hypot(vertical_time, height_time)
                    height_root = vy / (math.sqrt(2.0) * math.sqrt(gravity))
                    expected = {
                        "horizontal_velocity_m_s": vx, "vertical_velocity_m_s": vy,
                        "flight_time_s": flight,
                        "horizontal_range_m": _finite_product(vx, flight),
                        "maximum_height_m": height + _finite_product(height_root, height_root),
                        "gravity_m_s2": gravity,
                    }
                    if not all(math.isfinite(value) for value in expected.values()):
                        return self._blocked("Projectile recomputation is outside the finite numeric range.")
                    if not all(close(k, v) for k, v in expected.items()):
                        return self._blocked("Projectile output does not match independent recomputation.")
                    checks.append("projectile_motion_recomputed")
                    domain_checked = True
                elif capability == "work_and_energy":
                    raw = (
                        input_payload["force_n"], input_payload["displacement_m"],
                        input_payload.get("angle_deg", 0.0), input_payload["mass_kg"],
                        input_payload["speed_m_s"],
                    )
                    if any(isinstance(value, bool) or not isinstance(value, (int, float))
                           or not math.isfinite(float(value)) for value in raw):
                        return self._blocked("Work-and-energy inputs must be finite numeric values.")
                    force, distance, angle, mass, speed = (float(value) for value in raw)
                    if distance < 0 or mass <= 0 or speed < 0:
                        return self._blocked("Work-and-energy inputs violate the supported physical domain.")
                    expected_work = _finite_product(force, distance, math.cos(math.radians(angle)))
                    expected_kinetic = _finite_product(0.5, mass, speed, speed)
                    if not math.isfinite(expected_work) or not math.isfinite(expected_kinetic):
                        return self._blocked("Work-and-energy recomputation is outside the finite numeric range.")
                    if (not close("work_j", expected_work)
                            or not close("kinetic_energy_j", expected_kinetic)
                            or not close("work_angle_deg", angle)):
                        return self._blocked("Work-and-energy output does not match independent recomputation.")
                    checks.append("work_and_energy_recomputed")
                    domain_checked = True
                elif capability == "market_equilibrium":
                    a, b, c, d = (float(input_payload[k]) for k in
                        ("demand_intercept", "demand_slope", "supply_intercept", "supply_slope"))
                    price = (a-c)/(b+d)
                    quantity = a-b*price
                    if not math.isfinite(price) or not math.isfinite(quantity):
                        return self._blocked("Market equilibrium inputs produce non-finite results.")
                    if (not close("equilibrium_price", price)
                            or not close("equilibrium_quantity", quantity)):
                        return self._blocked("Market equilibrium does not match independent recomputation.")
                    # Older callers may return only equilibrium price/quantity.
                    # Verify every extended field whenever the engine supplies it.
                    for field in ("demand_at_equilibrium", "supply_at_equilibrium"):
                        if field in payload and not close(field, quantity):
                            return self._blocked("Market equilibrium quantity fields do not match recomputation.")
                    choke_price = a / b
                    consumer_surplus = 0.5 * (choke_price - price) * quantity
                    for field, expected in (
                            ("demand_choke_price", choke_price),
                            ("consumer_surplus", consumer_surplus)):
                        if field in payload and not close(field, expected):
                            return self._blocked("Demand-side surplus does not match independent recomputation.")
                    if d > 0:
                        supply_intercept = -c / d
                        producer_surplus = 0.5 * (price - supply_intercept) * quantity
                        for field, expected in (
                                ("supply_intercept_price", supply_intercept),
                                ("producer_surplus", producer_surplus)):
                            if field in payload and not close(field, expected):
                                return self._blocked("Supply-side surplus does not match independent recomputation.")
                    elif (payload.get("supply_intercept_price") is not None
                            or payload.get("producer_surplus") is not None):
                        return self._blocked("A horizontal supply curve must not report a finite supply-intercept surplus.")
                    checks.append("market_equilibrium_recomputed")
                    domain_checked = True
                elif capability == "price_elasticity":
                    q1, q2, p1, p2 = (float(input_payload[k]) for k in
                        ("quantity_initial", "quantity_final", "price_initial", "price_final"))
                    q_mid = q1 / 2 + q2 / 2
                    p_mid = p1 / 2 + p2 / 2
                    elasticity = ((q2-q1)/q_mid)/((p2-p1)/p_mid)
                    if not close("arc_price_elasticity", elasticity):
                        return self._blocked("Elasticity does not match independent recomputation.")
                    classification = (
                        "elastic" if abs(elasticity) > 1
                        else "inelastic" if abs(elasticity) < 1
                        else "unit_elastic"
                    )
                    if payload.get("classification") != classification:
                        return self._blocked("Price-elasticity classification does not match its coefficient.")
                    checks.append("price_elasticity_and_classification_recomputed")
                    domain_checked = True
                elif capability == "ohms_law":
                    raw = {key: input_payload.get(key)
                           for key in ("voltage_v", "current_a", "resistance_ohm")}
                    known = {key: value for key, value in raw.items() if value is not None}
                    if (len(known) != 2 or any(
                            isinstance(value, bool) or not isinstance(value, (int, float))
                            or not math.isfinite(float(value))
                            for value in known.values())):
                        return self._blocked("Ohm's-law inputs are malformed.")
                    values = {key: float(value) for key, value in known.items()}
                    if values.get("resistance_ohm", 1.0) <= 0:
                        return self._blocked("Ohm's-law resistance must be positive.")
                    if "voltage_v" not in values:
                        values["voltage_v"] = values["current_a"] * values["resistance_ohm"]
                    elif "current_a" not in values:
                        values["current_a"] = values["voltage_v"] / values["resistance_ohm"]
                    else:
                        if values["current_a"] == 0:
                            return self._blocked("Ohm's-law current cannot be zero when solving resistance.")
                        values["resistance_ohm"] = values["voltage_v"] / values["current_a"]
                        if values["resistance_ohm"] <= 0:
                            return self._blocked("Derived resistance must be positive.")
                    if (not all(math.isfinite(value) for value in values.values())
                            or not all(close(key, value) for key, value in values.items())):
                        return self._blocked("Ohm's-law output does not match independent recomputation.")
                    checks.append("ohms_law_recomputed")
                    domain_checked = True
                elif capability == "great_circle_distance":
                    lat1, lon1, lat2, lon2 = (math.radians(float(input_payload[k])) for k in
                        ("lat1", "lon1", "lat2", "lon2"))
                    sin_lat1, sin_lat2 = math.sin(lat1), math.sin(lat2)
                    cos_lat1, cos_lat2 = math.cos(lat1), math.cos(lat2)
                    sin_dlon, cos_dlon = math.sin(lon2 - lon1), math.cos(lon2 - lon1)
                    cross_x = -sin_lat1 * cos_lat2 * sin_dlon
                    cross_y = sin_lat1 * cos_lat2 * cos_dlon - cos_lat1 * sin_lat2
                    cross_z = cos_lat1 * cos_lat2 * sin_dlon
                    cross_norm = math.hypot(cross_x, cross_y, cross_z)
                    dot = sin_lat1 * sin_lat2 + cos_lat1 * cos_lat2 * cos_dlon
                    central = math.atan2(cross_norm, dot)
                    distance_m = 6371008.8 * central
                    if not close("great_circle_distance_m", distance_m):
                        return self._blocked("Geographic distance does not match independent recomputation.")
                    expected_bearing = None
                    if 1e-12 < central < math.pi - 1e-12:
                        expected_bearing = (math.degrees(math.atan2(
                            sin_dlon * cos_lat2,
                            cos_lat1 * sin_lat2 - sin_lat1 * cos_lat2 * cos_dlon,
                        )) + 360) % 360
                    actual_bearing = payload.get("initial_bearing_deg")
                    if expected_bearing is None:
                        if actual_bearing is not None:
                            return self._blocked("Geographic bearing must be undefined at coincident or antipodal points.")
                    elif not close("initial_bearing_deg", expected_bearing):
                        return self._blocked("Geographic bearing does not match independent recomputation.")
                    checks.append("great_circle_distance_and_bearing_recomputed")
                    domain_checked = True
                elif capability == "frequency_table":
                    from collections import Counter
                    values = input_payload.get("values")
                    if (not isinstance(values, (list, tuple)) or not values
                            or any(isinstance(value, bool) or not isinstance(value, (int, float))
                                   or not math.isfinite(float(value)) for value in values)):
                        return self._blocked("Frequency-table inputs are malformed.")
                    counts = Counter(float(value) for value in values)
                    table = payload.get("table")
                    if (type(payload.get("total")) is not int or payload.get("total") != len(values)
                            or not isinstance(table, list) or len(table) != len(counts)):
                        return self._blocked("Frequency table totals or row count do not match the supplied data.")
                    for row, value in zip(table, sorted(counts)):
                        if (not isinstance(row, dict)
                                or not close_frequency_value(row.get("value"), value)
                                or type(row.get("frequency")) is not int
                                or row.get("frequency") != counts[value]
                                or not close_frequency_value(row.get("relative_frequency"), counts[value] / len(values))):
                            return self._blocked("Frequency-table rows do not match independent counts.")
                    checks.append("frequency_table_recomputed")
                    domain_checked = True
                elif capability == "pearson_correlation":
                    from statistics import correlation
                    x_values, y_values = input_payload.get("x"), input_payload.get("y")
                    if (not isinstance(x_values, (list, tuple))
                            or not isinstance(y_values, (list, tuple))
                            or len(x_values) != len(y_values) or len(x_values) < 2
                            or any(isinstance(value, bool) or not isinstance(value, (int, float))
                                   or not math.isfinite(float(value))
                                   for value in (*x_values, *y_values))):
                        return self._blocked("Correlation inputs are malformed.")
                    expected_r = correlation(
                        [float(value) for value in x_values],
                        [float(value) for value in y_values],
                    )
                    if (type(payload.get("n")) is not int or payload.get("n") != len(x_values)
                            or not close("pearson_r", expected_r)):
                        return self._blocked("Pearson correlation does not match independent recomputation.")
                    checks.append("pearson_correlation_recomputed")
                    domain_checked = True
                elif capability == "base_conversion":
                    value = int(str(input_payload["value"]), int(input_payload["source_base"]))
                    target = int(input_payload["target_base"])
                    alphabet = "0123456789ABCDEF"
                    number, digits = value, "0"
                    if number:
                        out = []
                        while number:
                            number, remainder = divmod(number, target)
                            out.append(alphabet[remainder])
                        digits = "".join(reversed(out))
                    if payload.get("decimal") != value or payload.get("result") != digits:
                        return self._blocked("Number-base conversion does not match independent recomputation.")
                    checks.append("base_conversion_recomputed")
                    domain_checked = True
            except (KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError):
                return self._blocked("Independent verification could not safely evaluate the supplied inputs.")

        if domain_checked:
            pass
        elif capability == "safe_arithmetic":
            from src.engines.safe_math_executor import SafeMathExecutor
            expression, value = payload.get("expression"), payload.get("value")
            if not isinstance(expression, str) or isinstance(value, bool) or not isinstance(value, (int, float)):
                return self._blocked("Arithmetic output fields are malformed.")
            if not math.isfinite(float(value)):
                return self._blocked("Arithmetic result is not finite.")
            recomputed = SafeMathExecutor().evaluate(expression)
            if not recomputed.get("ok") or not math.isclose(float(recomputed["value"]), float(value), rel_tol=1e-12, abs_tol=1e-12):
                return self._blocked("Arithmetic result did not match independent recomputation.")
            checks.append("arithmetic_recomputed")
            domain_checked = True
        elif capability == "symbolic_math":
            solutions = payload.get("solutions")
            if payload.get("status") != "solved" or not isinstance(solutions, list) or not isinstance(payload.get("equation"), str):
                return self._blocked("Symbolic solver output is malformed.")
            for solution in solutions:
                if not isinstance(solution, dict) or not isinstance(solution.get("exact"), str) or not isinstance(solution.get("decimal"), str):
                    return self._blocked("Symbolic solution entry is malformed.")
                try:
                    if not math.isfinite(float(solution["decimal"])):
                        raise ValueError
                except (TypeError, ValueError, OverflowError):
                    return self._blocked("Symbolic solution decimal is invalid.")
            if not isinstance(payload.get("verification"), str) or not payload["verification"].strip():
                return self._blocked("Symbolic substitution-check record is missing.")
            checks.append("solver_substitution_check_record_present")
            domain_checked = True
        elif capability == "graph_engine":
            steps = payload.get("steps")
            if not isinstance(steps, list) or not steps or not all(_valid_step(item) for item in steps):
                return self._blocked("Graph lesson structure or plotted data is invalid.")
            checks.append("lesson_and_plot_structure_valid")
        else:
            if capability not in _SUBJECT_ENGINE_CAPABILITIES:
                return self._blocked("No validation contract exists for this capability.")
            if not _safe_structure(payload):
                return self._blocked("Subject-engine output contains an invalid or non-finite structure.")
            checks.append("bounded_output_structure_and_finite_numeric_values")
        if domain_checked:
            return {"ok": True, "status": "ready_with_checks", "release_decision": "ready_with_checks",
                    "display_allowed": True, "checks": checks, "independent_truth_verification": False,
                    "warning": "Checks validate bounded computation/output structure only; they do not prove general factual truth."}
        return {"ok": True, "status": "needs_review", "release_decision": "needs_review",
                "display_allowed": True, "checks": checks, "independent_truth_verification": False,
                "warning": "Output structure passed, but domain correctness has not been independently verified."}

    @staticmethod
    def _blocked(message: str) -> dict[str, Any]:
        return {"ok": False, "status": "blocked_invalid_output", "release_decision": "blocked_invalid_output",
                "display_allowed": False, "checks": [], "error": message,
                "independent_truth_verification": False}

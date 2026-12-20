"""Generate an evidence-backed verification matrix from all 25 subject manifests."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.engines.global_core import _CORE_ENGINE_FACTORIES

# Only tests with a separate known value, invariant, or property assertion count.
ORACLE_TESTS: dict[tuple[str, str], tuple[str, ...]] = {
    ("biology", "dna_sequence_analysis"): ("tests/test_biology_engine.py",),
    ("english", "word_pronunciation"): ("tests/test_language_pronunciation.py",),
    ("biology", "dna_translation"): ("tests/test_scientific_reference_oracles.py",),
    ("chemistry", "molecule_analysis"): ("tests/test_scientific_reference_oracles.py",),
    ("chemistry", "chemical_equilibrium"): ("tests/test_scientific_reference_oracles.py",),
    ("astronomy", "celestial_coordinate_transform"): ("tests/test_scientific_reference_oracles.py",),
    ("astronomy", "tle_satellite_observation"): ("tests/test_scientific_reference_oracles.py",),
    ("astronomy", "kepler_orbital_period"): ("tests/test_scientific_reference_oracles.py",),
    ("physics", "unit_conversion"): ("tests/test_scientific_reference_oracles.py",),
    ("mathematics", "linear_equation"): ("tests/test_symbolic_math_executor.py",),
    ("mathematics", "linear_algebra"): ("tests/test_math_statistics_independent_oracles.py",),
    ("mathematics", "numerical_ode"): ("tests/test_math_statistics_independent_oracles.py",),
    ("mathematics", "symbolic_calculus"): ("tests/test_math_statistics_independent_oracles.py",),
    ("statistics", "descriptive_statistics"): ("tests/test_math_statistics_independent_oracles.py",),
    ("statistics", "frequency_table"): ("tests/test_math_statistics_independent_oracles.py",),
    ("statistics", "pearson_correlation"): ("tests/test_math_statistics_independent_oracles.py",),
    ("statistics", "one_sample_t_test"): ("tests/test_math_statistics_independent_oracles.py",),
    ("statistics", "ordinary_least_squares"): ("tests/test_math_statistics_independent_oracles.py",),
    ("electronics", "ohms_law"): ("tests/test_electronics_engine_oracles.py",),
    ("electronics", "rc_low_pass_response"): ("tests/test_electronics_engine_oracles.py",),
    ("chemistry", "reaction_balance"): ("tests/test_chemistry_formula_validation.py",),
    ("economics", "market_equilibrium"): ("tests/test_economics_engine.py", "tests/test_subject_engine_capability_matrix.py"),
    ("economics", "price_elasticity"): ("tests/test_economics_engine.py",),
    ("geography", "great_circle_distance"): ("tests/test_geography_engine.py",),
    ("geography", "ellipsoidal_geodesic_distance"): ("tests/test_geography_engine.py",),
    ("geography", "ellipsoidal_polygon_area"): ("tests/test_geography_engine.py",),
    ("geography", "spherical_polygon_area"): ("tests/test_geography_engine.py",),
    ("physics", "projectile_motion"): ("tests/test_physics_input_contracts.py", "tests/test_subject_engine_capability_matrix.py"),
    ("physics", "linear_kinematics"): ("tests/test_physics_input_contracts.py",),
    ("physics", "work_and_energy"): ("tests/test_physics_input_contracts.py",),
    ("statistics", "probability_distribution"): ("tests/test_statistics_probability.py", "tests/test_probability_distribution_properties.py"),
    ("statistics", "hypothesis_test"): ("tests/test_statistics_probability.py",),
    ("accounting_finance", "financial_ratios"): ("tests/test_cross_discipline_capabilities.py",),
    ("accounting_finance", "straight_line_depreciation"): ("tests/test_cross_discipline_capabilities.py",),
    ("accounting_finance", "cash_conversion_cycle"): ("tests/test_cross_discipline_capabilities.py",),
    ("arts_design", "color_contrast"): ("tests/test_cross_discipline_capabilities.py",),
    ("arts_design", "hsl_color_harmony"): ("tests/test_cross_discipline_capabilities.py",),
    ("arts_design", "palette_contrast_audit"): ("tests/test_cross_discipline_capabilities.py",),
    ("business_management", "break_even_analysis"): ("tests/test_cross_discipline_capabilities.py",),
    ("business_management", "unit_economics"): ("tests/test_cross_discipline_capabilities.py",),
    ("business_management", "discounted_cash_flow"): ("tests/test_cross_discipline_capabilities.py",),
    ("business_management", "inventory_turnover"): ("tests/test_cross_discipline_capabilities.py",),
    ("engineering", "axial_member_analysis"): ("tests/test_cross_discipline_capabilities.py",),
    ("engineering", "simply_supported_beam_center_load"): ("tests/test_cross_discipline_capabilities.py",),
    ("engineering", "thermal_expansion"): ("tests/test_cross_discipline_capabilities.py",),
    ("health_sports_science", "session_training_load"): ("tests/test_cross_discipline_capabilities.py",),
    ("health_sports_science", "weekly_training_load_summary"): ("tests/test_cross_discipline_capabilities.py",),
    ("history", "chronology_audit"): ("tests/test_cross_discipline_capabilities.py",),
    ("history", "timeline_interval_analysis"): ("tests/test_cross_discipline_capabilities.py",),
    ("law", "legal_citation_completeness"): ("tests/test_cross_discipline_capabilities.py",),
    ("law", "irac_structure_check"): ("tests/test_cross_discipline_capabilities.py",),
    ("philosophy_ethics", "argument_structure"): ("tests/test_cross_discipline_capabilities.py",),
    ("philosophy_ethics", "propositional_truth_table"): ("tests/test_cross_discipline_capabilities.py",),
    ("philosophy_ethics", "propositional_argument_validity"): ("tests/test_cross_discipline_capabilities.py",),
    ("political_science", "dhondt_seat_allocation"): ("tests/test_cross_discipline_capabilities.py",),
    ("political_science", "largest_remainder_allocation"): ("tests/test_cross_discipline_capabilities.py",),
    ("political_science", "voter_turnout"): ("tests/test_cross_discipline_capabilities.py",),
    ("psychology", "likert_scale_score"): ("tests/test_cross_discipline_capabilities.py",),
    ("psychology", "cronbach_alpha"): ("tests/test_cross_discipline_capabilities.py",),
    ("psychology", "z_score_standardization"): ("tests/test_cross_discipline_capabilities.py",),
    ("sociology_anthropology", "categorical_crosstab"): ("tests/test_cross_discipline_capabilities.py",),
    ("sociology_anthropology", "shannon_diversity"): ("tests/test_cross_discipline_capabilities.py",),
    ("sociology_anthropology", "gini_coefficient"): ("tests/test_cross_discipline_capabilities.py",),
}
EXTERNAL_REFERENCE: dict[tuple[str, str], str] = {
    ("geography", "planar_polygon_topology"): "Shapely/GEOS topology reference cases and independently calculated geometry",
    ("bangla", "word_pronunciation"): "Independent Bangladesh Standard Bengali IPA comparison is still required; Epitran is a rule-based adapter, not accuracy proof. Compare against https://www.reed.edu/linguistics/khan/assets/Khan%202010%20Bengali%20Bangladeshi%20standard.pdf and https://ipa.bangla.gov.bd/.",
}
REFERENCE_SOURCES: dict[tuple[str, str], str] = {
    ("biology", "dna_translation"): "NCBI Genetic Codes: https://www.ncbi.nlm.nih.gov/datasets/docs/v2/data-processing/taxonomy-processing/genetic-codes/",
    ("chemistry", "molecule_analysis"): "NIST Chemistry WebBook ethanol + PubChem CID 702 + RDKit docs: https://webbook.nist.gov/cgi/cbook.cgi?ID=64175",
    ("chemistry", "chemical_equilibrium"): "Cantera TP equilibrium tutorial and mechanism caveat: https://www.cantera.org/stable/userguide/python-tutorial.html",
    ("astronomy", "celestial_coordinate_transform"): "Astropy ICRS/Galactic published coordinate example: https://docs.astropy.org/en/stable/coordinates/",
    ("astronomy", "tle_satellite_observation"): "Skyfield archived ISS TLE and documented topocentric output: https://github.com/skyfielders/python-skyfield/blob/master/documentation/earth-satellites.rst",
    ("astronomy", "kepler_orbital_period"): "Newtonian SI Kepler equation and T proportional to a^(3/2) invariant",
    ("physics", "unit_conversion"): "Independent SI identity: 1 km = 1000 m; 1 h = 3600 s",
    ("english", "word_pronunciation"): "CMU Pronouncing Dictionary published reference: https://www.speech.cs.cmu.edu/cgi-bin/cmudict",
    ("bangla", "word_pronunciation"): "Bangladesh Standard Bengali IPA: https://www.reed.edu/linguistics/khan/assets/Khan%202010%20Bengali%20Bangladeshi%20standard.pdf; official IPA chart: https://ipa.bangla.gov.bd/",
}
SOURCE_ONLY_CAPABILITIES = {"domain_query", "knowledge_search"}

def collect_matrix() -> list[dict[str, Any]]:
    if len(_CORE_ENGINE_FACTORIES) != 25:
        raise AssertionError(f"Expected 25 subject engines, found {len(_CORE_ENGINE_FACTORIES)}")
    matrix, seen = [], set()
    for subject, factory in sorted(_CORE_ENGINE_FACTORIES.items()):
        for row in factory().capability_manifest():
            capability = row["capability_id"]
            key = (subject, capability)
            if key in seen:
                raise AssertionError(f"Duplicate capability manifest row: {key}")
            seen.add(key)
            if capability in SOURCE_ONLY_CAPABILITIES:
                status, evidence = "source_provenance_only", ["reviewed-source lifecycle tests"]
                external = "Qualified source review is required; retrieval provenance alone does not prove truth."
            elif key in ORACLE_TESTS:
                evidence = list(ORACLE_TESTS[key])
                missing_tests = [name for name in evidence if not (ROOT / name).is_file()]
                if missing_tests:
                    raise AssertionError(f"Missing oracle evidence files for {key}: {missing_tests}")
                status, external = "independent_oracle_present", REFERENCE_SOURCES.get(key, "")
            elif key in EXTERNAL_REFERENCE:
                status, evidence, external = "external_reference_required", [], EXTERNAL_REFERENCE[key]
            else:
                status, evidence = "needs_independent_oracle", []
                external = "Choose an independent identity, published reference value, authoritative dataset, or domain standard."
            matrix.append({
                "subject": subject, "capability_id": capability, "version": row["version"],
                "required_fields": row["required_fields"], "state": row["state"],
                "verification_status": status, "test_evidence": evidence,
                "external_reference": external,
            })
    stale = (set(ORACLE_TESTS) | set(EXTERNAL_REFERENCE)) - seen
    if stale:
        raise AssertionError(f"Verification mapping references undeclared capabilities: {sorted(stale)}")
    return matrix

def render_markdown(matrix: list[dict[str, Any]]) -> str:
    labels = {
        "independent_oracle_present": "Independent oracle test present",
        "external_reference_required": "External reference required",
        "needs_independent_oracle": "Needs independent oracle",
        "source_provenance_only": "Source provenance only (not factual oracle)",
    }
    counts = {key: sum(row["verification_status"] == key for row in matrix) for key in labels}
    lines = [
        "# Subject capability verification matrix", "",
        "Generated from the live capability_manifest() of all 25 subject engines. Successful execution, schema validation, and input rejection alone do not count as an accuracy oracle.", "",
        "## Coverage summary", "", "| Status | Capabilities |", "|---|---:|",
    ]
    for key, label in labels.items():
        lines.append(f"| {label} | {counts[key]} |")
    lines.extend(["", f"**Total manifest capabilities: {len(matrix)}**", "",
        "## Capability-level coverage", "",
        "| Subject | Capability | Version | Verification | Existing test evidence / reference requirement |",
        "|---|---|---:|---|---|"])
    for row in matrix:
        evidence = "; ".join(row["test_evidence"] + ([row["external_reference"]] if row["external_reference"] else [])) or row["external_reference"]
        lines.append(f"| {row['subject']} | {row['capability_id']} | {row['version']} | {labels[row['verification_status']]} | {evidence} |")
    lines.extend(["", "## Interpretation and limits", "",
        "- Independent-oracle status means an existing test asserts a separate known value, invariant, or property. It does not certify every input range or model assumption.",
        "- External-reference status means internal self-consistency is insufficient; validate against the named authority, dataset, or specialist reference.",
        "- Needs-independent-oracle is conservative. Smoke tests and schema checks do not prove domain accuracy.",
        "- Source-provenance-only means reviewed-source retrieval exists; attribution, hashes, and retrieval overlap are not proof that source claims are true.",
        "- Optional scientific dependencies remain lazy. An unavailable package is a capability availability condition, never permission to invent results.",
        "", "Regenerate: python scripts/report_subject_capability_coverage.py --output docs/subject-capability-verification-matrix.md", ""])
    return "\n".join(lines)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    report = render_markdown(collect_matrix())
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report)

if __name__ == "__main__":
    main()

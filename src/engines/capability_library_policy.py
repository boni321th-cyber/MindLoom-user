"""Capability-level scientific package selection.

The map records only adapters that are actually imported by a registered
capability implementation. It is not a package wishlist or an install list.
Packages are discovered lazily; this module never imports or installs them.
"""
from __future__ import annotations

from importlib.util import find_spec
from typing import Any


# (distribution, import module, required, purpose, worker)
# "required=False" means the adapter has a documented standard-library fallback
# or is only an explicitly requested enhancement.
_CAPABILITY_LIBRARIES: dict[tuple[str, str], tuple[str, str, bool, str, str]] = {
    ("mathematics", "linear_algebra"): (
        "sympy", "sympy", True, "exact matrix arithmetic and symbolic eigenvalues", "science_worker"),
    ("mathematics", "symbolic_calculus"): (
        "sympy", "sympy", True, "symbolic differentiation, integration, limits and series", "science_worker"),
    ("mathematics", "numerical_ode"): (
        "scipy", "scipy", True, "numerical initial-value ODE integration", "science_worker"),
    ("chemistry", "molecule_analysis"): (
        "rdkit", "rdkit", True, "molecular graph parsing, canonical SMILES and descriptors", "chemistry_worker"),
    ("chemistry", "reaction_balance"): (
        "chempy", "chempy", True, "stoichiometric reaction balancing", "chemistry_worker"),
    ("chemistry", "chemical_equilibrium"): (
        "cantera", "cantera", True, "thermochemical gas equilibrium", "chemistry_worker"),
    ("biology", "dna_translation"): (
        "biopython", "Bio", True, "NCBI genetic-code translation", "biology_worker"),
    ("biology", "dna_sequence_analysis"): (
        "biopython", "Bio", False, "sequence operations; bounded standard-library fallback exists", "biology_worker"),
    ("physics", "unit_conversion"): (
        "pint", "pint", True, "unit conversion with dimensionality checks", "science_worker"),
    ("statistics", "one_sample_t_test"): (
        "scipy", "scipy", True, "Student-t distribution probabilities and confidence intervals", "statistics_worker"),
    ("statistics", "hypothesis_test"): (
        "scipy", "scipy", True, "reference distributions and statistical tests", "statistics_worker"),
    ("statistics", "probability_distribution"): (
        "scipy", "scipy", True, "probability distribution functions and quantiles", "statistics_worker"),
    ("statistics", "ordinary_least_squares"): (
        "statsmodels", "statsmodels", True, "OLS fit, inference and regression diagnostics", "statistics_worker"),
    ("astronomy", "celestial_coordinate_transform"): (
        "astropy", "astropy", True, "coordinate-frame transformations", "astronomy_worker"),
    ("astronomy", "tle_satellite_observation"): (
        "skyfield", "skyfield", True, "TLE propagation and topocentric satellite observation", "astronomy_worker"),
    ("geography", "planar_polygon_topology"): (
        "shapely", "shapely", True, "polygon validity and planar topology", "geospatial_worker"),
    ("music", "music_chord_analysis"): (
        "music21", "music21", True, "pitch spelling, pitch classes and chord analysis", "music_worker"),
    ("computer_science", "sql_static_analysis"): (
        "sqlglot", "sqlglot", True, "SQL dialect parsing and structural AST inspection", "analysis_worker"),
    ("english", "text_profile"): (
        "spacy", "spacy", False, "optional named-entity and token analysis when a supported model is installed", "language_worker"),
}


def capability_library_selection(subject: str, capability: str) -> dict[str, Any]:
    """Describe the one adapter selected by an explicit capability, without importing it."""
    if not isinstance(subject, str) or not isinstance(capability, str):
        return {"status": "invalid_selection", "selected": False}
    key = (subject.strip().lower(), capability.strip().lower())
    spec = _CAPABILITY_LIBRARIES.get(key)
    if spec is None:
        return {
            "status": "no_external_library_required_or_mapped",
            "selected": False,
            "subject": key[0],
            "capability": key[1],
            "note": "No external package is declared for this capability; standard-library or internal implementation may be intentional.",
        }
    distribution, module, required, purpose, worker = spec
    try:
        available = find_spec(module) is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        available = False
    if available:
        status = "selected"
    elif required:
        status = "required_dependency_unavailable"
    else:
        status = "optional_adapter_unavailable_fallback_allowed"
    return {
        "status": status,
        "selected": available,
        "subject": key[0],
        "capability": key[1],
        "package": distribution,
        "import_module": module,
        "required": required,
        "purpose": purpose,
        "execution_location": worker,
        "fallback_allowed": not required,
    }


def capability_library_manifest() -> list[dict[str, str]]:
    """Expose the reviewed adapter map for audits and documentation."""
    return [
        {"subject": subject, "capability": capability, "package": spec[0],
         "import_module": spec[1], "required": str(spec[2]).lower(),
         "purpose": spec[3], "execution_location": spec[4]}
        for (subject, capability), spec in sorted(_CAPABILITY_LIBRARIES.items())
    ]

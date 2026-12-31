"""Unified Mathematics subject engine with bounded, verified symbolic solving."""
from __future__ import annotations

from typing import Any

from src.engines.demand_driven_subject_engine import CapabilitySpec
from src.engines.source_grounded_subject_engine import SourceGroundedSubjectEngine


def _solve(p: dict[str, Any]) -> dict[str, Any]:
    equation = p.get("equation")
    if not isinstance(equation, str):
        return {"ok": False, "status": "invalid_input",
                "error": "equation_must_be_text"}
    # Keep SymPy optional: importing the manifest must not require the solver stack.
    from src.engines.symbolic_math_executor import SymbolicMathExecutor

    result = SymbolicMathExecutor().solve(equation)
    if not result.get("ok"):
        return result
    return {
        "ok": True,
        "equation": result["equation"],
        "degree": result["degree"],
        "standard_form": result["standard_form"],
        "solutions": [item["exact"] for item in result["solutions"]],
        "verified_solutions": result["solutions"],
        "verification": result["verification"],
        "method": result["engine"],
        "solver_status": result["status"],
        "scope": "Real roots of single-variable polynomial equations up to degree four.",
    }


def _linear_algebra(p: dict[str, Any]) -> dict[str, Any]:
    """Bounded exact matrix operations; SymPy remains an optional lazy dependency."""
    import math

    matrix_values = p.get("matrix")
    if not isinstance(matrix_values, list) or not 1 <= len(matrix_values) <= 8:
        return {"ok": False, "status": "invalid_input", "error": "matrix_must_have_1_to_8_rows"}
    if any(not isinstance(row, list) for row in matrix_values):
        return {"ok": False, "status": "invalid_input", "error": "matrix_rows_must_be_lists"}
    columns = len(matrix_values[0]) if matrix_values else 0
    if not 1 <= columns <= 8 or any(len(row) != columns for row in matrix_values):
        return {"ok": False, "status": "invalid_input", "error": "matrix_must_be_rectangular_with_1_to_8_columns"}

    def bounded_number(value: Any) -> bool:
        return type(value) in (int, float) and math.isfinite(float(value)) and abs(float(value)) <= 1e6

    if any(not bounded_number(value) for row in matrix_values for value in row):
        return {"ok": False, "status": "invalid_input", "error": "matrix_entries_must_be_finite_bounded_numbers"}
    try:
        import sympy as sp
    except ImportError:
        return {"ok": False, "status": "dependency_missing", "dependency": "sympy"}

    matrix = sp.Matrix([[sp.Rational(str(value)) for value in row] for row in matrix_values])
    rows, cols = matrix.shape
    result: dict[str, Any] = {
        "ok": True,
        "status": "computed",
        "shape": [rows, cols],
        "rank": int(matrix.rank()),
        "determinant": None,
        "inverse": None,
        "inverse_status": "not_applicable",
        "solution": None,
        "solution_status": "not_requested",
        "eigenvalues": None,
        "eigenvalues_status": "not_requested",
        "verification": {},
        "method": "SymPy exact matrix arithmetic",
        "scope": "Bounded matrices up to 8x8; eigenvalues are limited to square matrices up to 5x5.",
    }

    if rows == cols:
        determinant = matrix.det()
        result["determinant"] = str(determinant)
        if determinant != 0:
            inverse = matrix.inv()
            result["inverse"] = [[str(value) for value in row] for row in inverse.tolist()]
            result["inverse_status"] = "available"
            result["verification"]["matrix_times_inverse_is_identity"] = matrix * inverse == sp.eye(rows)
        else:
            result["inverse_status"] = "singular"

    vector_values = p.get("vector")
    if vector_values is not None:
        if (not isinstance(vector_values, list) or len(vector_values) != rows
                or any(not bounded_number(value) for value in vector_values)):
            return {"ok": False, "status": "invalid_input", "error": "vector_must_match_matrix_rows"}
        vector = sp.Matrix([sp.Rational(str(value)) for value in vector_values])
        try:
            solution, parameters = matrix.gauss_jordan_solve(vector)
            if len(parameters) == 0:
                result["solution"] = [str(value) for value in solution]
                result["solution_status"] = "unique"
                residual = matrix * solution - vector
                result["verification"]["matrix_times_solution_equals_vector"] = all(
                    value == 0 for value in residual
                )
            else:
                result["solution_status"] = "non_unique"
        except ValueError:
            result["solution_status"] = "no_solution"

    if p.get("include_eigenvalues") is True:
        if rows != cols:
            result["eigenvalues_status"] = "not_applicable"
        elif rows > 5:
            result["eigenvalues_status"] = "dimension_limit_exceeded"
        else:
            values = matrix.eigenvals()
            result["eigenvalues"] = [
                {"value": str(value), "multiplicity": int(multiplicity)}
                for value, multiplicity in sorted(values.items(), key=lambda item: str(item[0]))
            ]
            result["eigenvalues_status"] = "computed"
    return result


def _symbolic_calculus(p: dict[str, Any]) -> dict[str, Any]:
    from src.engines.symbolic_calculus_executor import SymbolicCalculusExecutor

    return SymbolicCalculusExecutor().compute(
        expression=p.get("expression"),
        operation=p.get("operation", "differentiate"),
        order=p.get("order", 1),
        lower_limit=p.get("lower_limit"),
        upper_limit=p.get("upper_limit"),
    )


def _numerical_ode(p: dict[str, Any]) -> dict[str, Any]:
    from src.engines.numerical_ode_executor import NumericalODEExecutor

    return NumericalODEExecutor().solve(
        rhs=p.get("rhs"),
        x0=p.get("x0"),
        y0=p.get("y0"),
        x_end=p.get("x_end"),
        samples=p.get("samples", 21),
        rtol=p.get("rtol", 1e-7),
        atol=p.get("atol", 1e-9),
        max_step=p.get("max_step"),
    )


class MathematicsEngine(SourceGroundedSubjectEngine):
    """One Mathematics engine; no fixed curriculum or topic-specific engines."""

    def __init__(self) -> None:
        super().__init__("mathematics", "Mathematics", version="1.2.0")
        self.declare_capability(CapabilitySpec(
            "linear_equation", "Solve and substitute-check a polynomial equation up to degree four",
            lambda: _solve, ("equation",), version="1.1.0"))
        self.declare_capability(CapabilitySpec(
            "linear_algebra", "Compute bounded exact matrix rank, determinant, inverse and linear-system solutions",
            lambda: _linear_algebra, ("matrix",), version="1.0.0",
            optional_fields=("vector", "include_eigenvalues")))
        self.declare_capability(CapabilitySpec(
            "symbolic_calculus", "Differentiate or integrate bounded one-variable expressions with a restricted parser",
            lambda: _symbolic_calculus, ("expression",), version="1.0.0",
            optional_fields=("operation", "order", "lower_limit", "upper_limit")))
        self.declare_capability(CapabilitySpec(
            "numerical_ode", "Numerically solve a bounded scalar first-order initial-value ODE",
            lambda: _numerical_ode, ("rhs", "x0", "y0", "x_end"), version="1.0.0",
            optional_fields=("samples", "rtol", "atol", "max_step")))


def create_engine() -> MathematicsEngine:
    return MathematicsEngine()

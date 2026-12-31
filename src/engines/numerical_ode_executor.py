"""Bounded scalar first-order ODE solver using optional SciPy.

The right-hand side is interpreted from a restricted AST. No eval, exec,
SymPy string parser, imports, attributes, or arbitrary function calls are used.
"""
from __future__ import annotations

import ast
import math
import re
from typing import Any


_MAX_EXPRESSION_LENGTH = 120
_MAX_AST_NODES = 48
_MAX_AST_DEPTH = 10
_MAX_EVALUATIONS = 20_000
_MAX_ABS_VALUE = 1e6
_ALLOWED_FUNCTIONS = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "exp": math.exp, "log": math.log, "sqrt": math.sqrt, "abs": abs,
}
_ALLOWED_BINARY = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)
_ALLOWED_UNARY = (ast.UAdd, ast.USub)


def _depth(node: ast.AST) -> int:
    return 1 + max((_depth(child) for child in ast.iter_child_nodes(node)), default=0)


def _validate(node: ast.AST) -> None:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        if not math.isfinite(float(node.value)) or abs(float(node.value)) > _MAX_ABS_VALUE:
            raise ValueError("numeric_constant_out_of_bounds")
        return
    if isinstance(node, ast.Name):
        if node.id not in {"x", "y", "pi", "e"}:
            raise ValueError("unsupported_symbol")
        return
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
        _validate(node.operand)
        return
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINARY:
        if isinstance(node.op, ast.Pow):
            exponent = node.right
            if (not isinstance(exponent, ast.Constant)
                    or type(exponent.value) not in (int, float)
                    or abs(float(exponent.value)) > 8):
                raise ValueError("power_must_use_bounded_numeric_exponent")
        _validate(node.left)
        _validate(node.right)
        return
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        if node.func.id not in _ALLOWED_FUNCTIONS or len(node.args) != 1 or node.keywords:
            raise ValueError("unsupported_function_call")
        _validate(node.args[0])
        return
    raise ValueError("unsupported_expression_node")


def _evaluate(node: ast.AST, x: float, y: float) -> float:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        value = float(node.value)
    elif isinstance(node, ast.Name):
        if node.id == "x":
            value = x
        elif node.id == "y":
            value = y
        elif node.id == "pi":
            value = math.pi
        elif node.id == "e":
            value = math.e
        else:
            raise ValueError("unsupported_symbol")
    elif isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
        operand = _evaluate(node.operand, x, y)
        value = operand if isinstance(node.op, ast.UAdd) else -operand
    elif isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINARY:
        left = _evaluate(node.left, x, y)
        right = _evaluate(node.right, x, y)
        if isinstance(node.op, ast.Pow) and abs(right) > 8:
            raise ValueError("exponent_out_of_bounds")
        operation = {
            ast.Add: lambda a, b: a + b,
            ast.Sub: lambda a, b: a - b,
            ast.Mult: lambda a, b: a * b,
            ast.Div: lambda a, b: a / b,
            ast.Pow: lambda a, b: a ** b,
        }[type(node.op)]
        value = operation(left, right)
    elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        function = _ALLOWED_FUNCTIONS.get(node.func.id)
        if function is None or len(node.args) != 1 or node.keywords:
            raise ValueError("unsupported_function_call")
        value = function(_evaluate(node.args[0], x, y))
    else:
        raise ValueError("unsupported_expression_node")
    value = float(value)
    if not math.isfinite(value) or abs(value) > 1e100:
        raise ValueError("non_finite_or_unbounded_rhs")
    return value


class NumericalODEExecutor:
    """Solve dy/dx=f(x,y) with bounded adaptive RK45 integration."""

    def solve(
        self,
        rhs: str,
        x0: float,
        y0: float,
        x_end: float,
        samples: int = 21,
        rtol: float = 1e-7,
        atol: float = 1e-9,
        max_step: float | None = None,
    ) -> dict[str, Any]:
        if not isinstance(rhs, str) or not rhs.strip() or len(rhs.strip()) > _MAX_EXPRESSION_LENGTH:
            return {"ok": False, "status": "invalid_input", "error": "rhs_must_be_short_expression"}
        try:
            x0, y0, x_end = float(x0), float(y0), float(x_end)
            rtol, atol = float(rtol), float(atol)
            samples = int(samples)
            interval = x_end - x0
            if (not all(math.isfinite(value) for value in (x0, y0, x_end, rtol, atol))
                    or max(abs(x0), abs(y0), abs(x_end)) > _MAX_ABS_VALUE
                    or interval <= 0 or interval > 1e4
                    or not 2 <= samples <= 101
                    or not 1e-10 <= rtol <= 1e-3
                    or not 1e-12 <= atol <= 1e-3):
                raise ValueError("ode_parameters_out_of_bounds")
            step = interval / 10 if max_step is None else float(max_step)
            if not math.isfinite(step) or not 0 < step <= interval:
                raise ValueError("max_step_out_of_bounds")
            normalized_rhs = rhs.strip().replace("−", "-").replace("×", "*").replace("÷", "/").replace("^", "**")
            normalized_rhs = re.sub(
                r"(?<=\\d)(?=[xy])|(?<=[xy])(?=\\d)|(?<=\\))(?=[xy])|(?<=[xy])(?=\\()",
                "*", normalized_rhs,
            )
            tree = ast.parse(normalized_rhs, mode="eval")
            if len(list(ast.walk(tree))) > _MAX_AST_NODES or _depth(tree) > _MAX_AST_DEPTH:
                raise ValueError("rhs_complexity_limit_exceeded")
            _validate(tree.body)
        except (TypeError, ValueError, OverflowError, SyntaxError, RecursionError) as exc:
            return {"ok": False, "status": "invalid_input", "error": str(exc)[:160]}

        try:
            import numpy as np
            from scipy.integrate import solve_ivp
        except ImportError:
            return {"ok": False, "status": "dependency_missing", "dependency": "scipy"}

        evaluations = 0

        def derivative(x_value, state):
            nonlocal evaluations
            evaluations += 1
            if evaluations > _MAX_EVALUATIONS:
                raise RuntimeError("ode_evaluation_limit_exceeded")
            return [_evaluate(tree.body, float(x_value), float(state[0]))]

        try:
            evaluation_points = np.linspace(x0, x_end, samples)
            solution = solve_ivp(
                derivative, (x0, x_end), [y0], method="RK45",
                t_eval=evaluation_points, rtol=rtol, atol=atol, max_step=step,
            )
            if not solution.success or solution.y.shape[1] != samples:
                return {
                    "ok": False, "status": "solver_failed",
                    "error": str(solution.message)[:180], "function_evaluations": evaluations,
                }
            points = [
                {"x": float(x_value), "y": float(y_value)}
                for x_value, y_value in zip(solution.t, solution.y[0])
            ]
            if not all(math.isfinite(point["y"]) for point in points):
                return {"ok": False, "status": "non_finite_solution", "function_evaluations": evaluations}
            return {
                "ok": True, "status": "solved", "equation": f"dy/dx = {rhs.strip()}",
                "initial_condition": {"x0": x0, "y0": y0},
                "interval": {"start": x0, "end": x_end},
                "points": points, "final_value": points[-1]["y"],
                "method": "SciPy solve_ivp RK45",
                "tolerances": {"rtol": rtol, "atol": atol, "max_step": step},
                "function_evaluations": evaluations,
                "scope": "Bounded scalar first-order initial-value problem; not a general symbolic ODE solver.",
            }
        except (ValueError, TypeError, OverflowError, ZeroDivisionError, RuntimeError) as exc:
            return {"ok": False, "status": "solver_error", "error": str(exc)[:180],
                    "function_evaluations": evaluations}

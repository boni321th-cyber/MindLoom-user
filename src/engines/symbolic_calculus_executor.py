"""Bounded symbolic calculus with a restricted Python-AST expression parser.

No eval/exec or SymPy string parser is used. SymPy is imported lazily because
symbolic calculus is an optional scientific capability.
"""
from __future__ import annotations

import ast
import math
import re


_MAX_LENGTH = 180
_MAX_NODES = 64
_MAX_DEPTH = 12
_MAX_ABS_NUMBER = 10**9
_MAX_RESULT_OPS = 256
_BINOPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)
_FUNCTION_NAMES = {"sin", "cos", "tan", "exp", "log", "sqrt", "abs"}


def _normalise(source: str) -> str:
    value = str(source or "").strip()
    value = value.replace("−", "-").replace("×", "*").replace("÷", "/")
    value = value.replace("²", "**2").replace("³", "**3").replace("^", "**")
    value = re.sub(r"(?<=\d)(?=x)|(?<=x)(?=\d)|(?<=\))(?=x)|(?<=x)(?=\()", "*", value)
    return value


def _depth(node: ast.AST) -> int:
    children = list(ast.iter_child_nodes(node))
    return 1 + max((_depth(child) for child in children), default=0)


def _build(node: ast.AST, sp, symbol):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        if not math.isfinite(float(node.value)) or abs(float(node.value)) > _MAX_ABS_NUMBER:
            raise ValueError("numeric_constant_out_of_bounds")
        return sp.Rational(str(node.value))
    if isinstance(node, ast.Name):
        if node.id == "x":
            return symbol
        if node.id == "pi":
            return sp.pi
        if node.id == "e":
            return sp.E
        raise ValueError("unsupported_symbol")
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _build(node.operand, sp, symbol)
        return value if isinstance(node.op, ast.UAdd) else -value
    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        left = _build(node.left, sp, symbol)
        right = _build(node.right, sp, symbol)
        if isinstance(node.op, ast.Pow):
            if right.is_number is not True or abs(float(right)) > 8:
                raise ValueError("exponent_out_of_bounds")
        operation = {
            ast.Add: lambda a, b: a + b,
            ast.Sub: lambda a, b: a - b,
            ast.Mult: lambda a, b: a * b,
            ast.Div: lambda a, b: a / b,
            ast.Pow: lambda a, b: a ** b,
        }[type(node.op)]
        return operation(left, right)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        if node.func.id not in _FUNCTION_NAMES or len(node.args) != 1 or node.keywords:
            raise ValueError("unsupported_function_call")
        functions = {
            "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
            "exp": sp.exp, "log": sp.log, "sqrt": sp.sqrt, "abs": sp.Abs,
        }
        return functions[node.func.id](_build(node.args[0], sp, symbol))
    raise ValueError("unsupported_expression_node")


class SymbolicCalculusExecutor:
    """Differentiate or integrate one-variable expressions within explicit bounds."""

    def compute(
        self,
        expression: str,
        operation: str = "differentiate",
        order: int = 1,
        lower_limit: float | None = None,
        upper_limit: float | None = None,
    ) -> dict:
        if not isinstance(expression, str):
            return {"ok": False, "status": "invalid_input", "error": "expression_must_be_text"}
        source = expression.strip()
        if not source or len(source) > _MAX_LENGTH:
            return {"ok": False, "status": "invalid_input", "error": "expression_length_out_of_bounds"}
        if operation not in {"differentiate", "integrate"}:
            return {"ok": False, "status": "unsupported_operation", "error": "operation_must_be_differentiate_or_integrate"}
        if operation == "differentiate" and (type(order) is not int or not 1 <= order <= 4):
            return {"ok": False, "status": "invalid_input", "error": "derivative_order_must_be_1_to_4"}
        if (lower_limit is None) != (upper_limit is None):
            return {"ok": False, "status": "invalid_input", "error": "both_integral_limits_are_required"}
        if operation == "differentiate" and lower_limit is not None:
            return {"ok": False, "status": "invalid_input", "error": "limits_are_only_valid_for_integrals"}
        try:
            import sympy as sp
        except ImportError:
            return {"ok": False, "status": "dependency_missing", "dependency": "sympy"}

        try:
            normalized = _normalise(source)
            tree = ast.parse(normalized, mode="eval")
            if len(list(ast.walk(tree))) > _MAX_NODES or _depth(tree) > _MAX_DEPTH:
                raise ValueError("expression_complexity_limit_exceeded")
            symbol = sp.Symbol("x", real=True)
            parsed = _build(tree.body, sp, symbol)
            if sp.count_ops(parsed) > _MAX_RESULT_OPS:
                raise ValueError("expression_operation_limit_exceeded")

            if operation == "differentiate":
                result = sp.simplify(sp.diff(parsed, symbol, order))
                verification = None
                verification_method = "symbolic_derivative_not_independently_verified_at_runtime"
                constant_required = False
                numeric_value = None
            elif lower_limit is not None:
                lower, upper = float(lower_limit), float(upper_limit)
                if not math.isfinite(lower) or not math.isfinite(upper) or abs(lower) > 1e6 or abs(upper) > 1e6 or lower >= upper:
                    raise ValueError("integral_limits_must_be_finite_and_increasing")
                result = sp.simplify(sp.integrate(parsed, (symbol, lower, upper)))
                if result.has(sp.Integral):
                    return {"ok": False, "status": "unsupported_integral", "error": "integral_not_evaluated"}
                if result.is_real is False:
                    return {"ok": False, "status": "non_real_result", "error": "integral_result_is_not_real"}
                verification = None
                verification_method = "exact_definite_integral_without_independent_runtime_oracle"
                constant_required = False
                numeric_value = float(result.evalf())
            else:
                result = sp.simplify(sp.integrate(parsed, symbol))
                if result.has(sp.Integral):
                    return {"ok": False, "status": "unsupported_integral", "error": "antiderivative_not_evaluated"}
                verification = sp.simplify(sp.diff(result, symbol) - parsed) == 0
                verification_method = "differentiate_antiderivative_and_check_zero_residual"
                constant_required = True
                numeric_value = None

            if sp.count_ops(result) > _MAX_RESULT_OPS:
                raise ValueError("result_complexity_limit_exceeded")
            return {
                "ok": True,
                "status": "computed",
                "operation": operation,
                "variable": "x",
                "input_expression": source,
                "result_expression": str(result),
                "latex": sp.latex(result),
                "numeric_value": numeric_value,
                "integration_constant_required": constant_required,
                "verification_passed": verification,
                "verification_method": verification_method,
                "method": "SymPy with restricted AST parser",
            }
        except (SyntaxError, TypeError, ValueError, ZeroDivisionError, OverflowError, RecursionError, sp.SympifyError) as exc:
            return {"ok": False, "status": "parse_or_compute_error", "error": str(exc)[:180]}

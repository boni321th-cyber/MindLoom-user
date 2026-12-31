import math
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from src import ai_engine
from src.ai_engine import AIEngine


class LessonGraphNormalizationSafetyTests(unittest.TestCase):
    @staticmethod
    def _lesson(draws):
        steps = []
        for index, draw in enumerate(draws):
            content = draw.get("content", "y equals x squared")
            steps.append({
                "say": "Inspect this teaching step.",
                "draw": dict(draw),
                "sequence": [{
                    "write": content,
                    "pronounce": "the written board content",
                    "explain": "This explains the written board content.",
                }],
            })
        return {"title": "Graph normalization safety", "steps": steps}

    def _normalize_graphs(self, xmin=-5, xmax=5):
        lesson = self._lesson([
            {"type": "graph", "expression": "x**2", "xmin": xmin,
             "xmax": xmax, "content": "y equals x squared"}
            for _ in range(3)
        ])
        with patch.object(ai_engine, "_clean_expr", return_value="x**2"):
            return AIEngine._normalize(lesson, allow_graph_draw=True)

    def _assert_graphs_downgraded(self, result):
        self.assertIsNotNone(result)
        self.assertEqual(len(result["steps"]), 3)
        self.assertTrue(all(step["draw"]["type"] == "text" for step in result["steps"]))
        self.assertTrue(all("expression" not in step["draw"] for step in result["steps"]))

    def test_missing_cleaner_denies_graph(self):
        lesson = self._lesson([
            {"type": "graph", "expression": "x**2", "content": "y equals x squared"}
            for _ in range(3)
        ])
        with patch.object(ai_engine, "_clean_expr", None):
            self._assert_graphs_downgraded(
                AIEngine._normalize(lesson, allow_graph_draw=True)
            )

    def test_non_callable_cleaner_denies_graph(self):
        lesson = self._lesson([
            {"type": "graph", "expression": "x**2", "content": "y equals x squared"}
            for _ in range(3)
        ])
        with patch.object(ai_engine, "_clean_expr", object()):
            self._assert_graphs_downgraded(
                AIEngine._normalize(lesson, allow_graph_draw=True)
            )

    def test_none_cleaner_result_denies_graph(self):
        lesson = self._lesson([
            {"type": "graph", "expression": "x**2", "content": "y equals x squared"}
            for _ in range(3)
        ])
        with patch.object(ai_engine, "_clean_expr", return_value=None):
            self._assert_graphs_downgraded(
                AIEngine._normalize(lesson, allow_graph_draw=True)
            )

    def test_cleaner_exception_denies_graph(self):
        lesson = self._lesson([
            {"type": "graph", "expression": "x**2", "content": "y equals x squared"}
            for _ in range(3)
        ])

        def raising_cleaner(_expression):
            raise ValueError("invalid graph expression")

        with patch.object(ai_engine, "_clean_expr", side_effect=raising_cleaner):
            self._assert_graphs_downgraded(
                AIEngine._normalize(lesson, allow_graph_draw=True)
            )

    def test_graph_is_denied_when_authorization_is_omitted(self):
        lesson = self._lesson([
            {"type": "graph", "expression": "x**2", "content": "y equals x squared"}
            for _ in range(3)
        ])
        with patch.object(ai_engine, "_clean_expr", return_value="x**2"):
            self._assert_graphs_downgraded(AIEngine._normalize(lesson))

    def test_non_boolean_authorization_denies_graph(self):
        for authorization in (1, "true", None):
            with self.subTest(authorization=repr(authorization)):
                lesson = self._lesson([
                    {"type": "graph", "expression": "x**2",
                     "content": "y equals x squared"}
                    for _ in range(3)
                ])
                with patch.object(ai_engine, "_clean_expr", return_value="x**2"):
                    self._assert_graphs_downgraded(
                        AIEngine._normalize(lesson, allow_graph_draw=authorization)
                    )

    def test_explicit_false_authorization_denies_graph(self):
        lesson = self._lesson([
            {"type": "graph", "expression": "x**2", "content": "y equals x squared"}
            for _ in range(3)
        ])
        with patch.object(ai_engine, "_clean_expr", return_value="x**2"):
            self._assert_graphs_downgraded(
                AIEngine._normalize(lesson, allow_graph_draw=False)
            )

    def test_math_normalization_is_preserved(self):
        lesson = self._lesson([
            {"type": "math", "content": "a plus b"},
            {"type": "equation", "content": "x equals two"},
            {"type": "formula", "content": "area equals length times width"},
        ])
        result = AIEngine._normalize(lesson)
        self.assertIsNotNone(result)
        self.assertEqual([step["draw"]["type"] for step in result["steps"]],
                         ["math", "math", "math"])

    def test_text_normalization_is_preserved(self):
        lesson = self._lesson([
            {"type": "text", "content": "first board"},
            {"type": "text", "content": "second board"},
            {"type": "text", "content": "third board"},
        ])
        result = AIEngine._normalize(lesson)
        self.assertIsNotNone(result)
        self.assertEqual([step["draw"]["content"] for step in result["steps"]],
                         ["first board", "second board", "third board"])

    def test_mixed_graph_math_and_text_only_downgrades_graph(self):
        lesson = self._lesson([
            {"type": "graph", "expression": "x**2", "content": "graph board"},
            {"type": "math", "content": "a plus b"},
            {"type": "text", "content": "plain board"},
        ])
        with patch.object(ai_engine, "_clean_expr", return_value="x**2"):
            result = AIEngine._normalize(lesson)
        self.assertIsNotNone(result)
        self.assertEqual([step["draw"]["type"] for step in result["steps"]],
                         ["text", "math", "text"])
        self.assertEqual(result["steps"][0]["draw"]["content"], "graph board")

    def test_optional_graph_import_failure_denies_graph_in_fresh_process(self):
        script = r"""
import builtins

real_import = builtins.__import__
def blocked_import(name, *args, **kwargs):
    if name == "src.engines.graph_spec":
        raise ImportError("blocked optional graph module")
    return real_import(name, *args, **kwargs)
builtins.__import__ = blocked_import

from src.ai_engine import AIEngine

steps = []
for _ in range(3):
    steps.append({
        "say": "Inspect this graph.",
        "draw": {"type": "graph", "expression": "x**2", "content": "y equals x squared"},
        "sequence": [{
            "write": "y equals x squared",
            "pronounce": "why equals x squared",
            "explain": "This names the plotted function.",
        }],
    })
result = AIEngine._normalize({"title": "fresh process", "steps": steps},
                             allow_graph_draw=True)
assert result is not None
assert all(step["draw"]["type"] == "text" for step in result["steps"])
assert all("expression" not in step["draw"] for step in result["steps"])
"""
        repository_root = Path(__file__).resolve().parents[1]
        completed = subprocess.run(
            [sys.executable, "-c", script],
            cwd=str(repository_root),
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(
            completed.returncode, 0,
            msg="fresh-process optional-import check failed: " + completed.stderr,
        )

    def test_malformed_non_string_expression_denies_graph(self):
        lesson = self._lesson([
            {"type": "graph", "expression": 123, "content": "invalid expression"},
            {"type": "text", "content": "second board"},
            {"type": "text", "content": "third board"},
        ])
        with patch.object(ai_engine, "_clean_expr", return_value="123"):
            result = AIEngine._normalize(lesson, allow_graph_draw=True)
        self.assertIsNotNone(result)
        self.assertEqual(result["steps"][0]["draw"],
                         {"type": "text", "content": "invalid expression"})

    def test_false_empty_whitespace_and_non_string_cleaner_results_deny_graph(self):
        invalid_results = [False, "", "   ", 0, [], {}, object()]
        for invalid_result in invalid_results:
            with self.subTest(cleaner_result=repr(invalid_result)):
                lesson = self._lesson([
                    {"type": "graph", "expression": "x**2",
                     "content": "y equals x squared"}
                    for _ in range(3)
                ])
                with patch.object(ai_engine, "_clean_expr", return_value=invalid_result):
                    result = AIEngine._normalize(lesson, allow_graph_draw=True)
                self._assert_graphs_downgraded(result)

    def test_explicit_internal_authorization_and_valid_cleaner_allow_graph(self):
        lesson = self._lesson([
            {"type": "graph", "expression": "x**2", "content": "y equals x squared"}
            for _ in range(3)
        ])
        with patch.object(ai_engine, "_clean_expr", return_value="x**2"):
            result = AIEngine._normalize(lesson, allow_graph_draw=True)
        self.assertIsNotNone(result)
        self.assertEqual([step["draw"]["type"] for step in result["steps"]],
                         ["graph", "graph", "text"])
        self.assertEqual(result["steps"][0]["draw"]["expression"], "x**2")

    def test_replaces_infinite_axis_bounds_with_finite_defaults(self):
        result = self._normalize_graphs(float("-inf"), float("inf"))
        self.assertIsNotNone(result)
        graph = result["steps"][0]["draw"]
        self.assertEqual(graph["xmin"], -5.0)
        self.assertEqual(graph["xmax"], 5.0)
        self.assertTrue(math.isfinite(graph["xmin"]))
        self.assertTrue(math.isfinite(graph["xmax"]))

    def test_replaces_nan_axis_bounds_without_leaking_nan(self):
        result = self._normalize_graphs(float("nan"), float("nan"))
        self.assertIsNotNone(result)
        graph = result["steps"][0]["draw"]
        self.assertEqual(graph["xmin"], -5.0)
        self.assertEqual(graph["xmax"], 5.0)

    def test_replaces_overflowing_numeric_string(self):
        result = self._normalize_graphs("-1e309", "1e309")
        self.assertIsNotNone(result)
        graph = result["steps"][0]["draw"]
        self.assertEqual((graph["xmin"], graph["xmax"]), (-5.0, 5.0))

    def test_keeps_valid_finite_axis_bounds(self):
        result = self._normalize_graphs(-12, 18)
        self.assertIsNotNone(result)
        graph = result["steps"][0]["draw"]
        self.assertEqual((graph["xmin"], graph["xmax"]), (-12.0, 18.0))


if __name__ == "__main__":
    unittest.main()

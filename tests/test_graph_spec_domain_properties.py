import math
import unittest

from src.engines.graph_spec import build_graph


class GraphSpecDomainProperties(unittest.TestCase):
    def test_sampled_quadratic_values_match_the_requested_function(self):
        graph = build_graph("x**2 - 4", xmin=-3, xmax=3, n=121)
        self.assertIsNotNone(graph)
        self.assertEqual(len(graph["xs"]), 121)
        for x_value, y_value in zip(graph["xs"], graph["ys"]):
            self.assertTrue(math.isclose(y_value, x_value ** 2 - 4,
                                         rel_tol=1e-10, abs_tol=1e-10))
        roots = sorted(point["x"] for point in graph["points"]
                       if point["kind"] == "root")
        self.assertEqual(roots, [-2.0, 2.0])

    def test_invalid_or_excessive_requested_axis_range_is_rejected(self):
        for xmin, xmax in ((2, -2), (1, 1), (-101, 101)):
            with self.subTest(xmin=xmin, xmax=xmax):
                self.assertIsNone(build_graph("x**2", xmin=xmin, xmax=xmax))

    def test_valid_axis_range_is_preserved_exactly(self):
        graph = build_graph("x**2", xmin=-2, xmax=3, n=11)
        self.assertIsNotNone(graph)
        self.assertEqual((graph["xmin"], graph["xmax"]), (-2.0, 3.0))
        self.assertEqual(graph["xs"][0], -2.0)
        self.assertEqual(graph["xs"][-1], 3.0)


if __name__ == "__main__":
    unittest.main()

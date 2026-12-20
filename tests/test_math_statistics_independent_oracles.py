"""Independent mathematical oracles for Mathematics and Statistics capabilities.

Expected values are derived from hand-checkable identities, not by calling the
same library routine that the engine uses. SciPy/statsmodels are exercised only
as the implementation under test. Tolerances are explicit for numerical ODE
integration and regression floating-point output.
"""
import math
import unittest
from importlib.util import find_spec

from src.engines.mathematics_engine import MathematicsEngine
from src.engines.statistics_engine import StatisticsEngine


class EngineOracleCase(unittest.TestCase):
    def result(self, engine, capability, payload):
        response = engine.execute(capability, payload)
        self.assertTrue(response.get("ok"), response)
        result = response.get("result")
        self.assertIsInstance(result, dict)
        self.assertTrue(result.get("ok"), result)
        return result


class MathematicsIndependentOracleTests(EngineOracleCase):
    def setUp(self):
        self.engine = MathematicsEngine()

    def test_linear_algebra_determinant_inverse_solve_and_eigenvalues_match_closed_form(self):
        matrix = [[4, 7], [2, 6]]
        rank = self.result(self.engine, "linear_algebra", {
            "operation": "rank", "matrix": [[1, 2], [2, 4]],
        })
        self.assertEqual(rank["result"], 1)

        determinant = self.result(self.engine, "linear_algebra", {
            "operation": "determinant", "matrix": matrix,
        })
        self.assertEqual(determinant["result"], "10")

        inverse = self.result(self.engine, "linear_algebra", {
            "operation": "inverse", "matrix": matrix,
        })
        self.assertEqual(inverse["result"], [["3/5", "-7/10"], ["-1/5", "2/5"]])

        solved = self.result(self.engine, "linear_algebra", {
            "operation": "solve", "matrix": matrix, "rhs": [18, 14],
        })
        self.assertEqual(solved["result"], ["1", "2"])
        # Independent substitution into A*x=b.
        x1, x2 = map(int, solved["result"])
        self.assertEqual(4*x1 + 7*x2, 18)
        self.assertEqual(2*x1 + 6*x2, 14)

        # Independent SMT uniqueness check over the reals (not a SymPy solve).
        if find_spec("z3") is not None:
            import z3
            zx, zy = z3.Reals("zx zy")
            solver = z3.Solver()
            solver.add(4*zx + 7*zy == 18, 2*zx + 6*zy == 14)
            self.assertEqual(solver.check(), z3.sat)
            model = solver.model()
            self.assertEqual((model[zx].as_fraction(), model[zy].as_fraction()), (1, 2))
            solver.add(z3.Or(zx != 1, zy != 2))
            self.assertEqual(solver.check(), z3.unsat)

        eigen = self.result(self.engine, "linear_algebra", {
            "operation": "eigenvalues", "matrix": [[2, 0], [0, 5]],
        })
        values = {float(row["value"]): row["multiplicity"] for row in eigen["result"]}
        self.assertEqual(values, {2.0: 1, 5.0: 1})
        self.assertEqual(sum(values), 7.0)  # trace = sum of eigenvalues
        self.assertAlmostEqual(math.prod(values), 10.0)  # determinant = product

    def test_numerical_ode_exponential_growth_matches_closed_form_at_every_sample(self):
        output = self.result(self.engine, "numerical_ode", {
            "rhs": "y", "t_start": 0.0, "t_end": 1.0,
            "initial_value": 1.0, "sample_points": 11, "method": "DOP853",
        })
        self.assertEqual(len(output["time"]), 11)
        self.assertEqual(output["value"][0], 1.0)
        for time_value, actual in zip(output["time"], output["value"]):
            self.assertAlmostEqual(actual, math.exp(time_value), delta=2e-8)
        self.assertAlmostEqual(output["value"][-1], math.e, delta=2e-8)

    def test_symbolic_calculus_operations_match_elementary_derivatives_integrals_limits_and_series(self):
        differentiated = self.result(self.engine, "symbolic_calculus", {
            "operation": "differentiate", "expression": "x^3 - x^2 + 2*x",
        })
        self.assertEqual(differentiated["result"], "3*x**2 - 2*x + 2")

        integrated = self.result(self.engine, "symbolic_calculus", {
            "operation": "integrate", "expression": "3*x^2 + 2*x",
        })
        self.assertEqual(integrated["result"], "x**3 + x**2")

        definite = self.result(self.engine, "symbolic_calculus", {
            "operation": "definite_integral", "expression": "x^2",
            "lower_bound": 0, "upper_bound": 3,
        })
        self.assertAlmostEqual(definite["result"], 9.0, delta=1e-10)
        self.assertLessEqual(definite["estimated_error"], 1e-10)

        limit = self.result(self.engine, "symbolic_calculus", {
            "operation": "limit", "expression": "sin(x)/x", "point": 0,
        })
        self.assertEqual(limit["result"], "1")

        series = self.result(self.engine, "symbolic_calculus", {
            "operation": "series", "expression": "exp(x)",
            "point": 0, "order": 5,
        })
        # e^x Maclaurin coefficients are 1/n!; compare exact coefficients.
        self.assertEqual(series["result"], "x**4/24 + x**3/6 + x**2/2 + x + 1")


class StatisticsIndependentOracleTests(EngineOracleCase):
    def setUp(self):
        self.engine = StatisticsEngine()

    def test_descriptive_statistics_match_exact_small_sample_calculations(self):
        output = self.result(self.engine, "descriptive_statistics", {
            "values": [1, 2, 2, 3, 4],
        })
        self.assertEqual(output["n"], 5)
        self.assertAlmostEqual(output["mean"], 2.4)
        self.assertEqual(output["median"], 2.0)
        self.assertEqual(output["modes"], [2.0])
        self.assertEqual(output["minimum"], 1.0)
        self.assertEqual(output["maximum"], 4.0)
        self.assertEqual(output["range"], 3.0)
        self.assertAlmostEqual(output["population_variance"], 1.04)
        self.assertAlmostEqual(output["sample_variance"], 1.3)
        self.assertAlmostEqual(output["population_stddev"] ** 2, 1.04)
        self.assertAlmostEqual(output["sample_stddev"] ** 2, 1.3)
        self.assertEqual(output["quartile_method"], "linear interpolation at (n - 1) * p")
        self.assertAlmostEqual(output["first_quartile"], 2.0)
        self.assertAlmostEqual(output["third_quartile"], 3.0)

    def test_frequency_table_counts_partition_sample_and_relative_mass(self):
        output = self.result(self.engine, "frequency_table", {
            "values": [3, 1, 3, 2, 1, 3],
        })
        self.assertEqual(output["total"], 6)
        self.assertEqual(
            output["table"],
            [
                {"value": 1.0, "frequency": 2, "relative_frequency": 2/6},
                {"value": 2.0, "frequency": 1, "relative_frequency": 1/6},
                {"value": 3.0, "frequency": 3, "relative_frequency": 3/6},
            ],
        )
        self.assertEqual(sum(row["frequency"] for row in output["table"]), 6)
        self.assertAlmostEqual(sum(row["relative_frequency"] for row in output["table"]), 1.0)

    def test_pearson_correlation_matches_centered_cross_product_identity(self):
        output = self.result(self.engine, "pearson_correlation", {
            "x": [1, 2, 3, 4], "y": [2, 4, 6, 8],
        })
        self.assertEqual(output["pearson_r"], 1.0)
        self.assertAlmostEqual(output["population_covariance"], 2.5)
        # Translation and positive scaling leave Pearson r unchanged.
        transformed = self.result(self.engine, "pearson_correlation", {
            "x": [11, 12, 13, 14], "y": [7, 13, 19, 25],
        })
        self.assertAlmostEqual(transformed["pearson_r"], output["pearson_r"], places=14)

    def test_one_sample_t_test_df_one_matches_closed_form_student_t_tail(self):
        output = self.result(self.engine, "one_sample_t_test", {
            "values": [0, 2], "population_mean": 0,
        })
        expected_t = 1.0  # sample mean=1; sample SD=sqrt(2); SE=sqrt(2/2)=1
        # For Student-t with one degree of freedom, CDF(t)=1/2+atan(t)/pi.
        expected_two_sided_p = 1.0 - (2.0 / math.pi) * math.atan(abs(expected_t))
        self.assertEqual(output["degrees_of_freedom"], 1)
        self.assertAlmostEqual(output["sample_mean"], 1.0)
        self.assertAlmostEqual(output["t_statistic"], expected_t, places=13)
        self.assertAlmostEqual(output["p_value"], expected_two_sided_p, places=13)
        self.assertEqual(output["alternative"], "two-sided")
        self.assertIn("not the probability that the null hypothesis is true", output["interpretation_limit"])

    @unittest.skipUnless(find_spec("statsmodels") is not None, "statsmodels optional dependency not installed")
    def test_ordinary_least_squares_matches_hand_derived_normal_equations(self):
        x = [[0], [1], [2], [3], [4]]
        residuals = [-1, 2, 0, -2, 1]
        y = [2 + 3 * row[0] + residual for row, residual in zip(x, residuals)]
        output = self.result(self.engine, "ordinary_least_squares", {"x": x, "y": y})
        coefficients = output["coefficients"]
        self.assertAlmostEqual(coefficients["intercept"], 2.0, places=12)
        self.assertAlmostEqual(coefficients["x1"], 3.0, places=12)

        # Independent OLS normal equations: sum(e)=0 and sum(x*e)=0.
        fitted_residuals = [
            observed - (coefficients["intercept"] + coefficients["x1"] * row[0])
            for observed, row in zip(y, x)
        ]
        self.assertAlmostEqual(math.fsum(fitted_residuals), 0.0, delta=1e-12)
        self.assertAlmostEqual(
            math.fsum(row[0] * error for row, error in zip(x, fitted_residuals)),
            0.0, delta=1e-12,
        )
        # The deliberately orthogonal residual vector has SSE=10 and df=5-2.
        self.assertAlmostEqual(output["model_metrics"]["residual_standard_error"], math.sqrt(10/3), places=12)
        self.assertAlmostEqual(output["model_metrics"]["r_squared"], 1.0 - 10/100, places=12)


if __name__ == "__main__":
    unittest.main()

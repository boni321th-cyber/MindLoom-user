"""Optional SQLGlot-backed static analysis regression tests."""
import importlib.util
import unittest

from src.engines.sql_static_analysis import analyze_sql_source


@unittest.skipUnless(importlib.util.find_spec("sqlglot"), "optional sqlglot dependency is not installed")
class SQLStaticAnalysisTests(unittest.TestCase):
    def test_parameterized_select_reports_tables_columns_and_no_risk_findings(self):
        result = analyze_sql_source({
            "sql": "SELECT id, name FROM students WHERE id = ?",
            "dialect": "sqlite",
        })
        self.assertTrue(result["ok"])
        self.assertEqual(result["status"], "analysis_complete")
        self.assertEqual(result["statement_count"], 1)
        self.assertEqual(result["tables"], ["students"])
        self.assertEqual(result["columns"], ["id", "name"])
        self.assertEqual(result["parameterization"]["status"], "placeholders_present")
        self.assertEqual(result["findings"], [])
        self.assertIn("SQL was not executed", result["analysis_scope"])

    def test_delete_and_update_without_where_are_high_severity(self):
        delete = analyze_sql_source({"sql": "DELETE FROM students", "dialect": "sqlite"})
        update = analyze_sql_source({"sql": "UPDATE students SET active = 0", "dialect": "sqlite"})
        delete_codes = {item["code"] for item in delete["findings"]}
        update_codes = {item["code"] for item in update["findings"]}
        self.assertIn("delete_without_where", delete_codes)
        self.assertIn("update_without_where", update_codes)
        self.assertEqual(delete["risk_summary"]["severity_counts"]["high"], 1)
        self.assertEqual(update["risk_summary"]["severity_counts"]["high"], 1)

    def test_destructive_schema_statements_are_reported(self):
        for sql, expected_code in (
            ("DROP TABLE students", "drop_statement"),
            ("TRUNCATE TABLE students", "truncate_statement"),
            ("ALTER TABLE students ADD COLUMN email TEXT", "alter_statement"),
        ):
            with self.subTest(sql=sql):
                result = analyze_sql_source({"sql": sql, "dialect": "postgres"})
                self.assertTrue(result["ok"], result)
                self.assertIn(expected_code, {item["code"] for item in result["findings"]})

    def test_select_star_is_a_low_severity_review_finding(self):
        result = analyze_sql_source({"sql": "SELECT * FROM students", "dialect": "sqlite"})
        finding = next(item for item in result["findings"] if item["code"] == "select_star")
        self.assertEqual(finding["severity"], "low")

    def test_multiple_statements_are_counted_and_reported(self):
        result = analyze_sql_source({
            "sql": "SELECT id FROM students; DROP TABLE students",
            "dialect": "sqlite",
        })
        self.assertEqual(result["statement_count"], 2)
        self.assertIn("multiple_statements", {item["code"] for item in result["findings"]})
        self.assertIn("drop_statement", {item["code"] for item in result["findings"]})

    def test_parser_errors_are_returned_without_execution(self):
        result = analyze_sql_source({
            "sql": "SELECT foo FROM (SELECT baz FROM students",
            "dialect": "sqlite",
        })
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "parse_error")
        self.assertIn("SQL was not executed", result["analysis_scope"])

    def test_dialect_and_resource_limits_are_enforced_before_parsing(self):
        unsupported = analyze_sql_source({"sql": "SELECT 1", "dialect": "not-a-real-dialect"})
        too_long = analyze_sql_source({"sql": "SELECT '" + ("x" * 10_001) + "'", "dialect": "sqlite"})
        self.assertEqual(unsupported["status"], "unsupported_dialect")
        self.assertEqual(too_long["status"], "invalid_input")

    def test_computer_science_global_core_routes_to_sql_static_analyzer(self):
        from src.engines.global_core import GlobalCore

        response = GlobalCore().route("computer_science", "sql_static_analysis", {
            "sql": "SELECT id FROM students WHERE id = ?",
            "dialect": "sqlite",
        })
        self.assertTrue(response.get("ok"), response)
        self.assertEqual(response.get("status"), "executed")
        self.assertTrue(response["result"]["ok"])
        self.assertEqual(response["result"]["tables"], ["students"])

    def test_preflight_rejects_excessive_parenthesis_nesting_before_parser(self):
        nested = "(" * 41 + "SELECT 1" + ")" * 41
        result = analyze_sql_source({"sql": nested, "dialect": "sqlite"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["error"], "sql_nesting_depth_exceeds_limit")

    def test_preflight_rejects_excessive_lexical_tokens_before_parser(self):
        sql = "SELECT " + ", ".join(f"column_{index}" for index in range(2_100)) + " FROM students"
        result = analyze_sql_source({"sql": sql, "dialect": "sqlite"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["error"], "sql_lexical_token_limit_exceeded")

    def test_preflight_ignores_parentheses_and_semicolons_inside_literals_and_comments(self):
        result = analyze_sql_source({
            "sql": "SELECT '( ; ((( )' AS sample /* ; ((( */ FROM students -- ; (((\\n",
            "dialect": "sqlite",
        })
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["statement_count"], 1)

    def test_preflight_counts_statements_after_line_comment_ends(self):
        sql = "SELECT 1 -- ignored ; (((\n" + "; ".join("SELECT 1" for _ in range(12))
        result = analyze_sql_source({"sql": sql, "dialect": "sqlite"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["error"], "statement_count_exceeds_limit")

    def test_preflight_ignores_semicolons_inside_postgres_dollar_quoted_text(self):
        result = analyze_sql_source({
            "sql": "SELECT " + "$" + "$" + " ; ; ; ; ; ; ; ; ; ; ((( " + "$" + "$" + " AS sample",
            "dialect": "postgres",
        })
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["statement_count"], 1)

    def test_ten_statements_with_trailing_semicolon_are_within_the_limit(self):
        sql = "; ".join("SELECT 1" for _ in range(10)) + ";"
        result = analyze_sql_source({"sql": sql, "dialect": "sqlite"})
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["statement_count"], 10)

    def test_numeric_dollar_delimiter_is_not_treated_as_postgres_dollar_quote(self):
        sql = "SELECT $1$ " + "; ".join("SELECT 1" for _ in range(12))
        result = analyze_sql_source({"sql": sql, "dialect": "postgres"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["error"], "statement_count_exceeds_limit")

    def test_parser_acceptance_is_not_claimed_as_database_validation(self):
        result = analyze_sql_source({"sql": "SELECT 1", "dialect": "sqlite"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["parser_status"], "accepted")
        self.assertEqual(result["status"], "analysis_complete")
        self.assertIn("does not prove", result["analysis_scope"])
        self.assertIn("not a SQL-injection detector", result["analysis_scope"])
        self.assertFalse(result["security_guarantee"])
        self.assertNotIn("database_validated", result)


if __name__ == "__main__":
    unittest.main()

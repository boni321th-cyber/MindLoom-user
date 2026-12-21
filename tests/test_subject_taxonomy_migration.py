import ast
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENGINE_REGISTRY = ROOT / "src" / "engines" / "global_core.py"
TAXONOMY_MIGRATION = (
    ROOT / "supabase" / "migrations" / "20261222000000_mindloom_subject_taxonomy.sql"
)
CONSTRAINTS = {
    "assessment_attempts": "assessment_attempts_subject_check",
    "skill_mastery": "skill_mastery_subject_check",
    "error_patterns": "error_patterns_subject_check",
    "learning_recommendations": "learning_recommendations_subject_check",
    "assessment_questions": "assessment_questions_subject_check",
    "learning_sessions": "learning_sessions_subject_check",
}


def registered_subjects():
    tree = ast.parse(ENGINE_REGISTRY.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "_ENGINE_MODULES"
            for target in node.targets
        ):
            mapping = ast.literal_eval(node.value)
            return set(mapping)
    raise AssertionError("_ENGINE_MODULES registry not found")


class SubjectTaxonomyMigrationTests(unittest.TestCase):
    def test_all_assessment_constraints_match_live_engine_registry(self):
        source = TAXONOMY_MIGRATION.read_text(encoding="utf-8")
        expected = registered_subjects() | {"general"}
        self.assertEqual(len(registered_subjects()), 25)

        for table, constraint in CONSTRAINTS.items():
            with self.subTest(table=table):
                pattern = (
                    rf"ALTER\s+TABLE\s+public\.{re.escape(table)}"
                    rf"[\s\S]*?ADD\s+CONSTRAINT\s+{re.escape(constraint)}"
                    rf"[\s\S]*?ARRAY\[(.*?)\]::text\[\]"
                )
                match = re.search(pattern, source, flags=re.IGNORECASE)
                self.assertIsNotNone(match, f"missing CHECK allowlist for {table}")
                values = re.findall(r"'([^']+)'", match.group(1))
                self.assertEqual(len(values), len(set(values)), table)
                self.assertEqual(set(values), expected, table)


if __name__ == "__main__":
    unittest.main()

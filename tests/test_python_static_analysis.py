import unittest

from src.engines.computer_science_engine import ComputerScienceEngine
from src.engines.python_static_analysis import analyze_python_source


class PythonStaticAnalysisTests(unittest.TestCase):
    def test_reports_structure_and_function_complexity(self):
        result = analyze_python_source({"code": (
            "def classify(x):\n"
            "    if x > 0 and x < 10:\n"
            "        return 'small'\n"
            "    else:\n"
            "        return 'other'\n"
        )})
        self.assertTrue(result["ok"])
        self.assertTrue(result["valid_syntax"])
        self.assertEqual(result["metrics"]["function_count"], 1)
        self.assertEqual(result["functions"][0]["name"], "classify")
        self.assertEqual(result["functions"][0]["cyclomatic_complexity"], 3)
        self.assertEqual(result["risk_summary"]["finding_count"], 0)

    def test_flags_sensitive_calls_without_executing_source(self):
        result = analyze_python_source({"code": (
            "import os\n"
            "import subprocess\n"
            "def run(user_input):\n"
            "    eval(user_input)\n"
            "    os.system('echo test')\n"
            "    subprocess.run(['echo', 'test'])\n"
        )})
        self.assertTrue(result["ok"])
        self.assertEqual(result["risk_summary"]["finding_count"], 3)
        self.assertEqual(result["risk_summary"]["highest_severity"], "critical")
        self.assertEqual(
            {finding["api"] for finding in result["findings"]},
            {"eval", "os.system", "subprocess.run"},
        )
        aliased = analyze_python_source({"code": (
            "def invoke(command):\n"
            "    operating.system(command)\n"
            "    launch(command)\n"
            "import os as operating\n"
            "from subprocess import run as launch\n"
        )})
        self.assertTrue(aliased["ok"])
        self.assertEqual(
            {finding["api"] for finding in aliased["findings"]},
            {"os.system", "subprocess.run"},
        )
        self.assertEqual(aliased["resolved_import_alias_count"], 2)
        shadowed = analyze_python_source({"code": (
            "import os as operating\n"
            "def invoke(operating):\n"
            "    operating.system('not-the-imported-module')\n"
        )})
        self.assertEqual(shadowed["findings"], [])
        self.assertEqual(shadowed["resolved_import_alias_count"], 0)
        self.assertEqual(shadowed["shadowed_import_alias_count"], 1)
        process_apis = analyze_python_source({"code": (
            "import os\n"
            "import asyncio\n"
            "from subprocess import getoutput as shell_output\n"
            "os.execv('/bin/tool', ['tool'])\n"
            "asyncio.create_subprocess_shell('echo test')\n"
            "shell_output('echo test')\n"
        )})
        self.assertEqual(
            {finding["api"] for finding in process_apis["findings"]},
            {"os.execv", "asyncio.create_subprocess_shell", "subprocess.getoutput"},
        )
        destructive = analyze_python_source({"code": (
            "import builtins as runtime\n"
            "import shutil as files\n"
            "from pathlib import Path as ItemPath\n"
            "runtime.eval(user_input)\n"
            "files.rmtree(target)\n"
            "ItemPath.unlink(path)\n"
        )})
        self.assertEqual(
            {finding["api"] for finding in destructive["findings"]},
            {"builtins.eval", "shutil.rmtree", "pathlib.Path.unlink"},
        )

    def test_invalid_syntax_is_reported_as_analysis_result(self):
        result = analyze_python_source({"code": "def broken(:\n    pass"})
        self.assertTrue(result["ok"])
        self.assertFalse(result["valid_syntax"])
        self.assertEqual(result["syntax_error"]["line"], 1)

    def test_rejects_non_text_and_oversized_source(self):
        self.assertEqual(analyze_python_source({"code": 123})["error"],
                         "code_must_be_non_empty_text")
        self.assertEqual(analyze_python_source({"code": "x" * 100001})["error"],
                         "source_too_large")

    def test_subject_engine_exposes_static_analysis_capability(self):
        result = ComputerScienceEngine().execute("python_static_analysis", {
            "code": "def answer():\n    return 42\n"
        })
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"]["valid_syntax"], True)
        self.assertEqual(result["result"]["functions"][0]["name"], "answer")

    def test_no_fixed_curriculum_or_sample_knowledge_is_added(self):
        engine = ComputerScienceEngine()
        capability_ids = {row["capability_id"] for row in engine.capability_manifest()}
        self.assertIn("python_static_analysis", capability_ids)
        self.assertIn("domain_query", capability_ids)
        self.assertIn("knowledge_search", capability_ids)


if __name__ == "__main__":
    unittest.main()

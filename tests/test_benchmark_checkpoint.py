import json
import tempfile
import unittest
from pathlib import Path

from benchmark_checkpoint import atomic_write_json, case_id, load_checkpoint, reusable_cases
from src.ai_provider_policy import classify_provider_error, model_token_budgets


class FakeResponse:
    def __init__(self, status_code=429, headers=None):
        self.status_code = status_code
        self.headers = headers or {}


class FakeProviderError(Exception):
    def __init__(self, message, status_code=429, headers=None):
        super().__init__(message)
        self.status_code = status_code
        self.response = FakeResponse(status_code, headers)


class BenchmarkCheckpointTests(unittest.TestCase):
    def test_case_id_is_stable_and_sensitive_to_inputs(self):
        first = case_id("math", 1, "x + 1", "beginner", "Bengali")
        self.assertEqual(first, case_id("math", 1, "x + 1", "beginner", "Bengali"))
        self.assertNotEqual(first, case_id("math", 1, "x + 2", "beginner", "Bengali"))

    def test_checkpoint_write_is_readable_and_only_valid_cases_are_reusable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "checkpoint.json"
            atomic_write_json(path, {"checkpoint_version": 1, "cases": {
                "pass": {"teaching_sequence_contract_valid": True},
                "fail": {"teaching_sequence_contract_valid": False},
            }})
            loaded = load_checkpoint(path)
            self.assertEqual(set(reusable_cases(loaded)), {"pass"})
            self.assertFalse(list(Path(directory).glob("*.tmp")))

    def test_legacy_report_import_keeps_only_contract_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "old-report.json"
            path.write_text(json.dumps({"cases": [
                {"subject": "math", "round": 1, "question": "q", "level": "beginner",
                 "language": "English", "teaching_sequence_contract_valid": True},
                {"subject": "math", "round": 2, "question": "q2", "level": "beginner",
                 "language": "English", "teaching_sequence_contract_valid": False},
            ]}), encoding="utf-8")
            loaded = load_checkpoint(path)
            self.assertEqual(len(reusable_cases(loaded)), 1)

    def test_daily_quota_is_distinguished_without_persisting_raw_message(self):
        result = classify_provider_error(FakeProviderError("TPD tokens per day exhausted"))
        self.assertEqual(result["category"], "daily_quota_exhausted")
        self.assertEqual(result["quota_scope"], "daily")
        self.assertNotIn("message", result)

    def test_minute_limit_honours_retry_after_header(self):
        result = classify_provider_error(FakeProviderError(
            "OTPM tokens per minute limit", headers={"retry-after": "17"}
        ))
        self.assertEqual(result["category"], "minute_token_limit")
        self.assertEqual(result["retry_after_seconds"], 17)

    def test_request_rejection_is_not_misreported_as_rate_limit(self):
        result = classify_provider_error(FakeProviderError("bad request", status_code=400))
        self.assertEqual(result["category"], "request_rejected")

    def test_model_budgets_are_individually_bounded(self):
        budgets = model_token_budgets("beginner")
        self.assertLessEqual(budgets["qwen/qwen3.8-27b"], 3500)
        self.assertNotEqual(budgets["openai/gpt-oss-120b"], budgets["qwen/qwen3.8-27b"])


if __name__ == "__main__":
    unittest.main()

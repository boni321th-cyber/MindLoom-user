"""Regression tests for model-specific Groq request compatibility."""
import unittest
from src.ai_provider_policy import model_request_options, model_token_budgets

class ModelRequestCompatibilityTests(unittest.TestCase):
    def test_gpt_oss_uses_supported_reasoning_flag_not_reasoning_format(self):
        for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b"):
            options = model_request_options(model)
            self.assertEqual(options, {"include_reasoning": False, "reasoning_effort": "low"})
            self.assertNotIn("reasoning_format", options)

    def test_qwen_uses_hidden_reasoning_format(self):
        self.assertEqual(model_request_options("qwen/qwen3.8-27b"), {
            "reasoning_format": "hidden", "reasoning_effort": "none",
        })

    def test_qwen_budget_leaves_headroom_under_observed_minute_limit(self):
        budgets = model_token_budgets("beginner")
        self.assertEqual(budgets["qwen/qwen3.8-27b"], 1000)
        self.assertGreaterEqual(budgets["qwen/qwen3.8-27b"], 256)

if __name__ == "__main__":
    unittest.main()

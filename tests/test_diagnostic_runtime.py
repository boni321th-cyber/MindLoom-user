import unittest
from types import SimpleNamespace

from src.engines.diagnostic_runtime import (
    DiagnosticOracleRegistry, execute_and_validate_probe, generate_diagnostic_hypotheses,
)


class FakeCore:
    def capability_manifest(self, subject):
        return {"ok": True, "capabilities": [{"capability_id": "double",
            "required_fields": ["x"], "diagnostic_safe": True}]}

    def route(self, subject, capability, payload):
        return {"ok": True, "subject": subject, "result": {"value": payload["x"] * 2}}


class DiagnosticRuntimeTests(unittest.TestCase):
    def test_missing_oracle_fails_closed(self):
        result = execute_and_validate_probe(
            core=FakeCore(), oracles=DiagnosticOracleRegistry(), subject="mathematics",
            hypothesis={"capability_id": "double", "probe_input": {"x": 4}},
        )
        self.assertEqual(result["status"], "unverified_no_independent_oracle")
        self.assertFalse(result["independently_validated"])

    def test_explicit_independent_oracle_can_verify(self):
        registry = DiagnosticOracleRegistry()
        registry.register("mathematics", "double", "oracle-v1",
            lambda payload, result: {
                "verified": result["result"]["value"] == 8,
                "reference": "separately implemented arithmetic oracle",
            })
        result = execute_and_validate_probe(
            core=FakeCore(), oracles=registry, subject="mathematics",
            hypothesis={"capability_id": "double", "probe_input": {"x": 4}},
        )
        self.assertTrue(result["independently_validated"])

    def test_bad_probe_contract_is_rejected(self):
        result = execute_and_validate_probe(
            core=FakeCore(), oracles=DiagnosticOracleRegistry(), subject="mathematics",
            hypothesis={"capability_id": "", "probe_input": {}},
        )
        self.assertEqual(result["status"], "invalid_probe_contract")

    def test_generator_rejects_wrong_input_fields(self):
        class Client:
            class chat:
                class completions:
                    @staticmethod
                    def create(**kwargs):
                        body = '{"hypotheses":[{"hypothesis_id":"h","claim":"candidate",'
                        body += '"evidence_basis":"evidence","discriminating_probe":"new probe",'
                        body += '"outcomes":{"A":"supports","B":"weakens"},"capability_id":"calc",'
                        body += '"probe_input":{"wrong":"field"},"provenance":"capability manifest"}]}'
                        return SimpleNamespace(choices=[SimpleNamespace(
                            finish_reason="stop", message=SimpleNamespace(content=body)
                        )])

        result = generate_diagnostic_hypotheses(
            client=Client(), models=["test"], subject="mathematics", engine_version="1",
            capabilities=[{"capability_id": "calc", "required_fields": ["x"],
                           "diagnostic_safe": True, "version": "1"}],
            learner_item={"question": "q"}, learner_response={"answer": "a"},
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "no_valid_probe_proposals")

    def test_source_retrieval_is_not_diagnostic_safe_in_any_subject_engine(self):
        from src.engines.global_core import create_global_core

        core = create_global_core()
        self.assertEqual(len(core.subjects), 25)
        for subject in core.subjects:
            with self.subTest(subject=subject):
                manifest = core.capability_manifest(subject)
                self.assertTrue(manifest["ok"])
                by_id = {item["capability_id"]: item for item in manifest["capabilities"]}
                self.assertIn("domain_query", by_id)
                self.assertIn("knowledge_search", by_id)
                self.assertFalse(by_id["domain_query"]["diagnostic_safe"])
                self.assertFalse(by_id["knowledge_search"]["diagnostic_safe"])


if __name__ == "__main__":
    unittest.main()

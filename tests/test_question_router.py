import unittest
import json
from types import SimpleNamespace

from src.engines.question_router import QuestionRouter


class FakeCompletions:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        message = SimpleNamespace(content=self.payload)
        choice = SimpleNamespace(message=message)
        return SimpleNamespace(choices=[choice])


class FakeAI:
    models = ["test-model"]

    def __init__(self, payload):
        self.client = SimpleNamespace(
            chat=SimpleNamespace(completions=FakeCompletions(payload))
        )


class QuestionRouterTests(unittest.TestCase):
    def test_extracts_numeric_expression_present_in_question(self):
        ai = FakeAI(
            '{"subject":"math","intent":"calculate","topic":"Calculate 12 * 3",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"12 * 3"}'
        )
        result = QuestionRouter(ai).understand("Calculate 12 * 3")
        self.assertTrue(result["ok"])
        self.assertEqual(result["expression"], "12 * 3")

    def test_discards_expression_with_numbers_not_in_question(self):
        ai = FakeAI(
            '{"subject":"math","intent":"calculate","topic":"Calculate 12 * 3",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"100 + 1"}'
        )
        result = QuestionRouter(ai).understand("Calculate 12 * 3")
        self.assertTrue(result["ok"])
        self.assertEqual(result["expression"], "")

    def test_extracts_decimal_expression_with_correct_digit_matching(self):
        ai = FakeAI(
            '{"subject":"math","intent":"calculate","topic":"Calculate 12.5 + 3",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"12.5 + 3"}'
        )
        result = QuestionRouter(ai).understand("Calculate 12.5 + 3")
        self.assertTrue(result["ok"])
        self.assertEqual(result["expression"], "12.5 + 3")

    def test_rejects_expression_combined_from_separate_question_numbers(self):
        ai = FakeAI(
            '{"subject":"math","intent":"calculate","topic":"Calculate 12 then 3",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"12 + 3"}'
        )
        result = QuestionRouter(ai).understand("Calculate 12 then 3")
        self.assertTrue(result["ok"])
        self.assertEqual(result["expression"], "")

    def test_routes_only_equation_verbatim_from_question(self):
        ai = FakeAI(
            '{"subject":"math","intent":"solve","topic":"Solve x² - 4 = 0",'
            '"language":"Bengali","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"","equation":"x² - 4 = 0"}'
        )
        result = QuestionRouter(ai).understand("Solve x² - 4 = 0")
        self.assertTrue(result["ok"])
        self.assertEqual(result["equation"], "x² - 4 = 0")

    def test_routes_verbatim_graph_expression(self):
        ai = FakeAI(
            '{"subject":"math","intent":"create","topic":"Draw y=x^2 - 4",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"","equation":"","chemical_equation":"","graph_expression":"x^2 - 4"}'
        )
        result = QuestionRouter(ai).understand("Draw y=x^2 - 4")
        self.assertTrue(result["ok"])
        self.assertEqual(result["graph_expression"], "x^2 - 4")

    def test_extracts_only_question_grounded_subject_engine_inputs(self):
        ai = FakeAI(
            '{"subject":"physics","intent":"calculate","topic":"linear motion",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"","equation":"","graph_expression":"",'
            '"engine_capability":"linear_kinematics",'
            '"engine_payload":{"initial_velocity_m_s":4,"acceleration_m_s2":3,"time_s":5}}'
        )
        result = QuestionRouter(ai).understand(
            "Calculate linear motion with initial velocity 4 m/s, acceleration 3 m/s2 and time 5 s")
        self.assertTrue(result["ok"])
        self.assertEqual(result["engine_capability"], "linear_kinematics")
        self.assertEqual(result["engine_payload"]["initial_velocity_m_s"], 4)

    def test_non_core_subject_uses_global_ai_without_dedicated_engine(self):
        question = "Explain how cells regulate energy under changing environmental conditions."
        ai = FakeAI(
            '{"subject":"biology","intent":"explain","topic":"cell energy regulation",'
            '"language":"English","level":"advanced","clarification_needed":false,'
            '"clarification":"","expression":"","equation":"","graph_expression":"",'
            '"engine_capability":"","engine_payload":{}}'
        )
        result = QuestionRouter(ai).understand(question)
        self.assertTrue(result["ok"])
        self.assertEqual(result["subject"], "biology")
        self.assertEqual(result["engine_capability"], "domain_query")
        self.assertEqual(result["engine_payload"], {"query": question})

    def test_discards_subject_engine_payload_with_invented_value(self):
        ai = FakeAI(
            '{"subject":"physics","intent":"calculate","topic":"linear motion",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"","equation":"","graph_expression":"",'
            '"engine_capability":"linear_kinematics",'
            '"engine_payload":{"initial_velocity_m_s":4,"acceleration_m_s2":3,"time_s":9}}'
        )
        result = QuestionRouter(ai).understand(
            "Calculate linear motion with initial velocity 4 m/s and acceleration 3 m/s2")
        self.assertTrue(result["ok"])
        self.assertEqual(result["engine_capability"], "domain_query")
        self.assertEqual(
            result["engine_payload"],
            {"query": "Calculate linear motion with initial velocity 4 m/s and acceleration 3 m/s2"},
        )

    def test_manifest_optional_fields_allow_grounded_physics_inputs(self):
        question = "Launch at 10 m/s and 45 degrees, gravity 9.8 m/s2, initial height 0 m"
        ai = FakeAI(
            '{"subject":"physics","intent":"calculate","topic":"projectile motion",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"","equation":"","graph_expression":"",'
            '"engine_capability":"projectile_motion",'
            '"engine_payload":{"speed_m_s":10,"angle_deg":45,"gravity_m_s2":9.8,"initial_height_m":0}}'
        )
        result = QuestionRouter(ai).understand(question)
        self.assertTrue(result["ok"])
        self.assertEqual(result["engine_capability"], "projectile_motion")
        self.assertEqual(result["engine_payload"]["gravity_m_s2"], 9.8)

    def test_manifest_rejects_undeclared_extra_fields_and_falls_back_to_domain_query(self):
        question = "Calculate linear motion with initial velocity 4 m/s, acceleration 3 m/s2 and time 5 s"
        ai = FakeAI(
            '{"subject":"physics","intent":"calculate","topic":"linear motion",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"","equation":"","graph_expression":"",'
            '"engine_capability":"linear_kinematics",'
            '"engine_payload":{"initial_velocity_m_s":4,"acceleration_m_s2":3,"time_s":5,"untrusted":1}}'
        )
        result = QuestionRouter(ai).understand(question)
        self.assertTrue(result["ok"])
        self.assertEqual(result["engine_capability"], "domain_query")
        self.assertEqual(result["engine_payload"], {"query": question})

    def test_manifest_only_routing_accepts_capability_without_a_parallel_prompt_registry(self):
        question = "Calculate matrix [[1, 2], [3, 4]]"
        ai = FakeAI(
            '{"subject":"math","intent":"calculate","topic":"matrix",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"","equation":"","graph_expression":"",'
            '"engine_capability":"linear_algebra",'
            '"engine_payload":{"matrix":[[1,2],[3,4]]}}'
        )
        result = QuestionRouter(ai).understand(question)
        self.assertTrue(result["ok"])
        self.assertEqual(result["engine_capability"], "linear_algebra")
        self.assertEqual(result["engine_payload"]["matrix"], [[1, 2], [3, 4]])
        self.assertEqual(len(ai.client.chat.completions.calls), 2)
        classification_prompt = ai.client.chat.completions.calls[0]["messages"][1]["content"]
        capability_prompt = ai.client.chat.completions.calls[1]["messages"][1]["content"]
        self.assertNotIn("LIVE SUBJECT MANIFEST", classification_prompt)
        self.assertIn('"id":"linear_algebra"', capability_prompt)
        self.assertNotIn('"id":"projectile_motion"', capability_prompt)
        self.assertNotIn('"id":"reaction_balance"', capability_prompt)

    def test_conceptual_question_skips_second_model_call(self):
        question = "Explain why cells need energy."
        ai = FakeAI(
            '{"subject":"biology","intent":"explain","topic":"cell energy",'
            '"language":"English","level":"beginner","clarification_needed":false,'
            '"clarification":"","expression":"","equation":"","graph_expression":""}'
        )
        result = QuestionRouter(ai).understand(question)
        self.assertTrue(result["ok"])
        self.assertEqual(result["engine_capability"], "domain_query")
        self.assertEqual(len(ai.client.chat.completions.calls), 1)

    def test_no_model_client_returns_clear_error(self):
        ai = SimpleNamespace(client=None, models=[])
        result = QuestionRouter(ai).understand("Calculate 2 + 2")
        self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()

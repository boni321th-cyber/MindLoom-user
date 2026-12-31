import unittest
from threading import Event, Lock, Thread
from unittest.mock import patch

from src.engines.engine_registry import EngineCapability, EngineRegistry
from src.engines.demand_driven_subject_engine import (
    CapabilityResourceProfile, CapabilitySpec, DemandDrivenSubjectEngine,
)


def _handler(payload):
    return {"ok": True, "answer": payload["value"] + 1}


class DemandDrivenSubjectEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = DemandDrivenSubjectEngine("biology", "Biology")
        self.loads = []
        self.engine.declare_capability(CapabilitySpec(
            "concept_explanation", "Explain a Biology concept",
            lambda: (self.loads.append("loaded") or _handler),
            required_fields=("value",),
        ))

    def test_capability_is_not_loaded_at_engine_construction(self):
        self.assertEqual(self.loads, [])
        manifest = self.engine.capability_manifest()
        self.assertEqual(manifest[0]["state"], "available")
        self.assertEqual(manifest[0]["required_fields"], ["value"])
        self.assertEqual(manifest[0]["capability_id"], "concept_explanation")
        self.assertEqual(manifest[0]["version"], "1.0")

    def test_first_demand_loads_and_executes_capability(self):
        result = self.engine.execute("concept_explanation", {"value": 4})
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"]["answer"], 5)
        self.assertEqual(self.loads, ["loaded"])
        self.assertEqual(self.engine.capability_manifest()[0]["state"], "loaded")

    def test_repeated_demand_reuses_loaded_capability(self):
        self.engine.execute("concept_explanation", {"value": 1})
        self.engine.execute("concept_explanation", {"value": 2})
        self.assertEqual(self.loads, ["loaded"])

    def test_unknown_capability_creates_build_proposal_not_runtime_code(self):
        result = self.engine.execute("cell_image_segmentation", {})
        self.assertEqual(result["status"], "build_required")
        self.assertEqual(result["proposal"]["status"], "approval_required")
        self.assertIn("security review", result["proposal"]["required_evidence"])
        self.assertEqual(self.loads, [])

    def test_required_input_is_validated_before_loading(self):
        result = self.engine.execute("concept_explanation", {})
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(self.loads, [])

    def test_optional_input_is_manifested_and_accepted(self):
        optional = DemandDrivenSubjectEngine("physics", "Physics")
        optional.declare_capability(CapabilitySpec(
            "projectile_motion", "Bounded projectile motion",
            lambda: _handler, required_fields=("value",),
            optional_fields=("angle_deg",),
        ))
        manifest = optional.capability_manifest()[0]
        self.assertEqual(manifest["required_fields"], ["value"])
        self.assertEqual(manifest["optional_fields"], ["angle_deg"])
        self.assertTrue(optional.execute(
            "projectile_motion", {"value": 4, "angle_deg": 45}
        )["ok"])

    def test_undeclared_extra_input_is_rejected_before_loading(self):
        result = self.engine.execute("concept_explanation", {
            "value": 4, "unregistered_field": 99,
        })
        self.assertEqual(result["status"], "invalid_input")
        self.assertEqual(result["unexpected_fields"], ["unregistered_field"])
        self.assertEqual(self.loads, [])

    def test_required_and_optional_fields_must_be_disjoint(self):
        with self.assertRaises(ValueError):
            self.engine.declare_capability(CapabilitySpec(
                "overlapping_fields", "Invalid overlap", lambda: _handler,
                required_fields=("value",), optional_fields=("value",),
            ))

    def test_disabled_capability_cannot_execute(self):
        self.engine.disable("concept_explanation")
        result = self.engine.execute("concept_explanation", {"value": 1})
        self.assertEqual(result["status"], "capability_disabled")
        self.assertEqual(self.loads, [])

    def test_disabled_capability_can_be_reenabled(self):
        self.engine.disable("concept_explanation")
        self.engine.enable("concept_explanation")
        self.assertTrue(self.engine.execute("concept_explanation", {"value": 1})["ok"])


    def test_capability_ids_and_specs_require_strict_text_contracts(self):
        with self.assertRaises(TypeError):
            self.engine.declare_capability({"capability_id": "fake"})
        with self.assertRaises(TypeError):
            self.engine.declare_capability(CapabilitySpec(
                123, "invalid id", lambda: _handler
            ))
        with self.assertRaises(TypeError):
            self.engine.declare_capability(CapabilitySpec(
                "bad_fields", "invalid fields", lambda: _handler,
                required_fields=("value", 3)
            ))
        self.assertEqual(
            self.engine.execute({"capability": "concept_explanation"}, {"value": 1})["error"],
            "capability_id_must_be_text",
        )
        self.assertEqual(
            self.engine.plan(None)["error"], "capability_id_must_be_text"
        )

    def test_capability_declaration_rejects_duplicate_ids(self):
        spec = CapabilitySpec("second_tool", "Second tool", lambda: _handler)
        self.engine.declare_capability(spec)
        with self.assertRaises(ValueError):
            self.engine.declare_capability(spec)
        self.assertEqual(
            [row["capability_id"] for row in self.engine.capability_manifest()],
            ["concept_explanation", "second_tool"],
        )

    def test_bad_loader_fails_closed(self):
        broken = DemandDrivenSubjectEngine("geography", "Geography")
        broken.declare_capability(CapabilitySpec(
            "map_analysis", "Analyze a map",
            lambda: (_ for _ in ()).throw(RuntimeError("unavailable")),
        ))
        result = broken.execute("map_analysis", {})
        self.assertEqual(result["status"], "load_failed")

    def test_non_dict_input_is_rejected(self):
        result = self.engine.execute("concept_explanation", [])
        self.assertEqual(result["status"], "invalid_input")

    def test_manifest_exposes_the_canonical_resource_profile(self):
        profile = self.engine.capability_manifest()[0]["resource_profile"]
        self.assertEqual(profile["max_input_bytes"], 65_536)
        self.assertEqual(profile["max_output_bytes"], 262_144)
        self.assertEqual(profile["max_concurrency"], 2)

    def test_oversized_input_is_rejected_before_loading_handler(self):
        engine = DemandDrivenSubjectEngine("chemistry", "Chemistry")
        loads = []
        engine.declare_capability(CapabilitySpec(
            "bounded_input", "Bounded input",
            lambda: (loads.append("loaded") or _handler),
            required_fields=("value",),
            resource_profile=CapabilityResourceProfile(max_input_bytes=32),
        ))
        result = engine.execute("bounded_input", {"value": "x" * 100})
        self.assertEqual(result["status"], "resource_limit")
        self.assertEqual(result["error"], "payload_too_large")
        self.assertEqual(loads, [])

    def test_oversized_string_is_rejected_before_json_serialization(self):
        with patch(
            "src.engines.demand_driven_subject_engine.json.dumps",
            side_effect=AssertionError("oversized input must not be serialized"),
        ):
            result = self.engine.execute(
                "concept_explanation", {"value": "x" * 20_000}
            )
        self.assertEqual(result["status"], "resource_limit")
        self.assertEqual(result["error"], "payload_string_limit_exceeded")
        self.assertEqual(self.loads, [])

    def test_nested_input_is_rejected_before_loading_handler(self):
        engine = DemandDrivenSubjectEngine("physics", "Physics")
        engine.declare_capability(CapabilitySpec(
            "bounded_depth", "Bounded depth", lambda: _handler,
            required_fields=("value",),
            resource_profile=CapabilityResourceProfile(max_input_depth=2),
        ))
        result = engine.execute("bounded_depth", {"value": {"a": {"b": 1}}})
        self.assertEqual(result["status"], "resource_limit")
        self.assertEqual(result["error"], "payload_nesting_exceeds_limit")

    def test_excessive_input_nodes_are_rejected_before_loading_handler(self):
        engine = DemandDrivenSubjectEngine("statistics", "Statistics")
        engine.declare_capability(CapabilitySpec(
            "bounded_nodes", "Bounded nodes", lambda: _handler,
            required_fields=("value",),
            resource_profile=CapabilityResourceProfile(max_input_nodes=3),
        ))
        result = engine.execute("bounded_nodes", {"value": [1, 2]})
        self.assertEqual(result["status"], "resource_limit")
        self.assertEqual(result["error"], "payload_node_limit_exceeded")

    def test_non_finite_and_non_json_inputs_fail_closed(self):
        for value in (float("nan"), "\ud800"):
            with self.subTest(value=repr(value)):
                result = self.engine.execute("concept_explanation", {"value": value})
                self.assertEqual(result["status"], "resource_limit")
                self.assertEqual(result["error"], "payload_not_json_compatible")

    def test_oversized_engine_output_is_rejected(self):
        engine = DemandDrivenSubjectEngine("geography", "Geography")
        engine.declare_capability(CapabilitySpec(
            "large_output", "Bounded output",
            lambda: lambda _: {"ok": True, "content": "x" * 100},
            resource_profile=CapabilityResourceProfile(max_output_bytes=64),
        ))
        result = engine.execute("large_output", {})
        self.assertEqual(result["status"], "resource_limit")
        self.assertEqual(result["error"], "capability_output_payload_too_large")

    def test_per_capability_concurrency_is_bounded_and_released(self):
        entered = Event()
        release = Event()
        engine = DemandDrivenSubjectEngine("ict", "ICT")

        def slow_handler(payload):
            entered.set()
            release.wait(timeout=2)
            return {"ok": True, "value": payload["value"]}

        engine.declare_capability(CapabilitySpec(
            "bounded_concurrency", "Bounded concurrency",
            lambda: slow_handler, required_fields=("value",),
            resource_profile=CapabilityResourceProfile(
                max_concurrency=1, admission_wait_seconds=0.01,
            ),
        ))
        first_result = []
        worker = Thread(target=lambda: first_result.append(
            engine.execute("bounded_concurrency", {"value": 1})
        ))
        worker.start()
        self.assertTrue(entered.wait(timeout=1))
        second = engine.execute("bounded_concurrency", {"value": 2})
        self.assertEqual(second["status"], "resource_limit")
        self.assertEqual(second["error"], "capability_concurrency_limit")
        release.set()
        worker.join(timeout=2)
        self.assertFalse(worker.is_alive())
        self.assertTrue(first_result[0]["ok"])
        self.assertTrue(engine.execute("bounded_concurrency", {"value": 3})["ok"])

    def test_process_wide_concurrency_is_bounded_across_subject_engines(self):
        all_entered = Event()
        release = Event()
        counter_lock = Lock()
        entered_count = [0]
        engines = []

        def blocking_handler(payload):
            with counter_lock:
                entered_count[0] += 1
                if entered_count[0] == 6:
                    all_entered.set()
            release.wait(timeout=2)
            return {"ok": True}

        profile = CapabilityResourceProfile(
            max_concurrency=1, admission_wait_seconds=0.01,
        )
        for index in range(6):
            engine = DemandDrivenSubjectEngine(f"subject_{index}", f"Subject {index}")
            engine.declare_capability(CapabilitySpec(
                "blocking", "Bounded process work", lambda: blocking_handler,
                resource_profile=profile,
            ))
            engines.append(engine)

        workers = [
            Thread(target=engine.execute, args=("blocking", {}))
            for engine in engines[:6]
        ]
        for worker in workers:
            worker.start()
        self.assertTrue(all_entered.wait(timeout=1))
        shared_registry = EngineRegistry()
        shared_registry.register(EngineCapability(
            "shared_blocking", "1.0", "Shared registry admission", (), (), ("ok",),
            lambda payload: {"ok": True}, resource_profile=profile,
        ))
        seventh = shared_registry.execute("shared_blocking", {})
        self.assertEqual(seventh["status"], "resource_limit")
        self.assertEqual(seventh["error"], "global_capability_concurrency_limit")
        release.set()
        for worker in workers:
            worker.join(timeout=2)
            self.assertFalse(worker.is_alive())

    def test_resource_profile_rejects_invalid_limits(self):
        with self.assertRaises(ValueError):
            CapabilityResourceProfile(max_input_bytes=0)
        with self.assertRaises(ValueError):
            CapabilityResourceProfile(max_concurrency=True)
        with self.assertRaises(ValueError):
            CapabilityResourceProfile(admission_wait_seconds=10)

    def test_invalid_handler_output_is_rejected(self):
        bad = DemandDrivenSubjectEngine("ict", "ICT")
        bad.declare_capability(CapabilitySpec("logic", "Logic", lambda: lambda _: "bad"))
        self.assertEqual(bad.execute("logic", {})["status"], "invalid_engine_output")


if __name__ == "__main__":
    unittest.main()

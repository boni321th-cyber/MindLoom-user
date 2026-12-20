import json
import unittest
import unittest.mock
from types import SimpleNamespace

from src.ai_engine import AIEngine, _LessonStepStreamParser
from fastapi.testclient import TestClient
from api.index import app


def _chunk(fragment):
    return SimpleNamespace(
        choices=[SimpleNamespace(delta=SimpleNamespace(content=fragment))],
        usage=None,
    )


def _usage_chunk():
    return SimpleNamespace(
        choices=[],
        usage=SimpleNamespace(prompt_tokens=120, completion_tokens=80, total_tokens=200),
    )


class LessonStepStreamParserTests(unittest.TestCase):
    def test_extracts_each_complete_step_before_the_json_document_finishes(self):
        lesson = {
            "title": "Streamed lesson",
            "steps": [
                {"say": 'A brace { and quoted text "stay" inside a string.', "draw": {"type": "text", "content": "First"}},
                {"say": "Second explanation.", "draw": {"type": "text", "content": "Second"}},
                {"say": "Third explanation.", "draw": {"type": "text", "content": "Third"}},
            ],
        }
        serialized = json.dumps(lesson, ensure_ascii=False, indent=2)
        parser = _LessonStepStreamParser()
        first_step_end = serialized.index("\n    },", serialized.index('"steps"')) + len("\n    }")
        first = parser.feed(serialized[:first_step_end])
        self.assertEqual(len(first), 1)
        self.assertEqual(first[0]["draw"]["content"], "First")
        second = parser.feed(serialized[first_step_end:])
        self.assertEqual(len(second), 2)
        self.assertTrue(parser.finished)

    def test_parser_handles_arbitrary_token_boundaries(self):
        lesson = {
            "title": "বাংলা পাঠ",
            "steps": [
                {"say": "একটি ধাপ।", "draw": {"type": "text", "content": "A"}},
                {"say": "দ্বিতীয় ধাপ।", "draw": {"type": "text", "content": "B"}},
                {"say": "শেষ ধাপ।", "draw": {"type": "text", "content": "C"}},
            ],
        }
        parser = _LessonStepStreamParser()
        found = []
        for char in json.dumps(lesson, ensure_ascii=False):
            found.extend(parser.feed(char))
        self.assertEqual(len(found), 3)
        self.assertTrue(parser.finished)


class LessonStreamingEngineTests(unittest.TestCase):
    def _engine(self):
        engine = AIEngine.__new__(AIEngine)
        engine.client = object()
        engine.models = ["stream-model"]
        engine._build_prompt = lambda *args, **kwargs: ("system", "prompt")
        return engine

    def test_generate_lesson_emits_a_validated_step_before_stream_completion(self):
        lesson = {
            "title": "A streamed lesson",
            "steps": [
                {"say": "First spoken explanation.", "draw": {"type": "text", "content": "First"}},
                {"say": "Second spoken explanation.", "draw": {"type": "text", "content": "Second"}},
                {"say": "Third spoken explanation.", "draw": {"type": "text", "content": "Third"}},
            ],
        }
        serialized = json.dumps(lesson, ensure_ascii=False, indent=2)
        first_end = serialized.index("\n    },", serialized.index('"steps"')) + len("\n    }")
        emitted = []
        provider_args = {}

        def provider_call(**kwargs):
            provider_args.update(kwargs)

            def chunks():
                yield _chunk(serialized[:first_end])
                self.assertEqual(len(emitted), 1)
                yield _chunk(serialized[first_end:])
                yield _usage_chunk()

            return chunks()

        result = self._engine().generate_lesson(
            "mathematics", "derivatives", provider_call=provider_call,
            on_step=lambda step: emitted.append(step),
        )
        self.assertEqual(len(emitted), 3)
        self.assertEqual(result["title"], "A streamed lesson")
        self.assertEqual(len(result["steps"]), 3)
        self.assertTrue(provider_args["stream"])
        self.assertEqual(provider_args["stream_options"], {"include_usage": True})
        self.assertEqual(emitted[0]["draw"]["content"], "First")

    def test_provider_failure_after_first_visible_step_does_not_start_duplicate_fallback(self):
        lesson = {
            "title": "Incomplete",
            "steps": [
                {"say": "First explanation.", "draw": {"type": "text", "content": "First"}},
                {"say": "Second explanation.", "draw": {"type": "text", "content": "Second"}},
                {"say": "Third explanation.", "draw": {"type": "text", "content": "Third"}},
            ],
        }
        serialized = json.dumps(lesson, ensure_ascii=False, indent=2)
        first_end = serialized.index("\n    },", serialized.index('"steps"')) + len("\n    }")
        calls = []
        emitted = []

        def provider_call(**kwargs):
            calls.append(kwargs["model"])

            def chunks():
                yield _chunk(serialized[:first_end])
                raise OSError("provider stream disconnected")

            return chunks()

        engine = self._engine()
        engine.models = ["first-model", "fallback-model"]
        with self.assertRaises(RuntimeError):
            engine.generate_lesson(
                "mathematics", "derivatives", provider_call=provider_call,
                on_step=lambda step: emitted.append(step),
            )
        self.assertEqual(calls, ["first-model"])
        self.assertEqual(len(emitted), 1)



class LessonStreamingApiTests(unittest.TestCase):

    def test_provider_capacity_lease_covers_the_full_stream_and_usage_is_recorded(self):
        from contextlib import contextmanager
        from api.index import _provider_chat_completion

        events = []

        @contextmanager
        def lease():
            events.append("enter")
            try:
                yield {}
            finally:
                events.append("exit")

        chunks = [_chunk("piece"), _usage_chunk()]
        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=SimpleNamespace(create=lambda **kwargs: iter(chunks))
            )
        )
        with unittest.mock.patch("api.index.provider_request", lease), \
             unittest.mock.patch("api.index.record_provider_usage") as record:
            stream = _provider_chat_completion(
                client, operation="lesson", model="stream-model", stream=True,
                stream_options={"include_usage": True},
            )
            self.assertEqual(events, [])
            received = list(stream)

        self.assertEqual(len(received), 2)
        self.assertEqual(events, ["enter", "exit"])
        record.assert_called_once_with(chunks[-1], "stream-model", "lesson")

    def test_stream_endpoint_emits_meta_steps_then_metadata_only_completion(self):
        steps = [
            {"say": "First spoken explanation.", "draw": {"type": "text", "content": "First"}},
            {"say": "Second spoken explanation.", "draw": {"type": "text", "content": "Second"}},
            {"say": "Third spoken explanation.", "draw": {"type": "text", "content": "Third"}},
        ]
        route = {"subject": "mathematics", "level": "beginner", "language": "Bengali"}

        def fake_generation(payload, token, user, *, on_step=None, on_route=None):
            on_route(route)
            for step in steps:
                on_step(step)
            return {
                "ok": True,
                "route": route,
                "lesson": {"title": "A streamed lesson", "steps": steps},
                "session": None,
            }

        client = TestClient(app)
        with unittest.mock.patch("api.index._ai", return_value=SimpleNamespace(client=object())), \
             unittest.mock.patch("api.index._prepare_stream_step_voice", side_effect=lambda step, language: {**step, "audio": "bXAz", "audio_mime": "audio/mpeg"}), \
             unittest.mock.patch("api.index._enforce_rate_limits"), \
             unittest.mock.patch(
                 "api.index.consume_guest_lesson",
                 return_value={"allowed": True, "limit": 2, "used": 1, "retry_after": 0},
             ), \
             unittest.mock.patch("api.index._create_lesson", side_effect=fake_generation):
            response = client.post(
                "/api/lesson/stream",
                json={"question": "Explain derivatives", "subject": "mathematics"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.headers["content-type"].startswith("text/event-stream"))
        body = response.text
        self.assertLess(body.index("event: meta"), body.index("event: step"))
        self.assertEqual(body.count("event: step"), 3)
        first_step = json.loads(body.split("event: step\n", 1)[1].split("\n", 1)[0].removeprefix("data: "))["step"]
        self.assertEqual(first_step["audio_mime"], "audio/mpeg")
        self.assertEqual(first_step["audio"], "bXAz")
        self.assertLess(body.index("event: step"), body.index("event: done"))
        done_payload = json.loads(body.split("event: done\n", 1)[1].split("\n", 1)[0].removeprefix("data: "))
        self.assertEqual(done_payload["lesson"]["title"], "A streamed lesson")
        self.assertNotIn("steps", done_payload["lesson"])


if __name__ == "__main__":
    unittest.main()

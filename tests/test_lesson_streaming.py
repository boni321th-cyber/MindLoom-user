import json
import unittest
from types import SimpleNamespace

from src.ai_engine import AIEngine, _LessonStepStreamParser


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


if __name__ == "__main__":
    unittest.main()

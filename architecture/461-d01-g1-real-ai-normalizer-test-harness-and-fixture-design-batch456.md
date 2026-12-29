# D-01 G1 Test Fixture Design, Real AIEngine Normalization Integration and Safe API Test Harness — Batch 456

**Document ID:** MINDLOOM-ARCH-461  
**Research batch:** 456  
**Status:** IN_RESEARCH / DRAFT — deterministic test-harness design; no fixtures or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–460  
**Decision:** G1 remains READY FOR OWNER REVIEW; implementation not authorized

---

## 1. Executive result

This batch designs a deterministic harness that exercises the real `AIEngine.generate_lesson` and `AIEngine._normalize` path without a live Groq request.

The key construction is:
- instantiate AIEngine with `__new__` so its real provider client is never created;
- attach a small fake completion client that returns a bounded JSON lesson;
- patch `load_reference` to return an empty string, avoiding knowledge-store reads;
- keep the real `generate_lesson`, prompt construction, local JSON parsing, normalization, sequence validation and output metadata logic;
- use a per-call recording wrapper around the real static normalizer to assert `allow_graph_draw=False`;
- use real TaskPlanner and ExecutionOrchestrator in API integration tests;
- spy on the graph registry handler and fail if it is invoked.

This avoids the common test flaw of mocking `AIEngine.generate_lesson` and thereby bypassing the very normalizer G1 is meant to verify.

No synthetic graph geometry, graph samples or successful graph-engine result is required.

## 2. Exact current AIEngine generation path

At the pinned source baseline:

1. `AIEngine.generate_lesson` validates subject/topic/level and loads local reference if reference is None.
2. It calls `_build_prompt`.
3. It iterates configured models and applies `model_request_options`.
4. It computes a bounded completion budget with `fit_completion_budget`.
5. It calls `client.chat.completions.create`.
6. It rejects truncated output.
7. It parses JSON with `_parse_json`.
8. It calls `self._normalize(parsed)`.
9. If normalization fails, it performs one correction retry with a bounded repair prompt.
10. It verifies local-reference grounding when reference exists.
11. It adds internal generation metadata and returns the lesson.
12. If all attempts fail, it returns a safe failure dict; it never fabricates a lesson.

G1 must thread the new default-false authorization argument through step 8. It must not replace or bypass steps 2–11.

## 3. Deterministic fake completion client

A test-only fake should implement only the interface used by the production method:

```python
from types import SimpleNamespace

class FakeCompletions:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        response = self.responses.pop(0)
        return SimpleNamespace(
            choices=[SimpleNamespace(
                finish_reason=response.get("finish_reason", "stop"),
                message=SimpleNamespace(content=response["content"]),
            )]
        )

class FakeAIClient:
    def __init__(self, responses):
        self.chat = SimpleNamespace(
            completions=FakeCompletions(responses)
        )
```

Rules:
- no HTTP client;
- no network;
- no Groq SDK request;
- no API key;
- no provider quota;
- every call is recorded for assertions;
- the response queue makes retry behavior deterministic;
- an empty queue is a test failure, not an automatic fallback.

## 4. AIEngine construction without provider initialization

Use:

```python
from src.ai_engine import AIEngine

engine = AIEngine.__new__(AIEngine)
engine.client = FakeAIClient([{"content": lesson_json}])
engine.models = ["qwen/qwen3.8-27b"]
```

Then patch:
- `src.ai_engine.load_reference` to return `""`;
- `api.index._ai` to return this engine;
- `api.index.model_token_budgets` to a deterministic valid budget for the selected test model.

Keep the real:
- `AIEngine.generate_lesson`;
- `AIEngine._build_prompt`;
- `AIEngine._parse_json`;
- `AIEngine._normalize`;
- `fit_completion_budget`;
- `model_request_options`.

The selected model name is an existing supported model so the actual model-option branch is exercised. The fake completion client accepts the extra reasoning options as ordinary keyword arguments.

## 5. Valid lesson fixture constraints

The fake model response must satisfy the current lesson contract, otherwise the generation method will retry and may return failure for unrelated reasons.

For an advanced-level fixture:
- four steps satisfy the prompt's requested lower-bound count and the normalizer's minimum of three;
- each step has a non-empty natural-language `say`;
- each step has a draw dict with a supported type;
- each step has exactly one sequence unit in the canonical fixture, matching the actual base prompt's OUTPUT CONTRACT; the normalizer permits 1–4 but the prompt does not request that wider range;
- every unit has non-empty `write`, `pronounce` and `explain`;
- pronounce/explain fields contain no raw math notation;
- joined sequence.write values exactly equal draw.content after whitespace normalization;
- the graph fixture uses a bounded expression such as `x^2`;
- no graph coordinates or sampled points are supplied.

### 5.1 One graph draw plus text draws

The first step may use:
- draw.type = graph;
- expression = x^2;
- content = y = x²;
- sequence.write = y = x²;
- Bengali or English natural-language speech with no raw formula.

The remaining steps use ordinary text draws. This proves that one unauthorized graph draw is downgraded without destroying the rest of the lesson.

### 5.2 No-graph route with model-generated graph

Use the same fake lesson response on a route fixture without graph_expression. The normalizer must still downgrade the model's graph draw because default-deny applies to every API lesson generation. No graph_capability.requested diagnostic should be created because the router did not request a graph.

## 6. Recording the real normalizer argument

To prove the API call reaches the normalizer with false while still using the real implementation, wrap the static method:

```python
original_normalize = AIEngine._normalize
seen_authorizations = []

def recording_normalize(lesson, *, allow_graph_draw=False):
    seen_authorizations.append(allow_graph_draw)
    return original_normalize(
        lesson,
        allow_graph_draw=allow_graph_draw,
    )

with patch.object(
    AIEngine,
    "_normalize",
    staticmethod(recording_normalize),
):
    result = engine.generate_lesson(...)
```

Assertions:
- the recorded list is non-empty;
- every value is exactly False for API generation;
- the resulting first draw has type text;
- the lesson has at least three valid steps;
- the fake completion client was called once for a valid response;
- no graph coordinates or graph samples appear.

Do not patch _normalize to return a hand-built lesson. That would bypass the gate.

## 7. Retry-path fixture

The generation method performs one correction retry when a parsed lesson fails the local contract.

Use a response queue:
1. first response has a deliberately invalid sequence contract (e.g. joined writes do not equal draw.content);
2. second response is valid and contains a graph draw.

Assertions:
- exactly two completion calls;
- correction prompt includes the existing bounded correction instructions;
- both normalization calls receive allow_graph_draw=False;
- second response is normalized to text;
- `_generation_attempts` reports repaired/accepted according to existing behavior;
- no provider exception or network is involved.

Do not create a retry fixture with a synthetic graph-engine execution result.

## 8. Real planner/orchestrator API harness

### 8.1 Route fixture

Graph + arithmetic route:

```python
route = {
    "ok": True,
    "subject": "biology",
    "intent": "calculate",
    "original_question": "Calculate 12 * 3 and explain the curve request",
    "expression": "12 * 3",
    "graph_expression": "x^2",
    "language": "English",
}
```

The route is a deterministic QuestionRouter result fixture. It is not an engine output.

### 8.2 Recording real planner

Subclass the real TaskPlanner:

```python
class RecordingPlanner(TaskPlanner):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seen_route = None

    def plan(self, route):
        self.seen_route = route
        return super().plan(route)
```

Patch `api.index.TaskPlanner` to this subclass. It still runs the real planner.

### 8.3 Recording real orchestrator

Subclass the real ExecutionOrchestrator:

```python
class RecordingOrchestrator(ExecutionOrchestrator):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seen_route = None

    def execute(self, route, plan=None):
        self.seen_route = route
        return super().execute(route, plan=plan)
```

Use a fresh instance for every test.

### 8.4 Graph-handler spy registry

Wrap the real registry:
- delegate list_capabilities to the real registry;
- delegate all non-graph execute calls;
- if execute receives graph_engine, record the call and raise AssertionError.

This preserves real safe_arithmetic execution while proving the public API did not invoke graph_engine.

### 8.5 Required assertions

- original route object remains in the API response and retains graph_expression;
- planner and orchestrator saw the same sanitized object by identity;
- sanitized object has no graph_expression;
- sanitized object retains expression, intent, subject, language and original_question;
- plan includes safe_arithmetic;
- plan excludes graph_engine;
- real arithmetic result is 36;
- graph-handler spy has zero calls;
- engine_execution retains the real arithmetic status;
- graph_capability diagnostic says requested=true/executed=false/UNAVAILABLE;
- successful lesson has visual_status=DEGRADED_TEXT_ONLY;
- graph draw is text in returned lesson.

For graph-only route:
- planner/orchestrator receive sanitized route;
- no non-graph capability executes;
- existing no_matching_capability → handled_by_global_ai_engine compatibility remains;
- graph diagnostic survives.

## 9. API boundary patching matrix

| Boundary | Test strategy | Do not do |
|---|---|---|
| QuestionRouter | patch router class to return deterministic route | do not call live model for route |
| AIEngine | real AIEngine object with fake completion client | do not mock generate_lesson return value in normalizer integration |
| load_reference | patch to empty string | do not read live/user knowledge store |
| TaskPlanner | recording subclass of real planner | do not replace plan with hand-authored fake |
| ExecutionOrchestrator | recording subclass of real orchestrator | do not mock execute in route-consistency test |
| EngineRegistry | spy wrapper around real registry | do not fabricate graph execution result |
| rate limiter | patch only in HTTP endpoint test | do not alter production limits |
| authentication | patch only for authenticated/guest boundary test | do not bypass invalid-token behavior |
| Supabase | patch _sb_request and inspect arguments | do not write to real Supabase |
| provider | fake completion client | do not use GROQ_API_KEY or network |

## 10. Persistence harness

Authenticated success:
- call the real API route or _create_lesson with a test user/token;
- patch _sb_request to return a deterministic session row for learning_sessions and an empty success for activity_events;
- assert saved is true only when session row is returned;
- assert lesson_content equals the returned lesson object exactly;
- assert visual_status is present;
- assert no graph draw/geometry exists.

Guest success:
- no token/user;
- patch _sb_request as a spy;
- assert it is never called.

Assessment projection:
- create a stored lesson fixture containing visual_status;
- call /api/assessment/generate with _rest_rows returning that session;
- use fake assessment AI client;
- inspect the user prompt;
- assert title/steps are included and visual_status/graph_capability metadata are absent.

No real identifiers, credentials or database rows are used.

## 11. Isolation and cleanup

- Patch _ai and _orchestrator at the API module boundary with context managers.
- Use fresh RecordingPlanner, RecordingOrchestrator and registry per test.
- Clear LRU caches only if the test deliberately exercises cached factories; register cleanup immediately.
- Restore _clean_expr and AIEngine._normalize patches in finally/context manager.
- Patch load_reference and model_token_budgets only within the test.
- Do not modify process-wide environment variables unless required; if modified, restore them.
- Do not patch builtins.__import__ in the main runner; use subprocess for missing-import tests.
- Do not reuse fake AI response queues across test methods.
- Do not depend on alphabetical order or shared mutable class attributes.

## 12. Fixture anti-patterns

Reject these test patterns:
- mocking AIEngine.generate_lesson and claiming real normalizer integration;
- mocking both TaskPlanner and ExecutionOrchestrator in a consistency test;
- passing original route to planner and sanitized route to orchestrator;
- asserting graph is not executed only because execution list is empty;
- returning synthetic graph coordinates from a fake handler;
- patching _normalize to return a pre-normalized lesson;
- allowing a model-provided visual_status to pass through;
- using a real Groq client with a test API key;
- writing to a live Supabase project;
- skipping the missing-dependency test because science-core is installed.

## 13. Acceptance checklist

- [ ] Fake completion client exercises real generate_lesson and _normalize.
- [ ] Fake lesson satisfies the actual sequence contract.
- [ ] API passes false into every normalizer call.
- [ ] Invalid first response retry still passes false.
- [ ] Real TaskPlanner and Orchestrator run on one shared sanitized route.
- [ ] Graph handler spy remains uncalled.
- [ ] Real safe_arithmetic capability still executes in mixed request.
- [ ] Graph-only compatibility conversion remains correct.
- [ ] Guest/authenticated persistence seams are isolated.
- [ ] Assessment prompt excludes operational metadata.
- [ ] No live provider, network, database or graph geometry.
- [ ] No source, test, fixture, dependency, CI or deployment change made by this batch.

## 14. Next research batch

**Next Batch 457 — D-01 G1 Test Fixture Contract Validation, Retry/Failure Semantics and API Threadpool Isolation.**

- Verify the fake completion response against the actual prompt/normalizer constraints and all return shapes.
- Define deterministic response queues for invalid JSON, truncated output, correction retry, provider error and success.
- Audit threadpool execution and patch safety for TestClient/API tests.
- Define isolation for concurrent API tests sharing cached factories and rate-limit state.
- Documentation-only; no source, tests, fixtures, dependencies, CI or deployment changes.

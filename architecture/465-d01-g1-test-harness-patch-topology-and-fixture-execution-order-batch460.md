# D-01 G1 Test Harness Architecture, Patch Topology and Fixture Execution Order — Batch 460

**Document ID:** MINDLOOM-ARCH-465  
**Research batch:** 460  
**Status:** IN_RESEARCH / DRAFT — test harness topology; no source/tests/fixtures changed or executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–464  
**Decision:** G1 remains READY FOR OWNER REVIEW; implementation and test changes remain NOT AUTHORIZED

---

## 1. Executive result

This batch defines how the approved G1 test cases should patch the real API without bypassing the behavior being verified or leaking process-global state between tests.

The governing principle is **patch the outermost nondeterministic boundary, keep the behavior under test real, and capture the exact boundary where the assertion is made**.

Required topology:
- real AIEngine.generate_lesson, _build_prompt, _parse_json, _normalize and provider-budget policy;
- fake provider completion transport only;
- empty local reference lookup, not a fake lesson generator;
- deterministic QuestionRouter output for API tests;
- real TaskPlanner and real ExecutionOrchestrator for route/plan tests;
- real non-graph registry execution in mixed arithmetic cases;
- graph handler spy that fails if graph_engine is invoked;
- captured Supabase boundary, never live PostgREST;
- real Starlette run_in_threadpool in the worker-boundary test, with observation wrapper only;
- explicit cache/patch cleanup even after assertion failure.

The patch plan also distinguishes a warm cached object from concurrent cold LRU misses. Python's lru_cache maintains cache coherence across threads but may call the wrapped factory more than once before the first result is cached. The harness must not claim exactly-once singleton construction under cold concurrency.

## 2. Exact API dependency and patch topology

### 2.1 Production lookup points

At the pinned baseline:
- api.index._ai is a module-level lru_cache(maxsize=1) factory returning AIEngine.
- api.index._orchestrator is a module-level lru_cache(maxsize=1) factory returning ExecutionOrchestrator.
- api.index._create_lesson calls _ai(), constructs QuestionRouter(ai), constructs TaskPlanner(), calls _orchestrator(), then calls ai.generate_lesson.
- api.index.create_lesson is async and dispatches _authenticated_user, _enforce_rate_limits and _create_lesson through the imported run_in_threadpool.
- AIEngine.generate_lesson calls load_reference from the src.ai_engine module namespace when reference is None.
- api.index imports model_token_budgets into its own module namespace; _create_lesson resolves that imported binding.
- persistence calls api.index._sb_request.
- subject override checks api.index.get_global_core().subjects.

Therefore patch the name where production code looks it up, not merely the original definition module.

### 2.2 Patch target matrix

| Behavior under test | Patch target | Keep real | Why |
|---|---|---|---|
| Graph validator branches | src.ai_engine._clean_expr | AIEngine._normalize | Control validator outcome while exercising normalizer |
| Normalizer argument recording | AIEngine._normalize via staticmethod wrapper | original normalizer body | Observe authorization argument without replacing logic |
| Provider response | fake engine.client.chat.completions.create | AIEngine.generate_lesson and parse/normalize/budget | No live provider; preserve real generation path |
| Knowledge lookup | src.ai_engine.load_reference -> empty string | prompt and generation | Avoid filesystem/course-note dependence |
| API question route | api.index.QuestionRouter -> deterministic router stub | _create_lesson, planner, orchestrator, generation | Remove model nondeterminism at routing boundary |
| Planner observation | api.index.TaskPlanner -> recording subclass | TaskPlanner.plan | Capture route identity while using real planning |
| Orchestrator observation | api.index._orchestrator -> real recording orchestrator | ExecutionOrchestrator.execute/_validate_plan | Preserve plan validation and real non-graph execution |
| Graph handler non-call | EngineRegistry spy around real registry | real non-graph registry handlers | Prove no graph execution while arithmetic remains real |
| API AI factory | api.index._ai -> test AIEngine | real AIEngine methods | Avoid environment/provider initialization |
| API token budgets | api.index.model_token_budgets -> fixed valid mapping | fit_completion_budget | Deterministic model cap while retaining real prompt-budget calculation |
| Rate limit ordinary path | api.index._enforce_rate_limits -> no-op | endpoint and _create_lesson | Prevent live Supabase RPC in unrelated tests |
| Rate-limit failure | api.index._enforce_rate_limits -> controlled HTTPException | endpoint error handling | Test 429/Retry-After without database |
| Authenticated boundary | api.index._authenticated_user -> deterministic user/token | endpoint and persistence path | No live Supabase auth |
| Persistence | api.index._sb_request -> capture fake | _create_lesson persistence branch | Assert exact request body; no live write |
| Worker dispatch | api.index.run_in_threadpool -> recording wrapper delegating to original | Starlette implementation and sync worker | Compare event-loop caller ID to actual worker ID |
| Selected-subject override | api.index.get_global_core -> real core or narrowly scoped recording proxy | real subject catalogue and planner | Verify subject/payload without a fabricated successful domain result |

Never patch AIEngine.generate_lesson in a test that claims to validate normalizer integration. Never patch TaskPlanner.plan and ExecutionOrchestrator.execute together in a route/plan consistency test.

## 3. Per-test fixture construction

### 3.1 AIEngine without provider initialization

Construct a test AIEngine with __new__, then assign only:
- client = the fake completion client;
- models = an explicit one- or two-model list.

Do not call AIEngine.__init__, because it may construct a live Groq client when an API key is present.

The fake completion object must implement the exact interface used by production:
- chat.completions.create(**kwargs);
- choices[0].finish_reason;
- choices[0].message.content.

Use a response queue for sequential GEN cases. Use a request-keyed map with a lock for concurrent cases. Exhausted/missing responses must fail the test loudly.

### 3.2 Prompt and reference boundary

For direct generation tests:
- call generate_lesson with reference="" so load_reference is not called;
- use subject=math, voice_lang=English, level=advanced, intent=explain;
- pass the canonical G1-ADV-GRAPH-01 response;
- keep _build_prompt, fit_completion_budget and model_request_options real.

For API _create_lesson tests, _create_lesson does not pass a reference argument to generate_lesson. Therefore patch src.ai_engine.load_reference to return "" for the duration of the test. Passing a reference field in LessonRequest is not possible and must not be invented.

### 3.3 Model budget and options

- Patch api.index.model_token_budgets to return a deterministic valid budget for the selected model.
- Keep src.ai_provider_policy.fit_completion_budget real.
- Scope MINDLOOM_GROQ_TPM_BUDGET and MINDLOOM_GROQ_TPM_RESERVE only when a test needs deterministic budget headroom; restore them automatically.
- Use a supported model ID and assert its exact model_request_options.
- Do not assert a fixed provider attempt count when more than one model is configured unless the response sequence defines each model's outcome.

## 4. API route harness topology

### 4.1 Deterministic router stub

The API route test should patch api.index.QuestionRouter with a small deterministic stub that returns a successful route based on the incoming question.

The stub must preserve the exact original_question and provide only route fields required by the case. It must not call the provider or invent engine outputs.

For graph cases:
- include graph_expression only when the test case explicitly requests a graph;
- include expression for mixed arithmetic cases;
- include engine_capability/engine_payload only when the selected-subject case requires it.

For non-graph cases:
- omit graph_expression;
- assert that the original route object is passed through unchanged.

### 4.2 Real planner and orchestrator

For API-002 and API-005:
- use a RecordingPlanner subclass whose plan method records the route and delegates to super().plan(route);
- use a RecordingOrchestrator subclass or instance whose execute method records route/plan and delegates to super().execute(route, plan=plan);
- keep _validate_plan and the actual capability catalogue active;
- use the real safe_arithmetic registry handler for the mixed graph + arithmetic case.

The recording layer must not rewrite route fields, capabilities, plan actions or execution results.

### 4.3 Graph handler spy

Wrap the real EngineRegistry:
- list_capabilities delegates unchanged;
- execute records every capability name;
- graph_engine records the attempted call and raises an assertion failure;
- all non-graph names delegate to the real registry.

Assertions:
- graph_engine call count is exactly zero;
- safe_arithmetic call count is one in the mixed route;
- arithmetic result is computed by the real handler;
- no graph coordinates or graph result are synthesized.

A graph spy must be attached to the registry actually used by the real ExecutionOrchestrator. A separate unused spy is not evidence.

### 4.4 Route identity assertions

For a non-graph route:
- save the route object returned by the deterministic QuestionRouter;
- assert TaskPlanner received that exact object;
- assert ExecutionOrchestrator received that exact object;
- assert the route value is unchanged.

For a graph route:
- after selected-subject override and level assignment, deep-copy the route immediately before planning; this post-override route is the original route returned to the client;
- assert the original route still equals the snapshot;
- assert planner and orchestrator received one identical sanitized copy;
- assert graph_expression is absent from the sanitized copy;
- assert all unrelated route fields remain equal to the original;
- assert the returned route/diagnostic preserves the original graph request as source evidence.

Do not use the same production sanitization helper to construct the expected sanitized route.

### 4.5 Selected subject special case

The selected-subject override uses get_global_core().subjects and may create a domain_query capability with an explicit query payload.

This test is about preservation of the selected subject and exact payload, not proving the subject engine's factual answer. Use one of these safe approaches:
- real GlobalCore with a recording wrapper that delegates only where the test explicitly needs real behavior; or
- real TaskPlanner plus an orchestrator boundary spy that captures the route/plan and returns a controlled non-success outcome before a subject engine can generate a result.

Do not fabricate a successful domain_query result. Keep selected subject, domain_query capability and query payload assertions independent from lesson content.

## 5. Persistence and auth harness topology

### 5.1 Guest path

- Send no Authorization header.
- Patch _enforce_rate_limits only for the ordinary success test.
- Patch _sb_request with a spy that fails if called.
- Use the real _create_lesson and real generation/normalization path.
- Assert lesson returned, no persistence calls, and no session/activity write.

### 5.2 Authenticated path

- Patch _authenticated_user to return a deterministic test user and token.
- Patch _sb_request to capture path, method, body, service flag and prefer header.
- Return a deterministic learning_sessions representation for the first write.
- Capture the activity_events call separately.
- Assert saved is true only when the session representation exists.
- Assert lesson_content is exactly the lesson object returned to the client.
- Assert no graph geometry/coordinates or provider diagnostic metadata are persisted.

### 5.3 Failure variants

- Empty session representation: saved=false.
- _sb_request raises: route follows the current safe API error behavior; no false saved=true.
- Invalid Authorization header: 401 before _create_lesson; no guest fallback.
- Rate limit raises 429 with Retry-After before _create_lesson and before provider call.

Never rely on ambient MINDLOOM_RATE_LIMIT_MODE or Supabase environment variables. Never call live auth, PostgREST or the rate-limit RPC.

## 6. Cache and cleanup protocol

### 6.1 Original cache functions

Before patching API factories:
1. retain references to original api.index._ai and api.index._orchestrator decorated functions;
2. call cache_clear() on each original function;
3. register cache_clear() as cleanup for each original reference;
4. patch or wrap the module-level names;
5. ensure patches restore before the final cache_clear callbacks run.

Python unittest.TestCase.addCleanup executes registered callbacks in reverse order and still runs cleanups when setUp fails. Use this LIFO behavior deliberately.

### 6.2 ExitStack order

Recommended per-test setup:
- create ExitStack and retain references to the original decorated factory functions;
- clear original caches before installing replacements;
- register the original cache_clear callbacks first;
- register ExitStack.close after those callbacks, so LIFO cleanup restores patches first and clears the original caches second;
- only then enter patches through ExitStack.enter_context;
- keep every patch scoped to one test instance.

The ExitStack cleanup is registered before the first patch is entered, so even a later setUp failure restores every patch already installed. Because unittest cleanups run in reverse registration order, the stack must be registered after the cache-clear callbacks to obtain the required restore-then-clear sequence.

Do not patch api.index globals at module import time or in setUpModule. Do not depend on alphabetic test order or a previous test's cleanup.

### 6.3 Cold versus warm LRU cache

The API factories use functools.lru_cache(maxsize=1). The Python contract states:
- cache data structures remain coherent under concurrent access;
- the wrapped function may still execute more than once if simultaneous calls arrive before the first result is cached.

Therefore:
- warm-cache concurrency tests should prewarm the real decorated factory before launching requests;
- if patching constructors, patch api.index.AIEngine / ExecutionOrchestrator, clear the original cache, then call the original factory once to populate it;
- do not assert one constructor invocation under simultaneous cold misses;
- cold factory duplication is a separate lifecycle/performance concern, not a G1 graph-policy failure;
- restore constructors and clear original caches after the test.

The test must not accidentally patch api.index._ai itself when the purpose is to exercise the original LRU cache.

## 7. Threadpool observation and cancellation cleanup

### 7.1 Worker observation wrapper

Retain the original imported Starlette run_in_threadpool function. A wrapper should:
1. capture threading.get_ident() on the caller/event-loop thread;
2. wrap the submitted sync callable to capture worker thread ID;
3. call the original run_in_threadpool with that wrapped callable;
4. return the actual function result;
5. record function identity and IDs under a lock.

Assert worker ID differs from the caller ID for _create_lesson. Do not compare only with the unittest main thread.

Patch run_in_threadpool only in the worker-boundary case; do not globally replace it for unrelated API tests.

### 7.2 Concurrency harness

For the two-request isolation test:
- use unittest.IsolatedAsyncioTestCase;
- use HTTPX AsyncClient with ASGITransport against the existing app;
- the pinned api.index.py has no startup/shutdown/lifespan hooks, so no lifespan manager is required for this source baseline;
- issue two distinct request questions with unique correlation tokens;
- prewarm the real _ai and _orchestrator LRU factories with test constructors, then use the cached objects;
- use a request-keyed fake response map protected by threading.Lock;
- use a thread-safe registry spy and thread-safe call ledger;
- if a barrier is needed, raise the AnyIO default limiter to at least two only within the test and restore its previous value in finally;
- use a bounded timeout and always release blocked workers/barriers in cleanup.

Do not assume the upstream default worker-token count is the deployed project value. The test records the observed value only.

### 7.3 Cancellation

The current API has no request deadline or cooperative cancellation token for the synchronous generation call. A client timeout must not be described as proof that the worker stopped.

Any test that deliberately blocks a worker must:
- own the blocking Event;
- set the release Event in finally;
- join/wait for completion with a bounded timeout;
- fail if the worker remains active;
- avoid leaving background threads after the test.

No cancellation semantics are added by G1.

## 8. Test class and execution organization

Recommended classes in the new test_api_graph_fail_closed.py module:

| Test class | Cases | Setup |
|---|---|---|
| LessonGenerationFixtureTests | GEN-001–012 | per-test AIEngine.__new__, fake completion queue, real generation methods |
| LessonGraphApiRouteTests | API-001–009, API-011–018, API-021 | deterministic router, real planner/orchestrator, graph spy |
| LessonGraphPersistenceTests | API-010, PERSIST-001–008 | auth and _sb_request capture |
| LessonGraphThreadpoolTests | CONC-001, CONC-005/006 | real run_in_threadpool plus caller/worker recorder |
| LessonGraphConcurrencyTests | CONC-002–004 | async ASGI client, prewarmed factories, keyed thread-safe fake |

Normalizer NRM cases remain in tests/test_lesson_graph_normalization_safety.py. Assessment projection remains in tests/test_assessment_generation_limits.py.

Each method must be independently runnable. Shared setup helpers may construct fakes but must not hold mutable cross-test state. If subTest is used, each subcase must emit its canonical case ID in the assertion message.

## 9. Exact execution order (review sequence, not test dependency)

The recommended focused command order after implementation approval is:

1. NRM normalizer tests;
2. GEN generation/retry tests;
3. API route-copy and planner/orchestrator tests;
4. graph handler non-invocation and mixed arithmetic tests;
5. auth/rate-limit and persistence tests;
6. threadpool boundary tests;
7. concurrent request/cache tests;
8. assessment metadata projection test;
9. unchanged adjacent regressions;
10. full python -m unittest discover -s tests -v.

This order improves diagnosis. It does not authorize tests to depend on another test having run first. Full discovery must still pass from a clean process.

## 10. Test import/discovery preflight

Static source review confirms:
- the proposed API module path matches unittest discovery's test_*.py pattern;
- all test methods must be inside unittest.TestCase subclasses;
- IsolatedAsyncioTestCase is part of unittest and does not require pytest;
- HTTPX AsyncClient/ASGITransport is already used by the FastAPI async-testing guidance; the core CI workflow explicitly installs httpx;
- no startup/lifespan hook exists in the pinned api.index.py;
- no new dependency or workflow change is required by this design.

The import/discovery preflight is not executed in this batch. No test file exists yet.

## 11. Failure cleanup matrix

| Failure point | Required cleanup |
|---|---|
| Assertion during normalizer test | validator patch exits; no shared fixture mutated |
| Provider fake raises | response fake remains local; AIEngine object discarded |
| API assertion fails | ExitStack restores QuestionRouter/factories/rate limiter/persistence patches |
| setUp fails after first patch | addCleanup closes ExitStack |
| Auth assertion fails | _authenticated_user patch restored; no live request made |
| Persistence assertion fails | _sb_request patch restored; captured bodies discarded |
| Threadpool assertion fails | wrapper patch restored; worker completion awaited |
| Concurrency barrier timeout | release event/barrier in finally; await requests; restore AnyIO limiter |
| Cache assertion fails | restore constructor patches, then clear original LRU caches |
| Environment assertion fails | patch.dict exits and restores original environment |

A test cleanup failure is itself a test failure and must be visible in unittest output. Do not suppress cleanup exceptions.

## 12. Risks and decisions

- The API route helper is synchronous and run in a worker thread; test patches to module globals are process-wide, so concurrent execution of patching tests is unsafe. Keep unittest cases serial within the module.
- A warm LRU cache can share one AIEngine instance across concurrent requests. The fake completion transport must therefore be thread-safe.
- A cold LRU miss may construct more than one object under concurrent first calls; this is Python's documented cache behavior, not a MindLoom-specific guarantee.
- The selected-subject test must not fabricate a successful subject-engine result merely to inspect payload preservation.
- The HTTPX async client test must not be confused with a live network test; ASGITransport invokes the app in-process.
- No test may use the real Groq client, Supabase, network or user account.
- No production concurrency limit, timeout, cache lifecycle or cancellation behavior is changed.

## 13. External runtime references

- Python functools.lru_cache: https://docs.python.org/3.12/library/functools.html — cache thread-safety does not guarantee single-flight factory execution during simultaneous cold misses.
- Python unittest cleanup: https://docs.python.org/3.12/library/unittest.html — addCleanup callbacks run LIFO and still run if setUp fails.
- FastAPI async tests: https://fastapi.tiangolo.com/advanced/async-tests/ — HTTPX AsyncClient/ASGITransport pattern for async application tests.
- Starlette thread pool: https://www.starlette.io/threadpool/ — run_in_threadpool uses AnyIO worker threads and a shared capacity limiter.
- AnyIO threads: https://anyio.readthedocs.io/en/stable/threads.html — cancellation shielding and worker-thread behavior.

## 14. Next research batch

**Next Batch 461 — D-01 G1 Source-to-Test Call Graph, Patch Interaction Audit and Hidden Bypass Closure.**

- Trace each canonical case through the exact API/AIEngine functions and patch target bindings.
- Check that no test patch accidentally bypasses the normalizer, planner, orchestrator, registry or persistence code it claims to exercise.
- Audit cross-test interactions, import-time module state, LRU cache restoration and concurrent test isolation.
- Reconcile selected-subject and persistence paths against the approved source diff.
- Documentation-only; no source, tests, fixtures, dependencies, CI or deployment changes.

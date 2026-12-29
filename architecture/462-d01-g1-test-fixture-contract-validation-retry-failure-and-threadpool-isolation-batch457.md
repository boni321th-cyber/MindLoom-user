# D-01 G1 Test Fixture Contract Validation, Retry/Failure Semantics and API Threadpool Isolation — Batch 457

**Document ID:** MINDLOOM-ARCH-462  
**Research batch:** 457  
**Status:** IN_RESEARCH / DRAFT — source-verified test protocol; no fixtures/tests implemented or executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–461  
**Decision:** G1 remains READY FOR OWNER REVIEW; implementation and test changes are NOT AUTHORIZED

---

## 1. Executive result

This batch verifies the proposed G1 test harness against the exact pinned implementation, and separates three different contracts that must not be conflated:

1. **Lesson content contract:** what the actual prompt and AIEngine normalizer accept.
2. **Provider/retry contract:** how one model response is accepted, corrected, rejected, or followed by another model.
3. **API execution contract:** how the async endpoint dispatches synchronous generation to worker threads and how process-shared factories affect tests.

The source audit confirms four important constraints:

- Advanced lessons are prompted to contain exactly four steps, while the normalizer independently accepts 3–14 valid steps.
- The base prompt requires exactly one sequence unit per step; the correction prompt asks for 1–3; the normalizer accepts 1–4. The canonical retry fixture must use exactly one unit. Separate normalizer boundary tests cover 2, 3 and 4.
- A response with finish_reason="length" does not receive the same-model correction retry. It is rejected for that model and the loop proceeds to the next model.
- The public API dispatches the synchronous _create_lesson function through Starlette run_in_threadpool. The _ai and _orchestrator factories are process-module LRU-cached singletons unless tests replace them.

These findings narrow the harness. They do not prove G1 behavior, because the pinned baseline still has the old _normalize(lesson) signature and no default-deny authorization parameter. G1-A must be implemented and separately approved before the future authorization assertions can run.

## 2. Pinned source evidence

| Source | Pinned blob SHA | Relevant location | Verified fact |
|---|---|---:|---|
| src/ai_engine.py | 70a6e7adb727831abadb1bfc74843815a259e15f | 504 | _normalize(lesson), graph validation and sequence contract |
| src/ai_engine.py | same | 688 | generate_lesson model loop, correction retry, result/failure metadata |
| src/ai_provider_policy.py | 8c9631993a3a102f860523bd0b21be08ecfae816 | 69–132 | per-model output budgets, fit_completion_budget and model options |
| api/index.py | 418c4da1f63e35c30fdbff17db2b27f409cc2ca1 | 46–57 | _ai and _orchestrator LRU-cached factories |
| api/index.py | same | 196–212 | synchronous rate-limit enforcement |
| api/index.py | same | 244 onward | synchronous _create_lesson pipeline |
| api/index.py | same | 353–370 | async POST /api/lesson and threadpool dispatch |
| src/engines/task_planner.py | c0eaedb5f42f33ab292735fbf6defce3f5169e42 | 11–14 | planner is stateless per call |
| src/engines/execution_orchestrator.py | 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124 | 9, 88 onward | orchestrator owns registry/validator and executes validated plan |
| src/api_rate_limit.py | 0bcbeec1a4238a99872aa4a886065e03fe6c8055 | 29–42 | rate-limit mode and guest/user limits |

Current baseline test evidence inspected:
- tests/test_lesson_graph_normalization_safety.py (blob ec259c60cec9eca83d146ad358d742d26296c3f8): four direct normalizer tests; no API, provider retry or threadpool coverage.
- tests/test_vercel_api.py (blob b998a84850a28334ef4d3602b19860d061382d97): synchronous TestClient smoke tests.
- tests/test_vercel_entrypoint.py (blob 856b61db435d39b2ed41c09d6b00807cd3848b64): app import and route-registration checks.
- tests/test_execution_plan_binding.py and tests/test_engine_registry.py cover planner/orchestrator behavior directly, not the complete HTTP-to-worker-thread path.

No test command was run in this batch.

## 3. Exact lesson fixture contract

### 3.1 Prompt versus normalizer

The advanced level maps to _STEP_RANGE["advanced"] = (4, 6); _level_rules uses the lower bound, so the prompt requests exactly four steps.

The normalizer:
- skips malformed steps rather than rejecting the entire list immediately;
- requires at least three surviving steps;
- caps output at fourteen steps, retaining the last step when truncating;
- accepts 1–4 sequence units per step;
- requires write length <=120 characters;
- requires pronounce length <=240 characters;
- requires explain length <=360 characters;
- rejects raw math notation in say, pronounce and explain;
- requires whitespace-normalized concatenated sequence.write to equal draw.content;
- retains only title, steps, optional kind and source fields in normalized content.

Therefore a reliable advanced fixture should contain exactly four valid steps. Do not rely on the normalizer's three-step minimum to satisfy a prompt that explicitly requests four.

### 3.2 Correction prompt inconsistency

The actual base prompt's OUTPUT CONTRACT says exactly 1 ordered board unit per step. The correction prompt instead says 1–3 sequence units, while the normalizer accepts 1–4. This is a three-way source-level contract mismatch, not merely a difference between the correction prompt and normalizer.

**Canonical fixture rule:** use exactly 1 sequence unit per step. This matches the base prompt and remains valid under the correction prompt and normalizer. Separate boundary cases may prove that the normalizer accepts 2, 3 and 4 units, but they must not be used as the canonical generation/retry fixture.

Future source work may reconcile the prompt text, but that change is outside this research permission and must be independently approved.

### 3.3 Fixture construction rules

The canonical four-step fixture must:
- contain exactly four step objects;
- give each step a non-empty say sentence without raw equation notation;
- use one supported draw type per step;
- use exactly 1 sequence unit per step in the canonical fixture;
- keep every write non-empty and <=120 characters;
- keep pronounce non-empty and <=240 characters;
- keep explain non-empty and <=360 characters;
- avoid raw math notation in pronounce/explain;
- concatenate write fields to reproduce draw.content after whitespace normalization;
- use a graph expression accepted by the pinned graph expression cleaner when testing graph downgrade;
- avoid model-supplied authorization or operational status metadata.

A graph draw may use the already exercised expression x**2 from the current graph normalization test. Its spoken fields must verbalize the formula naturally; board write text may contain the mathematical notation because the normalizer checks spoken fields separately.

### 3.4 Source and reference behavior

For a provider-free lesson test:
- pass reference="" explicitly, not None;
- this prevents generate_lesson from calling load_reference;
- do not use a real knowledge directory;
- do not claim source grounding.

When a separate grounding test is required, pass a fixed local string and construct source quotes that are exact substrings. Test _verify_grounded separately from the graph authorization behavior so that a grounding rejection cannot be mistaken for a graph gate failure.

## 4. Fake completion client contract

The production call uses only:
- client.chat.completions.create(**kwargs);
- response.choices[0].finish_reason;
- response.choices[0].message.content.

A test double should implement precisely this minimum interface. It must not import the Groq SDK or make HTTP requests.

Each call receipt should capture:
- model;
- exact message roles and bounded prompt text;
- temperature;
- max_completion_tokens;
- model-specific reasoning options;
- response index / correlation key;
- worker thread identifier when used in concurrency tests.

The response object can be a SimpleNamespace-compatible object with choices[0].finish_reason and choices[0].message.content. Missing responses must raise a test failure; never fabricate a default valid response.

### 4.1 Model option assertions

The current policy returns:
- openai/gpt-oss-120b and openai/gpt-oss-20b: include_reasoning=False;
- qwen/qwen3.8-27b: reasoning_format="hidden", reasoning_effort="medium".

Use a supported model name in the fixture and assert the exact options. Do not assume that an arbitrary model name follows a supported provider branch.

### 4.2 Budget determinism

The real fit_completion_budget estimates prompt tokens as ceil(character_count / 2.5), subtracts configured reserve from the TPM budget and returns zero when fewer than 256 completion tokens remain.

The model budget is separately bounded to 256–8192 in generate_lesson, and current per-model hard ceilings are defined in ai_provider_policy.py.

Keep the real budget function in integration tests. Make its environment inputs deterministic with a scoped environment patch, or choose a prompt/budget combination that is safely within the pinned defaults. Do not replace the budget calculation with a fabricated fixed return value in the real generation test.

The API helper calls model_token_budgets(level); patch only api.index.model_token_budgets to a deterministic mapping for the chosen model. This keeps the production function call boundary explicit without depending on ambient deployment overrides.

## 5. Exact retry and failure state machine

### 5.1 Current source behavior

For each model:
1. Skip it if present in blocked_models.
2. Reject an invalid configured output budget before making a provider call.
3. Compute a safe completion budget; skip if below 256.
4. Make a completion call.
5. If finish_reason is "length", set output_truncated and break the two-round loop immediately.
6. Otherwise parse JSON using full-response parsing, then a bounded first-"{" to last-"}" fallback.
7. Normalize the parsed lesson.
8. If parsing/normalization fails in correction round zero, send one correction prompt and try again.
9. If the second round still fails, reject that model and continue to the next model.
10. If normalization succeeds after a first failure, append a repaired attempt.
11. If a reference exists, perform grounding checks; reject the model on grounding failure.
12. Append accepted and return the lesson.
13. Provider exceptions are classified and recorded, then the next model is attempted.

There is no unbounded retry loop. The maximum is two completion calls per model, except a truncated first response stops after one call for that model.

### 5.2 Deterministic response matrix

| Case | Response sequence | Expected provider calls | Expected result |
|---|---|---:|---|
| R01 First-pass success | valid JSON + valid lesson | 1 | accepted lesson; no repaired entry |
| R02 Invalid JSON then correction success | malformed JSON, valid JSON | 2 | repaired then accepted |
| R03 Valid JSON but invalid lesson then correction success | sequence mismatch, valid lesson | 2 | repaired then accepted |
| R04 Invalid JSON twice | malformed JSON, malformed JSON | 2 | model rejected: invalid_json; next model may run |
| R05 Invalid lesson twice | invalid sequence, invalid sequence | 2 | model rejected: invalid_lesson_or_sequence_contract |
| R06 Truncated output | finish_reason="length" | 1 for that model | rejected: output_truncated; no same-model correction |
| R07 Provider exception then next-model success | provider exception, valid response | 2 across two models | first model error, second accepted |
| R08 Provider exception for all models | one exception per model | number of configured models | failure dict; no synthetic lesson |
| R09 Invalid configured model budget | no response | 0 for rejected model | rejected: invalid_model_token_budget |
| R10 Prompt budget too small | no response | 0 for skipped model | skipped: prompt_exceeds_safe_tpm_budget |
| R11 Grounding rejection then fallback | valid but unsupported lesson, valid grounded lesson | at least 2 across models | first rejected, next accepted |
| R12 No provider client | no response | 0 | safe generation_failed response |

A model may have a second provider call after invalid JSON/contract failure only when correction round zero completes and a safe retry budget remains. If the correction prompt no longer fits the budget, no second call occurs.

### 5.3 Attempt receipt assertions

When include_diagnostics=True, assert:
- model order;
- one entry per skipped/rejected/error/repaired/accepted transition;
- exact status/reason values;
- retry call count;
- no raw secret or full unredacted provider exception is returned.

On success, the key is _generation_attempts. On failure, the key is generation_attempts. The API removes _generation_attempts before returning/persisting a successful lesson and emits only a bounded diagnostic summary on generation failure.

Do not assert a fixed number of model attempts unless the fixture explicitly configures the model list and budget map.

### 5.4 API failure shape

The API helper returns a lesson_generation failure object when the generated result is not a dict with at least three steps. It retains route, plan and engine_execution for diagnosis, but provider detail is server-log-only.

The async route:
- propagates HTTPException unchanged;
- wraps other _create_lesson exceptions as HTTP 503 with the exception class name only;
- does not include arbitrary exception text in the response.

Tests must distinguish:
- AIEngine's structured generation failure;
- _create_lesson's lesson_generation failure envelope;
- route-level unexpected exception converted to HTTP 503;
- rate-limit HTTPException, which occurs before the try block around _create_lesson.

## 6. API threadpool and shared-object behavior

### 6.1 Source-proven dispatch

POST /api/lesson is async. It calls run_in_threadpool for:
- _authenticated_user when an Authorization header is present;
- _enforce_rate_limits for guest or authenticated requests;
- _create_lesson for the synchronous routing/planning/execution/generation/persistence pipeline.

The main _create_lesson body is synchronous. It creates a QuestionRouter per call and a TaskPlanner per call, but obtains the AIEngine through _ai() and the ExecutionOrchestrator through _orchestrator().

Both _ai and _orchestrator are decorated with lru_cache(maxsize=1). After a cache entry is populated, callers normally reuse that process-local object; they are not request-scoped dependencies. However, functools.lru_cache is thread-safe for cache coherence, not single-flight initialization: concurrent first misses may call the wrapped factory more than once before a result is cached. Therefore, do not claim exactly one constructor call during a cold concurrent start.

### 6.2 Implications for tests

- Never assume a new AIEngine or orchestrator is constructed for every request after the cache is warm.
- Do not assume a cold concurrent cache miss constructs exactly one object; the Python lru_cache contract permits duplicate underlying calls before the first result is cached.
- A mutable list-backed response queue shared by concurrent requests is unsafe: calls can consume each other's responses.
- A fake client used in concurrent tests must be keyed by request correlation data and protect its call log/response map with a lock. Prewarm the intended shared object when testing shared-instance behavior; treat cold-factory duplication as a separate lifecycle concern.
- A fresh orchestrator per test request is acceptable through a patched factory; otherwise any recording state must be synchronized and reset.
- Test patches to module globals are process-wide. Do not run tests that patch api.index._ai, _orchestrator, QuestionRouter or run_in_threadpool in parallel with other tests.
- Clear the original LRU caches before and after patched tests, using references to the original decorated functions. Do not call cache_clear on a MagicMock replacement.
- Use context managers/ExitStack and guaranteed cleanup. No fixture may leave the API module patched after the test.

### 6.3 Proving the worker boundary

A focused test may wrap the original api.index.run_in_threadpool with a recording wrapper:
- record the caller/event-loop thread ID;
- wrap the submitted synchronous function to record the worker thread ID;
- invoke the original run_in_threadpool with the wrapped function;
- assert the worker ID differs from the caller ID;
- assert the expected sync boundary (_enforce_rate_limits or _create_lesson) was dispatched.

Do not merely compare a worker thread with the unittest main thread; the ASGI event loop itself may already be running on a separate portal thread. The correct comparison is the run_in_threadpool caller thread versus the function's worker thread.

### 6.4 Concurrent request isolation test

Use two distinct requests with unique correlation tokens and one shared fake completion client. The fake client maps each prompt/request token to its own valid lesson response. Protect lookup and call receipts with a threading.Lock.

The test should:
- use the same ASGI application and process-local cached factory behavior;
- patch QuestionRouter to return a deterministic route derived from each request's question;
- patch rate-limit enforcement to a no-op only inside the test;
- use real TaskPlanner and ExecutionOrchestrator;
- return a fresh orchestrator per request or use a thread-safe registry spy;
- issue two requests concurrently through an async HTTPX client/ASGITransport or another concurrency-safe ASGI harness;
- assert each response contains the matching request's lesson;
- assert no response queue cross-consumption, shared mutable result or route contamination;
- assert both requests finish within a bounded timeout.

A barrier may be used to prove overlapping completion calls only if the test explicitly gives the AnyIO limiter enough capacity and restores the original value in a finally block. Do not hard-code the default worker count or assume it is 40.

### 6.5 Rate limiter isolation

The default rate-limit mode is enforce. Lesson endpoint tests that do not explicitly patch _enforce_rate_limits can reach the Supabase service-role RPC path. A test must never rely on ambient deployment configuration to disable the rate limiter.

For endpoint tests:
- patch _enforce_rate_limits to a no-op for ordinary behavior tests;
- separately test a 429 HTTPException and Retry-After propagation;
- separately test a store failure under enforce and fail_open policy if those behaviors are in scope;
- never call a live Supabase rate-limit RPC.

Guest requests must not call _authenticated_user or persistence. Authenticated tests must patch auth and PostgREST boundaries; no live account or database.

## 7. Cancellation, timeout and worker lifetime

Starlette documents that its threadpool uses anyio.to_thread.run_sync. AnyIO documents that worker calls are shielded from cancellation by default unless abandon_on_cancel is enabled; abandoning a wait does not terminate the underlying thread.

The current API passes a synchronous _create_lesson function to run_in_threadpool and has no request-scoped deadline or cooperative cancellation token in this source path.

Consequences:
- client timeout/disconnect must not be represented as proof that the synchronous provider call stopped;
- cancelling the awaiting request does not safely kill an already-running Python worker thread;
- a bounded test must release any blocked worker in cleanup even when the caller times out;
- do not add cancellation or timeout behavior to G1 without separate design approval;
- a future production deadline must be paired with provider-level timeout and explicit safe handling of late completion, not merely cancellation of the awaiter.

No test should intentionally leave a worker thread blocked after assertion failure.

## 8. Thread capacity and runtime version policy

Starlette's current documentation describes a default 40-token AnyIO worker limiter, shared with other AnyIO-based synchronous work. AnyIO documentation explains that the limiter controls concurrent worker calls and that changing the token count can affect memory and throughput.

However, this repository declares broad lower-bound FastAPI dependencies and does not pin Starlette/AnyIO versions in requirements.txt. Therefore:
- 40 is a current upstream documented default, not a proven deployed MindLoom value;
- do not assert the production thread limit equals 40;
- capture installed FastAPI, Starlette, AnyIO, HTTPX and Python versions in any future execution receipt;
- measure the actual current_default_thread_limiter().total_tokens in the test/runtime environment;
- do not increase production worker capacity as part of G1.

## 9. Required test isolation matrix

| Shared or external boundary | Required control | Evidence |
|---|---|---|
| api.index._ai LRU factory | replace in scoped patch; clear original cache before/after | no live Groq client; request-specific fake |
| api.index._orchestrator LRU factory | fresh real orchestrator or synchronized spy | no cross-test execution state |
| QuestionRouter | deterministic per-request stub for API gate tests | route values are known and correlated |
| TaskPlanner | real implementation | same sanitized route used |
| ExecutionOrchestrator | real implementation | route/plan binding still checked |
| EngineRegistry | real registry with graph-call spy/delegation | no graph handler invocation; safe arithmetic still works |
| api.index.run_in_threadpool | preserve original; wrap only for thread identity proof | sync work runs off event-loop thread |
| api.index._enforce_rate_limits | patch only for ordinary endpoint tests | no external Supabase RPC |
| api.index._authenticated_user | patch only for authenticated test case | no live auth request |
| api.index._sb_request | patch for persistence assertions | no real database writes |
| load_reference | pass reference="" or patch exact symbol | no filesystem knowledge lookup |
| fit_completion_budget | keep real; scope environment inputs | true budget path exercised |
| model_token_budgets | patch API-imported function to deterministic map | stable model output cap |
| fake completion response map | keyed by request; lock | concurrent response isolation |
| process environment | scoped patch and automatic restoration | no cross-test leakage |

## 10. Test case groups and acceptance

### G1-FX — fixture contract
- [ ] exactly four advanced steps;
- [ ] exactly 1 sequence unit in canonical fixture;
- [ ] separate boundary case for four units accepted by normalizer;
- [ ] write concatenation equals draw.content after whitespace normalization;
- [ ] say/pronounce/explain obey raw-math rules;
- [ ] each field length is within actual bounds;
- [ ] graph expression is accepted by the pinned cleaner before authorization downgrade;
- [ ] empty reference bypasses knowledge-store I/O;
- [ ] no model-controlled status or authorization metadata survives normalization.

### G1-RT — retry/failure
- [ ] first-pass success is one call;
- [ ] invalid JSON → correction success is two calls;
- [ ] invalid sequence → correction success is two calls;
- [ ] second invalid response rejects model;
- [ ] truncated output does not trigger same-model correction;
- [ ] provider exception falls through to next configured model;
- [ ] all provider failures return structured failure, never a synthetic lesson;
- [ ] invalid output budget and insufficient prompt budget cause zero provider calls;
- [ ] grounding rejection is separate from graph authorization;
- [ ] attempt receipts contain exact status/reason sequence and no secrets.

### G1-API — HTTP and worker
- [ ] guest request performs no authentication lookup or database write;
- [ ] authenticated request uses mocked auth/persistence boundaries;
- [ ] rate limiter is patched or explicitly asserted; never calls live Supabase;
- [ ] sync _create_lesson is dispatched from the async endpoint to a worker thread;
- [ ] unexpected worker exception becomes safe HTTP 503;
- [ ] HTTPException and 429 Retry-After behavior are preserved;
- [ ] real planner/orchestrator receive the same sanitized route;
- [ ] graph handler remains uncalled; safe arithmetic still executes in mixed case;
- [ ] assessment prompt projection is tested separately.

### G1-CONC — shared-state/concurrency
- [ ] two concurrent requests cannot consume each other's fake responses;
- [ ] request IDs/route payloads/results remain paired;
- [ ] no unsynchronized test spy list or response queue;
- [ ] cache state is restored after tests;
- [ ] global module patches are not run in parallel with other patching tests;
- [ ] bounded timeout and cleanup leave no worker thread blocked.

These are design acceptance criteria. None has been executed.

## 11. Corrections to Batch 456 harness design

1. Canonical retry fixtures use no more than three sequence units because the correction prompt says 1–3, even though the normalizer and base prompt permit four.
2. Truncated output is a one-call rejection for the current model, not an ordinary correction retry.
3. The baseline _normalize signature does not accept allow_graph_draw. The recording wrapper with that keyword is a post-G1-A test and cannot be run against the pinned baseline.
4. API route tests must account for _ai and _orchestrator being cached process-level objects.
5. Concurrency tests must not share a FIFO response list across requests.
6. A comparison against the unittest main thread alone does not prove run_in_threadpool dispatched away from the ASGI event loop; capture the caller thread inside the wrapper.
7. The API rate limiter defaults to enforce and calls Supabase. Patch it explicitly in tests that are not testing the limiter.
8. No cancellation test may claim that cancelling the awaiter terminates the underlying synchronous worker.

These corrections refine the earlier design; they do not authorize implementation.

## 12. External runtime references

- Starlette, Thread Pool: https://www.starlette.io/threadpool/ — documents run_in_threadpool's AnyIO worker usage, shared token limiter and current default capacity.
- AnyIO, Working with Threads: https://anyio.readthedocs.io/en/stable/threads.html — documents worker execution, cancellation shielding, context propagation and capacity limiter behavior.
- AnyIO, API: https://anyio.readthedocs.io/en/stable/api.html — documents run_sync parameters including abandon_on_cancel and limiter.
- FastAPI, Async Tests: https://fastapi.tiangolo.com/advanced/async-tests/ — documents HTTPX AsyncClient/ASGITransport for async application tests and limitations of synchronous TestClient in async test functions.
- FastAPI, TestClient: https://fastapi.tiangolo.com/reference/testclient/ — documents the synchronous in-process TestClient API.

External defaults are not substituted for the repository's runtime dependency versions. The project must record the installed versions during execution.

## 13. Open questions and risks

- Should the correction prompt be changed to 1–4 to match the base prompt/normalizer, or should the base prompt be narrowed to 1–3? This is an owner/product-quality decision and outside this batch.
- Should AIEngine's synchronous provider call have an explicit request timeout? This is separate operational design; G1 does not add one.
- Does the deployed Vercel runtime use the same AnyIO/Starlette versions as CI? Not established by source inspection.
- Is the shared Groq client safe for concurrent calls under the installed SDK version? This requires pinned-version evidence or a controlled concurrency test; no assumption is made.
- Is the process-local lru_cache behavior acceptable for all serverless worker lifetimes? This batch records the behavior but does not redesign service lifecycle.
- No production thread limit, cancellation guarantee, provider concurrency ceiling or latency SLO is approved.

## 14. Next research batch

**Next Batch 458 — D-01 G1 Test-to-Requirement Traceability, Exact Case IDs and Independent Assertion Oracles.**

- Convert the approved design requirements G1-01–20, BC/FI/SEC controls and fixture/retry/threadpool cases into one deduplicated traceability matrix.
- Define one primary assertion oracle per requirement and secondary regression assertions.
- Identify tests that must exercise real AIEngine, real TaskPlanner/ExecutionOrchestrator, API boundary and isolated subprocesses.
- Reconcile the matrix with the exact unittest discovery command and existing test module collection.
- Documentation-only; no source, tests, fixtures, dependencies, CI or deployment changes.

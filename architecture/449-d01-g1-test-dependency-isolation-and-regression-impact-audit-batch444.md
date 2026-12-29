# D-01 G1 Fail-Closed Test Dependency Graph, Isolation Matrix and Regression Impact Audit — Batch 444

**Document ID:** MINDLOOM-ARCH-449  
**Research batch:** 444  
**Status:** IN_RESEARCH / DRAFT — test dependency and isolation plan; no implementation or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 431–448  
**Decision:** G1 fail-closed implementation PENDING explicit owner approval

---

## 1. Executive result

Batch 443 defined G1's source boundary and 20 tests. This batch audits the exact dependency paths and identifies a significant compatibility issue in the existing test suite:

- `tests/test_lesson_graph_normalization_safety.py` currently calls `AIEngine._normalize(lesson)` without an authorization argument and expects valid graph draws to survive normalization.
- It contains four tests for finite/default axis bounds, but all four assert graph output is retained.
- If G1 makes graph authorization default-deny, those four tests must be deliberately refactored. They must not be left failing, skipped, or weakened.
- The axis-normalization behavior can be tested on the explicitly authorized internal branch in focused unit tests, while separate default-deny tests prove that an ordinary call cannot retain a graph. The public API must never set authorization true in G1.

The graph validator is imported at module import time through an optional import. `src/engines/graph_spec.py` imports both NumPy and SymPy. The project's root `requirements.txt` does not declare either package. If either is unavailable, `src.ai_engine` catches the import exception and sets `_clean_expr = None`. The current normalizer then accepts a graph when the validator is missing. This is the fail-open behavior G1 must close.

The correct test strategy separates:
1. pure normalizer behavior;
2. optional-import behavior in a process-isolated test;
3. planner/orchestrator contract with a sanitized route;
4. actual API lesson flow with AI/provider, auth and persistence boundaries replaced by deterministic local fakes;
5. persistence payload shape without a live Supabase request.

No source/test/dependency/CI changes were made.

## 2. Exact dependency graph

### 2.1 Normalizer unit path

```text
test_lesson_graph_normalization_safety.py
  └── src.ai_engine
       ├── src.ai_provider_policy
       ├── python-dotenv (optional import; may load .env)
       └── src.engines.graph_spec._clean (optional import)
            ├── numpy
            └── sympy
       └── AIEngine._normalize
            ├── _tidy / spoken-math checks
            ├── graph authorization decision
            └── finite axis-bound normalization
```

The normalizer does not call `graph_lesson_steps`. Its graph decision depends on the module-level `_clean_expr` binding and the authorization argument. This allows the normalizer tests to patch the validator symbol without loading or executing the graph engine.

### 2.2 API request path

```text
POST /api/lesson
  ├── LessonRequest (Pydantic)
  ├── optional authentication validation
  ├── rate-limit enforcement
  └── _create_lesson
       ├── QuestionRouter.understand
       ├── selected-subject override
       ├── TaskPlanner.plan(route)
       │    └── capability_catalog(subject)
       │         └── graph_expression → graph_engine action
       ├── ExecutionOrchestrator.execute(route, plan)
       │    ├── _validate_plan(route, plan)
       │    │    └── capability_catalog(subject)
       │    ├── EngineRegistry
       │    └── EngineOutputValidator
       ├── AIEngine.generate_lesson
       │    └── AIEngine._normalize(model_json)
       ├── lesson response construction
       └── optional authenticated persistence
            ├── learning_sessions
            └── activity_events
```

The API route's orchestration must be tested as one coherent flow. Unit-testing only the normalizer does not prove that the planner and orchestrator received the same sanitized route.

### 2.3 Graph-engine dependency path

```text
EngineRegistry.build_default_registry
  └── local graph handler (lazy import only when executed)
       └── src.engines.graph_lesson
            ├── numpy
            ├── sympy
            └── src.engines.graph_spec
                 ├── _clean
                 └── build_graph
```

`graph_spec._clean` validates expression syntax; `build_graph` performs SymPy parsing and NumPy sampling; `graph_lesson_steps` builds the staged lesson sequence. These are distinct stages. A callable `_clean` alone is not proof that graph computation, payload adaptation, renderer or learner-visible graph is ready.

## 3. Dependency evidence and test tiers

### 3.1 Root dependency declaration

The inspected root `requirements.txt` declares FastAPI, Pydantic, Groq, python-dotenv, Uvicorn, edge-tts, piper-tts, lameenc, miniaudio and google-genai. It does not declare NumPy or SymPy.

The graph modules import NumPy and SymPy directly. Therefore:
- a clean installation from root requirements may have no graph dependencies;
- graph_spec's optional import can fail because either dependency is absent;
- AIEngine still imports because the failure is caught;
- G1 must deny graph output in this state;
- do not add NumPy/SymPy to root requirements as part of G1.

This is an observed dependency declaration/import relationship, not proof of which packages happen to be installed in a particular CI or production runtime.

### 3.2 Environment tiers

| Tier | Environment | Expected G1 result | What it proves |
|---|---|---|---|
| T0 | Root requirements only; graph dependencies absent | API and normalizer import; graph remains denied; text/math path available | Base-only fail-closed behavior |
| T1 | NumPy present, SymPy absent | graph validator unavailable; graph denied | Partial dependency failure |
| T2 | SymPy present, NumPy absent | graph validator import unavailable because graph_spec imports both; graph denied | Partial dependency failure |
| T3 | NumPy and SymPy present; graph validator callable | graph still denied by default and API | Full optional dependency does not imply readiness |
| T4 | Graph dependencies present but graph handler deliberately raises | API remains text-only; no graph success | Execution failure isolation |
| T5 | AI provider unavailable or mocked failure | safe existing lesson-generation failure; no graph-ready status | Provider independence |
| T6 | Supabase absent/disabled for guest | guest lesson path does not attempt persistence | Guest path isolation |
| T7 | Authenticated API test with persistence stub | only text-only lesson payload is passed to persistence stub | Persistence contract without network |

Do not assume T0 is the CI image until the workflow and actual installation command are verified. The matrix is an explicit test target, not an environment claim.

## 4. G1 test dependency matrix

| Test IDs | Primary module | Required internal modules | Optional packages | External services | Isolation boundary |
|---|---|---|---|---|---|
| G1-01–03 | src.ai_engine | ai_provider_policy, standard library | none for patched validator behavior | none | patch `_clean_expr` with None/rejecting/raising callable |
| G1-04–08 | src.ai_engine | standard library and normalizer helpers | none | none | default/false authorization; non-graph regression |
| G1-09 | src.ai_engine import | import machinery, isolated interpreter | NumPy/SymPy deliberately blocked | none | subprocess with bounded timeout and sanitized environment |
| G1-10 | src.ai_engine | standard library | none | none | malformed expression type; assert text fallback |
| G1-11–12 | TaskPlanner + ExecutionOrchestrator | capability_catalog, registry, validator | only packages needed by non-graph capability under test | none | real planner/orchestrator; graph removed from execution-route copy |
| G1-13–18 | API lesson flow | router, planner, orchestrator, AI normalizer | no graph dependency required for denial | no live provider | deterministic router/model and graph-execution stubs |
| G1-19 | API lesson flow | same non-graph route modules | only dependency of selected non-graph capability, if executed | no live provider | non-graph fixture and contract comparison |
| G1-20 | API lesson + persistence seam | lesson flow and persistence payload builder | none | no live Supabase | stub `_sb_request`; inspect exact payload |

Tests must not make a live Groq, Supabase, Render, Vercel or network request.

## 5. Existing test compatibility and required refactor

The current `tests/test_lesson_graph_normalization_safety.py` contains:
- a helper that creates three graph steps;
- four tests that expect graph draw to remain graph;
- finite fallback checks for infinity, NaN, overflowing numeric strings and valid finite bounds.

G1 default-deny changes the expected output for ordinary calls. Required handling:

1. Add explicit default-deny tests that call `AIEngine._normalize(lesson)` with no authorization argument and assert the draw is text.
2. Add a validator-missing case by patching `src.ai_engine._clean_expr = None`.
3. Add validator-return-None and validator-raises cases. Both must downgrade graph to text without leaking the exception.
4. Preserve the existing axis-bound normalization assertions only in a clearly named internal-authorized normalization test that passes the explicit test authorization argument. That test is not evidence that the public API is authorized.
5. Add an API-level assertion that no route or request path in G1 supplies graph authorization true.
6. Keep math/text draw regression tests separate; graph authorization must not suppress those types.

Do not simply change the expected graph values to arbitrary text or delete the axis tests. The numeric normalization code remains relevant to any future approved graph-ready path.

## 6. Isolation rules for module globals and caches

### 6.1 `_clean_expr` module global

- Patch only `src.ai_engine._clean_expr` using a context manager.
- Restore the exact original object after each test.
- Never assign it in `setUpClass` without guaranteed restoration.
- Never patch `builtins.__import__` in the main test runner process.
- The missing-import test must run in a subprocess so its import hook cannot affect unrelated modules/tests.

### 6.2 Import-isolation subprocess

The G1-09 subprocess should:
- use the current interpreter executable;
- run with a bounded timeout and captured output;
- block imports of `src.engines.graph_spec`, NumPy and SymPy only for the child process;
- import `src.ai_engine`;
- assert module import succeeds and `_clean_expr` is None;
- call the normalizer with a valid-looking graph and assert text fallback;
- make no provider, filesystem-write, database or network call;
- receive only the minimum environment required for Python import; no API keys or Supabase values;
- use a temporary working directory so a local `.env` file is not discovered;
- emit only a bounded success/failure marker, never environment contents.

A test that simply patches `_clean_expr=None` covers the normalizer branch but does not prove the optional import failure is caught. G1-09 is the separate import contract.

### 6.3 LRU caches

API module factories `_ai`, `_orchestrator` and `_voice_engine` are cached. Tests must not accidentally share a stub or mutated registry across cases.

Preferred:
- patch the factory function at the module boundary for the duration of a test;
- if a test explicitly exercises the cached factory, call `cache_clear()` before and after with cleanup registered immediately;
- never depend on test execution order or a prior test having cleared a cache.

### 6.4 Environment variables and dotenv

Importing `src.ai_engine` may call python-dotenv or the fallback loader and may populate process environment from `.env`. Therefore:
- tests must not edit the repository `.env`;
- do not print environment values;
- use subprocess isolation for import-failure tests;
- patch provider clients and model budgets rather than changing process-wide secrets;
- any temporary environment override must restore the previous value in `finally`/cleanup.

### 6.5 API module state

- Patch `QuestionRouter.understand` or the router factory at the API boundary with deterministic route data.
- Patch `_ai` to return a deterministic fake AI object; do not instantiate a live provider client.
- Patch `_orchestrator` only when testing the API's route-copy/argument wiring; for G1-11/12 use the real TaskPlanner and ExecutionOrchestrator.
- Patch `_authenticated_user`, rate limiting and `_sb_request` only in tests that need those boundaries.
- Never patch `TaskPlanner.plan` and `ExecutionOrchestrator.execute` together in the same test intended to prove their route consistency.
- Ensure patch targets are restored even when an assertion or async request fails.

## 7. Planner/orchestrator integration proof

The source confirms both components independently derive graph capability from `route["graph_expression"]`:
- TaskPlanner adds `graph_engine` when the field is truthy.
- ExecutionOrchestrator._validate_plan independently expects `graph_engine` when the field is truthy.
- The orchestrator rejects a plan whose executable action set differs from the route-derived expected set.

Therefore G1 must:
1. create a distinct shallow copy of the successful route;
2. remove `graph_expression` from that copy (or use a semantically equivalent absent/falsy field);
3. preserve subject, original_question, intent, equation, expression, engine_capability and engine_payload;
4. pass that same sanitized copy to both `TaskPlanner.plan` and `ExecutionOrchestrator.execute`;
5. keep the original route unmodified for response/audit;
6. attach graph-unavailable metadata separately so the compatibility conversion of `no_matching_capability` does not erase it.

Required integration assertions:
- original route still has the graph request;
- sanitized route does not have a truthy graph_expression;
- planner contains no graph_engine action;
- orchestrator validates and executes the same plan successfully;
- any unrelated executable capability remains in the plan;
- graph-only requests do not become a fake successful graph execution;
- mixed graph + arithmetic retains arithmetic behavior and reports graph unavailable.

A test that manually removes graph_engine from the plan while leaving graph_expression on the route is invalid: it tests a planner/orchestrator mismatch that production must not create.

## 8. API-level deterministic test design

Use the real lesson flow and replace only nondeterministic/external boundaries.

### 8.1 Router fixture

Return a route with:
- `ok=True`;
- stable `original_question`;
- explicit `subject` and `intent`;
- `graph_expression` for graph cases;
- optional non-graph capability inputs for mixed cases.

The fixture is a test route object, not a fake engine output. It should be minimal and contain no unneeded fields.

### 8.2 AI fixture

A deterministic fake AI object should:
- record the authorization argument passed by the API;
- return a normalized text-only lesson shape for normal cases;
- for G1-13, return a raw model response containing an unauthorized graph draw through the real normalizer path, or invoke the real normalizer with a controlled payload;
- never return synthetic graph coordinates, graph samples or an asserted graph success.

If the API patches `AIEngine.generate_lesson`, the test must still exercise `AIEngine._normalize` separately; otherwise it proves only call wiring, not model-output downgrade.

### 8.3 Orchestrator fixture

For G1-11/12, use a real `TaskPlanner` and `ExecutionOrchestrator` with the sanitized route and a minimal registry if the selected non-graph capability requires one. The graph handler should not be invoked.

For API wiring tests, a spy orchestrator may capture the route argument, but at least one integration test must run the real planner/orchestrator pair.

### 8.4 Auth and persistence

- Guest tests: no Authorization header, no auth lookup, no persistence request.
- Invalid supplied token test is outside G1's graph scope but must not be bypassed by the graph change.
- Authenticated persistence test: stub successful authentication and `_sb_request`; assert the saved `lesson_content` contains no graph draw/geometry and the result retains explicit graph-degraded status.
- Do not use real user IDs, tokens or project secrets in fixtures.
- Assert both learning_sessions and activity_events behavior remains as existing API contract requires.

## 9. Regression impact matrix

| Area | Risk introduced by G1 | Required regression assertion |
|---|---|---|
| Selected subject override | Sanitized copy could lose UI-selected subject | selected subject and domain_query payload survive |
| Question/intent | Copy operation could replace original question or intent | planner question matches original question; intent unchanged |
| Safe arithmetic | Removing graph field may accidentally remove expression | safe_arithmetic still planned/executed when applicable |
| Symbolic math | Equation route could be altered | symbolic_math/linear_equation behavior unchanged |
| Subject engine | engine_capability/payload could be lost | non-graph subject capability remains |
| Lesson language/level | route copy could change lesson metadata | original language/level passed through unchanged |
| AI provider policy | new parameter could alter provider retries/budget | same models, budgets and retry behavior; only normalizer authorization differs |
| Lesson structure | graph downgrade could invalidate sequence board contract | each retained text draw still matches joined sequence writes |
| Non-graph math draw | blanket downgrade could alter math | math/equation/formula stays math |
| Non-graph text draw | blanket downgrade could alter text | text remains text |
| No matching capability | graph-only route may become no_matching | compatibility status and graph_unavailable metadata both preserved |
| Partial execution | mixed request may hide successful computation | partial status and successful non-graph results remain |
| Guest auth | graph change must not require sign-in | guest path remains public |
| Invalid auth | graph change must not permit invalid token fallback | invalid supplied token remains rejected |
| Persistence | unverified geometry might be saved | only text-only lesson persisted |
| Response shape | clients may depend on route/plan/execution keys | preserve existing keys; add bounded optional status |
| Rate limiting | route refactor could reorder expensive work | rate limit still occurs before AI call |
| Error handling | validator exception could leak | text fallback; no exception message in public response |

## 10. Test-order and contamination matrix

| Shared state | Contamination risk | Required control |
|---|---|---|
| `src.ai_engine._clean_expr` | one test leaves validator None/raising | context-managed patch |
| `api._ai` cache | fake AI reused across tests | patch factory or clear cache with cleanup |
| `api._orchestrator` cache | registry mutated by test | fresh orchestrator per test |
| `EngineRegistry` | registered test handler leaks | instantiate per test; never share mutable registry |
| `os.environ` | fake provider/auth settings leak | restore all changed values |
| dotenv load | local `.env` changes process env at import | subprocess/temp cwd for import tests |
| `sys.modules` | blocked graph module persists | subprocess only; no parent-process deletion |
| FastAPI dependency overrides | override leaks to later tests | register cleanup and clear overrides |
| rate limiter buckets | one test exhausts later quota | patch limiter or unique deterministic bucket |
| temporary audio/lesson directories | file residue | temporary directories with automatic cleanup |
| monkeypatched global class methods | cross-test interference | context-managed patch and exact restore |

No test should rely on alphabetical ordering, test-runner process reuse or a previous test's cleanup.

## 11. Failure and skip semantics

- Missing NumPy/SymPy is an expected environment tier, not a reason to skip fail-closed tests.
- The default-deny tests must pass in every tier T0–T4.
- Axis-bound authorized-branch tests may run without NumPy/SymPy by patching a deterministic validator callable; they test normalizer behavior, not graph computation.
- Tests of the actual graph handler are not part of G1 acceptance and must not be marked as proof of graph readiness.
- A test requiring an optional dependency may be separately marked as an environment capability check, but G1 must never require that dependency to prove graph denial.
- A provider or database outage must not cause a test to pass by skipping the relevant graph assertions.

## 12. CI collection and invocation risks

The current architecture audit records 65 test modules and ten module-level test functions in two modules not collected by the unittest-only workflow. This is a historical source/workflow audit finding at the current baseline, not revalidated in this batch.

Before implementation, verify:
- whether the G1 API test module will be collected by the active CI command;
- whether test naming and runner discovery include the existing normalization module;
- whether the repository uses unittest, pytest or mixed conventions for API tests;
- whether a new file name under tests/ matches the active test discovery pattern;
- whether subprocess tests are allowed by CI sandbox/time limits.

Do not claim G1 test coverage from a test module that CI never executes.

## 13. G1 acceptance checklist

- [ ] G1-01–10 are collected and pass in T0–T4.
- [ ] Existing four axis-bound tests are refactored without deleting their coverage.
- [ ] G1-09 proves the optional graph_spec import failure in a child process.
- [ ] G1-11/12 run real TaskPlanner + ExecutionOrchestrator on the same sanitized route.
- [ ] At least one mixed graph + arithmetic integration test proves non-graph capability preservation.
- [ ] API tests make no live provider, Supabase or network calls.
- [ ] G1-13 exercises the real normalizer after model output.
- [ ] G1-19 proves non-graph response contract remains unchanged.
- [ ] G1-20 proves authenticated persistence receives no graph geometry.
- [ ] All patches, caches, environment overrides and FastAPI overrides are restored.
- [ ] CI actually collects and executes every required test.
- [ ] No NumPy/SymPy dependency is added by G1.
- [ ] No graph readiness flag can be enabled by environment or ordinary API input.

## 14. Approval boundary and next batch

This document is a research/test design artifact. It does not authorize source or test changes.

G1 still requires explicit owner approval for:
- the exact source/test file list from Batch 443;
- the default-deny normalizer contract;
- API route-copy behavior and bounded response metadata;
- the isolated optional-import test;
- the existing normalization-test refactor.

**Next Batch 445 — D-01 G1 Route-Copy Contract, API Response Compatibility and Persistence Schema Review.**

- Audit every response consumer and persistence path affected by adding graph-degraded metadata.
- Decide whether graph status belongs in route metadata, engine_execution, lesson or all three, avoiding duplicate sources of truth.
- Define backward-compatible response fields and status vocabulary.
- Verify authenticated persistence and guest response behavior.
- Documentation-only; no source, tests, dependencies, CI, frontend, migration or deployment changes.

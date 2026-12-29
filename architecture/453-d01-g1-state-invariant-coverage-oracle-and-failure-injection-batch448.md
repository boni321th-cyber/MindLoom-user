# D-01 G1 State-Machine Invariant Coverage, Test Oracle and Failure-Injection Matrix — Batch 448

**Document ID:** MINDLOOM-ARCH-453  
**Research batch:** 448  
**Status:** IN_RESEARCH / DRAFT — invariant-to-test and fault-injection plan; no tests or implementation created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–452  
**Decision:** G1 implementation PENDING explicit owner approval

---

## 1. Executive result

This batch turns the G1 state model into an auditable test plan. The test suite must not merely call production helpers and repeat their logic. Each test must have an independent expected outcome derived from a literal scenario table, then inspect the actual route, plan, execution, lesson and persistence outputs.

The acceptance strategy is layered:
1. normalizer unit tests prove graph draws are default-denied;
2. AI generation tests prove the default authorization reaches the normalizer;
3. planner/orchestrator integration tests prove one sanitized route is used consistently;
4. API integration tests prove the public lesson path cannot schedule graph_engine;
5. persistence tests prove only text/math lesson content is stored;
6. fault-injection tests prove failures do not reopen graph execution or create false success;
7. existing auth/rate-limit/voice/sequence tests prove adjacent boundaries remain intact.

A graph handler success fixture is not permitted in G1. Tests must not manufacture graph geometry or assert graph readiness.

## 2. Independent test oracle rules

### 2.1 Expected values are test-owned

- Expected status strings are literal values in the test table, not imported from production constants.
- Expected `requested` is determined from the hand-authored original route fixture, not by calling the production graph-request helper.
- Expected `executed=false` is asserted directly, and the graph registry handler spy must remain uncalled.
- Expected route preservation is checked against a deep immutable snapshot created by the test before calling the API function.
- Expected plan membership is checked by inspecting the actual returned plan actions/capabilities.
- Expected lesson visual status is compared to a literal string.
- Expected persistence payload is captured at the `_sb_request` seam and compared to the response lesson object.

### 2.2 Avoid circular tests

Invalid:
- calling the production `_is_graph_requested(route)` to compute the test's expected requested flag;
- calling the production `_sanitize_route(route)` to build the expected sanitized route;
- calling a production status builder to calculate expected status;
- testing only a mocked planner and mocked orchestrator while claiming plan/execution consistency;
- asserting graph was not executed solely because `executions == []`, without also proving the graph handler was not called.

Required:
- fixture has known graph_expression;
- snapshot original route;
- actual API/planner/orchestrator code runs;
- assertions independently compare original route, captured sanitized route, plan and registry spy calls.

### 2.3 Oracle independence tiers

| Tier | Test oracle | Use |
|---|---|---|
| O0 | Literal expected contract values | response/status/schema invariants |
| O1 | Independent snapshot/diff | original route immutability and sanitized-copy contents |
| O2 | Real TaskPlanner + real ExecutionOrchestrator | planner/orchestrator route/plan binding |
| O3 | Real AIEngine._normalize with controlled validator | graph downgrade and non-graph preservation |
| O4 | Captured persistence request | persisted lesson equality and no graph payload |
| O5 | Existing auth/rate-limit tests | upstream request admission behavior |

No tier uses the graph handler's own result as proof of graph safety.

## 3. Invariant-to-test coverage map

| Invariant | Required test(s) | Independent assertion |
|---|---|---|
| I-01 Graph policy is always deny in G1 | G1-04, G1-05, API G1-11–18 | no API call passes true; no graph handler call |
| I-02 Missing/raising validator fails closed | G1-01–03, G1-09 | output draw.type is text; exception does not escape |
| I-03 Non-graph math/text unchanged | G1-06–08, G1-19, existing sequence tests | exact draw types/content/sequence retained |
| I-04 Original route immutable | API graph route test | before/after deep snapshot equality |
| I-05 Non-graph route identity preserved | route identity regression | orchestrator receives same object as router returned |
| I-06 One sanitized route for planner and orchestrator | API graph route test | captured object identity is same; graph_expression absent |
| I-07 Planner/orchestrator consistency | G1-12 | real _validate_plan succeeds on sanitized route/plan |
| I-08 Graph absent from API execution plan | G1-11, G1-14 | graph_engine absent from actions/capabilities |
| I-09 Non-graph candidates preserved | G1-15, SM-03/05/06 | safe_arithmetic/subject capability remains |
| I-10 No-matching conversion preserves diagnostic | SM-02, RC-05 | handled_by_global_ai_engine plus graph diagnostic |
| I-11 Execution status not overwritten | SM-03/04/06 | executed/failed/partial remains original non-graph status |
| I-12 Successful graph-request lesson is text-only | G1-13/14, SM-09 | lesson.visual_status and no graph draw |
| I-13 Generation failure has no lesson status | G1-17/18, SM-08 | failure envelope, no lesson.visual_status |
| I-14 Guest path does not persist | G1-20 guest variant | _sb_request not called |
| I-15 Authenticated persistence matches response | G1-20 authenticated variant | captured lesson_content equals returned lesson |
| I-16 Persistence failure cannot claim saved | SM-11 | safe error; no saved=true |
| I-17 Selected subject survives sanitization | selected-subject test | subject and domain_query payload unchanged |
| I-18 Model graph on non-graph route is denied | SM-15 | no graph draw; no false router graph diagnostic |
| I-19 No environment override enables graph | policy test | environment values do not alter false authorization |
| I-20 Public API does not expose authorization input | request schema test | LessonRequest has no graph authorization field |

## 4. Test layers and exact source/test boundaries

### L0 — Normalizer

Target: `tests/test_lesson_graph_normalization_safety.py`.

- G1-01–10 from Batch 443.
- Existing four axis-bound cases are retained as explicit internal-authorized normalization tests, not public API readiness tests.
- Default call with no authorization must downgrade graph.
- Non-graph draw types must remain unchanged.
- No SymPy/NumPy dependency required; patch `_clean_expr` with deterministic test callables.

### L1 — AIEngine generation integration

Target: existing AI generation test module or focused tests in the G1 test module.

- Construct AIEngine with `__new__` and a deterministic fake completion client.
- Use a valid JSON lesson containing graph draws.
- Exercise the actual `generate_lesson` normalization path.
- Assert the authorization default is false and graph draw is downgraded.
- Assert a legacy call that omits the new keyword remains valid.
- Assert no live provider request occurs.
- If a keyword-only parameter is added, test existing positional call compatibility through the previous last positional parameter.

### L2 — Real planner/orchestrator

Target: focused G1 API integration module plus existing `tests/test_execution_plan_binding.py`.

- Build an original route fixture containing graph_expression and a second non-graph candidate.
- Snapshot the original route.
- Apply the API's actual sanitized execution route.
- Run real TaskPlanner and real ExecutionOrchestrator.
- Assert plan is valid and graph_engine absent.
- Assert non-graph capability remains.
- For a graph-only sanitized route, assert the existing no_matching result.
- Use a spy only for the graph handler; it must not be called.

### L3 — API lesson integration

Target: new focused `tests/test_api_graph_fail_closed.py` if approved.

Run actual `_create_lesson` and real planner/orchestrator. Replace only:
- QuestionRouter output with deterministic route fixture;
- AI provider boundary with deterministic AIEngine/fake completion client;
- rate-limit/auth boundary only in endpoint tests;
- Supabase request only in persistence tests.

Do not patch TaskPlanner and ExecutionOrchestrator simultaneously in tests that claim route consistency.

### L4 — Persistence

- Guest: assert no `_sb_request` call.
- Authenticated: stub authentication and Supabase response; capture both learning_sessions and activity_events requests.
- Assert lesson_content equals the returned lesson object.
- Assert lesson.visual_status is present for graph request.
- Assert no draw.type graph and no xs/ys/graph geometry.
- Simulate no session representation and verify saved remains false.
- Simulate persistence exception and verify existing API error behavior.

### L5 — Adjacent regressions

Keep and execute:
- `tests/test_student_access_boundaries.py`;
- `tests/test_lesson_voice_failure_isolation.py`;
- `tests/test_engine_lesson_context.py`;
- `tests/test_teaching_sequence_contract.py`;
- `tests/test_task_planner.py`;
- `tests/test_execution_plan_binding.py`;
- `tests/test_engine_registry.py`;
- `tests/test_vercel_api.py`;
- `tests/test_vercel_entrypoint.py`.

The direct graph planner/registry tests remain internal behavior checks and must not be rewritten to pretend G1 disables all internal graph code.

## 5. Failure-injection matrix

| ID | Injection point | Injected condition | Expected state | Forbidden outcome |
|---|---|---|---|---|
| FI-01 | QuestionRouter | returns ok=false | routing failure; no plan/execute/AI/persist | graph diagnostic invented |
| FI-02 | Authentication | invalid supplied token | 401 before _create_lesson | guest fallback |
| FI-03 | Rate limiter | limit exceeded | existing rate-limit response before AI | provider call |
| FI-04 | Graph validator import | graph_spec import unavailable | _clean_expr None; graph text fallback | graph accepted |
| FI-05 | Graph validator callable | returns None | graph text fallback | graph accepted |
| FI-06 | Graph validator callable | raises exception | graph text fallback; exception contained | exception leaks or graph accepted |
| FI-07 | TaskPlanner | returns unsuccessful plan | existing invalid-plan execution behavior; graph remains denied | retry with original route |
| FI-08 | ExecutionOrchestrator | returns invalid_plan | lesson behavior follows existing API; graph diagnostic remains | graph route restored |
| FI-09 | Graph registry handler | spy configured to raise if called | spy remains uncalled | handler invocation |
| FI-10 | Non-graph arithmetic handler | returns controlled failure through real executor | execution_failed preserved; graph remains unavailable | graph status overwrites execution status |
| FI-11 | AI provider | no client/provider failure | lesson_generation failure; no lesson status/persistence | empty successful lesson |
| FI-12 | AI model output | emits graph draw | normalizer downgrades to text | graph draw survives |
| FI-13 | Supabase | returns no session row | saved false; existing activity event behavior preserved | saved true |
| FI-14 | Supabase | raises controlled error | existing safe API error path | fallback graph save |
| FI-15 | Supabase guest path | guest request | _sb_request not called | guest persistence |
| FI-16 | Environment | set graph-related env-like values | G1 remains deny | feature flag enables graph |
| FI-17 | Route object | graph expression present | original unchanged; sanitized copy used | original mutation |
| FI-18 | Mixed capabilities | graph + arithmetic | arithmetic route still planned/executed | all capabilities suppressed |
| FI-19 | Selected subject | selected subject overrides router | selected subject and domain_query survive; graph removed from execution copy | selected subject lost |
| FI-20 | Lesson validation | invalid/minimum-step failure | lesson_generation failure; no visual_status | partial lesson persisted |

Failure injection should use controlled exceptions and return values, not network outages, live provider quotas, real Supabase writes or fake graph coordinates.

## 6. Table-driven test oracle specification

Each transition case must store these test-owned expected fields:

| Field | Description |
|---|---|
| case_id | Stable SM/BC/FI identifier |
| route_fixture | Original route literal |
| graph_requested_expected | Literal boolean from fixture definition |
| route_identity_expected | SAME_OBJECT or SANITIZED_COPY |
| graph_expression_expected_in_original | literal true/false |
| graph_expression_expected_in_execution_route | literal true/false |
| expected_planned_capabilities | Literal sorted/list expectation |
| expected_execution_status | Existing status literal |
| expected_graph_diagnostic | Exact object or absent |
| expected_lesson_state | SUCCESS / DEGRADED / FAILED |
| expected_visual_status | Exact literal or absent |
| expected_persistence_calls | Literal count and paths |
| expected_saved | true/false/absent |
| forbidden_calls | graph handler/provider/network/persistence calls |
| expected_failure_stage | Exact stage or absent |

The oracle must not compute its expected values by calling the production sanitizer, status builder or planner helper.

## 7. State consistency property tests

After deterministic table-driven tests pass, add bounded property-style checks over combinations of:
- graph_requested: true/false;
- non-graph capability: none/arithmetic/subject;
- execution result: no-match/success/failure/partial;
- lesson result: success/failure;
- user mode: guest/authenticated;
- persistence result: not-attempted/saved/no-row/exception.

The generated combinations are test state vectors, not fake engine outputs. For every generated vector:
- graph remains denied;
- no graph handler call;
- graph diagnostic presence follows graph_requested;
- non-graph execution status is preserved;
- visual_status only appears for successful graph-request lessons;
- guest and failed-generation persistence calls remain zero;
- saved=true only follows the existing session-row return condition.

Do not generate arbitrary graph geometry or claim computation correctness.

## 8. Failure precedence assertions

For every injected fault, record:
- first failing boundary;
- whether downstream boundaries were called;
- response stage/status;
- graph diagnostic presence;
- persistence call count.

Expected short-circuit:
- auth/rate-limit/router failure → no AI generation;
- lesson-generation failure → no persistence;
- graph denial → does not short-circuit non-graph execution or text lesson generation;
- persistence failure → no false saved success.

Planner/orchestrator errors retain existing behavior; G1 must not add a retry path with the unsanitized route.

## 9. CI collection and execution evidence

Before G1 implementation:
- verify the active workflow command actually collects the new Python test module;
- run focused modules directly with the exact CI interpreter;
- run the complete existing Python test suite;
- run Node lesson-audio tests only if their source was touched (not expected in G1);
- run Playwright only if a frontend change is separately approved;
- record the source commit, command, interpreter version, exit code and collected test count.

A green focused command is not evidence that the workflow collects the test. A green suite is not evidence that the API never calls the graph handler unless the graph-handler spy assertion is included.

## 10. Acceptance checklist

- [ ] Every I-01–I-20 invariant has at least one explicit test.
- [ ] G1-01–G1-20 are mapped to L0–L4.
- [ ] Every FI-01–FI-20 fault has an expected outcome and forbidden outcome.
- [ ] Test oracle does not call production graph-request/sanitizer/status helpers.
- [ ] Real TaskPlanner and Orchestrator run in the route-consistency test.
- [ ] Graph handler spy proves no public API invocation.
- [ ] AIEngine actual normalizer path is exercised with deterministic model output.
- [ ] No live provider, Supabase, network or graph sample data.
- [ ] Guest/authenticated persistence boundaries are both tested.
- [ ] Existing non-graph route identity and planner/registry contracts remain intact.
- [ ] CI collection is independently verified.
- [ ] No implementation, tests, fixtures, dependencies, CI, frontend, migration or deployment changes made by this research batch.

## 11. Approval boundary and next batch

This document defines verification design only. It does not authorize code/test changes.

**Next Batch 449 — D-01 G1 Security/Trust Boundary Review and Graph Authorization Non-Bypass Analysis.**

- Enumerate all ways a graph draw or graph execution could bypass the public API deny gate.
- Review request fields, route mutation, model output, internal callers, cached AI instances and environment configuration.
- Define negative security tests for graph authorization bypass and status spoofing.
- Ensure API metadata cannot be trusted as proof of graph correctness.
- Documentation-only; no source, tests, frontend, migration, CI or deployment changes.

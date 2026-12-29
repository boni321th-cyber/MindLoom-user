# D-01 G1 Test-to-Requirement Traceability, Exact Case IDs and Independent Assertion Oracles — Batch 458

**Document ID:** MINDLOOM-ARCH-463  
**Research batch:** 458  
**Status:** IN_RESEARCH / DRAFT — source-bound test traceability; no tests or implementation created/executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–462  
**Decision:** G1 remains READY FOR OWNER REVIEW; implementation, test additions and CI changes remain NOT AUTHORIZED

---

## 1. Executive result

This batch reconciles the existing G1 requirements, state transitions, invariants, failure injections, security controls, backward-compatibility cases and newly verified retry/threadpool behavior into one test identity system.

The key decision is to avoid creating one test method for every overlapping label. G1-01, FI-04, SEC-T09 and I-02 can all describe the same missing-validator behavior, but they must point to one canonical executable case with one primary assertion oracle and explicit secondary assertions.

The traceability model has three levels:

1. **Requirement ID:** the stable design requirement (G1, I, FI, SEC, BC, SM, G1-RT, G1-FX, G1-API or G1-CONC).
2. **Canonical case ID:** one unique test scenario with a deterministic fixture and one primary oracle.
3. **Assertion ID:** one exact assertion obligation. A case may have multiple assertions, but every assertion has one declared oracle and expected result.

The resulting design preserves all existing G1, invariant, failure-injection, security, compatibility and state-machine IDs while mapping each to an executable case, unchanged regression test or explicit out-of-scope evidence gate.

No test code was created or run.

## 2. Canonical test identity and oracle rules

### 2.1 ID format

| Prefix | Meaning |
|---|---|
| NRM | Direct normalizer contract |
| GEN | Real AIEngine generation/retry integration |
| API | API route, planner/orchestrator and response contract |
| PERSIST | Authenticated/guest persistence boundary |
| COMPAT | Existing response/consumer compatibility |
| SEC | Security/non-bypass negative case |
| FI | Failure injection |
| CONC | Concurrency/threadpool/cache isolation |
| PROC | Isolated subprocess/import behavior |
| REG | Existing regression test that must remain unchanged |

Case IDs are not Python test method names. Python method names use test_ and refer to the case ID in a short comment/docstring.

### 2.2 Assertion oracle tiers

| Oracle | Source of expected truth | Appropriate use | Not sufficient for |
|---|---|---|---|
| O0 — Literal contract | Test-owned literal values and expected status/schema | Exact fields, enum values, call counts, error stage | Route immutability or algorithm correctness |
| O1 — Independent snapshot | Deep copy/hash of original route before execution; independently constructed expected sanitized route | Original immutability, copy contents, object identity | Whether a plan is executable |
| O2 — Real planner + orchestrator | Real TaskPlanner, real ExecutionOrchestrator._validate_plan and real non-graph registry | Route/plan consistency and actual non-graph execution | Whether graph was never called unless a spy observes it |
| O3 — Real AIEngine normalizer | Real AIEngine._normalize with controlled validator/authorization inputs | Graph downgrade, math/text preservation, sequence contract | Provider retry behavior |
| O4 — Captured persistence boundary | Independently captured _sb_request URL/method/body and returned API result | Guest no-write, persisted lesson equality, saved semantics | Database/RLS behavior in production |
| O5 — Existing auth/rate-limit boundary | HTTP status, headers and mocked auth/rate-limit dependency | 401/429/Retry-After and request admission | Live Supabase behavior |
| O6 — Isolated subprocess | Child interpreter with a controlled import blocker and sanitized environment | Optional import failure and importability | Full deployment dependency readiness |
| O7 — Worker-boundary observation | Caller thread ID captured at run_in_threadpool boundary vs worker function thread ID | Sync function is off the event-loop thread | Production concurrency capacity |
| O8 — Thread-safe correlation oracle | Request-keyed fake response map and independent response correlation IDs | No fake response cross-consumption | Provider SDK thread-safety in production |
| O9 — Consumer regression | Existing browser/API consumer tests and exact legacy payload fixtures | Backward compatibility | New frontend behavior not exercised by existing tests |

### 2.3 Anti-circular assertion rules

- Do not use TaskPlanner to calculate the expected plan and then assert TaskPlanner's result against itself. Construct expected capability names from the route fixture and declared contract independently.
- Do not use the same sanitization helper in production and in the expected-value builder. The test's expected route must be independently constructed.
- Do not use the normalizer's output as the expected output for the normalizer test. Write the expected normalized draw/sequence literal in the test.
- Do not infer "graph handler was not called" from an empty execution list alone. A spy must observe the registry boundary.
- Do not infer persistence equality from response equality alone. Capture the actual lesson_content request body.
- Do not infer threadpool dispatch by comparing a worker thread only with the unittest main thread. Capture the caller thread inside the run_in_threadpool wrapper.
- Do not assert concurrency isolation using a shared FIFO fake response queue. Key each fake response by unique request content and protect the map/call ledger.
- Do not use a model's self-reported status, route metadata or graph diagnostic as an authorization oracle.

## 3. Canonical case catalogue

### 3.1 Normalizer cases — NRM-001 to NRM-010

Target: tests/test_lesson_graph_normalization_safety.py. Real AIEngine._normalize only; no API/provider call.

| Canonical case | Primary requirement | Fixture | Primary oracle | Required assertion |
|---|---|---|---|---|
| NRM-001 | G1-01 / FI-04 / SEC-T09 / I-02 | allow_graph_draw=True; _clean_expr=None; graph draw | O3 | Graph draw becomes text; no graph keys survive |
| NRM-002 | G1-02 / FI-05 | allow_graph_draw=True; validator callable returns None | O3 | Graph draw becomes text |
| NRM-003 | G1-03 / FI-06 / SEC-T10 | allow_graph_draw=True; validator raises controlled exception | O3 | No exception escapes; graph becomes text |
| NRM-004 | G1-04 / I-01 / SEC-08 | omit allow_graph_draw | O0 + O3 | Default is deny even when validator accepts |
| NRM-005 | G1-05 / SEC-08 | allow_graph_draw=False explicitly | O3 | Graph becomes text |
| NRM-006 | G1-06 / I-03 / SEC-11 | math draw with false authorization | O3 | Math type/content/sequence preserved |
| NRM-007 | G1-07 / I-03 / SEC-11 | text draw with false authorization | O3 | Text type/content/sequence preserved |
| NRM-008 | G1-08 / I-03 | graph + math + text steps | O3 | Only graph downgraded; all valid non-graph steps retained |
| NRM-009 | G1-09 / FI-04 / SEC-T11–12 | child process blocks optional graph import | O6 | src.ai_engine imports; graph validator unavailable; no graph acceptance |
| NRM-010 | G1-10 | expression is list/object/bool | O3 | Graph becomes text; malformed value is not stringified into a valid graph |

Additional normalizer boundary cases:
- NRM-B01: four sequence units accepted by the normalizer, but not used in canonical retry fixture.
- NRM-B02: raw formula in say is rejected.
- NRM-B03: raw formula in pronounce/explain is rejected.
- NRM-B04: write concatenation mismatch rejects the step.
- NRM-B05: fewer than three surviving steps returns no lesson.
- NRM-B06: more than fourteen steps are truncated to fourteen while preserving the final step.

These boundary cases test the source contract and must not be counted as extra G1-01–10 requirements.

### 3.2 Real AIEngine generation and retry cases — GEN-001 to GEN-012

Target: tests/test_api_graph_fail_closed.py for the integrated API generation harness, or a dedicated class in the same approved file boundary. Keep real generate_lesson, _build_prompt, _parse_json, _normalize, fit_completion_budget and model_request_options active. Only provider completion transport and knowledge lookup are faked.

| Canonical case | Batch 457 retry case | Response sequence | Primary oracle | Required result |
|---|---|---|---|---|
| GEN-001 | R01 | valid JSON + valid lesson | O0/O3 | one call; accepted; no repaired status |
| GEN-002 | R02 | invalid JSON, then valid JSON | O0/O3 | two calls; repaired then accepted |
| GEN-003 | R03 | valid JSON with sequence mismatch, then valid lesson | O0/O3 | two calls; repaired then accepted |
| GEN-004 | R04 | invalid JSON twice | O0 | model rejected with invalid_json |
| GEN-005 | R05 | invalid sequence twice | O0/O3 | model rejected with invalid_lesson_or_sequence_contract |
| GEN-006 | R06 | finish_reason=length | O0 | one call for that model; no same-model correction |
| GEN-007 | R07 | first model raises provider error; next succeeds | O0 | error then accepted fallback model |
| GEN-008 | R08 | every configured model raises | O0 | generation_failed; no synthetic lesson |
| GEN-009 | R09 | invalid model output budget | O0 | zero provider calls for rejected model |
| GEN-010 | R10 | prompt budget below 256 | O0 | zero provider calls; skipped status |
| GEN-011 | R11 | first model returns ungrounded lesson; next returns grounded lesson | O0/O3 | grounding rejection then accepted fallback |
| GEN-012 | R12 | client=None | O0 | safe failure; no provider call |

Required fixture constraints:
- advanced prompt exactly four steps;
- canonical response/retry fixture uses exactly 1 sequence unit per step, matching the base prompt;
- the separate NRM-B01 case tests the normalizer's four-unit boundary;
- fake completion responses include the exact finish_reason and message.content shape;
- use a supported model name and assert model_request_options;
- preserve real budget calculation and scope environment values;
- pass reference="" to avoid knowledge-store reads;
- ensure provider exceptions contain no real credentials or secrets;
- assert success key _generation_attempts and failure key generation_attempts separately;
- assert the API strips internal generation attempts from successful client/persistence payloads.

GEN cases do not establish graph policy unless the graph draw is present and the real normalizer receives the expected authorization value. Keep retry tests and graph authorization assertions linked but distinguish their primary assertions.

### 3.3 API route and execution cases — API-001 to API-021

Target: new tests/test_api_graph_fail_closed.py. Use real TaskPlanner and ExecutionOrchestrator except where a specific failure is injected. Patch QuestionRouter to return deterministic route fixtures. Use real non-graph safe_arithmetic in mixed cases.

| Canonical case | Primary requirement | Independent oracle | Required assertion |
|---|---|---|---|
| API-001 | G1-11 / I-08 / SEC-T03 | O1 + plan snapshot | graph_expression absent from sanitized execution route and graph_engine absent from plan |
| API-002 | G1-12 / I-06 / I-07 / SEC-T05 | O1 + O2 | planner and orchestrator receive the same sanitized object; real plan validation succeeds |
| API-003 | G1-13 / I-12 / SEC-T07/15 | O3 + O0 | adversarial model graph draw is downgraded; lesson status is server-owned |
| API-004 | G1-14 / SM-02 | O0 + graph registry spy | graph-only request produces text-only/unavailable behavior; graph handler never called |
| API-005 | G1-15 / I-09 / SM-03 | O2 + graph registry spy | safe_arithmetic remains planned/executed; graph is absent |
| API-006 | G1-16 / FI-04 | O6 + O0 | graph dependency absence cannot create graph-ready status |
| API-007 | G1-17 / FI-08 | O0 | execution error remains distinct from graph unavailable diagnostic |
| API-008 | G1-18 | O2 + O0 | validator rejects an invalid graph result in a direct defensive test; public API still denies graph |
| API-009 | G1-19 / BC-10/11 / I-05 | O1 | non-graph route object identity and response shape remain unchanged |
| API-010 | G1-20 / BC-16 / I-15 | O4 | authenticated persisted lesson_content equals returned lesson and contains no graph geometry |
| API-011 | I-04 / SEC-T06 / FI-17 | O1 | original route deep snapshot is unchanged |
| API-012 | I-10 / SM-02 / SEC-T20 | O0 | no_matching compatibility conversion preserves graph diagnostic |
| API-013 | I-11 / SM-04/06 / FI-10 | O0 + O2 | arithmetic failed/partial status is not overwritten by graph status |
| API-014 | I-13 / SM-08 / BC-15 | O0 | generation failure has no lesson.visual_status |
| API-015 | I-17 / BC-13 / FI-19 / SEC-T04 | O1 + O2 | selected subject and domain_query payload survive sanitization |
| API-016 | I-18 / SM-15 / SEC-T08 | O3 + O0 | model graph on non-graph route is downgraded; no false route-request diagnostic |
| API-017 | I-19–20 / FI-16 / SEC-13 / SEC-T01/02/13/16 | O0 | request and environment cannot supply graph authorization/readiness/diagnostic as control input |
| API-018 | FI-01 | O0 | router failure prevents planner, execution, lesson generation and persistence |
| API-019 | FI-02 | O5 | invalid supplied token returns 401; no guest fallback |
| API-020 | FI-03 | O5 | rate limit returns 429/Retry-After before any provider call |
| API-021 | FI-07 / SM-07 / SEC-T06 | O2 | unsuccessful planner result cannot restore the original graph route or execute graph |

API-004 and API-005 must use a graph-handler spy that delegates non-graph calls to the real registry. An empty execution list is not a sufficient non-invocation proof.

### 3.4 Persistence and API failure cases — PERSIST-001 to PERSIST-008

Target: tests/test_api_graph_fail_closed.py. Capture the actual _sb_request boundary; do not call a live Supabase project.

| Canonical case | Primary requirement | Oracle | Required assertion |
|---|---|---|---|
| PERSIST-001 | G1-20 authenticated success | O4 | captured learning_sessions body includes exact returned lesson |
| PERSIST-002 | G1-20 guest | O4 | no learning_sessions/activity_events writes |
| PERSIST-003 | FI-13 | O4 | empty session representation means saved=false |
| PERSIST-004 | FI-14 / SM-11 | O0/O4 | persistence exception follows existing safe API error path; no saved=true |
| PERSIST-005 | BC-16 | O4 | persisted lesson has visual_status and no graph asset/geometry |
| PERSIST-006 | BC-17 | O4 | guest response remains usable and no persistence |
| PERSIST-007 | FI-15 / SEC-18 | O4 | no graph geometry or unverified graph artifact is sent to persistence |
| PERSIST-008 | FI-20 / BC-15 | O0 | generation failure does not write a partial lesson |

PERSIST cases may be implemented as API-010 subassertions where they share the same request fixture, but each case ID must remain visible in the traceability report.

### 3.5 Consumer compatibility cases — COMPAT-001 to COMPAT-007

Target: existing API/browser consumer contracts. Do not change frontend files under the current G1 diff boundary.

| Canonical case | Requirement | Primary oracle | Evidence boundary |
|---|---|---|---|
| COMPAT-001 | BC-01 | O9 | Existing lesson-playback/browser regression accepts a legacy lesson without visual_status |
| COMPAT-002 | BC-02 | O0/O9 | API response contains text-only lesson and recognized DEGRADED_TEXT_ONLY status |
| COMPAT-003 | BC-03 | O0/O9 | Extra graph_capability diagnostic does not alter lesson step payload |
| COMPAT-004 | BC-04 | O0 | Unknown additive top-level response field does not break server/client contract |
| COMPAT-005 | BC-05 | O3 | Unknown model lesson field is discarded/ignored by the normalizer without changing valid required fields |
| COMPAT-006 | BC-06/SEC-T19 | O9 | Unknown future visual_status is not interpreted as graph authorization; existing E2E only unless frontend test scope is separately approved |
| COMPAT-007 | BC-07 | O9 | Unknown graph_capability status cannot trigger graph rendering/execution; existing consumer behavior only |

COMPAT-006/007 are not new frontend guarantees. If existing browser tests do not exercise these unknown-enum cases, mark them PARTIALLY_EVIDENCED and require separate frontend-test approval before claiming full compatibility.

### 3.5 Concurrency and threadpool cases — CONC-001 to CONC-006

For CONC-003/004, distinguish a warm cache hit from concurrent cold misses. Python functools.lru_cache keeps its cache data structure coherent across threads, but the wrapped factory may run more than once if another thread arrives before the first result is cached. The test harness must not assert a single constructor call under cold concurrency.

Target: tests/test_api_graph_fail_closed.py; use bounded synchronization and no live provider.

| Canonical case | Requirement | Oracle | Required assertion |
|---|---|---|---|
| CONC-001 | API threadpool boundary | O7 | _create_lesson executes on worker thread, distinct from run_in_threadpool caller/event-loop thread |
| CONC-002 | request-specific fake responses | O8 | concurrent requests receive their own keyed lesson responses |
| CONC-003 | prewarmed shared _ai LRU object | O8 | no FIFO response cross-consumption or mutable authorization leakage; cold concurrent misses are not assumed single-flight |
| CONC-004 | prewarmed shared _orchestrator LRU object | synchronized spy | concurrent request records are isolated; no unsynchronized mutable spy state; cold factory duplication is not asserted away |
| CONC-005 | global patch/cache cleanup | O0 | original functions/caches restored after success and assertion failure |
| CONC-006 | worker timeout/cancellation cleanup | O7 | blocked test worker is always released; test does not claim awaiter cancellation kills worker |

No test should assert a hard-coded AnyIO thread token count. Runtime capacity is recorded, not assumed.

## 4. Full requirement crosswalk

### 4.1 Original G1-01 to G1-20

| Requirement | Canonical case | Primary oracle |
|---|---|---|
| G1-01 | NRM-001 | O3 |
| G1-02 | NRM-002 | O3 |
| G1-03 | NRM-003 | O3 |
| G1-04 | NRM-004 | O0/O3 |
| G1-05 | NRM-005 | O3 |
| G1-06 | NRM-006 | O3 |
| G1-07 | NRM-007 | O3 |
| G1-08 | NRM-008 | O3 |
| G1-09 | NRM-009 | O6 |
| G1-10 | NRM-010 | O3 |
| G1-11 | API-001 | O1 |
| G1-12 | API-002 | O1/O2 |
| G1-13 | API-003 | O3 |
| G1-14 | API-004 | O0 + registry spy |
| G1-15 | API-005 | O2 + registry spy |
| G1-16 | API-006 | O6 |
| G1-17 | API-007 | O0 |
| G1-18 | API-008 | O2/O0 |
| G1-19 | API-009 | O1 |
| G1-20 | API-010/PERSIST-001/002 | O4 |

### 4.2 State-machine rows SM-01 to SM-15

| State row | Canonical case | Coverage note |
|---|---|---|
| SM-01 | API-009 | no graph, no matching non-graph capability, guest success |
| SM-02 | API-004 + API-012 | graph-only request and compatibility conversion |
| SM-03 | API-005 | graph + arithmetic success |
| SM-04 | API-013 | graph + arithmetic failure |
| SM-05 | API-015 + PERSIST-001 | graph + subject capability, authenticated save |
| SM-06 | API-013 | mixed capability partial status |
| SM-07 | API-021 | invalid plan; no graph route restoration |
| SM-08 | API-014 | generation failure; no visual_status |
| SM-09 | API-010/PERSIST-001 | successful authenticated persistence |
| SM-10 | PERSIST-003 | no session row; saved=false |
| SM-11 | PERSIST-004 | persistence failure |
| SM-12 | API-009 | no-graph route identity |
| SM-13 | API-015 | selected subject override |
| SM-14 | API-003 + NRM-008 | graph draw downgraded; math draw retained |
| SM-15 | API-016 | model emits graph on non-graph route |

### 4.3 Invariants I-01 to I-20

| Invariant | Canonical case(s) | Primary oracle |
|---|---|---|
| I-01 graph deny | NRM-004/005, API-001–008 | O0/O3 + spy |
| I-02 missing/raising validator | NRM-001–003/009 | O3/O6 |
| I-03 math/text unchanged | NRM-006–008, API-009 | O3 |
| I-04 original route immutable | API-011 | O1 |
| I-05 non-graph identity | API-009 | O1 |
| I-06 same sanitized route | API-002 | O1 |
| I-07 planner/orchestrator consistency | API-002 | O2 |
| I-08 graph absent from plan | API-001/004 | O1/O2 |
| I-09 non-graph candidates preserved | API-005/015 | O2 |
| I-10 compatibility conversion preserves diagnostic | API-012 | O0 |
| I-11 execution status not overwritten | API-013 | O0/O2 |
| I-12 successful graph-request lesson text-only | API-003/004/010 | O3/O0 |
| I-13 generation failure has no lesson status | API-014 | O0 |
| I-14 guest path no persistence | PERSIST-002/006 | O4 |
| I-15 authenticated persistence matches response | PERSIST-001 | O4 |
| I-16 persistence failure cannot claim saved | PERSIST-004 | O0/O4 |
| I-17 selected subject survives | API-015 | O1/O2 |
| I-18 model graph on non-graph route denied | API-016 | O3 |
| I-19 no environment override | API-017 | O0/O3 |
| I-20 request cannot expose authorization | API-017 | O0 |

### 4.4 Failure injections FI-01 to FI-20

| Failure injection | Canonical case | Expected assertion |
|---|---|---|
| FI-01 router returns ok=false | API-018 | no plan/execute/generate/persist |
| FI-02 invalid token | API-019 | 401 before _create_lesson; no guest fallback |
| FI-03 rate limit exceeded | API-020 | 429/Retry-After; no provider call |
| FI-04 graph import unavailable | NRM-009/API-006 | import succeeds; graph denied |
| FI-05 validator returns None | NRM-002 | graph text fallback |
| FI-06 validator raises | NRM-003 | exception contained; graph text fallback |
| FI-07 planner returns unsuccessful plan | API-021 | invalid plan; no execution using original route |
| FI-08 orchestrator returns invalid_plan | API-007 | status remains distinct; graph denied |
| FI-09 graph registry spy raises if called | API-004/005 | spy call count zero |
| FI-10 non-graph arithmetic controlled failure | API-013 | execution_failed/partial preserved |
| FI-11 provider unavailable | GEN-008/012 | lesson_generation failure; no placeholder |
| FI-12 model emits graph draw | API-003/016 | normalizer downgrades |
| FI-13 Supabase returns no session | PERSIST-003 | saved=false |
| FI-14 Supabase raises | PERSIST-004 | safe error; no false save |
| FI-15 guest persistence attempt | PERSIST-002 | zero writes |
| FI-16 graph-like environment flag | API-017 | no change to deny |
| FI-17 route mutation attempt | API-011 | original deep snapshot unchanged |
| FI-18 mixed graph + arithmetic | API-005 | arithmetic retained |
| FI-19 selected subject override | API-015 | selected subject/payload preserved |
| FI-20 invalid lesson/minimum steps | API-014/GEN-005 | failure envelope; no partial save/status |

### 4.5 Security invariants SEC-01 to SEC-18 and negative cases SEC-T01 to SEC-T20

| Security item | Canonical case | Primary oracle |
|---|---|---|
| SEC-01 client fields cannot set auth | API-017 | O0 |
| SEC-02 graph_expression is not auth | API-001/004 | O1/O2 |
| SEC-03 selected subject cannot bypass | API-015 | O1/O2 |
| SEC-04 original route immutable | API-011 | O1 |
| SEC-05 same sanitized route | API-002 | O1 |
| SEC-06 plan validation strict | API-002/021 | O2 |
| SEC-07 public API never calls graph handler | API-004/005 | registry spy |
| SEC-08 default-deny normalizer | NRM-004/005 | O3 |
| SEC-09 missing/raising validator deny | NRM-001–003 | O3 |
| SEC-10 model graph always downgraded | API-003/016 | O3 |
| SEC-11 non-graph draw intact | NRM-006–008 | O3 |
| SEC-12 authorization per-call | NRM-004/005 + CONC-003 | O3/O8 |
| SEC-13 environment cannot enable | API-017 | O0/O3 |
| SEC-14 status model-owned output ignored | API-003/017 | O0 |
| SEC-15 diagnostic metadata not auth | API-017 | O0 |
| SEC-16 safe non-graph execution retained | API-005/015 | O2 |
| SEC-17 internal direct handler out of G1 public scope | REG-ENGINE-001 | unchanged internal registry test |
| SEC-18 no graph geometry returned/persisted | API-003/010 + PERSIST-007 | O3/O4 |

Security-negative mapping (every ID is explicit):
- SEC-T01 → API-017;
- SEC-T02 → API-017;
- SEC-T03 → API-001;
- SEC-T04 → API-015;
- SEC-T05 → API-002;
- SEC-T06 → API-011;
- SEC-T07 → API-003;
- SEC-T08 → API-016;
- SEC-T09 → NRM-001;
- SEC-T10 → NRM-003;
- SEC-T11 → NRM-009;
- SEC-T12 → NRM-009;
- SEC-T13 → API-017;
- SEC-T14 → CONC-003;
- SEC-T15 → API-003;
- SEC-T16 → API-017;
- SEC-T17 → API-005;
- SEC-T18 → REG-ENGINE-001;
- SEC-T19 → COMPAT-006;
- SEC-T20 → API-012.

API-017 must set multiple plausible graph-enable-like environment names only inside a scoped environment patch and prove no authorization input is read from them. Do not invent a production environment variable; use names listed in the security threat catalogue or arbitrary test-only names that the implementation is required to ignore.

### 4.6 Backward compatibility BC-01 to BC-20

| Compatibility case | Canonical case | Scope |
|---|---|---|
| BC-01 legacy response without visual_status | COMPAT-001 | existing browser/API consumer regression; no frontend source edit |
| BC-02 text-only graph lesson with recognized status | API-003/COMPAT-002 | API payload contract |
| BC-03 extra engine_execution diagnostic | COMPAT-003 | API payload contract |
| BC-04 unknown top-level field | COMPAT-004 | response schema permissiveness |
| BC-05 unknown lesson field | COMPAT-005 | normalized lesson field policy |
| BC-06 unknown future visual_status enum | COMPAT-006 | consumer must not infer graph authorization; browser proof limited to existing E2E |
| BC-07 unknown graph_capability status | COMPAT-007 | no execution/rendering inferred |
| BC-08 DEGRADED_TEXT_ONLY plus graph draw | API-003 | server contract rejects contradiction |
| BC-09 graph requested but metadata absent | API-004/012 | server contract fails |
| BC-10 non-graph request unchanged | API-009 | API response |
| BC-11 non-graph route identity | API-009 | existing engine lesson context test |
| BC-12 graph route copy | API-001/002/011 | API route contract |
| BC-13 selected subject override | API-015 | API route contract |
| BC-14 mixed graph + arithmetic | API-005 | real arithmetic |
| BC-15 generation failure no lesson status | API-014 | API failure envelope |
| BC-16 authenticated persistence | PERSIST-001 | captured PostgREST body |
| BC-17 guest response/no persistence | PERSIST-002/006 | API boundary |
| BC-18 voice failure does not destroy lesson | REG-VOICE-001 | existing unchanged test |
| BC-19 direct graph handler remains internal diagnostic | REG-ENGINE-001 | existing unchanged test |
| BC-20 math/text teaching sequence remains intact | REG-SEQUENCE-001 | existing unchanged test |

COMPAT-001 and COMPAT-006 cannot be upgraded to a new browser guarantee by API-only tests. They are limited to existing E2E regression evidence unless the owner separately authorizes frontend test changes.

## 5. Existing test reuse and exact file boundary

### 5.1 Existing tests to refactor or extend

| Existing module | Current baseline methods | G1 treatment |
|---|---:|---|
| tests/test_lesson_graph_normalization_safety.py | 4 | refactor graph-retention assumptions into default-deny tests; retain finite-axis behavior only in an explicitly authorized internal branch if owner approves |
| tests/test_teaching_sequence_contract.py | 5 | unchanged regression |
| tests/test_engine_lesson_context.py | 7 | unchanged non-graph route identity and engine-context regression |
| tests/test_student_access_boundaries.py | 7 | unchanged auth/guest regression; add only if exact scope approved |
| tests/test_lesson_voice_failure_isolation.py | 1 | unchanged voice failure regression |
| tests/test_task_planner.py | 16 | unchanged planner graph capability declaration test |
| tests/test_execution_plan_binding.py | 8 | unchanged route/plan binding regression |
| tests/test_engine_registry.py | 13 | unchanged internal direct graph handler diagnostic |
| tests/test_lesson_generation_diagnostics.py | 2 | unchanged generation diagnostics; check optional arg compatibility |
| tests/test_assessment_generation_limits.py | 14 | add assessment prompt projection assertion only |
| tests/test_lesson_generation_failure.py | 2 | unchanged no-placeholder failure regression |
| tests/test_vercel_api.py | 3 | unchanged HTTP smoke regression |
| tests/test_vercel_entrypoint.py | 2 | unchanged route registration regression |

Method counts above are source-level definitions at the pinned baseline, not proof of test execution.

### 5.2 New focused API module

Proposed new file: tests/test_api_graph_fail_closed.py.

It should contain unittest.TestCase classes/methods for:
- API-001 through API-021;
- GEN-001 through GEN-012;
- PERSIST-001 through PERSIST-008;
- CONC-001 through CONC-006;
- applicable FI/SEC/COMPAT subcases.

Avoid duplicating assertions when a canonical case already covers a requirement. Use subTest only when each subcase has a stable independent ID and failure message.

### 5.3 Exact implementation boundary

This traceability document does not expand the G1 source/test diff approved for owner review in Batch 451:
- production source: src/ai_engine.py and api/index.py;
- tests: tests/test_lesson_graph_normalization_safety.py, new tests/test_api_graph_fail_closed.py, tests/test_assessment_generation_limits.py;
- tests/test_engine_lesson_context.py remains unchanged;
- all other existing modules are regression evidence, not approved edit targets.

If a requirement appears to need another changed file, mark it as an evidence dependency or request a separate owner decision. Do not silently expand the diff.

## 6. Test discovery and CI collection contract

The pinned workflow audit establishes the core Python command: python -m unittest discover -s tests -v, on Python 3.12.

The new API test module must:
- use the exact test_api_graph_fail_closed.py filename;
- define tests inside unittest.TestCase subclasses;
- use test_* method names;
- avoid pytest fixtures/markers and module-level pytest functions;
- import cleanly during discovery;
- avoid provider credentials, live Supabase, network or live benchmark.

The existing core workflow installs root requirements and optional science-core packages, so missing optional graph imports must be proven through the isolated child-process case NRM-009. Do not infer missing dependencies from the CI environment.

The workflow static audit is not a test result. A future implementation receipt must include actual run IDs, collection counts and job outputs.

## 7. Test result semantics and evidence receipt

Every future test execution record must include:
- source commit SHA;
- exact test module and canonical case IDs;
- Python version;
- FastAPI, Starlette, AnyIO, HTTPX and Groq versions where applicable;
- dependency tier (T0 root-only, T1 partial, T2 science-core, isolated import-blocked);
- exact command;
- collected test count;
- passed/failed/skipped/error counts;
- provider/network/database access flags;
- test artifact or log digest;
- environment sanitization receipt;
- source/test file diff SHA.

Status vocabulary:
- NOT_COLLECTED: test file/method absent from runner discovery;
- NOT_RUN: collected or planned, but no execution record exists;
- PASS: executed and all declared assertions passed;
- FAIL: assertion or unexpected exception failed;
- ERROR: environment/setup/import failure prevented valid assertion;
- SKIP: explicit documented skip reason;
- BLOCKED: approval or prerequisite missing.

Do not use "pass" for a test design, static collection audit or manual source inspection.

## 8. Coverage and release gates

A requirement is COVERED only if:
1. at least one canonical case exists;
2. its source boundary is correct;
3. its primary oracle is independent of the code path being tested;
4. the case is collected by the actual CI command;
5. it executes in the required dependency tier;
6. its result is PASS against the pinned source/implementation commit;
7. no critical negative control is skipped.

Coverage percentages are descriptive only. G1 cannot be declared complete by a high count if one critical security case (e.g. graph handler non-invocation, default-deny, route-copy identity, guest no-write) is absent.

Critical zero-tolerance gates:
- zero graph handler calls from public API;
- zero graph draw accepted by public API generation;
- zero graph authorization input from client/environment/model metadata;
- zero route mutation;
- zero guest persistence calls;
- zero false saved=true;
- zero fake response cross-consumption in concurrency tests;
- zero live provider/Supabase/network calls in deterministic CI tests.

## 9. Unresolved decisions

- How to reconcile the three distinct contracts: base prompt exactly 1 unit, correction prompt 1–3, normalizer 1–4. G1 fixture remains exactly 1; product prompt alignment is separate.
- Whether explicit graph authorization remains available only for isolated normalizer tests or a future internal production path needs a separately authorized gate.
- Whether browser compatibility cases BC-01/06/07 need new E2E assertions; frontend tests are outside the approved G1 diff.
- Whether to include GEN-001–012 in the focused API module or a separate test file; separate file would require scope approval.
- Whether threadpool concurrency tests belong in G1 or a later runtime-capacity batch; no production thread limit is approved.
- Whether a second test runner or dependency pinning proposal is needed; current CI uses unittest.

## 10. Next research batch

**Next Batch 459 — D-01 G1 Test Fixture Inventory, Deterministic Payload Goldens and Test-Data/Oracle Separation.**

- Derive the minimal four-step lesson fixture from the actual prompt/normalizer schema without embedding synthetic graph-engine output.
- Define response payload golden files or inline constants with stable digests, while avoiding large duplicate JSON fixtures.
- Separate expected route/plan/persistence values from implementation-generated outputs to prevent circular oracles.
- Define test fixture ownership, immutability, cleanup and secret/data provenance rules.
- Reconcile the graph-expression fixture with the actual pinned graph expression cleaner and default-deny downgrade path.
- Documentation-only; no fixture, source, test, dependency, CI or deployment changes.

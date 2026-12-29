# D-01 G1 Adversarial Source-Diff Review, Error-Precedence Matrix and Minimal Regression Blast Radius — Batch 463

**Document ID:** MINDLOOM-ARCH-468  
**Research batch:** 463  
**Status:** IN_RESEARCH / DRAFT — adversarial design review; no source/tests/fixtures changed or executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–467  
**Decision:** G1 implementation remains PENDING explicit owner approval

---

## 1. Executive result

This batch challenges the exact G1-A/B/C design against the real planner/orchestrator/registry call path, nested payload aliasing, all 20 failure injections and downstream assessment consumption.

Four refinements are required before implementation:

1. **Use a deep copy for graph-request execution routes, not a shallow copy.** ExecutionOrchestrator passes route.engine_payload into GlobalCore.route; GlobalCore passes that same dictionary to the subject engine; DemandDrivenSubjectEngine passes the same payload object to the capability handler. A shallow top-level copy would retain mutable nested aliases. Non-graph route identity must remain unchanged.
2. **Validator failure tests must explicitly set allow_graph_draw=True.** Otherwise the new default-false short circuit would deny before exercising missing/None/raising validator behavior. This is an internal unit-test control only, never a public API parameter.
3. **The graph diagnostic and lesson visual status have different commit points.** Diagnostic is attached to engine_execution after route planning/execution compatibility handling; visual_status is attached only after successful lesson normalization. A generation failure must not produce a lesson status.
4. **Persistence failure is later than lesson success.** If authenticated _sb_request raises, the current outer API handler returns its safe HTTP 503. Do not claim the generated lesson was saved or return saved=true.

The G1 change remains confined to the two production source files and three test files already proposed. No frontend, migration, dependency, CI, internal graph-engine or database schema change is justified by this review.

## 2. Deep-copy correction: nested payload aliasing

### 2.1 Source proof

The pinned call chain is:

1. TaskPlanner reads route.engine_payload and checks that it is a non-empty dict.
2. ExecutionOrchestrator.execute reads route.engine_payload and passes that object to get_global_core().route(subject, capability, engine_payload).
3. GlobalCore.route passes payload directly to engine.execute(capability, payload).
4. DemandDrivenSubjectEngine.execute passes the same payload object to handler(payload).

There is no defensive copy at these boundaries in the pinned source.

Therefore a graph-request route that is only copied with dict(original_route) still shares its nested engine_payload object with original_route. A subject handler that mutates a nested list/dict could mutate the route returned to the client, violating I-04.

### 2.2 Corrected G1 route construction

For non-graph routes:
- execution_route = original_route;
- no copy;
- preserve existing route object identity.

For graph-request routes:
- execution_route = copy.deepcopy(original_route);
- remove only execution_route["graph_expression"];
- preserve all non-graph route values;
- pass the exact same execution_route object to planner and orchestrator;
- never mutate original_route.

The source route originates from JSON-decoded QuestionRouter output and API-owned JSON-compatible selected-subject fields. Deep copying this bounded JSON-compatible structure is appropriate. It avoids a new serialization round-trip and preserves list/dict/string/bool/number values.

Do not deep-copy every non-graph route; that would alter the existing non-graph identity contract and increase unnecessary work.

### 2.3 Required adversarial test

Add a route-copy test with:
- graph_expression present;
- engine_capability set to a declared subject capability;
- engine_payload containing a nested dict/list;
- a controlled GlobalCore proxy that mutates a nested payload value and returns a failure result, not a fabricated success.

Assertions:
- the route returned to the client retains graph_expression;
- the original nested engine_payload remains byte/value-equivalent to its deep snapshot;
- planner and orchestrator receive the same deep-copied execution_route object;
- graph_expression is absent from execution_route;
- nested engine_payload values are equal but object identities differ;
- the controlled handler failure is reported normally.

This test isolates copy safety. API-002 separately uses the real GlobalCore/registry path for normal execution.

### 2.4 Cross-document correction

This finding supersedes the shallow-copy recommendations in earlier route-copy drafts. Documents 450, 452, 456, 461 and 462 were updated to require a deep copy for graph requests only. The non-graph identity behavior is unchanged.

## 3. Validator adversarial review

### 3.1 Short-circuit behavior

The intended predicate is logically:

- allow_graph_draw must be exactly True;
- expression must be a string;
- graph count must be below the existing cap;
- validator must be callable;
- validator must return a non-empty string;
- any validator exception means denial.

When allow_graph_draw is false or omitted, the normalizer can short-circuit without calling the validator. That proves default-deny, but it does not exercise validator failure handling.

### 3.2 Correct test inputs

| Case | allow_graph_draw | Validator state | What it proves |
|---|---:|---|---|
| NRM-001 | true | unavailable / None | explicit internal request still denied without validator |
| NRM-002 | true | returns None | rejected expression denied |
| NRM-003 | true | raises | exception contained; graph denied |
| NRM-004 | omitted | returns valid string | default is deny |
| NRM-005 | false | returns valid string | explicit false denies |
| NRM-009 | true in isolated child | import blocked | missing optional import cannot become permission |
| Additional negative | true | returns False | non-string result rejected |
| Additional negative | true | returns empty string | empty validator result rejected |
| Additional negative | true | returns dict/list | non-string result rejected |

The authorized positive cleaner case is an isolated internal normalizer diagnostic only. It must not be wired to API request data, environment variables, route metadata or the cached AIEngine object.

## 4. Failure-precedence matrix

The table separates HTTP request admission, routing/execution, lesson generation, persistence and later assessment. A graph diagnostic does not override these stages.

| Order | Stage | Failure | Current/public outcome | Graph diagnostic? | Lesson visual_status? | Persistence? |
|---:|---|---|---|---|---|---|
| 0 | Request validation | empty question / schema violation | HTTP 422 | no | no | no |
| 1 | Authentication | invalid supplied token | HTTP 401; no guest fallback | no | no | no |
| 2 | Rate limit | request denied | HTTP 429 with Retry-After | no | no | no |
| 3 | Question routing | route ok=false | existing question_routing failure object | no; graph intent not established | no | no |
| 4 | Selected subject | supported/unsupported override | existing route selection behavior | not yet | no | no |
| 5 | Graph gate | graph_expression truthy | execution route deep copy without graph_expression | yes, requested=true | not yet | no |
| 6 | Planner | plan invalid / capability not declared | orchestrator invalid_plan or existing plan error | yes if graph requested | not yet | no |
| 7 | Orchestrator | no_matching_capability | existing conversion to handled_by_global_ai_engine | yes if graph requested; attach after conversion | not yet | no |
| 8 | Orchestrator | execution_failed / partially_executed / invalid_plan | preserve exact execution status | yes if graph requested; do not overwrite | not yet | no |
| 9 | Lesson generation | provider unavailable / invalid JSON / invalid sequence / fewer than 3 steps | existing lesson_generation failure object | yes if graph requested | no | no |
| 10 | Lesson success | valid normalized lesson | existing success response | yes if graph requested | DEGRADED_TEXT_ONLY if graph requested; absent otherwise | guest no-write; authenticated next |
| 11 | Auth persistence | no session representation | existing success response with saved=false | retained | retained in lesson | write attempted; no session row |
| 12 | Auth persistence | PostgREST raises | outer safe HTTP 503 | not guaranteed in outer 503 | not returned | no saved=true |
| 13 | Later assessment | assessment generation/reuse failure | existing assessment route error | not used for auth | persisted lesson unchanged | no lesson mutation |

### 4.1 Critical precedence rules

- Request validation/auth/rate limiting happen before route generation; no graph diagnostic can exist at those stages.
- A router failure occurs before graph_requested is derived; do not infer graph intent from raw learner text.
- A planner or orchestrator failure does not authorize graph execution and does not suppress the graph diagnostic if a valid graph-request route already exists.
- no_matching_capability compatibility conversion must happen before graph_capability is attached, or the diagnostic must be copied into the replacement execution object.
- Lesson-generation failure keeps graph_capability but never creates lesson.visual_status.
- Lesson success adds visual_status before the persistence payload is built.
- Persistence failure must not create saved=true or change the lesson into a success response.
- Assessment generation is a later independent request and cannot change the stored lesson or retroactively change graph status.

## 5. All 20 failure injections: exact stage and blast radius

| FI | Injection | Earliest affected stage | Required result | Must not happen |
|---|---|---|---|---|
| FI-01 | QuestionRouter returns ok=false | 3 | question_routing failure | planner, orchestrator, lesson generation, persistence |
| FI-02 | Invalid Authorization | 1 | HTTP 401 | guest fallback or AI call |
| FI-03 | Rate limit denied | 2 | HTTP 429 + Retry-After | AI call or persistence |
| FI-04 | graph_spec import blocked | 5/normalizer | default-deny text fallback | graph accepted due missing validator |
| FI-05 | validator returns None | normalizer | graph downgraded | exception or graph retention |
| FI-06 | validator raises | normalizer | graph downgraded | exception escapes |
| FI-07 | planner returns unsuccessful plan | 6 | orchestrator invalid_plan; generation follows existing behavior | fallback to original graph route |
| FI-08 | orchestrator invalid_plan | 8 | preserve invalid_plan | graph status replacing execution status |
| FI-09 | graph registry spy would fail if called | 7/8 | spy count zero | graph_engine execution |
| FI-10 | safe_arithmetic controlled failure | 8 | execution_failed/partially_executed as appropriate | graph status overwrites arithmetic status |
| FI-11 | provider unavailable | 9 | lesson_generation failure | placeholder/synthetic lesson |
| FI-12 | model emits graph draw | 9/normalizer | graph draw downgraded | model metadata authorizes graph |
| FI-13 | Supabase returns no session row | 11 | saved=false | saved=true without representation |
| FI-14 | Supabase raises | 12 | existing safe HTTP 503 | false saved=true or guest fallback |
| FI-15 | guest persistence spy | 10 | zero writes | learning_sessions/activity_events write |
| FI-16 | graph-like environment flags set | 5/normalizer | no effect; graph denied | environment enables graph |
| FI-17 | nested route payload mutation attempt | 5–8 | original route remains unchanged | nested alias mutation leaks to response |
| FI-18 | mixed graph + arithmetic | 5–8 | arithmetic still planned/executed normally | graph action or graph status overwrites arithmetic |
| FI-19 | selected subject override | 4–8 | selected subject/domain_query payload preserved in deep copy | selected subject lost or graph restored |
| FI-20 | invalid lesson / fewer than 3 valid steps | 9 | lesson_generation failure | partial lesson, visual_status or persistence |

### 5.1 FI-07 nuance

TaskPlanner.plan returns an error object when a capability is not declared or the route is invalid. _create_lesson still passes that plan to ExecutionOrchestrator.execute; the orchestrator validates it and returns invalid_plan. Current _create_lesson then continues to AIEngine.generate_lesson using the execution context. G1 must preserve this existing behavior unless a separate reliability decision changes it.

### 5.2 FI-10 nuance

EngineRegistry.execute catches handler exceptions and returns execution_error. ExecutionOrchestrator then computes the aggregate status:
- execution_failed if all attempted capabilities fail;
- partially_executed if at least one succeeds and one fails;
- executed if all succeed;
- no_matching_capability if no execution candidate exists.

Graph denial remains a separate graph_capability diagnostic.

## 6. Deep route-copy blast radius

The deep copy is only needed when graph_requested is true because only that path changes the route before execution. It protects:
- nested engine_payload dictionaries;
- nested lists inside extracted payloads;
- future subject handlers that mutate their input;
- the response route retained as source evidence.

It does not:
- deep-copy AIEngine or orchestrator objects;
- change non-graph route identity;
- change TaskPlanner's declared capabilities;
- change the internal graph handler;
- create a new route schema;
- change selected-subject override semantics.

The copy should happen after selected-subject override and level assignment, immediately before planning.

## 7. Assessment metadata failure precedence and projection

The assessment endpoint loads lesson_content after auth/session ownership checks. It then validates that steps exist and builds a provider prompt.

G1 should project the lesson to exactly title and steps before serialization. The projection must happen after the session is loaded and before the prompt string is created.

The assessment request must:
- preserve title;
- preserve every lesson step;
- preserve draw and sequence content;
- exclude visual_status;
- exclude graph_capability/engine_execution;
- exclude provider diagnostics and generation attempts.

Assessment failure must not mutate lesson_content, saved status or the original lesson object. This is a prompt-boundary isolation test, not an authorization decision.

## 8. Minimal regression blast radius

### 8.1 Production files

Only:
- src/ai_engine.py;
- api/index.py.

### 8.2 Test files

Only:
- tests/test_lesson_graph_normalization_safety.py;
- tests/test_api_graph_fail_closed.py (new);
- tests/test_assessment_generation_limits.py.

### 8.3 Existing tests to run unchanged

- tests/test_teaching_sequence_contract.py;
- tests/test_engine_lesson_context.py;
- tests/test_student_access_boundaries.py;
- tests/test_lesson_voice_failure_isolation.py;
- tests/test_task_planner.py;
- tests/test_execution_plan_binding.py;
- tests/test_engine_registry.py;
- tests/test_output_validator.py;
- tests/test_lesson_generation_diagnostics.py;
- tests/test_lesson_generation_failure.py;
- tests/test_vercel_api.py;
- tests/test_vercel_entrypoint.py;
- tests/test_question_router.py;
- app/tests/e2e/lesson-playback.spec.ts.

The direct graph_engine planner/registry tests remain internal capability diagnostics. They do not prove public API graph execution or visualization readiness.

### 8.4 Explicitly excluded

- frontend graph renderer/status banner;
- graph_spec algorithm changes;
- graph_engine handler removal;
- database migration or JSONB schema changes;
- new dependencies or optional dependency installation;
- provider timeout/concurrency redesign;
- rate-limit redesign;
- new logging backend/metrics;
- unrelated subject-engine changes;
- deployment, merge or production rollout.

## 9. Adversarial source-diff review checklist

- [ ] graph_requested is derived once from post-selection original_route.
- [ ] Non-graph route object identity is preserved.
- [ ] Graph route uses copy.deepcopy on the JSON-compatible route.
- [ ] Only graph_expression is removed from execution_route.
- [ ] Nested engine_payload is not shared with original_route.
- [ ] Same execution_route object reaches TaskPlanner and Orchestrator.
- [ ] No fallback retries with original_route.
- [ ] Graph handler spy observes zero calls.
- [ ] Real safe_arithmetic remains executable.
- [ ] _normalize default is false and only literal True can enable internal branch.
- [ ] Missing/None/False/empty/non-string/raising validator all deny.
- [ ] generate_lesson never exposes authorization.
- [ ] graph_capability is attached after no_matching conversion.
- [ ] execution.status is never overwritten by graph status.
- [ ] visual_status is attached only after successful normalization.
- [ ] failure response has no lesson visual_status.
- [ ] guest path performs no persistence.
- [ ] authenticated persistence receives the exact returned lesson.
- [ ] persistence exception never claims saved=true.
- [ ] assessment prompt includes title/steps only.
- [ ] no live provider, Supabase, network or account is used in deterministic tests.

## 10. Next research batch

**Next Batch 464 — D-01 G1 Source Patch Pseudocode, Exact Function-Level Change Order and Review Checklist.**

- Produce concise before/after pseudocode for each changed function, including deep route copy and assessment projection.
- Specify the minimal import and helper changes and exact placement of graph status fields.
- Define code-review checks for accidental route mutation, mutable shared authorization, status overwrite and assessment metadata leakage.
- Reconcile all source changes with the approved G1-A/B/C exit gates.
- Documentation-only; no source, tests, fixtures, dependencies, CI or deployment changes.

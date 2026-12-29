# D-01 G1 Full Consumer/Contract Inventory and Backward-Compatibility Test Design — Batch 446

**Document ID:** MINDLOOM-ARCH-451  
**Research batch:** 446  
**Status:** IN_RESEARCH / DRAFT — consumer inventory and compatibility tests; no implementation or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–450  
**Decision:** G1 implementation PENDING explicit owner approval

---

## 1. Executive result

The in-repository consumer inventory identifies one production browser consumer of `POST /api/lesson`: `app/page.tsx`. The API is also exercised by focused Python tests, a browser E2E fixture and deployment smoke tests. No separate generated API client or shared response-schema package appears in the audited source tree.

The key compatibility findings are:

1. `app/page.tsx` casts JSON to a local `Lesson` type, then spreads the top-level response and nested lesson object. Additive optional fields are retained at runtime, but are not represented in the current TypeScript type or displayed.
2. `tests/test_engine_lesson_context.py` directly calls `_create_lesson` and asserts that a non-graph route object is passed unchanged to the orchestrator. Therefore G1 must create a sanitized copy only when graph was actually requested; non-graph object identity and call wiring remain unchanged.
3. `tests/test_task_planner.py` explicitly expects TaskPlanner to plan graph_engine when graph_expression exists, and `tests/test_engine_registry.py` explicitly executes the direct graph handler. G1 is an API boundary gate, not a global removal of graph capability. These tests should remain intact and continue to describe the internal handler/planner behavior.
4. Four existing graph normalization tests expect graph output by default and are directly affected by default-deny. Other lesson sequence tests use math/text draws and should remain unaffected.
5. Existing persisted lessons may not contain `visual_status`. The field must remain optional and old lesson JSON must continue to load.

G1 can remain backward-compatible without changing the frontend, API top-level shape or Supabase schema, provided the nested status fields are additive and the non-graph route path is unchanged.

## 2. Inventory method and scope

Inspected the full Git tree at source baseline `9fc8cbb210a758fcd88481487e007f64ad81f6ac` (227 entries, not truncated) and fetched the response-producing API, production browser page, relevant E2E fixture, response-boundary tests, route/planner/orchestrator tests and persistence migration.

Search targets:
- `/api/lesson`;
- `_create_lesson`;
- `engine_execution`;
- `lesson_content`;
- `LessonRequest`;
- `generate_lesson`;
- local TypeScript lesson response types;
- test fixtures and route stubs.

The inventory is bounded to this pinned repository tree. It is not a claim about external clients or deployments outside this repository.

## 3. Production consumer inventory

### 3.1 Browser application — app/page.tsx

**Blob SHA:** `f7d68ad56c91dab01ecaef646b1252cc7ca33fc1`

Observed behavior:
- sends POST to `/api/lesson`;
- reads JSON as `unknown`, then casts it to local `Lesson`;
- rejects non-2xx, `ok !== true`, or missing lesson steps;
- calls `setLesson({ ...data, lesson: { ...data.lesson, ... } })`;
- preserves top-level and nested properties via object spread;
- normalizes lesson title, step say text, and draw type/content/expression;
- board rendering reads step draw and teaching sequence;
- does not read `engine_execution`, `visual_status` or graph capability diagnostics.

Current local type:
- `Lesson.ok`;
- optional `error` and `detail`;
- optional `lesson.title` and required `lesson.steps`;
- optional `route.subject/level/language`;
- optional `session` and `saved`.

The type does not declare `engine_execution` or `lesson.visual_status`. This is a type-surface limitation, not a runtime field-stripping behavior. Because the response and nested lesson are spread, additive keys remain in state. The app currently does not render a status notice.

### 3.2 Browser E2E — app/tests/e2e/lesson-playback.spec.ts

**Blob SHA:** `2d1bf54d8587320f20d7eae4827344d5a7574610`

- stubs `/api/lesson` with a non-graph lesson;
- verifies synchronized audio/captions and board writing;
- verifies guest mode keeps sequence writing available without voice;
- does not parse a generated OpenAPI schema or enforce an exact response-key allowlist.

G1 must not change the existing non-graph E2E fixture or its playback expectations. A separate graph-status response fixture can be added only if frontend test scope is approved; no UI change is required to validate the API contract.

### 3.3 Persisted lesson consumer — /api/assessment/generate

The assessment-generation endpoint is a second consumer of the persisted lesson object (not a direct /api/lesson response consumer). It loads `learning_sessions.lesson_content`, checks for steps, serializes the entire object and includes it in the assessment-model prompt. If G1 adds `lesson.visual_status`, the operational metadata would otherwise be included in the model input. Require a content-only projection (title and steps) before prompt serialization and add a test that the status/graph diagnostic metadata is excluded while lesson content remains present.

Relevant test: `tests/test_assessment_generation_limits.py` (blob SHA `b93917f6f500b6ac7bb8df122c1c7ee75c473fbc`) stubs a persisted lesson and calls `/api/assessment/generate`; extend its test design to cover metadata exclusion.

### 3.4 No separate shared API client identified

The audited TypeScript/JavaScript source tree contains `app/page.tsx`, `app/lesson-audio.mjs`, `app/lesson-audio.d.mts`, `lib/supabase.ts`, Next configuration and test files. No separate generated MindLoom API response client or schema module was identified in this tree.

The app page is therefore the production response consumer found in this source scope.

## 4. Python response/API test inventory

| File | Blob SHA | Relationship to /api/lesson | G1 treatment |
|---|---|---|---|
| `tests/test_engine_lesson_context.py` | `006e342b3d978d949a06b9df7b1af80b76f9b986` | Calls `_create_lesson` directly; checks engine context and exact orchestrator call with original route | Keep unchanged as the non-graph route-identity regression; graph-copy assertions belong in the new focused API test module. |
| `tests/test_student_access_boundaries.py` | `aee43e8af986283c507297df9f1c99e3d4c9d2e2` | HTTP guest/auth access boundary; stubs `_create_lesson` and checks exact return payload | Existing equality tests unchanged; add graph behavior only in real _create_lesson tests |
| `tests/test_lesson_voice_failure_isolation.py` | `09c812bb8c6454ffab970a2167b7731de830bb95` | HTTP lesson response plus separate voice failure; checks lesson remains readable | Additive nested metadata must not change lesson steps or voice isolation |
| `tests/test_vercel_api.py` | `b998a84850a28334ef4d3602b19860d061382d97` | HTTP health, empty question and max-length smoke tests | No current response-shape assertion; retain |
| `tests/test_vercel_entrypoint.py` | `856b61db435d39b2ed41c09d6b00807cd3848b64` | Checks required API route registration | Retain; no route rename |
| `tests/test_lesson_graph_normalization_safety.py` | `ec259c60cec9eca83d146ad358d742d26296c3f8` | Direct normalizer tests; four expect graph retained | Refactor to default-deny + explicit authorized-branch axis tests |
| `tests/test_teaching_sequence_contract.py` | `8b94e43af058427c90eee6b918d8861516a0585c` | Calls normalizer with math/text lesson fixtures | Must remain unchanged and pass |
| `tests/test_task_planner.py` | `0a4b299d9dfa61bbd13aa635b7385c9a1f866eb1` | Planner test expects graph_expression to plan graph_engine | Keep unchanged; G1 does not globally alter planner |
| `tests/test_execution_plan_binding.py` | `819248f95906ab3df9ad45ef254e1936bda227ca` | Tests planner/orchestrator plan binding and exact route candidates | Keep unchanged; add sanitized-route integration separately |
| `tests/test_engine_registry.py` | `db273ee684a81c5242cf63791b7d714dc388df89` | Direct graph engine execution test | Keep as internal handler diagnostic; not public API readiness evidence |
| `tests/test_lesson_generation_diagnostics.py` | `595d6766f6218d7610d28abd22145d49ead588df` | Tests AI lesson generation diagnostics, not API response consumption | Retain; ensure optional new generate_lesson argument is backward-compatible |
| `tests/test_assessment_generation_limits.py` | `b93917f6f500b6ac7bb8df122c1c7ee75c473fbc` | Consumes persisted lesson_content through /api/assessment/generate | Add prompt projection assertion: keep title/steps, exclude visual_status/operational metadata |
| `tests/test_lesson_generation_failure.py` | `b7851665849af938073b9d77ee2e70fee9cdc3a4` | Tests AI generation failure/no placeholder lesson | Retain; failure response remains lesson-less |
| `tests/test_vercel_api.py` and `tests/test_student_access_boundaries.py` | above | API endpoint wrappers and authentication boundaries | Keep guest/auth behavior unchanged |

Additional adjacent tests:
- `tests/test_engine_lesson_context.py` tests that validated execution context reaches lesson generation.
- `tests/test_lesson_voice_failure_isolation.py` proves a voice failure does not destroy an already generated lesson.
- `tests/test_response_contract.py` covers a separate general-response block contract; it is not the lesson response schema.
- `app/tests/lesson-audio.test.mjs` tests timeline helpers on lesson-step arrays, not the API envelope.
- `tests/test_supabase_api_key_headers.py` covers Supabase request headers, not lesson JSON structure.

## 5. Planner and direct-engine contract boundary

G1 must not change these internal contracts:

- TaskPlanner continues to add `graph_engine` when a route has `graph_expression`.
- ExecutionOrchestrator continues to require its plan to match route-derived candidates.
- EngineRegistry continues to register the direct graph handler.
- Direct graph handler tests continue to run in their own dependency-enabled environment.

The API-level graph gate is responsible for passing a sanitized execution route to both planner and orchestrator. This avoids weakening or special-casing their independent validation.

For non-graph requests, preserve the current object identity asserted by `test_engine_lesson_context.py`. For graph requests, assert:
- original route still contains graph_expression;
- sanitized copy omits graph_expression;
- planner and orchestrator receive the same sanitized object;
- no graph handler is called through the API.

## 6. Backward-compatibility field policy

### 6.1 Missing optional fields

Older responses and persisted lessons may omit:
- `lesson.visual_status`;
- `engine_execution.graph_capability`.

Clients must continue rendering lesson steps. Missing metadata is not a reason to reject a lesson.

### 6.2 Recognized G1 fields

Graph request, text-only success:
- `lesson.visual_status = DEGRADED_TEXT_ONLY`;
- `engine_execution.graph_capability.requested = true`;
- `engine_execution.graph_capability.executed = false`;
- `engine_execution.graph_capability.status = UNAVAILABLE`;
- `engine_execution.graph_capability.reason = graph_visual_pipeline_not_ready`.

The status object is additive and bounded. It must not include raw errors, graph samples or secrets.

### 6.3 Unknown future fields

- Unknown optional top-level/nested fields must not cause a client parse failure.
- Existing app behavior should ignore unknown fields while retaining the lesson's known fields.
- Future UI may map only known status enum values; unknown status values should be treated as unavailable metadata, not as permission to render graph content.
- Do not infer graph readiness from missing `graph_capability`, a non-empty `graph_expression`, or a successful direct engine test.

### 6.4 Persisted metadata is not assessment content

The assessment endpoint must not treat visual_status or graph_capability metadata as lesson facts. The assessment prompt should contain only the title and steps projection. This does not require a database migration or a frontend change.

### 6.5 Invalid combinations

The API contract test must reject these internally inconsistent states:
- `visual_status = DEGRADED_TEXT_ONLY` with any `draw.type = graph`;
- `graph_capability.executed = true` when G1 readiness is false;
- `requested = false` but a graph capability status is emitted as though a graph was requested;
- `lesson.visual_status` emitted on a failed generation response with no lesson;
- a graph-only request converted to `handled_by_global_ai_engine` while graph diagnostic is dropped.

The client should not be required to repair malformed server output.

## 7. Backward-compatibility test catalogue

| ID | Test | Expected result |
|---|---|---|
| BC-01 | Legacy lesson response without visual_status | accepted and rendered |
| BC-02 | G1 text-only graph lesson with recognized status | accepted; text sequence rendered |
| BC-03 | G1 engine_execution includes graph diagnostic | existing lesson consumer ignores unknown metadata safely |
| BC-04 | Unknown extra field at response top level | no failure |
| BC-05 | Unknown extra field inside lesson | no failure |
| BC-06 | Unknown future visual_status enum | lesson steps remain renderable; no graph authorization |
| BC-07 | Unknown graph_capability.status | no graph execution or rendering is inferred |
| BC-08 | visual_status DEGRADED_TEXT_ONLY with graph draw | server contract test fails |
| BC-09 | graph requested but metadata absent | server contract test fails |
| BC-10 | non-graph request | no graph metadata; existing shape unchanged |
| BC-11 | non-graph route object identity | original object passed to planner/orchestrator as before |
| BC-12 | graph route copy | original unchanged; same sanitized copy to planner and orchestrator |
| BC-13 | selected subject override | selected subject and domain_query payload preserved |
| BC-14 | mixed graph + arithmetic | arithmetic remains planned/executed; graph unavailable metadata remains |
| BC-15 | lesson generation failure | no lesson.visual_status; graph diagnostic remains in failure envelope |
| BC-16 | authenticated persistence | saved lesson_content includes visual_status and no graph geometry |
| BC-17 | guest response | lesson is returned; no session/activity persistence |
| BC-18 | voice generation failure after text lesson | lesson response remains usable and status metadata does not interfere |
| BC-19 | existing direct graph handler test | remains an internal test; no implication of API readiness |
| BC-20 | existing teaching sequence math/text tests | unchanged and pass |

## 8. Signature and call-site compatibility

Current `AIEngine.generate_lesson` has a positional-compatible signature with multiple optional parameters. If G1 adds an authorization parameter:
- append it after existing parameters as keyword-only;
- default it to false;
- do not insert it before existing optional positional parameters;
- the API passes false explicitly for G1;
- no ordinary API input or environment variable can set it true;
- existing callers that do not know the new argument remain valid.

Likewise, `AIEngine._normalize` should preserve one-argument call compatibility by defaulting its new keyword-only authorization parameter to false. Existing math/text normalization calls remain valid.

The G1 API must not expose the authorization parameter in the Pydantic LessonRequest model.

## 9. No schema-generation contract found

The audited repository tree contains no generated OpenAPI client or committed response JSON Schema for `POST /api/lesson`. FastAPI exposes its route and generated OpenAPI at runtime, but no separately versioned lesson-response model is currently used by the app page.

Therefore:
- do not invent a new shared response model just to carry two optional metadata fields;
- if a typed response model is introduced later, it must allow optional additive metadata and preserve current response fields;
- verify the runtime OpenAPI response schema after any future implementation, since the current endpoint return annotation is `dict[str, Any]`.

## 10. CI and runner impact

The current repository has Python tests, Node tests and Playwright E2E tests. The active workflow's collection commands must be checked before implementation; merely adding a test file does not prove it runs.

G1 acceptance must record:
- exact command used for each Python module;
- exact workflow job that collects it;
- Node test command for existing lesson-audio tests if relevant;
- Playwright command and browser configuration if a UI contract test is approved;
- test result and source commit.

Do not widen G1 into a full test-runner migration. A test collection gap must be reported as a separate CI issue.

## 11. Required implementation diff boundary remains unchanged

Batch 443's proposed source/test scope remains:
- `src/ai_engine.py`;
- `api/index.py`;
- `tests/test_lesson_graph_normalization_safety.py`;
- focused new API graph fail-closed test module.

Batch 446 adds test design requirements but does not authorize additional production files. The frontend, response schema, Supabase migration, planner, orchestrator, registry and CI workflow remain out of G1.

The existing `tests/test_engine_lesson_context.py` assertion means non-graph route identity must remain unchanged; the implementation should only construct a route copy for actual graph requests.

## 12. Acceptance checklist

- [ ] Full source tree inventory and direct API response consumers are recorded.
- [ ] app/page.tsx runtime spread behavior is verified.
- [ ] No separate shared API client/schema is introduced without evidence.
- [ ] Existing test modules are mapped to retain/refactor status.
- [ ] Non-graph route identity remains unchanged.
- [ ] Planner and direct graph-handler tests remain unchanged.
- [ ] Legacy stored lessons without visual_status remain readable.
- [ ] Unknown additive metadata does not break existing lesson rendering.
- [ ] Invalid status/draw combinations are rejected by server-side contract tests.
- [ ] New generate_lesson argument is keyword-only/default-false and appended after existing arguments.
- [ ] No frontend, schema, migration, CI or deployment changes occur in G1 without separate approval.

## 13. Approval boundary and next batch

This document is an inventory and test-design artifact. It does not authorize source or test changes.

**Next Batch 447 — D-01 G1 Response-State Machine, Error Precedence and Status Transition Invariants.**

- Define state transitions for graph requested/not requested, graph denied, non-graph execution success/failure, lesson generation success/failure and persistence success/failure.
- Specify precedence when multiple capabilities execute and when no_matching_capability compatibility conversion occurs.
- Define invariants that prevent contradictory status combinations.
- Define table-driven transition tests without synthetic engine success data.
- Documentation-only; no source, tests, frontend, migration, CI or deployment changes.

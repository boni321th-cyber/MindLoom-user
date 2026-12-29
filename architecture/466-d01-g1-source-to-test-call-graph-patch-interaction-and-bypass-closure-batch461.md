# D-01 G1 Source-to-Test Call Graph, Patch Interaction Audit and Hidden Bypass Closure — Batch 461

**Document ID:** MINDLOOM-ARCH-466  
**Research batch:** 461  
**Status:** IN_RESEARCH / DRAFT — pinned source/call-site audit; no implementation, test or CI execution  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–465  
**Decision:** G1 remains READY FOR OWNER REVIEW; implementation and test changes remain NOT AUTHORIZED

---

## 1. Executive result

This batch traces the complete public lesson path from HTTP request to lesson generation, graph denial, execution, persistence and assessment consumption. It also checks whether the proposed test patches would accidentally bypass the code they claim to verify.

Five source-level findings are material:

1. **The public lesson route has one production AIEngine.generate_lesson call site:** api/index.py line 276, inside _create_lesson. The route itself dispatches the synchronous helper through run_in_threadpool.
2. **The baseline normalizer currently fails open when graph_spec cannot be imported:** src/ai_engine.py treats _clean_expr is None as a valid graph expression. G1 must change this behavior to default-deny; the subprocess import test is not optional.
3. **Selected-subject override mutates the router route before planning.** The G1 "original route" must mean the post-selected-subject, post-level route that is returned to the client. The sanitized execution copy is created only after those existing transformations.
4. **The assessment endpoint currently serializes the entire persisted lesson JSON into the assessment prompt** at api/index.py line 647. G1 status/diagnostic metadata must not become assessment content; the approved api/index.py change must project title and steps only.
5. **The production browser board has no graph renderer in the pinned source.** A graph draw is rendered through the generic preformatted-text path. This supports the G1 text-only degradation contract but is not evidence of graph visualization readiness.

The patch audit confirms that the real AIEngine normalizer, TaskPlanner, ExecutionOrchestrator, plan validator, non-graph registry and persistence payload must remain active in their respective tests. Only external/nondeterministic boundaries may be stubbed.

No source or tests were changed. No tests were executed.

## 2. Pinned call-site/source inventory

| Component | Blob SHA | Relevant lines | Finding |
|---|---|---:|---|
| api/index.py | 418c4da1f63e35c30fdbff17db2b27f409cc2ca1 | 61–65 | LessonRequest exposes question, subject and level only; no graph authorization field |
| api/index.py | same | 46–53 | _ai and _orchestrator are process-module LRU factories |
| api/index.py | same | 244–351 | sole public _create_lesson pipeline |
| api/index.py | same | 276 | only production AIEngine.generate_lesson call in the public lesson path |
| api/index.py | same | 354–378 | async POST /api/lesson, auth/rate-limit and worker-thread dispatch |
| api/index.py | same | 609–700 | assessment generation reads persisted lesson_content and calls an AI provider |
| api/index.py | same | 647 | assessment prompt serializes the entire lesson object |
| src/ai_engine.py | 70a6e7adb727831abadb1bfc74843815a259e15f | 504–566 | lesson normalizer and current graph validation |
| src/ai_engine.py | same | 688–780 | generate_lesson retry, parse, normalize and attempt state |
| src/engines/question_router.py | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | 71, 137, 180–187, 247 | extracts and returns graph_expression as a route signal |
| src/engines/task_planner.py | c0eaedb5f42f33ab292735fbf6defce3f5169e42 | 14, 95–97 | graph_expression adds graph_engine to the execution plan |
| src/engines/execution_orchestrator.py | 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124 | 16, 88–113 | validates plan and invokes registry execution |
| src/engines/engine_registry.py | 92ffa773d1ffc447bb87d98f334a791b5337991c | 68, 116 | registry exposes graph_engine as an internal callable |
| src/engines/output_validator.py | 8801dbb55406bb51b5f92f52933346db778960a6 | 45, 172 | direct graph output validation branch |
| src/engines/global_core.py | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | 170 | graph_engine appears in the internal shared-tool catalogue |
| src/engines/lesson_pipeline.py | 4e9486d684848307cbe6c9c2529b47d648c6df54 | full 71 lines | no generate_lesson, _normalize or graph_expression call site |
| src/engines/lesson_player.py | f820d3a1a3a363a36ce4224b59649144520e9220 | full 656 lines | no generate_lesson, _normalize or graph_expression call site |
| src/engines/graph_lesson.py | 0c1d71ee0215b7ec10c6439358c74de4de6a14a8 | full 115 lines | no public AIEngine lesson-normalizer call site |
| src/engines/graph_topic.py | 6c94fa5460b4fa36654a2bcd5b9d363ee98162e4 | full 44 lines | no public AIEngine lesson-normalizer call site |
| src/engines/diagram_lesson.py | 03558296c8198750a2fb9bfbf1e231337555fc0d | full 287 lines | no generate_lesson or graph_expression call site |
| app/page.tsx | f7d68ad56c91dab01ecaef646b1252cc7ca33fc1 | 351, 355, 449–466 | receives lesson, spreads nested fields, renders board content |
| app/tests/e2e/lesson-playback.spec.ts | 2d1bf54d8587320f20d7eae4827344d5a7574610 | 3–167 | browser E2E fixture is non-graph lesson playback |

This is a bounded audit of the pinned repository tree, not a claim about external clients or deployments.

## 3. End-to-end public call graph

### 3.1 Request and routing

1. POST /api/lesson receives LessonRequest(question, subject, level).
2. Empty question is rejected before any worker call.
3. If Authorization is present, _authenticated_user runs in a worker; invalid supplied credentials do not fall back to guest.
4. _enforce_rate_limits runs in a worker before any AI call.
5. _create_lesson runs in a worker.
6. _ai() obtains the process-local cached AIEngine object.
7. QuestionRouter(ai).understand(question) calls the AI provider and returns a structured route.
8. Selected-subject override mutates that route under the existing behavior:
   - supported selected subject adds domain_query and query payload;
   - unsupported selected subject clears engine capability/payload.
9. Level is assigned to the route.
10. TaskPlanner.plan(route) adds graph_engine when graph_expression is truthy.
11. _orchestrator().execute(route, plan=plan) validates the plan and executes registered capabilities.
12. no_matching_capability is converted to handled_by_global_ai_engine.
13. AIEngine.generate_lesson(...) generates the lesson, performs correction retry and calls _normalize(parsed).
14. If the lesson is invalid or has fewer than three steps, _create_lesson returns lesson_generation failure with route/plan/execution diagnostics and no lesson.
15. On success, internal _generation_attempts is removed; G1 adds API-owned graph diagnostic/status only after the graph decision.
16. Authenticated path persists lesson_content; guest path returns without session/activity writes.

### 3.2 Required G1 insertion point

The graph decision must happen after selected-subject override and level assignment, but before TaskPlanner.plan.

Let:
- router_route = QuestionRouter result before API-selected subject override;
- original_route = existing route after selected-subject override and level assignment;
- graph_requested = bool(original_route.get("graph_expression"));
- execution_route = original_route when no graph was requested, otherwise one deep copy with graph_expression removed; this protects nested engine_payload values from handler-side mutation.

G1 requirements:
- preserve original_route in the API response route field;
- do not mutate original_route during graph sanitization;
- use the same execution_route object for TaskPlanner and ExecutionOrchestrator;
- for non-graph requests, execution_route is the original_route object to preserve current identity behavior;
- selected subject, domain_query, engine_payload, expression, equation, intent, language, topic and level survive sanitization;
- graph_requested is derived once from original_route, never from execution_route.

This clarifies the phrase "original route": it is the post-selected-subject, post-level route that the current API returns, not necessarily the raw QuestionRouter object before the existing override.

### 3.3 Execution and lesson generation

The real TaskPlanner and ExecutionOrchestrator must consume the same execution_route. _validate_plan remains active. The registry spy records graph_engine calls and delegates all non-graph capabilities to the real registry.

AIEngine.generate_lesson remains real. Its call to _normalize(parsed) must use the new default-deny behavior. API code must not patch or replace the normalizer result to create a text lesson; the normalizer itself must downgrade the model-supplied graph draw.

The API graph diagnostic is attached to engine_execution. lesson.visual_status is attached only after a valid lesson has been returned. If generation fails, there is no lesson object and therefore no lesson.visual_status.

## 4. Hidden bypass and fail-open audit

### 4.1 Missing graph validator currently fails open

Pinned src/ai_engine.py currently computes graph validity using the equivalent of:

- expression must be a string;
- graph count must remain below its current cap;
- validator is absent OR validator accepts the expression.

The absent-validator branch therefore accepts a graph-shaped lesson. Because graph_spec imports NumPy and SymPy at module import time, a base-only runtime may cause _clean_expr to be None.

This is a confirmed fail-open baseline defect. G1 must replace it with an explicit fail-closed rule:
- allow_graph_draw defaults to false;
- graph is retained only when authorization is explicitly true and the validator exists and accepts the expression;
- missing validator, exception, None result, invalid type or invalid expression all downgrade to text;
- the public API never supplies true.

The subprocess import test must verify this exact behavior in a fresh interpreter even when the main CI job has installed science-core.

### 4.2 Router signal is not authorization

QuestionRouter can return graph_expression from the learner's question. TaskPlanner interprets it as a candidate graph capability. Neither the router field nor the planner's graph_engine action can authorize execution.

G1 must remove graph_expression from execution_route before both planner and orchestrator. The original route retains it only as a record that the learner requested a graph.

### 4.3 Selected-subject override is not a bypass

The current API mutates route.subject and may set domain_query/engine_payload before planning. G1 must sanitize after that operation. Otherwise:
- sanitizing too early may lose the selected-subject capability/payload;
- sanitizing only the planner route but not the orchestrator route creates split-brain;
- using the raw route for the orchestrator restores graph execution.

The same sanitized object must flow through both stages.

### 4.4 Model output is an independent bypass attempt

Even when QuestionRouter did not request a graph, the lesson model may emit draw.type=graph. The normalizer's default-deny must apply to every public API lesson generation, not only graph-requested routes.

A graph request may receive a graph-unavailable diagnostic, but a model-generated graph on a non-graph route must not create a false graph-request diagnostic.

### 4.5 Request field injection

LessonRequest contains only question, subject and level. There is no allow_graph_draw, graph_ready or graph authorization field. The default Pydantic extra-field behavior does not make unknown JSON keys an authorization channel.

Negative tests must submit extra fields such as allow_graph_draw=true and graph_ready=true and prove they have no effect. Do not add these fields to the request model.

### 4.6 Internal direct graph path remains out of G1 scope

GlobalCore and EngineRegistry still expose graph_engine for internal use; TaskPlanner and direct registry tests explicitly exercise it. G1 is a public lesson API deny boundary, not deletion of the internal graph handler or global planner capability.

Existing tests that plan or directly execute graph_engine remain unchanged and must not be reported as proof that public API graph is ready.

## 5. Downstream consumer bypass: assessment prompt

### 5.1 Confirmed source behavior

POST /api/assessment/generate:
- loads the persisted learning_sessions.lesson_content object;
- checks that it contains steps;
- serializes the entire lesson object with json.dumps(lesson, ensure_ascii=False)[:10000];
- includes that string in the assessment provider prompt.

G1 persists lesson.visual_status inside lesson_content. Therefore the current assessment route will forward that operational status to the assessment model unless the source is changed.

### 5.2 Required projection

Before serializing the assessment prompt, construct a learner-content projection containing only:
- title;
- steps.

Do not pass:
- visual_status;
- graph_capability;
- engine_execution;
- provider diagnostics;
- internal generation attempts;
- authorization/policy metadata;
- unknown operational metadata.

The projection must preserve the full lesson steps and sequence fields needed to generate questions. It must not remove legitimate draw/text/math content from the steps.

### 5.3 Test and patch boundary

Target existing tests/test_assessment_generation_limits.py:
- keep real generate_assessment route;
- keep real prompt construction;
- patch _authenticated_user, _rest_rows, _service_rows, _service_key and _consume_rate_limit;
- patch _ai only to inject a fake client whose completions.create records kwargs;
- patch _sb_request to capture the generated question write;
- assert provider prompt includes lesson title and step content;
- assert provider prompt excludes DEGRADED_TEXT_ONLY, graph_capability and provider/operational metadata;
- do not patch generate_assessment or replace the prompt builder.

This is within the approved G1 api/index.py and test_assessment_generation_limits.py file boundary. No migration or frontend change is required.

## 6. Browser consumer audit

Pinned app/page.tsx:
- receives POST /api/lesson response;
- casts JSON to local Lesson type;
- spreads top-level data and nested data.lesson, so additive status fields remain in runtime state;
- normalizes title, say and draw type/content/expression;
- does not read engine_execution or lesson.visual_status;
- does not display graph_capability status;
- boardMarkup uses draw.content as the graph source;
- graph draw is rendered through the generic preformatted-text branch, while math/equation/formula uses KaTeX.

Therefore the current browser does not render a plotted graph. G1 text-only degradation is compatible with the existing board. A future graph renderer is separate work and must not be inferred from the presence of graph_expression or graph_engine in the backend.

The current E2E lesson-playback fixture is non-graph. It remains an unchanged regression for board writing, voice and guest behavior; it is not a graph visualization test.

## 7. Patch interaction and bypass table

| Test claim | Allowed patch | Forbidden patch / bypass |
|---|---|---|
| AIEngine retry and normalization works | fake completion transport; scoped empty load_reference; deterministic budget map | patch generate_lesson, _parse_json or _normalize to return a prebuilt lesson |
| G1 normalizer denies graph | patch _clean_expr outcome; recording wrapper that delegates to real _normalize | replace _normalize with constant text result |
| API route removes graph before planning | deterministic QuestionRouter; RecordingPlanner delegates to real plan | mock TaskPlanner.plan with a precomputed plan |
| Planner/orchestrator use same route | RecordingPlanner + real ExecutionOrchestrator and _validate_plan | mock _orchestrator.execute with a canned success |
| Public API never invokes graph | graph registry spy attached to the real orchestrator registry | assert only from empty execution list; use an unrelated spy |
| Mixed graph + arithmetic preserves arithmetic | real safe_arithmetic handler; graph spy | mock the whole orchestrator or return fake arithmetic result |
| Guest path does not persist | _sb_request spy that fails if called | patch _create_lesson or inspect only response.saved |
| Authenticated persistence is exact | _sb_request capture fake returning a deterministic session row | assert response lesson equals a fixture without inspecting request body |
| Assessment prompt excludes operational metadata | fake provider captures actual prompt; real route | patch generate_assessment or fake the prompt string |
| Worker thread dispatch is real | run_in_threadpool observation wrapper delegating to original | replace run_in_threadpool with direct synchronous invocation |
| Warm-cache concurrency is isolated | prewarm original _ai/_orchestrator factories; thread-safe fake client | replace _ai in a way that bypasses the cache while claiming cache behavior |
| LRU cold initialization | record factory calls; accept duplicate concurrent cold misses | assert exactly one constructor call under simultaneous cold misses |

## 8. Existing tests and collection risk

| Existing module | Verified behavior | G1 treatment |
|---|---|---|
| tests/test_lesson_graph_normalization_safety.py | direct normalizer/graph axis tests; current baseline allows graph without authorization | refactor default-deny cases |
| tests/test_teaching_sequence_contract.py | sequence/write-to-board parity and required fields | unchanged math/text regression |
| tests/test_ai_engine_generation_retry.py | six module-level test functions for retry/truncation/speech normalization | not collected by unittest discover because functions are not inside TestCase; do not count as CI evidence |
| tests/test_model_output_budgets.py | four module-level test functions for provider token-budget policy | not collected by unittest discover because functions are not inside TestCase; do not count as CI evidence |
| tests/test_ai_engine_model_policy.py | class-based model budget/retry policy tests | collected; retain |
| tests/test_question_router.py | graph_expression extraction and route normalization | unchanged; proves routing signal only |
| tests/test_task_planner.py | graph_expression plans graph_engine | unchanged internal planner behavior |
| tests/test_execution_plan_binding.py | plan/route binding | unchanged; add sanitized route integration separately |
| tests/test_engine_registry.py | direct graph_engine execution | unchanged internal handler diagnostic |
| tests/test_output_validator.py | direct graph output rejection | unchanged validator diagnostic, not API no-call proof |
| tests/test_engine_lesson_context.py | _create_lesson engine context and non-graph route identity | unchanged |
| tests/test_student_access_boundaries.py | HTTP auth/guest boundary; _create_lesson stubbed | unchanged; does not prove real graph API path |
| tests/test_assessment_generation_limits.py | real assessment route with mocked auth/storage/provider boundaries | add prompt-projection assertion |
| app/tests/e2e/lesson-playback.spec.ts | non-graph board/voice playback | unchanged regression |

The new GEN cases must be class-based unittest methods in tests/test_api_graph_fail_closed.py; do not rely on the ten uncollected module-level functions across tests/test_ai_engine_generation_retry.py and tests/test_model_output_budgets.py.

## 9. Cross-document corrections and unresolved items

1. Batch 460's "original route" terminology is refined here: for G1 graph-copy assertions, snapshot the route after selected-subject override and level assignment, because that is the existing API route returned to the client.
2. The selected-subject override currently mutates the router route. The G1 sanitization copy is created afterward; do not move the copy before the override.
3. Batch 451 already requires assessment title/steps projection. This batch confirms the exact current leak at api/index.py line 647 and binds it to the existing assessment test.
4. The frontend has no graph renderer. No frontend graph support should be claimed.
5. The normalizer's _clean_expr=None branch is fail-open in the pinned baseline. G1 default-deny must explicitly fix it.
6. Ten module-level tests across tests/test_ai_engine_generation_retry.py (six) and tests/test_model_output_budgets.py (four) are not collected by the unittest-only workflow; new G1 generation cases must be class-based.
7. No source, test, dependency, CI, frontend, migration, PR, merge or deployment changes were made; no tests were executed.

## 10. Next research batch

**Next Batch 462 — D-01 G1 Exact Source Diff Design, Status Placement and Assessment Projection Contract.**

- Translate the audited call graph into a minimal ordered source-change design for src/ai_engine.py and api/index.py.
- Define exact graph diagnostic and lesson.visual_status payload fields, bounded values and failure precedence.
- Specify assessment title/steps projection and test-owned expected prompt.
- Reconcile selected-subject override, route copy, no-matching conversion, generation failure and authenticated/guest persistence ordering.
- Produce a line-by-line before/after design without editing source.
- Documentation-only; implementation, tests, fixtures, dependencies, CI and deployment remain unauthorized.

# D-01 Graph First-Stage Fail-Closed Test Design and Source Change Scope — Batch 443

**Document ID:** MINDLOOM-ARCH-448  
**Research batch:** 443  
**Status:** IN_RESEARCH / DRAFT — exact G1 test/source scope; no implementation or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 431–447  
**Decision:** G1 fail-closed implementation PENDING explicit owner approval

---

## 1. Executive result

The first implementation batch should disable graph rendering and graph-engine execution in the API until the full graph pipeline is ready. It should not attempt to repair the entire graph engine, create a new renderer or install dependencies in one change.

The source audit identifies two direct fail-open paths:

1. In AIEngine._normalize, graph validation succeeds when _clean_expr is None because the condition explicitly treats a missing validator as acceptable.
2. In api/index.py, the lesson route continues to AI generation after graph execution failure. format_engine_context omits failed execution results, so the model may generate a new graph draw without verified graph geometry.

The current frontend cannot render structured graph geometry, and no GraphLesson v1/Lesson v2 payload exists yet. Therefore even a successful graph-engine execution must not be treated as learner-visible graph readiness.

**G1 recommendation:** introduce a default-deny graph visual gate. The API does not plan or execute graph_engine while graph visual readiness is false; AIEngine._normalize converts any model-produced graph draw to text unless an explicit internal readiness authorization is passed; missing/raising validator always fails closed. The lesson may continue in text-only mode with an explicit DEGRADED_TEXT_ONLY status.

This is a narrow safety batch. It does not implement GraphLesson v1, domain analysis, numerical oracles, payload persistence, SVG rendering or performance controls.

No source or test changes are made by this document.

## 2. Exact source path

### 2.1 AIEngine normalization

Source: src/ai_engine.py  
Blob SHA: 70a6e7adb727831abadb1bfc74843815a259e15f

Current behavior:
- _clean_expr is imported optionally;
- if import raises, _clean_expr becomes None;
- _normalize accepts graph when expression is a string, graph count is below two, and (_clean_expr is None OR _clean_expr(expr) is not None);
- invalid graph draw is downgraded to a text draw;
- valid graph draw keeps expression/content/xmin/xmax;
- axis bounds are normalized to finite defaults.

Required G1 change:
- graph draw authorization defaults to false;
- validator must be callable and return an approved canonical expression;
- missing validator, validator exception, invalid expression or absent authorization always downgrades graph draw to text;
- no exception from validator may bypass the fail-closed path;
- other draw types (math/equation/formula/text) retain existing behavior.

### 2.2 AI lesson generation

Source: src/ai_engine.py  
Current generate_lesson signature has no graph readiness/authorization parameter.
The provider response is normalized at the internal call site using self._normalize(parsed).

Required G1 boundary:
- add an optional internal graph-authorization parameter with default false;
- pass it to _normalize;
- no API call in G1 passes true;
- only a future readiness gate after domain/oracle/payload/renderer acceptance may authorize graph draws.

The default must remain false for every caller not explicitly authorized.

### 2.3 API lesson route

Source: api/index.py  
Blob SHA: 418c4da1f63e35c30fdbff17db2b27f409cc2ca1

Current flow:
1. QuestionRouter.understand;
2. selected-subject override;
3. TaskPlanner.plan(route);
4. ExecutionOrchestrator.execute(route, plan);
5. only no_matching_capability is converted to handled_by_global_ai_engine;
6. AIEngine.generate_lesson is called regardless of execution_failed/partially_executed;
7. format_engine_context includes successful/display-allowed executions only;
8. the returned lesson is persisted as lesson_content.

Required G1 behavior:
- if route contains graph_expression while graph visual readiness is false, create a separate execution-route copy with graph_expression removed before TaskPlanner and ExecutionOrchestrator;
- preserve the original learner question and route metadata for lesson generation/audit;
- attach a bounded graph capability status to execution metadata;
- call AIEngine.generate_lesson with graph authorization false;
- if the model still emits a graph draw, normalize it to text;
- include visual_status=DEGRADED_TEXT_ONLY and a safe reason such as graph_visual_pipeline_not_ready;
- do not persist an unverified graph geometry or graph success status.

Using a separate execution-route copy avoids changing TaskPlanner/ExecutionOrchestrator semantics for other capabilities. The plan and orchestrator must receive the same sanitized route so plan validation remains consistent.

### 2.4 Planner/orchestrator

Sources:
- src/engines/task_planner.py — c0eaedb5f42f33ab292735fbf6defce3f5169e42
- src/engines/execution_orchestrator.py — 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124
- src/engines/engine_registry.py — 92ffa773d1ffc447bb87d98f334a791b5337991c

TaskPlanner adds graph_engine when route.graph_expression is present. ExecutionOrchestrator independently derives expected capabilities from the route and rejects a plan that does not exactly match.

Therefore G1 must sanitize the route before both planning and execution. Changing only the plan action list would create an invalid plan. Do not weaken _validate_plan to accept a mismatch.

The original route can be returned separately with graph visual status; the sanitized execution route is an internal plan input.

## 3. Default-deny readiness contract

G1 readiness is deliberately simple:

- graph_visual_ready = false;
- allow_graph_draw = false;
- graph_engine is excluded from API execution;
- no API path can override this default in G1;
- all model-generated graph draws are downgraded to text;
- the lesson may still teach the same concept without a graph;
- the response/persisted lesson states DEGRADED_TEXT_ONLY.

Do not add an environment variable that can accidentally turn graph visuals on before the full G2–G5 pipeline exists.

A future readiness implementation must verify all required stages:
- validator available;
- safe grammar/domain analyzer available;
- graph computation ready;
- independent output verifier ready;
- canonical payload adapter ready;
- active renderer ready;
- contract versions match.

Only then can a separate reviewed change enable graph visuals.

## 4. First-stage API behavior

### 4.1 Graph request, readiness false

Expected:
- original route may retain graph_expression for diagnostics;
- execution route excludes graph_expression;
- TaskPlanner does not add graph_engine;
- ExecutionOrchestrator plan validation succeeds against the sanitized route;
- other planned capabilities may still execute;
- AI lesson generation may continue for text-only teaching;
- any graph draw in model output is downgraded to draw.type=text;
- lesson.visual_status is DEGRADED_TEXT_ONLY;
- engine_execution.graph_capability.status is UNAVAILABLE or DEGRADED_TEXT_ONLY;
- no graph result or graph success is persisted.

### 4.2 Non-graph request

Expected:
- route/plan/execution are unchanged;
- AIEngine normalization preserves math/text draws;
- no graph status field is required unless the response schema consistently uses NOT_REQUESTED;
- lesson content and existing behavior remain unchanged.

### 4.3 Graph execution failure from direct/internal callers

Even if an internal caller invokes ExecutionOrchestrator directly:
- AIEngine normalization still defaults to graph authorization false;
- missing _clean_expr is not acceptance;
- a validator exception fails closed;
- no API lesson may treat execution_error, execution_failed, blocked_invalid_output or capability_unavailable as graph readiness.

G1 does not remove the direct graph handler from EngineRegistry; it prevents the public lesson API from advertising an unverified graph. A later capability-level readiness gate may also disable direct graph execution.

## 5. Exact test plan

Tests should extend tests/test_lesson_graph_normalization_safety.py and add a focused API integration test module, or use an equivalent existing API test location.

### 5.1 Normalizer unit tests

| ID | Test | Setup | Expected |
|---|---|---|---|
| G1-01 | missing validator | monkeypatch _clean_expr=None; graph draw supplied | graph downgraded to text |
| G1-02 | validator returns None | callable validator rejects expression | graph downgraded to text |
| G1-03 | validator raises | callable validator raises controlled exception | graph downgraded to text; no exception escapes |
| G1-04 | authorization absent | valid validator but default graph authorization false | graph downgraded to text |
| G1-05 | explicit false authorization | validator passes; allow_graph_draw=false | graph downgraded to text |
| G1-06 | non-graph math draw | allow_graph_draw=false | math draw preserved |
| G1-07 | non-graph text draw | allow_graph_draw=false | text draw preserved |
| G1-08 | mixed lesson | graph + math + text steps | only graph downgraded; valid other steps retained |
| G1-09 | no validator import | simulate optional import unavailable | module remains importable; graph remains denied |
| G1-10 | malformed graph expression type | expression is list/object/bool | graph downgraded to text |

### 5.2 API integration tests

| ID | Test | Setup | Expected |
|---|---|---|---|
| G1-11 | graph request while readiness false | route contains graph_expression | sanitized execution route excludes graph_engine |
| G1-12 | planner consistency | use sanitized route for plan and execute | _validate_plan succeeds; no plan mismatch |
| G1-13 | model tries graph after disable | deterministic adversarial model response contains draw.type=graph | API lesson returns text draw |
| G1-14 | graph-only question | graph_expression is the only executable candidate | text-only lesson or explicit structured unavailable result; never graph success |
| G1-15 | mixed graph + arithmetic | route contains graph_expression and expression | arithmetic may execute; graph is marked unavailable; no graph draw |
| G1-16 | graph dependency missing | base-only environment | lesson does not claim graph execution |
| G1-17 | execution_error | direct orchestrator result reports graph error | API does not treat it as graph ready |
| G1-18 | invalid graph output | validator blocks graph output | no graph draw or graph-ready status |
| G1-19 | non-graph lesson regression | no graph_expression | response contract unchanged |
| G1-20 | persistence | authenticated text-only degraded lesson | lesson_content contains no unverified graph asset |

Adversarial model output in G1-13 is a negative validation fixture only. It must never be used as a fake successful graph or a substitute for real engine output.

### 5.3 Direct orchestrator regression

Keep the existing direct graph engine test as a diagnostic of the internal handler only. It must not be interpreted as proof that the API/UI graph path is READY.

Add a separate assertion that public API readiness remains false until all later gates pass.

## 6. Test fixture rules

- Use the existing valid lesson sequence structure from tests/test_lesson_graph_normalization_safety.py.
- Use controlled dependency import failure to exercise _clean_expr=None.
- Use a deliberately invalid/raising validator to test fail-closed behavior.
- Use a deterministic adversarial model output only to prove the API normalizer strips unauthorized graph draws.
- Do not create fake graph sample arrays or mock graph-engine success.
- Do not add synthetic subject/capability declarations.
- Do not change production source solely to make a test pass.
- Use the real API route and its normal planner/orchestrator validation for integration tests; mock only external AI/provider boundaries and the graph readiness state.
- Keep provider keys and Supabase secrets out of tests.

## 7. Source change boundaries

If G1 is approved, the intended source scope is:

1. src/ai_engine.py
   - optional validator import remains fail-closed;
   - _normalize receives a default-deny graph authorization flag;
   - validator callable/result/exception is handled safely;
   - generate_lesson passes the authorization flag to normalization.

2. api/index.py
   - derive graph visual readiness as false for G1;
   - build sanitized execution-route copy without graph_expression;
   - use the same sanitized route for TaskPlanner and ExecutionOrchestrator;
   - attach explicit graph visual degradation status;
   - call AIEngine with graph authorization false;
   - persist only the text-only lesson.

3. tests/test_lesson_graph_normalization_safety.py
   - add G1-01 through G1-10.

4. tests/test_api_graph_fail_closed.py (new, if no existing focused module is preferred)
   - add G1-11 through G1-20.

Do not change in G1:
- graph_spec.py;
- graph_lesson.py;
- EngineRegistry handler implementation;
- TaskPlanner/ExecutionOrchestrator plan semantics;
- output validator schema beyond any narrowly required readiness metadata;
- requirements files or package versions;
- Next.js frontend;
- Supabase migrations/schema;
- Render blueprint;
- CI workflow;
- worker deployment.

The execution-route copy is the key to avoiding a planner/orchestrator mismatch while leaving other capabilities available.

## 8. Error/status contract

Use bounded, non-sensitive status values:

| Field | Value | Meaning |
|---|---|---|
| visual_status | DEGRADED_TEXT_ONLY | lesson is available without graph geometry |
| graph_capability.status | UNAVAILABLE | graph pipeline is not enabled |
| graph_capability.reason | graph_visual_pipeline_not_ready | safe machine-readable reason |
| graph_capability.requested | true | router identified a graph request |
| graph_capability.executed | false | graph engine was not executed by API |
| lesson.draw.type | text/math only | no graph type accepted |

Do not return import stack traces, raw exception messages, dependency paths or provider secrets.

If the text-only lesson cannot be generated, return the existing safe lesson-generation failure response. Do not convert failure into an empty successful lesson.

## 9. G1 exit criteria

G1 is complete only if:
- all G1-01 through G1-20 pass;
- missing/raising validator never accepts a graph draw;
- graph engine is not scheduled by the public API while readiness is false;
- a model cannot bypass the graph disable flag;
- non-graph lessons preserve current behavior;
- session persistence contains no unverified graph geometry;
- no dependency or deployment change is required;
- source diff stays within the approved file boundary;
- CI passes without live provider credentials.

G1 does not prove graph mathematics, GraphLesson v1, API graph geometry, SVG rendering, adaptive sampling or production readiness.

## 10. Review risks before approval

- A default-deny flag can affect direct callers of AIEngine.generate_lesson; call-site audit is required.
- The API's selected-subject override must still be preserved when creating the execution-route copy.
- If route has other capabilities, they must remain in the sanitized plan.
- The no_matching_capability compatibility status must not erase the graph_unavailable metadata.
- The graph request may be inferred by the router even when the user did not explicitly request a plotted visual; the response status should say graph not available without misrepresenting the entire lesson.
- The graph handler remains directly callable in unit tests; do not confuse this with API readiness.
- If the graph draw is converted to text, its board sequence must still reconstruct the text content exactly.

## 11. Approval boundary

This document is a test/source plan only. It does not authorize G1 code or test changes.

The first implementation requires explicit approval for:
- the exact source files listed in Section 7;
- the G1 tests listed in Section 5;
- text-only fallback semantics and response status;
- whether the graph handler should remain available to internal tests while disabled at the public API.

No approval is inferred from the word "allow" used for continued research. Research/documentation permission and source implementation permission remain separate.

## 12. Status and next batch

The G1 source boundary and 20 fail-closed tests are specified. The graph pipeline remains disabled/not-ready by design until G2–G5 provide a safe, independently verified, persistable and rendered graph.

**Next Batch 444 — D-01 G1 Fail-Closed Test Dependency Graph, Isolation Matrix and Regression Impact Audit.**

- Map G1 tests to exact import, normalization, planner, orchestrator, API and persistence dependencies.
- Identify order-dependent test contamination and safe monkeypatch/cleanup boundaries.
- Define base-only/partial/full dependency matrix and expected statuses.
- Audit potential regressions in non-graph math/text lessons and selected-subject routing.
- Documentation-only; no source, tests, dependencies, CI, frontend, migration or deployment changes.

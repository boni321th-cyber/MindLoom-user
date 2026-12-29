# D-01 G1 Exact Source Diff Design, Status Placement and Assessment Projection Contract — Batch 462

**Document ID:** MINDLOOM-ARCH-467  
**Research batch:** 462  
**Status:** IN_RESEARCH / DRAFT — exact minimal source-change design; no source/test edits made  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–466  
**Decision:** G1 implementation remains PENDING explicit owner approval

---

## 1. Executive result

This batch converts the source audit into an ordered, minimal design for the only two production source files already within the proposed G1 diff boundary:

- src/ai_engine.py — default-deny graph normalization;
- api/index.py — route sanitization, graph diagnostics/status, and assessment prompt projection.

Test changes remain limited to:
- tests/test_lesson_graph_normalization_safety.py;
- new tests/test_api_graph_fail_closed.py;
- tests/test_assessment_generation_limits.py.

No frontend file, migration, schema, dependency, CI workflow or internal graph handler is changed.

The design has one graph decision per request:
- graph_requested is derived from the post-selected-subject, post-level original route;
- graph_allowed is always false in G1;
- one sanitized execution-route copy is used by both planner and orchestrator only when graph was requested;
- a bounded diagnostic is attached to engine_execution;
- successful lessons for graph requests receive lesson.visual_status;
- failed generation has a graph diagnostic but no lesson visual status;
- persisted assessment input contains title and steps only.

## 2. Source diff boundary

| File | Change | Explicit non-change |
|---|---|---|
| src/ai_engine.py | Add default-deny allow_graph_draw keyword to _normalize; make missing/invalid/raising validator deny | No new public generate_lesson authorization parameter; no graph renderer; no dependency change |
| api/index.py | Sanitize route before planner/orchestrator; attach diagnostic/status; project assessment lesson content | No request auth field, no environment flag, no top-level response change, no migration |
| tests/test_lesson_graph_normalization_safety.py | Replace default graph-acceptance expectations with default-deny and validator failure cases | No fake graph engine result |
| tests/test_api_graph_fail_closed.py | New focused real API integration and failure tests | No live provider, network or Supabase |
| tests/test_assessment_generation_limits.py | Assert assessment prompt projection excludes operational metadata | Existing quotas, reuse and answer secrecy unchanged |

Any additional source/test file requirement must return to the owner for a separate scope decision. Do not expand the diff silently.

## 3. src/ai_engine.py — exact normalizer design

### 3.1 Proposed signature

Change the normalizer to a keyword-only, internal control:

    @staticmethod
    def _normalize(lesson, *, allow_graph_draw: bool = False):

Rules:
- default is false;
- only the literal boolean True can enable the internal graph branch;
- truthy strings, integers, objects or missing values do not authorize;
- generate_lesson does not add an allow_graph_draw argument and continues to call _normalize(parsed) with the default false;
- no mutable AIEngine instance field, module global or cached authorization state is introduced.

This keeps the public API from receiving an authorization channel and prevents cached _ai instances from carrying authorization between requests.

### 3.2 Exact graph validation predicate

A graph draw is retained only if every condition holds:

1. allow_graph_draw is exactly True;
2. expression is a string;
3. graph count is below the existing per-lesson maximum;
4. _clean_expr is callable and available;
5. _clean_expr(expression) completes without exception;
6. its return value is a non-empty string.

Everything else downgrades to:

    {"type": "text", "content": content}

Do not treat _clean_expr is None as valid. Do not treat a validator return value of False, empty string, number, list or arbitrary object as acceptance. The current _clean implementation returns a cleaned expression string or None; the normalizer should require that contract.

Catch validator exceptions locally and treat them as invalid graph. Do not allow an optional import failure or a native/parser exception to escape and fail the entire lesson.

### 3.3 Why the stricter return contract matters

The pinned baseline uses the condition equivalent to:

    _clean_expr is None or _clean_expr(expr) is not None

That is fail-open when the optional module import fails. It also treats False or an empty string as accepted because they are not None.

The proposed predicate requires an explicit internal authorization plus an actual non-empty string result from the validator.

The normalizer must not call the graph renderer, SymPy parser or NumPy sampler. _clean_expr is only a syntax filter. The G1 graph branch is not a graph execution proof.

### 3.4 Expected G1 normalizer cases

| Case | allow_graph_draw | Validator | Expected |
|---|---:|---|---|
| G1-01 missing validator | true | None/not callable | text fallback |
| G1-02 validator rejects | true | returns None | text fallback |
| G1-03 validator raises | true | controlled exception | text fallback; exception contained |
| G1-04 authorization omitted | omitted | returns valid string | text fallback |
| G1-05 explicit false | false | returns valid string | text fallback |
| G1-06 math draw | false | any | unchanged math |
| G1-07 text draw | false | any | unchanged text |
| G1-08 mixed lesson | false | valid graph validator | only graph downgraded |
| G1-09 optional import unavailable | true in isolated defensive test | import blocked | text fallback |
| G1-10 malformed expression type | true | callable validator | text fallback |

Additional validator return negatives should test False, empty string and non-string return values. These do not replace G1-01–10; they close the exact return-type contract.

A separate internal-only positive test may call allow_graph_draw=True with the real cleaner and a valid expression. It proves the explicit branch still works when enabled in a controlled unit test. It does not authorize the public API.

### 3.5 Non-graph invariance

The change must not modify:
- math/equation/formula draw normalization;
- text draw normalization;
- say/pronounce/explain constraints;
- sequence count and field-length bounds;
- write-to-board equality;
- minimum three surviving steps;
- maximum fourteen-step handling;
- title normalization.

The existing teaching-sequence tests remain unchanged and must pass.

## 4. api/index.py — ordered route design

### 4.1 Preserve existing request/auth/rate-limit order

Do not change:
1. empty-question validation;
2. guest/authenticated split;
3. invalid supplied token rejection;
4. rate limiting before AI;
5. run_in_threadpool dispatch;
6. outer HTTPException handling and safe 503 behavior.

LessonRequest remains only question, subject and level. Do not add allow_graph_draw, graph_ready or graph policy fields.

### 4.2 Selected-subject override first

Keep the existing selected-subject behavior:
- router returns a route;
- API selected subject takes precedence;
- supported selected subject sets domain_query and complete original question payload;
- unsupported selected subject retains current empty capability/payload behavior;
- level is assigned.

Only after these transformations define original_route as the route that the API will return to the client.

### 4.3 Derive graph request exactly once

Use the same truthiness rule as TaskPlanner:

    graph_requested = bool(original_route.get("graph_expression"))

Do not parse the expression again, inspect lesson draw output or infer request state from the model response.

G1 policy is a fixed source constant:

    graph_allowed = False

Do not read environment variables, request fields, model metadata, package presence or cached instance state to change it.

### 4.4 Construct the execution route

If graph_requested is false:
- execution_route is original_route itself;
- no copy is made;
- preserve the existing non-graph object identity behavior.

If graph_requested is true:
- create exactly one deep copy of the JSON-compatible original_route;
- remove only graph_expression;
- preserve all other keys and nested payload values without sharing mutable nested objects;
- do not mutate original_route;
- pass the exact same execution_route object to TaskPlanner.plan and ExecutionOrchestrator.execute.

Do not:
- pass original_route to the orchestrator after planning a sanitized copy;
- create two separately sanitized route objects;
- plan with original_route and remove graph_engine from the plan afterward;
- retry planning/execution with original_route;
- clear expression, equation, engine_capability or engine_payload.

### 4.5 Plan and execution

The real TaskPlanner and real ExecutionOrchestrator receive execution_route. The orchestrator's existing _validate_plan remains authoritative.

For mixed graph + arithmetic:
- safe_arithmetic remains a normal plan candidate;
- real arithmetic execution may succeed or fail normally;
- graph_engine is absent;
- graph denial does not overwrite execution status.

For graph-only requests:
- sanitized route has no graph candidate;
- preserve existing no_matching_capability to handled_by_global_ai_engine conversion;
- attach graph diagnostic after conversion so it cannot be lost.

For invalid plan or execution failure:
- preserve the concrete existing execution status;
- attach graph diagnostic separately;
- never normalize execution status to UNAVAILABLE.

## 5. Exact graph diagnostic and lesson status

### 5.1 Diagnostic object

When graph_requested is true, attach this exact bounded object at engine_execution.graph_capability:

    {
      "requested": true,
      "executed": false,
      "status": "UNAVAILABLE",
      "reason": "graph_visual_pipeline_not_ready"
    }

Field contract:

| Field | Type | G1 value | Constraint |
|---|---|---|---|
| requested | bool | true | Derived from original_route only |
| executed | bool | false | Graph handler was not scheduled |
| status | fixed enum | UNAVAILABLE | Does not replace engine_execution.status |
| reason | fixed enum | graph_visual_pipeline_not_ready | No raw exception or dependency details |

Do not include:
- graph_expression;
- raw learner question;
- stack trace or exception message;
- module path or missing dependency name;
- provider prompt/response;
- graph coordinates, samples or SVG;
- user/session identifiers.

For a non-graph route, omit graph_capability entirely. Do not emit requested=false metadata for every ordinary lesson.

### 5.2 Diagnostic placement and failure precedence

Attach graph_capability after the no_matching_capability compatibility conversion, or preserve it explicitly through that conversion.

The diagnostic remains present in:
- successful graph-request lesson response;
- graph-request lesson_generation failure response;
- graph-request execution_failed/invalid_plan response where _create_lesson returns its normal result.

The diagnostic is absent when:
- router fails before a successful route exists;
- authentication or rate limit rejects before _create_lesson;
- route has no graph_expression;
- outer unexpected exception returns the existing safe 503 envelope before a normal _create_lesson response is produced.

Do not fabricate a diagnostic when the route never established graph intent.

### 5.3 Lesson visual status

Only after AIEngine.generate_lesson returns a valid normalized lesson with at least three steps:

If graph_requested is true:

    lesson["visual_status"] = "DEGRADED_TEXT_ONLY"

If graph_requested is false:
- do not add visual_status;
- preserve the existing lesson shape.

If generation fails:
- keep graph_capability in engine_execution;
- no lesson object;
- no lesson.visual_status;
- no partial lesson persistence.

The model cannot control visual_status. _normalize returns only its known lesson fields; API attaches the status after successful normalization.

### 5.4 One source of truth

Use graph_requested once to drive:
- route-copy decision;
- graph diagnostic;
- lesson visual status.

Do not independently derive status from:
- sanitized route;
- graph handler result list;
- model draw.type;
- package import success;
- environment values;
- persisted metadata.

The normalizer separately enforces default-deny on all public lessons, including a non-graph route where the model unexpectedly emits a graph draw.

## 6. Persistence and assessment projection

### 6.1 Persistence

After status attachment and internal diagnostic removal:
- successful authenticated lesson persists the same lesson object returned in the response;
- guest response performs no learning_sessions/activity_events writes;
- no graph geometry is persisted;
- no new database column or migration;
- existing 262,144-byte JSONB lesson_content limit remains.

The existing persistence error behavior remains unchanged. If _sb_request raises after generation, the outer route may return its existing safe 503; do not claim saved=true.

### 6.2 Assessment projection

Current assessment code serializes the entire lesson_content object. Change only the prompt projection:

    assessment_lesson = {
        "title": lesson.get("title"),
        "steps": lesson.get("steps"),
    }
    source = json.dumps(assessment_lesson, ensure_ascii=False)[:10000]

The projection must:
- preserve all lesson steps and sequence fields;
- preserve draw type/content and legitimate mathematical board text;
- exclude visual_status;
- exclude any lesson-level graph_capability or engine_execution metadata;
- exclude _model, _source_supported, _grounded and _generation_attempts;
- remain bounded by the existing 10,000-character prompt source limit.

Do not change assessment question generation, reuse, quota, answer-key secrecy, persistence or submission behavior.

### 6.3 Assessment test

Extend tests/test_assessment_generation_limits.py with a lesson fixture containing:
- title;
- valid steps and sequence;
- visual_status=DEGRADED_TEXT_ONLY;
- an extra graph_capability/operational metadata object.

Use the existing fake AI client and capture messages passed to completions.create. Assert:
- title and step say/draw/sequence text appear in the prompt;
- DEGRADED_TEXT_ONLY does not appear;
- graph_capability, engine_execution, _generation_attempts and provider diagnostic keys do not appear;
- question generation and five-row save behavior still pass.

Do not patch generate_assessment or replace the prompt string.

## 7. Exact G1 implementation sub-batches

### G1-A — Normalizer default-deny
Files:
- src/ai_engine.py
- tests/test_lesson_graph_normalization_safety.py

Order:
1. add keyword-only allow_graph_draw=False;
2. add strict validator result/exception handling;
3. make generate_lesson use default false implicitly;
4. update direct normalizer tests;
5. run focused normalizer and teaching-sequence tests.

Exit: G1-01–10 pass, validator failure denies, math/text sequence unchanged.

### G1-B — API route execution gate
Files:
- api/index.py
- tests/test_api_graph_fail_closed.py

Order:
1. derive original_route after selected-subject override and level assignment;
2. derive graph_requested once;
3. build one execution_route only when requested;
4. pass same execution_route to real planner and orchestrator;
5. preserve no_matching compatibility conversion;
6. attach bounded graph_capability diagnostic;
7. use real AIEngine generation/default-deny normalizer;
8. attach lesson.visual_status only after success;
9. retain existing failure and response shapes.

Exit: G1-11–19, I-01–13 and security non-bypass cases pass.

### G1-C — Persistence and assessment metadata isolation
Files:
- api/index.py
- tests/test_api_graph_fail_closed.py
- tests/test_assessment_generation_limits.py

Order:
1. ensure lesson status is attached before persistence;
2. persist exact same lesson object returned;
3. add assessment title/steps projection;
4. capture guest/authenticated persistence paths;
5. verify no graph geometry or operational metadata enters assessment prompt.

Exit: G1-20, I-14–16, BC-15–17 and assessment projection test pass.

No frontend change, migration or CI workflow change is part of these sub-batches.

## 8. Test-to-source exact assertions

| Requirement | Source under test | Test-owned oracle |
|---|---|---|
| Missing validator denies | AIEngine._normalize | literal text draw + no graph fields |
| Validator None/exception denies | AIEngine._normalize | literal text draw and no propagated exception |
| Default false | AIEngine._normalize | omitted parameter and valid cleaner still downgrade |
| Model cannot override status | API _create_lesson + AIEngine normalizer | fake model metadata discarded; API-owned value exact |
| Route copy | _create_lesson | independent deep snapshot and object identity |
| Same sanitized route | TaskPlanner + ExecutionOrchestrator | recorded object identity equality |
| Graph handler not called | real registry via real orchestrator | spy call count exactly zero |
| Arithmetic retained | real planner/orchestrator/registry | independently expected arithmetic result |
| No-matching conversion | _create_lesson | literal handled_by_global_ai_engine plus diagnostic |
| Generation failure | _create_lesson | no lesson, no visual_status, no persistence |
| Guest no-write | API + _sb_request | captured call count zero |
| Auth persistence | API + _sb_request | captured lesson_content equals returned lesson |
| Assessment projection | generate_assessment | captured provider prompt contains title/steps only |
| Request injection | LessonRequest + API | extra authorization-like fields have no effect |

## 9. Open design risks

- A strict internal positive allow_graph_draw test must not become a public API test or public authorization path.
- The base lesson prompt, correction prompt and normalizer sequence-unit bounds remain inconsistent; G1 fixture uses exactly one unit and does not resolve this product prompt decision.
- The current graph cleaner imports NumPy/SymPy at module import; G1 denies when unavailable but does not remove this optional dependency.
- The frontend does not display visual_status; G1 is machine-readable degradation, not a user-visible graph banner.
- The internal graph_engine remains registered and directly callable by non-public/internal paths. G1 must not claim universal graph disablement.
- The assessment prompt projection must not accidentally drop lesson steps, sequence, math/text content or board-write order.
- No tests have been executed and no source diff exists.

## 10. Next research batch

**Next Batch 463 — D-01 G1 Adversarial Source-Diff Review, Error-Precedence Matrix and Minimal Regression Blast Radius.**

- Challenge the exact G1-A/B/C order against adversarial inputs and exceptions.
- Define precedence when route, planner, orchestrator, generation, persistence and assessment failures overlap.
- Review deep-copy safety for nested engine_payload and non-graph route identity.
- Define how to avoid partial status mutation when lesson generation or persistence fails.
- Reconcile all 20 FI cases with exact implementation stage and expected API response.
- Documentation-only; no source, tests, fixtures, dependencies, CI or deployment changes.

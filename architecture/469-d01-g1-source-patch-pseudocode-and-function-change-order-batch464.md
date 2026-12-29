# D-01 G1 Source Patch Pseudocode, Exact Function-Level Change Order and Review Checklist — Batch 464

**Document ID:** MINDLOOM-ARCH-469  
**Research batch:** 464  
**Status:** IN_RESEARCH / DRAFT — function-level implementation design only; no source/tests changed or executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–468  
**Decision:** G1 implementation remains PENDING explicit owner approval

---

## 1. Executive result

This batch turns the reviewed G1 design into a precise function-level change order. It is pseudocode and review guidance only; it is not a patch and does not authorize code edits.

The approved implementation surface remains:
- src/ai_engine.py;
- api/index.py;
- tests/test_lesson_graph_normalization_safety.py;
- new tests/test_api_graph_fail_closed.py;
- tests/test_assessment_generation_limits.py.

The critical source-level choices are now fixed:
- _normalize gets a keyword-only allow_graph_draw=False internal parameter;
- graph retention requires literal True plus a callable validator returning a non-empty string;
- generate_lesson never exposes or passes graph authorization;
- graph-request routes are deep-copied after selected-subject override and level assignment;
- only graph_expression is removed from the execution copy;
- the same execution copy reaches TaskPlanner and ExecutionOrchestrator;
- graph_capability is attached after no_matching compatibility conversion;
- lesson.visual_status is attached only after successful lesson normalization;
- assessment prompts receive title and steps only.

## 2. Function-level change order

### 2.1 src/ai_engine.py imports

No new import is required for the graph gate. The existing optional import of graph_spec._clean remains guarded.

Do not:
- make graph_spec a required dependency;
- import graph renderer modules eagerly;
- install NumPy/SymPy in the API base environment;
- add a provider or network fallback for graph validation.

### 2.2 AIEngine._normalize

Current source location: src/ai_engine.py around line 504.

Proposed structural pseudocode:

~~~python
@staticmethod
def _normalize(lesson, *, allow_graph_draw: bool = False):
    # Existing lesson/title/step validation remains unchanged.
    ...
    if kind == "graph":
        expr = draw.get("expression")
        valid_graph = (
            allow_graph_draw is True
            and isinstance(expr, str)
            and graphs < 2
            and callable(_clean_expr)
        )
        if valid_graph:
            try:
                cleaned = _clean_expr(expr)
                valid_graph = isinstance(cleaned, str) and bool(cleaned.strip())
            except Exception:
                valid_graph = False

        if valid_graph:
            # Preserve the current graph output shape and finite-axis checks.
            ...
        else:
            draw = {"type": "text", "content": content}
    ...
~~~

Review constraints:
- Keep the current title, say, draw content, sequence, kind/source, length and board-equality validation.
- Keep the existing maximum graph count.
- Use literal identity check for True; do not use truthiness.
- Do not call _clean_expr when allow_graph_draw is false.
- When true, validator must exist and return a non-empty string.
- Catch ordinary Exception from the validator and downgrade; do not catch BaseException.
- Preserve the original expression in the retained graph object unless a separate renderer contract change is approved. The current _clean result is used as an acceptance check, not as a graph computation.
- Graph fallback must preserve content so the existing sequence.write-to-draw.content equality check still succeeds.
- A malformed graph draw must not invalidate otherwise valid math/text steps.
- Do not add allow_graph_draw to AIEngine.__init__, instance attributes or generate_lesson signature.

### 2.3 AIEngine.generate_lesson

Current source location: src/ai_engine.py around line 688; normalization call around line 742.

Required change: no authorization parameter or call-site change.

The generation path remains:

~~~python
parsed = self._parse_json(choice.message.content)
lesson = self._normalize(parsed) if parsed is not None else None
~~~

Because the normalizer default is false, every public lesson generated through this method is fail-closed. Internal unit tests may call _normalize(..., allow_graph_draw=True) directly to test the explicit branch; that is not a production authorization path.

Do not add:
- allow_graph_draw to generate_lesson;
- a graph permission in model_token_budgets;
- a graph permission in the provider prompt;
- a graph authorization flag to AIEngine instance state.

### 2.4 api/index.py import

Add only the standard-library deep-copy import:

~~~python
from copy import deepcopy
~~~

No third-party dependency is needed.

### 2.5 api.index._create_lesson — route selection and copy

Current source location: api/index.py around line 244.

Preserve the existing order:
1. AIEngine and QuestionRouter;
2. router failure early return;
3. selected-subject override;
4. level assignment.

Immediately after level assignment:

~~~python
original_route = route
graph_requested = bool(original_route.get("graph_expression"))

if graph_requested:
    execution_route = deepcopy(original_route)
    execution_route.pop("graph_expression", None)
else:
    execution_route = original_route
~~~

Then:

~~~python
plan = TaskPlanner().plan(execution_route)
execution = _orchestrator().execute(execution_route, plan=plan)
~~~

Review constraints:
- original_route is post-selected-subject and post-level assignment;
- do not snapshot before the existing selected-subject override;
- non-graph requests preserve object identity;
- graph requests deep-copy the JSON-compatible route to protect nested engine_payload aliases;
- remove only graph_expression;
- do not clear expression, equation, engine_capability, engine_payload, intent, language, topic, subject or level;
- do not mutate original_route;
- do not make separate copies for planner and orchestrator;
- do not retry with original_route.

### 2.6 _create_lesson — compatibility conversion and graph diagnostic

Keep the current no_matching_capability conversion. Immediately after it, if graph_requested, attach:

~~~python
execution["graph_capability"] = {
    "requested": True,
    "executed": False,
    "status": "UNAVAILABLE",
    "reason": "graph_visual_pipeline_not_ready",
}
~~~

This placement ensures:
- diagnostic survives the no_matching replacement object;
- invalid_plan/execution_failed/partially_executed status remains unchanged;
- format_engine_context sees only validated successful executions because it ignores graph_capability;
- the diagnostic does not become a capability execution result.

For a non-graph route, do not add graph_capability.

Do not attach this object to route, plan, lesson or a new top-level response field.

### 2.7 _create_lesson — generation failure and success

Keep the existing call to ai.generate_lesson and the existing minimum-three-step failure check.

On failure:
- return the current lesson_generation failure envelope;
- include the execution object, which already contains graph_capability when requested;
- do not create a lesson object;
- do not attach visual_status;
- do not persist.

On success:
1. remove internal _generation_attempts as today;
2. if graph_requested, add lesson["visual_status"] = "DEGRADED_TEXT_ONLY";
3. build the existing response object with unchanged top-level keys;
4. if authenticated, persist that exact lesson object;
5. if guest, return without persistence.

Do not add visual_status to non-graph lessons. Do not trust a model-provided status; _normalize must discard unknown top-level lesson keys before the API attaches its own value.

### 2.8 api.index.generate_assessment — prompt projection

Current source location: api/index.py around line 647.

Replace full-object serialization with a learner-content projection:

~~~python
assessment_lesson = {
    "title": lesson.get("title"),
    "steps": lesson.get("steps"),
}
source = json.dumps(assessment_lesson, ensure_ascii=False)[:10000]
~~~

Review constraints:
- keep every step;
- preserve say, draw, sequence, kind and source fields within steps;
- do not mutate the loaded lesson object;
- exclude visual_status and unknown operational metadata;
- preserve the existing 10,000-character bound;
- leave assessment quotas, question schema, reuse, answer secrecy and persistence unchanged.

## 3. Exact response contract

### 3.1 Graph-request success

The existing top-level response keys remain unchanged. Only these nested additions are permitted:

engine_execution.graph_capability:
- requested: true
- executed: false
- status: UNAVAILABLE
- reason: graph_visual_pipeline_not_ready

lesson.visual_status:
- DEGRADED_TEXT_ONLY

The lesson steps themselves contain no graph draw after normalizer default-deny. Math/text draw and sequence fields remain unchanged.

### 3.2 Non-graph success

- no graph_capability object;
- no visual_status field;
- route identity behavior unchanged;
- no new response keys;
- existing engine_execution and lesson shape preserved.

### 3.3 Graph-request generation failure

- existing ok=false and stage=lesson_generation;
- route and plan preserved;
- engine_execution.graph_capability present;
- no lesson field;
- no visual_status;
- no persistence.

### 3.4 Router/auth/rate-limit failures

- router failure returns existing question_routing object without graph diagnostic;
- invalid auth remains HTTP 401;
- rate limit remains HTTP 429 with Retry-After;
- no AI call or persistence before admission.

### 3.5 Authenticated persistence failure

- preserve the existing safe HTTP 503 behavior;
- do not return saved=true;
- do not add new retry or transaction semantics;
- no new database schema or migration.

## 4. Test implementation order and exact assertions

### G1-A — normalizer

File: tests/test_lesson_graph_normalization_safety.py

1. NRM-001: allow_graph_draw=True, validator unavailable -> text.
2. NRM-002: allow_graph_draw=True, validator returns None -> text.
3. NRM-003: allow_graph_draw=True, validator raises -> text; no exception.
4. NRM-004: omitted parameter, valid cleaner -> text.
5. NRM-005: explicit false, valid cleaner -> text.
6. NRM-006/007: math/text unchanged.
7. NRM-008: only graph in mixed lesson downgraded.
8. NRM-009: child process blocks optional graph import and still denies.
9. NRM-010: malformed expression type denied.
10. Additional negative validator returns False/empty/non-string.
11. Separate internal-only positive branch test with literal True and valid cleaner.
12. Run unchanged teaching-sequence tests.

### G1-B — public API route

New file: tests/test_api_graph_fail_closed.py

- Assert graph_requested is captured from the post-selection route.
- Assert graph execution route is a deep copy.
- Assert nested engine_payload identity differs while values remain equal.
- Assert only graph_expression is removed.
- Assert planner and orchestrator receive the exact same execution_route object.
- Assert original route remains unchanged even if a controlled downstream subject handler mutates nested payload.
- Assert graph registry spy count is zero.
- Assert real safe_arithmetic still executes in mixed cases.
- Assert no_matching conversion retains graph_capability.
- Assert execution status is not overwritten.
- Assert model-emitted graph on a non-graph route is downgraded without a graph-request diagnostic.
- Assert request-supplied allow_graph_draw/graph_ready fields have no effect.

### G1-C — persistence and assessment

Files:
- tests/test_api_graph_fail_closed.py;
- tests/test_assessment_generation_limits.py.

- Guest: no _sb_request calls.
- Authenticated: exact lesson object, including visual_status, is captured in lesson_content.
- No graph geometry or graph execution artifact is persisted.
- Empty session representation -> saved=false.
- Persistence exception -> safe HTTP 503; no saved=true.
- Assessment prompt includes title and steps.
- Assessment prompt excludes visual_status and operational metadata.
- Existing assessment reuse/quota/answer-secrecy tests remain unchanged.

## 5. Minimal review checklist

### AIEngine
- [ ] _normalize signature is keyword-only and default false.
- [ ] only literal True can request internal graph validation.
- [ ] validator missing/None/False/empty/non-string/exception all deny.
- [ ] no optional dependency failure can permit graph.
- [ ] generate_lesson does not expose or pass authorization.
- [ ] graph fallback retains board content and sequence parity.
- [ ] math/text behavior remains unchanged.

### API route
- [ ] original_route is captured after selected-subject override and level.
- [ ] non-graph route remains same object.
- [ ] graph route uses deepcopy.
- [ ] only graph_expression is removed.
- [ ] nested engine_payload cannot alias original.
- [ ] planner and orchestrator receive same copy.
- [ ] no plan surgery or retry with original route.
- [ ] graph diagnostic attached after compatibility conversion.
- [ ] overall execution.status remains unchanged.
- [ ] visual_status only after successful lesson normalization.
- [ ] failed generation has no lesson status or persistence.
- [ ] response top-level keys unchanged.

### Assessment and persistence
- [ ] exact returned lesson object is persisted.
- [ ] guest remains non-persistent.
- [ ] saved=true requires a returned session representation.
- [ ] assessment prompt contains title/steps only.
- [ ] lesson object is not mutated by projection.
- [ ] JSONB 262,144-byte limit remains unchanged.
- [ ] no migration, activity metadata or frontend status banner.

### Scope and safety
- [ ] only approved files changed.
- [ ] no new dependency or environment authorization.
- [ ] no live provider, Supabase or network test.
- [ ] no production rollout or merge without separate approval.

## 6. Open implementation questions

- Whether to preserve a direct internal positive graph-normalizer test after G1; recommended yes, but clearly label it internal-only.
- Whether the graph-request diagnostic should be included in server logs as a fixed event; G1 does not require new logging.
- Whether assessment prompt projection should additionally bound each step field before JSON serialization; current total 10,000-character cap remains, and any deeper truncation policy needs separate design.
- Whether the route deep copy needs a defensive try/except. Since the route is JSON-compatible, failure should be treated as a safe request failure, not a fallback to original-route execution.
- Whether to update any old uncollected module-level retry tests; outside the exact G1 test file boundary unless separately approved.

## 7. Next research batch

**Next Batch 465 — D-01 G1 Code-Review Threat Model, Mutation Matrix and Negative-Control Completeness.**

- Challenge every proposed line against authorization, route mutation, nested alias, model metadata, status spoofing and persistence leakage attacks.
- Define exact mutation tests for false/truthy authorization values and validator return types.
- Check status placement against all execution states and generation/persistence failures.
- Verify assessment projection cannot mutate stored content or remove learner-facing sequence.
- Produce a final owner-approval checklist with unresolved decisions separated from fixed safety invariants.
- Documentation-only; no source, tests, fixtures, dependencies, CI or deployment changes.

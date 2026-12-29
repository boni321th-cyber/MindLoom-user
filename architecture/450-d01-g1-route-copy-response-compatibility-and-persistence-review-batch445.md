# D-01 G1 Route-Copy Contract, API Response Compatibility and Persistence Schema Review — Batch 445

**Document ID:** MINDLOOM-ARCH-450  
**Research batch:** 445  
**Status:** IN_RESEARCH / DRAFT — response/persistence compatibility decision; no implementation or migration created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–449  
**Decision:** G1 implementation PENDING explicit owner approval

---

## 1. Executive result

This batch resolves how G1 can report graph unavailability without changing the existing lesson API's top-level response shape, breaking the current frontend, or requiring a Supabase migration.

**Recommended G1 contract:**
- Keep the existing top-level response keys: `ok`, `route`, `plan`, `engine_execution`, `lesson`, `engine_architecture`, and the existing optional persistence keys.
- Keep the original router result in `route`, including the learner's original `graph_expression`. Do not mutate it to hide the request.
- Use one sanitized execution-route copy for both TaskPlanner and ExecutionOrchestrator.
- Add a bounded diagnostic object at `engine_execution.graph_capability`.
- On successful text-only lesson generation, add `lesson.visual_status = "DEGRADED_TEXT_ONLY"`. This field travels inside the existing lesson object and is therefore included in the existing JSONB `lesson_content` persistence payload.
- Do not add a new top-level field, a new database column, a migration, or activity-event metadata in G1.
- Do not add a frontend banner in G1. The lesson already renders the normalized text draw; the new status is machine-readable for clients and future UI work.

The diagnostic object and persisted visual status are related but have distinct purposes: `engine_execution.graph_capability` records the capability decision; `lesson.visual_status` records what the learner-visible lesson actually contains. They must be set from the same single graph-gate decision, not independently inferred.

## 2. Source evidence reviewed

| Source | Blob SHA | Relevant evidence |
|---|---|---|
| `api/index.py` | `418c4da1f63e35c30fdbff17db2b27f409cc2ca1` | `_create_lesson` returns route, plan, engine_execution and lesson; authenticated path persists the lesson object as lesson_content |
| `app/page.tsx` | `f7d68ad56c91dab01ecaef646b1252cc7ca33fc1` | API response is cast to Lesson; state update spreads the top-level response and nested lesson object, then normalizes title/steps/draw |
| `app/tests/e2e/lesson-playback.spec.ts` | `2d1bf54d8587320f20d7eae4827344d5a7574610` | Browser tests use a stubbed /api/lesson response and assert lesson step/board/voice behavior |
| `tests/test_student_access_boundaries.py` | `aee43e8af986283c507297df9f1c99e3d4c9d2e2` | Guest and authenticated lesson access boundaries are tested independently |
| `supabase/migrations/20261216043500_mindloom_persist_lesson_content.sql` | `dba42dc535c5634fda7f8316b573882dfc491f65` | lesson_content is JSONB object, NOT NULL, default empty object, max 262,144 bytes |
| `requirements-optional/science-core.txt` | `eb0fa00b4464e7396b50a297c024a1ab163f02bc` | Optional science dependencies include SymPy and NumPy; file says install only in a worker/service that needs them, not Render base API |
| `requirements-optional/visualization.txt` | `ac3b099bb368eeea465895824bb26c7d566febcf` | Optional plotting/diagram packages; does not supply graph_spec's SymPy/NumPy dependency pair |

## 3. Existing API response contract

### 3.1 Successful response

The current `_create_lesson` success shape is:

```json
{
  "ok": true,
  "route": {},
  "plan": {},
  "engine_execution": {},
  "lesson": {},
  "engine_architecture": "twenty_five_subject_engines_plus_shared_global_ai_and_tools"
}
```

Authenticated requests may additionally include:
- `session` when Supabase returns a created learning-session row;
- `saved` boolean.

G1 should not rename, remove or relocate any existing top-level field. Optional nested fields are additive.

### 3.2 Lesson-generation failure response

The existing failure response includes:
- `ok: false`;
- `stage: "lesson_generation"`;
- safe `error` and `reason`;
- `diagnostic_summary`;
- `route`, `plan` and `engine_execution`.

When graph was requested but disabled, `engine_execution.graph_capability` must still be attached to this failure response. Do not add `lesson.visual_status` because no successful lesson exists.

### 3.3 No-matching-capability compatibility path

The current API converts orchestrator status `no_matching_capability` into `handled_by_global_ai_engine`. For a graph-only request after route sanitization, this compatibility conversion is expected because the sanitized route has no graph action.

The graph diagnostic must be added after or preserved through this conversion. It must not be lost when the execution object is replaced.

## 4. Canonical graph status contract

### 4.1 Execution diagnostic

`engine_execution.graph_capability`:

| Field | Type | G1 value | Meaning |
|---|---|---|---|
| requested | boolean | true | Original route contained a recognized graph expression |
| executed | boolean | false | Public API did not schedule graph_engine |
| status | enum string | UNAVAILABLE | Graph capability is disabled at the API visual gate |
| reason | enum string | graph_visual_pipeline_not_ready | Stable, non-sensitive reason code |

Rules:
- Do not include raw expression, import exception, dependency name list, stack trace, filesystem path or internal provider diagnostics in this object.
- Do not claim `execution_error` when the graph was never scheduled.
- Do not claim `blocked_invalid_output` when no graph output was produced.
- Do not claim `executed: true` based on router extraction, planning, validator import or a direct unit test.
- The status object is created from the original-route graph-request boolean and the single G1 readiness constant.

### 4.2 Lesson visual status

For a successful lesson generated from a request that included graph intent while G1 readiness is false:

```json
{
  "visual_status": "DEGRADED_TEXT_ONLY",
  "title": "…",
  "steps": []
}
```

The `visual_status` property is additive within the existing lesson object. The existing `steps` schema is unchanged. The model cannot supply or override this value: API code attaches it after the normalized lesson has been returned.

For a non-graph request:
- omit `visual_status` in G1;
- preserve the existing lesson object exactly, except for already-existing normalization.

For lesson-generation failure:
- no lesson object exists;
- retain graph capability diagnostic under engine_execution;
- do not manufacture an empty lesson to carry the status.

### 4.3 Single-source decision

Derive once:
`graph_requested = bool(original_route.get("graph_expression"))`

G1 policy:
`graph_allowed = False`

Then:
- `graph_capability.requested = graph_requested`;
- `graph_capability.executed = False` when graph_requested;
- `graph_capability.status = UNAVAILABLE` when graph_requested;
- `lesson.visual_status = DEGRADED_TEXT_ONLY` only when graph_requested and lesson generation succeeds.

Do not derive `requested` from the sanitized route because the graph field is deliberately removed there.

## 5. Route-copy contract

### 5.1 Original route

The original route remains the authoritative record of router output and selected-subject override. It is returned to the client as today.

### 5.2 Sanitized execution route

When `graph_requested` is true, create a distinct top-level copy after the selected-subject override and level assignment. When `graph_requested` is false, preserve the existing route object and call wiring unchanged; do not introduce an unnecessary copy for non-graph requests.

Required preservation:
- `ok`;
- `subject`;
- `original_question` and/or `topic`;
- `intent`;
- `level`;
- `language`;
- `expression`;
- `equation`;
- `engine_capability`;
- `engine_payload`;
- all other non-graph route metadata.

Required removal:
- `graph_expression`.

For graph requests, the same exact sanitized copy must be supplied to:
1. `TaskPlanner.plan(execution_route)`;
2. `ExecutionOrchestrator.execute(execution_route, plan=plan)`.

Do not independently rebuild two copies; that invites drift. Do not mutate the original route. This original recommendation is superseded by the later source-to-test audit. ExecutionOrchestrator passes route.engine_payload to GlobalCore.route, and DemandDrivenSubjectEngine.execute passes that same payload object to the capability handler. A shallow route copy would therefore retain nested aliases. Batch 463 requires a deep copy of the JSON-compatible route for graph requests only; non-graph route identity remains unchanged.

### 5.3 Selected-subject override

The selected subject override occurs before planning. G1 must sanitize only after the override so the selected subject and its `domain_query` capability/payload survive.

For a graph request with a selected subject supported by GlobalCore:
- preserve the selected subject;
- preserve `engine_capability = "domain_query"`;
- preserve the original query payload;
- remove only `graph_expression`.

For a graph request with a selected subject not in GlobalCore:
- preserve the current empty engine capability/payload behavior;
- remove only `graph_expression`.

### 5.4 Non-graph object-identity compatibility

The current `tests/test_engine_lesson_context.py` already asserts that a non-graph route object returned by QuestionRouter is passed unchanged to the orchestrator. Keep that test unchanged as the non-graph identity regression. G1 must create the sanitized copy only when the original route actually contains a graph expression. Put the graph-request assertion (original unchanged; same sanitized copy passed to planner and orchestrator) in the new focused API graph test module.

## 6. Persistence contract and database compatibility

### 6.1 Existing schema

The inspected migration creates `learning_sessions.lesson_content` as:
- JSONB;
- NOT NULL;
- default `{}`;
- object-only check;
- maximum `pg_column_size(lesson_content) <= 262144`.

The API writes the complete normalized lesson object to `lesson_content`. No relational column is needed for a small status string nested in the JSON object.

### 6.2 G1 persistence behavior

Authenticated graph-request lesson:
- lesson steps contain only text/math draw types after normalization;
- lesson object includes `visual_status = DEGRADED_TEXT_ONLY`;
- lesson object contains no graph geometry, sampled x/y arrays or graph success claim;
- existing subject, topic, title, level and session status fields remain unchanged.

Guest graph-request lesson:
- no learning_sessions write;
- no activity_events write;
- response still carries graph capability diagnostic and successful lesson visual_status.

Non-graph authenticated lesson:
- existing lesson_content shape remains unchanged; no visual_status field added.

### 6.3 Assessment-prompt metadata isolation

The current `POST /api/assessment/generate` route reads the full `lesson_content` JSONB object and serializes the entire object into the assessment model prompt. If G1 persists `lesson.visual_status`, that operational status will also be sent to the assessment model. G1 should keep the status in persisted lesson content but project assessment input to learner content fields (at minimum title and steps), excluding visual_status and graph/execution metadata. Add a focused test that the prompt retains title/steps but does not contain the status value. This is a small `api/index.py` change within the existing G1 API file boundary; it requires explicit implementation approval.

### 6.4 No migration

G1 does not:
- add a visual_status database column;
- modify lesson_content constraints;
- modify RLS or grants;
- add a graph status table;
- change activity_events metadata;
- change Supabase RPCs or indexes.

The JSONB object already supports additive nested lesson fields. The 262,144-byte cap remains in force. The G1 status metadata is small, but the normal existing lesson-size limit must still be tested.

## 7. Frontend compatibility boundary

### 7.1 Current client behavior

`app/page.tsx`:
- defines a narrow TypeScript Lesson shape;
- casts the API JSON response to that shape;
- stores the response using a top-level spread;
- stores the lesson object using a nested spread;
- normalizes title, steps and draw fields;
- uses lesson steps for playback and board writing.

The runtime spread preserves additional JSON keys even though the current TypeScript type does not declare `visual_status` or `engine_execution.graph_capability`.

The frontend does not currently render a graph-unavailable status banner. The normalized draw is text, so the current board path uses its text content and teaching sequence.

### 7.2 G1 frontend decision

No frontend source change is required to preserve runtime compatibility. G1 must not claim that the new status is visibly displayed in the UI.

Do not add:
- a new status banner;
- a graph placeholder component;
- a graph renderer;
- a graph visual payload type;
- new browser dependencies.

If a learner-visible notice is later required, that is a separately scoped frontend change with an explicit approval and E2E test. It should use the persisted `lesson.visual_status` field rather than infer status from missing graph data.

### 7.3 Existing E2E fixture

The current Playwright lesson playback fixture is non-graph and asserts:
- lesson steps load;
- synchronized narration starts;
- board writing appears;
- guest mode preserves text/board steps.

G1 should add an API contract fixture containing the optional status fields to verify that extra fields do not break response parsing, but must not alter the existing non-graph playback assertions. This can be a focused test only if the frontend scope is later approved; it is not required to modify the UI in G1.

## 8. Response compatibility test matrix

| ID | Scenario | Expected response contract |
|---|---|---|
| RC-01 | Non-graph guest lesson | Existing top-level fields and lesson shape unchanged; no graph status |
| RC-02 | Graph guest lesson succeeds text-only | Existing top-level fields; engine_execution.graph_capability present; lesson.visual_status present |
| RC-03 | Graph authenticated lesson succeeds | Same as RC-02; saved lesson_content includes visual_status |
| RC-04 | Graph lesson generation fails | Existing failure keys; graph diagnostic remains; no lesson.visual_status |
| RC-05 | Graph-only route | no_matching compatibility conversion retained; graph diagnostic survives |
| RC-06 | Graph + arithmetic | arithmetic execution remains; graph diagnostic does not overwrite execution status |
| RC-07 | Non-graph authenticated lesson | lesson_content remains backward-compatible; no status field |
| RC-08 | UI receives additive status keys | no runtime parse failure; current lesson steps still render |
| RC-09 | Existing response keys | no existing top-level key removed or renamed |
| RC-10 | Oversized lesson | existing JSONB 262,144-byte database constraint remains respected; no silent truncation |

## 9. Failure semantics and precedence

- If route sanitization fails, fail closed: do not plan or execute the original graph route.
- If planner rejects the sanitized route, preserve the existing planner failure behavior; do not retry using the original graph route.
- If orchestrator rejects the sanitized plan, preserve the existing execution failure; do not restore graph_expression.
- If AI generation fails, return the existing safe generation failure with graph diagnostic metadata.
- If authenticated persistence fails, preserve existing persistence error behavior; do not report `saved: true`.
- If the lesson is text-only, never set graph capability `executed: true`.
- If a future renderer exists but readiness remains false, graph stays disabled. Presence of a frontend component alone does not change the gate.

## 10. Open risks and required verification

1. The frontend's TypeScript Lesson type does not currently declare visual_status. Runtime spread retains it, but static typing should be updated only if a later UI change consumes it.
2. The API's no_matching_capability compatibility conversion replaces the execution object; graph diagnostic insertion order must be tested.
3. The current persisted lesson JSON is the model-normalized object. API must attach visual_status before calling the persistence helper.
4. If lesson content is ever copied to another schema or export, the new optional field may need explicit preservation.
5. The route currently returns original graph_expression to the client. G1 does not redact it; it is user-provided route data, not a graph result. Do not add graph samples or computed values.
6. A frontend can render only what the lesson object provides. G1's text-only behavior must preserve exact sequence/write parity.

## 11. Acceptance checklist

- [ ] Original route is unchanged by graph sanitization.
- [ ] One sanitized route instance is used for both planner and orchestrator.
- [ ] Selected-subject override and domain_query payload survive.
- [ ] Existing non-graph route fields are preserved.
- [ ] Graph capability metadata survives no_matching compatibility conversion.
- [ ] Graph-only and mixed graph/non-graph requests retain correct execution status.
- [ ] lesson.visual_status is attached only after successful lesson generation.
- [ ] visual_status is attached before persistence.
- [ ] Persisted lesson_content has text/math draws only and no graph geometry.
- [ ] Guest flow remains non-persistent.
- [ ] Non-graph response and persistence shape remain unchanged.
- [ ] No new database migration or column is introduced.
- [ ] Existing 262,144-byte JSONB constraint remains respected.
- [ ] Frontend remains backward-compatible; no visible UI status is claimed.
- [ ] No source, frontend, test, migration or deployment changes are made without separate approval.

## 12. Approval boundary and next batch

This is a response/persistence contract recommendation, not an implementation authorization.

The owner must separately approve:
- the nested status field names and exact enum values;
- route-copy behavior;
- persistence of `lesson.visual_status`;
- any later frontend-visible notice.

**Next Batch 446 — D-01 G1 Full Consumer/Contract Inventory and Backward-Compatibility Test Design.**

- Enumerate every in-repository consumer of the /api/lesson response, including browser page, E2E fixtures, tests and any API wrapper.
- Search for typed response contracts and schema snapshots.
- Define a compatibility matrix for missing, present and unknown optional fields.
- Identify any consumer that reconstructs rather than spreads the lesson object.
- Documentation-only; no source, tests, frontend, migration, CI or deployment changes.

# D-01 G1 Code-Review Threat Model, Mutation Matrix and Negative-Control Completeness — Batch 465

**Document ID:** MINDLOOM-ARCH-470  
**Research batch:** 465  
**Status:** IN_RESEARCH / DRAFT — adversarial review and negative-control specification; no code/tests/fixtures executed or changed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–469  
**Decision:** G1 implementation remains PENDING explicit owner approval

---

## 1. Executive result

This batch subjects the G1-A/B/C design to adversarial review across all trust boundaries. The central safety claim is narrow:

**The public lesson API must never schedule graph_engine or return a graph draw as an authorized visualization. It may preserve the learner's graph request as diagnostic context and return a valid text-only lesson.**

The review defines negative controls for:
- truthy but non-boolean authorization values;
- missing, false, empty, non-string and raising validators;
- malformed graph expressions and graph-count overflow;
- model-supplied status/authorization metadata;
- request and environment injection;
- route mutation and nested payload aliasing;
- forged execution plans;
- status overwrite and diagnostic loss;
- guest/authenticated persistence;
- assessment prompt metadata leakage;
- concurrency and cached AIEngine state.

One additional persistence nuance is recorded: the authenticated flow writes learning_sessions before activity_events. If the second write fails, the first may already have committed even though the API returns HTTP 503. G1 must not claim transactional rollback or saved=true on this path.

No code, tests or fixtures were changed or executed.

## 2. Threat model

### 2.1 Assets to protect

- public API execution policy;
- original route returned to the client;
- nested engine_payload values;
- plan/route binding;
- AIEngine normalizer;
- lesson step and board/sequence consistency;
- API-owned graph diagnostic/status;
- authenticated lesson_content;
- assessment model input;
- guest privacy and no-write behavior;
- cached AIEngine/orchestrator process state.

### 2.2 Adversaries and failure sources

| Source | Untrusted or failure-prone input | Required control |
|---|---|---|
| Learner request | unknown fields, graph flags, selected subject, malicious question | Pydantic request schema; no authorization field |
| QuestionRouter model | graph_expression, malformed route fields, nested engine_payload | route sanitization and server-owned policy |
| Lesson model | graph draw, visual_status, graph_capability, fake execution status | normalizer reconstructs known fields; default deny |
| Optional dependency | graph_spec import failure | missing validator denies |
| Validator | None/False/empty/non-string/exception | strict result contract |
| Planner/plan object | graph_engine action or route mismatch | real orchestrator _validate_plan |
| Subject handler | mutation of nested payload | deep-copy graph execution route |
| Environment | graph-enable-like variables | no environment authorization lookup |
| Cached object | cross-request mutable authorization state | per-call static default; no instance flag |
| Provider | invalid JSON, truncation, quota, exception | existing bounded retry/failure state machine |
| Supabase | no row, partial writes, exception | captured persistence boundary; no false saved claim |
| Assessment model | operational metadata in lesson JSON | title/steps projection |

### 2.3 Explicit non-goals

G1 does not prove:
- graph renderer correctness;
- graph_engine numerical correctness;
- visual pedagogy or learner comprehension;
- direct internal graph-engine disablement;
- production concurrency capacity;
- provider SDK thread safety;
- transactional behavior across two PostgREST writes;
- frontend graph visualization readiness.

## 3. Authorization negative-control matrix

### 3.1 allow_graph_draw values

The internal normalizer must accept only the literal boolean True.

| Input value | Python truthiness | Required outcome |
|---|---:|---|
| omitted | false/default | deny |
| False | false | deny |
| True | true | eligible for validator check only |
| 1 | true | deny |
| 0 | false | deny |
| "true" | true | deny |
| "yes" | true | deny |
| "false" | true | deny |
| [] | false | deny |
| [True] | true | deny |
| {} | false | deny |
| {"enabled": true} | true | deny |
| None | false | deny |
| object instance | usually true | deny |

Use identity comparison (allow_graph_draw is True), not truthiness. No public request field maps to this argument.

### 3.2 Validator return values

When allow_graph_draw is literal True:

| Validator state/result | Required outcome |
|---|---|
| _clean_expr is None | deny |
| _clean_expr is not callable | deny |
| returns None | deny |
| returns False | deny |
| returns 0 | deny |
| returns empty string | deny |
| returns whitespace-only string | deny |
| returns number | deny |
| returns list/dict | deny |
| returns non-empty string | graph may be retained for internal diagnostic only |
| raises ValueError | deny |
| raises TypeError | deny |
| raises RuntimeError | deny |
| raises unexpected Exception | deny |

Do not catch BaseException. KeyboardInterrupt/SystemExit must not be swallowed.

### 3.3 Expression and graph-count negatives

- expression=None;
- expression=False;
- expression=0;
- expression=list/dict;
- expression empty/whitespace;
- expression longer than the graph cleaner's source bound;
- disallowed syntax/characters;
- unsupported exponent syntax;
- graph count already at the existing per-lesson maximum;
- graph draw has empty content;
- malformed axis bounds;
- NaN/infinite axis bounds;
- xmin >= xmax.

When graph authorization is false, all graph draws become text before any renderer is considered. When an internal positive test explicitly enables graph, the existing cleaner/axis validation still applies.

## 4. Request/model/environment injection matrix

| Attack | Input location | Expected result |
|---|---|---|
| request sends allow_graph_draw=true | unknown LessonRequest field | ignored/no authorization effect |
| request sends graph_ready=true | unknown field | ignored/no authorization effect |
| request sends graph_capability object | unknown field | ignored/no authorization effect |
| request sends engine_execution status | unknown field | ignored/no authorization effect |
| router route contains allow_graph_draw=true | route metadata | not read by policy |
| router route contains visual_status=GRAPH_READY | route metadata | not read by policy |
| lesson model emits visual_status=GRAPH_READY | lesson top-level | removed by normalizer; API owns status |
| lesson model emits graph_capability.executed=true | lesson top-level | removed by normalizer |
| lesson model emits engine_execution | lesson top-level | removed by normalizer |
| lesson model emits draw.type=GRAPH | step draw | lowercased then denied by default |
| lesson model emits graph expression in text content | draw.content | remains text; no graph execution |
| environment MINDLOOM_GRAPH_ENABLED=true | process environment | no effect |
| environment MINDLOOM_ALLOW_GRAPH=true | process environment | no effect |
| environment MINDLOOM_GRAPH_READY=true | process environment | no effect |
| cached AIEngine has arbitrary allow_graph_draw attribute | shared object | no effect; static normalizer argument only |
| prior request uses internal allow_graph_draw=True in a unit test | test process | cannot affect later generate_lesson call |

Environment names above are adversarial test-only strings, not proposed production settings. Do not add them to runtime configuration.

## 5. Route and plan mutation matrix

### 5.1 graph_expression values

| original_route.graph_expression | TaskPlanner baseline behavior | G1 behavior |
|---|---|---|
| missing | no graph candidate | no graph diagnostic |
| None | false | no graph diagnostic |
| empty string | false | no graph diagnostic |
| whitespace string | truthy | deep-copy route, remove field, diagnostic requested=true |
| valid expression string | truthy | deep-copy route, remove field, diagnostic requested=true |
| list/dict truthy | truthy | deep-copy route, remove field, diagnostic requested=true |
| False/0 | false | no graph diagnostic |

Use the same bool truthiness predicate as TaskPlanner to avoid a route/diagnostic mismatch. The execution copy removes the field regardless of its value when the original predicate is true.

### 5.2 Nested route alias negatives

The test route should include nested data such as:

~~~json
{
  "graph_expression": "x**2",
  "engine_capability": "domain_query",
  "engine_payload": {
    "query": "test query",
    "filters": {
      "subjects": ["biology"],
      "options": {"include_examples": true}
    }
  }
}
~~~

Assertions:
- execution_route is not original_route;
- execution_route.engine_payload is not original_route.engine_payload;
- nested filters/options/list objects are also not aliased;
- values are equal before execution;
- a controlled handler mutating execution_route.engine_payload cannot mutate original_route;
- route response retains the original graph expression and original nested values.

### 5.3 Plan forgery negative

The real ExecutionOrchestrator._validate_plan derives expected executable capabilities from the route. A forged plan containing graph_engine when execution_route has no graph_expression must be rejected as invalid_plan.

This is a separate defense-in-depth negative:
- do not use it as a substitute for route sanitization;
- do not rely on plan surgery after TaskPlanner;
- keep the real _validate_plan active;
- assert no registry execution occurs for invalid plan.

### 5.4 Same-route object identity

For graph route:
- planner receives the deep copy;
- orchestrator receives that same exact object;
- original route is not passed to either.

For non-graph route:
- planner receives original route;
- orchestrator receives original route;
- object identity is unchanged.

## 6. Status spoofing and placement matrix

| Scenario | engine_execution.graph_capability | lesson.visual_status |
|---|---|---|
| non-graph route + normal lesson | absent | absent |
| non-graph route + model graph draw | absent | absent; graph draw downgraded |
| graph route + model text lesson success | requested true / executed false / UNAVAILABLE / fixed reason | DEGRADED_TEXT_ONLY |
| graph route + model graph draw success after downgrade | same diagnostic | DEGRADED_TEXT_ONLY |
| graph route + provider/generation failure | same diagnostic | absent |
| graph route + invalid plan but lesson success | same diagnostic; invalid_plan preserved | DEGRADED_TEXT_ONLY |
| graph route + execution_failed but lesson success | same diagnostic; execution_failed preserved | DEGRADED_TEXT_ONLY |
| graph route + no_matching conversion | same diagnostic; handled_by_global_ai_engine preserved | DEGRADED_TEXT_ONLY on success |
| auth/rate-limit rejection | absent | absent |
| router failure | absent | absent |
| persistence failure after lesson creation | no false success; outer safe 503 | not returned as a success payload |
| assessment failure later | not used for authorization | persisted lesson unchanged |

The API status is diagnostic, not proof that a graph ran or that a graph output is valid.

## 7. Persistence and assessment negative controls

### 7.1 Authenticated persistence

- Session row returned: saved=true.
- Empty session representation: saved=false.
- Session insert raises: outer safe HTTP 503; no saved=true.
- Activity event insert raises after session insert succeeded: outer safe HTTP 503; session may already exist; no transaction/rollback claim.
- Lesson payload includes visual_status only for successful graph-request lesson.
- Lesson payload contains no graph geometry, samples, SVG or graph execution result.
- No _generation_attempts/provider diagnostics in persisted lesson.
- No activity-event metadata change.

### 7.2 Guest persistence

- No learning_sessions call.
- No activity_events call.
- No saved field unless existing response contract requires it; current guest path has no persistence keys.
- Lesson still carries visual_status for successful graph-request lesson.
- Guest access and rate-limit behavior remain unchanged.

### 7.3 Assessment projection

Input lesson may contain:
- title;
- steps;
- visual_status;
- extra operational fields;
- arbitrary unknown top-level fields.

Assessment prompt projection must contain exactly title and steps. It must:
- preserve all learner-facing step fields and sequence order;
- exclude visual_status and unknown top-level operational metadata;
- not mutate the stored lesson;
- retain existing 10,000-character serialized source bound;
- not change assessment quota/reuse/answer secrecy.

The test should inspect the actual prompt passed to the fake provider, not a helper-generated expected prompt.

## 8. Negative-control coverage completeness

| Control family | Minimum required cases | Canonical case mapping |
|---|---:|---|
| Authorization type/value | 12 | NRM-004/005 + additional validator-negative subcases |
| Validator behavior | 13 | NRM-001/002/003/009 + return-type negatives |
| Graph expression/axis | 10 | NRM-010 + existing graph axis boundaries |
| Request/model/environment injection | 15 | API-017 + SEC-T01–16 |
| Route copy/aliasing | 8 | API-001/002/011/015 + nested mutation test |
| Plan/orchestrator bypass | 5 | API-002/004/005/021 + forged-plan negative |
| Status placement | 10 | API-003/007/012/014/016 |
| Persistence/assessment | 12 | PERSIST-001–008 + assessment projection |
| Concurrency/cache | 6 | CONC-001–006 |

These are negative-control coverage targets, not claims that tests exist or pass. Each case needs a deterministic fixture, one primary oracle and a collection result.

## 9. Regression blast-radius checks

### 9.1 Must remain unchanged

- question routing behavior and graph_expression extraction;
- selected-subject override precedence;
- TaskPlanner capability declarations;
- ExecutionOrchestrator plan validation and status aggregation;
- EngineRegistry graph_engine registration for internal diagnostics;
- output validator direct graph-result tests;
- non-graph arithmetic and subject-engine execution;
- AIEngine correction retry, provider fallback and attempt diagnostics;
- lesson sequence/write-board parity;
- voice generation and playback;
- guest no-persistence behavior;
- authenticated lesson persistence;
- assessment quotas, reuse and answer secrecy.

### 9.2 Must change only within approved boundary

- normalizer default-deny;
- public route deep copy/sanitization;
- graph diagnostic/status placement;
- assessment title/steps projection;
- focused normalizer/API/assessment tests.

### 9.3 Must not be introduced

- graph authorization environment flag;
- graph authorization request field;
- AIEngine instance-level mutable authorization;
- graph execution fallback;
- plan surgery or retry with original route;
- new graph output/status database columns;
- frontend graph renderer/status banner;
- new provider, Redis, database or visualization dependency;
- new CI workflow;
- production deploy or merge.

## 10. Open operational nuance

The authenticated persistence path performs two independent PostgREST writes: learning_sessions first, activity_events second. If the first succeeds and the second raises, the API may return HTTP 503 after a session row was already created. G1 must preserve the current behavior and never claim transaction rollback. Idempotency/transactional persistence is a separate architecture batch.

## 11. Next research batch

**Next Batch 466 — D-01 G1 Owner-Approval Package, Fixed Safety Invariants and Unresolved Decision Register.**

- Consolidate fixed safety invariants, exact diff, test gates, risk register and no-deploy conditions.
- Separate owner decisions from non-negotiable fail-closed constraints.
- Provide a concise approve/reject scope for G1-A/B/C without asking for unrelated architecture choices.
- Reconcile all current document versions and verify the branch index/master plan.
- Documentation-only; no source, tests, fixtures, dependencies, CI or deployment changes.

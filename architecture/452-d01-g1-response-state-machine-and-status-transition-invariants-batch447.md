# D-01 G1 Response-State Machine, Error Precedence and Status Transition Invariants — Batch 447

**Document ID:** MINDLOOM-ARCH-452  
**Research batch:** 447  
**Status:** IN_RESEARCH / DRAFT — state-machine and transition-test specification; no implementation or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–451  
**Decision:** G1 implementation PENDING explicit owner approval

---

## 1. Executive result

G1 must not compress graph availability, non-graph execution, lesson generation and persistence into one status. These are independent state dimensions. If one field is reused for all of them, a successful arithmetic computation could be misreported as graph success, or a text-only lesson could be misreported as failed because a graph was unavailable.

This batch defines a product-state model with four independent dimensions:

1. **Graph request/policy:** whether the original route requested a graph and whether G1 allows it.
2. **Non-graph execution:** the existing TaskPlanner/ExecutionOrchestrator result after graph removal.
3. **Lesson generation:** whether a valid lesson was produced and whether it is text-only.
4. **Persistence:** whether a guest lesson was not persisted, an authenticated save succeeded, or the existing persistence path failed.

G1 fixes graph policy to DENY. The graph handler is not scheduled by the public lesson API. The existing overall execution status remains authoritative for non-graph capabilities; a separate graph diagnostic reports the unavailable graph request.

## 2. State dimensions

### 2.1 Graph request/policy dimension

| State | Meaning | G1 allowed? |
|---|---|---:|
| G_NOT_REQUESTED | Original successful route has no truthy graph_expression | yes |
| G_REQUESTED_DENIED | Original route has a truthy graph_expression; G1 readiness is false | yes |
| G_AUTHORIZED | A future reviewed readiness gate has explicitly authorized graph | no in G1 |
| G_EXECUTED_VERIFIED | A future graph pipeline produced independently verified output | no in G1 |

G1 has only two reachable states: G_NOT_REQUESTED and G_REQUESTED_DENIED.

### 2.2 Non-graph execution dimension

Preserve the existing orchestrator states and their semantics:

| State | Existing result/status | Interpretation |
|---|---|---|
| E_NOT_STARTED | no plan/execution attempted | route/planner boundary failed before execution |
| E_INVALID_ROUTE | invalid_route | invalid route passed to orchestrator |
| E_INVALID_PLAN | invalid_plan | plan failed route/capability binding |
| E_NO_MATCH | no_matching_capability | no executable non-graph candidate remained |
| E_EXECUTED | executed | one or more non-graph executions succeeded and none failed |
| E_PARTIAL | partially_executed | at least one non-graph execution succeeded and at least one failed |
| E_FAILED | execution_failed | non-graph executions were attempted but none succeeded |
| E_OTHER | other existing failure/catalogue status | preserve the concrete existing status; do not normalize it to graph status |

The API's compatibility conversion changes E_NO_MATCH to `handled_by_global_ai_engine`. This is a lesson-generation compatibility state, not evidence that graph executed.

### 2.3 Lesson generation dimension

| State | Meaning |
|---|---|
| L_NOT_ATTEMPTED | routing/auth/rate-limit boundary prevented lesson generation |
| L_PENDING | route passed and generation call is in progress |
| L_SUCCEEDED | valid lesson with at least three steps returned |
| L_FAILED | generation returned no valid lesson/steps |
| L_TEXT_ONLY_DEGRADED | successful lesson for a graph-requested route; graph unavailable and all graph draws denied |

L_TEXT_ONLY_DEGRADED is a successful lesson outcome, not a generation failure.

### 2.4 Persistence dimension

| State | Meaning |
|---|---|
| P_NOT_APPLICABLE | guest request or no successful lesson |
| P_NOT_ATTEMPTED | authenticated persistence not reached |
| P_SAVED | existing save path returned a learning-session representation |
| P_NO_SESSION_RETURNED | existing save request returned no session representation; preserve `saved: false` semantics |
| P_FAILED | persistence call raised/failed through existing API error path |

Do not claim that P_NO_SESSION_RETURNED means the database definitely did not commit; it means the API did not receive a session row and must not report `saved: true`.

## 3. Reachable G1 transition graph

```mermaid
stateDiagram-v2
    [*] --> AuthBoundary
    AuthBoundary --> Rejected: invalid supplied token
    AuthBoundary --> RateLimitBoundary: guest or authenticated
    RateLimitBoundary --> Rejected: rate limited
    RateLimitBoundary --> Route: admitted
    Route --> RouteFailed: router !ok
    Route --> GraphDecision: router ok
    GraphDecision --> NonGraphPlan: no graph requested
    GraphDecision --> SanitizedPlan: graph requested / DENY
    NonGraphPlan --> Execution
    SanitizedPlan --> Execution
    Execution --> LessonGeneration
    LessonGeneration --> GenerationFailed: invalid lesson
    LessonGeneration --> LessonSuccess: valid lesson
    LessonSuccess --> GuestReturn: guest
    LessonSuccess --> Persistence: authenticated
    Persistence --> Saved: session row returned
    Persistence --> SaveUnconfirmed: no row returned
    Persistence --> PersistenceError: exception
    GuestReturn --> [*]
    Saved --> [*]
    SaveUnconfirmed --> [*]
    GenerationFailed --> [*]
    RouteFailed --> [*]
    Rejected --> [*]
    PersistenceError --> [*]
```

The graph policy is applied after a successful route and after the selected-subject override. Authentication and rate limiting remain earlier than routing/AI work. Graph denial does not bypass any existing boundary.

## 4. Transition rules

### T01 — Authentication and rate limit

- Invalid supplied authorization is rejected before `_create_lesson`.
- Guest request remains public.
- Rate limiting remains before router/AI/provider work.
- No graph metadata is emitted when the request never reaches a successful route.
- G1 must not weaken the invalid-token rule or change rate-limit buckets.

### T02 — Router failure

If QuestionRouter returns `ok != true`:
- preserve the existing question_routing failure response;
- do not create an execution-route copy;
- do not plan or execute;
- do not generate a lesson;
- do not persist;
- do not emit graph_capability because the successful route boundary was not reached.

### T03 — Graph request detection

After selected-subject override and level assignment:
`graph_requested = bool(route.get("graph_expression"))`

Use the same predicate that the current TaskPlanner uses (truthiness of graph_expression). Do not use a different string parser or a model-generated lesson draw to decide whether the route requested a graph.

If false:
- preserve original route object identity;
- pass the original route to TaskPlanner and Orchestrator as today;
- do not add graph diagnostic or lesson visual_status.

If true:
- preserve original route;
- create exactly one sanitized deep copy of the JSON-compatible route; this avoids sharing nested engine_payload references with the original route;
- remove graph_expression from that copy;
- pass the same copy to planner and orchestrator;
- record G_REQUESTED_DENIED.

### T04 — Planner/orchestrator

- TaskPlanner must see no truthy graph_expression on the sanitized route.
- Orchestrator must receive the same sanitized route and the plan generated from it.
- Never edit the plan after creation to remove graph_engine while leaving the original route unchanged.
- Never retry planning or execution with the original graph route.
- Non-graph candidates retain their existing order and semantics.

### T05 — No-matching compatibility conversion

If orchestrator returns `no_matching_capability`:
- preserve the existing conversion to `handled_by_global_ai_engine`;
- preserve `executions: []`;
- attach graph diagnostic after the conversion or explicitly carry it through;
- do not change overall execution status to UNAVAILABLE;
- do not report graph as executed.

### T06 — Mixed graph + non-graph execution

For graph + arithmetic, graph + subject capability or other mixed route:
- graph is removed from execution candidates;
- non-graph capability executes as today;
- overall execution may be executed, partially_executed or execution_failed;
- graph_capability remains requested=true, executed=false, status=UNAVAILABLE;
- do not overwrite the non-graph execution status with graph status.

### T07 — Lesson generation success

If generation returns a valid lesson:
- default-deny normalizer must ensure no unauthorized graph draw remains;
- for G_REQUESTED_DENIED, attach `lesson.visual_status = DEGRADED_TEXT_ONLY` after normalization;
- preserve title, steps, draw content and sequence;
- verify every retained board step still satisfies write/board equality;
- only then enter guest return or authenticated persistence.

### T08 — Lesson generation failure

If generation fails or returns fewer than three valid steps:
- preserve the existing lesson_generation failure envelope;
- include graph_capability diagnostic when G_REQUESTED_DENIED;
- do not add `lesson.visual_status` because there is no lesson;
- do not persist;
- do not replace the failure with an empty successful lesson.

### T09 — Guest return

For guest requests:
- return the lesson and graph diagnostic;
- do not write learning_sessions;
- do not write activity_events;
- preserve guest auth behavior.

### T10 — Authenticated persistence

For authenticated successful lesson:
- persist the exact lesson object returned to the client, including visual_status;
- the persisted draw types must be text/math only;
- preserve existing session/activity write behavior;
- `saved` is true only when the existing session-row return condition is met;
- do not add a database column or migration.

### T11 — Persistence failure

If the existing persistence operation raises:
- preserve the existing API error path;
- do not claim `saved: true`;
- do not fall back to persisting a graph lesson;
- do not strip graph diagnostics from server-side error context if the existing response path returns the lesson-generation result (the current outer handler may instead return its existing safe 503 envelope).

## 5. Status invariants

### 5.1 Graph invariants

For every successful API route where graph_requested is true in G1:
- graph_capability.requested == true;
- graph_capability.executed == false;
- graph_capability.status == "UNAVAILABLE";
- graph_capability.reason == "graph_visual_pipeline_not_ready";
- graph_engine is absent from the sanitized plan;
- graph handler is not invoked by the public API;
- original route remains unchanged.

For every successful route where graph_requested is false:
- graph_capability is absent;
- lesson.visual_status is absent;
- existing non-graph route object identity is preserved.

### 5.2 Lesson invariants

- When `allow_graph_draw=False`, returned lesson steps contain no draw.type == "graph".
- If lesson.visual_status == DEGRADED_TEXT_ONLY, no step may contain graph draw or graph geometry.
- A graph request that successfully generates a lesson has visual_status DEGRADED_TEXT_ONLY.
- A failed lesson has no lesson object and no visual_status.
- Math/equation/formula and text draws retain their current normalization behavior.
- The board sequence remains consistent with draw.content.

### 5.3 Execution invariants

- Overall engine_execution.status describes non-graph execution/compatibility handling only.
- Graph diagnostic never changes executed/partially_executed/execution_failed status.
- `handled_by_global_ai_engine` is not graph success.
- A successful arithmetic/subject result does not imply graph success.
- A direct graph handler unit test does not imply API graph readiness.

### 5.4 Persistence invariants

- Guest means no persistence calls.
- Lesson generation failure means no persistence calls.
- Authenticated successful lesson persists the same lesson object that is returned.
- Existing `saved` semantics remain unchanged.
- No schema change or data migration is required.
- No graph geometry is written to lesson_content in G1.

## 6. Error precedence

When more than one condition occurs, use this precedence for the response visible to the caller:

1. **Authentication failure** — reject invalid supplied credentials before lesson work.
2. **Rate-limit failure** — reject before router/AI work.
3. **Routing failure** — preserve question_routing failure.
4. **Planning/execution failure** — retain concrete existing execution status while lesson generation follows existing API behavior.
5. **Lesson-generation failure** — return lesson_generation failure; do not manufacture success.
6. **Persistence failure** — preserve the existing safe API persistence error behavior.
7. **Graph diagnostic** — additive metadata; it never masks any failure above or changes the overall response stage.

Graph denial is a policy state, not an error precedence level. It should not cause the whole lesson request to fail.

## 7. Contradictory-state table

| Contradiction | Why invalid | Required handling |
|---|---|---|
| graph requested + graph executed true | violates G1 deny policy | fail contract test |
| graph requested + graph_engine in sanitized plan | graph leak | fail contract test; never execute |
| graph requested + no graph diagnostic | request state lost | fail contract test |
| graph diagnostic + original route mutated | loses route evidence | fail contract test |
| graph diagnostic + overall status UNAVAILABLE | conflates capability and execution dimensions | fail contract test |
| arithmetic succeeded + graph executed true | cross-capability status contamination | fail contract test |
| DEGRADED_TEXT_ONLY + graph draw | contradictory lesson output | fail contract test |
| generation failed + lesson.visual_status present | status without a lesson | fail contract test |
| non-graph request + graph diagnostic | false graph request | fail contract test |
| non-graph request + route object copy unexpectedly required | unnecessary behavioral change | fail identity regression |
| guest request + persistence call | guest privacy boundary violation | fail integration test |
| persistence returned no session + saved true | unsupported success claim | fail contract test |
| no_matching converted + graph diagnostic dropped | compatibility path loses state | fail contract test |

## 8. Table-driven transition test design

Use a finite transition table. Each row uses a minimal route and deterministic provider/persistence boundary. Do not fabricate engine success results; for mixed-capability tests, use the existing real safe_arithmetic executor or a deterministic registry fixture with explicitly asserted behavior.

| ID | Original route | Non-graph outcome | Lesson outcome | Persistence | Expected graph state |
|---|---|---|---|---|---|
| SM-01 | no graph | no_matching | success | guest | no graph diagnostic |
| SM-02 | graph only | no_matching → handled_by_global_ai_engine | success | guest | requested/denied/unavailable |
| SM-03 | graph + expression | arithmetic executed | success | guest | requested/denied; arithmetic preserved |
| SM-04 | graph + expression | arithmetic failed | success | guest | requested/denied; execution_failed preserved |
| SM-05 | graph + subject capability | subject execution success | success | authenticated save | requested/denied; subject result preserved |
| SM-06 | graph + mixed capabilities | partial execution | success | guest | requested/denied; partial status preserved |
| SM-07 | graph | invalid plan | success | guest | requested/denied; invalid_plan preserved |
| SM-08 | graph | no_matching | generation failure | none | graph diagnostic; no visual_status |
| SM-09 | graph | no_matching | success | authenticated save | visual_status persisted |
| SM-10 | graph | no_matching | success | persistence no row returned | saved remains false |
| SM-11 | graph | no_matching | success | persistence raises | existing safe API error; no false saved claim |
| SM-12 | no graph | arithmetic executed | success | guest | original route identity; no graph fields |
| SM-13 | selected subject + graph | non-graph domain_query | success | guest | selected subject/payload preserved; graph denied |
| SM-14 | graph + math draw from model | non-graph outcome | success | guest | graph draw downgraded; math draw retained |
| SM-15 | no graph + model emits graph draw | non-graph outcome | success | guest | no graph draw survives default-deny; no route-request diagnostic unless contract adds explicit model-attempt telemetry |

SM-15 deliberately separates router graph intent from a model-generated unauthorized visual. The latter must be downgraded by the normalizer even when the route did not request a graph. G1 should not falsely claim that the router requested a graph.

## 9. Model-generated graph draw on a non-graph route

Default-deny normalizer applies to every API lesson generation, not only routes with graph_expression. Therefore a model that spontaneously emits a graph draw on a non-graph route must still be downgraded.

However, G1's `graph_capability.requested` records router route intent, not model output. If a non-graph route's model emits a graph draw:
- normalize it to text;
- do not add graph_capability.requested=true;
- do not claim the learner requested a graph;
- keep lesson.visual_status absent unless a separately approved telemetry contract is introduced.

This avoids conflating the router's request state with model output behavior.

## 10. Acceptance checklist

- [ ] Graph request, non-graph execution, lesson generation and persistence are separate state dimensions.
- [ ] Only G_NOT_REQUESTED and G_REQUESTED_DENIED are reachable in G1.
- [ ] Original route identity is preserved for non-graph requests.
- [ ] Graph requests use one sanitized copy for planner and orchestrator.
- [ ] No-matching compatibility conversion preserves graph diagnostic.
- [ ] Mixed non-graph execution status is never overwritten by graph status.
- [ ] Generation failure has no lesson.visual_status and no persistence.
- [ ] Guest success never persists.
- [ ] Authenticated success persists the same text-only lesson object returned.
- [ ] Persistence no-row result does not claim saved.
- [ ] All contradictory states are rejected by contract tests.
- [ ] SM-01–SM-15 transition rows are implemented as deterministic tests after approval.
- [ ] No source, test, dependency, CI, frontend, migration or deployment changes made by this research batch.

## 11. Approval boundary and next batch

This state-machine design does not authorize implementation. G1 still requires explicit approval of the source/test boundary, status fields and default-deny behavior.

**Next Batch 448 — D-01 G1 State-Machine Invariant Coverage, Test Oracle and Failure-Injection Matrix.**

- Map every transition and invariant to at least one positive/negative test.
- Define independent expected-state oracles and prevent tests from repeating production logic.
- Design failure injection for router, planner, orchestrator, AI normalizer and persistence boundaries.
- Ensure no synthetic successful graph-engine data is used.
- Documentation-only; no source, tests, frontend, migration, CI or deployment changes.

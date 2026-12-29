# D-01 G1 Implementation Readiness Gate, Exact Diff Checklist and Owner Approval Record — Batch 451

**Document ID:** MINDLOOM-ARCH-456  
**Research batch:** 451  
**Status:** IN_RESEARCH / DRAFT — implementation readiness decision; no implementation authorized  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–455  
**Decision:** G1 is READY FOR OWNER REVIEW, NOT AUTHORIZED FOR IMPLEMENTATION

---

## 1. Executive decision

Batches 443–450 now define:
- exact fail-closed source behavior;
- the route-copy contract;
- API response and persistence status fields;
- test dependencies and isolation;
- the in-repository consumer inventory;
- state transitions and error precedence;
- independent test oracles and fault injection;
- security/non-bypass constraints;
- the complete current FastAPI route and graph call-site inventory.

The public API scope is closed for the pinned source baseline: `POST /api/lesson` is the only FastAPI route that reaches TaskPlanner/ExecutionOrchestrator and the EngineRegistry graph handler.

**Readiness result:** the research design is coherent enough for an owner review, but G1 is not implementation-ready until the owner explicitly approves the response metadata names/values, the assessment-prompt projection and the exact source/test diff. The word "allow" for continued research is not implementation approval.

No source code, tests, fixtures, dependencies, CI, frontend, migrations, PR, merge or deployment changed.

## 2. Exact source and test diff boundary

### 2.1 Production source

| File | Allowed G1 change | Explicitly forbidden |
|---|---|---|
| `src/ai_engine.py` | default-deny graph normalization; callable validator requirement; exception-safe downgrade; keyword-only default-false per-call parameter | provider/model policy rewrite; prompt redesign; new graph computation; dependency installation |
| `api/index.py` | conditional graph route copy; same copy for planner/orchestrator; graph diagnostic; lesson visual status; assessment content-only prompt projection | route/schema rewrite; auth/rate-limit changes; Supabase schema change; new endpoint; environment enable flag |

### 2.2 Test files

| File | Allowed G1 test change |
|---|---|
| `tests/test_lesson_graph_normalization_safety.py` | refactor four current graph-retention tests; add G1-01–10 while retaining axis-bound assertions on an explicit internal authorized branch |
| `tests/test_api_graph_fail_closed.py` | new focused API tests for G1-11–20, real planner/orchestrator route consistency, graph-handler non-invocation, mixed capability and persistence |
| `tests/test_assessment_generation_limits.py` | assert assessment prompt uses title/steps projection and excludes visual_status/operational metadata |
| `tests/test_engine_lesson_context.py` | add/adjust only if needed to assert non-graph route object identity remains unchanged and graph route uses a separate sanitized copy |

No other file is approved by this readiness document. If implementation discovers a necessary additional file, stop and obtain separate scope approval rather than expanding the diff silently.

## 3. Exact code behavior checklist

### 3.1 AIEngine normalizer

- [ ] Add keyword-only `allow_graph_draw: bool = False` to `AIEngine._normalize`.
- [ ] Add a keyword-only `allow_graph_draw: bool = False` to `AIEngine.generate_lesson`, after existing positional-compatible parameters.
- [ ] Keep all existing positional parameter order unchanged.
- [ ] Pass the per-call flag into `_normalize`.
- [ ] Graph valid only when authorization is true, validator is callable, expression is a string and validator returns an accepted non-empty value.
- [ ] Missing validator denies.
- [ ] Validator returning None/empty/invalid denies.
- [ ] Validator exception denies and does not escape.
- [ ] Graph denial converts draw to text without changing sequence/write parity.
- [ ] Math/equation/formula/text behavior remains unchanged.
- [ ] No instance property, class variable or environment flag controls graph authorization.

The authorization parameter is an internal programming contract, not a cryptographic security capability. G1 public API must pass false explicitly. Future readiness authorization is separate work.

### 3.2 API route copy and execution

- [ ] Apply selected-subject override first.
- [ ] Derive graph_requested from the original successful route's graph_expression truthiness.
- [ ] If false, pass the exact original route object to planner/orchestrator, preserving current object identity.
- [ ] If true, preserve original route and create one shallow sanitized copy with graph_expression removed.
- [ ] Pass the same sanitized copy object to TaskPlanner and ExecutionOrchestrator.
- [ ] Do not edit the plan after creation.
- [ ] Do not retry with original route.
- [ ] Preserve all non-graph route fields and selected-subject domain_query payload.
- [ ] Graph handler spy remains uncalled on the public API path.

### 3.3 Graph diagnostics and lesson status

Recommended exact values:

```text
engine_execution.graph_capability.requested = true
engine_execution.graph_capability.executed = false
engine_execution.graph_capability.status = "UNAVAILABLE"
engine_execution.graph_capability.reason = "graph_visual_pipeline_not_ready"

lesson.visual_status = "DEGRADED_TEXT_ONLY"
```

- [ ] Attach graph_capability after the no_matching_capability compatibility conversion or preserve it through conversion.
- [ ] Do not overwrite overall execution status.
- [ ] Attach lesson.visual_status only after a successful normalized lesson.
- [ ] Do not add lesson.visual_status to failed-generation responses.
- [ ] Do not trust model-provided visual_status or graph_capability.
- [ ] Do not add a top-level status field or UI banner in G1.

### 3.4 Persistence and assessment

- [ ] Persist the same lesson object returned to the client.
- [ ] Preserve the existing lesson_content JSONB schema and 262,144-byte constraint.
- [ ] No new migration/column/RLS/grant/activity-event metadata.
- [ ] Guest path performs no learning_sessions/activity_events write.
- [ ] Assessment generation projects only learner content fields (title and steps) into its prompt.
- [ ] visual_status and graph/execution metadata are excluded from assessment prompt content.
- [ ] Existing assessment quota, reuse and answer-secrecy behavior remains unchanged.

## 4. Ordered implementation sub-batches

G1 should not be delivered as one large rewrite. The approved diff should be split into the following implementation sub-batches, each with its own tests and review.

### G1-A — Normalizer default-deny

Files:
- src/ai_engine.py
- tests/test_lesson_graph_normalization_safety.py

Exit:
- G1-01–10 pass;
- existing math/text sequence tests pass;
- no provider/network call;
- missing/raising validator cannot accept graph.

### G1-B — API route execution gate

Files:
- api/index.py
- tests/test_api_graph_fail_closed.py
- narrowly relevant assertion in tests/test_engine_lesson_context.py

Exit:
- G1-11–19 pass;
- real planner/orchestrator pair receives same sanitized route;
- non-graph route identity unchanged;
- graph handler never invoked by public API;
- non-graph capabilities preserved;
- failure/compatibility statuses remain consistent.

### G1-C — Persistence and assessment metadata isolation

Files:
- api/index.py
- tests/test_api_graph_fail_closed.py
- tests/test_assessment_generation_limits.py

Exit:
- G1-20 and assessment projection test pass;
- guest no-write behavior preserved;
- authenticated persistence contains text-only lesson and visual_status;
- assessment prompt contains title/steps only;
- no migration required.

The same api/index.py file may be edited in G1-B and G1-C, but each commit must remain small and independently reviewable.

## 5. Pre-implementation baseline test list

Run these against the exact source baseline before editing. Record command, interpreter, collected count, exit code and commit:

1. tests/test_lesson_graph_normalization_safety.py
2. tests/test_teaching_sequence_contract.py
3. tests/test_engine_lesson_context.py
4. tests/test_task_planner.py
5. tests/test_execution_plan_binding.py
6. tests/test_engine_registry.py
7. tests/test_student_access_boundaries.py
8. tests/test_lesson_voice_failure_isolation.py
9. tests/test_assessment_generation_limits.py
10. tests/test_vercel_api.py
11. tests/test_vercel_entrypoint.py

Also verify:
- exact active CI collection command;
- that the new API test module is collected;
- no live provider/Supabase/network access in focused tests;
- optional graph dependency tier does not change fail-closed tests.

This batch has not run these tests; the list is a baseline protocol, not a test result.

## 6. Post-implementation acceptance evidence

A G1 implementation can be marked complete only when the evidence package contains:

- exact diff and changed-file list;
- pre/post source commit SHAs;
- Python version and dependency environment;
- focused test command outputs and counts;
- full Python CI result;
- proof all G1-01–20 and BC/FI/SEC critical tests were collected;
- route/plan identity assertions;
- graph-handler spy assertion;
- AI normalizer default-deny result with validator missing and raising;
- assessment prompt projection assertion;
- authenticated/guest persistence assertions;
- no database migration/dependency/frontend changes;
- no unapproved file changes.

A passing unit suite alone is not sufficient. A successful direct graph handler test is not proof of public API graph readiness.

## 7. Unresolved owner decisions

The following decisions require explicit owner approval:

| Decision | Recommended default | Why approval is needed |
|---|---|---|
| G1 scope | Public POST /api/lesson only; internal registry remains | Avoids silently claiming global disablement |
| `graph_capability` fields | requested/executed/status/reason | Stable API diagnostic contract |
| `lesson.visual_status` | DEGRADED_TEXT_ONLY on successful graph-request lesson | Persisted learner-visible state |
| Assessment prompt projection | title + steps only | Keeps operational metadata out of generated quiz facts |
| Frontend notice | none in G1 | Frontend excluded; text lesson remains usable |
| Internal explicit allow branch | allowed only for isolated unit tests; API always false | Preserves axis normalization test without enabling API |
| Route-copy behavior | copy only when graph requested | Preserves non-graph route object identity |
| Direct graph handler | remains registered | G1 is an API gate, not internal engine deletion |

No decision is considered approved merely because this document recommends it.

## 8. Stop conditions during implementation

Stop the implementation batch and request new approval if:
- the diff needs a frontend change;
- the diff needs a dependency or optional library change;
- a Supabase migration/schema change appears necessary;
- a second public graph execution route is discovered;
- an internal production caller needs graph authorization true;
- TaskPlanner/ExecutionOrchestrator semantics must be changed;
- existing non-graph behavior cannot be preserved;
- a test requires live provider credentials or real database writes;
- the API response contract needs a top-level breaking change;
- source/test changes extend beyond the approved file list.

## 9. Approval record

**Current status:** PENDING OWNER APPROVAL.

- Research/documentation permission: granted for continued read-only research and architecture documentation.
- Source implementation permission: not granted by this research instruction.
- Test implementation permission: not granted by this research instruction.
- Dependency/CI/frontend/database/deployment permission: not granted.
- PR creation/merge/deployment: not authorized.

This section is a status record only. It does not request or imply an approval.

## 10. Next research batch

**Next Batch 452 — D-01 G1 Remaining Risk Register, Rollback Contract and Operational Monitoring Requirements.**

- Consolidate residual technical risks and classify by severity/likelihood/evidence.
- Define rollback behavior for a future G1 deployment without touching unrelated AI/math/text paths.
- Specify safe logs/metrics and privacy boundaries for graph-denied requests.
- Define post-deployment verification without enabling graph or changing production configuration.
- Documentation-only; no source, tests, frontend, migration, CI, PR, merge or deployment changes.

# D-01 G1 Owner-Approval Package, Fixed Safety Invariants and Unresolved Decision Register — Batch 466

**Document ID:** MINDLOOM-ARCH-471  
**Research batch:** 466  
**Status:** PENDING OWNER APPROVAL — consolidated decision package; no implementation authorized  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–470  
**Decision:** Documentation/research permission does not authorize source edits, test edits, dependency changes, CI changes, merge or deployment

---

## 1. Executive decision summary

The G1 research package is sufficiently specified for an owner decision on a narrow fail-closed public API change. The source audit, test traceability, fixture, patch topology, adversarial review and exact function-level design are complete at the documentation level.

**Recommended decision:** approve G1-A, G1-B and G1-C as three separately reviewed implementation batches, with the fixed safety invariants below.

Approval must not imply:
- graph visualization is production-ready;
- internal graph_engine is removed;
- frontend graph rendering is delivered;
- all 25 subject engines are being changed;
- database schema or migration work is included;
- production deployment is authorized.

No implementation has started. The current branch contains documentation changes only.

## 2. Fixed safety invariants

These are non-negotiable if G1 is implemented.

### FSI-01 — Public graph execution denied
The public POST /api/lesson path never schedules graph_engine during G1.

### FSI-02 — Normalizer default-deny
AIEngine._normalize defaults allow_graph_draw to false. Public AIEngine.generate_lesson never exposes or passes an authorization parameter.

### FSI-03 — Validator required for internal positive branch
Even when an internal test explicitly sets allow_graph_draw=True, graph is retained only if _clean_expr is callable, completes without exception and returns a non-empty string.

### FSI-04 — Optional dependency failure denies
Missing graph_spec/NumPy/SymPy cannot authorize or preserve a graph draw.

### FSI-05 — Model output is not authorization
Model-supplied visual_status, graph_capability, engine_execution or graph-ready metadata is discarded by normalizer/API reconstruction.

### FSI-06 — Request/environment is not authorization
No allow_graph_draw, graph_ready or graph policy request field. No environment variable can enable graph.

### FSI-07 — Route decision derived once
graph_requested is derived from the post-selected-subject, post-level original route using the same truthiness predicate as TaskPlanner.

### FSI-08 — Graph route is isolated
For graph requests only, execution_route is a deep copy of the JSON-compatible original route with only graph_expression removed. Non-graph route identity remains unchanged.

### FSI-09 — Same route to planner and orchestrator
The exact same execution_route object is passed to TaskPlanner and ExecutionOrchestrator. No plan surgery or retry with the original route.

### FSI-10 — Nested payload isolation
Nested engine_payload values cannot alias the original route on graph-request execution. This is required because GlobalCore/subject handlers receive payload objects by reference.

### FSI-11 — Non-graph capability preserved
Safe arithmetic and supported subject capabilities continue to be planned/executed according to the existing real planner/orchestrator behavior.

### FSI-12 — Diagnostic is bounded and separate
For graph requests, engine_execution.graph_capability is exactly:
- requested=true;
- executed=false;
- status=UNAVAILABLE;
- reason=graph_visual_pipeline_not_ready.

It contains no raw expression, user data, stack trace, dependency details or provider output.

### FSI-13 — Execution status is not overwritten
Graph UNAVAILABLE never replaces executed, partially_executed, execution_failed, invalid_plan or handled_by_global_ai_engine.

### FSI-14 — Lesson status is success-only
lesson.visual_status=DEGRADED_TEXT_ONLY is attached only after a valid normalized lesson succeeds. Failed generation has no lesson status.

### FSI-15 — Same persisted/returned lesson
Authenticated persistence receives the exact lesson object returned to the client, including visual_status. No graph geometry or provider diagnostics are persisted.

### FSI-16 — Guest no-write
Guest requests do not write learning_sessions or activity_events.

### FSI-17 — No false saved claim
saved=true requires a returned session representation. A PostgREST exception must not produce saved=true. G1 does not claim a transaction across the session and activity-event writes.

### FSI-18 — Assessment metadata isolation
Assessment prompt source is projected to title and steps only. visual_status and operational metadata are excluded; lesson steps and sequence content are preserved.

### FSI-19 — Existing top-level API contract preserved
No new top-level response key, database column, migration, RLS/grant, activity-event metadata or frontend banner.

### FSI-20 — No unsafe rollback
Any future rollback must preserve FSI-01 through FSI-04. Reverting to the pre-G1 fail-open normalizer is not an acceptable rollback.

## 3. Exact approved implementation surface proposed

### Production source

| File | Purpose |
|---|---|
| src/ai_engine.py | normalizer default-deny and validator failure handling |
| api/index.py | deep route copy, graph diagnostic/status and assessment projection |

### Tests

| File | Purpose |
|---|---|
| tests/test_lesson_graph_normalization_safety.py | G1-A normalizer tests |
| tests/test_api_graph_fail_closed.py | new G1-B/C public API, route, retry, persistence and concurrency tests |
| tests/test_assessment_generation_limits.py | assessment title/steps projection test |

### Regression-only files (must remain unchanged)

- tests/test_teaching_sequence_contract.py
- tests/test_engine_lesson_context.py
- tests/test_student_access_boundaries.py
- tests/test_lesson_voice_failure_isolation.py
- tests/test_task_planner.py
- tests/test_execution_plan_binding.py
- tests/test_engine_registry.py
- tests/test_output_validator.py
- tests/test_lesson_generation_diagnostics.py
- tests/test_lesson_generation_failure.py
- tests/test_ai_engine_generation_retry.py (unchanged legacy module-level functions; not collected by unittest)
- tests/test_model_output_budgets.py (unchanged legacy module-level functions; not collected by unittest)
- tests/test_vercel_api.py
- tests/test_vercel_entrypoint.py
- tests/test_question_router.py
- app/tests/e2e/lesson-playback.spec.ts

Any additional changed file requires a separate owner decision.

The two module-level legacy test files above are listed for regression inventory only. Their functions are not collected by the current unittest-only workflow and must not be counted as CI evidence. The generation-retry file uses the normalizer only with text draws; neither file requires a G1-A edit.

## 4. Staged implementation batches and exit gates

### G1-A — Normalizer default-deny

Production:
- src/ai_engine.py

Tests:
- tests/test_lesson_graph_normalization_safety.py

Exit:
- G1-01–10 pass;
- validator missing/None/False/empty/non-string/raising all deny;
- default false and explicit false deny;
- only explicit internal true + valid validator retains graph;
- math/text/sequence behavior unchanged;
- isolated optional-import test passes;
- no provider/network/database call.

### G1-B — Public API route execution gate

Production:
- api/index.py

Tests:
- new tests/test_api_graph_fail_closed.py

Exit:
- G1-11–19 pass;
- graph route uses deep execution copy;
- non-graph route identity preserved;
- nested engine_payload is isolated;
- planner/orchestrator receive same execution route;
- graph_engine spy has zero calls;
- real safe_arithmetic remains executable;
- graph diagnostic preserved through no_matching conversion;
- execution status not overwritten;
- model/request/environment spoofing cannot authorize graph.

### G1-C — Persistence and assessment metadata isolation

Production:
- api/index.py

Tests:
- tests/test_api_graph_fail_closed.py
- tests/test_assessment_generation_limits.py

Exit:
- G1-20 passes;
- guest no-write preserved;
- authenticated persistence captures exact returned lesson;
- visual_status persisted only for successful graph-request lesson;
- saved=false when no session row;
- persistence exception does not claim saved=true;
- assessment prompt includes title/steps and excludes operational metadata;
- existing assessment reuse/quota/answer-secrecy tests pass.

A batch may not proceed to the next stage until its own tests and diff review are complete.

## 5. Deterministic test and evidence requirements

The implementation must use:
- real AIEngine.generate_lesson, _parse_json, _normalize and fit_completion_budget;
- fake provider completion transport only;
- deterministic QuestionRouter stub for API integration;
- real TaskPlanner and real ExecutionOrchestrator for route/plan tests;
- real _validate_plan;
- real safe_arithmetic in mixed tests;
- graph registry spy attached to the actual orchestrator registry;
- captured _sb_request boundary, never live Supabase;
- run_in_threadpool observation wrapper that delegates to the original function;
- request-keyed, thread-safe fake responses for concurrency.

The new API test file must use unittest.TestCase/IsolatedAsyncioTestCase methods collected by:
python -m unittest discover -s tests -v

The ten module-level functions in tests/test_ai_engine_generation_retry.py and tests/test_model_output_budgets.py are not CI evidence under the unittest-only workflow.

Every future execution receipt must record source SHA, test IDs, exact command, Python/dependency versions, dependency tier, collection/pass/fail/skip/error counts, network/provider/database access flags and log digest.

No test design or static audit may be labelled PASS.

## 6. Fixed diagnostic/status values

For a graph-request route:

engine_execution.graph_capability:
- requested: true
- executed: false
- status: UNAVAILABLE
- reason: graph_visual_pipeline_not_ready

For successful normalized lesson only:

lesson.visual_status:
- DEGRADED_TEXT_ONLY

For non-graph routes:
- no graph_capability;
- no visual_status.

For failed lesson generation:
- graph_capability retained if graph was requested;
- no lesson object;
- no visual_status;
- no persistence.

These values are not model output, authorization, graph correctness proof or user-visible UI.

## 7. Unresolved owner decisions

The following are product/engineering choices, not blockers to the fixed fail-closed safety contract. They must remain out of implementation unless explicitly approved.

| ID | Decision | Recommended default |
|---|---|---|
| OD-01 | Reconcile base prompt exactly one sequence unit vs correction prompt 1–3 vs normalizer 1–4 | Defer; G1 canonical fixture uses exactly one |
| OD-02 | Retain internal positive allow_graph_draw branch for isolated tests | Yes, internal-only; no public caller |
| OD-03 | Add a frontend visual_status banner | No; separate future UI task |
| OD-04 | Implement graph renderer/visualization | No; separate architecture and correctness programme |
| OD-05 | Remove graph_engine from internal registry | No; G1 only denies public lesson API |
| OD-06 | Add transaction/idempotency for two PostgREST writes | No; separate persistence reliability task |
| OD-07 | Add provider timeout/cooperative cancellation | No; separate runtime reliability task |
| OD-08 | Pin Starlette/AnyIO/HTTPX versions | No; report actual versions in test receipts first |
| OD-09 | Add new logs/metrics backend | No; use existing host logs only if already available |
| OD-10 | Deploy G1 to production | No; requires separate explicit deployment approval after tests and review |

## 8. Risk acceptance and no-go conditions

G1 must not be implemented or released if:
- public API can still call graph_engine;
- missing validator can accept graph;
- model/request/environment can set authorization;
- route sanitization mutates original route or nested payload;
- planner and orchestrator receive different sanitized route objects;
- graph diagnostic overwrites execution status;
- failed lesson receives visual_status;
- guest persistence occurs;
- saved=true appears without a session row;
- assessment prompt includes visual_status or operational metadata;
- new test module is not collected;
- deterministic tests make live provider/Supabase/network calls;
- test oracle is derived from the code path under test;
- diff expands beyond approved files without owner approval.

## 9. Approval scope

This package is a request to approve only:
- G1-A normalizer default-deny;
- G1-B public API graph route sanitization and diagnostics;
- G1-C persistence/assessment metadata isolation;
- the exact five-file change boundary above;
- tests and reviews between stages.

It is not a request to approve merge, deployment, frontend changes, database migration, graph renderer, internal graph-engine removal or unrelated architecture work.

**Current state: PENDING OWNER APPROVAL.** The user has authorized continued research/documentation, not code implementation.

## 10. Branch alignment and implementation safety

The documentation branch is not a clean implementation branch based on the current main snapshot.

Verified refs:
- current main: 9fc8cbb210a758fcd88481487e007f64ad81f6ac;
- current docs/mindloom-architecture-plan: c9696cd9fc5107d7c5d75e87e6c8a206b5a88b05.

A recursive Git-tree comparison found 32 non-architecture blob paths differ between the documentation branch and current main. This includes:
- api/index.py: main blob 418c4da1f63e35c30fdbff17db2b27f409cc2ca1; docs-branch blob 808cb69f474dcd10e5d2ab587dcc5e01ec721833;
- src/ai_engine.py: main blob 70a6e7adb727831abadb1bfc74843815a259e15f; docs-branch blob 3a77db24a5e464266b0c238ceb90d012ef24f27c;
- frontend, workflow, test, dependency-audit, documentation and migration paths also differ.

The research documents in this series were written against current main 9fc8cbb and the GitHub file reads used that pinned main baseline. The documentation commits made in this work targeted architecture/ files only; the other differences are inherited branch divergence and must not be attributed to the current documentation edits.

Required release control:
- do not implement G1 directly on docs/mindloom-architecture-plan;
- do not merge or rebase this branch without explicit approval;
- after G1 approval, create a fresh implementation branch from the then-current main;
- re-fetch src/ai_engine.py, api/index.py and all approved test files from that branch;
- compare source blob SHAs with the pinned evidence and re-run the source audit if main has advanced;
- keep documentation history separate from implementation commits.

This branch alignment issue is a no-go for code implementation on the current documentation branch, not a reason to discard the research.

## 11. Next research batch

**Next Batch 467 — D-01 G1 Approval-Package Consistency Audit, Source/Document Version Lock and Final Evidence Index.**

- Cross-check every referenced batch/document version and exact file path.
- Verify master plan, README, owner-approval package and implementation scope agree.
- Reconcile all 20 G1 requirements, 20 invariants, 20 failure injections, 18 security invariants, 20 security-negative cases and 20 backward-compatibility cases.
- Identify any requirement with no source line, test case, oracle or explicit out-of-scope reason.
- Documentation-only; no source, tests, fixtures, dependencies, CI or deployment changes.

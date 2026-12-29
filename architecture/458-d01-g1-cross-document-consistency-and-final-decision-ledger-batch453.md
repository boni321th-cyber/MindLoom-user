# D-01 G1 Cross-Document Consistency Audit and Final Decision Ledger — Batch 453

**Document ID:** MINDLOOM-ARCH-458  
**Research batch:** 453  
**Status:** IN_RESEARCH / DRAFT — cross-document consistency audit; no implementation or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–457  
**Decision:** G1 DESIGN COHERENT / READY FOR OWNER REVIEW; IMPLEMENTATION NOT AUTHORIZED

---

## 1. Executive result

Batches 443–452 have been cross-checked for conflicting source scope, status fields, route-copy semantics, test coverage, public-route reachability, persistence behavior and rollback assumptions.

**Final research decision:** G1's public lesson API design is internally coherent and can be presented for owner review. It is not yet approved for implementation.

The cross-document audit closes the following:
- route sanitization and model-output normalization are separate mandatory gates;
- the graph execution route is confined to `POST /api/lesson` in the pinned API source;
- only graph-requested routes receive a sanitized copy; non-graph requests preserve existing object identity;
- planner and orchestrator receive the same sanitized copy;
- graph diagnostics do not overwrite non-graph execution status;
- successful graph-request lessons carry a text-only visual status;
- the persisted status is excluded from assessment-model input through a content-only projection;
- the direct internal graph handler remains registered and is explicitly outside G1's public-API guarantee;
- rollback never returns to pre-G1 fail-open behavior.

The final exact production source boundary remains two files. The test boundary is three files plus one new focused API test module. Existing route-identity tests remain unchanged and act as regression evidence.

## 2. Canonical G1 decision ledger

| Decision ID | Canonical decision | Source of truth | Status |
|---|---|---|---|
| D1 | G1 protects the public POST /api/lesson path only | Batch 450 / Document 455 | CLOSED for pinned source |
| D2 | graph_requested is based on original successful route.graph_expression truthiness | Batch 447 / Document 452 | CLOSED |
| D3 | graph_allowed is always false in G1 | Batch 443 / Document 448; Batch 449 / Document 454 | CLOSED |
| D4 | AIEngine normalizer defaults to graph denial and requires callable validator | Batch 443 / Document 448; Batch 451 / Document 456 | CLOSED |
| D5 | API passes allow_graph_draw=false explicitly; no request/env override | Batch 449 / Document 454; Batch 451 / Document 456 | CLOSED |
| D6 | Only graph-requested routes receive one sanitized shallow copy | Batch 445 / Document 450 | CLOSED |
| D7 | Non-graph route object identity remains unchanged | Batch 445 / Document 450; Batch 446 / Document 451 | CLOSED |
| D8 | Same sanitized object is passed to planner and orchestrator | Batch 443 / Document 448; Batch 445 / Document 450 | CLOSED |
| D9 | TaskPlanner/ExecutionOrchestrator semantics are not weakened | Batch 443 / Document 448; Batch 446 / Document 451 | CLOSED |
| D10 | Graph diagnostic is engine_execution.graph_capability | Batch 445 / Document 450 | PENDING OWNER APPROVAL |
| D11 | Successful graph-request lesson has lesson.visual_status=DEGRADED_TEXT_ONLY | Batch 445 / Document 450 | PENDING OWNER APPROVAL |
| D12 | Status metadata is attached by API after model normalization | Batch 445 / Document 450; Batch 449 / Document 454 | CLOSED |
| D13 | Failed generation has no lesson.visual_status but retains graph diagnostic | Batch 447 / Document 452 | CLOSED |
| D14 | Existing lesson_content JSONB stores visual_status; no migration | Batch 445 / Document 450 | PENDING OWNER APPROVAL |
| D15 | Assessment prompt uses title/steps projection and excludes operational metadata | Batch 450 / Document 455 | PENDING OWNER APPROVAL |
| D16 | Frontend unchanged; no visible status banner in G1 | Batch 445 / Document 450; Batch 446 / Document 451 | CLOSED |
| D17 | Direct EngineRegistry graph handler remains registered; not globally disabled | Batch 449 / Document 454; Batch 450 / Document 455 | CLOSED |
| D18 | No NumPy/SymPy dependency added to root requirements | Batch 444 / Document 449 | CLOSED |
| D19 | No Supabase migration, schema, RLS or grant change | Batch 445 / Document 450 | CLOSED |
| D20 | Never rollback to pre-G1 fail-open code | Batch 452 / Document 457 | CLOSED |
| D21 | Implementation requires explicit owner approval | Batch 451 / Document 456 | CLOSED |

## 3. Exact final source/test boundary

### 3.1 Production source files

| File | Purpose |
|---|---|
| `src/ai_engine.py` | default-deny normalization and per-call authorization parameter |
| `api/index.py` | route-copy gate, graph diagnostic, lesson visual status, persistence and assessment content projection |

No change is approved to:
- TaskPlanner;
- ExecutionOrchestrator;
- EngineRegistry;
- GlobalCore;
- QuestionRouter;
- graph_spec or graph_lesson;
- frontend;
- requirements files;
- Supabase migrations/schema/RLS;
- CI workflows;
- Render/Vercel configuration.

### 3.2 Test files

| File | Purpose |
|---|---|
| `tests/test_lesson_graph_normalization_safety.py` | normalizer default-deny and retained axis-bound branch coverage |
| `tests/test_api_graph_fail_closed.py` | new API route, planner/orchestrator, status and persistence integration tests |
| `tests/test_assessment_generation_limits.py` | assessment prompt excludes persisted operational status metadata |

Existing `tests/test_engine_lesson_context.py` remains unchanged and must pass as the non-graph route object-identity regression. Graph-request route-copy assertions belong in the new focused API test module.

No other file is approved. If implementation discovers another required file, stop and request separate approval.

## 4. Canonical status contract

### Graph request diagnostic

```text
engine_execution.graph_capability.requested = true
engine_execution.graph_capability.executed = false
engine_execution.graph_capability.status = "UNAVAILABLE"
engine_execution.graph_capability.reason = "graph_visual_pipeline_not_ready"
```

### Successful text-only lesson

```text
lesson.visual_status = "DEGRADED_TEXT_ONLY"
```

Rules:
- diagnostic appears only when original route requested graph;
- lesson.visual_status appears only after successful lesson generation;
- no graph draw or graph geometry survives;
- overall non-graph execution status is preserved;
- no status is trusted as authorization;
- assessment prompt receives only title and steps.

## 5. Cross-document consistency findings

### 5.1 Route-copy conflict — resolved

Initial route-copy wording could have implied a copy for every request. That would conflict with the existing test asserting non-graph route object identity.

Correction in Document 450:
- copy only when graph_requested is true;
- non-graph requests retain the exact original route object;
- existing test_engine_lesson_context remains unchanged;
- graph-copy identity assertions belong in the new API test.

### 5.2 Persisted metadata consumer — resolved

The first consumer inventory focused on the browser page. Batch 450 found that `POST /api/assessment/generate` reads the full lesson_content object and sends it to the assessment model.

Correction:
- keep visual_status in persisted lesson_content;
- construct a title/steps projection for the assessment prompt;
- exclude visual_status and operational graph metadata;
- test this in tests/test_assessment_generation_limits.py.

### 5.3 Public versus internal graph execution — resolved

The phrase "graph disabled" could be interpreted as a global lockout. The exact scope is now explicit:
- public lesson API graph execution is denied;
- internal EngineRegistry graph handler remains registered;
- direct internal/test calls are not covered by the G1 public-route guarantee.

### 5.4 Test file scope — resolved

The exact implementation diff is:
- two production files;
- three existing test files;
- one new API test module.

The existing test_engine_lesson_context.py is regression-only and must not be modified by G1 unless a separately approved defect is found.

### 5.5 Root versus optional dependencies — consistent

Root requirements.txt does not declare NumPy/SymPy. The optional science-core manifest does. G1 must deny graph regardless of whether those optional packages happen to be installed. No dependency installation is needed.

## 6. Research-to-implementation gate

| Gate | Requirement | Current state |
|---|---|---|
| G0 | source and public-route inventory | PASS for pinned repository source |
| G1 | fail-closed design and route-copy contract | PASS as design |
| G2 | response/persistence compatibility | PASS as design; owner approval pending |
| G3 | independent tests and failure injection | DESIGNED; not implemented or run |
| G4 | CI collection and baseline test evidence | PENDING Batch 454 audit |
| G5 | owner approval | PENDING |
| G6 | implementation | NOT AUTHORIZED |
| G7 | merge/deployment | NOT AUTHORIZED |

The current status is not "G1 complete in code". It is "G1 architecture/test design ready for owner review".

## 7. Unresolved evidence gaps

1. Active GitHub Actions collection behavior for the proposed new API test module has not been verified in this batch.
2. No pre-change test baseline was run.
3. No post-change test can be reported because no implementation exists.
4. Exact runtime dependency tiers have not been executed; only manifests/import relationships were inspected.
5. No production metrics or traffic baseline exists for graph-request counts, text fallback success or post-deployment alert thresholds.
6. Owner approval for the exact status fields and assessment prompt projection remains pending.

These are evidence gaps, not assumptions to fill with invented results.

## 8. Owner approval checklist

Before implementation, the owner must explicitly approve:
- [ ] public API-only G1 scope;
- [ ] default-deny normalizer contract;
- [ ] allow_graph_draw keyword-only default-false internal parameter;
- [ ] conditional route-copy behavior;
- [ ] engine_execution.graph_capability fields and enum values;
- [ ] lesson.visual_status and persistence inside lesson_content;
- [ ] assessment title/steps prompt projection;
- [ ] exact source/test file boundary;
- [ ] G1-A/G1-B/G1-C ordered implementation sequence.

This checklist records pending decisions; it is not an approval request sent on the owner's behalf.

## 9. Final decision

**G1 architecture status:** READY FOR OWNER REVIEW.

**Implementation status:** NOT AUTHORIZED.

**Deployment status:** NOT AUTHORIZED.

**Safety invariant:** public API graph execution and model-generated graph visuals remain denied until an explicitly approved implementation passes its full test and evidence gate.

## 10. Next research batch

**Next Batch 454 — D-01 G1 CI Workflow Collection Audit and Test Execution Command Verification.**

- Inspect the exact active workflow files and commands at the pinned source baseline.
- Determine whether each existing G1 regression test is collected.
- Determine how the new API test module will be collected without changing the workflow.
- Identify any module-level test functions or runner mismatches relevant to G1.
- Documentation-only; do not run tests, change CI or modify source.

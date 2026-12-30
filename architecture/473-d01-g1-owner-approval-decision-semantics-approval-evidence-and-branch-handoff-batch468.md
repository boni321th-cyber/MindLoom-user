# D-01 G1 Owner-Approval Decision Semantics, Approval Evidence and Implementation-Branch Handoff Gate — Batch 468

**Document ID:** MINDLOOM-ARCH-473  
**Research batch:** 468  
**Status:** IN_RESEARCH / DRAFT — approval protocol; no implementation authorized  
**Application baseline reviewed:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Documentation branch at preceding audit:** `1b555991c3a964617adc4957f14ac2345b4be46d`  
**Parent:** Documents 448–472  
**Decision boundary:** This document defines the approval gate. It does not itself grant approval or authorize any code, test, CI, dependency, merge or deployment action.

---

## 1. Executive result

The G1 package is READY FOR OWNER REVIEW, but remains PENDING OWNER APPROVAL. General permission to continue research, investigate source, document findings or update architecture files is not approval to modify application source or tests.

The approval gate must be explicit, stage-scoped, baseline-bound and auditable. It must distinguish:
- approval to edit production source;
- approval to add/update tests and execute deterministic tests;
- approval to change dependencies or CI;
- approval to merge;
- approval to deploy.

G1-A, G1-B and G1-C are sequential stages. Approval of one stage does not automatically approve the next. Completion of tests is not approval to merge. A merge is not approval to deploy.

**Current state:** no G1 stage is approved; no implementation branch has been created; no source/test change is authorized.

## 2. Approval vocabulary and non-inference rules

### 2.1 Approval states

| State | Meaning | May edit source? |
|---|---|---:|
| RESEARCH_ONLY | Research, read-only source audit and architecture documentation | no |
| PENDING_OWNER_APPROVAL | A scoped package is ready for decision | no |
| APPROVED_STAGE | Owner explicitly approves one named stage and exact baseline/scope | yes, within that stage only |
| STAGE_IN_PROGRESS | Approved stage edits/tests are underway | only within approved stage |
| STAGE_REVIEW_REQUIRED | Stage work and tests are complete; independent diff/evidence review is pending | no new stage |
| STAGE_ACCEPTED | Stage diff and evidence meet the stage gate | next stage still needs explicit approval |
| REJECTED | Owner rejects the named stage or scope | no |
| APPROVAL_STALE | Baseline or scope changed after approval | no, until reconfirmed |
| MERGE_APPROVED | Separate explicit approval to merge a reviewed implementation branch | merge only |
| DEPLOY_APPROVED | Separate explicit approval to deploy a specified merged commit/environment | deploy only |

### 2.2 Phrases that do not authorize implementation

Unless accompanied by explicit stage and scope, these are treated as continuation/research permission only:
- allow;
- next;
- continue;
- go ahead with research;
- deep research;
- proceed with documentation;
- finish the architecture.

The phrase "allow" in the current research conversation therefore does not change G1 from PENDING_OWNER_APPROVAL.

### 2.3 Minimum explicit approval record

An implementation approval is valid only if the owner message identifies:
1. **Stage:** G1-A, G1-B or G1-C.
2. **Action:** production source edits, test edits and deterministic test execution, or a narrower explicitly stated subset.
3. **Baseline:** exact current-main commit SHA from the approval package/preflight.
4. **File boundary:** exact approved paths for that stage.
5. **Restrictions:** no dependency/CI/frontend/database/migration/merge/deploy unless separately approved.
6. **Stage exit:** tests and independent diff review required before advancing.

If any item is missing or ambiguous, the state remains PENDING_OWNER_APPROVAL. Do not infer the missing permission from prior "allow" messages.

## 3. Stage-specific approval units

| Stage | Production files | Test files | Required approval |
|---|---|---|---|
| G1-A — normalizer default-deny | `src/ai_engine.py` | `tests/test_lesson_graph_normalization_safety.py` | explicit approval of normalizer source/test edits and deterministic test execution |
| G1-B — public API route gate | `api/index.py` | new `tests/test_api_graph_fail_closed.py` | explicit approval after G1-A is accepted |
| G1-C — persistence/assessment isolation | `api/index.py` | `tests/test_api_graph_fail_closed.py`, `tests/test_assessment_generation_limits.py` | explicit approval after G1-B is accepted |

No stage approval permits changes outside its listed paths. The complete G1 package remains the two production files and three test files listed in Document 471.

### 3.1 G1-A exit gate

Before G1-A can be marked STAGE_ACCEPTED:
- default authorization is false;
- missing, non-callable, false/empty/non-string and raising validator outcomes deny graph output;
- only an explicitly internal true value plus a callable validator returning a non-empty string can preserve graph draw;
- public `generate_lesson` does not expose or pass graph authorization;
- math/text/sequence behavior remains unchanged;
- optional import failure is tested in an isolated child process;
- NRM-001–010 are collected and pass;
- focused diff is limited to the two G1-A paths;
- no provider, network or database call occurs.

### 3.2 G1-B exit gate

Before G1-B can be marked STAGE_ACCEPTED:
- selected-subject override and level assignment occur before graph-request derivation;
- graph request is derived once using the TaskPlanner-compatible truthiness rule;
- graph route uses one deep copy with only `graph_expression` removed;
- original route and nested payload remain unchanged;
- planner and orchestrator receive the same execution-route object;
- non-graph route identity remains unchanged;
- graph registry spy observes zero calls;
- real safe arithmetic and other non-graph execution remain available;
- no-matching conversion and execution status are preserved;
- bounded diagnostic fields are exact;
- G1-11–19 and mapped API/security/state-machine assertions pass;
- the new API test file is discovered by the existing unittest command.

### 3.3 G1-C exit gate

Before G1-C can be marked STAGE_ACCEPTED:
- successful lesson has the exact success-only `visual_status`;
- failed lesson has no lesson status and no persistence;
- authenticated persistence captures the exact returned lesson object;
- guest path makes zero session/activity writes;
- no session representation means `saved=false`;
- PostgREST exceptions never produce `saved=true`;
- the known partial-write case is not described as transactional rollback;
- assessment prompt receives title and steps only, preserving step content/order;
- visual/operational metadata is absent from assessment source;
- G1-20, I-14–16 and assessment projection assertions pass.

## 4. Partial approval, rejection and stage sequencing

### 4.1 Partial approval

- Approval of G1-A only permits G1-A paths and work.
- G1-B cannot begin until G1-A is accepted and G1-B is explicitly approved.
- G1-C cannot begin until G1-B is accepted and G1-C is explicitly approved.
- Approval of a test-only subset does not authorize production edits.
- Approval of source edits without test edits does not authorize claiming the stage passed; a separate test permission would be required, and the stage remains incomplete.
- A rejection of one stage does not authorize skipping it or implementing later dependent stages.

### 4.2 Rejection

A rejected stage is recorded with:
- rejected stage and baseline;
- owner-stated reason, without paraphrasing it into a broader permission;
- affected documents/decisions;
- safe next state (revise proposal, defer, or close).

No code is changed in response to a rejection unless a new explicit approval is supplied.

### 4.3 No implicit approval by review activity

Reading a diff, discussing test output, asking for a plan, or saying that the design looks good is not automatically approval to edit, merge or deploy. Approval must be an explicit action scoped to a stage.

## 5. Approval staleness and source drift

Approval is bound to the exact main commit and relevant source/test blob IDs.

Mark APPROVAL_STALE when:
- main HEAD changes after approval;
- any approved source/test blob changes;
- the exact file boundary changes;
- the G1 behavior or safety invariants change;
- the Python/dependency/runtime contract materially changes;
- a new required test or dependency is discovered;
- the docs/source comparison reveals a previously unknown branch difference.

On stale approval:
1. stop further edits;
2. preserve existing unmerged work and evidence;
3. fetch the new main ref and approved file blobs;
4. compare relevant blobs and source call sites;
5. classify drift as unrelated, relevant but behavior-preserving, or behavior-changing;
6. update the evidence package;
7. obtain explicit owner reconfirmation before resuming.

Even when relevant blobs appear unchanged, a changed main HEAD requires reconfirmation because the implementation branch must be created from the new main snapshot. If a relevant blob changes, repeat the affected source audit and test traceability review before approval is reused.

Documentation-only commits on the architecture branch do not refresh or grant implementation approval.

## 6. Fresh implementation-branch handoff

The documentation branch is not an implementation base. The branch-divergence evidence in Documents 471–472 remains a hard no-go.

After G1-A approval only:

1. Read current `main` branch head immediately before branch creation.
2. Create a fresh implementation branch directly from that exact SHA. Do not branch from `docs/mindloom-architecture-plan`.
3. Record the new branch name, base SHA, tree SHA and creation time.
4. Fetch the exact G1-A source/test files from the new branch and compare their blob IDs with the approved baseline.
5. If a relevant blob differs, stop and mark approval stale.
6. Confirm the working branch has no unrelated changes and no pre-existing G1 implementation.
7. Re-run a read-only source-scope check for the exact G1-A functions and imports.
8. Run the approved pre-change baseline tests before editing; capture the full command, Python/dependency versions, collection/pass/fail/skip/error counts and log digest.
9. Implement only the G1-A diff and tests.
10. Run the approved focused tests, full required unittest suite and diff/path review.
11. Publish a stage evidence receipt; do not merge or deploy.
12. Wait for G1-A stage review/acceptance and explicit G1-B approval.

### 6.1 Branch naming

Suggested branch naming:
- `work/g1-a-normalizer-<base-short-sha>`;
- `work/g1-a-b-lesson-api-<base-short-sha>` if the owner later approves a combined sequential branch.

The branch name itself is not permission. The branch must be created from the exact approved main SHA.

### 6.2 Commit isolation

Default recommendation:
- one fresh implementation branch from current main;
- separate commits for G1-A, G1-B and G1-C;
- each stage diff reviewed independently;
- no stage is started before prior stage acceptance and explicit next-stage approval.

If the owner prefers separate PRs/branches per stage, that is a workflow choice requiring explicit confirmation. No PR should be opened automatically.

## 7. Separate permissions outside G1 stage approval

| Action | Included in G1-A/B/C approval? | Required permission |
|---|---:|---|
| Edit listed production files | yes, only for approved stage | stage approval |
| Edit listed test files | yes, only for approved stage | stage approval |
| Run deterministic local tests | yes, only for approved stage | stage approval |
| Read-only GitHub source audit | no approval required beyond research permission | research permission |
| Update architecture documentation | no approval required beyond research permission | research permission |
| Add/remove dependency | no | separate explicit approval |
| Change GitHub Actions/workflow | no | separate explicit approval |
| Change frontend or E2E test | no | separate explicit approval |
| Change database schema/RLS/grants/migration | no | separate explicit approval |
| Create or publish PR | no | separate explicit approval |
| Merge/rebase/cherry-pick into main | no | separate explicit approval |
| Deploy to Render/Vercel/production | no | separate explicit approval |
| Run live provider/Supabase/production traffic test | no | separate explicit approval and safety plan |

## 8. Approval receipt schema

A future approval receipt should be stored as a documentation/evidence artifact, not inferred from chat context.

Required fields:
- `approval_id`: stable unique ID;
- `approver`: owner identity as explicitly established by the approval channel;
- `approval_text`: exact owner wording;
- `approved_at_utc`: timestamp of approval;
- `stage`: G1-A, G1-B or G1-C;
- `base_main_sha`: exact approved main commit;
- `approved_paths`: exact ordered path list;
- `permitted_actions`: source edit, test edit, deterministic test execution;
- `prohibited_actions`: dependency/CI/frontend/database/PR/merge/deploy unless separately approved;
- `stage_exit_gate`: referenced requirements and test IDs;
- `status`: APPROVED_STAGE, STALE, REVOKED or COMPLETED;
- `review_receipt`: later diff/test evidence reference.

Do not store secrets, tokens, private environment values or learner data in an approval receipt. A missing receipt field blocks implementation; do not fabricate it.

## 9. Merge and deployment are independent gates

A stage may be accepted without being merged. A complete G1 implementation branch may be reviewed without being merged. A merged commit may remain undeployed.

### Merge gate
Requires separate owner approval naming:
- exact PR number/URL;
- exact head SHA;
- exact base branch;
- completed stage receipts;
- final changed-file list;
- required CI checks and their successful run IDs;
- no unresolved review threads;
- rollback target preserving FSI-01–04.

### Deployment gate
Requires separate owner approval naming:
- exact merged commit SHA;
- target environment/service;
- deployment window;
- health/verification endpoints and expected results;
- rollback plan that never restores fail-open graph behavior;
- explicit acknowledgement of partial persistence semantics and no frontend graph UI.

Neither gate is satisfied by "allow", "next", research permission, successful tests or an open PR.

## 10. Current approval ledger

| Stage/action | Current state | Evidence |
|---|---|---|
| G1-A source/test edits | PENDING_OWNER_APPROVAL | Document 471 and this gate |
| G1-A deterministic test execution | PENDING_OWNER_APPROVAL | Document 463/471 |
| G1-B source/test edits | BLOCKED pending G1-A acceptance and separate approval | Document 471 |
| G1-C source/test edits | BLOCKED pending G1-B acceptance and separate approval | Document 471 |
| Dependency/CI/frontend/database changes | NOT APPROVED | exact G1 scope |
| PR creation | NOT APPROVED | separate permission required |
| Merge/rebase/cherry-pick | NOT APPROVED | branch divergence gate |
| Deployment | NOT APPROVED | separate permission required |

## 11. Final decision

The only current authorization is continued read-only research and architecture documentation. G1 implementation remains PENDING OWNER APPROVAL. The documentation branch remains separate from any future implementation branch.

**Next Batch 469 — D-01 G1 Implementation Handoff Preflight Checklist and Stage-A Baseline Evidence Receipt Design.**

- Turn the branch handoff into a deterministic preflight checklist with fail-fast gates.
- Define baseline test execution receipts, command identity and environment evidence without running tests.
- Specify clean-tree, branch ancestry, file-path allowlist and secret/network isolation checks.
- Define how stage-level diffs and test receipts are linked to approval records.
- Documentation-only; no implementation branch creation, source/test edit, test execution, CI change, merge or deployment.

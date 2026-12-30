# D-01 G1-A Owner Approval Preflight Simulation and Stale-Baseline Decision Table — Batch 482

**Document ID:** MINDLOOM-ARCH-487  
**Research batch:** 482  
**Status:** IN_RESEARCH / DRAFT — decision simulation only; no approval requested or recorded  
**Application baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 471, 480, 485 and 486  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This batch simulates the owner-approval and preflight transitions without changing repository code or creating a branch.

A valid approval may refer to the immutable G1-A decision brief (Document 485) rather than restating every file path and test ID, provided the owner explicitly names G1-A and authorizes the actions in that exact brief. A bare "approve", "allow" or "next" remains ambiguous.

The main rule is simple: approval is bound to a precise source snapshot. Any main-head change after approval makes the branch-base authorization stale and requires reconfirmation, even if the two target blobs appear unchanged.

No approval request was sent. No approval was recorded. No branch was created.

## 2. Minimal unambiguous approval expression

The following is a design example, not an approval:

> Approve G1-A only as scoped in Document 485, including the listed source/test edits and deterministic local test execution, based on main commit 9fc8cbb210a758fcd88481487e007f64ad81f6ac. Do not include G1-B/C, dependencies, CI, frontend, database, PR, merge or deployment.

A reference to Document 485 is sufficient only because it contains the exact stage, files, actions, exit gates and exclusions. If the document changes or the source baseline changes, the approval must be reconfirmed.

## 3. Approval-state simulation matrix

| ID | Owner message / condition | Expected state | Implementation allowed? |
|---|---|---|---:|
| AP-01 | exact G1-A approval referencing Document 485 and current main SHA | APPROVED_STAGE | after preflight |
| AP-02 | "allow" | PENDING_OWNER_APPROVAL | no |
| AP-03 | "next" | PENDING_OWNER_APPROVAL | no |
| AP-04 | "approve G1" without stage | PENDING_OWNER_APPROVAL | no |
| AP-05 | "approve G1-A" without action/scope reference | PENDING_OWNER_APPROVAL | no |
| AP-06 | approve G1-A but base SHA differs from current main | APPROVAL_STALE | no |
| AP-07 | approve G1-A but source blob changes before branch creation | APPROVAL_STALE | no |
| AP-08 | approve G1-A but test blob changes before branch creation | APPROVAL_STALE | no |
| AP-09 | approve G1-A but workflow baseline changes materially | APPROVAL_STALE | no |
| AP-10 | approve G1-A then main advances by unrelated commit | APPROVAL_STALE | no |
| AP-11 | explicit expiry time has passed | APPROVAL_STALE | no |
| AP-12 | owner revokes approval | REVOKED | no |
| AP-13 | owner approves G1-A and G1-B together | invalid combined stage approval | no |
| AP-14 | owner approves test edits but not source edits | PARTIAL_APPROVAL | no complete stage |
| AP-15 | owner approves source edits but not test execution | PARTIAL_APPROVAL | no complete stage |
| AP-16 | owner includes PR/merge/deploy in same sentence | G1-A only may be valid; merge/deploy remain unapproved | stage only |
| AP-17 | branch is created from docs branch | PREFLIGHT_BLOCKED | no |
| AP-18 | working tree is dirty before stage edits | PREFLIGHT_BLOCKED | no |
| AP-19 | a test command was run before approval | not an approved stage receipt | no |
| AP-20 | approval names a new base SHA after refreshed audit | APPROVED_STAGE for that new SHA only | after new preflight |

## 4. Source drift decision table

| Drift type | Evidence check | Decision | Required action |
|---|---|---|---|
| Main HEAD changed, target blobs same | current ref SHA differs | stale | refresh branch base and reconfirm |
| Main HEAD changed, AIEngine blob changed | blob SHA differs | stale | redo normalizer source audit and NRM mapping |
| Main HEAD changed, target test blob changed | blob SHA differs | stale | redo test call-site/fixture audit |
| Main HEAD unchanged, docs branch advanced | application baseline unchanged | no application approval change | keep docs branch separate |
| Main HEAD unchanged, workflow file changed | workflow blob/trigger differs | stale for CI evidence contract | update workflow audit and reconfirm |
| Main HEAD unchanged, unrelated README changed | non-target blob only | no relevant source drift | record, do not expand scope |
| dependency manifest changed | dependency tier/hash differs | stale | redo environment and test isolation review |
| Python runtime requirement changed | runtime contract differs | stale | redo baseline/runtime plan |
| new _normalize call site found | call-site inventory changes | stale | redo signature compatibility audit |
| new graph handler bypass found | security boundary changes | stale and block | redo G1 architecture review |

No drift case may be dismissed by intuition. Record the exact SHA/blob and the affected decision.

## 5. Preflight simulation sequence

Assume AP-01 is explicitly approved.

1. Fetch current main branch ref.
2. Compare main SHA to the approval receipt.
3. Fetch src/ai_engine.py and tests/test_lesson_graph_normalization_safety.py.
4. Compare blob IDs to the approval receipt.
5. Recheck the current workflow file SHA and Python 3.12 test command.
6. Confirm the implementation branch does not exist yet.
7. Create a fresh branch only after all checks pass.
8. Verify branch tree, ancestry and clean state.
9. Run baseline full unittest command only under the approved test-execution permission.
10. Begin G1-A edits only after baseline receipt is captured.

If any preflight check fails, do not continue to the next step. Update approval state and ask for reconfirmation only when required.

## 6. Stage sequencing simulation

| Current state | Event | Next allowed state |
|---|---|---|
| PENDING_OWNER_APPROVAL | explicit valid G1-A approval | APPROVED_STAGE |
| APPROVED_STAGE | branch/blob/runtime preflight passes | STAGE_IN_PROGRESS |
| STAGE_IN_PROGRESS | tests/diff evidence complete | STAGE_REVIEW_REQUIRED |
| STAGE_REVIEW_REQUIRED | independent review accepts | STAGE_ACCEPTED |
| STAGE_ACCEPTED | explicit owner G1-B approval | G1-B APPROVED_STAGE |
| STAGE_ACCEPTED | no G1-B approval | remain at G1-A accepted; stop |
| G1-B accepted | explicit owner G1-C approval | G1-C APPROVED_STAGE |
| G1-C accepted | no merge permission | remain unmerged |
| G1-C accepted | separate exact merge approval | MERGE_APPROVED |
| merged | no deployment permission | remain undeployed |

No stage is auto-approved by the completion of its predecessor.

## 7. Evidence visibility before approval

Before any implementation approval, the owner-facing decision brief must show:
- exact base SHA and source/test blob IDs;
- exact production/test paths;
- G1-A requirement and NRM mapping;
- known fail-open baseline behavior;
- default-deny target behavior;
- test command and child-process import isolation requirement;
- no-go conditions;
- G1-A does not block public route execution by itself;
- G1-B dependency before complete public safety release;
- all excluded actions.

The owner must not be asked to approve an unseen diff or an open-ended "fix graph safety" task.

## 8. Current state

- G1-A remains PENDING_OWNER_APPROVAL.
- No owner decision has been requested or recorded in this batch.
- No implementation branch exists.
- No tests or baseline commands were run.
- No source/test/CI/dependency/frontend/database/merge/deployment changes occurred.

## 9. Next batch

**Batch 483 — D-01 G1-A Final Source-Baseline Revalidation and Approval-Package Drift Audit.**

- Re-fetch current main and exact G1-A source/test/workflow blobs.
- Compare them with the pinned approval brief and all relevant docs.
- Detect stale line references, changed test collection or changed call sites.
- Decide whether the G1-A approval package remains current or needs a refreshed version.
- Documentation-only; no approval request, branch, source/test edit or test execution.

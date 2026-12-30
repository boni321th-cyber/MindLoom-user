# D-01 G1-A Owner Decision Record Semantics, Approval Expiry and Reconfirmation Checklist — Batch 481

**Document ID:** MINDLOOM-ARCH-486  
**Research batch:** 481  
**Status:** IN_RESEARCH / DRAFT — owner decision protocol; no approval recorded  
**Application baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**G1-A source blob:** `70a6e7adb727831abadb1bfc74843815a259e15f`  
**G1-A test blob:** `ec259c60cec9eca83d146ad358d742d26296c3f8`  
**Parent:** Documents 473, 480 and 485  
**Current decision:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This document defines how a G1-A owner decision is recognized and recorded. It does not ask for or infer approval.

Only an explicit APPROVE decision that names G1-A, the approved main SHA, the exact two-file allowlist and permitted actions can change the state from PENDING_OWNER_APPROVAL to APPROVED_STAGE.

REJECT, DEFER, REVISE_SCOPE, general "allow", "next", research permission, review comments and test results do not grant implementation permission.

## 2. Decision outcomes

| Owner decision | Resulting state | May implementation start? |
|---|---|---:|
| APPROVE G1-A within exact scope | APPROVED_STAGE | yes, after preflight |
| REJECT G1-A | REJECTED | no |
| DEFER G1-A | PENDING_OWNER_APPROVAL | no |
| REVISE_SCOPE | PENDING_OWNER_APPROVAL | no; revise docs and request a new decision |
| APPROVE only tests, not source | PARTIAL_APPROVAL / PENDING | no complete stage implementation |
| APPROVE source, not tests/execution | PARTIAL_APPROVAL / PENDING | no stage completion |
| APPROVE G1-A and G1-B together | invalid for staged gate | no; G1-B still requires prior G1-A acceptance |
| APPROVE G1-A plus merge/deploy | invalid combined scope | no merge/deploy; separate gates required |

An approval with contradictory or ambiguous permissions is not interpreted optimistically. Keep the stage pending and seek an explicit correction.

## 3. Minimum valid G1-A decision content

A valid approval must explicitly cover all of the following:

- Stage: G1-A only.
- Base: `main` commit `9fc8cbb210a758fcd88481487e007f64ad81f6ac` or a refreshed exact SHA after revalidation.
- Production file: `src/ai_engine.py`, limited to `AIEngine._normalize`.
- Test file: `tests/test_lesson_graph_normalization_safety.py`.
- Permitted actions: edit the named source and test files; run deterministic local G1-A tests; capture and review evidence.
- Prohibited by default: other source/test files, dependencies, CI, frontend, database, migrations, PR creation, merge, rebase, cherry-pick and deployment.
- Exit gate: NRM-001–010, strict validator-return negatives, axis regressions, teaching-sequence regression, NRM-009 child process, full unittest suite and exact CI evidence.

The owner may narrow the permitted actions. Any broader permission must be separately named and reviewed.

A precise reference is acceptable: an owner message that explicitly says to approve G1-A as scoped in Document 485, including its source/test edits and deterministic test execution, incorporates the exact base SHA, two-file allowlist and exit gates from that immutable brief. The owner does not need to retype every path or test ID. A bare “approve G1-A” without the Document 485 scope reference or explicit action remains ambiguous.

## 4. Approval receipt

The approval receipt must record:
- approval ID;
- exact owner decision text;
- decision timestamp and channel;
- stage and exact base SHA;
- source/test blob IDs;
- exact allowed paths;
- permitted actions;
- prohibited actions;
- optional owner-specified expiry timestamp;
- state and any later revocation/reconfirmation;
- links to the approval package and preflight receipt.

Do not store credentials, private keys, environment values, learner data or provider payloads.

If the decision is given in chat, preserve the exact owner wording in the receipt. Do not rewrite a vague sentence into a broader approval.

## 5. Expiry model

### 5.1 Explicit expiry

If the owner specifies an expiry time, approval becomes stale at that time. Use UTC with explicit timezone and record the exact timestamp.

### 5.2 Event-based invalidation

Regardless of explicit expiry, approval becomes APPROVAL_STALE when:
- main HEAD changes from the approved SHA;
- either approved source/test blob changes;
- the source tree or relevant call graph changes;
- the approved path list changes;
- the Python/runtime or dependency tier changes materially;
- the relevant CI workflow file or trigger contract changes;
- a required test/fixture/oracle is revised;
- a newly discovered security or correctness issue changes the G1-A contract;
- the owner revokes or supersedes the approval.

An unrelated main commit still invalidates the exact branch-base authorization. Re-fetch current main and revalidate before requesting reconfirmation; do not assume the changed commit is irrelevant.

### 5.3 No implicit extension

A later "continue", "next" or "allow" message does not extend or refresh an expired/stale approval. Only an explicit reconfirmation for the new exact baseline does.

## 6. Reconfirmation procedure

When approval is stale:
1. stop editing and do not create further commits;
2. preserve unmerged branch and evidence;
3. fetch current main SHA/tree and the two G1-A blob IDs;
4. compare source/test files, normalizer call sites and relevant CI workflow;
5. classify drift as no relevant blob change, relevant behavior-preserving change, or behavior-changing change;
6. if source/test blobs changed, repeat the affected source and test audit;
7. update the approval package and exact test matrix;
8. obtain a new explicit G1-A approval tied to current main;
9. only then continue preflight.

No force-push, rebase or cherry-pick is performed automatically to "refresh" approval.

## 7. Revocation and cancellation

The owner may revoke approval at any time. On revocation:
- stop new edits immediately;
- do not delete or overwrite evidence;
- record current branch/commit and uncommitted state;
- do not merge or deploy;
- preserve a safe fail-closed state;
- ask for direction only if a user decision is needed to preserve or discard unmerged work.

If a critical safety defect appears during implementation, stop and use the safe rollback contract in Document 484. Do not revert to the pre-G1 fail-open behavior.

## 8. Approval-to-branch transition

After valid approval:
- create a new branch from exact approved main SHA;
- never use the docs branch as the implementation base;
- verify source/test blob IDs;
- record clean working tree and branch tree;
- run the pre-change baseline;
- begin G1-A only.

The branch is not created as part of approval recording. Approval receipt and branch creation are separate auditable events.

## 9. Stage-A decision brief

**G1-A goal:** fail-closed graph normalization when no explicit internal authorization and valid cleaner are present.

**Allowed change:** one normalizer function and one existing test file.

**Expected behavior:** omitted/false/non-boolean authorization, missing/non-callable/raising/invalid cleaner, malformed expression all downgrade to text. Math/text/sequence behavior remains unchanged.

**Required evidence:** NRM-001–010, strict-return negatives, internal positive control, axis regressions, teaching-sequence regression, fresh-process optional-import test, full suite and CI unit-tests job.

**Explicit non-goal:** G1-A does not sanitize the public route before TaskPlanner/ExecutionOrchestrator. G1-B remains required before the product can claim public graph execution is blocked. G1-A alone must not be deployed as a complete safety fix.

## 10. Current decision ledger

| Field | Current value |
|---|---|
| Decision | PENDING |
| Stage | G1-A |
| Base SHA | `9fc8cbb210a758fcd88481487e007f64ad81f6ac` |
| Source blob | `70a6e7adb727831abadb1bfc74843815a259e15f` |
| Test blob | `ec259c60cec9eca83d146ad358d742d26296c3f8` |
| Allowed paths | two paths only, as above |
| Implementation branch | not created |
| Tests executed | none |
| Merge/deploy permission | not approved |

## 11. Next batch

**Batch 482 — D-01 G1-A Owner Approval Preflight Simulation and Stale-Baseline Decision Table.**

- Simulate approval and source-drift states using documentation-only examples.
- Define expected stop/reconfirm behavior for changed main SHA, changed source blob, changed test blob and workflow changes.
- Verify approval receipt cannot be used to bypass stage sequencing.
- Define the minimum information shown to the owner before any implementation begins.
- Documentation-only; no approval request sent, no branch created, no source/test edits or execution.

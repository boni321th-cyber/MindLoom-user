# D-01 G1-A Final Review Scope and Approval Receipt Field-Level Validation — Batch 496

**Document ID:** MINDLOOM-ARCH-501  
**Research batch:** 496  
**Status:** IN_RESEARCH / DRAFT — approval receipt validation design; no approval recorded  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 473, 485–500  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This batch defines field-level validation for a future G1-A approval receipt. The receipt must prove the owner's exact stage decision and its limits. It must not be treated as a cryptographic signature or as a generic permission token.

The validator rejects missing, ambiguous, stale, overbroad or internally inconsistent approval fields. It binds the decision to the exact G1-A stage, base SHA, two-file allowlist and permitted source/test/test-execution actions.

No approval receipt exists and no approval is recorded.

## 2. Required approval fields

| Field | Type | Required | Validation |
|---|---|---:|---|
| approval_id | string | yes | unique, stable, non-empty |
| decision | enum | yes | APPROVE / REJECT / DEFER / REVISE_SCOPE |
| stage | enum | yes | G1-A only |
| approval_text | string | yes | exact owner wording, not paraphrase |
| approver | string/reference | yes | explicitly established owner identity/channel; do not infer |
| approved_at_utc | timestamp | yes | valid UTC timestamp |
| base_main_sha | string | yes | exact 40-character lowercase Git SHA |
| target_blobs | object | yes | exact AIEngine and normalizer-test blob IDs |
| approved_paths | array[string] | yes | exact two paths, no wildcard |
| permitted_actions | array[enum] | yes | source edit, test edit, deterministic local test execution, evidence capture/review |
| prohibited_actions | array[enum] | yes | G1-B/C, dependency, CI, frontend, database, PR, merge, rebase, cherry-pick, deploy |
| stage_exit_gate | array[string] | yes | references NRM-001–010 and required regressions |
| expiry_at_utc | timestamp/null | yes | owner-specified expiry or null |
| status | enum | yes | APPROVED_STAGE / PENDING / STALE / REVOKED / COMPLETED |
| revocation | object/null | yes | reason/time if revoked |
| scope_document | string | yes | Document 485 |
| receipt_schema_version | string | yes | fixed schema version |

A field cannot be omitted because a human reader "can infer it". Null is valid only where explicitly allowed.

## 3. Exact G1-A value constraints

### 3.1 Stage and paths

- stage must equal G1-A.
- approved_paths must contain exactly:
  1. src/ai_engine.py;
  2. tests/test_lesson_graph_normalization_safety.py.
- Paths must be repository-relative, normalized and unique.
- No glob, directory-wide permission or future file wildcard is accepted.
- The order is canonicalized lexicographically for digesting; semantic equality is set equality over the exact two paths.

### 3.2 Base and target blobs

- base_main_sha must equal the exact main SHA in Document 485 or a refreshed approved package.
- target_blobs must bind both approved paths to their exact source blob IDs.
- A branch SHA, docs-branch SHA or PR head SHA cannot be substituted for base_main_sha.
- A changed source/test blob makes approval stale.

### 3.3 Permitted and prohibited actions

Permitted:
- edit the two listed files;
- run deterministic local G1-A tests;
- capture safe evidence receipts;
- perform the G1-A diff/test review.

Prohibited:
- edit any other source/test path;
- add dependency or change requirements;
- change workflow/CI;
- edit frontend/E2E;
- change database/RLS/migration/persistence;
- create PR;
- merge/rebase/cherry-pick;
- deploy;
- begin G1-B or G1-C.

If prohibited_actions omits a restriction, the validator must apply the default deny list from Document 485/486. Missing prohibitions do not grant permission.

## 4. Approval text validation

The approval text must explicitly:
- identify G1-A only;
- reference Document 485 or repeat the exact two-file scope and allowed actions;
- authorize source/test edits and deterministic local test execution;
- bind to the exact base SHA.

A receipt must preserve exact text bytes. The validator may parse it for consistency, but must not rewrite the original quote.

Reject:
- "allow";
- "next";
- "go ahead";
- "approve" with no stage;
- "approve G1" with no named stage;
- "approve G1-A" without scope/action reference;
- "approve all" or open-ended scope;
- any message that conflicts with prohibited actions.

## 5. State and timestamp validation

- APPROVE with valid fields → APPROVED_STAGE.
- REJECT → REJECTED.
- DEFER → PENDING_OWNER_APPROVAL.
- REVISE_SCOPE → PENDING_OWNER_APPROVAL.
- Expired approval → STALE.
- Revoked approval → REVOKED.
- Main/source/test/workflow drift → STALE.
- Completed G1-A stage → COMPLETED for G1-A only; it does not approve G1-B.

If expiry_at_utc is null, event-based invalidation still applies. Do not invent a time expiry.

## 6. Cross-receipt linkage

Every downstream receipt must reference the same approval_id:
- branch preflight receipt;
- baseline test receipt;
- focused NRM receipt;
- sequence regression receipt;
- full-suite receipt;
- CI workflow receipt;
- diff review receipt;
- stage evidence index.

If a downstream receipt references a different approval_id or base SHA, reject the evidence set as mismatched.

Approval receipt digest is for integrity of the stored record. It is not a digital signature and does not independently prove owner identity. The exact owner decision message and trusted channel remain the authorization evidence.

## 7. Field-level rejection codes

| Code | Condition |
|---|---|
| APR001 | approval ID missing/duplicate |
| APR002 | decision enum invalid |
| APR003 | stage missing or not G1-A |
| APR004 | approval text vague/ambiguous |
| APR005 | approver identity/channel not established |
| APR006 | timestamp invalid |
| APR007 | base SHA malformed or mismatched |
| APR008 | target blob missing/mismatched |
| APR009 | approved path list not exactly two files |
| APR010 | wildcard or directory permission |
| APR011 | permitted action outside G1-A scope |
| APR012 | prohibited action omitted/contradicted |
| APR013 | stage exit gate incomplete |
| APR014 | expiry invalid/past |
| APR015 | revocation present but status not REVOKED |
| APR016 | scope document missing/not Document 485 |
| APR017 | receipt schema version unsupported |
| APR018 | downstream receipt approval/base mismatch |
| APR019 | approval reused for G1-B/C |
| APR020 | approval treated as merge/deploy permission |

## 8. Validation sequence

1. Parse strict JSON and reject duplicate keys.
2. Validate schema and exact types.
3. Validate decision and stage.
4. Validate approval text and scope-document reference.
5. Validate approver/channel and timestamp.
6. Validate base SHA and target blobs.
7. Validate exact approved path list.
8. Validate permitted/prohibited actions.
9. Validate exit gates.
10. Validate expiry/revocation.
11. Validate receipt digest.
12. Link downstream receipts only after approval is valid.

Any APR001–APR020 blocking finding prevents APPROVED_STAGE.

## 9. Current state

- No approval receipt exists.
- No owner decision has been recorded.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source/test edit or test execution occurred.

## 10. Next batch

**Batch 497 — D-01 G1-A Approval Receipt Adversarial Mutation and Scope-Escalation Test Catalogue.**

- Define approval mutations for wrong stage, extra path, wildcard, stale SHA, contradictory actions and forged downstream linkage.
- Specify exact APR findings and no-go outcomes.
- Define positive/negative approval receipt fixtures without inventing real owner approval.
- Verify no receipt can authorize G1-B/C, merge or deployment.
- Documentation-only; no approval receipt, validator, fixture, source/test edit or test execution.

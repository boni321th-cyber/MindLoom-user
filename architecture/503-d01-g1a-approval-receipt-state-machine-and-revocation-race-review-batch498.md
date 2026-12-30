# D-01 G1-A Approval Receipt State-Machine and Revocation Race-Condition Review — Batch 498

**Document ID:** MINDLOOM-ARCH-503  
**Research batch:** 498  
**Status:** IN_RESEARCH / DRAFT — approval lifecycle design; no approval/receipt/branch exists  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–502  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Approval state must be checked at every gated transition, not only once when the owner first approves.

If approval is revoked, expires or becomes stale during preflight or implementation, no new action may begin. An in-progress local test process should be stopped safely and its receipt marked interrupted/invalidated; it must not be promoted to stage evidence.

Historical receipts remain immutable. Revocation invalidates their use for further stage transitions but does not erase the audit record.

No approval, branch or test run exists.

## 2. State machine

States:
- PENDING_OWNER_APPROVAL
- APPROVED_STAGE
- PREFLIGHT_IN_PROGRESS
- PREFLIGHT_PASSED
- STAGE_IN_PROGRESS
- STAGE_REVIEW_REQUIRED
- STAGE_ACCEPTED
- REJECTED
- STALE
- REVOKED
- EXPIRED
- INTERRUPTED

Permitted normal transitions:
1. PENDING_OWNER_APPROVAL → APPROVED_STAGE (valid explicit approval).
2. APPROVED_STAGE → PREFLIGHT_IN_PROGRESS (preflight begins).
3. PREFLIGHT_IN_PROGRESS → PREFLIGHT_PASSED (all checks pass).
4. PREFLIGHT_PASSED → STAGE_IN_PROGRESS (baseline receipt captured).
5. STAGE_IN_PROGRESS → STAGE_REVIEW_REQUIRED (tests/diff evidence complete).
6. STAGE_REVIEW_REQUIRED → STAGE_ACCEPTED (independent review accepts).

At any active state, an explicit revocation, expiry or source drift can transition to REVOKED, EXPIRED or STALE. No transition automatically approves a downstream stage.

## 3. Event precedence

When events race, use the authoritative event sequence and the following precedence:

1. REVOKED — explicit owner revocation.
2. STALE — main/source/test/workflow/dependency baseline drift.
3. EXPIRED — owner-specified expiry reached.
4. REJECTED — owner rejection or invalid approval.
5. ACTIVE — approval remains valid.

A revocation cannot be overridden by a later test pass. A source drift cannot be ignored because a branch already exists. If event timestamps are equal or ordering is uncertain, choose the more restrictive state and require owner reconfirmation.

## 4. Race-condition scenario matrix

| ID | Event timing | Expected state/action |
|---|---|---|
| RC-01 | revoke before branch creation | REVOKED; no branch |
| RC-02 | revoke during branch preflight | stop preflight; no baseline test |
| RC-03 | revoke after preflight but before baseline run | REVOKED; no test |
| RC-04 | revoke while baseline test process is running | terminate safely; receipt INTERRUPTED/INVALIDATED |
| RC-05 | revoke during source edit | stop edits; preserve uncommitted state; no commit/push |
| RC-06 | revoke while focused tests run | stop process; mark receipt INTERRUPTED |
| RC-07 | revoke after tests but before review | no stage acceptance; preserve historical evidence |
| RC-08 | revoke after STAGE_ACCEPTED but before G1-B approval | G1-A marked REVOKED; G1-B blocked |
| RC-09 | main advances during preflight | STALE; stop |
| RC-10 | main advances during test run | STALE; stop/interrupt; no stage acceptance |
| RC-11 | source blob changes while branch is active | STALE; stop |
| RC-12 | target test blob changes while branch is active | STALE; stop |
| RC-13 | expiry reached during test run | EXPIRED; interrupt and invalidate stage receipt |
| RC-14 | test passes after revocation | historical result only; no authorization |
| RC-15 | new approval arrives after revocation | new approval ID and fresh baseline required |
| RC-16 | stale receipt is replayed | reject; no state change |
| RC-17 | two approval events conflict | use restrictive precedence; require clarification |
| RC-18 | reviewer accepts old receipt after revocation | review invalid; no STAGE_ACCEPTED |

## 5. In-progress process handling

If approval becomes invalid during a test process:
- do not start another test command;
- request graceful termination;
- if graceful termination fails, terminate the child process using the test runner's safe process controls;
- record interrupted exit code and stop reason;
- do not interpret partial output as a pass;
- preserve sanitized logs and source identity;
- do not commit/push changes;
- do not automatically revert or delete user work;
- await owner direction before cleanup or further work.

G1-A tests are intended to be local and isolated. They must not be performing live provider/database writes, so process interruption should not leave external service mutations.

## 6. Downstream receipt invalidation

All receipts link to approval_id. When approval is revoked/stale/expired:
- mark downstream receipts INVALIDATED_FOR_STAGE_USE;
- retain historical receipt bytes and digests;
- do not rewrite their original status fields;
- add a separate lifecycle event referencing the invalidation;
- prohibit stage acceptance from invalidated receipts;
- require new approval and new run receipts for a refreshed baseline.

The historical record may still be useful for audit, but cannot authorize new actions.

## 7. Event log integrity

The approval lifecycle event log should contain:
- event_id;
- monotonic event sequence;
- event type;
- approval_id;
- server-observed timestamp;
- source/main SHA at event time;
- prior state and new state;
- actor/channel reference;
- reason category;
- linked receipt IDs.

Do not store secrets or raw private message payloads beyond the exact approval text already required for authorization. Receipt digest is an integrity checksum, not a cryptographic signature.

## 8. Concurrency and duplicate processing

- Approval state transition must be atomic.
- Duplicate approval messages with identical content do not create a second active approval.
- Same approval_id with different content is rejected.
- Branch preflight must re-read approval state immediately before branch creation and before baseline execution.
- A stale worker/process must not proceed using cached APPROVED_STAGE state.
- Downstream receipt creation must verify current approval state, not only its original approval_id.
- If state service is unavailable, fail closed and do not begin the next action.

## 9. Current state

- No approval receipt exists.
- No state transition has occurred.
- No branch, test process or implementation exists.
- G1-A remains PENDING OWNER APPROVAL.

## 10. Next batch

**Batch 499 — D-01 G1-A Revocation/Expiry Adversarial Event Catalogue and Transition Invariants.**

- Define adversarial event sequences for revocation, expiry, stale baseline and duplicate approval.
- Specify transition invariants and forbidden state resurrection.
- Define exact expected receipt invalidation and process-stop behavior.
- Add model-checking-style transition tables without creating a state-machine implementation.
- Documentation-only; no approval, state service, branch, source/test edit or test execution.

# D-01 G1-A Revocation/Expiry Adversarial Event Catalogue and Transition Invariants — Batch 499

**Document ID:** MINDLOOM-ARCH-504  
**Research batch:** 499  
**Status:** IN_RESEARCH / DRAFT — transition adversarial design; no state machine/validator implemented  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–503  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

The approval lifecycle must be monotonic and fail closed. A revoked, stale or expired approval cannot be revived by replaying an earlier approval event or by presenting a successful test receipt.

This batch defines adversarial event sequences and invariants for approval, preflight, test execution and review. It does not create an approval service or state-machine implementation.

## 2. Transition invariants

| Invariant | Requirement |
|---|---|
| AI-01 | No branch creation before a valid APPROVED_STAGE event. |
| AI-02 | Every action rechecks current approval state; cached approval is insufficient. |
| AI-03 | REVOKED approval cannot transition back to APPROVED_STAGE under the same approval_id. |
| AI-04 | STALE approval cannot be reused after main/source/test/workflow/dependency drift. |
| AI-05 | EXPIRED approval cannot authorize a new action. |
| AI-06 | Reconfirmation creates a new approval_id bound to a fresh baseline. |
| AI-07 | A successful test result cannot override revocation, expiry or source drift. |
| AI-08 | Downstream receipts from an invalidated approval are not stage-acceptable. |
| AI-09 | Duplicate event_id is idempotent; it cannot apply a transition twice. |
| AI-10 | Same approval_id with different content is a conflict and is rejected. |
| AI-11 | Event sequence is monotonic and append-only. |
| AI-12 | No approval can expand beyond G1-A's exact two-file scope. |
| AI-13 | No approval can authorize G1-B/C, PR, merge or deployment. |
| AI-14 | Unknown or unorderable events resolve to the more restrictive state. |
| AI-15 | Revocation/expiry does not delete historical receipts; it invalidates their future use. |

## 3. Adversarial event sequence catalogue

| ID | Event sequence | Expected final state | Required action |
|---|---|---|---|
| EV-01 | approve → revoke → branch request | REVOKED | no branch |
| EV-02 | approve → preflight start → revoke → preflight pass arrives late | REVOKED | ignore late pass for authorization |
| EV-03 | approve → baseline starts → revoke → test passes | REVOKED | preserve historical run; no edit |
| EV-04 | approve → test starts → expiry → test passes | EXPIRED | invalidate run for stage acceptance |
| EV-05 | approve → branch created → main advances → test pass | STALE | stop; no stage acceptance |
| EV-06 | approve → target source blob changes → test pass | STALE | stop and reconfirm |
| EV-07 | approve → target test blob changes → reviewer accepts old diff | STALE | reject old review |
| EV-08 | approve → revoke → replay same approval event | REVOKED | idempotent/no resurrection |
| EV-09 | approve ID reused with altered path list | REJECTED | conflict APR001/APR009 |
| EV-10 | approve → revoke → new approval with new ID/current SHA | APPROVED_STAGE for new ID only | new preflight |
| EV-11 | approve → stale → revoke | REVOKED as most restrictive current state; preserve both events | no action |
| EV-12 | approve → expiry → revoke | REVOKED as most restrictive current state | no action |
| EV-13 | approve → stage accepted → revoke before G1-B | REVOKED | G1-B blocked |
| EV-14 | approve G1-A → downstream receipt claims G1-B | reject APR019 | no G1-B action |
| EV-15 | approve → CI passes → owner rejects | REJECTED | no stage acceptance |
| EV-16 | approve → owner revokes during reviewer handoff | REVOKED | reviewer stops |
| EV-17 | duplicate revoke event delivered twice | REVOKED | one idempotent transition |
| EV-18 | event timestamps equal and order ambiguous | restrictive state | stop/reconfirm |

## 4. State precedence and terminality

For a single approval_id, current authorization state is the most restrictive valid event outcome:
1. REVOKED;
2. STALE;
3. EXPIRED;
4. REJECTED;
5. active approved state.

A later event may add a more restrictive state but cannot remove it. A new approval_id is required to authorize work after stale/revoked/expired status.

Historical events remain in the append-only event log. Do not overwrite the original APPROVED event with a new status. Add a separate state-transition event.

## 5. Late result handling

A test/CI process may complete after its approval was revoked or became stale. The result may be retained as historical diagnostic evidence only.

It must be marked:
- INVALIDATED_FOR_STAGE_USE;
- approval_id and source SHA preserved;
- completion time preserved;
- no stage acceptance contribution.

Do not delete a successful result to hide that it occurred, and do not use it to continue implementation.

## 6. Duplicate and out-of-order delivery

- Duplicate event_id with identical payload: idempotent.
- Duplicate event_id with different payload: reject and record conflict.
- Lower event sequence arriving after a higher sequence: do not roll state backward.
- Same approval_id with changed scope: reject.
- New approval_id with same old SHA after main advanced: stale at preflight.
- Missing event timestamp/sequence: state cannot be promoted; mark invalid/incomplete.
- Unknown event type: fail closed.

## 7. Race-safe action gate

Before each action:
1. read latest approval state;
2. verify event sequence is current;
3. verify approval_id and base SHA match current branch;
4. verify not revoked/stale/expired;
5. verify action is in permitted_actions;
6. perform the action;
7. record action receipt linked to approval_id and event sequence.

If the state store or receipt verifier is unavailable, do not perform the action. No cached "approved" flag may bypass this check.

## 8. Recovery and owner reconfirmation

After stale/revoked/expired state:
- preserve existing branch/evidence;
- stop new commands/edits;
- do not force reset or delete branch;
- re-fetch current main and relevant blobs;
- prepare a new package version if baseline/scope changed;
- obtain a new approval_id and explicit decision;
- create a fresh branch only after new preflight.

If the owner only wants to continue research, remain in documentation mode.

## 9. Current state

- No approval event exists.
- No state machine or receipt validator exists.
- No branch, test run or implementation exists.
- G1-A remains PENDING OWNER APPROVAL.

## 10. Next batch

**Batch 500 — D-01 G1-A Approval/Revocation Model-Checking Coverage and Invariant Proof Matrix.**

- Convert AI-01–AI-15 and EV-01–EV-18 into a transition coverage matrix.
- Define state reachability, forbidden transitions and event-order equivalence classes.
- Specify a finite exhaustive test strategy for the small approval state machine.
- Ensure no model-checking dependency is needed for the bounded state space.
- Documentation-only; no implementation, validator, approval, branch or test execution.

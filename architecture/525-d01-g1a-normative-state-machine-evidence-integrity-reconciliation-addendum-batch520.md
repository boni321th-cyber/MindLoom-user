# D-01 G1-A Normative State-Machine and Evidence-Integrity Reconciliation Addendum — Batch 520

**Document ID:** MINDLOOM-ARCH-525  
**Research batch:** 520  
**Status:** IN_RESEARCH / DRAFT — normative reconciliation addendum; no model or implementation created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–524  
**Authority:** This addendum is the normative interpretation of the D-01 G1-A design where earlier explanatory documents are incomplete or ambiguous. It does not grant approval.

---

## 1. Purpose and precedence

This addendum resolves C-01–C-15 from Batch 519. It does not silently rewrite earlier documents. Where a previous document is less precise or appears to conflict, apply this addendum until a later reviewed version explicitly supersedes it.

Normative words:
- MUST / MUST NOT: required safety property;
- SHOULD / SHOULD NOT: default design, deviation requires documented rationale;
- MAY: optional behavior.

No code, schema, database, model checker, token, branch, test, approval event or deployment is created by this addendum.

## 2. Approval authorization state machine

### 2.1 State domain

For one approval_id:
- NO_APPROVAL;
- APPROVED_STAGE;
- REJECTED;
- EXPIRED;
- STALE;
- REVOKED;
- INVALID.

### 2.2 Restrictive-state order

Effective projection uses this order:

`INVALID > REVOKED > STALE > EXPIRED > REJECTED > APPROVED_STAGE > NO_APPROVAL`

Meaning:
- INVALID is a fail-closed integrity/ordering state, not an owner decision.
- REVOKED means explicit owner revocation.
- STALE means a bound baseline/scope/policy input changed.
- EXPIRED means the approval validity period ended.
- REJECTED means owner rejection.
- APPROVED_STAGE is active only when all freshness/scope/expiry gates still pass.
- NO_APPROVAL means no valid approval event exists.

The state projection MUST be monotonic in restrictiveness for a given approval_id. New evidence may move the projection toward a more restrictive state; it MUST NOT move it toward a less restrictive state.

### 2.3 Event folding

- Events are ordered by the accepted per-stream sequence, not wall-clock timestamp alone.
- Same event_id and same canonical payload returns the original outcome without a second transition.
- Same event_id with a different payload is a conflict and moves the stream to INVALID.
- Lower-sequence or ambiguous events are retained as rejected/late evidence but cannot roll back the projection.
- A new approval_id is a separate stream and is the only way to obtain new authority after terminal invalidation.
- A fresh approval_id MUST bind a new/current baseline and exact scope; it cannot inherit the old stream's authority.

### 2.4 State transition completeness

The transition oracle MUST define an explicit outcome for every state/event/guard combination. In particular:
- REJECTED followed by REVOKE becomes REVOKED;
- EXPIRED followed by REVOKE becomes REVOKED;
- STALE followed by REVOKE becomes REVOKED;
- any non-INVALID state followed by a proven integrity/sequence conflict becomes INVALID;
- replayed APPROVE after any restrictive state does not restore APPROVED_STAGE;
- unknown/unorderable events fail closed.

No implicit default branch may allow an action.

## 3. Model-checking state domains and bounds

### 3.1 Core quotient model

Batch 501's 1,088,640 upper bound remains valid only for its nine-field quotient key:

`K_core = (A,O,B,T,R,Q,I,D,V)`

where A=7, O=8, B=3, T=3, R=4, Q=6, I=3, D=6, V=5.

`7 × 8 × 3 × 3 × 4 × 6 × 3 × 6 × 5 = 1,088,640`

This bound is not a full durable event-ledger model.

### 3.2 Bounded event-ID ledger submodel

A separate bounded replay submodel uses two symbolic event-ID slots. Each slot has:
- ABSENT;
- SEEN_DIGEST_A;
- SEEN_DIGEST_B.

The two-slot ledger has:

`3² = 9`

abstract configurations.

A conservative composed upper bound is:

`1,088,640 × 9 = 9,797,760`

With the existing 20 event classes, the coarse upper bound is:

`9,797,760 × 20 = 195,955,200`

These are finite design bounds before legal-state constraints/reachability, not measured state counts and not executed model-checking results.

### 3.3 Bound limitations

- The two-ID ledger proves only bounded replay equivalence for the selected symbolic identities.
- It does not prove uniqueness for an unbounded event stream.
- Durable uniqueness is separately enforced by the database unique constraint and concurrent transaction tests.
- Any increase in symbolic event IDs, digest classes, event kinds or state domains requires a new bound and coverage review.
- A truncated exploration is INCOMPLETE, never PASS.

## 4. Normative event identity and persistence contract

### 4.1 Global event identity

The logical event_id MUST be globally unique across approval streams. Reuse under another approval_id is a conflict.

The persistence layer MUST enforce UNIQUE(event_id). It MUST also enforce UNIQUE(approval_id, stream_sequence).

### 4.2 State version and fencing epoch

- state_version increments for every accepted approval projection change.
- fencing_epoch increments when previously admitted but not yet dispatched authority must be invalidated: REJECTED, EXPIRED, STALE, REVOKED or INVALID.
- Both counters are monotonic within one approval_id.
- A new approval_id starts independent counters.
- Every worker state write and dispatch gate checks the current fencing epoch and lease token.

### 4.3 Atomicity

Event insert, approval projection update, state_version change, fencing_epoch change and cancellation of undispatched action intents MUST be one database transaction.

Action admission and action-intent insertion MUST be one transaction guarded by current approval state/version/epoch. A concurrent revocation and admission must serialize so that:
- if revocation commits first, admission fails;
- if admission commits first, the intent is authorized-at-admission but remains cancellable/fenceable before dispatch.

## 5. Normative event hash envelope

The event hash MUST be computed from a canonical structured envelope containing:
- schema_id;
- schema_version;
- hash_algorithm_id;
- canonicalization_id;
- approval_id;
- stage_id;
- stream_sequence;
- event_id;
- event_type;
- canonical_payload_digest;
- previous_event_digest.

Procedure:
1. validate event against its exact schema;
2. construct the structured envelope;
3. canonicalize with the pinned canonicalization scheme;
4. compute H(domain_separator || 0x00 || canonical_envelope_bytes);
5. store the algorithm/canonicalization IDs and resulting event digest.

Do not concatenate variable-length raw fields without canonical structure/length boundaries. A digest is not a signature or proof of actor identity.

## 6. Separate lifecycle state domains

These state domains MUST remain separate:

### 6.1 Readiness
- NOT_READY;
- READY_FOR_INDEPENDENT_REVIEW;
- REVIEW_IN_PROGRESS;
- REVIEW_BLOCKED;
- READY_FOR_OWNER_DECISION;
- OWNER_REJECTED.

### 6.2 Authorization
- NO_APPROVAL;
- APPROVED_STAGE;
- REJECTED;
- EXPIRED;
- STALE;
- REVOKED;
- INVALID.

### 6.3 Operational stage
- IDLE;
- PREFLIGHT_RUNNING;
- PREFLIGHT_PASSED;
- ACTION_RUNNING;
- TEST_RUNNING;
- REVIEW_PENDING;
- STAGE_ACCEPTED;
- STOPPED.

### 6.4 Local outbox
- PENDING;
- CLAIMED;
- DISPATCHED;
- COMPLETED;
- CANCELLED;
- UNKNOWN.

### 6.5 Remote operation
- NOT_SENT;
- DISPATCH_INTENT;
- SENT_UNKNOWN;
- REMOTE_ACCEPTED;
- REMOTE_RUNNING;
- REMOTE_SUCCEEDED;
- REMOTE_FAILED;
- REMOTE_CANCEL_REQUESTED;
- REMOTE_CANCELLED;
- RECONCILIATION_REQUIRED;
- HISTORICAL_ONLY.

No field or enum may be overloaded across these domains. For example, local CANCELLED does not imply remote REMOTE_CANCELLED.

## 7. Baseline freshness and external-provider race

### 7.1 What is guaranteed

- Every action intent binds to an immutable expected commit SHA and scope digest.
- The exact branch ref is read before action admission and immediately before dispatch.
- A branch movement detected before dispatch prevents dispatch.
- After branch creation, the exact ref and target SHA are read back before any follow-on file edit or test action.
- Any drift stops follow-on work and marks the action/snapshot stale or historical as appropriate.
- No force update is allowed to "repair" the branch.

### 7.2 What is not guaranteed

A local database transaction cannot atomically lock GitHub's branch ref. If GitHub's create-reference operation does not expose a conditional "create only if source ref still equals SHA" precondition, the branch may move between the last GET and the create-reference request.

The architecture MUST NOT claim this race is eliminated. If it occurs:
- preserve the branch side effect and provider receipt;
- classify the snapshot/action as stale if it no longer matches policy;
- stop all follow-on edits/tests;
- require a new owner decision for any further action.

If strict no-stale-branch creation is a release requirement, implementation is blocked until a provider-supported atomic precondition is proven.

## 8. Evidence and graph status separation

Three different precedence systems remain separate:

1. **Authorization projection precedence:** INVALID > REVOKED > STALE > EXPIRED > REJECTED > APPROVED_STAGE > NO_APPROVAL.
2. **Evidence verification finding precedence:** integrity → schema → provenance → authorization → completeness → redaction/access → policy version.
3. **Graph report status precedence:** FAIL → STALE → CONFLICT → INCOMPLETE → NOT_EVALUATED → PASS.

Package readiness is a strict conjunction:
- evidence report is PASS;
- graph report is PASS;
- cross-source invariants pass;
- independent review accepts exact package/graph/report digests;
- current owner approval exists for the exact package/scope where an action is requested.

A report PASS never implies OWNER_APPROVED.

## 9. Retention and append-only evidence correction

- Immutable event history MUST NOT be edited to correct a mistake.
- Corrections append a new correction event/artifact with a link to the original.
- Approved retention purge is a separate governed operation and requires a purge receipt.
- If a retained event must be purged, a tombstone/retention event or independently trusted checkpoint must preserve the fact that a sequence position was intentionally removed under policy.
- Hash chains MUST NOT be silently recomputed after deletion.
- Legal hold blocks routine purge.
- Retention duration remains an owner/security/legal policy decision.

## 10. Normative package lifecycle

1. READY_FOR_OWNER_DECISION — no authority.
2. Explicit OWNER_APPROVED event bound to exact package/manifest/graph/report digests and scope.
3. Approval projection becomes APPROVED_STAGE only after replay/freshness/expiry/scope checks.
4. Fresh preflight verifies immutable baseline and scope.
5. Atomic action admission commits intent with state_version/fencing_epoch.
6. Worker claim and final gate verify current authorization and lease.
7. Exact provider ref read immediately before dispatch.
8. Remote operation reconciled independently.
9. Revocation/drift/expiry fences undispatched work and requests cancellation for in-flight work.
10. Test evidence is bound to exact workflow/ref/SHA/run attempt.
11. Evidence and provenance graph are verified.
12. Independent review accepts exact digests.
13. STAGE_ACCEPTED is recorded only after post-work review.
14. No G1-B/C, PR, merge or deployment authority is inferred.

## 11. Required follow-up addenda

Before implementation, the following must be added to the master plan and verified against this addendum:
- complete transition table and bounded model for authorization + event dedupe;
- canonical event hash envelope schema;
- explicit dual state model for local outbox and remote operation;
- baseline/ref race acceptance or a proven provider conditional mechanism;
- purge/tombstone/checkpoint retention policy;
- exact provider/DB/credential configuration evidence.

## 12. Acceptance criteria

- [ ] C-01–C-15 from Batch 519 are represented in this normative addendum.
- [ ] Authorization state order and monotonic event fold are explicit.
- [ ] Core quotient bound and bounded event-ledger bound are distinct.
- [ ] Global event_id uniqueness is normative.
- [ ] Hash envelope is canonical and unambiguous.
- [ ] Readiness, authorization, operational, outbox and remote states are separate.
- [ ] Baseline/provider race limitation is explicit and has a stop rule.
- [ ] Evidence, graph and authorization precedence systems are separate.
- [ ] Retention purge cannot silently rewrite the event chain.
- [ ] No implementation, approval, branch, test, PR, merge or deployment occurs.

## 13. Current state

- Documentation-only normative reconciliation addendum.
- No model, schema, database, verifier, adapter, token, test, approval event, branch, PR, merge or deployment created.
- G1-A remains PENDING OWNER APPROVAL.
- The package remains NOT READY FOR IMPLEMENTATION until the follow-up gates in Section 11 are closed.

## 14. Next batch

**Batch 521 — D-01 G1-A Complete Authorization Transition Table, Event-Deduplication Model and Counterexample Catalogue.**

- Expand every authorization state/event/guard combination into an exhaustive transition table.
- Define bounded two-ID event ledger transitions and prove the 9-state ledger abstraction.
- Generate the full positive/negative transition coverage matrix and minimal counterexample catalogue.
- Reconcile the model against AI-01–AI-15 and EV-01–EV-18.
- Documentation-only; no model checker, implementation, test or approval is created.

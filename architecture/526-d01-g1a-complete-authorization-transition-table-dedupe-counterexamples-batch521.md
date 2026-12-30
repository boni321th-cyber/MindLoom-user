# D-01 G1-A Complete Authorization Transition Table, Event-Deduplication Model and Counterexample Catalogue — Batch 521

**Document ID:** MINDLOOM-ARCH-526  
**Research batch:** 521  
**Status:** IN_RESEARCH / DRAFT — exhaustive transition and bounded dedupe specification; no model checker executed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–525  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 520 established the normative authorization state order and separated the bounded event-ID ledger from the core quotient model. This batch expands those rules into a complete authorization transition contract and a finite two-ID deduplication model.

The purpose is to remove "skeleton table" ambiguity before implementation. Every authorization state/event/guard combination must have one explicit outcome. The bounded dedupe model tests equality, replay, conflicting reuse and capacity exhaustion without pretending to prove an unbounded database uniqueness property.

No model checker, transition oracle, fixture, test or approval was executed/created.

## 2. Authorization state domain

| State | Rank | Meaning | May authorize? |
|---|---:|---|---:|
| NO_APPROVAL | 0 | no accepted approval | no |
| APPROVED_STAGE | 1 | exact current approval, subject to fresh gates | yes |
| REJECTED | 2 | owner rejected this approval_id | no |
| EXPIRED | 3 | expiry reached | no |
| STALE | 4 | baseline/scope/policy binding changed | no |
| REVOKED | 5 | owner revoked this approval_id | no |
| INVALID | 6 | integrity, sequence or event-identity conflict | no |

The rank is the restrictive projection order. Higher rank is more restrictive. A transition may increase rank or remain unchanged; it may never decrease rank for the same approval_id.

## 3. Event classes

### 3.1 Authorization-changing events

- VALID_APPROVE;
- OWNER_REJECT;
- OWNER_REVOKE;
- EXPIRY_TICK;
- BASELINE_DRIFT;
- INTEGRITY_CONFLICT.

### 3.2 Operational events

- PREFLIGHT_START;
- PREFLIGHT_PASS;
- PREFLIGHT_FAIL;
- BRANCH_CREATE_REQUEST;
- APPROVED_EDIT_REQUEST;
- TEST_START;
- TEST_PASS;
- TEST_FAIL;
- REVIEW_ACCEPT;
- REVIEW_REJECT;
- OUT_OF_SCOPE_ACTION.

Operational events do not increase authorization. They may change the separate operational state only when the authorization and action gates pass.

### 3.3 Delivery/order events

- DUPLICATE_IDENTICAL;
- DUPLICATE_CONFLICT;
- DELAYED_OLDER_EVENT;
- UNKNOWN_OR_UNORDERABLE_EVENT;
- LEDGER_CAPACITY_EXCEEDED.

## 4. Complete authorization transition table

### 4.1 Authorization-changing events

| Current state | VALID_APPROVE | OWNER_REJECT | OWNER_REVOKE | EXPIRY_TICK | BASELINE_DRIFT | INTEGRITY_CONFLICT |
|---|---|---|---|---|---|---|
| NO_APPROVAL | APPROVED_STAGE only if exact scope/current baseline/not expired; otherwise STALE or EXPIRED | REJECTED | REVOKED | NO_APPROVAL unless a prior accepted approval exists; expired approval event resolves to EXPIRED | NO_APPROVAL; preflight blocked | INVALID |
| APPROVED_STAGE | APPROVED_STAGE only as duplicate-free same-stream event; second approval attempt is INVALID | REJECTED | REVOKED | EXPIRED when expiry reached | STALE | INVALID |
| REJECTED | REJECTED; same ID cannot be reapproved | REJECTED | REVOKED | EXPIRED | STALE | INVALID |
| EXPIRED | EXPIRED | EXPIRED | REVOKED | EXPIRED | STALE | INVALID |
| STALE | STALE | STALE | REVOKED | STALE | STALE | INVALID |
| REVOKED | REVOKED | REVOKED | REVOKED | REVOKED | REVOKED | INVALID |
| INVALID | INVALID | INVALID | INVALID | INVALID | INVALID | INVALID |

Notes:
- A new approval_id is required for reconfirmation.
- An approval event received after its expiry cannot create current authority. It resolves to EXPIRED.
- A second approval event for an already approved approval_id is not an extension or replacement; it is a conflict unless the event is an identical duplicate with the same event_id/payload.
- If baseline drift is observed while NO_APPROVAL, the authorization state remains NO_APPROVAL; the readiness/preflight state records the baseline failure.
- Once INVALID, no later event repairs that approval_id. A new approval_id and fresh package are required.

### 4.2 Delivery/order events

| Current state | DUPLICATE_IDENTICAL | DUPLICATE_CONFLICT | DELAYED_OLDER_EVENT | UNKNOWN_OR_UNORDERABLE_EVENT | LEDGER_CAPACITY_EXCEEDED |
|---|---|---|---|---|---|
| NO_APPROVAL | unchanged | INVALID | unchanged projection; record rejected delivery | INVALID | INVALID for model completeness; production verifier returns INCOMPLETE/out-of-model |
| APPROVED_STAGE | unchanged | INVALID | unchanged projection; no rollback | INVALID | INVALID for model completeness; production verifier returns INCOMPLETE/out-of-model |
| REJECTED | unchanged | INVALID | unchanged | INVALID | INVALID/INCOMPLETE |
| EXPIRED | unchanged | INVALID | unchanged | INVALID | INVALID/INCOMPLETE |
| STALE | unchanged | INVALID | unchanged | INVALID | INVALID/INCOMPLETE |
| REVOKED | unchanged | INVALID | unchanged | INVALID | INVALID/INCOMPLETE |
| INVALID | unchanged | INVALID | INVALID | INVALID | INVALID |

The event receipt is retained for audit. A rejected/delayed event does not become an accepted authorization transition.

### 4.3 Operational events

For every authorization state:
- if state is not APPROVED_STAGE, every action-start request returns NO_AUTHORITY and does not create an action intent;
- if state is APPROVED_STAGE, an operational action can proceed only after fresh baseline, expiry, scope, state_version and fencing_epoch checks;
- REVIEW_ACCEPT may move the operational state to STAGE_ACCEPTED only after current approval, complete evidence, valid test receipts and independent review;
- REVIEW_REJECT moves operational state to STOPPED/REVIEW_BLOCKED and never creates authority;
- OUT_OF_SCOPE_ACTION is always rejected and never changes authorization.

## 5. Bounded two-ID deduplication ledger

### 5.1 Slot state

Each symbolic event-ID slot has one of:
- ABSENT;
- SEEN_DIGEST_A;
- SEEN_DIGEST_B.

Digest A and B are symbolic unequal payload digests. Their actual values are never generated or stored in the model.

Two slots produce exactly:

`3 × 3 = 9`

ledger configurations.

### 5.2 Input identity

Each event input carries:
- symbolic_id: ID_1 or ID_2;
- payload_class: DIGEST_A or DIGEST_B;
- sequence_relation: NEWER, EQUAL, OLDER, MISSING or AMBIGUOUS;
- event_type from the finite event alphabet.

### 5.3 Ledger transition rules

- Slot ABSENT + new event: store its payload class; then evaluate event sequence and transition guards.
- Slot SEEN_DIGEST_A + same ID/DIGEST_A: DUPLICATE_IDENTICAL; no second transition.
- Slot SEEN_DIGEST_A + same ID/DIGEST_B: DUPLICATE_CONFLICT; approval state becomes INVALID.
- Slot SEEN_DIGEST_B + same ID/DIGEST_B: DUPLICATE_IDENTICAL.
- Slot SEEN_DIGEST_B + same ID/DIGEST_A: DUPLICATE_CONFLICT; approval state becomes INVALID.
- Event for the other ABSENT slot: store it independently.
- Third distinct event ID when both slots are occupied: LEDGER_CAPACITY_EXCEEDED. The bounded model returns OUT_OF_MODEL/INCOMPLETE; it must not evict an old ID and pretend full replay coverage.
- Lower sequence with a previously unseen ID is recorded as a rejected delivery and cannot change authorization projection.
- Equal sequence with a different event ID is a sequence conflict and transitions to INVALID.
- Missing or ambiguous sequence is fail-closed and transitions to INVALID unless it is an exact duplicate already proven by event identity.

### 5.4 What this proves and does not prove

The nine-state ledger proves bounded behavior for two symbolic IDs and two unequal payload classes. It does not prove arbitrary-length event-ID storage uniqueness. Production correctness still requires:
- global UNIQUE(event_id);
- atomic event insert/projection update;
- concurrent duplicate/conflict database tests;
- durable append and recovery tests.

## 6. Composed model bound

Batch 520's conservative composed state bound:

`1,088,640 × 9 = 9,797,760`

The 20 event classes yield:

`9,797,760 × 20 = 195,955,200`

These are upper bounds before legal-state constraints and reachability. They are not run results. The model must report actual reachable states, transitions, maximum queue size, and frontier exhaustion when eventually executed.

## 7. Transition coverage matrix

Required dimensions:
- 7 authorization states;
- 6 authorization-changing events;
- 5 delivery/order events;
- 16 operational events;
- 9 dedupe-ledger configurations;
- 5 sequence relations;
- 2 symbolic event IDs;
- 2 payload digest classes;
- 15 AI invariants from Batch 500;
- 18 EV sequences from Batch 499.

Every combination is either:
- RESOLVED_TRANSITION;
- REJECTED_NOOP;
- INVALID;
- OUT_OF_MODEL/INCOMPLETE.

No combination is silently skipped.

## 8. Counterexample catalogue

| ID | Trace | Expected invariant/finding |
|---|---|---|
| CE01 | NO_APPROVAL → VALID_APPROVE → OWNER_REVOKE → VALID_APPROVE | AI-03; remains REVOKED |
| CE02 | APPROVED_STAGE → EXPIRED → OWNER_REVOKE | remains REVOKED by restrictive order |
| CE03 | APPROVED_STAGE → STALE → OWNER_REJECT | remains STALE |
| CE04 | REJECTED → VALID_APPROVE same approval_id | remains REJECTED |
| CE05 | REVOKED → duplicate identical approval event | remains REVOKED |
| CE06 | ID_1/DIGEST_A → ID_1/DIGEST_A | idempotent duplicate; one transition |
| CE07 | ID_1/DIGEST_A → ID_1/DIGEST_B | INVALID; conflict |
| CE08 | ID_1/DIGEST_A → ID_2/DIGEST_B | two unique IDs; no conflict |
| CE09 | fill ID_1 and ID_2 → ID_3 | LEDGER_CAPACITY_EXCEEDED; INCOMPLETE |
| CE10 | accepted sequence 4 → new event sequence 3 | no rollback; rejected late event |
| CE11 | accepted sequence 4 → different event sequence 4 | INVALID sequence conflict |
| CE12 | APPROVED_STAGE → OUT_OF_SCOPE_ACTION | no action intent |
| CE13 | APPROVED_STAGE → baseline drift → BRANCH_CREATE_REQUEST | no action intent |
| CE14 | APPROVED_STAGE → expiry equality → TEST_START | no action intent |
| CE15 | INVALID → VALID_APPROVE same ID | remains INVALID |
| CE16 | old terminal approval_id → new approval_id VALID_APPROVE | only new stream may become APPROVED_STAGE |

Counterexamples are design traces, not executed model-checker results.

## 9. Reconciliation with prior invariants

- AI-01–AI-15 remain mandatory and are evaluated independently.
- EV-01–EV-18 remain required trace coverage.
- Batch 499 restrictive precedence is implemented by the state fold in Section 4.
- Batch 501 core quotient bound remains valid only under its stated D6 abstraction; the dedupe ledger is now explicitly modeled separately.
- Batch 502 global event_id uniqueness and transaction atomicity are normative.
- Batch 503 remote operation outcome remains separate from authorization and outbox states.
- Batch 520's hash-envelope and lifecycle separation rules remain normative.

## 10. Acceptance criteria

- [ ] Every authorization state/event combination is specified.
- [ ] Every delivery/order state/event combination is specified.
- [ ] Every operational event is denied without current authorization.
- [ ] Restrictive-state monotonicity holds for all transitions.
- [ ] Same-ID/same-payload is idempotent; same-ID/different-payload is INVALID.
- [ ] Two-ID ledger has exactly nine configurations.
- [ ] Third ID does not evict ledger history; bounded model returns INCOMPLETE.
- [ ] Equal-sequence/different-ID conflicts fail closed.
- [ ] Core and composed state bounds are labeled correctly.
- [ ] CE01–CE16 and AI-01–AI-15 / EV-01–EV-18 are represented.
- [ ] No model checker, test, implementation or approval is executed/created.

## 11. Current state

- Documentation-only transition and deduplication specification.
- No model checker, oracle, fixture, test, database or approval event was created/executed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 522 — D-01 G1-A Transition Model Independent Review, State-Bound Recalculation and Formal Verification Readiness Gate.**

- Independently review the 7×event transition table and bounded two-ID ledger.
- Recalculate state and transition bounds from the declared domains.
- Identify abstraction gaps that prevent the model from proving production invariants.
- Define the exact preconditions for future model-checker execution.
- Documentation-only; no model checker, implementation, test or approval is created.

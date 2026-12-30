# D-01 G1-A Transition Model Independent Review, State-Bound Recalculation and Formal Verification Readiness Gate — Batch 522

**Document ID:** MINDLOOM-ARCH-527  
**Research batch:** 522  
**Status:** IN_RESEARCH / DRAFT — independent model review and correction addendum; no model checker executed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–526  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This batch independently checks the transition/event counts and state-bound arithmetic in Batch 521 and reconciles them against Batches 499–501 and 520.

**Review outcome:** the state-bound arithmetic is correct for the declared domains, but Batch 521's event taxonomy contains a counting inconsistency. It lists 6 authorization-changing items, 11 operational events and 5 delivery/order items, which totals 22, while the model bound and prior event alphabet use 20.

The correction is:
- retain 20 input event classes;
- treat INTEGRITY_CONFLICT as a derived guard/finding, not a separate event input;
- treat LEDGER_CAPACITY_EXCEEDED as a derived out-of-model outcome when a third symbolic event ID arrives, not a separate event input;
- correct the operational-event coverage count from 16 to 11;
- keep the 9-state bounded ledger and 9,797,760 conservative composed state bound.

This is a documentation correction. No model checker has been run and no source document is silently rewritten.

## 2. Independent domain recount

### 2.1 Authorization states

| State | Count |
|---|---:|
| NO_APPROVAL | 1 |
| APPROVED_STAGE | 1 |
| REJECTED | 1 |
| EXPIRED | 1 |
| STALE | 1 |
| REVOKED | 1 |
| INVALID | 1 |
| **Total** | **7** |

### 2.2 Operational states

| State | Count |
|---|---:|
| IDLE | 1 |
| PREFLIGHT_RUNNING | 1 |
| PREFLIGHT_PASSED | 1 |
| ACTION_RUNNING | 1 |
| TEST_RUNNING | 1 |
| REVIEW_PENDING | 1 |
| STAGE_ACCEPTED | 1 |
| STOPPED | 1 |
| **Total** | **8** |

### 2.3 Other core domains

| Domain | Values | Count |
|---|---|---:|
| Baseline | MATCH, DRIFTED, UNKNOWN | 3 |
| Time | BEFORE, EXPIRED_NOW, UNKNOWN_TIME | 3 |
| Receipt | NONE, CURRENT, HISTORICAL_ONLY, INVALID | 4 |
| Action class | READ_ONLY_PREFLIGHT, BRANCH_CREATE, APPROVED_FILE_EDIT, APPROVED_TEST, REVIEW_ACCEPT, OUT_OF_SCOPE_ACTION | 6 |
| Approval-ID relation | CURRENT, NEW, OLD_TERMINAL | 3 |
| Delivery equivalence class | NEW_ID, SEEN_SAME, SEEN_CONFLICT, DUPLICATE_LATE, OUT_OF_ORDER, UNKNOWN_IDENTITY | 6 |
| Sequence relation | NEWER, EQUAL, OLDER, MISSING, AMBIGUOUS | 5 |

## 3. Corrected 20-class input event alphabet

### 3.1 Authorization input events — 5

1. VALID_APPROVE
2. OWNER_REJECT
3. OWNER_REVOKE
4. EXPIRY_TICK
5. BASELINE_DRIFT

INTEGRITY_CONFLICT is a derived transition guard/finding. It is raised by conflicting event identity, duplicate sequence or invalid event integrity. It is not a separate input event class.

### 3.2 Operational input events — 11

1. PREFLIGHT_START
2. PREFLIGHT_PASS
3. PREFLIGHT_FAIL
4. BRANCH_CREATE_REQUEST
5. APPROVED_EDIT_REQUEST
6. TEST_START
7. TEST_PASS
8. TEST_FAIL
9. REVIEW_ACCEPT
10. REVIEW_REJECT
11. OUT_OF_SCOPE_ACTION

### 3.3 Delivery/order input events — 4

1. DUPLICATE_IDENTICAL
2. DUPLICATE_CONFLICT
3. DELAYED_OLDER_EVENT
4. UNKNOWN_OR_UNORDERABLE_EVENT

LEDGER_CAPACITY_EXCEEDED is a derived outcome when a third distinct symbolic ID is presented to the two-slot bounded model. It is not a separate input event class.

Therefore:

`5 + 11 + 4 = 20`

The 20-class event alphabet remains consistent with Batches 500 and 501.

## 4. Corrected transition table interpretation

- Batch 521's INTEGRITY_CONFLICT column remains as a derived guard/outcome column in the transition matrix, not an event input.
- Batch 521's LEDGER_CAPACITY_EXCEEDED row remains as a derived model-bound outcome, not an input event.
- The operational-event coverage row is 11/11, not 16/16.
- All 20 input event classes must be enumerated in deterministic order.
- Every event input also carries the bounded symbolic identity, payload class and sequence relation needed for the two-ID dedupe model.

A valid duplicate event is classified before applying the authorization transition. An identical duplicate cannot apply a second approval/revocation transition. A conflicting duplicate produces INVALID through the derived integrity guard.

## 5. State-bound recalculation

Core quotient state:

`7 × 8 × 3 × 3 × 4 × 6 × 3 × 6 × 5 = 1,088,640`

Bounded two-ID ledger:

`3 × 3 = 9`

Conservative composed upper bound:

`1,088,640 × 9 = 9,797,760`

Coarse state/event evaluation upper bound:

`9,797,760 × 20 = 195,955,200`

These values are arithmetically consistent. They remain conservative Cartesian upper bounds, not reachable-state counts or runtime measurements.

### 5.1 Important model limitation

The 6-valued delivery equivalence class and the explicit two-ID ledger are not interchangeable. The delivery class summarizes the current input relation; the ledger stores bounded prior identity/payload state. The combined model must retain both dimensions unless a reviewed bisimulation/equivalence proof demonstrates one can be derived from the other.

The conservative product bound deliberately retains both. Do not remove a dimension merely to reduce the state count.

## 6. Independent transition review findings

| ID | Review point | Result | Required action |
|---|---|---|---|
| IR01 | authorization state cardinality | PASS — 7 | retain |
| IR02 | operational state cardinality | PASS — 8 | retain |
| IR03 | core quotient arithmetic | PASS — 1,088,640 | retain |
| IR04 | two-ID ledger cardinality | PASS — 9 | retain |
| IR05 | composed bound arithmetic | PASS — 9,797,760 | retain |
| IR06 | 20-class event alphabet count | CORRECTED | derived outcomes are not input classes |
| IR07 | operational event count in Batch 521 | CORRECTED | 11, not 16 |
| IR08 | INTEGRITY_CONFLICT classification | CORRECTED | derived guard/finding |
| IR09 | LEDGER_CAPACITY_EXCEEDED classification | CORRECTED | derived out-of-model result |
| IR10 | event identity vs delivery class | OPEN | retain both unless equivalence proof exists |
| IR11 | transition-table totality | NOT EXECUTED | future oracle test |
| IR12 | state graph reachability | NOT EXECUTED | future model-checker run |

## 7. Formal verification readiness gate

A future model-checker run may begin only after:
- complete event/guard table is machine-transcribed and independently reviewed;
- all domain cardinalities are generated from one versioned model specification;
- state-key equality includes every future-relevant field;
- bounded event ledger and delivery relation are modeled separately;
- all 20 input event classes have positive/negative transitions;
- all 15 AI invariants and 18 EV traces are encoded;
- counterexample traces are reproducible;
- explorer implementation is independently tested for state-key collision correctness and queue exhaustion;
- model and transition table digests are frozen.

A successful finite model run proves only the declared finite abstraction. It does not prove the production database's unbounded uniqueness constraint, distributed provider atomicity, owner identity or remote API cancellation semantics.

## 8. Corrective references

This document is a versioned correction to Batch 521's event-count statements:
- Section 3.2's operational list has 11 entries.
- Section 3.3's input delivery list has four entries; ledger capacity is a derived outcome.
- Section 4.1's INTEGRITY_CONFLICT column is a derived guard.
- Section 4.2's LEDGER_CAPACITY_EXCEEDED is a derived outcome.
- Section 7's operational event count is 11.

No earlier artifact is overwritten; this addendum controls interpretation.

## 9. Acceptance criteria

- [ ] 20 input event classes are enumerated exactly.
- [ ] 5 authorization + 11 operational + 4 delivery/order classes reconcile.
- [ ] INTEGRITY_CONFLICT is not counted as an input event.
- [ ] LEDGER_CAPACITY_EXCEEDED is not counted as an input event.
- [ ] State-bound arithmetic is independently recalculated.
- [ ] Core quotient, delivery relation and bounded ledger remain distinct dimensions.
- [ ] The model-checker readiness gate is complete before any future run.
- [ ] No model checker, test, implementation, approval or deployment is executed.

## 10. Current state

- Documentation-only independent model review.
- No model checker, transition oracle, fixture, test, database or approval event created/executed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 11. Next batch

**Batch 523 — D-01 G1-A Transition Oracle Input Schema, Canonical State Key and Model Explorer Proof Obligations.**

- Define the exact typed input/output for the transition oracle.
- Formalize event identity/payload/sequence dimensions without collapsing the bounded ledger.
- Define canonical state serialization and collision-safe equality.
- Specify explorer completeness, termination and counterexample proof receipts.
- Documentation-only; no oracle, explorer or test is created.

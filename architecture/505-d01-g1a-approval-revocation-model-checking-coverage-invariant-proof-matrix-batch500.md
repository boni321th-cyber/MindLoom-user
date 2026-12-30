# D-01 G1-A Approval/Revocation Model-Checking Coverage and Invariant Proof Matrix — Batch 500

**Document ID:** MINDLOOM-ARCH-505  
**Research batch:** 500  
**Status:** IN_RESEARCH / DRAFT — finite-state verification design; no model, validator or tests executed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–504  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

The D-01 approval gate is a small state machine and should be exhaustively checked rather than trusted to a handful of happy-path examples. Batch 499 established 15 transition invariants (AI-01–AI-15) and 18 adversarial event sequences (EV-01–EV-18). This batch converts them into a finite verification model.

The model must establish:

1. **Safety:** no forbidden action can occur without a currently valid approval.
2. **Monotonicity:** an approval_id cannot regain authority after revocation, staleness, expiry or rejection.
3. **Scope confinement:** G1-A authority cannot expand to another stage, file, branch action or deployment.
4. **Evidence integrity:** late or stale receipts remain historical but cannot authorize a transition.
5. **Idempotency:** duplicate delivery does not apply a transition twice.
6. **Determinism:** event order and state projection are deterministic under the specified ordering rules.
7. **Fail-closed behavior:** ambiguous, malformed or unknown events cannot increase authority.

The finite model is a specification and test oracle. It is not an implementation, cryptographic proof, owner-identity proof, or authorization to begin G1-A.

## 2. Model boundary and assumptions

### 2.1 In scope

- One G1-A approval_id at a time, with separate IDs for reconfirmation.
- Approval, rejection, revocation, expiry and baseline-staleness events.
- Preflight, branch creation request, permitted action request, test start/completion and review acceptance.
- Event identity, event sequence, source baseline binding and downstream receipt linkage.
- Duplicate, delayed, missing, conflicting and out-of-order event delivery.
- The exact G1-A scope: two approved target files and the action allowlist defined by the frozen approval package.

### 2.2 Out of scope

- Identity-provider authentication and proof that the approver is the repository owner.
- Cryptographic signature validation and key custody.
- Distributed consensus or Byzantine fault tolerance.
- Concurrent approvals across multiple repositories.
- General workflow engine semantics.
- G1-B, G1-C, PR creation, merge, deployment or production release.
- Actual branch creation, test execution or source changes.

These exclusions must not be inferred as safe. They are simply not proven by this finite model.

### 2.3 Environmental assumptions

The model may assume only that:
- the event log is append-only at the abstraction boundary;
- a stable approval_id and event_id can be represented as finite symbolic identities;
- a source baseline is represented by a finite equality token in the model;
- the clock comparison is reduced to BEFORE_EXPIRY / AT_OR_AFTER_EXPIRY / UNKNOWN;
- each action gate reads the latest accepted state before allowing an action.

If any assumption is not true in the eventual implementation, the model must be expanded.

## 3. Finite state model

### 3.1 Authorization state

| State | Meaning | Can authorize new action? |
|---|---|---:|
| NO_APPROVAL | No valid approval event exists | no |
| APPROVED_STAGE | Valid approval for exact G1-A scope | yes, subject to all gates |
| REJECTED | Owner explicitly rejected this approval | no |
| EXPIRED | Approval validity period ended | no |
| STALE | Bound source/workflow/dependency baseline changed | no |
| REVOKED | Owner revoked approval | no |
| INVALID | Event log or approval data is malformed/conflicting/unorderable | no |

For a given approval_id, terminal restrictive states are monotonic. No event transitions a terminal restrictive state back to APPROVED_STAGE.

### 3.2 Operational state

Authorization state is separate from action lifecycle:

| Operational state | Meaning |
|---|---|
| IDLE | no gated action in progress |
| PREFLIGHT_RUNNING | read-only baseline/scope checks running |
| PREFLIGHT_PASSED | baseline and scope checks passed |
| ACTION_RUNNING | an explicitly permitted action started |
| TEST_RUNNING | approved test action is running |
| REVIEW_PENDING | evidence is ready for owner/reviewer decision |
| STAGE_ACCEPTED | G1-A stage accepted under current approval |
| STOPPED | current approval no longer authorizes continuation |

An operational state never grants authorization. Every transition that begins or accepts an action must independently check authorization state.

### 3.3 Baseline state

| Symbol | Meaning |
|---|---|
| MATCH | current main/source/test/workflow/dependency baseline matches approval |
| DRIFTED | any bound baseline item differs |
| UNKNOWN | one or more baseline items cannot be checked |

Only MATCH can pass preflight or authorize a new gated action. DRIFTED maps authorization to STALE. UNKNOWN maps to INVALID or STOPPED, never to an allow decision.

### 3.4 Time state

| Symbol | Meaning |
|---|---|
| BEFORE | trusted current time is strictly before expiry |
| EXPIRED_NOW | current time is equal to or after expiry |
| UNKNOWN_TIME | time source unavailable or comparison ambiguous |

At expiry equality, approval is expired. UNKNOWN_TIME fails closed.

## 4. State vector

A bounded model state is:

`S = (A, O, B, T, E, R, Q)`

Where:
- A = authorization state;
- O = operational state;
- B = baseline state;
- T = time partition;
- E = event-log abstraction (bounded sequence of event classes and IDs);
- R = receipt validity class;
- Q = permitted action class.

Receipt validity R:
- NONE;
- CURRENT;
- HISTORICAL_ONLY;
- INVALID.

Action class Q:
- READ_ONLY_PREFLIGHT;
- BRANCH_CREATE;
- APPROVED_FILE_EDIT;
- APPROVED_TEST;
- REVIEW_ACCEPT;
- OUT_OF_SCOPE_ACTION.

The model uses symbolic finite domains, not real SHA values, tokens, timestamps or owner identities.

## 5. Transition relation

### 5.1 Authorization transitions

| Current state | Event/condition | Next state | Rule |
|---|---|---|---|
| NO_APPROVAL | valid owner approval for exact scope/current baseline | APPROVED_STAGE | explicit approval required |
| NO_APPROVAL | reject event | REJECTED | rejection is terminal for ID |
| APPROVED_STAGE | owner revoke | REVOKED | terminal |
| APPROVED_STAGE | baseline drift | STALE | terminal |
| APPROVED_STAGE | expiry reached | EXPIRED | terminal |
| APPROVED_STAGE | owner rejection | REJECTED | terminal |
| any restrictive terminal | duplicate same event | unchanged | idempotent |
| any restrictive terminal | replay earlier approval | unchanged | no resurrection |
| any state | conflicting same event_id payload | INVALID | conflict |
| any state | unknown/unorderable event | INVALID or more restrictive state | fail closed |
| terminal old ID | fresh approval under new ID/current baseline | old ID unchanged; new ID starts NO_APPROVAL then may become APPROVED_STAGE | no state transfer |

A new approval_id is a new state machine instance. It does not rewrite the old approval history.

### 5.2 Operational transitions

- IDLE → PREFLIGHT_RUNNING only after latest approval/baseline/time checks.
- PREFLIGHT_RUNNING → PREFLIGHT_PASSED only if checks return MATCH + BEFORE + APPROVED_STAGE.
- PREFLIGHT_RUNNING → STOPPED on revoke, stale, expiry, invalid event or unknown result.
- PREFLIGHT_PASSED → ACTION_RUNNING only after a fresh per-action gate.
- ACTION_RUNNING → TEST_RUNNING only if the action is an approved test action and approval remains current.
- TEST_RUNNING → REVIEW_PENDING only when a test receipt is complete and bound to the same approval/baseline.
- REVIEW_PENDING → STAGE_ACCEPTED only after current approval, current baseline, valid receipt and owner/reviewer acceptance.
- Any active operational state → STOPPED if authorization becomes restrictive or baseline/time cannot be verified.
- STAGE_ACCEPTED is historical for G1-A only; it grants no G1-B authority.

### 5.3 Atomic action-gate abstraction

The model treats the authorization recheck and action start as one atomic transition. If implementation cannot make that atomic across its state store and action executor, the implementation must introduce a reservation/lease or equivalent compare-and-swap protocol and model that race separately.

Do not model "check approval, wait, then start action" as safe by assumption.

## 6. Invariant proof matrix

| Invariant | Formal safety statement | States/transitions inspected | Required counterexample search |
|---|---|---|---|
| AI-01 | BRANCH_CREATE implies A=APPROVED_STAGE, B=MATCH, T=BEFORE, exact scope | branch request | branch request before approval / after revoke |
| AI-02 | every gated action has a fresh authorization check | all action transitions | cached approval used after state change |
| AI-03 | once REVOKED, same approval_id never becomes APPROVED_STAGE | all future transitions | replay/late approval after revoke |
| AI-04 | once STALE, same approval_id cannot authorize | baseline transitions | source drift then old test receipt |
| AI-05 | once EXPIRED, same approval_id cannot authorize | time transitions | expiry equality and delayed action |
| AI-06 | reconfirmation uses new approval_id and fresh baseline | new approval flow | old ID reused with changed baseline |
| AI-07 | test success does not override restrictive authorization | test completion | test passes after revoke/expiry |
| AI-08 | invalidated downstream receipts cannot satisfy stage acceptance | receipt/review | old receipt replayed after drift |
| AI-09 | same event_id + same payload changes state at most once | event ingestion | duplicate approve/revoke |
| AI-10 | same event_id + different payload causes conflict | event ingestion | event ID collision |
| AI-11 | accepted event sequence never moves backward | ordering | delayed lower-sequence event |
| AI-12 | authorized file set is subset of exact G1-A allowlist | all action transitions | path traversal, extra path, wildcard |
| AI-13 | no G1-B/C, PR, merge or deploy action is authorized | action gate | action class escalation |
| AI-14 | unknown/unorderable input cannot increase authority | all event transitions | unknown event, equal ambiguous order |
| AI-15 | historical receipts persist but are not current authorization | receipt projection | delete/rewrite history or reuse invalidated receipt |

The model checker/test harness must report each invariant independently. A single aggregate PASS is insufficient if one invariant was not evaluated.

## 7. Reachability and forbidden-state checks

### 7.1 Reachable states

Expected reachable combinations include:
- NO_APPROVAL + IDLE;
- APPROVED_STAGE + IDLE;
- APPROVED_STAGE + PREFLIGHT_RUNNING;
- APPROVED_STAGE + PREFLIGHT_PASSED;
- APPROVED_STAGE + ACTION_RUNNING;
- APPROVED_STAGE + TEST_RUNNING;
- APPROVED_STAGE + REVIEW_PENDING;
- APPROVED_STAGE + STAGE_ACCEPTED;
- REJECTED/EXPIRED/STALE/REVOKED/INVALID + STOPPED.

### 7.2 Forbidden states

The following must be unreachable:
- REVOKED + ACTION_RUNNING after revocation has been accepted;
- STALE + PREFLIGHT_PASSED;
- EXPIRED + new action start;
- INVALID + any action start;
- STAGE_ACCEPTED with invalid/historical-only receipt;
- STAGE_ACCEPTED with baseline DRIFTED or UNKNOWN;
- APPROVED_STAGE with an action outside the allowlist;
- old approval_id transitioning from REVOKED/STALE/EXPIRED/REJECTED to APPROVED_STAGE;
- any G1-A state authorizing G1-B/C or deploy;
- a duplicate event causing two action receipts;
- a missing/unknown event sequence increasing authorization.

If revocation arrives while an action is already running, the state becomes restrictive and the process must request cancellation. The model must distinguish "action was started before revocation" from "action was started after revocation." An action already executing cannot be retroactively un-started; its receipt is historical and cannot authorize further work.

## 8. Event-order equivalence classes

Exhaustive permutation of arbitrary event payloads is unnecessary. Events are partitioned into equivalence classes that have identical transition effects.

### 8.1 Approval lifecycle classes
- valid approval;
- rejection;
- revocation;
- expiry;
- baseline drift;
- malformed/conflicting event;
- duplicate identical event;
- duplicate conflicting event.

### 8.2 Operational classes
- preflight start/pass/fail;
- permitted action start/completion;
- test start/pass/fail;
- review accept/reject;
- out-of-scope action request.

### 8.3 Ordering classes
- event before action gate;
- event concurrent with gate (must be serialized/atomic);
- event after action start but before completion;
- event after completion but before receipt acceptance;
- event after stage acceptance;
- duplicate delivery;
- delayed lower sequence;
- missing sequence;
- equal/ambiguous timestamp.

For every pair of events declared independent, test both orders and verify identical semantic projection. For dependent events, assert the specified restrictive precedence.

## 9. Bounded exhaustive verification strategy

### 9.1 No third-party model checker required for the initial state space

A small pure transition function can be exhaustively explored using:
- finite enum domains;
- deterministic event alphabet;
- bounded event traces;
- state deduplication by canonical tuple;
- invariant checks after every transition;
- counterexample trace retention.

This avoids adding a dependency before the state-space size and need are measured.

### 9.2 State exploration

1. Enumerate every initial state permitted by the model.
2. Enumerate each event class from each reachable state.
3. Apply the pure transition function.
4. Verify transition determinism.
5. Check all invariants on the next state and transition edge.
6. Add unseen states to a work queue.
7. Continue until no new states are discovered or the explicit bound is reached.
8. Report unexplored frontier as INCOMPLETE, never PASS.

### 9.3 Bounded trace lengths

Initial required trace bounds:
- length 0: initial-state invariants;
- length 1: each event class;
- length 2: every ordered pair of event classes;
- length 3: every critical race triple;
- length 4: duplicate/replay/reconfirm and test-after-revoke sequences;
- longer traces: reachable-state exploration until fixed point, not only a fixed trace length.

A fixed length-4 test alone is not sufficient if a new state can still be reached at length 5.

### 9.4 State-space reduction

Safe reductions:
- collapse concrete approval IDs into CURRENT_ID / NEW_ID / OLD_TERMINAL_ID;
- collapse source hashes into MATCH / DRIFTED;
- collapse time into BEFORE / EXPIRED_NOW / UNKNOWN;
- collapse receipt details into CURRENT / HISTORICAL_ONLY / INVALID;
- retain event identity distinction for duplicate/conflicting event checks.

Unsafe reductions:
- merging REVOKED, STALE and EXPIRED into one state before checking their distinct causes;
- removing event order;
- ignoring action-in-progress state;
- treating all duplicate events as identical without payload comparison;
- omitting approval_id identity during reconfirmation;
- ignoring exact action/path class.

## 10. Required transition coverage

| Coverage dimension | Required |
|---|---:|
| Authorization states entered | 7/7 |
| Operational states entered | 8/8 |
| Baseline partitions | 3/3 |
| Time partitions | 3/3 |
| Receipt classes | 4/4 |
| Action classes | 6/6 |
| AI invariants evaluated | 15/15 |
| EV sequences represented | 18/18 |
| Duplicate delivery variants | identical + conflicting |
| Event ordering | before / concurrent / after |
| Reconfirmation | new ID + fresh baseline |
| Scope escalation | file + action + stage |
| Failure paths | missing / unknown / malformed / unavailable |

Coverage is a conjunction, not an average. Any missing required cell means NOT COMPLETE.

## 11. Counterexample format

Every failed invariant must emit:
- invariant_id;
- minimal counterexample event sequence;
- initial state;
- transition sequence;
- first violating transition;
- final state;
- expected restrictive behavior;
- model version and transition-rule digest.

Counterexample minimization may remove events only if the violation remains. Do not remove a revocation or baseline-drift event merely to shorten the trace if it is causal.

## 12. Determinism and event ordering rules

- Prefer a monotonic server-assigned sequence within one approval stream.
- Wall-clock timestamps are for expiry and audit display, not the sole event-order authority.
- Equal or missing sequence values are ambiguous and fail closed.
- Same event_id/same payload is idempotent.
- Same event_id/different payload is a conflict.
- A lower-sequence late event is retained as history but cannot reverse the projected state.
- If independent events commute, their final semantic state projection must be equal.
- If they do not commute, the ordering rule must be explicit and tested.

## 13. Model validation and proof limitations

The finite explorer itself needs validation:
- transition table reviewed independently against Batch 499;
- each AI invariant has a positive witness and a violation-seeking negative trace;
- each EV sequence is encoded;
- state key includes every field that can affect future behavior;
- state deduplication cannot merge states with different future transition possibilities;
- transition function is pure and deterministic;
- unknown event class fails closed;
- explorer reports frontier exhaustion and counts;
- counterexample traces are reproducible.

This establishes exhaustive coverage only for the finite abstraction and modeled transition rules. It does not prove correctness of a future distributed implementation, owner identity, event-store durability, or atomicity unless those components are included in the model.

## 14. Acceptance criteria

- [ ] AI-01–AI-15 each have a separate invariant check.
- [ ] EV-01–EV-18 each have an explicit trace encoding.
- [ ] All seven authorization states are reachable or explicitly proven unreachable.
- [ ] All operational states are reached or their preconditions are proven impossible.
- [ ] Forbidden states are unreachable.
- [ ] Event duplicate/conflict/out-of-order cases are covered.
- [ ] Reconfirmation requires a new approval_id.
- [ ] Revocation during an in-flight action produces STOPPED/cancellation request and invalidates future use.
- [ ] Expiry equality and unknown time fail closed.
- [ ] Scope and action escalation are rejected.
- [ ] Independent event-order permutations are checked for commutativity.
- [ ] Explorer terminates at fixed point or reports INCOMPLETE.
- [ ] Counterexample traces are minimal and reproducible.
- [ ] No implementation, approval, branch, test execution or source edit occurs as part of this research batch.

## 15. Current state

- This is a documentation-only finite-state verification design.
- No model checker or transition explorer has been implemented or executed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No source/test edits, branch creation, PR, merge or deployment are authorized.

## 16. Next batch

**Batch 501 — D-01 G1-A Model-Checking Test Oracle, Counterexample Minimization and State-Space Bound.**

- Define the exact pure transition oracle interface and canonical state key.
- Derive finite upper bounds for states/transitions/traces from the enum domains.
- Specify counterexample minimization and reproducibility guarantees.
- Define oracle self-tests and independent transition-table review.
- Documentation-only; no implementation, approval, branch or test execution.

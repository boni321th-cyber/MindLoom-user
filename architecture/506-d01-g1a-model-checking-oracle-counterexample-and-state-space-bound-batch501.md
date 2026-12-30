# D-01 G1-A Model-Checking Test Oracle, Counterexample Minimization and State-Space Bound — Batch 501

**Document ID:** MINDLOOM-ARCH-506  
**Research batch:** 501  
**Status:** IN_RESEARCH / DRAFT — oracle and finite-bound specification; no executable model created or run  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–505  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 500 defines the finite-state approval/revocation model. This batch specifies the test oracle that a future implementation must satisfy, the canonical state identity required for correct graph exploration, and a defensible upper bound for the finite abstraction.

Key decision: the initial checker should be a small pure transition oracle with a deterministic breadth-first state explorer. It must not rely on random simulation as a substitute for exhaustive reachability. A third-party model checker is not required for the first bounded model, but the transition specification should remain portable to TLA+/TLC if the state space or concurrency model later justifies it.

The upper bound is deliberately explicit. It is not a measured reachable-state count, a performance benchmark or evidence that the checker has run.

## 2. Oracle contract

The future oracle is a pure function:

`step(state, event) -> (next_state, findings, action_effect)`

Requirements:
- no I/O, network, database, clock reads, environment reads or filesystem access;
- no mutation of the input state;
- deterministic output for identical canonical inputs;
- all event fields validated before transition;
- unknown event classes fail closed;
- findings are stable codes and ordered deterministically;
- action_effect is descriptive only; the model checker never executes a branch, edit, test or deployment;
- state transition and findings are returned together, so a rejected event cannot silently mutate state.

### 2.1 Input envelope

| Field | Type/domain | Rule |
|---|---|---|
| model_version | fixed finite enum | must match checker version |
| approval_id_class | CURRENT / NEW / OLD_TERMINAL | symbolic only |
| event_id_class | NEW_ID / SEEN_SAME / SEEN_CONFLICT | bounded identity abstraction |
| event_kind | one of 20 event classes | unknown is INVALID |
| sequence_relation | NEWER / EQUAL / OLDER / MISSING / AMBIGUOUS | never compare arbitrary integers in the finite model |
| baseline_observation | MATCH / DRIFTED / UNKNOWN | no real hash in model state |
| time_observation | BEFORE / EXPIRED_NOW / UNKNOWN_TIME | expiry equality is expired |
| payload_class | VALID / MALFORMED / SCOPE_MISMATCH | exact allowlist is abstracted |
| current_state | canonical state tuple | validated against domain constraints |

### 2.2 Output envelope

| Field | Meaning |
|---|---|
| next_state | canonical immutable state |
| findings | zero or more ordered finding codes |
| transition_class | exact named transition or REJECTED_NOOP |
| action_effect | NONE / START_ALLOWED / CANCEL_REQUESTED / HISTORICAL_ONLY |
| state_changed | boolean |
| event_record_effect | APPEND / IDEMPOTENT_DUPLICATE / CONFLICT_RECORD |
| oracle_version | fixed version |
| transition_digest | digest of the versioned transition table |

The oracle does not return a boolean "approved" flag detached from the state. Callers must inspect the full authorization and operational state.

## 3. Canonical state key

A canonical state key includes every field that can change future transitions:

`K = (A, O, B, T, R, Q, I, D, V)`

Where:
- A: authorization state (7 values);
- O: operational state (8 values);
- B: baseline state (3 values);
- T: time state (3 values);
- R: receipt validity (4 values);
- Q: action class (6 values);
- I: approval-ID relation (3 values);
- D: event-delivery class (6 values);
- V: sequence relation (5 values).

No field may be omitted merely because it is "usually" implied by another field. If two states have different future transition possibilities, their keys must differ.

### 3.1 Approval-ID relation

- CURRENT: event belongs to the active approval_id represented by the state.
- NEW: event is for a distinct new approval_id; it may create a separate model instance only through the explicit reconfirmation transition.
- OLD_TERMINAL: event targets an earlier approval_id already terminal.

The real identifier is never included in model fixtures; only the relation class is used.

### 3.2 Event-delivery class

- NEW_ID: previously unseen event identifier.
- SEEN_SAME: same event identifier and same canonical payload.
- SEEN_CONFLICT: same event identifier but different payload.
- DUPLICATE_LATE: identical prior event delivered after a later sequence.
- OUT_OF_ORDER: lower sequence delivered after a higher accepted sequence.
- UNKNOWN_IDENTITY: event identity cannot be verified.

The bounded model tracks a finite representative event-ID history. This is sufficient for the defined duplicate/replay equivalence classes, but not a proof about an unbounded distributed event store.

### 3.3 Sequence relation

- NEWER: strictly greater than last accepted sequence;
- EQUAL: same sequence;
- OLDER: lower sequence;
- MISSING: absent;
- AMBIGUOUS: conflicting or incomparable.

Sequence numbers are abstracted into relations; the model does not enumerate unbounded integers.

## 4. Explicit state-space bound

The primary state tuple has the following raw Cartesian bound:

[
7 	imes 8 	imes 3 	imes 3 	imes 4 	imes 6 = 12{,}096
]

Adding approval-ID relation, event-delivery class and sequence relation:

[
12{,}096 	imes 3 	imes 6 	imes 5 = 1{,}088{,}640
]

Therefore the **raw abstract state-key upper bound is 1,088,640 states** before applying legal-state constraints and reachability.

The event alphabet contains exactly 20 classes:

1. VALID_APPROVE
2. OWNER_REJECT
3. OWNER_REVOKE
4. EXPIRY_TICK
5. BASELINE_DRIFT
6. PREFLIGHT_START
7. PREFLIGHT_PASS
8. PREFLIGHT_FAIL
9. BRANCH_CREATE_REQUEST
10. APPROVED_EDIT_REQUEST
11. TEST_START
12. TEST_PASS
13. TEST_FAIL
14. REVIEW_ACCEPT
15. REVIEW_REJECT
16. OUT_OF_SCOPE_ACTION
17. DUPLICATE_IDENTICAL
18. DUPLICATE_CONFLICT
19. DELAYED_OLDER_EVENT
20. UNKNOWN_OR_UNORDERABLE_EVENT

A coarse upper bound on state/event transition evaluations is:

[
1{,}088{,}640 	imes 20 = 21{,}772{,}800
]

This is a conservative Cartesian bound, not the number of legal transitions. Most combinations are invalid or unreachable. The actual reachable state and edge counts must be measured only after the oracle exists and the model has been independently reviewed.

### 4.1 Why the event log is not an unbounded sequence in the key

An unbounded event list would make the state space infinite. The finite model stores only the abstract information that affects future transition behavior: event-ID identity relation, sequence relation, current approval identity relation and receipt class.

The eventual durable event log is a separate implementation concern. Its storage, ordering, uniqueness and atomic append properties need their own persistence/concurrency design and verification.

### 4.2 Bound integrity

The bound is valid only while all domains remain unchanged. Any new authorization state, operational state, action class, delivery class, sequence relation or event kind requires:
- a versioned model update;
- recalculation of the Cartesian bound;
- updated transition coverage;
- rerunning exhaustive exploration;
- review of state-key completeness.

No silently-added enum value is permitted.

## 5. State validity constraints

The oracle rejects impossible combinations before transition:
- NO_APPROVAL cannot have a CURRENT receipt;
- REVOKED/STALE/EXPIRED/REJECTED/INVALID cannot authorize a new action;
- PREFLIGHT_PASSED requires APPROVED_STAGE + MATCH + BEFORE;
- ACTION_RUNNING and TEST_RUNNING require a currently permitted action;
- STAGE_ACCEPTED requires a CURRENT receipt and current baseline at acceptance time;
- HISTORICAL_ONLY receipt cannot satisfy stage acceptance;
- OUT_OF_SCOPE_ACTION never becomes START_ALLOWED;
- OLD_TERMINAL approval identity cannot create authority;
- UNKNOWN_TIME or UNKNOWN baseline cannot authorize;
- REVOKED/STALE/EXPIRED cannot transition to APPROVED_STAGE under the same ID.

Invalid state input returns INVALID_STATE and does not attempt best-effort repair.

## 6. Transition oracle table

The implementation must encode one transition row per (current-state class, event class, guard result) combination.

| Guard | Event | State effect | Action effect |
|---|---|---|---|
| current approval valid | VALID_APPROVE | NO_APPROVAL → APPROVED_STAGE | NONE |
| already approved | OWNER_REJECT | → REJECTED | CANCEL_REQUESTED if active |
| already approved | OWNER_REVOKE | → REVOKED | CANCEL_REQUESTED if active |
| already approved | EXPIRY_TICK / EXPIRED_NOW | → EXPIRED | CANCEL_REQUESTED if active |
| already approved | BASELINE_DRIFT | → STALE | CANCEL_REQUESTED if active |
| APPROVED + MATCH + BEFORE | PREFLIGHT_START | operational → PREFLIGHT_RUNNING | NONE |
| PREFLIGHT_RUNNING + fresh gates pass | PREFLIGHT_PASS | → PREFLIGHT_PASSED | NONE |
| PREFLIGHT_RUNNING + failed/unknown gate | PREFLIGHT_FAIL | → STOPPED | NONE |
| fresh per-action gate passes | approved action request | → ACTION_RUNNING | START_ALLOWED |
| fresh per-action gate passes | TEST_START | → TEST_RUNNING | START_ALLOWED |
| test completes under current approval | TEST_PASS / TEST_FAIL | → REVIEW_PENDING or STOPPED per result | NONE |
| receipt and current gates valid | REVIEW_ACCEPT | → STAGE_ACCEPTED | NONE |
| any state | out-of-scope action | unchanged restrictive state | NONE |
| same event ID and same payload | duplicate | no-op | NONE |
| same event ID, changed payload | conflict | → INVALID / conflict | NONE |
| old/missing/ambiguous sequence | delayed/unknown event | no authority increase | NONE |

This table is a skeleton. The final oracle must expand it to cover every legal state/event pair and explicitly return REJECTED_NOOP for all unlisted combinations. No implicit default transition is allowed.

## 7. Oracle self-tests

Before the explorer is trusted, test the oracle independently:

### 7.1 Determinism
- same state + same event yields byte-identical canonical output;
- event-field order does not affect semantic result;
- finding order is stable;
- no wall-clock or random data appears in output.

### 7.2 Purity
- input state remains unchanged;
- repeated calls produce same output;
- no external I/O;
- no mutation of shared global state;
- no dependence on environment variables.

### 7.3 Domain validation
- each enum value accepted;
- unknown enum rejected;
- missing field rejected;
- extra field rejected unless schema explicitly allows it;
- invalid state tuple rejected before transition.

### 7.4 Transition table totality
- every state/event combination maps to exactly one transition outcome;
- overlapping guards are rejected during table validation;
- no missing combination falls through to an allow path;
- every action-start outcome has a named authorization guard.

### 7.5 Metamorphic properties
- duplicating an identical event leaves semantic state unchanged;
- changing payload under same event ID produces conflict;
- appending a lower sequence cannot roll state backward;
- replacing MATCH with DRIFTED cannot increase authority;
- replacing BEFORE with EXPIRED_NOW cannot increase authority;
- replacing a permitted action with OUT_OF_SCOPE_ACTION cannot produce START_ALLOWED;
- terminal restrictive states remain restrictive under all event classes except a distinct new approval instance.

## 8. Explorer algorithm and correctness conditions

Use breadth-first search over canonical state keys:
1. Validate the model definition and initial states.
2. Insert canonical initial states into a FIFO queue and visited set.
3. Dequeue a state.
4. Check every invariant before expanding it.
5. Enumerate the 20 event classes in fixed order.
6. Call the pure oracle.
7. Validate next-state domain and canonical encoding.
8. Record predecessor state and event for counterexample reconstruction.
9. Insert unseen next states.
10. Stop only when the queue is empty.

If a configured state/edge/time budget is reached before queue exhaustion, report INCOMPLETE with the remaining frontier. Never report PASS from a truncated exploration.

The visited set must use full canonical state equality, not only a truncated hash. A hash may accelerate lookup, but equality must resolve collisions.

## 9. Counterexample minimization

### 9.1 First-failure trace

For a safety invariant, retain the shortest trace discovered by BFS to the first violating state. If multiple traces have equal length, choose lexicographically by:
1. event class order;
2. canonical event payload;
3. canonical state key.

### 9.2 Delta minimization

A second minimization pass may remove events only if:
- the same invariant still fails;
- the same failure class remains;
- all required preconditions remain satisfied;
- the resulting trace is replayable from an initial state.

Do not minimize away the causal revocation, expiry, baseline drift or conflicting event.

### 9.3 Reproducibility receipt

Each counterexample contains:
- model_version;
- transition_table_digest;
- initial_state_key;
- ordered event list;
- state key after every transition;
- invariant_id;
- first violating transition index;
- minimization method/version;
- deterministic trace digest.

The trace digest identifies the evidence; it is not a digital signature.

## 10. Independent transition-table review

Two reviews are required before the oracle is used as a release gate:
- Reviewer A independently translates Batch 499 invariants/events into a transition table.
- Reviewer B compares the oracle table to A's independent table and records every disagreement.
- Any disagreement remains unresolved until adjudicated; the implementation's own table cannot be its only source of truth.
- Positive and negative traces are manually derived for each invariant.
- The finite abstraction and every domain cardinality are signed off as a reviewed design artifact, not as owner approval.

## 11. Model-checker portability decision

Initial implementation recommendation:
- write the oracle and BFS explorer in the project's existing test/runtime language;
- avoid a new dependency until measured state counts justify one;
- keep transition definitions declarative and independent from application code;
- keep the state key and event alphabet language-neutral.

If later moved to TLA+/TLC:
- preserve the same finite domains and transition relation;
- check safety invariants over the full reachable state graph;
- use TLC's explicit-state exploration and counterexample traces;
- do not claim unbounded-system proof from a bounded instance.

TLA+ references:
- Leslie Lamport, *TLA+ Tools* — TLC is an explicit-state model checker for safety/liveness: https://lamport.org/tla/tools.html
- TLA+ By Example, *What is TLC?* — systematic reachable-state exploration and invariant checks: https://learning.tlapl.us/intro/platform/
- Yu, Manolios and Lamport, *Model Checking TLA+ Specifications* — finite-state model checking and state-space constraints: https://lamport.azurewebsites.net/pubs/yuanyu-model-checking.pdf
- Learn TLA+, *Handling Unbound Models* — unbounded state spaces do not terminate; finite bounds must be explicit: https://www.learntla.com/topics/unbound-models.html

## 12. Acceptance criteria

- [ ] Oracle interface is pure and deterministic.
- [ ] Canonical state key includes all future-relevant fields.
- [ ] All domain cardinalities are explicit and versioned.
- [ ] Raw abstract state bound equals 1,088,640 under the defined domains.
- [ ] Event alphabet contains exactly 20 classes.
- [ ] Coarse transition-evaluation bound equals 21,772,800.
- [ ] Legal-state constraints are checked separately from the raw Cartesian bound.
- [ ] Every state/event pair has exactly one explicit outcome.
- [ ] Unknown and malformed events fail closed.
- [ ] Explorer uses full state equality and fixed event ordering.
- [ ] Queue exhaustion is required for PASS.
- [ ] Truncation returns INCOMPLETE.
- [ ] Counterexamples are shortest, deterministic and replayable.
- [ ] Independent transition-table review is complete before use as a release gate.
- [ ] No implementation, model, test execution, approval, branch, source edit or deployment is performed by this research batch.

## 13. Current state

- Batch 501 is a documentation-only design.
- No oracle, explorer or TLA+ model has been implemented or executed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch creation, source/test edit, PR, merge or deployment is authorized.

## 14. Next batch

**Batch 502 — D-01 G1-A Persistence/Concurrency Semantics for Approval Events and Atomic Action Gates.**

- Define durable append-only event-log semantics and idempotency keys.
- Specify transaction/CAS boundaries for approval recheck and action start.
- Analyze revocation races against branch creation, edits and test execution.
- Define recovery after process crash, duplicate delivery and partial action completion.
- Documentation-only; no persistence implementation, branch, test execution or source changes.

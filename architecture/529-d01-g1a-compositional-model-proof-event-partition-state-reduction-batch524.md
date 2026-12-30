# D-01 G1-A Compositional Model Proof Obligations, Event-Partition Completeness and State-Space Reduction Review — Batch 524

**Document ID:** MINDLOOM-ARCH-529  
**Research batch:** 524  
**Status:** IN_RESEARCH / DRAFT — compositional proof and reduction design; no model checker executed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–528  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 523 defines the oracle input schema, canonical state key and a compositional verification approach. This batch specifies the proof obligations required before separate automata can safely be checked independently and combined.

Compositional checking is valid only when:
- each component's assumptions about other components are explicit;
- the composition interface is complete;
- all cross-component invariants are proved;
- event partitions cover every allowed input without overlap;
- state reduction preserves all properties being checked.

The model must not use symmetry or state constraints merely to make the state count smaller. Any reduction requires an equivalence argument and a replayable comparison against the unreduced bounded model.

## 2. Component automata

### 2.1 Components

| Component | State | Responsibility |
|---|---|---|
| A — Authorization | NO_APPROVAL / APPROVED_STAGE / REJECTED / EXPIRED / STALE / REVOKED / INVALID | current permission projection |
| D — Delivery | NEW_ID / SEEN_SAME / SEEN_CONFLICT / DUPLICATE_LATE / OUT_OF_ORDER / UNKNOWN_IDENTITY | event delivery classification |
| E — Event ledger | two symbolic ID slots, 9 states | bounded event ID/payload memory |
| O — Operational | IDLE / PREFLIGHT_RUNNING / PREFLIGHT_PASSED / ACTION_RUNNING / TEST_RUNNING / REVIEW_PENDING / STAGE_ACCEPTED / STOPPED | workflow lifecycle |
| X — Outbox | PENDING / CLAIMED / DISPATCHED / COMPLETED / CANCELLED / UNKNOWN | local action intent lifecycle |
| R — Remote | NOT_SENT / DISPATCH_INTENT / SENT_UNKNOWN / REMOTE_ACCEPTED / REMOTE_RUNNING / REMOTE_SUCCEEDED / REMOTE_FAILED / REMOTE_CANCEL_REQUESTED / REMOTE_CANCELLED / RECONCILIATION_REQUIRED / HISTORICAL_ONLY | provider-side outcome knowledge |
| B — Baseline | MATCH / DRIFTED / UNKNOWN | immutable snapshot freshness relation |
| T — Time | BEFORE / EXPIRED_NOW / UNKNOWN_TIME | expiry partition |
| C — Context | approval-ID relation, action class, receipt class, state_version/fencing_epoch abstraction | cross-component binding |

The global state is the product of these component states plus the canonical context fields.

## 3. Assume-guarantee contracts

Each component is checked against a declared interface contract.

### 3.1 Authorization component A

Assumes:
- event identity and sequence have been classified by D/E;
- baseline/time observations are supplied as finite trusted partitions.

Guarantees:
- restrictive state monotonicity;
- only a valid exact approval can produce APPROVED_STAGE;
- restrictive terminal states never regain authority under the same approval_id;
- authorization never changes due to a test result or remote success.

### 3.2 Delivery/ledger components D/E

Assume:
- event IDs and payload digests are mapped into the bounded symbolic domains;
- accepted sequence relation is available.

Guarantee:
- identical duplicate never applies a transition twice;
- same ID/different digest produces INVALID;
- older/equal-conflicting/unknown sequence never increases authority;
- capacity overflow is OUT_OF_MODEL/INCOMPLETE, not silent eviction.

### 3.3 Operational component O

Assumes:
- current authorization, baseline, time and scope guard are available.

Guarantees:
- no action-start transition when authorization is not APPROVED_STAGE;
- no stage acceptance with missing/stale/invalid receipt;
- post-work STAGE_ACCEPTED grants no next-stage authority.

### 3.4 Outbox component X

Assumes:
- action admission transaction committed with approval state_version/fencing_epoch;
- worker lease and action identity are valid.

Guarantees:
- only one valid worker owns a claim at a time;
- cancelled or stale-epoch intents cannot dispatch;
- UNKNOWN cannot be reopened with a new request key without reconciliation.

### 3.5 Remote component R

Assumes:
- dispatch and provider identity evidence are supplied;
- provider state is authoritative only when read back.

Guarantees:
- timeout never means failure;
- cancellation request is not cancellation confirmation;
- late success after invalidation becomes HISTORICAL_ONLY;
- remote result never changes authorization to APPROVED_STAGE.

## 4. Cross-component glue invariants

- GLUE01: O enters ACTION_RUNNING only if A=APPROVED_STAGE, B=MATCH, T=BEFORE and scope is exact.
- GLUE02: every action admission stores the current A state_version and fencing_epoch.
- GLUE03: X can be created only from a committed action admission.
- GLUE04: X dispatch requires current A state/epoch and a valid worker lease.
- GLUE05: A restrictive transition increments fencing_epoch and invalidates all undispatched X intents.
- GLUE06: R state is not inferred from X status.
- GLUE07: R success after A becomes restrictive maps to HISTORICAL_ONLY.
- GLUE08: D/E duplicate classification occurs before A transition.
- GLUE09: O REVIEW_ACCEPT requires current A, current B/T, current receipt and independent review.
- GLUE10: O STAGE_ACCEPTED cannot authorize G1-B/C, PR, merge or deployment.
- GLUE11: state_version and fencing_epoch are monotonic within one approval_id.
- GLUE12: new approval_id cannot inherit A, D, E, X or R authority from an old stream.

If any glue invariant cannot be proved from the component contracts, the composition is NOT PROVEN.

## 5. Event-partition completeness

### 5.1 Base event-kind partition

The 20 input event kinds are partitioned into:
- 5 authorization events;
- 11 operational events;
- 4 delivery/order events.

Derived outcomes INTEGRITY_CONFLICT and LEDGER_CAPACITY_EXCEEDED are not input event kinds.

### 5.2 Parameter applicability

Each event kind has a schema-defined parameter set:
- event identity fields are required for all persisted events;
- payload digest class is required for duplicate/conflict classification;
- sequence relation is required for ordering-sensitive events;
- approval-ID relation is required for approval-scoped events;
- baseline observation is required for baseline-sensitive events;
- time observation is required for expiry-sensitive events;
- action class and scope relation are required for action requests.

No event kind may accept unrecognized parameter combinations.

### 5.3 Partition proof

For each event kind:
1. enumerate all valid parameter equivalence classes;
2. enumerate all invalid/missing/extra-field classes;
3. prove valid classes are pairwise disjoint;
4. prove their union equals the declared valid input domain;
5. map each class to exactly one transition outcome;
6. map all invalid classes to a fail-closed outcome.

Coverage is not complete if any valid input is unclassified or any input maps to two transition branches.

## 6. State-space reduction policy

### 6.1 Safe abstractions already declared

- concrete commit SHAs → MATCH / DRIFTED / UNKNOWN;
- concrete time values → BEFORE / EXPIRED_NOW / UNKNOWN_TIME;
- concrete receipt bytes → NONE / CURRENT / HISTORICAL_ONLY / INVALID;
- concrete event payload digests → DIGEST_A / DIGEST_B for equality/inequality tests;
- concrete approval IDs → CURRENT / NEW / OLD_TERMINAL.

Each abstraction must preserve the predicates used by the transition rules.

### 6.2 Optional symmetry reduction

The two event-ID slots may be symmetric only if:
- renaming ID_1 ↔ ID_2 consistently renames every input and state reference;
- no rule gives one symbolic ID a special semantic role;
- transition results are equivariant under the renaming;
- counterexample traces can be mapped back to the unreduced model;
- reduced and unreduced models produce identical invariant outcomes on the bounded domain.

Do not apply symmetry reduction until these conditions are formally checked. The default model keeps all nine ledger configurations.

### 6.3 Forbidden reductions

Never:
- merge REJECTED, EXPIRED, STALE, REVOKED and INVALID into one state before checking their distinct precedence;
- discard event order or event identity;
- remove the in-flight operational state;
- merge local outbox and remote outcome states;
- merge CURRENT and HISTORICAL_ONLY receipts;
- remove approval-ID relation;
- evict old event IDs from the bounded ledger without returning OUT_OF_MODEL;
- prune states solely because they violate an invariant;
- use a depth limit and report exhaustive PASS.

## 7. When compositional checking is sufficient

Compositional checking is sufficient only if:
- every component transition is deterministic;
- each component's assumptions are guaranteed by another component or by the environment contract;
- all shared variables and cross-component effects are explicit;
- all glue invariants hold for every composed transition;
- the event partition is complete;
- the composition result matches the combined transition on a bounded cross-product sample that covers every interface equivalence class.

A full combined model is mandatory if:
- a component reads hidden state from another component;
- an event can update two components outside the declared interface;
- state reduction changes future transition enablement;
- a glue invariant cannot be proved;
- component checks pass individually but a composed trace violates an invariant.

## 8. Model-checking execution preconditions

Before any future model checker run:
- transition table is versioned and frozen;
- event input schema and partitions are complete;
- canonical state key is collision-safe;
- bounded ledger behavior is explicit;
- all 15 AI invariants and 18 EV sequences are encoded;
- glue invariants GLUE01–GLUE12 are encoded;
- reduction policy is reviewed;
- state/edge/time budgets are declared from measured capacity;
- model and configuration digests are recorded;
- independent reviewers approve the model specification.

A run that omits a component, glue invariant or input partition is NOT_EVALUATED, not PASS.

## 9. Findings

- CMP001 — component assumption has no corresponding guarantee.
- CMP002 — glue invariant missing.
- CMP003 — event partition has a gap.
- CMP004 — event partitions overlap.
- CMP005 — valid input maps to multiple transitions.
- CMP006 — valid input has no transition.
- CMP007 — state reduction changes future transition enablement.
- CMP008 — symmetry mapping cannot reconstruct original trace.
- CMP009 — local and remote state incorrectly merged.
- CMP010 — event ledger capacity exceeded without OUT_OF_MODEL.
- CMP011 — component checks pass but composition fails.
- CMP012 — model run omits a required invariant/component.
- CMP013 — state pruning hides an invariant violation.
- CMP014 — model checker reports PASS before frontier exhaustion.

## 10. Acceptance criteria

- [ ] A/D/E/O/X/R/B/T/C component contracts are explicit.
- [ ] GLUE01–GLUE12 are independently proved.
- [ ] All 20 event kinds have complete disjoint parameter partitions.
- [ ] Invalid input partitions fail closed.
- [ ] Safe reductions preserve all checked properties.
- [ ] Symmetry reduction remains disabled unless formally justified.
- [ ] Compositional proof has a defined fallback to full combined model.
- [ ] All model-checking preconditions are met before any future execution.
- [ ] No model checker, oracle, test or implementation is created/executed.

## 11. Current state

- Documentation-only compositional proof and reduction review.
- No model checker or implementation has been run/created.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 525 — D-01 G1-A Provider Baseline Conditionality, Branch-Creation Race and External Action Safety Decision.**

- Research exact provider-side conditional capabilities for branch/ref creation and baseline freshness.
- Determine whether a strict create-only-if-main-still-equals-SHA guarantee is available.
- If not, formalize the residual race acceptance criteria and hard stop before follow-on edits.
- Define branch ownership/provenance and no-force-update behavior.
- Documentation-only; no branch, API request, source edit or deployment is created.

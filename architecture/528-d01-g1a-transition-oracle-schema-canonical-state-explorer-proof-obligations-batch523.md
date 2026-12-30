# D-01 G1-A Transition Oracle Input Schema, Canonical State Key and Model Explorer Proof Obligations — Batch 523

**Document ID:** MINDLOOM-ARCH-528  
**Research batch:** 523  
**Status:** IN_RESEARCH / DRAFT — oracle/explorer contract; no executable model created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–527  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This batch specifies the exact conceptual interface for the future approval transition oracle and the canonical state representation required by an exhaustive explorer.

The critical distinction is between:
- the **20 event-kind classes**;
- the finite parameters carried by each event (symbolic event ID, payload digest class, sequence relation and approval-ID relation);
- the **state** retained across transitions (authorization, operation, baseline/time, receipt/action, event-delivery class and bounded event ledger).

The 195,955,200 figure from Batch 522 is a coarse state × event-kind count. It is not the complete upper bound for all parameterized event inputs. The actual transition relation must preserve all relevant input distinctions and use compositional/equivalence-class verification rather than pretending the 20 event names alone describe every input.

No oracle, explorer, model, test or approval was created or executed.

## 2. Oracle interface

Conceptual pure function:

`step(current_state, event_input) -> transition_result`

It MUST:
- be deterministic and side-effect free;
- validate the full state and event envelope before evaluating guards;
- return exactly one transition outcome;
- preserve all findings, including secondary findings;
- never call clocks, providers, databases, queues, filesystems or application code;
- never perform branch creation, source edit, test execution or cancellation;
- reject unknown fields/enum values unless explicitly versioned;
- return OUT_OF_MODEL/INCOMPLETE if the bounded symbolic model cannot represent the input.

### 2.1 Event input schema

Required:
- event_kind: one of the 20 canonical event-kind classes;
- approval_id_relation: CURRENT / NEW / OLD_TERMINAL;
- sequence_relation: NEWER / EQUAL / OLDER / MISSING / AMBIGUOUS.

Conditional fields:
- event_id_slot: ID_1 / ID_2 for events that carry event identity;
- payload_digest_class: DIGEST_A / DIGEST_B for identity-bearing events;
- baseline_observation: MATCH / DRIFTED / UNKNOWN for baseline-sensitive events;
- time_observation: BEFORE / EXPIRED_NOW / UNKNOWN_TIME for expiry-sensitive events;
- action_class: one of the six approved action classes for action requests;
- scope_relation: EXACT / MISMATCH for scope-sensitive events.

The schema MUST declare which conditional fields are required for each event_kind. Irrelevant fields are rejected, not silently ignored.

### 2.2 Transition result schema

Required:
- next_state;
- transition_code;
- authorization_effect;
- operational_effect;
- outbox_effect;
- remote_effect;
- event_ledger_effect;
- findings;
- state_changed;
- model_version;
- transition_rule_digest.

Effects are descriptive enum values only. They do not execute any external action.

## 3. Canonical state model

The canonical state must retain:

### 3.1 Core quotient fields
- authorization_state A (7);
- operational_state O (8);
- baseline_state B (3);
- time_state T (3);
- receipt_state R (4);
- action_class Q (6);
- approval_id_relation I (3);
- delivery_equivalence D (6);
- sequence_relation V (5).

### 3.2 Bounded event ledger
Two symbolic event-ID slots, each:
- ABSENT;
- SEEN_DIGEST_A;
- SEEN_DIGEST_B.

Ledger state E has 9 configurations.

### 3.3 State key

`K = (A,O,B,T,R,Q,I,D,V,E)`

The canonical state key MUST include every value that can change future transitions. A field may be removed only after a separate equivalence/bisimulation proof demonstrates that it is derivable and cannot alter future behavior.

The canonical serializer:
- uses a fixed schema version;
- emits fields in one declared order;
- uses explicit enum identifiers;
- distinguishes missing from null;
- uses fixed integer representation;
- excludes volatile host/time metadata;
- is tested for insertion-order independence.

## 4. State cardinality and event-input cardinality

### 4.1 State upper bound

Core quotient:

`7 × 8 × 3 × 3 × 4 × 6 × 3 × 6 × 5 = 1,088,640`

Add two-slot ledger:

`1,088,640 × 9 = 9,797,760`

This is the conservative raw state-key upper bound before legal-state constraints/reachability.

### 4.2 Parameterized event inputs

The event-kind enum has 20 values. Identity-bearing events additionally distinguish:
- 2 symbolic event-ID slots;
- 2 payload digest classes;
- 5 sequence relations;
- 3 approval-ID relations.

A deliberately coarse full Cartesian envelope would therefore be:

`20 × 2 × 2 × 5 × 3 = 1,200`

parameterized input combinations per state, before event-specific required-field constraints.

A naive full product upper bound would be:

`9,797,760 × 1,200 = 11,757,312,000`

This is a deliberately loose upper bound, not the recommended exploration strategy and not a measured result.

### 4.3 Required event-specific partitioning

The oracle schema must restrict parameters by event kind:
- duplicate events require event_id_slot, payload_digest_class and sequence_relation;
- approval/rejection/revocation events require approval_id_relation and sequence_relation;
- baseline drift requires baseline_observation;
- expiry tick requires time_observation;
- operational action events require action_class, scope_relation and current baseline/time guards;
- unrelated fields are not enumerated.

The model checker should explore the reduced event-specific transition relation. It MUST NOT remove a parameter dimension if that dimension can change the transition outcome.

## 5. Compositional verification strategy

To avoid exploring the full Cartesian input product blindly, verify these components separately and then check their composition:

1. **Authorization automaton:** 7 authorization states × authorization-changing events and derived integrity guards.
2. **Delivery automaton:** event delivery class D and sequence relation V.
3. **Two-ID ledger automaton:** 9 ledger configurations × symbolic ID/payload inputs.
4. **Operational automaton:** 8 operational states × 11 operational events, guarded by current authorization/baseline/time/scope.
5. **Outbox/remote automata:** local outbox state and remote outcome state remain orthogonal.
6. **Composition contract:** prove the combined transition result equals the product of component transitions for every allowed event input.

The composition proof must show that no component silently changes another component's state outside the declared effect interface.

If composition cannot be proven, the model must be checked as a combined state machine or reported INCOMPLETE.

## 6. Model explorer contract

A future explorer must:
- enumerate all legal initial states;
- use canonical state equality, not hash-only identity;
- traverse every event-specific allowed input in deterministic order;
- validate transition determinism;
- verify all invariants after every transition;
- retain predecessor state and event for counterexample reconstruction;
- stop only when the work queue is empty;
- report frontier, state count, edge count, maximum queue size and rejected/out-of-model inputs;
- mark any resource-bounded or interrupted run INCOMPLETE;
- compare the semantic state graph/digest across repeat runs.

### 6.1 Hash collision safety

A hash may accelerate state lookup, but full canonical state bytes/equality MUST resolve collisions. A truncated hash alone cannot establish state identity.

### 6.2 Termination and completeness

A PASS requires:
- finite domains validated;
- no hidden unbounded sequence/map/list;
- all reachable states exhausted;
- all event-specific input partitions enumerated;
- no unsupported event input;
- no frontier remaining;
- all required invariants evaluated.

A timeout, memory cap, explorer crash or state budget exhaustion yields INCOMPLETE.

## 7. Counterexample proof receipt

Each counterexample includes:
- model_version;
- state_schema_version;
- event_schema_version;
- transition_rule_digest;
- initial canonical state bytes/digest;
- ordered event input envelopes;
- canonical state after each transition;
- violated invariant ID;
- first violation index;
- minimization method/version;
- replay result;
- counterexample digest.

The receipt digest is an identifier, not a signature or owner approval.

## 8. Explorer self-validation

Future tests must prove:
- same state/input always yields identical result;
- all valid enum/field combinations are handled;
- invalid field combinations fail closed;
- canonical state serialization is deterministic;
- state-key equality distinguishes different future behavior;
- hash collisions do not merge states;
- every transition is recorded once per unique source/event input;
- queue exhaustion is required for PASS;
- event-specific parameter partitioning covers all valid inputs;
- compositional result matches combined transition result on the bounded domain;
- counterexample traces replay exactly.

## 9. Findings

- ORC001 — event input schema omits a future-relevant parameter.
- ORC002 — irrelevant event field accepted silently.
- ORC003 — state key omits a future-relevant field.
- ORC004 — canonical state serialization nondeterministic.
- ORC005 — hash collision merges distinct states.
- ORC006 — transition function is nondeterministic.
- ORC007 — event-specific input partition incomplete.
- ORC008 — composition proof disagrees with combined transition.
- ORC009 — unbounded state component detected.
- ORC010 — explorer reports PASS with nonempty frontier.
- ORC011 — timeout/resource cap represented as PASS.
- ORC012 — counterexample cannot be replayed.
- ORC013 — unsupported input silently discarded.
- ORC014 — model bound does not match declared domains.

## 10. Acceptance criteria

- [ ] Oracle input/output fields and conditional requirements are explicit.
- [ ] Canonical state key includes core quotient and bounded ledger.
- [ ] 1,200 is labeled a coarse event-input envelope, not an exact event count.
- [ ] 11,757,312,000 is labeled a loose Cartesian transition bound, not a measured run.
- [ ] Event-specific partitioning preserves all future-relevant distinctions.
- [ ] Compositional verification has an explicit proof obligation.
- [ ] Explorer requires queue exhaustion for PASS.
- [ ] Full state equality resolves hash collisions.
- [ ] Counterexamples are deterministic and replayable.
- [ ] No oracle, explorer, model, fixture, test or approval is created/executed.

## 11. Current state

- Documentation-only oracle/explorer contract.
- No model checker, oracle, explorer, test, fixture or approval event created/executed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 524 — D-01 G1-A Compositional Model Proof Obligations, Event-Partition Completeness and State-Space Reduction Review.**

- Define the formal composition relation between authorization, delivery, ledger, operational, outbox and remote automata.
- Prove event partition completeness and non-overlap.
- Review safe symmetry/state reduction without hiding replay or ordering behavior.
- Define when compositional checking is sufficient and when a combined model is mandatory.
- Documentation-only; no model checker or implementation is created.

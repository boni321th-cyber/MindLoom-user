# D-01 G1-A Final Approval Package Consistency Audit, Scope Drift and Preflight Freeze Protocol — Batch 519

**Document ID:** MINDLOOM-ARCH-524  
**Research batch:** 519  
**Status:** IN_RESEARCH / DRAFT — cross-document consistency audit and correction register; no implementation or approval created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–523  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This batch audits the D-01 G1-A architecture documents from Batch 500 through Batch 518. The review checks state-machine semantics, model bounds, event identity, hash-chain construction, database concurrency, remote side effects, evidence schemas, acquisition snapshots, provenance graphs and owner handoff.

**Result:** the package is directionally consistent, but several contracts need explicit reconciliation before any implementation. The main gaps are not cosmetic:
- terminal-state precedence is not fully represented in every transition table;
- the stated model bound does not include a concrete multi-event deduplication ledger;
- the event hash input needs an unambiguous canonical envelope;
- pre-approval and post-work stage acceptance must remain distinct;
- local database transactions cannot make GitHub branch/ref state atomic with an action admission;
- outbox lifecycle and remote-operation lifecycle must remain separate state dimensions.

This audit records the corrections as versioned requirements. It does not silently rewrite earlier documents or claim the implementation is ready.

## 2. Audit scope and method

Reviewed:
- Batch 500 — approval/revocation state model and AI-01–AI-15 / EV-01–EV-18;
- Batch 501 — pure oracle, state key, finite state bound and BFS explorer;
- Batch 502 — event persistence, action admission, fencing and outbox;
- Batch 503 — dispatch linearization, remote outcomes, cancellation and recovery;
- Batch 504 — manual recovery authority and closure;
- Batch 505 — evidence integrity, hash chain, retention and redaction;
- Batch 506 — schema families and verification report;
- Batch 507 — evidence verification matrix and independent reviewers;
- Batch 508 — verifier threat model;
- Batch 509 — isolation/resource measurement;
- Batch 510 — read-only provider acquisition;
- Batch 511 — cross-source consistency;
- Batch 512 — request schema, endpoint allowlist and permission proof;
- Batch 513 — provider errors/retry/completeness;
- Batch 514 — cache identity and revalidation;
- Batch 515 — provenance graph and approval binding;
- Batch 516 — graph adversarial mutations and cross-package isolation;
- Batch 517 — graph report and release gate;
- Batch 518 — end-to-end package assembly and owner handoff.

Review method:
- compare state names, event classes, identity fields, digest inputs and status transitions;
- distinguish normative rules from examples/candidate endpoint families;
- identify cross-system assumptions that cannot be guaranteed by one transaction;
- check that readiness, authorization and final acceptance are not conflated;
- preserve unresolved items rather than infer missing behavior.

## 3. Consistency findings and required corrections

### C-01 — Authorization terminal-state precedence must be applied by every transition

**Observed:** Batch 499 establishes restrictive precedence REVOKED > STALE > EXPIRED > REJECTED > active approval. Batch 500 lists the states and main transitions but does not enumerate every transition between already-restrictive states. Batch 501's transition table is explicitly a skeleton.

**Correction:**
- Define one projection fold for a single approval_id.
- Restrictive states are monotonic; a later event may add a more restrictive state but never remove one.
- Effective order: INVALID (integrity/ordering conflict) > REVOKED > STALE > EXPIRED > REJECTED > APPROVED_STAGE > NO_APPROVAL.
- INVALID is an integrity/authorization stop, not an owner decision.
- Duplicate or lower-sequence events do not change the projected state.
- A fresh approval_id starts a new stream and never changes the old stream.
- The pure transition oracle must explicitly encode all terminal-to-terminal transitions and preserve every accepted event.

This ordering is an authorization projection rule. It does not erase the distinct reasons/events that caused the state.

### C-02 — Batch 501's 1,088,640 bound is a quotient-state bound, not a full event-ledger bound

**Observed:** Batch 501's state key includes a six-valued event-delivery class D. It also states that the event-ID history is bounded, but a single D value does not itself encode a concrete map of multiple previously seen event IDs to payload digests.

**Correction:**
- Retain 1,088,640 as the raw bound for the stated core quotient state key.
- Add a separate bounded deduplication-ledger submodel with two symbolic event-ID slots.
- Each slot has three states: ABSENT, SEEN_PAYLOAD_A, SEEN_PAYLOAD_B.
- The ledger submodel therefore has 3² = 9 states.
- A conservative composed upper bound, if independent, is 1,088,640 × 9 = 9,797,760 states before legal-state constraints/reachability.
- Under the existing 20 event classes, the coarse composed state/event evaluation upper bound is 195,955,200.
- These are design bounds, not measured or executed results.
- The model must explicitly state that a two-ID bound tests bounded replay behavior only; it does not prove unbounded durable-store uniqueness. The database unique constraint and transaction tests remain separate.

### C-03 — Event identity uniqueness policy must be singular

**Observed:** Batch 502 permits either global UNIQUE(event_id) or UNIQUE(approval_id,event_id). Allowing both alternatives leaves replay/cross-stream semantics undecided.

**Correction:** choose global UNIQUE(event_id) as the normative logical contract. The event body still contains approval_id and stage_id. Reusing an event_id in another approval stream is a conflict, even if the payload otherwise matches. The implementation may use a composite physical index only if it also enforces global uniqueness by another durable constraint; otherwise it does not satisfy this contract.

### C-04 — Event hash-chain serialization must be unambiguous

**Observed:** Batch 505's illustrative hash formula concatenates sequence, event ID, payload digest and previous hash. Without typed/length-delimited encoding, different field boundaries could produce ambiguous byte strings.

**Correction:** hash one canonical structured envelope, not ad hoc string concatenation:

- schema_id and schema_version;
- hash_algorithm_id;
- approval_id and stage_id;
- stream_sequence;
- event_id and event_type;
- canonical_payload_digest;
- previous_event_digest.

Canonicalize the envelope with the pinned canonicalization scheme, then hash it with the domain separator and explicit version. Record the canonicalization and hash algorithm IDs. This is a design correction; no hash implementation is created here.

### C-05 — Pre-approval readiness and post-work stage acceptance are different lifecycle gates

**Observed:** Batch 500 uses APPROVED_STAGE as authorization state and STAGE_ACCEPTED as operational state. Batch 518 introduces READY_FOR_OWNER_DECISION and OWNER_APPROVED. These concepts must not collapse into one status.

**Correction:**
- READY_FOR_OWNER_DECISION: evidence/review package is complete; no action authority.
- OWNER_APPROVED: explicit owner event authorizes only the exact G1-A scope.
- APPROVED_STAGE: current authorization projection derived from that event and freshness checks.
- ACTION_RUNNING/TEST_RUNNING: work is in progress under the action gate.
- STAGE_ACCEPTED: post-work review accepts the completed G1-A evidence; it grants no G1-B/C, PR, merge or deployment authority.
- REJECTED/REVOKED/STALE/EXPIRED/INVALID remain authorization states, not readiness states.

The owner approval that permits the work is not the same as reviewer acceptance of the completed work.

### C-06 — Local outbox state and remote-operation state must be orthogonal

**Observed:** Batch 502 defines PENDING/CLAIMED/DISPATCHED/COMPLETED/CANCELLED/UNKNOWN for the outbox. Batch 503 defines NOT_SENT/DISPATCH_INTENT/SENT_UNKNOWN/REMOTE_ACCEPTED/REMOTE_RUNNING/REMOTE_SUCCEEDED/REMOTE_FAILED/REMOTE_CANCEL_REQUESTED/REMOTE_CANCELLED/RECONCILIATION_REQUIRED/HISTORICAL_ONLY for remote outcome.

**Correction:**
- Preserve two separate state machines.
- Local outbox status answers: who owns the intent and whether it is queued/claimed/dispatched/closed.
- Remote outcome status answers: what the provider is known to have done.
- A local DISPATCHED status does not imply REMOTE_ACCEPTED.
- A local CANCELLED status does not imply REMOTE_CANCELLED.
- UNKNOWN in either dimension must not be interpreted as the other dimension's failure.
- The combined action record is a product of both dimensions plus authorization state.

### C-07 — State version and fencing epoch semantics

**Correction:**
- state_version increments for every accepted approval projection change;
- fencing_epoch increments whenever previously admitted but not yet dispatched authority must be invalidated, including REVOKED, STALE, EXPIRED, REJECTED or INVALID;
- both are monotonic within one approval_id;
- a new approval_id starts independent counters;
- no worker may dispatch using a cached state_version/fencing_epoch;
- every local action status write checks the current worker lease token and fencing epoch.

### C-08 — Cross-system baseline freshness is not transactionally atomic

**Observed:** Batch 502 places baseline revalidation inside the action-admission transaction, but GitHub's branch/ref state is external to the local database. A database transaction cannot lock the remote branch.

**Correction:**
- Describe baseline observation as a provider read performed immediately before admission/dispatch, not as a row protected by the database transaction.
- Bind the action intent to the immutable expected commit SHA and scope digest.
- Re-read the exact ref immediately before remote dispatch.
- Reconcile the ref again after branch creation and before any follow-on file edit/test action.
- If the ref changed from the frozen baseline, stop and mark the snapshot/action stale; do not force-update or continue.
- State the residual race honestly: a branch can move between the last GET and remote ref creation. If the provider API offers no conditional create-ref precondition, the system cannot guarantee that no stale branch is created in that interval. It can guarantee no follow-on action after detecting drift and must retain the side effect as historical evidence.
- If the product requires strict atomic "create only if main still equals SHA" semantics, that capability is NOT PROVEN and blocks implementation until a provider-supported conditional mechanism is identified.

### C-09 — Evidence verification and graph verification status domains remain separate

**Correction:**
- Evidence report status follows Batch 506's artifact/schema/integrity policy.
- Graph report status follows Batch 517's graph/path policy.
- Both reports retain their own detailed findings.
- Package-level readiness is derived from both reports and independent review; neither report can override the other.
- A graph PASS with evidence FAIL is NOT_READY; evidence PASS with graph INCOMPLETE is NOT_READY.
- Do not compare or merge their numeric counts into one average.

### C-10 — Cache, provider snapshot and provenance graph identities

**Correction:**
- Cache key is not a provenance root.
- ETag is a validator, not immutable resource identity.
- Branch name is a locator, not a snapshot identity.
- Provider request ID is transport metadata, not object identity.
- Only exact repository/object/run identifiers plus verified body digest create an evidence resource node.
- Reused immutable blob bytes require explicit per-package inclusion/provenance edges; they do not transfer approval, action, CI or review authority.

### C-11 — Permission proof and acquisition adapter

**Correction:**
- GET-only code path and read-only credential scope are independent controls.
- Actual effective credential permissions must be attested from the exact credential configuration.
- A permission claim cannot be inferred from successful GETs or token naming.
- If the credential includes any unnecessary write/dispatch/cancel permission or effective scope cannot be established, acquisition is blocked.
- The verifier never receives the acquisition token.

### C-12 — Retention, append-only history and purge

**Correction:**
- Append-only means application event/artifact history is not rewritten to alter a decision.
- Lawful, approved retention purge is a separate governed operation and must produce a purge receipt.
- A purge receipt records what was purged and under which policy without retaining deleted sensitive content.
- Hash-chain continuity after lawful purge must be preserved through a tombstone/retention event or an explicitly versioned checkpoint policy; never silently remove an event and recompute history.
- Legal hold blocks routine purge.
- Retention periods remain unselected until policy owners decide.

### C-13 — Report and finding precedence are different concepts

**Correction:**
- Batch 506's deterministic finding precedence chooses the primary evidence-verification failure class.
- Batch 517's overall graph status precedence chooses the graph report status.
- Batch 499's authorization-state precedence chooses the effective approval projection.
- These three orderings must have distinct names and must never be reused as one universal status ranking.

### C-14 — Manual recovery cannot repair authority

**Confirmed:** Batches 503–504 correctly separate provider reconciliation from new authorization. A manual operator may classify evidence, but cannot revive an approval, rewrite an event, create a branch or treat UNKNOWN as success. Keep this rule normative.

### C-15 — Numeric resource limits remain unmeasured

**Confirmed:** Batch 509 correctly refuses to invent production resource limits. The later verifier design must not proceed to numeric cap approval until real package inventory and controlled measurements exist.

## 4. Consolidated normative lifecycle

The following sequence is the authoritative conceptual lifecycle after this audit:

1. READY_FOR_OWNER_DECISION (no action authority).
2. OWNER_APPROVED event creates/binds approval_id and exact package/scope.
3. Approval projection becomes APPROVED_STAGE only after event replay, freshness, expiry and scope checks.
4. Preflight resolves current immutable repository snapshot and checks the frozen baseline.
5. Action admission transaction commits action intent with state_version/fencing_epoch/baseline/scope.
6. Worker claims intent and rechecks all gates.
7. Provider ref is read immediately before dispatch; immutable expected SHA remains bound.
8. Remote operation is dispatched; remote state is reconciled independently.
9. Any drift/revoke/expiry invalidates undispatched work and requests cancellation for in-flight work.
10. Test evidence is collected against exact workflow/ref/SHA/run attempt.
11. Evidence and provenance graph are verified independently.
12. Independent reviewers accept exact package/graph/report digests.
13. STAGE_ACCEPTED is recorded only after final review and current authorization checks.
14. G1-B/C, PR, merge and deployment remain separately gated.

## 5. Final preflight freeze package

Before any future G1-A implementation request, freeze:
- current main commit SHA and tree SHA;
- exact target source/test/workflow blob SHAs;
- exact two-file allowlist and scope digest;
- exact permitted action list;
- explicit prohibited actions;
- source/workflow dependency baseline;
- approval package/manifest/graph/report schema versions;
- verifier/policy/canonicalization versions;
- evidence acquisition session and completeness;
- test commands and environment;
- rollback/stop conditions;
- expiry and drift rules;
- unresolved assumptions and provider limitations;
- owner decision text and approval event fields.

The freeze package itself remains unapproved until the owner explicitly approves it.

## 6. Scope-drift triggers

Any of these invalidates the frozen package or requires a versioned addendum:
- main commit/tree changes;
- target source/test/workflow blob changes;
- allowlist or permitted action changes;
- schema, policy, verifier or canonicalization change;
- provider endpoint/permission semantics change;
- approval-state or event-chain rule change;
- new unresolved security finding;
- retention/redaction policy change;
- new external side effect or action type;
- evidence artifact digest/identity changes.

A documentation typo that does not change semantics may be corrected with a traceable documentation commit. A semantic change requires re-review and owner reconfirmation.

## 7. Audit findings and disposition

| Finding | Severity | Disposition |
|---|---|---|
| terminal-state transitions incomplete in oracle skeleton | high | C-01 normative correction |
| event-ledger state omitted from numeric model bound | high | C-02 separate bounded dedupe model |
| event ID uniqueness alternative unresolved | medium | C-03 choose global uniqueness |
| hash-chain serialization boundaries ambiguous | high | C-04 canonical structured envelope |
| readiness/approval/stage acceptance could be conflated | high | C-05 separate lifecycle states |
| outbox and remote state names could be conflated | high | C-06 orthogonal state machines |
| baseline check not atomic with provider ref | high | C-08 explicit residual race and stop gate |
| evidence/graph/auth status precedence could be mixed | medium | C-09/C-13 separate status domains |
| retention purge versus append-only chain needs tombstone policy | medium | C-12 correction event/checkpoint |
| verifier numeric resource limits unmeasured | medium | C-15 keep pending measurement |

No finding in this table is evidence that a runtime defect currently exists; these are design consistency gaps to close before implementation.

## 8. Implementation readiness verdict

<badge color="warning">NOT READY FOR IMPLEMENTATION</badge>

The architecture is substantially specified, but the following gates remain open:
- C-01 through C-08 must be reflected in a versioned normative state/persistence addendum;
- bounded event-ledger model must be separately defined and later exhaustively checked;
- exact provider conditional semantics for baseline-sensitive branch creation remain NOT PROVEN;
- retention/purge and hash-chain checkpoint policy needs owner/security review;
- actual database/provider/credential configuration must be revalidated;
- all resource limits require real package measurements;
- owner approval remains absent.

This verdict does not mean the research is wasted. It means the package is not yet safe to translate into implementation.

## 9. Required next work

**Batch 520 — D-01 G1-A Normative State-Machine and Evidence Integrity Reconciliation Addendum.**

- Convert C-01–C-15 into a single versioned normative contract.
- Correct state transitions, bounded deduplication model, event hash envelope and state-domain separation.
- Define branch baseline race handling as a documented limitation/stop rule.
- Align schema, graph, package readiness and stage acceptance terminology.
- Documentation-only; no implementation, approval, branch, test, PR, merge or deployment.

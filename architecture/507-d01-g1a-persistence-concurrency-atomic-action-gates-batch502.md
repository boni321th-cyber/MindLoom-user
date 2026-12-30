# D-01 G1-A Persistence and Concurrency Semantics for Approval Events and Atomic Action Gates — Batch 502

**Document ID:** MINDLOOM-ARCH-507  
**Research batch:** 502  
**Status:** IN_RESEARCH / DRAFT — persistence/concurrency design; no schema or service implemented  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–506  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

The approval state machine is only safe if concurrent writers, delayed workers, retries and process crashes cannot bypass its transition rules. A pure state machine is necessary but insufficient: persistence must provide durable event identity, monotonic state versioning, atomic action admission and a recoverable boundary between database state and external side effects.

This batch recommends a single-writer-per-approval logical stream implemented with database transactions, unique event IDs, optimistic version checks or row locking, and a transactional action-outbox. The actual storage technology remains undecided until the connected project baseline and deployment constraints are revalidated.

Critical limitation: a database transaction cannot atomically commit a remote GitHub API side effect. A remote operation already sent before revocation may complete after the revocation event is committed. The design can prevent new action admission after revocation, fence queued-but-not-dispatched work, and classify already-dispatched work as in-flight/historical. It cannot promise instantaneous cancellation of an external API request unless the remote system provides a compatible conditional/fencing primitive.

## 2. Safety objectives

- Event history is append-only and durable.
- A repeated event_id with identical canonical payload is idempotent.
- A repeated event_id with different payload is a conflict, never an overwrite.
- Approval projection version never moves backwards.
- Every action intent is bound to approval_id, approval version, baseline digest, scope digest and action class.
- Revocation/stale/expiry commits before any later action admission can commit.
- An action intent admitted before revocation is explicitly IN_FLIGHT/authorized-at-admission and subject to later cancellation/fencing.
- Queued actions that have not crossed the dispatch boundary are cancelled/fenced after revocation.
- External completion after invalidation is retained as historical evidence and cannot authorize stage acceptance.
- Recovery is deterministic after process crash, retry or duplicate delivery.

## 3. Persistence entities

Logical records only; this is not a concrete migration.

### 3.1 Approval stream

| Field | Purpose |
|---|---|
| approval_id | immutable unique approval identity |
| stage_id | exact stage, here G1-A |
| base_commit_sha | immutable baseline binding |
| scope_digest | digest of exact two-file/action allowlist |
| permitted_actions | canonical finite action allowlist |
| approval_state | current restrictive projection |
| state_version | monotonic integer incremented on accepted state change |
| fencing_epoch | monotonic integer incremented whenever pending authority must be invalidated |
| expires_at | trusted expiry instant |
| created_at | audit timestamp |
| updated_at | projection timestamp |

State version and fencing epoch are different. State version advances on any projection change. Fencing epoch advances whenever previously admitted but not yet dispatched work must lose authority. Neither value proves owner identity.

### 3.2 Approval event

| Field | Purpose |
|---|---|
| event_id | unique idempotency key |
| approval_id | stream identity |
| stream_sequence | monotonic sequence within stream |
| event_type | finite event enum |
| canonical_payload | validated immutable event body |
| payload_digest | digest of canonical payload |
| received_at | server receipt time |
| actor_reference | opaque authenticated actor reference, not identity proof |
| previous_state_version | optimistic transition precondition |
| resulting_state_version | committed projection version |
| outcome | ACCEPTED / DUPLICATE / CONFLICT / REJECTED |
| reason_code | stable transition finding |

The event ledger is append-only at the application contract. Database roles should deny UPDATE/DELETE for ordinary application identities; correction is a new event, not an edit to history.

### 3.3 Action intent / outbox

| Field | Purpose |
|---|---|
| action_id | unique action intent |
| approval_id | approval stream |
| admitted_state_version | version checked at admission |
| admitted_fencing_epoch | epoch checked at admission |
| baseline_digest | exact baseline at admission |
| scope_digest | exact scope at admission |
| action_type | allowlisted operation |
| idempotency_key | stable remote request key where supported |
| status | PENDING / CLAIMED / DISPATCHED / COMPLETED / CANCELLED / UNKNOWN |
| lease_owner | worker identity |
| lease_expires_at | worker lease boundary |
| remote_reference | remote operation identifier if returned |
| completion_digest | sanitized result evidence |
| invalidated_at | invalidation time if fenced |
| created_at / updated_at | audit metadata |

The outbox is not an authorization source. It records a previously authorized intent and its dispatch lifecycle.

### 3.4 Action receipt

An immutable receipt records action_id, approval_id, admitted state_version/fencing_epoch, baseline/scope digests, dispatch and completion times, remote reference, result status, current-versus-HISTORICAL_ONLY classification and sanitized cancellation/error evidence.

## 4. Event ingestion transaction

### 4.1 Required logical transaction

1. Validate event schema, stage, scope and canonical payload before state mutation.
2. Look up event_id under a unique constraint.
3. If event_id exists with the same payload digest and approval_id, return the prior outcome (idempotent duplicate).
4. If event_id exists with a different digest or approval_id, record a conflict; never overwrite the original event or projection.
5. Lock or compare-and-swap the approval stream row.
6. Verify expected state_version and stream_sequence.
7. Apply the pure transition oracle to current projection plus event.
8. Insert the immutable event record.
9. Update projection and state_version in the same transaction.
10. On revocation/stale/expiry/rejection, increment fencing_epoch and mark undispatched intents CANCELLED.
11. Commit event, projection and cancellation/fencing changes atomically.

The event insert and projection update must not be committed separately. Otherwise a crash can leave event history and current authorization state disagreeing.

### 4.2 Sequence allocation

Allocate stream_sequence while holding the approval row lock or using an atomic sequence scoped by approval_id. Define whether gaps are allowed. Gaps may be acceptable; duplicate or decreasing accepted sequence values are not.

Wall-clock timestamps are not a substitute for a monotonic per-stream sequence. Clock skew and equal timestamps make timestamp-only ordering unsafe.

### 4.3 Canonical payload

- Define one canonical serialization and schema version.
- Normalize object key ordering and number/string representation before hashing.
- Reject unknown fields unless explicitly versioned.
- Preserve original submitted bytes only if audit/privacy policy requires it; a canonical digest alone is not a full audit payload.
- Never use an unstable serializer's default output as an idempotency key.
- A digest is an integrity identifier, not a digital signature.

## 5. Atomic action-admission transaction

The action admission boundary is the most important race control.

### 5.1 Admission transaction

Inside one database transaction:
1. lock or compare-and-swap the approval stream row;
2. read latest approval_state, state_version, fencing_epoch, expires_at, base_commit_sha and scope_digest;
3. verify approval_state=APPROVED_STAGE;
4. verify expiry has not been reached using trusted server time;
5. revalidate baseline and exact scope token;
6. verify requested action is in permitted_actions;
7. insert action intent with current state_version/fencing_epoch/baseline_digest/scope_digest;
8. commit.

A concurrent revoke must serialize with this transaction. Exactly one order wins:
- action admission commits first: intent is authorized-at-admission and subject to later cancellation/fencing;
- revocation commits first: admission sees restrictive state/new epoch and is rejected.

No "read approval, then later insert action" split transaction is permitted.

### 5.2 Isolation and lock choice

Do not select a database isolation level by slogan. The implementation must test its exact SQL pattern and provider behavior.

Possible mechanisms:
- row-level SELECT FOR UPDATE on the approval stream row;
- compare-and-swap update conditioned on expected state_version, APPROVED_STAGE state and expected fencing_epoch;
- SERIALIZABLE transaction with explicit retry on serialization failure.

A unique constraint on (approval_id, event_id) and a unique stream-sequence constraint are required even when row locks are used.

For PostgreSQL specifically, READ COMMITTED gives each statement a fresh committed snapshot; SERIALIZABLE can abort transactions with serialization failures and requires whole-transaction retry. A retry must re-read current approval state and rerun the pure transition; it must never blindly replay a previously computed allow decision. The PostgreSQL references below describe these database semantics, but do not prove MindLoom currently uses PostgreSQL.

## 6. Dispatch and fencing boundary

### 6.1 Why a transactional outbox is required

The database cannot atomically commit a remote GitHub API operation with the approval row. Directly calling GitHub between database writes creates dual-write failure modes:
- remote action succeeds, process crashes before receipt write;
- receipt says dispatched, remote action never happened;
- retry creates duplicate branch/commit;
- revocation commits while a worker holds stale in-memory approval.

Therefore:
- commit action intent and authorization evidence first;
- a worker claims pending intent with a lease;
- worker rechecks current approval state/version/fencing epoch immediately before dispatch;
- worker uses stable remote idempotency key where the remote API supports it;
- worker records DISPATCHED before or as close as possible to sending, with an explicit UNKNOWN outcome for crash ambiguity;
- completion is recorded as a separate immutable receipt.

### 6.2 Fencing rule

A worker may dispatch only if all are true:
- action status is PENDING or safely recoverable CLAIMED;
- approval remains APPROVED_STAGE;
- current fencing_epoch equals admitted_fencing_epoch;
- current state_version is compatible with the intent policy;
- baseline_digest and scope_digest still match;
- action remains in permitted_actions;
- lease is valid and owned by this worker;
- no cancellation/revocation event has committed.

If any check fails, transition intent to CANCELLED or INVALIDATED; do not dispatch.

### 6.3 In-flight remote operation limitation

There is an unavoidable interval between final local check and remote side effect. If revocation commits during this interval:
- if the remote request has not been sent, worker must cancel;
- if request is sent but remote outcome unknown, mark UNKNOWN and reconcile;
- if remote system confirms it accepted the operation before revocation linearized, record IN_FLIGHT_AT_REVOCATION;
- if the remote operation completes after revocation, retain receipt as HISTORICAL_ONLY;
- do not use completion to authorize another action or stage acceptance.

For stronger guarantees, the remote service must support a conditional operation tied to a fencing token or atomic compare-and-set precondition. If it does not, an already-dispatched operation cannot be guaranteed to stop.

## 7. Crash and retry matrix

| Crash point | Durable state | Recovery |
|---|---|---|
| before event transaction | no event/projection change | client retries same event_id |
| during event transaction before commit | transaction rolls back | retry same event_id |
| after event commit before response | event/projection committed | duplicate returns original outcome |
| after action-intent commit before worker claim | PENDING intent | worker claims after fresh gate |
| after claim before final gate | CLAIMED lease | lease expiry, then reclaim with fresh gate |
| after final gate before remote send | ambiguous dispatch boundary | no blind retry; use durable dispatch marker and reconcile |
| after remote send before response | remote outcome UNKNOWN | query remote state/idempotency key; do not issue new key |
| after remote success before receipt commit | remote operation may exist, receipt absent | reconcile remote operation, write one receipt |
| after revocation before queued intent claim | epoch advanced, pending cancelled | worker rejects stale epoch |
| during in-flight remote operation | external effect may complete | cancellation if supported; otherwise historical-only receipt |
| after receipt commit before response | receipt durable | duplicate completion returns same receipt |
| during stage acceptance | transaction either commits whole acceptance or none | retry with fresh approval/baseline/receipt checks |

UNKNOWN is mandatory when remote outcome cannot be established. It is not equivalent to failure and must not trigger a fresh non-idempotent action.

## 8. Concurrency interleaving catalogue

| ID | Interleaving | Required outcome |
|---|---|---|
| CC01 | two identical approve events concurrently | one accepted; second idempotent duplicate |
| CC02 | same event_id, different payload concurrently | one canonical winner; other conflict; no overwrite |
| CC03 | revoke vs action admission | serializable order; no action admission after revoke commit |
| CC04 | stale-baseline update vs action admission | either action admitted against still-current baseline then invalidated, or stale wins and admission rejected |
| CC05 | expiry boundary vs action admission | equality/after expiry rejects |
| CC06 | two workers claim same intent | only one valid lease owner |
| CC07 | old worker resumes after lease expiry and new worker claims | fencing token prevents old worker dispatch |
| CC08 | revoke after claim before final dispatch gate | old epoch rejects dispatch |
| CC09 | revoke after final gate but before remote request | cancel if not sent; otherwise UNKNOWN/in-flight handling |
| CC10 | remote success then worker crash | reconcile, no duplicate remote action |
| CC11 | duplicate test completion callbacks | one immutable receipt |
| CC12 | stage acceptance vs revoke | transaction ordering; no acceptance if revoke commits first |
| CC13 | two revoke events concurrently | idempotent terminal state |
| CC14 | old lower-sequence event arrives after newer revoke | append history, no state rollback |
| CC15 | event store unavailable | no action admission |
| CC16 | approval row unavailable/lock timeout | no action admission; retry only with fresh read |
| CC17 | process clock disagrees with DB time | use one trusted expiry authority; unknown fails closed |
| CC18 | database failover loses uncommitted transaction | client retries same idempotency key; no false success |
| CC19 | outbox row commits but worker queue publish fails | periodic outbox scan finds pending row |
| CC20 | queue delivers same outbox item more than once | worker idempotency and lease prevent duplicate effect |

## 9. Outbox/worker state machine

PENDING → CLAIMED → DISPATCHED → COMPLETED

Alternative exits:
- PENDING → CANCELLED;
- CLAIMED → CANCELLED;
- CLAIMED → PENDING only after lease expiry and fresh claim;
- DISPATCHED → UNKNOWN;
- UNKNOWN → COMPLETED only after remote reconciliation;
- UNKNOWN → FAILED only after authoritative remote absence/failure is proven;
- any state → HISTORICAL_ONLY if approval/baseline becomes invalid for stage use.

Forbidden:
- CANCELLED → DISPATCHED;
- HISTORICAL_ONLY → COMPLETED_CURRENT;
- UNKNOWN → PENDING with a new idempotency key;
- expired-lease worker dispatch after a newer worker owns the lease;
- terminal intent reopened without a new action_id and fresh admission.

## 10. Idempotency and exactly-once limits

- Event ingestion can be effectively-once at the database boundary using a unique event_id and atomic transaction.
- Worker delivery is at-least-once by default; duplicate delivery must be safe.
- Remote side effects are exactly-once only if the remote API provides suitable idempotency/conditional semantics or reconciliation can prove whether the effect occurred.
- A local unique key does not make a remote side effect exactly-once.
- For APIs without idempotency support, use read-before-retry reconciliation and mark UNKNOWN if outcome cannot be proven.
- Never automatically retry non-idempotent actions after ambiguous remote completion.

## 11. Data integrity constraints

Minimum logical constraints:
- UNIQUE(event_id) globally or UNIQUE(approval_id, event_id) if IDs are stream-scoped;
- UNIQUE(approval_id, stream_sequence);
- UNIQUE(action_id);
- one immutable terminal receipt identity per action;
- CHECK constraints for valid state enums;
- state_version and fencing_epoch are nonnegative and monotonic under update policy;
- immutable approval_id/base SHA/scope digest after approval creation;
- immutable event payload/digest after insert;
- foreign keys from event/action/receipt to approval stream;
- action intent references a valid admission event/version;
- stage/action/path constraints enforced server-side, not as client-supplied claims.

## 12. Failure findings

- PST001 — event log unavailable.
- PST002 — duplicate event ID with conflicting payload.
- PST003 — sequence conflict or rollback attempt.
- PST004 — approval projection CAS conflict.
- PST005 — action admission attempted after terminal state.
- PST006 — stale fencing epoch.
- PST007 — expired/invalid worker lease.
- PST008 — remote dispatch outcome unknown.
- PST009 — duplicate remote side effect cannot be ruled out.
- PST010 — event/projection transaction inconsistency.
- PST011 — action intent lacks approval/baseline/scope binding.
- PST012 — stale receipt presented for stage acceptance.
- PST013 — trusted expiry clock unavailable.
- PST014 — outbox item lost from queue but still pending in durable store.
- PST015 — external operation completed after revocation; historical-only.
- PST016 — durable event append/immutability guarantee unavailable.

## 13. Required implementation verification (future, not executed)

- [ ] Race tests for CC01–CC20 using independent database sessions.
- [ ] Transaction rollback tests at every crash point.
- [ ] Unique constraint tests for event IDs and stream sequence.
- [ ] CAS conflict test with two concurrent action admissions and one revoke.
- [ ] Worker lease/fencing test with expired worker resuming.
- [ ] Outbox scan recovers a committed but unqueued item.
- [ ] Remote UNKNOWN result cannot trigger a second non-idempotent request.
- [ ] Revoke before admission prevents action intent commit.
- [ ] Revoke after admission invalidates undispatched intent and requests cancellation.
- [ ] Late remote completion is retained as historical-only.
- [ ] Database failover/retry preserves event idempotency.
- [ ] Stage acceptance and revocation serialize correctly.
- [ ] No action is admitted if persistence or trusted time is unavailable.

## 14. Technology decision boundary and references

No database or queue product is selected in this batch. The actual choice must be based on the repository's connected deployment configuration, durability guarantees, free-tier limits, transaction support and operational cost.

PostgreSQL documentation establishes that isolation levels differ, Serializable transactions may abort and need whole-transaction retries, and locks have transaction-scoped semantics. These facts inform the protocol but do not prove MindLoom currently uses PostgreSQL.

Primary references:
- PostgreSQL, Transaction Isolation: https://www.postgresql.org/docs/current/transaction-iso.html
- PostgreSQL, Concurrency Control: https://www.postgresql.org/docs/current/mvcc.html
- PostgreSQL, SET TRANSACTION: https://www.postgresql.org/docs/current/sql-set-transaction.html
- PostgreSQL, LOCK: https://www.postgresql.org/docs/current/sql-lock.html

## 15. Current state

- This batch is documentation-only.
- No database schema, migration, queue, outbox, worker or action gate was implemented.
- No race tests were executed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 16. Next batch

**Batch 503 — D-01 G1-A Crash-Recovery, Remote-Outcome Reconciliation and Cancellation Semantics.**

- Formalize action dispatch linearization points and limits of cancellation after remote acceptance.
- Define remote operation reconciliation states and idempotency behavior per action type.
- Specify worker restart, lease expiry, dead-letter and manual-recovery paths.
- Add adversarial crash/race traces for branch creation, file edit and test execution.
- Documentation-only; no persistence or worker implementation, branch, tests or source changes.

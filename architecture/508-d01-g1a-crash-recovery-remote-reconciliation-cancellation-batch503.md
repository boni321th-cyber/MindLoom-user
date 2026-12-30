# D-01 G1-A Crash-Recovery, Remote-Outcome Reconciliation and Cancellation Semantics — Batch 503

**Document ID:** MINDLOOM-ARCH-508  
**Research batch:** 503  
**Status:** IN_RESEARCH / DRAFT — crash/reconciliation protocol; no worker or persistence implementation  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–507  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 502 defines the event ledger, transactional action intent and fencing boundary. This batch specifies what happens when a worker, process, network request or external GitHub operation fails at any point around the dispatch boundary.

The core rule is:

**Never infer remote failure from a local timeout, and never retry a non-idempotent remote action until its outcome has been reconciled.**

A crash may leave one of three fundamentally different situations:
1. the external action was never sent;
2. the external action was sent and definitively rejected/failed;
3. the external action may have succeeded, but the caller did not receive or persist the response.

The third case is UNKNOWN. It requires reconciliation, not a fresh action.

This protocol distinguishes local authorization, dispatch intent, remote acceptance and remote completion. They are separate facts and must not be collapsed into one boolean status.

## 2. Action lifecycle and linearization points

### 2.1 Four distinct moments

| Moment | Meaning | Durable evidence |
|---|---|---|
| ADMITTED | local transaction accepted action intent under current approval | committed outbox row with approval version/epoch |
| DISPATCHED | worker crossed the external side-effect boundary | durable dispatch marker plus request identity |
| REMOTE_ACCEPTED | provider confirms it accepted the operation | provider operation/ref/run identifier or authoritative read-back |
| COMPLETED | provider state confirms the requested effect is complete | reconciled completion receipt |

The local admission commit is the authorization linearization point. It proves the action was admitted while the local approval state was valid; it does not prove the external side effect happened.

The external request acceptance point is controlled by the remote provider. The local system cannot atomically coordinate that point with a local revocation transaction unless the provider exposes a conditional primitive or participates in the same transaction.

### 2.2 Revocation semantics

- Revocation committed before ADMITTED: action is rejected.
- Revocation committed after ADMITTED but before DISPATCHED: action intent is cancelled; worker must not dispatch.
- Revocation races with DISPATCHED: outcome is reconciled; if the request was already sent, it is treated as in-flight.
- Revocation after REMOTE_ACCEPTED: attempt cancellation only if provider supports it; otherwise preserve as in-flight.
- Completion after revocation: receipt is HISTORICAL_ONLY and cannot authorize any further action or stage acceptance.

The architecture must never claim that revocation can undo a remote effect that has already been accepted.

## 3. Remote outcome state machine

### 3.1 States

| State | Meaning | Retry policy |
|---|---|---|
| NOT_SENT | durable evidence proves no request was sent | retry may be allowed after fresh gate |
| DISPATCH_INTENT | worker committed intent to send, but send boundary not crossed | reconcile local dispatch marker; do not assume sent |
| SENT_UNKNOWN | request may have reached provider; no authoritative response | no fresh non-idempotent retry |
| REMOTE_ACCEPTED | provider confirms operation accepted | poll/reconcile existing operation |
| REMOTE_RUNNING | provider confirms operation still running | poll with bounded backoff |
| REMOTE_SUCCEEDED | provider confirms requested effect complete | persist completion receipt |
| REMOTE_FAILED | provider confirms terminal failure/no effect | retry only if action is idempotent and approval remains valid |
| REMOTE_CANCEL_REQUESTED | cancellation request submitted | await authoritative cancellation/result |
| REMOTE_CANCELLED | provider confirms cancellation | persist cancellation receipt |
| RECONCILIATION_REQUIRED | local and remote evidence disagree or is unavailable | stop automation; manual or delayed reconciliation |
| HISTORICAL_ONLY | operation completed but approval/baseline is no longer valid | preserve; never stage-acceptable |

### 3.2 Permitted transitions

- NOT_SENT → DISPATCH_INTENT after a fresh worker claim and gate.
- DISPATCH_INTENT → NOT_SENT only when durable evidence proves the external call was not made.
- DISPATCH_INTENT → SENT_UNKNOWN when crash/timeout makes send status uncertain.
- SENT_UNKNOWN → REMOTE_ACCEPTED / REMOTE_SUCCEEDED / REMOTE_FAILED only from authoritative provider evidence.
- REMOTE_ACCEPTED → REMOTE_RUNNING / REMOTE_SUCCEEDED / REMOTE_FAILED.
- REMOTE_RUNNING → REMOTE_SUCCEEDED / REMOTE_FAILED / REMOTE_CANCEL_REQUESTED.
- REMOTE_CANCEL_REQUESTED → REMOTE_CANCELLED / REMOTE_SUCCEEDED / RECONCILIATION_REQUIRED.
- Any success after approval invalidation → HISTORICAL_ONLY projection.
- Any contradictory provider evidence → RECONCILIATION_REQUIRED.

Forbidden transitions:
- SENT_UNKNOWN → NOT_SENT based only on timeout;
- SENT_UNKNOWN → new action_id and new request key;
- REMOTE_ACCEPTED → NOT_SENT;
- REMOTE_SUCCEEDED → REMOTE_FAILED without a provider correction event;
- REMOTE_CANCEL_REQUESTED → REMOTE_CANCELLED without provider confirmation;
- HISTORICAL_ONLY → current stage-acceptable;
- RECONCILIATION_REQUIRED → automatic dispatch retry.

## 4. Recovery algorithm

On worker startup or lease recovery:

1. Load action intent and immutable admission receipt.
2. Read current approval state, state_version, fencing_epoch, baseline and scope.
3. If the intent has not crossed the dispatch boundary, revalidate the gate.
4. If approval is terminal or the fencing epoch differs, cancel undispatched intent.
5. If status is DISPATCH_INTENT or SENT_UNKNOWN, query provider state using stable operation identity.
6. If provider confirms the effect exists, attach remote reference and persist current/historical receipt as appropriate.
7. If provider proves the effect does not exist, decide whether the same action may be retried under the same approval and idempotency key.
8. If provider state is unavailable or ambiguous, keep RECONCILIATION_REQUIRED and do not issue another non-idempotent request.
9. If remote operation is running, poll the same operation rather than creating a second one.
10. Recheck approval before every further local action, including cancellation, follow-up commit, test dispatch or stage acceptance.

The worker must not reconstruct authorization from a cached queue message. The database projection is authoritative for current permission; the queue only wakes workers.

## 5. Action-specific reconciliation

### 5.1 Git branch creation

GitHub's REST Git References API documents branch creation as creating a Git reference and returns a conflict response when the reference cannot be created. The exact response must not be treated as proof of success or failure without read-back.

Reconciliation protocol:
- branch target name is derived from the frozen approval package and is immutable for the action;
- expected base commit SHA is stored in the action intent;
- after success or timeout, GET the exact branch reference;
- if absent and provider response proves no creation, retry only after fresh approval/fencing check;
- if present and points to the expected base commit, classify as branch-created for this action;
- if present but points elsewhere, classify as CONFLICT/RECONCILIATION_REQUIRED; never force-update;
- if multiple similarly prefixed refs exist, query the exact full ref name, not a prefix match;
- if revocation occurred before dispatch, do not create the branch;
- if revocation occurred after remote acceptance, record the branch as an in-flight historical side effect and do not continue implementation.

A pre-existing branch with the same name is not automatically owned by this action. Verify its creation provenance if available; otherwise require manual reconciliation.

### 5.2 File edit / commit

A file edit may create Git blobs, trees, commits and update a branch reference. A timeout may happen after the commit or ref update succeeds.

Reconciliation protocol:
- bind action to exact path allowlist, expected parent SHA and intended content digest;
- never force-push or force-update a ref;
- read branch head and target file blob after ambiguous outcome;
- if the branch head descends from the expected parent and target file content matches the intended digest, record completion;
- if target path changed independently or branch advanced unexpectedly, stop for review;
- if commit exists but ref update did not occur, do not automatically publish it after revocation;
- if ref update may have occurred but cannot be read, remain UNKNOWN;
- any late successful edit after invalidation is HISTORICAL_ONLY and must not be treated as approved source work.

Do not assume that a remote commit request is idempotent merely because its content is identical. Reconcile the resulting Git objects and reference state.

### 5.3 Test execution

Test dispatch and test completion are distinct:
- dispatch identifies the workflow, requested ref/SHA and run attempt;
- provider acceptance yields a run identifier if available;
- completion requires authoritative run status and conclusion;
- a local timeout does not mean tests did not start;
- duplicate dispatch risk is controlled by reconciling existing runs for the exact workflow/ref/SHA/event context before issuing another dispatch;
- if a run cannot be uniquely attributed, mark RECONCILIATION_REQUIRED;
- a successful run against an obsolete source/test/workflow SHA is historical only;
- test success after revocation cannot authorize source edits, merge or deployment.

The exact workflow API behavior and supported idempotency fields must be verified against the chosen GitHub endpoint before implementation. Do not assume all GitHub endpoints support an idempotency key.

## 6. Cancellation semantics

Cancellation is a request, not a fact, until the remote provider confirms it.

| Situation | Local behavior |
|---|---|
| not dispatched | mark CANCELLED; worker must not send |
| dispatch status uncertain | reconcile before any retry |
| provider accepted and supports cancellation | send cancellation once; poll same operation |
| provider accepted and no cancellation API | mark IN_FLIGHT; wait/reconcile; no new work |
| cancellation request times out | REMOTE_CANCEL_REQUESTED or UNKNOWN; do not assume cancelled |
| provider reports success after cancel request | record success; classify HISTORICAL_ONLY if approval invalid |
| provider reports cancellation | persist REMOTE_CANCELLED receipt |

A cancellation request must use the same remote operation identifier and must not be confused with deletion of evidence.

## 7. Lease expiry and worker fencing

- A lease grants temporary ownership of a local outbox row, not authorization to perform the external action.
- Lease acquisition uses an atomic conditional update and increments a worker fencing token.
- A worker must present the current fencing token when updating local action status.
- A stale worker cannot overwrite the status written by a newer worker.
- Lease expiry does not prove the old worker stopped executing.
- A resumed worker must re-read current lease/fencing state before dispatch.
- If the external provider cannot validate fencing tokens, the local worker must serialize dispatch through a single per-approval executor and reconcile ambiguous sends.

No lease timeout alone can prove an external side effect did not occur.

## 8. Dead-letter and manual recovery

Move an action to manual recovery when:
- remote state cannot be read after bounded retries;
- the provider returns contradictory identifiers or state;
- same branch/ref exists but target SHA differs;
- action is found on a different branch or path;
- workflow run cannot be uniquely attributed;
- a worker repeatedly crashes around the dispatch boundary;
- cancellation is unsupported and revocation occurs during execution;
- the event ledger and remote provider state disagree.

Manual recovery record must include:
- action_id and approval_id;
- last known local state and fencing epoch;
- provider endpoint/action type;
- request digest with secrets removed;
- remote identifiers;
- last successful read-back;
- error and retry history;
- exact question requiring human decision;
- proof that no new action was issued while unresolved.

Manual recovery cannot grant fresh authorization. It can only classify/reconcile historical side effects. A new action requires fresh approval and a new action_id.

## 9. Crash/race trace catalogue

| ID | Failure sequence | Expected terminal/recovery state |
|---|---|---|
| CR01 | crash before request construction | NOT_SENT; fresh gate before retry |
| CR02 | crash after request constructed but before send | NOT_SENT only if instrumentation proves no send |
| CR03 | crash during socket write | SENT_UNKNOWN |
| CR04 | timeout after provider accepted branch creation | reconcile exact ref; no duplicate branch request |
| CR05 | branch created but response lost | GET exact ref; compare expected SHA |
| CR06 | commit created, ref update unknown | inspect commit/tree/ref; do not force update |
| CR07 | test dispatch accepted, run ID response lost | list/query exact workflow/ref/SHA context |
| CR08 | remote action succeeds, worker crashes before receipt | read-back and write one receipt |
| CR09 | revoke before worker final gate | cancel; no dispatch |
| CR10 | revoke after dispatch but before provider acceptance response | UNKNOWN/in-flight; no second request |
| CR11 | lease expires while old worker remains active | stale worker fenced from local writes; reconcile remote send |
| CR12 | cancellation request succeeds but response lost | query same operation cancellation status |
| CR13 | cancellation request rejected because operation already complete | record actual completion; historical-only if invalid |
| CR14 | provider API unavailable for extended period | RECONCILIATION_REQUIRED; stop automation |
| CR15 | provider says branch exists at unexpected SHA | conflict/manual recovery |
| CR16 | test succeeds on old SHA after main drift | historical-only; no stage acceptance |
| CR17 | same queue item delivered twice | same action_id; one remote operation after reconciliation |
| CR18 | outbox scan and queue worker race | one lease owner; one action intent |
| CR19 | worker receives old approval cache after revoke | database projection/fencing rejects |
| CR20 | process restarts after revoke with pending intents | all undispatched intents cancelled/fenced |

## 10. Observability and evidence

Required structured fields:
- action_id, approval_id, stage_id;
- approval state_version and fencing_epoch at admission/dispatch;
- baseline and scope digests;
- worker ID and lease fencing token;
- remote request/operation ID;
- dispatch attempt number;
- request/response timestamps;
- remote state and last reconciliation time;
- current/historical receipt classification;
- stable failure code.

Never log access tokens, secret request headers, raw private payloads or user credentials. Logs are diagnostic evidence, not the authoritative approval event ledger.

Metrics:
- count of UNKNOWN remote outcomes;
- age of oldest RECONCILIATION_REQUIRED action;
- expired leases;
- duplicate deliveries;
- cancelled-before-dispatch intents;
- late completions after revocation;
- repeated remote conflicts;
- manual recovery queue size.

Alert on any action stuck UNKNOWN or RECONCILIATION_REQUIRED beyond the bounded operational threshold. The threshold is a future measured policy, not invented here.

## 11. Acceptance criteria

- [ ] Every action has distinct ADMITTED, DISPATCHED, REMOTE_ACCEPTED and COMPLETED evidence.
- [ ] Timeout is never equated with remote failure.
- [ ] UNKNOWN never triggers a new non-idempotent request.
- [ ] Branch creation is reconciled by exact ref and expected base SHA.
- [ ] File edit is reconciled by path, content digest, parent and branch head.
- [ ] Test dispatch is reconciled by workflow/ref/SHA/run identity.
- [ ] Revocation cancels undispatched work and invalidates late receipts.
- [ ] Cancellation is treated as a request until provider confirmation.
- [ ] Expired worker leases cannot authorize a stale worker.
- [ ] Remote side effects after revocation are retained as historical-only.
- [ ] Manual recovery cannot grant new authorization.
- [ ] CR01–CR20 are represented in future recovery tests.
- [ ] No worker, persistence service, test, branch, source edit or deployment is created in this research batch.

## 12. References and implementation boundary

GitHub documents branch creation as a Git reference operation and exposes read/list/create/update endpoints. The create endpoint documents conflict responses; therefore ambiguous creation should be reconciled by reading the exact reference rather than blindly repeating the request.

Primary references:
- GitHub REST API — Git references: https://docs.github.com/en/rest/git/refs
- GitHub REST API — interacting with the Git database: https://docs.github.com/en/rest/guides/using-the-rest-api-to-interact-with-the-git-database
- PostgreSQL transaction isolation: https://www.postgresql.org/docs/current/transaction-iso.html
- PostgreSQL concurrency control: https://www.postgresql.org/docs/current/mvcc.html

Endpoint-specific behavior must be rechecked at implementation time. No idempotency guarantee is assumed for GitHub operations unless the exact endpoint documentation explicitly states one.

## 13. Current state

- Documentation-only recovery protocol.
- No worker, queue, database, remote action or test was run.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch creation, source edit, PR, merge or deployment is authorized.

## 14. Next batch

**Batch 504 — D-01 G1-A Recovery Runbook, Manual Reconciliation Authority and Evidence Closure Protocol.**

- Define operator runbooks for UNKNOWN, conflict, cancellation and stale worker states.
- Separate read-only diagnosis from permitted recovery actions.
- Specify evidence closure and prohibition on silent retries/cleanup.
- Define escalation, timeout and owner-decision boundaries.
- Documentation-only; no operations, branch, source edit or test execution.

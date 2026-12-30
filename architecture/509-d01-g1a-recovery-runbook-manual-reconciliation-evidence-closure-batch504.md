# D-01 G1-A Recovery Runbook, Manual Reconciliation Authority and Evidence Closure Protocol — Batch 504

**Document ID:** MINDLOOM-ARCH-509  
**Research batch:** 504  
**Status:** IN_RESEARCH / DRAFT — operator runbook design; no operations performed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–508  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batches 502–503 define persistence, outbox, fencing and remote outcome reconciliation. This batch turns those rules into a human-operable recovery protocol.

The runbook separates:
- read-only diagnosis;
- local state repair that is safe only inside a reviewed transaction;
- external side-effect recovery;
- owner decisions;
- fresh authorization for any new action.

Manual intervention is not a bypass around the approval gate. An operator may collect evidence and classify an outcome, but cannot turn UNKNOWN into success, revive a revoked approval, or create new scope by editing a receipt.

The default response to uncertainty is STOP, preserve evidence, and escalate.

## 2. Roles and authority boundaries

| Role | May do | Must not do |
|---|---|---|
| Observer | inspect event/approval/outbox/remote state; capture read-only evidence | mutate state or issue external actions |
| Recovery operator | execute approved read-only reconciliation steps; prepare a proposed classification | retry/create/update/delete remote resources |
| State custodian | apply a reviewed, auditable projection correction only when a formal correction procedure exists | rewrite/delete immutable events or fabricate a provider outcome |
| Owner/approver | decide whether to revoke, reject or issue a fresh approval under a new ID | retroactively authorize an action that already occurred |
| Reviewer | verify evidence and approve stage acceptance only under current valid approval | accept stale/invalidated receipts |
| Worker/service identity | execute only a previously admitted and currently fenced action | use cached approval or broaden scope |

A single person may hold more than one operational role only if separation-of-duties policy explicitly allows it. The system must preserve who performed each action and under which authority.

## 3. Recovery classification

| Class | Condition | Default state | Automation |
|---|---|---|---|
| RCV-01 | event committed, client response lost | DUPLICATE_ON_RETRY | return original outcome |
| RCV-02 | action intent pending, never claimed | PENDING | fresh gate then dispatch if still authorized |
| RCV-03 | claim lease expired before dispatch | CLAIM_EXPIRED | reclaim with new fencing token and fresh gate |
| RCV-04 | dispatch marker exists, remote result unknown | SENT_UNKNOWN | read-only reconcile; no blind retry |
| RCV-05 | remote operation found and matches intent | REMOTE_ACCEPTED/COMPLETED | persist reconciled receipt |
| RCV-06 | remote operation found but differs | CONFLICT | stop and escalate |
| RCV-07 | revoke/stale/expiry before dispatch | CANCELLED | no dispatch |
| RCV-08 | revoke/stale/expiry after dispatch | IN_FLIGHT/HISTORICAL_ONLY | reconcile/cancel if supported |
| RCV-09 | provider unavailable | RECONCILIATION_REQUIRED | bounded read-only retry only |
| RCV-10 | event ledger and projection disagree | INTEGRITY_INCIDENT | freeze all gated actions |
| RCV-11 | duplicate event ID with different payload | CONFLICT | reject; preserve both evidence items |
| RCV-12 | stale worker attempts write/dispatch | FENCED_WORKER | reject and alert |
| RCV-13 | test result belongs to obsolete SHA | HISTORICAL_ONLY | preserve; no stage acceptance |
| RCV-14 | cancellation outcome uncertain | CANCEL_UNKNOWN | reconcile same remote operation |
| RCV-15 | branch/ref exists at unexpected SHA | REMOTE_CONFLICT | no force update; owner/reviewer decision |

## 4. Standard incident runbook

### Step 0 — Stop new side effects

- Pause or disable only the affected worker/action stream through an already authorized operational control.
- Do not delete queue messages or outbox rows.
- Do not rotate branch names or generate new action IDs to bypass a stuck action.
- Do not force-push, force-update refs, rewrite commits or clean up remote artifacts.
- Preserve current event, projection, outbox, worker and remote identifiers.

If no safe pause control exists, stop the worker process through the documented service-control mechanism only if that action is already authorized; otherwise escalate to the owner/operator with platform authority.

### Step 1 — Capture local evidence (read-only)

Collect:
- approval_id and stage_id;
- current approval_state, state_version and fencing_epoch;
- event stream sequence and event IDs involved;
- action_id and outbox status;
- worker lease owner, lease expiry and fencing token;
- baseline and scope digests;
- last successful local transaction receipt;
- dispatch attempt number and timestamps;
- remote request/operation identifier if available;
- last known provider response and error code.

Capture a consistent snapshot or transactionally consistent read. Do not infer event order from timestamps if stream sequence is available.

### Step 2 — Capture provider evidence (read-only)

For GitHub-related actions:
- query the exact full branch ref, not a prefix match;
- read the referenced commit SHA and parent relationship;
- inspect the exact target path/blob/content digest;
- query the exact workflow/run identity for workflow, ref, SHA and attempt;
- capture API status, response identifiers and retrieval time.

Read-only provider evidence must not create, update, delete, dispatch, cancel or rerun anything.

### Step 3 — Compare evidence

Classify the action as one of:
- NOT_SENT_PROVEN;
- REMOTE_ACCEPTED;
- REMOTE_COMPLETED;
- REMOTE_FAILED_PROVEN;
- REMOTE_CANCELLED_PROVEN;
- SENT_UNKNOWN;
- CONFLICT;
- RECONCILIATION_REQUIRED.

If any required fact is missing, retain UNKNOWN/RECONCILIATION_REQUIRED. Do not choose the most convenient outcome.

### Step 4 — Check authorization freshness

Even for a read-only reconciliation:
- verify whether the approval has been revoked, rejected, expired or made stale;
- verify main/source/test/workflow/dependency baseline;
- verify action scope and expected branch/path/SHA;
- verify no newer fencing epoch exists.

A successful remote effect may be historical even when it matches the original intent.

### Step 5 — Prepare a recovery recommendation

The operator may prepare one of:
- confirm prior action completed;
- confirm action did not occur;
- mark action cancelled;
- mark action historical-only;
- retain UNKNOWN and wait for provider availability;
- escalate a conflict for owner decision.

The recommendation is not itself a state transition or authorization.

### Step 6 — Apply only an authorized correction

A state correction requires:
- explicit correction policy;
- exact source/provider evidence;
- immutable correction event referencing the original record;
- current operator authorization;
- atomic update to derived projection;
- before/after receipt and audit trail.

Never update or delete the original event to make the history appear consistent.

### Step 7 — Close or escalate

Close only when:
- all required evidence is captured;
- remote outcome is authoritative or explicitly remains UNKNOWN;
- action status and approval status are consistent;
- no stale worker can dispatch;
- any late result is marked historical-only;
- owner/reviewer decision is recorded where required.

If unresolved, keep the incident open with a named next observation condition, not an invented deadline.

## 5. Read-only versus side-effect operation matrix

| Operation | Classification | Allowed during recovery by default? |
|---|---|---:|
| Read approval state/events | read-only | yes |
| Read outbox/action receipt | read-only | yes |
| Read exact Git ref | read-only | yes |
| Read commit/tree/blob | read-only | yes |
| Read workflow run | read-only | yes |
| Query provider operation status | read-only | yes |
| Recompute local digests from captured evidence | local computation | yes |
| Pause worker using existing safe control | operational side effect | only under existing service authority |
| Cancel remote operation | external side effect | no, unless separately approved and provider-supported |
| Create branch | external side effect | no |
| Update branch/ref | external side effect | no |
| Commit file change | external side effect | no |
| Dispatch/rerun workflow | external side effect | no |
| Delete branch/ref or remote artifact | destructive side effect | no |
| Rewrite event/projection history | integrity violation | never |

## 6. Incident-specific procedures

### 6.1 UNKNOWN remote outcome

1. Keep status SENT_UNKNOWN or RECONCILIATION_REQUIRED.
2. Query the same remote operation identity.
3. Do not create a new action_id or idempotency key.
4. If provider state is unavailable, schedule a read-only retry under bounded backoff.
5. If still ambiguous, require human reconciliation.
6. Preserve the exact query/response evidence and timestamps.
7. Only an authoritative provider result can resolve UNKNOWN.

### 6.2 Branch conflict

1. Read exact ref and target commit SHA.
2. Compare with expected base SHA and action receipt.
3. If exact match and provenance is attributable, record existing operation.
4. If ref points elsewhere or provenance is unknown, classify CONFLICT.
5. Do not force-update or delete the branch.
6. Owner decides whether to abandon the action or issue a new approval with a new branch name and new baseline.

### 6.3 File edit conflict

1. Read exact branch head and target blob.
2. Compare path, content digest, expected parent and commit ancestry.
3. If content differs, stop.
4. Do not overwrite or reset remote content.
5. Preserve any commit that may already exist.
6. Require new owner decision for any new edit action.

### 6.4 Test run ambiguity

1. Query runs by exact workflow/ref/SHA and event context.
2. Verify run identity and attempt.
3. Do not rerun merely because the caller timed out.
4. If multiple plausible runs exist, mark ambiguous and escalate.
5. If source/test/workflow SHA is stale, mark historical-only even if conclusion is success.

### 6.5 Stale worker

1. Compare worker lease token to current lease/fencing token.
2. Reject local state writes from stale token.
3. Verify whether the worker crossed the external dispatch boundary.
4. If not sent, cancel/fence.
5. If sent/unknown, reconcile remote state.
6. Record stale-worker incident and alert.

### 6.6 Event/projection inconsistency

1. Freeze all action admission for the affected approval stream.
2. Read immutable event log and projection history.
3. Recompute expected projection using the approved pure transition oracle version.
4. Compare state_version, stream_sequence and event outcomes.
5. Do not rewrite history.
6. Prepare a correction event or projection rebuild proposal for independent review.
7. Resume only after integrity verification and fresh owner approval if the prior approval became invalid.

## 7. Manual authority and prohibited shortcuts

Manual operators cannot:
- change REVOKED/STALE/EXPIRED/REJECTED to APPROVED;
- mark UNKNOWN as success without provider evidence;
- use a successful test to override revocation;
- create a new branch or commit during recovery;
- force-update a branch to match the expected SHA;
- delete a conflicting remote resource;
- change the approved file list or action allowlist;
- reuse an approval_id for a new baseline;
- treat a correction event as owner approval;
- use an old worker lease or cached token;
- accept a historical-only receipt.

Any such attempt is a security/integrity incident and must be recorded.

## 8. Escalation matrix

| Trigger | Escalate to | Required decision |
|---|---|---|
| approval revoked/stale/expired | owner | whether to abandon or issue fresh approval |
| branch/ref mismatch | owner + repository reviewer | abandon or prepare new scope |
| file content conflict | owner + code reviewer | no overwrite; decide new work package |
| workflow run ambiguous | CI/repository operator | identify authoritative run or retain unknown |
| provider unavailable | service owner | wait/retry read-only or maintain hold |
| event/projection mismatch | state custodian + independent reviewer | approve projection rebuild/correction |
| stale worker dispatch attempt | service operator + security reviewer | contain worker and reconcile effect |
| remote completion after revoke | owner + reviewer | historical classification; no continuation |
| missing actor/approval evidence | owner/security reviewer | reject approval evidence or restart process |

Escalation cannot broaden G1-A authority.

## 9. Evidence closure record

Required fields:
- incident_id;
- approval_id and action_id;
- stage and baseline identifiers;
- incident classification;
- initial local state;
- immutable event IDs and sequence range;
- provider evidence references and capture times;
- reconciliation steps performed;
- all retry/dispatch/cancel attempts;
- worker lease/fencing history;
- final action state;
- final receipt classification;
- unresolved uncertainties;
- operator identity/reference and role;
- reviewer decision;
- closure timestamp;
- whether fresh owner approval is required.

A closure record summarizes evidence; it does not replace the immutable event ledger or prove approver identity.

## 10. Closure criteria

An incident may be CLOSED only if:
- no untracked external side effect remains plausible, or it is explicitly retained as UNKNOWN with an approved open-risk disposition;
- no stale worker can dispatch;
- local approval/event/outbox state is internally consistent;
- remote provider state has been reconciled where possible;
- historical-only receipts cannot satisfy stage acceptance;
- evidence is complete and immutable;
- all required owner/reviewer decisions are recorded.

A CLOSED incident does not imply G1-A is approved or stage accepted.

## 11. Recovery runbook acceptance tests (future, not executed)

- [ ] Each RCV-01–RCV-15 class has an operator decision path.
- [ ] Read-only recovery commands cannot mutate remote state.
- [ ] Every unknown outcome remains non-authorizing.
- [ ] Conflicting branch/path/run evidence blocks closure without a decision.
- [ ] Stale worker is fenced before any new dispatch.
- [ ] Manual correction appends evidence; it does not rewrite original events.
- [ ] Recovery never expands the exact G1-A allowlist.
- [ ] Owner approval is required for a new action after invalidation.
- [ ] Incident closure and stage acceptance are separate states.
- [ ] No operational action occurs during documentation of this runbook.

## 12. Current state

- Documentation-only recovery runbook.
- No incident, manual recovery, cancellation, branch, test, source edit or service operation was performed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch creation, source edit, PR, merge or deployment is authorized.

## 13. Next batch

**Batch 505 — D-01 G1-A Evidence Package Integrity, Retention, Redaction and Audit-Chain Verification.**

- Define evidence package schema and immutable artifact identity.
- Specify retention, redaction and least-privilege access controls.
- Define digest chaining and verification limits without overstating cryptographic assurance.
- Specify audit completeness and export/review requirements.
- Documentation-only; no evidence package, artifact store or access policy is created.

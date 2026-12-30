# D-01 G1-A Action Failure Taxonomy, Partial-Commit Recovery and Post-Execution Reconciliation Protocol — Batch 541

**Document ID:** MINDLOOM-ARCH-546  
**Research batch:** 541  
**Status:** IN_RESEARCH / DRAFT — failure/recovery design; no action or recovery executed  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–545  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

A failed API response does not prove that an operation had no effect. GitHub may have accepted a ref update before the client lost the response; Render may have queued a deploy while the request timed out; Supabase may have applied some migration statements before a connection failed.

This batch defines a conservative recovery model:
- classify the failure stage before deciding recovery;
- inspect provider state using a separately approved read path;
- distinguish NO_EFFECT_PROVEN, COMMITTED, PARTIAL_COMMIT and UNKNOWN;
- never blindly retry a mutative operation;
- prefer forward recovery when rollback is destructive or incomplete;
- require a separate approval for rollback, migration repair or compensating writes;
- close an action only after provider state and post-action evidence agree.

Official provider behavior matters:
- GitHub branch refs are mutable pointers; updates can require fast-forward semantics when `force=false`.
- Render deploys are asynchronous; failed deploys can leave the prior deploy serving, and rolling deployments may have overlapping instances.
- Render rollback does not revert all saved service configuration, and triggering rollback disables automatic deploys.
- Supabase migration history records successfully applied versions, and `db push` skips migrations already recorded; remote migration history and Git migration files are separate systems.

## 2. Recovery state model

States:
- F0 NOT_STARTED;
- F1 ACTION_SUBMITTED;
- F2 PROVIDER_ACCEPTED;
- F3 PROVIDER_RUNNING;
- F4 PROVIDER_COMMITTED;
- F5 POSTCHECK_PENDING;
- F6 VERIFIED_SUCCESS;
- F7 NO_EFFECT_PROVEN;
- F8 PARTIAL_COMMIT;
- F9 UNKNOWN_OUTCOME;
- F10 COMPENSATION_REVIEW;
- F11 FORWARD_RECOVERY_REVIEW;
- F12 HUMAN_INTERVENTION;
- F13 RECOVERY_EXECUTING;
- F14 RECOVERY_VERIFIED;
- F15 CLOSED;
- FX ABORTED.

Rules:
- F7 requires affirmative provider evidence that no effect occurred.
- F8 requires evidence that some, but not all, intended effects occurred.
- F9 is the default when the outcome cannot be established.
- F10/F11 are planning/review states; they do not execute recovery.
- F13 requires a new action envelope and approval for the recovery action.
- F14 requires independent before/after verification.
- F15 requires an immutable final receipt and post-action evidence package.

## 3. Failure taxonomy

### 3.1 Transport and request failures
- FAI001 DNS/connect failure before request dispatch;
- FAI002 TLS/connection failure after request may have been sent;
- FAI003 request timeout with no response;
- FAI004 response timeout after provider accepted request;
- FAI005 401/403 authentication/permission rejection;
- FAI006 409/412 conflict/precondition failure;
- FAI007 429/5xx rate-limit/provider failure;
- FAI008 malformed/truncated provider response;
- FAI009 response received but receipt persistence failed.

### 3.2 Provider execution failures
- FAI010 operation accepted but queued;
- FAI011 operation running then failed;
- FAI012 operation partially applied;
- FAI013 operation completed but postcheck failed;
- FAI014 operation completed on wrong resource/revision;
- FAI015 concurrent provider operation superseded/overlapped;
- FAI016 rollback/recovery operation failed;
- FAI017 provider reports success but live state does not match;
- FAI018 provider reports failure but side effects are present.

### 3.3 Evidence and reconciliation failures
- FAI019 provider operation ID missing;
- FAI020 before-state anchor unavailable;
- FAI021 after-state anchor unavailable;
- FAI022 package snapshot drifted;
- FAI023 migration history and schema disagree;
- FAI024 deployment record and live-serving revision disagree;
- FAI025 Git ref and expected commit disagree;
- FAI026 recovery approval absent/expired;
- FAI027 compensation would destroy later valid work;
- FAI028 post-action evidence incomplete.

## 4. Global recovery decision matrix

| Observed outcome | Classification | Permitted next step | Forbidden |
|---|---|---|---|
| Request definitely never dispatched | NO_EFFECT_PROVEN | retry only if same action envelope remains valid and operation is retry-safe | assume this from a generic timeout |
| Provider explicitly rejects before action | NO_EFFECT_PROVEN if response semantics prove no effect | correct request/permission under new approval | repeat unchanged request blindly |
| Provider accepted and returned operation ID | COMMITTED/IN_PROGRESS | poll read-only status endpoint within budget | send duplicate operation |
| Provider state exactly matches intended effect | COMMITTED | run postchecks and close only after evidence review | report success from HTTP 200 alone |
| Provider state partially matches | PARTIAL_COMMIT | freeze, preserve evidence, human review | automatic rollback or rerun |
| Provider state cannot be read | UNKNOWN_OUTCOME | stop and obtain approved read path/owner help | assume success or failure |
| State differs from expected and contains unrelated changes | CONFLICT | preserve both states and require owner/reviewer | overwrite or force-update |
| Recovery action needed | HUMAN_INTERVENTION | prepare new exact recovery envelope | reuse original approval |

## 5. GitHub partial-commit recovery

GitHub Git Database operations may involve several stages:
1. create blob/tree objects;
2. create commit object;
3. create/update branch ref.

The branch ref update is the point at which the new commit becomes reachable through that branch. Git objects created before a failed ref update may remain unreachable; do not assume the branch changed.

GitHub's ref API documents that branch refs can be created/updated and that `force=false` requires a fast-forward update. The default is non-force. [GitHub Git references API](https://docs.github.com/en/rest/git/refs).

### 5.1 Failure cases

| Failure | Classification | Reconciliation |
|---|---|---|
| blob/tree creation failed | NO_EFFECT_PROVEN for branch ref; object state may be partial | read branch ref; do not create a new branch automatically |
| commit created, ref update never submitted | NO_EFFECT_PROVEN for branch; orphan object possible | verify branch ref remains at expected SHA |
| ref update returns 200 with expected SHA | COMMITTED | verify ref and tree/blob digests |
| ref update response lost | UNKNOWN_OUTCOME | read exact ref and compare target commit SHA |
| ref update returns 409/422 | CONFLICT/NO_EFFECT_PROVEN depending provider semantics | read current ref; compare expected parent and target |
| ref points to unexpected commit | CONFLICT | freeze; preserve unexpected commit and ref history |
| branch update includes files outside allowlist | PARTIAL_COMMIT/security failure | stop, do not force reset; require owner recovery decision |

### 5.2 Safe recovery
- Never force-push or force-update the branch as automatic recovery.
- If the ref still points to the expected base SHA and provider evidence proves no write occurred, a retry may be considered only with a fresh action envelope and approval.
- If the ref points to the intended commit, treat as committed even if the original response was lost.
- If the ref points to a different commit, do not overwrite; preserve it and require a human review.
- If an unwanted commit is already reachable, a revert is a new forward commit and requires separate approval.
- Never delete the branch or rewrite history to "undo" a partially completed action without a distinct recovery plan.

### 5.3 GitHub postchecks
- branch ref exact SHA;
- commit parent SHA equals approved base;
- tree contains only allowlisted paths;
- blob digests match approved content;
- required CI/status checks refer to the resulting commit;
- branch protection/ruleset state unchanged unless explicitly included.

## 6. Render deployment partial-commit recovery

Render deploys are asynchronous. Render documents that a service may keep its previous successful deploy serving if a new build/deploy fails. For multi-instance services, rollout proceeds instance by instance; a failed new instance can cause the deploy to be cancelled and previous instances retained. [Render deploys](https://render.com/docs/deploys).

Render's rollback behavior has important limits:
- rollback reuses a target deploy's artifact and selected configuration;
- rollback does not revert all saved service configuration;
- triggering a rollback disables auto-deploys, even if the rollback later fails;
- a later normal deploy may reapply the service's current saved configuration. [Render rollbacks](https://render.com/docs/rollbacks).

### 6.1 Failure cases

| Failure | Classification | Reconciliation |
|---|---|---|
| deploy trigger definitely rejected | NO_EFFECT_PROVEN | verify no new deploy ID exists |
| trigger response lost | UNKNOWN_OUTCOME | list deploys for exact service and inspect commit/status |
| deploy queued | IN_PROGRESS | poll deploy ID; do not submit duplicate |
| build failed | NO_NEW_LIVE_DEPLOY only if provider confirms prior live deploy remains | verify current live deploy ID/commit |
| deploy succeeded but health check fails | PARTIAL_COMMIT or FAILED_LIVE depending traffic state | identify live-serving deploy and instance health |
| new deploy active but some instances old | ROLLING/IN_PROGRESS | wait for provider convergence evidence |
| rollback trigger accepted | IN_PROGRESS | poll rollback deploy and live badge |
| rollback completed but saved config still changed | PARTIAL_RECOVERY | inspect config revision; separate config revert approval required |

### 6.2 Safe recovery
- Do not trigger another deploy when the first outcome is unknown.
- Query the exact service's deploy history and current live deployment.
- If a failed deploy never became live and the previous deploy remains healthy, preserve that state; do not rollback unnecessarily.
- If a bad deploy is live, rollback requires a separate R6 approval and exact target deploy ID.
- Before rollback, inspect whether the target deploy is eligible and whether the service runtime/artifact still matches.
- After rollback, verify live deploy, health, auto-deploy setting and saved service configuration separately.
- Do not assume rollback restores environment variables or all service settings.
- Re-enabling auto-deploy is a separate configuration action and requires separate approval.
- If the rollback triggers but fails, stop and require human recovery; do not loop rollback attempts.

### 6.3 Render postchecks
- deploy ID and status;
- current Live deploy ID/commit;
- instance health and rollout completion where exposed;
- service health endpoint;
- current config revision;
- auto-deploy state;
- environment group linkage and key names (values prohibited);
- no unexpected second queued deploy.

## 7. Supabase migration partial-commit recovery

Supabase tracks applied migrations in `supabase_migrations.schema_migrations`. The CLI compares local migration files with remote history, applies migrations not recorded as applied and records successful migration versions. Supabase recommends one person pushing migrations at a time and warns that direct remote schema edits bypass migration history and can create sync errors. [Supabase database migrations](https://supabase.com/docs/guides/deployment/database-migrations) [Supabase CLI db push](https://supabase.com/docs/reference/cli/supabase-status).

### 7.1 Critical distinction
Migration history and live schema are two different evidence sources:
- history can say a migration is applied while manual schema drift exists;
- schema can contain some intended objects even when migration history is missing;
- a failed connection can occur before, during or after provider execution;
- a migration may include statements with different transaction/locking behavior.

Never infer full rollback or atomicity unless the exact migration runner and SQL semantics prove it for that migration.

### 7.2 Failure cases

| Failure | Classification | Reconciliation |
|---|---|---|
| migration request definitely rejected before execution | NO_EFFECT_PROVEN | verify history and schema remain at before-state |
| migration request accepted, response lost | UNKNOWN_OUTCOME | read migration history and schema fingerprint |
| migration recorded applied and schema matches | COMMITTED | verify constraints/RLS/functions and application compatibility |
| migration history absent, schema partially changed | PARTIAL_COMMIT | stop; DB owner inspects exact statement effects |
| migration history says applied, schema differs | CONFLICT | investigate manual DDL, drift or migration mismatch |
| source blob digest differs from the approved frozen Git baseline, or migration version/name history conflicts | CONFLICT/FAILED | do not repair history automatically; provider migration-list comparison does not itself attest SQL checksums |
| migration runner fails after some statements | PARTIAL_COMMIT unless transaction semantics prove rollback | preserve DB state and require recovery plan |
| migration repair requested | HIGH-RISK ACTION | separate approval; repair history only after schema truth is established |

### 7.3 Safe recovery
- Do not automatically rerun a migration after timeout or connection loss.
- First inspect the exact target project/database identity.
- Read migration history and compare version/name/order with the approved source set; verify source SQL blob digests separately against the frozen Git baseline. Do not claim the remote migration history contains a checksum unless a separate provider attestation proves it.
- Compare before/after schema fingerprints and relevant object definitions.
- Determine whether the migration runner rolled back the transaction or left partial effects; do not assume.
- If no effect is proven and the migration is still pending, a retry requires a new approval and fresh preflight.
- If partially applied, prepare a forward-recovery migration that is safe against the observed current state; do not edit an already-applied migration file.
- If the schema is correct but migration history is wrong, migration repair may be considered only after a separate DB-owner approval and documented proof that the schema state matches the intended migration.
- Never use `migration repair` as a shortcut to make a failed migration appear successful.
- Restore/PITR is a destructive/high-impact recovery action; it requires backup-point selection, data-loss window analysis, owner approval and a separate execution plan.

### 7.4 Supabase postchecks
- exact project ref and database identity;
- migration history version/name/timestamp rows and separately computed source blob digests;
- schema fingerprint and object definitions;
- RLS enabled/forced and policies;
- role/grant/function state;
- no application/student rows captured;
- application compatibility and health after migration;
- backup/PITR state if used.

## 8. Compensation versus forward recovery

### 8.1 Compensation
Compensation is a new action intended to counteract an earlier effect. It is not a time machine and may itself have side effects.

Examples:
- GitHub revert commit;
- Render rollback to prior deploy;
- Supabase restore/PITR or compensating migration.

Compensation always requires:
- exact current state;
- separate approval;
- action envelope;
- impact analysis;
- rollback/recovery plan;
- post-action verification.

### 8.2 Forward recovery
Prefer forward recovery when:
- state contains valid subsequent work;
- rollback would discard user data or later commits;
- schema changes are not safely reversible;
- Render rollback does not restore saved configuration;
- provider operation has already partially completed.

Forward recovery is still a mutative operation and requires approval.

### 8.3 Human intervention mandatory
- unexpected resource identity;
- unapproved content/configuration change;
- partial DB migration;
- conflicting migration history/schema;
- unknown production deploy state;
- any secret/student data exposure;
- missing before-state anchor;
- operation receipt/signature failure;
- multiple valid but conflicting recovery choices.

## 9. Recovery authorization and one-time envelope

A recovery action must reference:
- original action_id and receipt;
- exact failure code and state classification;
- current provider snapshot package digest;
- target recovery resource ID;
- expected current state;
- exact compensating/forward action;
- explicit data-loss/availability impact;
- recovery window and operation budget;
- separate owner approvals and independent reviewer;
- new one-time action nonce.

The original approval cannot be reused for recovery unless the original approval explicitly listed that exact recovery action and the recovery envelope remains within its unexpired scope. Default is new approval.

## 10. Post-execution reconciliation and closure

An action can be CLOSED only when:
- provider reports final operation state;
- resource identity matches;
- expected after-state is observed;
- before/after anchors are preserved;
- no unrelated resource changed;
- relevant health checks pass;
- migration/deployment/config consistency is verified;
- receipt signature and hash chain validate;
- any failure findings are closed with evidence;
- independent reviewer accepts the exact post-action package digest.

Statuses:
- SUCCESS_VERIFIED;
- FAILED_NO_EFFECT;
- FAILED_PARTIAL;
- RECOVERY_REQUIRED;
- UNKNOWN;
- REJECTED;
- CLOSED_WITH_ACCEPTED_NONCRITICAL_RISK.

UNKNOWN and FAILED_PARTIAL cannot be marked successful. ACCEPTED_NONCRITICAL_RISK cannot close a critical security gate.

## 11. Failure codes

- REC001 — action outcome unknown.
- REC002 — provider accepted but operation ID missing.
- REC003 — Git ref moved to unexpected commit.
- REC004 — GitHub non-fast-forward/conflict.
- REC005 — Render deploy queued/overlapped.
- REC006 — Render previous deploy still live after failed build.
- REC007 — Render rollback did not restore saved config.
- REC008 — Render auto-deploy disabled by rollback and not reviewed.
- REC009 — Supabase migration history/schema mismatch.
- REC010 — migration partially applied.
- REC011 — source migration blob digest mismatch or migration version/name provenance conflict.
- REC012 — migration repair proposed without schema proof.
- REC013 — backup/PITR recovery data-loss window unapproved.
- REC014 — recovery action attempted with original approval only.
- REC015 — compensating action would overwrite valid later work.
- REC016 — post-action health check failed.
- REC017 — after-state anchor missing.
- REC018 — operation receipt incomplete/invalid.
- REC019 — recovery attempted without human intervention where required.
- REC020 — action closed while status UNKNOWN/PARTIAL.

## 12. Acceptance criteria

- [ ] Every action failure is classified by stage and provider.
- [ ] Unknown outcomes trigger read-only reconciliation, not blind retry.
- [ ] GitHub branch ref updates use non-force semantics and exact SHA checks.
- [ ] Render deploy status, live-serving revision, overlap policy and rollback effects are verified separately.
- [ ] Render rollback saved-config/autodeploy side effects are included.
- [ ] Supabase migration history and schema are independently checked.
- [ ] Partial migration is never blindly rerun or automatically repaired.
- [ ] Migration repair requires separate DB-owner approval and schema proof.
- [ ] Compensation and forward recovery require exact new action envelope.
- [ ] Post-action receipt, health, anchors and independent acceptance are mandatory.
- [ ] UNKNOWN/PARTIAL cannot be closed as success.
- [ ] No action or recovery operation is performed in this batch.

## 13. Current state

- Documentation-only provider failure taxonomy and partial-commit recovery protocol.
- No GitHub ref operation, Render deploy/rollback or Supabase migration/query was executed.
- No recovery, compensation, migration repair or workflow action occurred.
- No executor, credential, source, branch, PR, database, merge or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Next batch

**Batch 542 — D-01 G1-A Recovery Test Matrix, Failure-Injection Scenarios and Provider-Specific Acceptance Evidence.**

- Define non-production failure-injection cases for GitHub ref writes, Render deploy transitions and Supabase migrations.
- Specify test environments, safe fixtures, expected state transitions and exact acceptance receipts.
- Distinguish deterministic simulation from actual provider integration tests.
- Define destructive-test exclusions and production safety controls.
- Documentation-only; no test execution, provider mutation or implementation.

# D-01 G1-A Action Execution Isolation, Credential Separation and Non-Repudiable Operation Receipt Design — Batch 540

**Document ID:** MINDLOOM-ARCH-545  
**Research batch:** 540  
**Status:** IN_RESEARCH / DRAFT — executor security and receipt design; no credential creation or executor implementation  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–544  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Evidence collection, verification and action execution must run as three separate trust domains:

1. **Collector:** read-only credentials and approved provider/resource allowlist.
2. **Verifier/reviewer:** receives sanitized evidence and verifies schemas, hashes, signatures and claims; no provider credential.
3. **Action executor:** receives only an exact, one-time action envelope and action-specific credentials after G12 approval and fresh preflight.

The model/chat session must never become an ambient shell with access to provider secrets. The executor must not inherit collector credentials, repository secrets, Render environment values, Supabase service-role keys or developer machine environment variables.

Credential lifetimes and scope differ by provider:
- GitHub App installation access tokens are repository/permission-scoped and expire after one hour.
- Supabase PATs can be scoped to selected organizations/projects/permissions and given a custom expiry; scoped PATs do not exceed the user's own authority.
- Render API keys are workspace-scoped and permissioned; official documentation describes immediate revocation, but does not establish a universal automatic expiry. Treat them as long-lived until revoked unless the provider contract for a particular credential says otherwise.

This batch specifies a design only. No credential was created, inspected, copied or used.

## 2. Three-plane trust separation

### 2.1 Collection plane
- read-only identity;
- one owner-confirmed resource scope;
- no write permissions;
- no secret-value read;
- no workflow dispatch, deploy or migration;
- output is sanitized evidence records.

### 2.2 Verification plane
- offline, deterministic and network-isolated by default;
- receives sanitized evidence package only;
- no GitHub/Render/Supabase tokens;
- no access to application databases;
- validates JSON Schema, JCS, digests, DSSE, provenance, claims, freshness and completeness;
- signs only a verifier receipt if the verifier's identity/key policy has been approved.

### 2.3 Execution plane
- separate ephemeral runtime;
- no access to the collector's credential store;
- no developer home directory or local `.env`;
- receives one exact action envelope;
- receives only the required action credential(s);
- provider egress allowlist is limited to the target API/resource;
- no generic shell or arbitrary URL fetch;
- emits signed operation receipt and post-action evidence.

### 2.4 Separation invariants
- Collector credentials cannot write.
- Verifier has no provider credentials.
- Executor cannot broaden the action envelope.
- Model-generated arguments are treated as untrusted until schema-validated and preflight-approved.
- Secrets are injected at the last responsible moment and never returned to the model or logs.
- No plane can silently impersonate another plane.

## 3. Credential classes and lifecycle

### 3.1 GitHub
Preferred action credential: GitHub App installation access token:
- exact repository allowlist;
- exact permission subset;
- short-lived, with official documentation specifying one-hour expiry;
- token response includes expiry, permissions and repository scope;
- installation token may be revoked before expiry;
- app private key remains in a credential broker and is never given to the executor.

The token minting service must restrict both repository IDs and permissions. Omitting a repository list can grant access to every repository available to the app installation, so explicit repository IDs are required. [GitHub installation token documentation](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app).

Do not use a user PAT with broad account access as the default executor credential. If a PAT is unavoidable, require fine-grained repository selection, minimum permissions, expiry and independent attestation.

### 3.2 Render
Render API keys:
- are scoped to a workspace;
- can be granted resource permissions;
- are secret credentials;
- can be revoked immediately;
- must not be placed in source, chat, CI logs or evidence artifacts.

Render's documentation distinguishes service, deployment, environment group and environment variable/secret-file permissions. Read access to environment group variables/secret files can reveal values. Therefore the executor must never inherit broad environment-read permissions unless a specific action requires them and the exact secret exposure is explicitly approved. [Render API keys](https://render.com/docs/api-keys).

Render has announced scoped API keys in private beta; do not assume action-level scoped keys are available to this account. The credential broker must inspect the actual supported permission model before use. [Render scoped API keys announcement](https://render.com/blog/scoped-api-keys-private-beta).

If the available Render key is long-lived:
- owner provisions it outside the chat;
- restrict to one workspace and minimum action permissions;
- inject only for the approved operation;
- revoke immediately after use where operationally safe;
- record key identifier/permission manifest, not key value;
- verify revocation status after operation.

### 3.3 Supabase Management API
Preferred management credential: scoped Supabase PAT or OAuth token:
- one selected organization/project;
- only required permission capabilities;
- explicit expiry;
- no legacy full-access token;
- no permission to retrieve JWT signing keys or secrets unless the exact action requires it and is separately approved.

Supabase states scoped PATs can be limited by organization/project and permission; their authority is bounded by the user's own role. Custom expiry is supported, and the token's scope should match the automation task. [Supabase PATs](https://supabase.com/docs/guides/platform/personal-access-tokens).

For DB migration:
- prefer the provider migration mechanism with a dedicated migration permission/role;
- do not use the application service-role key as the executor credential;
- do not reuse a broad management PAT for direct SQL unless that is the documented, approved path;
- use a separate database role with only the exact DDL privileges required for the migration;
- no superuser, BYPASSRLS or broad read-all membership unless the migration operation explicitly requires a privilege and an owner/security reviewer approves it.

### 3.4 Credential lifecycle state machine
- C0 NOT_PROVISIONED;
- C1 SCOPE_DEFINED;
- C2 OWNER_PROVISIONED;
- C3 PERMISSION_ATTESTED;
- C4 HELD_IN_BROKER;
- C5 ISSUED_TO_EXECUTOR;
- C6 ACTION_IN_PROGRESS;
- C7 EXPIRED/REVOKED;
- C8 POST_ACTION_VERIFIED;
- C9 CLOSED.

Credential transitions are separate from approval states. A valid approval does not mean a credential is available; a valid credential does not mean an action is approved.

## 4. Credential broker contract

A future broker must:
- authenticate executor identity;
- validate action envelope and approval;
- validate exact target resource IDs;
- mint/retrieve only the required scoped credential;
- set expiry no later than the action window where provider supports it;
- deliver credential over a protected channel or ephemeral process environment;
- never persist credential in action receipt;
- revoke/expire credential after operation;
- return a non-secret credential receipt with provider, key ID, scope, permissions, expiry and revocation status.

The broker must refuse:
- wildcard repository/service/project scope;
- broad legacy Supabase PAT;
- GitHub installation token without explicit repository IDs;
- Render key with unapproved environment secret read;
- credential permission set wider than action envelope;
- expired/revoked owner authority;
- missing action approval.

No broker or token-minting service is implemented here.

## 5. Executor isolation controls

### 5.1 Runtime isolation
- ephemeral container/VM or equivalent isolated process boundary;
- read-only base filesystem;
- bounded writable scratch directory;
- no mount of developer home, repository credentials, SSH agent, browser profile or local env files;
- no Docker socket/host control socket;
- no privileged container mode;
- non-root user;
- CPU/memory/disk/process/time limits;
- network egress allowlist by provider hostname and required API route;
- DNS rebinding and redirect targets validated;
- TLS certificate verification enabled;
- no arbitrary outbound network or user-supplied URL.

### 5.2 Input handling
- parse action envelope using strict versioned schema;
- reject unknown critical fields;
- normalize and validate provider/resource IDs;
- use structured API clients, not shell command concatenation;
- parameterize SQL and prohibit arbitrary SQL text;
- no dynamic script generation from model output;
- verify expected-before state before any operation;
- check one-time nonce/action counter before dispatch.

### 5.3 Secret handling
- inject secret only after all preflight checks pass;
- no secret in command-line arguments;
- no secret in process title, exception text, debug trace, environment dump or telemetry;
- disable core dumps and crash dumps containing process memory;
- do not print request headers;
- redact known credential patterns before logs are persisted;
- zero/close process memory as far as the runtime allows;
- destroy ephemeral executor after receipt creation;
- revoke credential if an exception occurs after issuance and before verified completion.

### 5.4 SQL execution
- no free-form SQL generated by a model;
- migration file bytes and checksum fixed in the action envelope;
- verify project/database identity immediately before execution;
- verify migration history and schema preconditions;
- use a transaction only where the migration/provider supports transactional execution;
- set statement/lock timeout and maintenance window;
- prohibit reading application/student rows;
- capture migration operation result and schema fingerprint;
- do not automatically rerun after timeout or lost connection.

## 6. Operation idempotency and unknown outcomes

Every mutative operation has:
- action_id;
- idempotency key if provider supports it;
- provider operation ID if returned;
- expected-before state;
- expected-after state;
- operation counter;
- request digest;
- response digest;
- reconciliation query/endpoint.

### 6.1 GitHub operations
- Branch/file changes use exact base SHA and target ref.
- If a commit/ref write response is lost, read the target ref and compare exact commit SHA; do not blindly repeat the write.
- A branch protection update requires separate Administration write approval.
- A PR merge is a separate action from commit creation.
- Workflow dispatch/rerun/cancel is never part of a source edit envelope.

### 6.2 Render operations
- Deploy trigger is a separate operation from reading deployment state.
- If deploy trigger outcome is unknown, list deployments for exact service and compare commit, creation time and provider operation ID.
- Do not trigger another deploy merely because the first response was lost.
- Rollback is a separate R6 action with its own approval and target deploy ID.

### 6.3 Supabase operations
- Migration file checksum and migration version must match the approved envelope.
- If migration outcome is unknown, inspect provider migration history and schema fingerprint before deciding next step.
- Never rerun migration automatically after a timeout.
- A failed/partial migration requires DB owner review and a documented recovery plan.
- Data backfill, DDL and schema changes are distinct action types.

## 7. Non-repudiable operation receipt design

### 7.1 Receipt fields
- receipt_id;
- action_id and approval_id;
- package digest and action-plan digest;
- executor identity and runtime/build digest;
- provider/resource IDs;
- operation type and target;
- credential key ID/scope/expiry only (never secret);
- start/end times and clock uncertainty;
- provider operation ID;
- request digest and response digest;
- before-state anchor;
- after-state anchor;
- status: SUCCEEDED, FAILED, PARTIAL, UNKNOWN, ABORTED;
- error/failure code;
- retry count;
- revocation status;
- post-check evidence IDs;
- previous receipt digest;
- receipt digest;
- signature envelope.

### 7.2 Tamper-evident sequence
- receipts are append-only;
- each receipt references the prior receipt digest for that action/run;
- periodically sign a checkpoint over the latest receipt digest and sequence number;
- store checkpoints in a separate owner-controlled audit location;
- verifier checks hash-chain continuity and signature trust;
- missing sequence, duplicate action ID or altered receipt is an integrity failure.

A hash chain alone is not non-repudiation. Attribution depends on key custody, identity binding, access control, trusted timestamps and independent retention. The term "non-repudiable" is used only when those controls are independently evidenced; otherwise call the receipt tamper-evident and attributable within the stated trust model.

### 7.3 Signature format
DSSE can sign the exact receipt payload bytes and authenticated payload type. The verifier must validate the signature before passing the same exact payload bytes to the receipt parser. Key ID is a lookup hint, not trust proof. The receipt signature does not prove the provider action succeeded; provider operation state and after-state evidence are still required.

## 8. Audit log and evidence separation

- operational logs contain action IDs, state transitions, provider status and digests only;
- provider response bodies are sanitized before retention;
- authorization headers and secrets are never logged;
- student/application data is never included;
- error logs do not include SQL literals or full request URLs if query strings may contain sensitive data;
- log access is separate from action execution access;
- receipt storage is append-only and read-only for reviewers;
- log deletion/retention policy is explicit and owner-approved.

## 9. Emergency stop and compromise response

Triggers:
- credential leak or unexpected secret in logs;
- action envelope mismatch;
- wrong provider/resource identity;
- unexpected write or broader-than-approved effect;
- executor escape or unapproved network access;
- approval revocation/expiry;
- provider response indicates partial/unknown mutation;
- integrity/signature/hash failure.

Response:
1. stop executor queue and block new actions;
2. revoke active credential where possible;
3. isolate executor runtime and preserve safe metadata;
4. do not attempt automatic rollback or compensating mutation;
5. mark action UNKNOWN/ABORTED;
6. preserve exact receipts and before/after anchors;
7. notify the relevant resource owner;
8. require a separate recovery plan and approval;
9. issue new credentials only after scope review and incident closure.

## 10. Provider credential capability matrix

| Provider | Short-lived option | Resource scope | Key risk | Executor requirement |
|---|---|---|---|---|
| GitHub | installation token, one hour | repository IDs + permission subset | app installation may have broad parent grant | explicitly narrow repository_ids and permissions; broker keeps app private key |
| Render | API key; automatic expiry not assumed | workspace + resource permissions | read environment groups can expose values; key may persist until revoked | one workspace, action-specific permission, revoke after use if applicable |
| Supabase | scoped PAT with custom expiry; OAuth short-lived where supported | org/project + capability permissions | legacy full-access PAT; read-only query can still expose data | scoped token, exact project, no signing key/service-role exposure |
| PostgreSQL | dedicated login role or provider token access | database/schema/object grants | inherited membership, BYPASSRLS, broad SELECT | dedicated migration role, short window, minimum DDL and no student rows |

## 11. Failure codes

- EXE001 — executor shares collector credential.
- EXE002 — verifier receives provider credential.
- EXE003 — credential scope wider than action.
- EXE004 — credential expired/revoked before operation.
- EXE005 — credential not revoked/expired after operation.
- EXE006 — secret appears in logs/receipt.
- EXE007 — executor runtime not isolated.
- EXE008 — unapproved network egress.
- EXE009 — action envelope modified after approval.
- EXE010 — duplicate action/nonce consumed.
- EXE011 — mutative operation retried without reconciliation.
- EXE012 — provider operation ID missing or misbound.
- EXE013 — before/after anchor missing.
- EXE014 — receipt signature invalid.
- EXE015 — receipt hash-chain gap or duplicate sequence.
- EXE016 — key identity/authority not established.
- EXE017 — receipt claims success without provider after-state evidence.
- EXE018 — migration rerun after unknown outcome.
- EXE019 — automatic compensating action attempted.
- EXE020 — emergency stop failed to halt executor.

## 12. Acceptance criteria

- [ ] Collector, verifier and executor are isolated trust planes.
- [ ] Executor has no ambient developer/provider credentials.
- [ ] GitHub installation token is narrowed to explicit repositories/permissions and expiry.
- [ ] Render workspace/action permissions are exact; environment secret values excluded unless explicitly approved.
- [ ] Supabase PAT is scoped/expiring and not a legacy full-access token.
- [ ] Database migration role is separate from application service role.
- [ ] Credentials are delivered only after preflight and never logged.
- [ ] Runtime, filesystem, network, CPU, memory and time are bounded.
- [ ] Mutative unknown outcomes are reconciled before any retry.
- [ ] Receipt contains before/after anchors, provider operation ID and signed digest.
- [ ] Hash-chain/checkpoint trust model is defined; no overclaim of non-repudiation.
- [ ] Emergency stop and credential revocation are defined.
- [ ] No credential, broker, executor, receipt signer or provider action is implemented in this batch.

## 13. Current state

- Documentation-only executor isolation and credential separation design.
- No credential created, retrieved, copied, rotated or revoked.
- No executor/broker implemented or run.
- No provider operation, workflow dispatch, database query, migration, source change, branch, PR, merge or deployment.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Next batch

**Batch 541 — D-01 G1-A Action Failure Taxonomy, Partial-Commit Recovery and Post-Execution Reconciliation Protocol.**

- Define provider-specific failure stages and partial-commit cases.
- Specify recovery decisions for GitHub ref writes, Render deploys and Supabase migrations.
- Define compensation versus forward-recovery rules and when human intervention is mandatory.
- Specify post-action evidence and closure of operation receipts.
- Documentation-only; no action, provider access or recovery execution.

# D-01 Credential Boundary Threat Model, Compromise Blast Radius and Least-Privilege Migration Prioritization — Batch 425

**Document ID:** MINDLOOM-ARCH-430  
**Research batch:** 425  
**Status:** IN_RESEARCH / DRAFT — credential threat model and prioritization; no credential or policy changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 416, 418, 420–429  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

Credential compromise has very different blast radii. The Supabase service_role/secret key is the highest-impact credential because it bypasses RLS and current migrations grant broad table privileges. A stolen user JWT is limited to that user's identity/permissions; a publishable key is intentionally public but still relies on correct RLS; Groq and Google credentials affect their respective provider/project scopes; GitHub/Render administrative access can indirectly expose every configured secret.

The priority is to reduce the broad Supabase credential boundary and prevent privileged credentials from reaching workers, scripts or browser code. Credential migration is not a reason to relax RLS, skip the admin-script compatibility fix or rotate a key without consumer verification.

## 2. Credential threat model

| Credential | Compromise capability | Primary blast radius | Immediate response |
|---|---|---|---|
| Supabase service_role legacy JWT | RLS bypass and broad database/API operations under service_role grants | user records, job rows, rate-limit data, learner content and admin operations | revoke/rotate; stop privileged paths; inspect DB/API audit |
| Supabase modern secret key | elevated server API access; service role/RLS bypass semantics | same privileged data/API surface according to configured role | revoke/rotate; stop worker/API use; inspect access |
| Supabase publishable key | public project identification and API entry point | no elevated role by itself; impact depends on RLS/policies and exposed functions | verify RLS/grants; rotate only if provider requires |
| Supabase user access JWT | acts as the specific user until expiry/revocation | that user's data and permitted actions | revoke session/refresh tokens; investigate account |
| Groq API key | provider requests and quota/usage | model/provider spend, rate quota and prompts submitted under the key | revoke/rotate; inspect provider usage |
| Google service account | acts with IAM roles granted to service account | enabled Google Cloud APIs/resources within its IAM scope | disable key/account credential; inspect Cloud audit |
| GitHub Actions token | repository/workflow actions allowed by job permissions | source/workflows/artifacts/secrets accessible to token scope | revoke run/token; disable compromised workflow; audit repo |
| GitHub repository admin | modify source/workflows and potentially exfiltrate CI secrets | code supply chain and all CI secrets available to modified workflows | remove access; freeze releases; inspect workflow history |
| Render account/service access | deploy code and access/change runtime configuration | production API and configured environment secrets | revoke session/access; rotate affected secrets; redeploy known-good |
| Admin script + Supabase elevated key | change app_metadata role for selected user | admin privilege escalation and downstream admin operations | stop script, revoke key, audit role changes |

A credential's impact is bounded by the actual role/grants/provider IAM configuration, not by the variable name. Verify live privileges before assigning a definitive blast-radius statement.

## 3. Highest-risk path: Supabase service-role compromise

Current evidence:
- Supabase service_role bypasses RLS.
- broad RLS migration grants service_role SELECT/INSERT/UPDATE/DELETE on public tables.
- voice job and rate-limit operations use the privileged API helper.
- scripts/grant_admin.py uses an elevated key to modify app_metadata role.
- service_role is declared in Render environment.

Potential impact:
- read/modify/delete learner data accessible through granted tables;
- read/write voice job metadata and results;
- alter rate-limit state;
- use admin APIs and potentially grant admin app_metadata role;
- bypass user-level RLS protections.

Immediate containment:
1. revoke/rotate the compromised key at Supabase;
2. disable privileged API/admin operations until replacement is verified;
3. stop worker claims that rely on the key;
4. inspect database audit logs and Auth admin events;
5. identify data read/changed and affected user accounts;
6. review cached/queued outputs and quarantine those potentially altered;
7. issue replacement credential with reviewed consumers;
8. re-run RLS/grant/function privilege checks.

Do not attempt to contain a compromised service_role key by adding an RLS policy alone.

## 4. Least-privilege target

### 4.1 API application
- user-scoped calls use publishable key + user JWT;
- privileged API operations call narrow server-side RPCs;
- service secret remains only in trusted API process while migration is in progress;
- API cannot claim/complete worker jobs directly;
- admin operations are separate, explicitly confirmed and audited.

### 4.2 Queue worker
- dedicated custom worker identity or trusted queue gateway;
- only allowlisted job classes;
- only claim/heartbeat/complete/fail RPCs;
- no broad table DML;
- no user-admin/Auth admin operation;
- no access to unrelated provider secrets;
- no service secret passed to native/parser/model child process.

### 4.3 Provider workers
- voice worker receives Google/Groq credential only if the selected provider requires it;
- credential scoped to only required provider API/service;
- model/document workers receive no Supabase admin credential;
- ephemeral job payload access and short-lived object URLs;
- worker build/lock/asset digest bound to registration.

### 4.4 CI
- default GitHub token permissions set to the minimum needed;
- read-only workflow jobs do not receive write permissions;
- live benchmark gets only GROQ_API_KEY;
- no production Supabase secret in unit/contract test jobs;
- workflow changes that can access secrets require review/branch protection.

## 5. Remediation priority

| Priority | Remediation | Risk reduction | Dependency |
|---|---|---|---|
| P0 | complete service-role consumer inventory and move job/worker operations to narrow RPC/role | reduces database-wide compromise surface | database role/RPC design (Batches 416–418) |
| P0 | prevent service_role/secret from reaching browser, native/parser/model child processes or third-party workers | removes high-impact credential propagation | worker identity model (Batches 410–411) |
| P0 | Supabase legacy-key migration readiness before early-2027 deprecation | avoids forced emergency key change | admin script compatibility + Render staging |
| P1 | fix grant_admin.py header handling and add dry-run/confirmation/audit | reduces admin misuse and key compatibility risk | approved code change |
| P1 | narrow admin script identity/role scope and explicit target-account verification | limits privilege escalation | Supabase Auth Admin policy |
| P1 | add secret scan over current tree, full history, bundles and artifacts | detects accidental exposure | scanner/CI permission |
| P1 | enforce GitHub workflow permissions and secret scoping | limits CI token and exfiltration blast radius | repository settings/workflow changes |
| P2 | correct .env.example frontend key name and service-secret purpose | reduces configuration error | documentation change |
| P2 | separate provider credentials by worker and environment | limits provider cross-use | worker topology |
| P2 | verify Google service-account IAM scope and ADC file handling | limits Cloud credential blast radius | optional Gemini TTS decision |
| P3 | implement rotation receipts and expiry reminders | improves operational consistency | credential inventory |

P0/P1 labels indicate risk priority, not authorization to change production. Each change still requires explicit approval and staged validation.

## 6. Revocation propagation to active jobs

When a credential is revoked or compromised:
- stop new claims that require it;
- identify queued jobs by dependency/credential reference, not by copying credential into job data;
- keep queued jobs pending only if a replacement credential is approved and semantics remain the same;
- mark jobs using compromised credential state as blocked/uncertain until reviewed;
- stop active provider requests where safely cancellable;
- quarantine outputs created during the compromise window if integrity is uncertain;
- revoke cached provider sessions/tokens and restart processes holding old credentials;
- verify workers report new secret reference/version, not secret value;
- do not automatically retry jobs with ambiguous provider side effects;
- prevent stale worker credentials from completing jobs after rotation.

Routine rotation and compromise response differ:
- routine rotation may use bounded dual-active overlap;
- compromise response revokes immediately and must not roll back to the compromised key.

## 7. Credential reference in job/worker metadata

Jobs and worker registration may reference:
- credential_ref_id;
- credential_version;
- allowed provider/model;
- environment;
- expiry/rotation status.

They must never store:
- credential value;
- bearer token;
- secret API key;
- service-account JSON;
- full provider request headers.

At execution time, the worker retrieves the secret through its approved secret manager identity and only for the required job scope. If secret retrieval fails or version is revoked, job admission/execution fails closed.

## 8. Abuse and compromise scenarios

| Scenario | Detection signal | Containment |
|---|---|---|
| service-role key leaked in workflow log | secret scanner/provider auth event | immediate rotate; audit DB and Auth |
| workflow modified to exfiltrate secret | unexpected workflow diff/token use | freeze CI/release, revoke credentials, review repository access |
| admin script used against wrong email | audit event target mismatch | stop script, revert role via audited admin operation, rotate key if exposed |
| worker receives all API env vars | environment inventory mismatch | terminate worker, rotate exposed secrets, reduce inheritance |
| user JWT logged | redaction alert/session anomaly | revoke affected session, purge logs per policy |
| provider key abused | provider usage/quota spike | revoke key, stop dispatch, inspect prompt/provider logs |
| secret key sent as Bearer | 401/403 and script errors | fix header mode; never fall back silently to old key |
| old key still used after migration | provider logs show old credential | block deployment, find stale instance/consumer, revoke when safe |

## 9. Acceptance tests

- [ ] service_role cannot be used by browser or untrusted child process.
- [ ] queue worker cannot read/update unrelated learner tables.
- [ ] API user-scoped requests continue to work with publishable key + user JWT.
- [ ] admin script can only change role for the explicitly confirmed target.
- [ ] compromised credential revocation stops new job admission/claims.
- [ ] active jobs using revoked credentials are blocked/cancelled/quarantined according to policy.
- [ ] no secret value appears in job metadata, trace, logs or evidence receipt.
- [ ] GitHub workflow token permissions are minimal and reviewed.
- [ ] provider keys are isolated by environment/worker purpose.
- [ ] old key revocation is confirmed before rotation is marked complete.

## 10. Findings

| ID | Severity | Finding |
|---|---|---|
| BLAST425-01 | CRITICAL | Supabase service_role compromise has broad RLS-bypass/database blast radius under current grants |
| BLAST425-02 | HIGH | admin script plus elevated key can change app_metadata role; operation needs stronger confirmation/audit |
| BLAST425-03 | HIGH | current worker model must not inherit API service credentials |
| BLAST425-04 | HIGH | key rotation must stop/reconcile active jobs and stale workers |
| BLAST425-05 | HIGH | CI/repository write access can indirectly expose runtime secrets |
| BLAST425-06 | MEDIUM | provider-specific keys need separate worker/environment scope |
| BLAST425-07 | MEDIUM | credential inventory and revocation propagation are not yet implemented |

## 11. Acceptance gates

- [ ] Credential blast radius is mapped to actual live privileges/IAM.
- [ ] Service-role use is reduced to approved API operations.
- [ ] Worker and child-process identities are least-privileged.
- [ ] Supabase key migration is completed before provider deprecation.
- [ ] Admin script safety is fixed and independently tested.
- [ ] Secret scan and CI permissions are verified.
- [ ] Rotation/revocation propagates to workers, active jobs and caches.
- [ ] Compromise response never reuses a compromised credential.
- [ ] No credential, source, role, policy, workflow or environment change is made by this batch.

## 12. Status and next batch

D-01 remains PENDING. Credential compromise blast radius and least-privilege remediation priorities are specified. The highest-risk issue remains broad Supabase service_role access; the next critical dependency is moving job operations behind restricted database functions and worker identities.

No credential, source, role, policy, workflow, environment, database, API, worker, test, PR, merge, activation or deployment changed.

**Next Batch 426 — D-01 End-to-End Credential and Authorization Test Matrix Across API, Admin, Queue and Frontend.**

- Map every credential/role to concrete positive and negative authorization cases.
- Define cross-tenant, privilege-escalation, key-rotation and revoked-token tests.
- Specify frontend artifact and CI secret isolation acceptance.
- Produce a release-blocking security evidence matrix.
- Documentation-only; no tests or credentials changed.

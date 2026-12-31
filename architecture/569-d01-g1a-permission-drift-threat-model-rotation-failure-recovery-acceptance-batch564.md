# D-01 G1-A Permission Drift Threat Model, Rotation Failure Scenarios and Recovery Acceptance Matrix — Batch 564

**Document ID:** MINDLOOM-ARCH-569  
**Research batch:** 564  
**Status:** IN_RESEARCH / DRAFT — threat model and failure-recovery protocol; no credential or provider access  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–568  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch threat-models provider credential and permission drift and defines recovery acceptance for uncertain rotation/revocation outcomes.

The primary fail-closed principles are:
- if credential creation outcome is unknown, reconcile the provider's credential inventory before creating another credential;
- if revocation outcome is unknown, assume the old credential may still be valid and block further acquisition/action;
- if a replacement credential has broader-than-approved permissions, revoke/quarantine it and reject the rotation;
- if a prohibited endpoint succeeds, treat it as a permission-boundary incident, not a successful smoke test;
- if the provider is unavailable during revocation, stop the collector and retain no ability to continue with the uncertain credential;
- no credential value appears in evidence, logs, chat, test output or artifacts;
- no package can claim complete least privilege while any credential/role state is unknown.

This document defines design controls and test scenarios only. No credential was created, used, rotated, revoked or inspected.

## 2. Threat model scope and assets

### 2.1 Assets
- human/provider principal identity;
- GitHub App/PAT credentials and installation scopes;
- Render scoped API keys and workspace roles;
- Supabase scoped PATs and organization/project permissions;
- PostgreSQL metadata-only login role and effective privileges;
- owner identity/scope/action approval artifacts;
- evidence package, permission receipts and provenance graph;
- secret values, database application rows, student/lesson data and private source data;
- integrity of G4/G13 gate decisions.

### 2.2 Trust boundaries
1. Human owner ↔ identity provider.
2. Identity provider ↔ authority artifact signer.
3. Provider principal role ↔ API credential scope.
4. Credential ↔ provider endpoint.
5. Provider response ↔ evidence collector/parser.
6. Collector ↔ quarantine/redaction/projection.
7. Permission receipt ↔ gate evaluator.
8. Approval artifact ↔ action executor.
9. Provider audit surface ↔ independent reviewer.

Every boundary must have an authenticated identity, a defined scope and an auditable receipt. A trusted connection alone does not establish least privilege.

## 3. STRIDE-style threat register

| Threat ID | Threat | Attack path | Impact | Required prevention/detection |
|---|---|---|---|---|
| T01 | Credential theft | PAT/API key copied to logs, repo, chat or crash dump | Provider compromise and data exposure | secret-manager injection, output redaction, no token serialization, rotation/revocation |
| T02 | Overprivileged credential | Global Read only/full-access PAT selected for convenience | Secret/row exposure or mutation capability | explicit scope allowlist; reject broad presets/legacy tokens |
| T03 | Principal-role escalation | Owner/team/org role changed while token remains | Effective permission expands silently | recompute role ceiling; drift event; G4/G13 block |
| T04 | Principal-role downgrade | User loses resource role | Required fields become inaccessible | re-evaluate role; mark NOT_VISIBLE/PARTIAL |
| T05 | Confused deputy | Read-only scope approval reused for mutation endpoint | Unauthorized mutation | separate G2/G12 artifacts; endpoint allowlist; method denylist |
| T06 | Cross-provider authority confusion | GitHub owner status inferred as Render/Supabase owner | Wrong target or unauthorized access | provider-specific identity/authority binding |
| T07 | Credential scope drift | Key/PAT permissions broadened after receipt | Secret exposure or write capability | permission digest re-read and compare |
| T08 | Delayed revocation | Old credential still valid after rotation | Parallel access path | independent revocation proof; block until verified |
| T09 | Replay | Old approval/nonce reused | Duplicate or out-of-scope action | nonce registry, expiry, one-time consumption |
| T10 | Unknown-outcome retry | Network timeout after provider accepted request; blind retry | Duplicate action/credential | reconcile provider state before retry |
| T11 | Permission oracle abuse | Collector probes forbidden endpoints to "test" limits | Secret read or mutation side effect | test only allowlisted harmless endpoint; deny tests in isolated fixture |
| T12 | Audit gap | Missing provider audit event interpreted as no action | False no-mutation claim | bounded surface/identity/interval; coverage proof |
| T13 | Token substitution | New credential reference paired with old permission receipt | Wrong scope accepted | bind credential ID + scope digest + principal + provider |
| T14 | Resource transfer | Repository/workspace/project moved to another account | Owner confirmation invalid | immutable ID + owner-domain revalidation |
| T15 | Provider API drift | Endpoint semantics/permission changes | Stale policy mapping | API version pin, schema drift monitor, review gate |
| T16 | Secret-bearing error | Provider echoes credential/value in error or debug log | Secret leakage | response allowlist, error projection, no raw bodies |
| T17 | Role inheritance bypass | DB role inherits pg_read_all_data/service_role or SECURITY DEFINER path | Application/student rows accessible | privilege closure, relation inventory, negative tests |
| T18 | Revocation spoofing | Attacker submits fake revoked event | Legitimate credential/approval invalidated or state confusion | signed event, trusted issuer, exact target digest |
| T19 | Stale preflight | G13 relies on old permission/target snapshot | Action against changed resource/authority | point-of-use re-read and short validity |
| T20 | Credential inventory omission | Key/token not visible to collector | Unrevoked credential remains unknown | owner/provider inventory receipt; no global absence claim |
| T21 | Scope confusion across pages | Credential changes between page requests | Mixed-scope evidence package | one run bound to one credential/role digest; stop on drift |
| T22 | Identity session theft | Stolen owner session creates approval | Unauthorized owner confirmation/action | recent auth, MFA/assurance policy, nonce, out-of-band review |
| T23 | Secret scope hidden | API does not expose whether key can read values | False least-privilege claim | NOT_VISIBLE and block G4; owner-sanitized scope export |
| T24 | Compromised collector | Collector exfiltrates data through network/files | Evidence/secret leakage | sandbox, no egress, output allowlist, resource caps, verifier isolation |

## 4. Attack-path analysis

### 4.1 Stolen credential
1. Attacker obtains a PAT/API key from a log, repo, environment dump or operator clipboard.
2. Token may remain valid even if the collector stops.
3. Attacker uses token within its provider scope.
4. Audit log may be incomplete or delayed.

Required controls:
- credential value shown only at creation and stored in owner-controlled secret manager;
- never persist raw credential in evidence;
- minimize resource scope and permissions;
- short expiry where supported;
- provider-side revocation immediately after suspected compromise;
- audit review for exact principal/resource/time interval;
- invalidate affected permission receipts and current-use gates.

### 4.2 Privilege escalation after G4
1. G4 records permission manifest.
2. Owner or attacker changes key/token scope or principal role.
3. G13 uses old receipt.
4. Action executes under broader/different authority than reviewed.

Required controls:
- compare permission manifest digest at G13;
- re-read principal role and resource membership;
- fail on any unknown scope component;
- reissue scope approval if acquisition scope changes;
- action approval must bind exact package/action digest and effective permission profile.

### 4.3 Secret-value exposure via read-only permission
1. Operator selects global Read only preset or broad Database Read-only.
2. Credential can read environment values/logs/DB rows.
3. Collector claims read-only means safe.
4. Secret/data exfiltration occurs without write permission.

Required controls:
- classify confidentiality separately from integrity;
- deny broad Render Read only preset and Supabase Database Read-only for no-row phase;
- endpoint allowlist is not a substitute for removing unnecessary credential permissions where available;
- if residual capability cannot be removed, obtain owner-sanitized export or keep gate open.

### 4.4 Unknown revocation outcome
1. Revocation request is sent.
2. Network times out before confirmation.
3. Collector cannot tell whether old credential is active.
4. A second credential may already exist.

Required controls:
- state = REVOCATION_UNKNOWN;
- stop all collector use of both credentials until reconciled;
- check provider credential inventory/revocation state through owner-authorized channel;
- perform one bounded harmless old-credential rejection check only after safe endpoint and secret handling are validated;
- do not declare revocation complete on timeout or generic 401/403 alone.

## 5. Rotation failure scenario matrix

| Scenario | Observable state | Required response | Acceptance condition |
|---|---|---|---|
| R01 new credential creation response lost | credential may or may not exist | inspect owner-authorized credential inventory; do not blindly create another | exact credential inventory reconciled |
| R02 new credential created with wrong scope | scope digest differs from approved | revoke/quarantine new credential; do not switch | revocation receipt and no collector use |
| R03 new credential valid but missing required read scope | harmless GET returns 403 | mark required claim NOT_VISIBLE; do not broaden automatically | owner chooses sanitized export or separate approval |
| R04 new credential can read prohibited secret endpoint | prohibited GET unexpectedly succeeds | stop immediately; incident finding; revoke key | revocation independently confirmed |
| R05 switch to new credential fails | old credential still available | planned rotation may retain old only within owner-approved bounded window; compromise path must stop | no mixed credential run |
| R06 old credential revocation times out | revocation unknown | stop collector; assume old credential active | provider inventory/rejection confirms revoked |
| R07 old credential still accepted after revocation attempt | old access persists | repeat authorized revocation/incident response; no package closure | old credential rejected and provider state confirms revocation |
| R08 provider control plane unavailable | cannot inspect/revoke | isolate collector, disable use, block G4/G13 | provider availability restored and revocation verified |
| R09 principal role changes during pagination | permission ceiling changes | stop run; discard as COMPLETE; new run after revalidation | one run has one stable permission profile |
| R10 PAT scope changed in UI assumed in-place | token actually immutable scope | create replacement with exact scope | old token revoked, new scope receipt verified |
| R11 token expires during run | subsequent pages fail | mark run PARTIAL/FAILED; do not mix new token pages | fresh full run from page one |
| R12 token revoked but logs still show old success | historical success mistaken for current access | retain historical receipt; current state uses new permission check | no current claim relies on old receipt |
| R13 SQL role inherits broad membership | role appears harmless directly | compute full membership/privilege closure and stop | no broad inherited role or protected relation access |
| R14 audit logs omit an operation | absence treated as no mutation | narrow claim to covered audit surfaces | independent coverage statement signed |
| R15 trust key revoked after approval | signature still cryptographically verifies | authority trust status re-evaluated; block new action | trusted key/revocation state resolved |
| R16 action outcome unknown | provider may have accepted action | consume one-time approval; read-only reconciliation | state resolved before any new action approval |

## 6. Provider-specific recovery acceptance

### 6.1 GitHub
Accept rotation only when:
- old token/app installation is identified by non-secret reference;
- new token type, principal, repo allowlist, permission manifest and expiry are verified;
- new token passes one harmless metadata/contents GET within approved scope;
- old token revocation is confirmed through owner/provider credential inventory and/or an exact safe rejection check;
- no secret, Actions log or write endpoint is used during validation;
- branch protection/Actions visibility claims are re-evaluated under the new credential.

If the GitHub organization blocks fine-grained PATs or the principal lacks required Administration read, do not switch to classic PAT/admin role. Use a GitHub App with approved read scopes, owner-sanitized export or PARTIAL evidence.

### 6.2 Render
Accept rotation only when:
- new scoped key is bound to the exact confirmed workspace;
- selected permissions start from Clear all and exclude environment/group-env/Postgres credential read and write/run/deploy permissions;
- member role ceiling is recorded;
- one harmless service metadata GET succeeds;
- old key revocation is confirmed (Render documents immediate effect);
- old key no longer authenticates;
- direct environment key inventory remains separate from owner-sanitized group key export.

If the new key can read secret values or Postgres credentials, reject it even if all actual requests were GET.

### 6.3 Supabase
Accept rotation only when:
- new PAT is scoped to exact organization/project;
- Project settings/Migrations read scopes are explicit;
- no legacy/full-access token, Database arbitrary query, API key secret, Auth signing key, environment secret or write scope is included;
- current principal role permits the requested scope;
- a harmless project metadata or migration-history GET succeeds;
- old PAT is deleted/revoked and independently rejected;
- no DB connection or application-row query is used to validate a Management API PAT.

If a PAT requires Database Read-only for the required metadata surface, do not assume safe. Use owner-sanitized metadata export or a separately approved restricted SQL role.

### 6.4 PostgreSQL role
Accept a role rotation/change only when:
- new role has no superuser/createdb/createrole/replication/BYPASSRLS;
- no broad predefined role membership;
- effective grant/ownership/PUBLIC privilege closure is complete;
- exact protected relation set is enumerated;
- negative SELECT/EXECUTE tests pass for every protected relation/path;
- old role membership and login access are revoked;
- no SECURITY DEFINER path bypasses the restriction;
- query set and role receipt are independently reviewed.

A role with unknown catalog visibility cannot satisfy a universal no-row-access claim.

## 7. Incident severity and response

| Severity | Condition | Response |
|---|---|---|
| S0 | Planned expiry with replacement verified | controlled rotation |
| S1 | Required permission missing, no data exposure | stop affected claim; PARTIAL |
| S2 | Unexpected scope drift or role change | stop acquisition; invalidate receipts; owner review |
| S3 | Prohibited secret/data read capability present | stop immediately; revoke/quarantine; incident review |
| S4 | Credential compromise or unauthorized mutation suspected | emergency revocation, disable collector, preserve safe audit evidence, block all gates |

Severity is based on capability/exposure and action outcome, not whether a request was actually made.

## 8. Recovery state machine

Proposed states:
- NORMAL;
- DRIFT_DETECTED;
- ACQUISITION_STOPPED;
- CREDENTIAL_QUARANTINED;
- REVOCATION_REQUESTED;
- REVOCATION_UNKNOWN;
- REVOCATION_CONFIRMED;
- REPLACEMENT_PROPOSED;
- REPLACEMENT_CREATED;
- REPLACEMENT_SCOPE_VERIFIED;
- COLLECTOR_SWITCHED;
- OLD_CREDENTIAL_REJECTION_VERIFIED;
- NEW_RUN_REQUIRED;
- REVIEW_REQUIRED;
- RECOVERY_ACCEPTED;
- RECOVERY_FAILED.

Terminal acceptance:
- RECOVERY_ACCEPTED only after old credential revocation, new permission proof, affected claims invalidated/recomputed, new evidence run completed and independent review.
- RECOVERY_FAILED if any credential's status/scope remains unknown, prohibited access exists, or audit coverage cannot bound the incident.
- A credential compromise cannot be resolved by merely issuing a new credential; the old one must be revoked/contained and incident scope reviewed.

## 9. Recovery evidence receipt

Required fields:
- recovery_receipt_id;
- provider/account/resource/principal IDs;
- affected credential non-secret reference/type;
- incident/rotation event ID;
- old permission digest and new permission digest;
- old credential revocation request/result;
- independent old credential rejection result;
- new credential scope/expiry/role evidence;
- acquisition run IDs stopped/discarded/restarted;
- affected claim/gate IDs;
- audit coverage interval and limitations;
- secret/data exposure status (known/unknown; never include values);
- owner/reviewer disposition;
- recovery completed_at;
- package digest and signature.

Do not include credential values, token prefixes, full key names if sensitive, raw logs or database rows.

## 10. Proposed findings

- THR001 — credential secret exposure path not controlled.
- THR002 — global/broad read permission used for convenience.
- THR003 — principal role drift not detected.
- THR004 — credential scope drift not detected.
- THR005 — prohibited endpoint capability present.
- THR006 — revocation request outcome unknown but acquisition continued.
- THR007 — credential creation outcome unknown and duplicate key created.
- THR008 — rotation switched collector before new scope verification.
- THR009 — old credential not independently confirmed revoked.
- THR010 — pages from different credentials mixed in one run.
- THR011 — role inheritance/BYPASSRLS path omitted.
- THR012 — audit gap treated as no mutation.
- THR013 — G13 used stale permission/approval.
- THR014 — token/nonce leaked to logs or evidence.
- THR015 — compromised credential kept active for normal overlap.
- THR016 — replacement credential scope broader than approved.
- THR017 — provider outage treated as successful revocation.
- THR018 — unknown action outcome replayed with consumed approval.
- THR019 — authority trust key revocation not re-evaluated.
- THR020 — recovery accepted without new evidence run and independent review.

## 11. Acceptance test catalogue

Future tests only; no tests or fixtures created.

- fault injection before/after provider creates a credential but before response returns;
- fault injection before/after revoke request and before response returns;
- new key has extra secret permission and is rejected;
- new key has missing required read scope and is not auto-broadened;
- old credential remains valid after failed revocation and all work is blocked;
- provider outage during revocation leaves status REVOCATION_UNKNOWN;
- role changes between page 1 and page 2; run cannot finalize;
- token expires between pages; new run starts from first page with new run_id;
- no page mixing across old/new credential references;
- Supabase PAT scope change requires replacement token;
- Render key revocation immediate and old key rejection verified;
- GitHub token expiry/revocation and principal role change are independently tested;
- SQL role inherits pg_read_all_data and is rejected;
- audit log gap blocks global no-mutation claim;
- unknown action outcome consumes approval and forces read-only reconciliation;
- package pointer remains on last accepted package if rotation recovery fails;
- all logs/artifacts remain free of token values, raw secret material and app rows.

## 12. Open decisions and blockers

1. Provider audit/change-event coverage and exact credential inventory endpoints.
2. Safe old-credential rejection test for each provider.
3. Rotation approval authority and permitted transition overlap.
4. Emergency revocation channel and owner escalation path.
5. Secret-manager boundary and access logging.
6. Incident audit retention and privacy constraints.
7. SQL role privilege-closure query set and negative-test relation inventory.
8. Recovery receipt schema and claim/gate mapping.
9. Whether all provider permission claims should be grouped under new PERM-001–PERM-006.
10. No credential creation, rotation, revocation or provider action is authorized by this batch.

## 13. Current state and change boundary

- Documentation-only threat model and rotation recovery acceptance.
- No provider credential/key/token created, inspected, rotated, revoked or used.
- No provider account/resource, database role, secret, environment value or application row accessed.
- No schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Research references

- GitHub credential type lifetimes/revocation: https://docs.github.com/en/organizations/managing-programmatic-access-to-your-organization/github-credential-types
- GitHub fine-grained PAT expiry and management: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
- Render scoped key immediate revocation and role-dependent access: https://render.com/docs/api-keys
- Supabase scoped PAT expiry, role ceiling and fixed permissions: https://supabase.com/docs/guides/platform/personal-access-tokens
- Supabase scoped PAT replacement behavior: https://supabase.com/changelog/scoped-personal-access-tokens-ga
- PostgreSQL predefined roles and broad data access: https://www.postgresql.org/docs/current/predefined-roles.html
- D-01 Batch 563 permission drift protocol: architecture/568-d01-g1a-provider-permission-drift-credential-rotation-point-of-use-revalidation-batch563.md

## 15. Next batch

**Batch 565 — D-01 G1-A Permission Receipt Canonicalization, Digest Binding and Provider Scope Comparison Rules.**

- Define canonical permission-manifest representation and deterministic digest boundary.
- Specify provider-specific normalization without losing raw source values or case-sensitive IDs.
- Define exact set-difference and effective-permission comparison for before/after receipts.
- Bind permission receipts to acquisition plans, evidence runs and gate decisions.
- Documentation-only; no schemas, credentials, provider access or implementation changes.

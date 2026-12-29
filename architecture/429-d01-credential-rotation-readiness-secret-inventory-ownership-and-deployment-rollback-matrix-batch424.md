# D-01 Credential Rotation Readiness, Secret Inventory Ownership and Deployment Rollback Matrix — Batch 424

**Document ID:** MINDLOOM-ARCH-429  
**Research batch:** 424  
**Status:** IN_RESEARCH / DRAFT — credential lifecycle and rollback policy; no credential rotation  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 420–428  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

MindLoom has a source-level path for both legacy Supabase service_role and modern SUPABASE_SECRET_KEY, but the deployment manifest still declares only the legacy variable and the admin script has not been proven compatible with modern secret-key header behavior.

Supabase's published deprecation window for legacy anon/service_role keys is early 2027. At the current research date (2026-12-29), the migration is time-sensitive, but it must not be performed until every consumer, especially scripts/grant_admin.py, is compatible and staging verification passes.

This batch defines:
- secret inventory ownership and metadata;
- credential lifecycle states;
- rotation approval and verification;
- per-environment consumer matrix;
- deployment rollback and emergency-compromise policy;
- evidence records that never store secret values.

No secret was read, created, rotated or revoked.

## 2. Secret inventory record

Each credential is represented by metadata only:

| Field | Required | Meaning |
|---|---:|---|
| secret_ref_id | yes | opaque secret-manager reference |
| provider | yes | Supabase, Groq, Google Cloud, GitHub, Render etc. |
| credential_type | yes | publishable, secret API key, legacy service_role JWT, provider API key, service-account identity |
| owner_role | yes | accountable role/team |
| purpose | yes | exact allowed operation |
| environment | yes | local, CI, staging, production, worker class |
| consumer_ids | yes | API/script/workflow/worker IDs |
| privilege_scope | yes | read/write/admin/provider usage scope |
| key_format | yes | expected format/prefix family only |
| status | yes | lifecycle state |
| created_at | yes | provider issue timestamp |
| activated_at | no | first production use |
| last_verified_at | no | last successful safe validation |
| rotation_due_at | conditional | policy/deprecation date |
| revoked_at | no | revocation confirmation |
| secret_manager_ref | yes | provider secret reference; never the value |
| approval_ref | yes | owner/security approval |
| evidence_refs | yes | rotation/validation receipts |

Do not store:
- raw key;
- reversible encoding;
- full key prefix plus suffix;
- key in a hash field where a low-entropy credential can be guessed;
- service account JSON;
- JWT;
- provider token response.

## 3. Credential lifecycle states

| State | Meaning | Allowed use |
|---|---|---|
| INVENTORIED | consumer and purpose identified | no new use |
| PROVISIONED | provider created replacement | staging only |
| STAGED | replacement stored in target secret manager | test only |
| VERIFIED | non-sensitive connectivity/permission checks passed | not yet production active |
| ACTIVE | current approved production credential | approved consumers |
| DUAL_ACTIVE | old and new keys overlap during controlled migration | only enumerated consumers |
| RETIRING | all consumers migrated; old key no longer expected | no new deployment may use old key |
| REVOKED | provider confirms old key invalid | never use |
| COMPROMISED | suspected/confirmed exposure | immediate containment/rotation |
| EXPIRED | provider/policy expiry reached | fail closed |

A key must not transition from REVOKED or COMPROMISED back to ACTIVE. Re-issuance creates a new secret_ref_id.

## 4. Ownership and approval

| Credential | Operational owner | Security reviewer | Consumers |
|---|---|---|---|
| Supabase publishable key | frontend/platform owner | security reviewer | browser, API user-scoped requests |
| Supabase service_role/secret key | backend/platform owner | security reviewer | API privileged calls; temporary admin script |
| Groq API key | AI provider owner | security reviewer | API AIEngine, live benchmark workflow |
| Google service account | voice/platform owner | security reviewer | optional Gemini TTS runtime only |
| GitHub Actions token | repository owner | security reviewer | workflow runtime |
| Render environment secret | deployment owner | security reviewer | deployed API service |
| Future queue worker credential | runtime owner | security reviewer | exact queue RPC/job classes |

The credential owner is responsible for consumer inventory and rotation. A deployer may install a secret but cannot unilaterally expand its scope.

## 5. Current consumer readiness

| Consumer | Current key behavior | Rotation readiness |
|---|---|---|
| api/index.py | supports SUPABASE_SERVICE_ROLE_KEY or SUPABASE_SECRET_KEY; modern key sent apikey-only | source-level compatibility exists; staging verification outstanding |
| scripts/grant_admin.py | accepts both env names but sends key as Bearer + apikey | NOT_READY for modern secret key until header behavior is corrected/tested |
| render.yaml | declares SUPABASE_SERVICE_ROLE_KEY only | NOT_READY for new-key rollout until environment mapping is approved |
| .env.example | declares legacy key placeholder; no explicit SUPABASE_SECRET_KEY placeholder | developer setup documentation mismatch |
| tests/test_supabase_api_key_headers.py | covers API helper modern key and user JWT | does not cover admin script |
| GitHub Actions | Groq live benchmark secret; no Supabase service key in inspected workflow | no Supabase rotation consumer found in inspected workflows |
| frontend | publishable key and user JWT only | no elevated key consumer found in inspected frontend |

No actual Render/GitHub secret value or current key identifier was inspected.

## 6. Rotation readiness gates

A credential is ready to rotate only when:
- all consumers are enumerated;
- new key format/header semantics are documented;
- each consumer has compatibility tests;
- staging environment exists and uses a separate secret;
- least-privilege scope is reviewed;
- rollback/overlap plan is approved;
- telemetry can identify old vs new credential type without revealing value;
- key revocation owner and incident contact are assigned;
- no consumer depends on the old key outside the inventory.

For Supabase secret-key migration, scripts/grant_admin.py must be resolved before the new key is activated for that script. API helper compatibility alone is insufficient.

## 7. Supabase legacy-to-secret migration sequence

1. Confirm current Supabase deprecation guidance and exact project key types.
2. Inventory all service_role consumers and live deployed environments.
3. Correct/test admin script header behavior in a separate approved change.
4. Add a non-secret SUPABASE_SECRET_KEY placeholder to developer/deployment documentation as a separate change.
5. Provision new secret key in Supabase.
6. Store it in Render staging secret manager.
7. Verify PostgREST rate-limit RPC and privileged job read/write paths using non-sensitive tests.
8. Verify API header mode sends new key only as apikey.
9. Verify admin Auth API endpoint with the supported header behavior.
10. Deploy new key to production while old key remains temporarily active.
11. Verify all enumerated consumers use new key.
12. Remove old variable from Render and local environments.
13. Revoke old key at provider.
14. Verify old key fails and new key remains valid.
15. Update inventory, evidence ledger and deprecation closure.

Do not keep both credentials indefinitely. Dual-active is a bounded migration state with a named end condition.

## 8. Deployment rollback matrix

| Failure | Safe action | Unsafe action |
|---|---|---|
| New key fails staging validation | do not activate; preserve old key | deploy and hope |
| API new key works but admin script fails | keep script on approved legacy path temporarily or block admin mutation; fix script | send new secret as Bearer |
| Render deployment misses new env var | rollback app to prior compatible config; no secret in source | paste key into code or frontend |
| Some worker still uses old key | stop worker migration/claims; enumerate consumer | revoke old key before confirming consumers |
| Old key suspected compromised | revoke/rotate immediately; disable affected path if necessary | rollback to compromised key |
| New key is revoked accidentally | provision replacement and update consumers | re-enable old key without incident review |
| GitHub CI needs Supabase access unexpectedly | use disposable DB/test identity; review requirement | add production service key to all workflows |
| Provider outage during rotation | pause migration and maintain approved old path if not compromised | weaken RLS/authorization or log credentials |
| Old key still authenticates after revocation request | treat as unresolved provider state; escalate | mark rotation complete |
| Key value appears in logs/artifact | rotate, remove artifact access, investigate | delete log only and keep credential active |

If the old key is compromised, it is not a valid rollback credential. Rollback must use a newly issued credential or disable the affected operation.

## 9. Rotation evidence receipt

Each rotation creates an immutable receipt with:
- rotation_id;
- secret_ref_id;
- provider/key type;
- old/new key format labels (not values);
- consumer list;
- environment;
- approval reference;
- staged/verified/activated/revoked timestamps;
- test evidence refs;
- old-key revocation confirmation;
- old-key rejection check;
- rollback decision;
- owner/security reviewer;
- unresolved consumer count.

A rotation is COMPLETE only when all consumers are verified on the new credential and the old key is confirmed revoked, or when a documented provider exception is approved.

## 10. Emergency compromise procedure

1. Mark credential COMPROMISED in inventory.
2. Revoke at provider immediately.
3. Stop affected privileged operations and worker claims.
4. Provision replacement through secret manager.
5. Rotate dependent service tokens/worker identities if exposure could permit impersonation.
6. Review database/provider/GitHub/Render audit logs.
7. Identify data accessed or changed under the credential.
8. Invalidate cached auth state and running workers.
9. Re-run source/history/artifact scan.
10. Notify owners and affected users as required.
11. Record the incident and prevent reactivation of the compromised secret_ref_id.

## 11. Findings

| ID | Severity | Finding |
|---|---|---|
| ROT424-01 | HIGH | legacy Supabase key deprecation is near-term; rotation requires all consumers |
| ROT424-02 | HIGH | grant_admin.py is not ready for modern secret key until header compatibility is fixed |
| ROT424-03 | HIGH | Render manifest and .env.example do not yet declare the new secret variable |
| ROT424-04 | MEDIUM | current API helper is source-compatible but staging/live verification is outstanding |
| ROT424-05 | MEDIUM | no formal credential inventory/owner/rotation receipt exists in current evidence system |
| ROT424-06 | MEDIUM | emergency compromise and ordinary deprecation rotation require different rollback logic |

## 12. Acceptance gates

- [ ] Every secret has an owner, purpose, environment and consumer list.
- [ ] New secret is staged and verified before production activation.
- [ ] Admin script is compatible with the new key format.
- [ ] Render and local documentation are updated through an approved change.
- [ ] Old/new overlap has a bounded end condition.
- [ ] All consumers are confirmed on new key before old key revocation.
- [ ] Compromised key is never used as rollback.
- [ ] Rotation receipt contains metadata only, no secret values.
- [ ] No key is exposed in frontend, logs, artifacts or CI.
- [ ] No credential is created, rotated or revoked by this batch.

## 13. Status and next batch

D-01 remains PENDING. Credential ownership, lifecycle states, Supabase rotation readiness, consumer compatibility and deployment rollback matrix are specified. Current Supabase key migration remains NOT_READY until admin script compatibility, Render configuration and staging validation are complete.

No credential, source, environment, test, workflow, database, API, PR, merge, activation or deployment changed.

**Next Batch 425 — D-01 Credential Boundary Threat Model, Compromise Blast Radius and Least-Privilege Migration Prioritization.**

- Model compromise scenarios for each credential class.
- Map the exact reachable data/actions and affected capabilities.
- Rank least-privilege remediations by risk reduction and migration dependencies.
- Define credential revocation propagation to active jobs, workers and caches.
- Documentation-only; no credential or policy changes.

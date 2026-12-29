# D-01 Supabase Secret-Key Compatibility, Admin Script Safety and Credential Rotation Test Plan — Batch 422

**Document ID:** MINDLOOM-ARCH-427  
**Research batch:** 422  
**Status:** IN_RESEARCH / DRAFT — compatibility and test plan; no credential/code changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 420, 421 and 426  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The API already has a dedicated header test for modern Supabase secret keys:
- modern sb_secret_ key is sent in apikey;
- it is not sent as Authorization: Bearer;
- authenticated user JWT is sent as Bearer alongside publishable apikey;
- NEXT_PUBLIC Supabase variables can configure the API fallback.

The admin script scripts/grant_admin.py does not follow the same rule: it sends the selected key in both apikey and Authorization: Bearer. Because it accepts SUPABASE_SECRET_KEY, it can send a modern API key as a JWT. It also performs an irreversible admin-role update immediately after matching an email; there is no explicit dry-run/confirmation stage in the inspected script.

This batch defines compatibility and operational safety tests. It does not modify the script, tests, credentials or environments.

## 2. Existing test evidence

The inspected tests/test_supabase_api_key_headers.py covers:
1. modern sb_secret_ key is apikey-only;
2. user JWT is Bearer while publishable key is apikey;
3. NEXT_PUBLIC Supabase variables configure API;
4. server-side variables take precedence over public fallbacks.

These are good API-helper tests, but they do not cover:
- scripts/grant_admin.py;
- legacy service_role JWT behavior in the admin Auth API;
- admin script no-match/multiple-match/dry-run/confirmation;
- secret redaction in stdout/stderr/exceptions;
- key rotation across Render and GitHub Actions;
- frontend bundle inspection.

## 3. Header compatibility matrix

| Credential type | apikey header | Authorization header | Allowed consumer |
|---|---|---|---|
| sb_publishable_... | yes | user JWT if authenticated; none for public request | browser/API |
| authenticated user JWT | no, by itself | Bearer user JWT | user-scoped API request |
| legacy service_role JWT | legacy key | Bearer only where the legacy Supabase endpoint requires it; verify exact API behavior | trusted server only |
| modern sb_secret_... | yes | must not be sent as Bearer JWT | trusted server only |
| GitHub workflow token | not Supabase apikey | GitHub API's supported token header | workflow runtime only |
| Groq API key | provider-specific header | provider-specific | API/live benchmark only |
| Google service account | ADC/private file mechanism | Google auth library manages tokens | optional voice worker only |

Supabase documents that modern secret keys are API keys, not JWTs, and that service_role/secret keys bypass RLS and must remain server-side. [Supabase API keys](https://supabase.com/docs/guides/getting-started/api-keys), [Supabase secure data](https://supabase.com/docs/guides/database/secure-data).

The exact legacy Auth Admin API header requirement must be tested against the currently supported Supabase endpoint; do not assume the API helper's PostgREST header test covers the Auth Admin endpoint.

## 4. Admin script safety requirements

Before any future script edit:
- default invocation must be read-only/dry-run;
- require explicit --apply to change app_metadata;
- require explicit operator confirmation (or a non-interactive CI approval token scoped to this operation);
- resolve the exact account by normalized email and fail if zero or multiple matches;
- display only masked user identity and current role, not access tokens or secret values;
- preserve all existing app_metadata fields;
- change only the role field;
- verify the updated user ID and role;
- write an audit event with operator identity, target user ID, previous/new role, timestamp and result;
- do not log request headers, service key or full response payload;
- use separate header construction for legacy JWT and modern secret API key;
- reject unknown key format rather than guessing;
- ensure script is never exposed as a public API route.

A role grant is a high-impact administrative action. A one-line environment variable plus email should not silently perform it without an explicit operator action.

## 5. Compatibility test matrix

### 5.1 API helper
- [ ] sb_secret_ key appears only in apikey.
- [ ] no Authorization header is sent in service mode for modern secret key.
- [ ] user JWT appears only in Authorization; publishable key remains apikey.
- [ ] missing secret key returns a sanitized configuration error.
- [ ] HTTP 401/403 never prints key or response body.
- [ ] server variables override NEXT_PUBLIC fallback variables.
- [ ] legacy service_role JWT is tested against actual PostgREST/Auth endpoint requirements.

### 5.2 grant_admin.py
- [ ] modern sb_secret_ key is not used as Bearer.
- [ ] legacy service_role JWT behavior is explicitly tested.
- [ ] unknown credential prefix fails closed.
- [ ] no-match email exits without mutation.
- [ ] duplicate match exits without mutation.
- [ ] dry-run reports intended change but performs no PUT.
- [ ] without --apply, no PUT occurs.
- [ ] with --apply, explicit confirmation is required.
- [ ] only app_metadata.role changes; other metadata is preserved.
- [ ] response ID and role are verified.
- [ ] request exceptions and stderr contain no key/header values.
- [ ] script's audit output contains target identity and operator but no secret.

### 5.3 Frontend build
- [ ] build includes NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY only.
- [ ] no SUPABASE_SERVICE_ROLE_KEY or SUPABASE_SECRET_KEY string/value appears in browser output.
- [ ] app/page.tsx and app/admin/page.tsx send user JWT, not server key.
- [ ] no secret is embedded into static chunks, source maps or browser environment.
- [ ] .env.example variable names match actual frontend reads.

### 5.4 Rotation
- [ ] replacement key is provisioned before old key is revoked.
- [ ] Render staging can call expected low-risk RPC with new key.
- [ ] production API call paths are verified without displaying key.
- [ ] admin script and API helper both use correct header mode.
- [ ] GitHub Actions benchmark continues with its own Groq secret.
- [ ] old key is revoked only after all consumers have migrated.
- [ ] rollback does not require re-exposing a revoked key.
- [ ] post-rotation logs show no old-key authentication.

## 6. Credential rotation runbook

1. Inventory all consumers from a complete source and deployment scan.
2. Confirm key type and supported Supabase endpoint behavior.
3. Update admin script compatibility first in a separate approved change.
4. Add a test-only fake key matrix; never use production key values in tests.
5. Provision new Supabase secret key.
6. Add it to Render staging secret store, not source or frontend.
7. Run non-sensitive configuration/connectivity/privilege tests.
8. Update production Render secret through the secret manager.
9. Verify API rate-limit RPC, voice job access and admin operation separately.
10. Migrate any remaining scripts/worker consumers.
11. Remove old key from all environments.
12. Revoke old key and verify old-key rejection.
13. Update secret inventory/evidence ledger and incident contact.
14. Monitor for stale deployments/instances still using old key.

Do not rotate Groq or Google credentials as a side effect of Supabase migration. Each provider has its own consumers and rotation/rollback plan.

## 7. Secret-safe admin operation evidence

An admin role change evidence record should contain:
- operation_id;
- operator identity;
- target Supabase user ID (restricted);
- normalized account lookup result count;
- previous/new app_metadata role;
- credential type (legacy or modern), never credential value;
- script version/source digest;
- approval reference;
- timestamp;
- Supabase response status and verification outcome.

Do not store the target user's email in broad telemetry. Keep any account identifier in a restricted audit log with access policy.

## 8. Findings

| ID | Severity | Finding |
|---|---|---|
| KEY422-01 | HIGH | grant_admin.py sends modern SUPABASE_SECRET_KEY as Bearer |
| KEY422-02 | HIGH | admin role grant has no explicit dry-run/confirmation in inspected script |
| KEY422-03 | MEDIUM | API header tests do not cover the admin script's Auth Admin endpoint |
| KEY422-04 | MEDIUM | frontend bundle secret scan is not evidenced by the inspected test suite |
| KEY422-05 | MEDIUM | legacy key migration requires all consumers, not only api/index.py, to be updated |
| KEY422-06 | LOW | .env.example frontend variable mismatch should be corrected in a separate approved documentation/config change |

## 9. Acceptance gates

- [ ] API and admin script header behavior is covered for both legacy and modern key types.
- [ ] Admin script defaults to dry-run and requires explicit confirmation for mutation.
- [ ] No-match/multiple-match admin cases cannot mutate.
- [ ] Admin script preserves unrelated app_metadata.
- [ ] Secret values never appear in output/logs/exception traces.
- [ ] Frontend bundle is verified free of elevated keys.
- [ ] Rotation is staged and all consumers are migrated before revocation.
- [ ] No credential value is read, printed, copied, rotated or modified by this batch.
- [ ] No source, test, script, environment or deployment change is made.

## 10. Status and next batch

D-01 remains PENDING. The API's modern secret-key header behavior is already covered by a focused test, but the admin script has a compatibility gap and lacks explicit dry-run/confirmation. A future key migration must update and test every consumer, not only the API helper.

No credential, source, test, script, environment, database, API, PR, merge, activation or deployment changed.

**Next Batch 423 — D-01 Secret-Scanning Coverage, Git-History/Artifact Exposure Audit and Runtime Redaction Verification Plan.**

- Define complete current-tree and git-history secret scan scope.
- Specify safe scanning of generated frontend bundles, CI artifacts and logs.
- Define redaction tests for HTTP clients, exceptions, traces and admin operations.
- Establish findings triage and credential rotation response.
- Documentation-only; no secret scan or credential access performed.

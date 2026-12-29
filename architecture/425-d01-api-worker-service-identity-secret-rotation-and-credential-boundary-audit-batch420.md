# D-01 API/Worker Service Identity, Secret Rotation and Credential Boundary Audit — Batch 420

**Document ID:** MINDLOOM-ARCH-425  
**Research batch:** 420  
**Status:** IN_RESEARCH / DRAFT — credential boundary/source audit; no credential access or rotation  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 408, 410, 416–424  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The current source has a meaningful separation between the Supabase publishable key and the server-side elevated key:
- normal user-scoped PostgREST calls use the publishable key plus the authenticated user's JWT;
- privileged/admin calls use SUPABASE_SERVICE_ROLE_KEY or the newer SUPABASE_SECRET_KEY fallback;
- the service/secret key is sent through the apikey header only, not as a Bearer JWT;
- Render declares both publishable and elevated Supabase variables as environment entries with values supplied outside the repository;
- GitHub Actions uses GROQ_API_KEY for the live Groq benchmark, but the inspected test workflow does not declare a Supabase service-role secret;
- .env.example documents local secret placement and explicitly says service-role credentials must never use NEXT_PUBLIC variables;
- .gitignore excludes .env and Streamlit secrets.

Important risk:
- the API still uses the broad service_role credential for rate-limit and voice-job privileged operations;
- service_role bypasses RLS and has broad table privileges;
- the current Render config uses the legacy SUPABASE_SERVICE_ROLE_KEY variable, although api/index.py already supports SUPABASE_SECRET_KEY;
- Supabase documentation says legacy anon/service_role keys are being deprecated in early 2027, so migration to the newer server-side secret-key format should be planned before that change.

No credential values were read, printed, copied, rotated or modified.

## 2. Source evidence

| Path | Blob SHA | Relevant finding |
|---|---|---|
| render.yaml | 02f46afd35cf1c6254127a2d6b5ea41846ce4f02 | declares GROQ_API_KEY, SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, SUPABASE_SERVICE_ROLE_KEY; no values are committed |
| .env.example | 7b8d4ec4b5e01f1ea3e43c68acebd4549df34bed | distinguishes browser-safe publishable key from server-only service key; documents optional Google service-account secret file |
| .gitignore | 6ee9bb96f2c3aae84133b333e77b6d493092d8a6 | excludes .env and Streamlit secrets |
| api/index.py | 418c4da1f63e35c30fdbff17db2b27f409cc2ca1 | separates publishable/user-JWT requests from service-role/secret requests |
| src/api_rate_limit.py | 0bcbeec1a4238a99872aa4a886065e03fe6c8055 | pure rate-limit configuration; no credential value |
| src/ai_provider_policy.py | 8c9631993a3a102f860523bd0b21be08ecfae816 | reads Groq budget configuration, not provider key material |
| .github/workflows/mindloom-tests.yml | 3e0199e343747893346564d20b847d38127bf20b | live Groq benchmark receives GROQ_API_KEY from GitHub Actions secret |
| .github/workflows/engine-dependency-audit.yml | 688c8f23cd1b8a0296d63dfbbb82e0487b03f478 | no Supabase service-role secret in inspected workflow |

These are source fingerprints only. They do not prove that the deployed Render/GitHub secret values are correct, current, scoped or rotated.

## 3. Credential inventory and trust boundaries

| Credential/config | Purpose | Where it may exist | Classification |
|---|---|---|---|
| Supabase URL | project endpoint | frontend/server config | public identifier, not a secret |
| Supabase publishable key | client/API project identification under RLS | browser and server | publishable |
| Supabase service_role legacy key | privileged PostgREST access | trusted API only | high-impact secret; bypasses RLS |
| Supabase secret key (sb_secret_...) | newer privileged server API key | trusted API/worker gateway only | high-impact secret; server-only |
| Supabase user access JWT | identity of authenticated learner | request header, transient server memory | sensitive bearer credential |
| GROQ_API_KEY | Groq provider access | API and approved benchmark job | provider secret |
| Google service-account JSON | optional Gemini/Cloud TTS | private secret file only if enabled | high-impact service credential |
| GitHub Actions token | workflow repository access | workflow runtime | short-lived workflow credential |
| Render environment variables | production secret injection | Render service runtime | secret/config boundary |
| MINDLOOM_ALLOWED_ORIGINS | CORS allowlist | API environment | non-secret security configuration |

Never place service-role/secret credentials in:
- frontend NEXT_PUBLIC variables;
- browser bundles, localStorage or URLs;
- repository source, documentation examples or test fixtures;
- logs, exception text, telemetry labels or job payloads;
- learner-facing API responses;
- third-party/native worker images unless the worker truly needs that credential and the trust boundary has been approved.

## 4. Current Supabase request header behavior

The inspected API helper behaves as follows:

### 4.1 User-scoped request
- apikey header uses the Supabase publishable key;
- Authorization header carries the authenticated user's Supabase JWT;
- RLS applies under the authenticated role;
- user ownership should be enforced by RLS and/or narrow owner-scoped RPC.

### 4.2 Privileged request
- elevated key is read from SUPABASE_SERVICE_ROLE_KEY or SUPABASE_SECRET_KEY;
- apikey header carries the elevated key;
- the elevated key is not incorrectly sent as a Bearer JWT;
- no learner Authorization token is attached in service mode.

This distinction is important because modern sb_secret_ keys are API keys, not JWTs. The code comment explicitly handles them through apikey only.

### 4.3 Current privileged operations
The service-role helper is used for privileged operations including:
- consume_rate_limit RPC;
- voice job creation/update/poll/prune paths;
- other admin-scoped database access.

The exact call-site inventory must be regenerated before reducing service-role permissions. Do not revoke the credential while unreviewed code paths still depend on it.

## 5. Render and GitHub environment separation

### 5.1 Render
The inspected Render manifest declares:
- GROQ_API_KEY;
- SUPABASE_URL;
- SUPABASE_PUBLISHABLE_KEY;
- SUPABASE_SERVICE_ROLE_KEY;
- MINDLOOM_ALLOWED_ORIGINS.

Only variable names and public project URL are present in the repository. Actual secret values are not accessible from source inspection and were not requested.

The manifest does not declare a Google service-account secret file or a separate queue-worker credential.

### 5.2 GitHub Actions
The inspected workflow uses GROQ_API_KEY only for the live Groq benchmark. It also uses GitHub's workflow token for repository operations. No Supabase service-role key was found in the inspected test/dependency-audit workflows.

Do not add the Supabase secret to CI merely to make database tests easier. Prefer local disposable Postgres/migration tests and dedicated staging credentials with minimal scope.

### 5.3 Local environment
.env.example uses blank placeholders and explicitly warns against committing real secrets. .gitignore excludes .env. Local development defaults rate limiting to off in the example file; production must not copy that local override unless explicitly approved.

## 6. Supabase legacy key migration

Supabase's current API-key documentation states that legacy anon/service_role keys are being deprecated in early 2027 and recommends publishable/secret keys. It also confirms that the service_role role bypasses RLS and that secret keys must remain in server-controlled components. [Supabase API keys](https://supabase.com/docs/guides/getting-started/api-keys), [Supabase secure data](https://supabase.com/docs/guides/database/secure-data).

Migration requirements:
1. inventory all service_role usage and all deployed environments;
2. confirm the project supports the new secret key format and current SDK/REST header semantics;
3. verify api/index.py's existing SUPABASE_SECRET_KEY fallback in a staging environment;
4. provision the new secret through the provider's secure console;
5. store it only in Render's server-side secret environment;
6. verify publishable/user-auth requests still use the publishable key + user JWT;
7. verify privileged RPCs work using the new secret key through apikey;
8. monitor admin operations and rate-limit behavior;
9. remove the legacy key from runtime configuration only after all consumers migrate;
10. revoke the old key after successful cutover and incident/rollback review.

Do not put both old and new secrets in the same frontend bundle. Do not print either value during validation. A boolean "configured" health field is not a connectivity or authorization test.

## 7. Worker credential model

Target model:
- API application identity: may authenticate users and call enqueue/read/cancel RPCs; no general worker claim/complete.
- Queue worker identity: may claim/heartbeat/complete/fail only approved job classes through narrow RPCs; no arbitrary learner-table or admin-table access.
- Native/parser/model subprocess: receives only the current job payload reference and short-lived scoped access; no database service key.
- Operator identity: read-only diagnostic by default; emergency revoke operations audited.
- Migration identity: schema changes only, not used by runtime worker.

Prefer a dedicated database role/custom JWT for worker RPC access if supported by the deployment. If the current Supabase Data API architecture cannot safely provide a restricted role, place a trusted server-side gateway in front of the queue functions. Do not distribute the broad service_role key to every worker process.

## 8. Secret lifecycle and rotation

Every secret has:
- owner/system;
- purpose and allowed environment;
- secret type and provider;
- creation/rotation date;
- consumer list;
- expiry/rotation policy;
- access audit;
- revocation procedure;
- incident contact/owner.

Rotation protocol:
1. create replacement credential;
2. deploy replacement to one staging environment;
3. verify non-sensitive connectivity/permission checks;
4. deploy to production service through secret manager;
5. verify API/worker behavior and error rates;
6. remove old credential from all consumers;
7. revoke old credential;
8. confirm no old-key authentication remains;
9. update credential inventory and evidence ledger.

For suspected leakage:
- revoke/rotate immediately;
- stop affected service path if necessary;
- inspect audit logs for unauthorized access;
- invalidate active worker sessions and cached credentials;
- review data access under the compromised identity;
- notify owner/security and follow required user-notification process.

Never ask the model or user to paste secret values into chat for validation.

## 9. Secret validation without disclosure

Safe checks:
- variable is present (boolean);
- key prefix/type is expected (prefix only, no full value);
- authenticated low-risk RPC returns expected non-sensitive result;
- database role/function privileges match expected matrix;
- provider returns a minimal account/model-list response if explicitly authorized;
- old credential no longer authenticates after revocation.

Unsafe checks:
- echoing environment variable;
- logging request headers;
- returning token prefix beyond approved provider type;
- putting credential in command-line arguments or process listing;
- sending secrets to browser or diagnostic endpoint;
- writing secret into an evidence receipt.

Evidence receipts store secret identifier/version/reference, never secret material.

## 10. Findings

| ID | Severity | Finding |
|---|---|---|
| CRED420-01 | HIGH | current Render manifest still declares legacy SUPABASE_SERVICE_ROLE_KEY |
| CRED420-02 | HIGH | service_role bypasses RLS and has broad database access; routine worker use must be narrowed |
| CRED420-03 | HIGH | API code already supports SUPABASE_SECRET_KEY, but deployed migration status is unverified |
| CRED420-04 | MEDIUM | GitHub Actions uses Groq secret for live benchmark; no Supabase service-role secret was found in inspected workflows |
| CRED420-05 | MEDIUM | optional Google Cloud TTS secret-file path is documented but not configured in inspected Render manifest |
| CRED420-06 | MEDIUM | local .env.example rate-limit mode is off for development; production must retain enforce mode |
| CRED420-07 | MEDIUM | secret inventory/rotation evidence is not represented in the current architecture evidence ledger |

## 11. Acceptance gates

- [ ] Every credential has owner, purpose, consumer and environment.
- [ ] No secret is present in source, frontend, logs, traces, jobs or evidence receipts.
- [ ] User-scoped requests use publishable key + user JWT.
- [ ] Privileged requests use server-side secret only.
- [ ] Service-role usage has a complete call-site inventory.
- [ ] Worker receives no broad service-role credential where a restricted identity is feasible.
- [ ] New Supabase secret-key format is tested before legacy key revocation.
- [ ] Rotation supports overlapping credentials and verified cutover.
- [ ] GitHub CI uses only required scoped secrets; database integration uses disposable/staging identity.
- [ ] Health endpoints expose configuration state only, never credential material.
- [ ] No credential value is accessed, printed, copied, rotated or changed by this batch.

## 12. Status and next batch

D-01 remains PENDING. Credential boundaries, current Render/GitHub/local secret declarations, Supabase user-vs-service request behavior, worker identity and legacy key migration requirements are documented. No secret values were read and no credential was rotated.

No credential, source, workflow, environment, database, API, worker, test, dependency, PR, merge, activation or deployment changed.

**Next Batch 421 — D-01 Credential Usage Call-Site Closure, Secret Leakage Scan Scope and Environment Parity Verification.**

- Enumerate every secret/environment-variable read and privileged Supabase call site across source, frontend, CI and deployment manifests.
- Distinguish secret values, publishable configuration and user JWTs.
- Define safe static leakage scan and runtime redaction checks.
- Verify local/CI/Render environment parity without reading secret values.
- Documentation-only; no credential or environment changes.

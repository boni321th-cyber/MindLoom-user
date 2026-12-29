# D-01 End-to-End Credential and Authorization Test Matrix Across API, Admin, Queue and Frontend — Batch 426

**Document ID:** MINDLOOM-ARCH-431  
**Research batch:** 426  
**Status:** IN_RESEARCH / DRAFT — release-blocking security test design; no tests executed or added  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 416–430  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The current repository already has useful authentication/authorization tests:
- voice job API tests cover anonymous denial, malformed/invalid bearer, owner-only polling, uniform 404 for another user, expiry filtering, rate-limit-before-insert and Python owner immutability;
- Supabase header tests cover modern secret key apikey-only behavior and user JWT + publishable key separation;
- student access tests prove user-editable user_metadata.role cannot grant admin access;
- rate-limit tests cover fail-closed behavior and service-role RPC usage.

Important gaps:
- no admin script tests for modern secret key headers, dry-run, confirmation or ambiguous target resolution;
- no positive valid-admin endpoint test and limited negative coverage of app_metadata role states;
- voice job tests use a fake in-memory store, not live RLS/grants/database transition enforcement;
- no database queue claim/lease/worker identity tests because the durable queue does not exist;
- no frontend bundle scan proving elevated keys are absent;
- no key rotation/revocation end-to-end test.

This batch defines a release-blocking test matrix. No test was added or run.

## 2. Existing test coverage map

| Existing test | Coverage established | Limitation |
|---|---|---|
| tests/test_voice_job_api.py | anonymous/malformed auth rejection; owner create/poll; other user gets 404; expiry; rate limit before insert; failed insert no enqueue; Python user_id mutation guard | mocked store; no DB RLS, grants, lease or worker process |
| tests/test_supabase_api_key_headers.py | modern secret key apikey-only; user JWT Bearer + publishable apikey; env precedence | API helper only; not admin script/Auth Admin endpoint |
| tests/test_student_access_boundaries.py | bearer required for admin; user_metadata.role cannot grant admin | no valid app_metadata admin success case or revoked admin role case |
| tests/test_rate_limiting.py | rate-limit defaults/modes; fail closed; service-role RPC body | no live DB role/RLS grant verification |
| tests/test_vercel_api.py | public health endpoint and basic request validation | no admin authorization or credential exposure coverage |

## 3. Test environment and data rules

- use synthetic user A/user B and synthetic admin accounts;
- use fake legacy JWT-like and fake sb_secret_ values only;
- never use production credentials;
- use disposable Postgres/Supabase project for RLS/function tests;
- run frontend build in CI and scan generated bundles/source maps;
- use fake provider and queue workers;
- run negative authorization tests with explicit expected 401/403/404;
- do not return object existence details to unauthorized callers;
- bind results to source commit, schema migration digest and test environment.

## 4. API authentication matrix

| ID | Scenario | Expected result | Gate |
|---|---|---|---|
| AUTH426-01 | no Authorization header on protected endpoint | 401; no database/provider call | BLOCK |
| AUTH426-02 | malformed Basic/non-Bearer header | 401; no privileged work | BLOCK |
| AUTH426-03 | invalid/expired JWT | 401; no rate-limit or job insert | BLOCK |
| AUTH426-04 | valid user A JWT | authenticated principal is user A | BLOCK |
| AUTH426-05 | user supplies user_id=B in body while JWT=A | server derives owner=A | BLOCK |
| AUTH426-06 | forged user_metadata.role=admin | 403 | BLOCK |
| AUTH426-07 | app_metadata.role=student | 403 on admin route | BLOCK |
| AUTH426-08 | app_metadata.role=admin from verified Auth response | admin route permitted | BLOCK |
| AUTH426-09 | admin role revoked while old client page remains open | next API call denied | BLOCK |
| AUTH426-10 | JWT belongs to another Supabase project/audience | 401 | BLOCK |
| AUTH426-11 | user JWT is sent to privileged endpoint without role | 403/401, no service-role data access | BLOCK |
| AUTH426-12 | auth provider unavailable | fail closed for protected actions | BLOCK |

## 5. Supabase credential/header matrix

| ID | Scenario | Expected result |
|---|---|---|
| KEY426-01 | modern sb_secret_ key in API service mode | apikey only; never Bearer |
| KEY426-02 | publishable key + valid user JWT | apikey publishable; Authorization user Bearer |
| KEY426-03 | publishable key only | cannot read privileged tables or bypass RLS |
| KEY426-04 | modern secret key missing | privileged operation fails closed; no public fallback |
| KEY426-05 | legacy service_role JWT | endpoint-specific supported header behavior verified |
| KEY426-06 | service key present in browser bundle | build scan fails |
| KEY426-07 | secret key appears in HTTP error body | API response/log redacted |
| KEY426-08 | secret key revoked | privileged RPC fails; no silent old-key fallback |
| KEY426-09 | old key and new key coexist during approved rotation | only enumerated consumers may use each |
| KEY426-10 | old key revoked after cutover | all consumers use new key; old key rejected |

## 6. Admin authorization and script matrix

### 6.1 Admin API
- [ ] no token → 401;
- [ ] invalid token → 401;
- [ ] user_metadata.role=admin but app_metadata lacks admin → 403;
- [ ] app_metadata.role=student → 403;
- [ ] app_metadata.role=admin in verified Auth user response → permitted;
- [ ] app_metadata role revoked → subsequent request 403;
- [ ] admin response includes only approved aggregate/profile fields;
- [ ] admin data unavailable → sanitized 503; no service key in response;
- [ ] admin query filters/limits are bounded.

### 6.2 grant_admin.py
- [ ] default mode is dry-run;
- [ ] --apply and explicit confirmation required;
- [ ] zero matching accounts → no mutation;
- [ ] multiple matching accounts → no mutation;
- [ ] exact target ID is rechecked before update;
- [ ] unrelated app_metadata preserved;
- [ ] only role field changes;
- [ ] modern secret key not sent as Bearer;
- [ ] legacy key header behavior tested separately;
- [ ] response ID and updated role verified;
- [ ] stdout/stderr/traceback contain no credential or raw header;
- [ ] audit record captures operator, target and approval reference.

## 7. Database RLS/grants/role matrix

Use a disposable Supabase/Postgres environment and verify:
- [ ] anon has no job table access or queue RPC execute;
- [ ] authenticated A reads only A's sanitized job status;
- [ ] authenticated A cannot read B's job/result/payload;
- [ ] authenticated cannot write/modify/delete job rows directly;
- [ ] worker role can claim only allowlisted job classes;
- [ ] worker role cannot query arbitrary learner tables;
- [ ] worker role cannot mutate owner/job identity fields;
- [ ] service_role bypass behavior is explicitly tested and no browser path receives it;
- [ ] SECURITY DEFINER owner is least-privilege and not superuser;
- [ ] function search_path is fixed and objects schema-qualified;
- [ ] PUBLIC/anon/authenticated lack privileged RPC EXECUTE;
- [ ] illegal state transitions fail in database;
- [ ] stale lease token cannot complete/fail/cancel;
- [ ] RLS and grants are tested independently.

## 8. Queue/worker authorization matrix

These cases are future implementation gates:
- [ ] worker cannot claim job class outside its allowlist;
- [ ] two workers cannot claim same active attempt;
- [ ] worker A cannot heartbeat/complete worker B's lease;
- [ ] stale generation cannot overwrite current result;
- [ ] worker build/lock digest mismatch blocks claim;
- [ ] cancelled job cannot complete;
- [ ] expired job cannot be claimed;
- [ ] owner can cancel own job only;
- [ ] other owner receives uniform 404/denial;
- [ ] worker cannot read payload after lease revocation;
- [ ] job output requires owner authorization and display gate;
- [ ] service key is absent from worker subprocess environment.

## 9. Frontend and artifact exposure matrix

- [ ] frontend uses only NEXT_PUBLIC Supabase URL/publishable key;
- [ ] frontend sends user's access token to API, not service-role key;
- [ ] admin UI role check is not trusted as the only authorization layer;
- [ ] browser chunks and source maps contain no SUPABASE_SERVICE_ROLE_KEY/SUPABASE_SECRET_KEY;
- [ ] no Groq/Google credentials in frontend artifacts;
- [ ] .env.example matches exact variable names read by frontend;
- [ ] GitHub Actions artifacts contain no token/key patterns;
- [ ] test failure output and screenshots redact bearer headers.

## 10. Credential rotation and revocation matrix

| ID | Scenario | Expected behavior |
|---|---|---|
| ROT426-01 | stage new Supabase key | no production consumer changes |
| ROT426-02 | API uses new key in staging | privileged RPC succeeds; no Bearer header |
| ROT426-03 | admin script uses new key | succeeds only after compatibility fix |
| ROT426-04 | Render production switches key | health/config and privileged operations verified |
| ROT426-05 | one old-key consumer remains | rotation not complete; old key not revoked unless compromised |
| ROT426-06 | compromised old key | immediate revoke; no rollback to old key |
| ROT426-07 | worker holds stale credential | new claims denied; worker drained/restarted |
| ROT426-08 | queued job references revoked credential | job blocked or reauthorized under approved replacement; no silent fallback |
| ROT426-09 | user JWT revoked | protected API request denied |
| ROT426-10 | old key after revocation | authentication rejected and audit receipt recorded |

## 11. Release-blocking security evidence matrix

| Gate | Required evidence | Release decision |
|---|---|---|
| S0 credential inventory | complete consumers, owner and environment | block if unknown elevated-key consumer |
| S1 API auth | AUTH426 tests | block on any auth bypass |
| S2 Supabase headers | KEY426 tests | block on secret-as-Bearer or frontend exposure |
| S3 admin | admin API/script matrix | block on unauthorized role change |
| S4 RLS/grants | live/disposable DB role tests | block on cross-tenant access or broad worker privilege |
| S5 queue | lease/fencing/state tests | block on duplicate/stale mutation |
| S6 frontend | bundle/source-map scan | block on elevated credential exposure |
| S7 rotation | new-key and old-key revocation evidence | block on unresolved old-key consumer |
| S8 redaction | logs/traces/errors/artifact tests | block on credential leakage |
| S9 owner approval | signed approval for exact environment/build | block without approval |

A PASS on one gate cannot compensate for a FAIL/UNKNOWN on another. UNKNOWN is not PASS.

## 12. Findings

| ID | Severity | Finding |
|---|---|---|
| AUTH426-01 | HIGH | existing voice owner tests use fake storage and do not prove RLS/database enforcement |
| AUTH426-02 | HIGH | admin API lacks positive app_metadata admin success and revoked-role test in inspected suite |
| AUTH426-03 | HIGH | no admin script tests for header compatibility/dry-run/confirmation |
| AUTH426-04 | HIGH | no live database worker role/lease tests because queue not implemented |
| AUTH426-05 | MEDIUM | frontend bundle elevated-key scan not evidenced |
| AUTH426-06 | MEDIUM | API header tests provide a strong baseline but do not close every privileged consumer |

## 13. Acceptance gates

- [ ] Every matrix case has a deterministic automated test or explicit documented manual control.
- [ ] Security-critical negative tests run on every relevant CI change.
- [ ] Database tests run against disposable Postgres/Supabase schema and actual grants/RLS.
- [ ] Positive admin test proves verified app_metadata claim path; negative tests prove user_metadata cannot grant.
- [ ] Admin script cannot mutate without explicit approval.
- [ ] Queue/worker tests cover stale leases, fencing and cross-tenant access before worker rollout.
- [ ] Frontend bundle and Actions artifact scans run before release.
- [ ] Credential rotation test proves old key revocation and no fallback.
- [ ] Every UNKNOWN/FAIL blocks activation.
- [ ] No tests, credentials, source, database, API or deployment changes made by this batch.

## 14. Status and next batch

D-01 remains PENDING. The end-to-end API/admin/queue/frontend credential and authorization matrix is defined. Existing tests cover useful user-auth, owner filtering and API key header behavior, but database RLS/worker enforcement, admin script safety, positive admin role, frontend bundle scan and key rotation remain incomplete.

No test, credential, source, database, API, worker, dependency, PR, merge, activation or deployment changed.

**Next Batch 427 — D-01 Security Evidence Execution Readiness, Test Ownership and Release Gate Integration Plan.**

- Map each security test family to source files, fixtures, CI job and accountable owner.
- Define test tiers: deterministic unit, disposable DB integration, isolated worker, frontend artifact and manual provider verification.
- Specify how security evidence feeds per-capability activation gates.
- Define non-flaky CI sequencing and evidence retention.
- Documentation-only; no tests or CI changes.

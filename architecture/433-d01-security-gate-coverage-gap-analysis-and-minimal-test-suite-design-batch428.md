# D-01 Security Gate Coverage Gap Analysis and Minimal Test Suite Design — Batch 428

**Document ID:** MINDLOOM-ARCH-433  
**Research batch:** 428  
**Status:** IN_RESEARCH / DRAFT — minimal test design; no tests or CI changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 416–432  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The current test suite already provides meaningful coverage for user JWT validation, voice-job owner filtering, rate-limit failure behavior and API Supabase header construction. The largest missing security evidence is concentrated in six areas:
1. admin script key compatibility and mutation safety;
2. positive/negative app_metadata admin role behavior;
3. actual database RLS/grants/function privilege enforcement;
4. runtime secret redaction;
5. built frontend artifact secret exclusion;
6. durable queue/worker RPC authorization after that queue exists.

The minimal design should extend existing tests rather than create parallel duplicate suites. Queue tests are explicitly deferred until the queue/RPC implementation exists; creating fake queue tests now would be dummy work.

## 2. S0–S9 gate coverage map

| Gate | Existing evidence | Gap | Minimal next test/artifact |
|---|---|---|---|
| S0 Credential inventory | scoped source audit and dependency inventory | no complete machine-readable secret/consumer inventory or full-tree scan | static credential manifest validation + gitleaks history scan |
| S1 API auth | test_student_access_boundaries.py; test_voice_job_api.py | missing app_metadata role-state matrix and more token boundary cases | extend existing auth tests |
| S2 Supabase headers | test_supabase_api_key_headers.py | admin script not covered; legacy Auth Admin endpoint behavior | add grant_admin header compatibility tests |
| S3 Admin operation | user_metadata spoofing negative test | no positive app_metadata admin path, revoked role, dry-run/confirmation tests | extend admin endpoint tests + new script tests |
| S4 RLS/grants | migration-validation checks owner FK/index/cascade | no RLS/grant/function ACL/state transition tests | disposable Postgres/Supabase integration suite |
| S5 Queue/worker | no durable queue implementation | no atomic claim/lease/fencing tests | blocked until queue RPC and worker exist |
| S6 Frontend | Playwright browser build/E2E | no elevated-key bundle/source-map scan | post-build artifact scanner |
| S7 Rotation | API helper source supports secret fallback | no staging/old-key revocation evidence | manual provider staging runbook and receipt |
| S8 Redaction | API HTTP errors use sanitized messages | no comprehensive logs/traces/provider/admin redaction suite | targeted redaction tests with fake credentials |
| S9 Owner approval | architecture documents define approval | no signed environment/build approval receipt | manual release approval record |

UNKNOWN is not PASS. S5/S7/S9 remain blocked/manual until their prerequisites exist.

## 3. Minimal new/extended test files

### 3.1 Extend existing tests
- tests/test_student_access_boundaries.py:
  - valid verified app_metadata.role=admin succeeds through admin route;
  - app_metadata.role=student returns 403;
  - revoked role returns 403 on next request;
  - user_metadata.role=admin remains denied.
- tests/test_supabase_api_key_headers.py:
  - retain modern secret apikey-only and user JWT tests;
  - add legacy service_role behavior only after the exact Supabase Auth/PostgREST endpoint contract is verified.
- tests/test_voice_job_api.py:
  - retain fake-store owner tests;
  - do not treat them as RLS/DB proof.

### 3.2 New focused script tests
**tests/test_grant_admin_safety.py**
- fake urllib transport;
- modern sb_secret_ header behavior;
- legacy JWT header behavior;
- dry-run default;
- explicit --apply/confirmation;
- zero/multiple account matches;
- exact user ID recheck;
- preserve unrelated app_metadata;
- sanitize HTTPError/traceback;
- no secret in stdout/stderr.

This file is justified because the script has a real source-level compatibility gap and currently performs an admin mutation without a dry-run/confirmation stage.

### 3.3 New DB integration suite
**tests/integration/test_voice_job_rls.py**
- disposable Postgres with Supabase-like roles and auth.uid() test helper;
- RLS owner read;
- cross-user denial;
- no direct authenticated DML;
- service_role BYPASSRLS behavior explicitly documented;
- grants and function EXECUTE restrictions;
- immutable owner and state transition checks after their implementation.

Do not call this a full Supabase equivalence test unless auth schema/roles/grants and relevant extensions are faithfully reproduced. Use a disposable Supabase project for final confirmation where needed.

### 3.4 New redaction suite
**tests/test_secret_redaction.py**
- fake service-role key, fake sb_secret_, fake Groq key, fake JWT;
- API HTTP error body/header redaction;
- provider exception sanitization;
- admin script exception sanitization;
- worker job error JSON excludes payload/credential;
- caplog/stdout/stderr assertions.

### 3.5 New frontend artifact scanner
**scripts/scan_frontend_secrets.py** (name proposed; not created)
- scan Next.js production build output and source maps;
- fail on known elevated-key prefixes and secret environment variable names;
- allow publishable key and public project URL;
- report only rule/path/offset and redacted fingerprint;
- run after next build in web-build job.

### 3.6 Queue tests after queue exists
**tests/integration/test_queue_rpc_security.py** (deferred)
- claim RPC authorization;
- current lease/fencing;
- state transition enforcement;
- cross-worker/tenant denial;
- cancellation/completion race;
- stale worker cannot complete;
- idempotency and retries.

Do not create this suite until the queue schema/RPC contract is implemented. Before that, it would test invented stubs.

## 4. Minimal synthetic fixtures

| Fixture | Purpose | Restrictions |
|---|---|---|
| fake_publishable_key | client/public API header | obviously synthetic |
| fake_sb_secret_key | modern API key header | never resembles live credential |
| fake_legacy_service_role_jwt | legacy header behavior | invalid signed token; test-only |
| fake_user_a_jwt / fake_user_b_jwt | user/tenant separation | synthetic claims |
| fake_admin_app_metadata | positive admin case | verified Auth response fixture |
| fake_user_metadata_admin_spoof | privilege escalation negative | user-controlled metadata |
| fake_provider_key | redaction tests | synthetic only |
| fake_worker_lease | lease/RPC authorization | generated in disposable test DB |

No fixture contains real user data, production secret or real service account JSON.

## 5. Execution order

1. **G1/G2 — admin script and app_metadata tests:** fix the known source gap before any Supabase key migration.
2. **G3 — database RLS/grants tests:** verify actual table/function access and role boundaries.
3. **G4 — redaction tests:** prevent credential exposure through errors/logs.
4. **G5 — frontend artifact scan:** block elevated key in browser build.
5. **G6 — provider staging rotation:** run only after code/CI fixes and owner approval.
6. **G7 — queue/RPC tests:** only after real queue implementation exists.
7. **G8 — canary/owner approval:** exact build, registry, worker and key version.

The sequence minimizes duplication and keeps live provider tests out of ordinary PR CI.

## 6. CI integration design

| Workflow/job | Minimal addition | Required behavior |
|---|---|---|
| unit-tests | run extended auth/admin/header/redaction tests | deterministic, no live secret |
| migration-validation | add RLS/grant/function tests after schema implementation | disposable DB, exact migration set |
| web-build | run artifact secret scanner after next build | only publishable key allowed |
| engine-dependency-audit | no credential secrets required | remain read-only |
| topic-benchmark | keep GROQ_API_KEY only in manual job | no Supabase secret |
| new security-scan job | full tree/history scan and report | no matched secret value in output |

Do not install additional runtime dependencies just to scan a small set of known patterns if an approved CI scanner action already exists. Scanner version and allowlist must be pinned/reviewed.

## 7. Failure policy

- Auth bypass, cross-tenant access, admin escalation, secret leakage, service-role in frontend or stale worker mutation: immediate FAIL/block.
- Missing RLS/worker tests because implementation is absent: BLOCKED, not PASS.
- Provider staging unavailable: INDETERMINATE; no production key rotation.
- Frontend scanner false positive: reviewer may allowlist exact file/rule/fingerprint with reason; never allowlist a whole directory or secret pattern.
- Test skipped due environment: required gate remains UNKNOWN.
- No test is weakened after a failure without a contract/security decision and evidence.

## 8. Minimality rules

- Extend existing tests when they already cover the same behavior.
- One test should prove one security invariant.
- Avoid duplicate auth helper tests in every endpoint file; endpoint-specific tests should verify the endpoint actually uses the helper.
- Do not test internal helper implementation when an observable HTTP/security boundary is available.
- Do not add test fixtures generated from production secrets or learner data.
- Do not build fake queue implementation solely to make a test pass.
- Keep integration tests separate from unit tests so ordinary CI remains fast and deterministic.

## 9. Findings

| ID | Severity | Finding |
|---|---|---|
| GAP428-01 | HIGH | admin script modern-key and mutation safety is the first concrete test gap |
| GAP428-02 | HIGH | current voice tests do not prove database RLS/grants |
| GAP428-03 | HIGH | queue security tests are blocked until actual queue implementation |
| GAP428-04 | HIGH | frontend artifact elevated-key scan is missing |
| GAP428-05 | MEDIUM | app_metadata positive/revoked role coverage should extend existing auth test |
| GAP428-06 | MEDIUM | runtime redaction needs explicit synthetic secret tests |
| GAP428-07 | MEDIUM | full history scan and provider key rotation require authorized staging/security access |

## 10. Acceptance gates

- [ ] Every S0–S9 gate maps to an existing or explicitly blocked test/evidence artifact.
- [ ] No duplicate test suite is created for already-covered behavior.
- [ ] Admin script tests cover modern/legacy keys, dry-run and confirmation.
- [ ] RLS/grant tests use disposable DB and are not confused with fake-store tests.
- [ ] Frontend artifact scanner allows only publishable keys.
- [ ] Redaction tests use synthetic values and inspect logs/trace/output.
- [ ] Queue tests remain deferred until real schema/RPC exists.
- [ ] Live provider/rotation tests are separated from PR unit tests.
- [ ] Required missing/unknown tests block activation.
- [ ] No tests, fixtures, scripts or CI changes created by this batch.

## 11. Status and next batch

D-01 remains PENDING. The minimal non-duplicative security test suite is specified, with priority on admin script safety, app_metadata role checks, real DB RLS/grants, runtime redaction and frontend bundle scanning. Queue tests remain deliberately blocked until the queue implementation exists.

No tests, fixtures, scripts, CI, source, credentials, database, API, PR, merge, activation or deployment changed.

**Next Batch 429 — D-01 Security Test Dependency Graph, Environment Cost and CI Runtime Budget.**

- Map dependencies between test suites and exact environment prerequisites.
- Estimate relative runtime/cost without inventing measurements.
- Define parallelism boundaries and resource isolation.
- Keep free-tier CI bounded while preserving all release-blocking checks.
- Documentation-only; no CI or test changes.

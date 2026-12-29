# D-01 Security Evidence Execution Readiness, Test Ownership and Release Gate Integration Plan — Batch 427

**Document ID:** MINDLOOM-ARCH-432  
**Research batch:** 427  
**Status:** IN_RESEARCH / DRAFT — CI/test execution plan; no tests or workflows changed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 416–431  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The current GitHub Actions setup already has a useful separation:
- core unit tests run without production Supabase credentials;
- a disposable PostgreSQL 17 service validates the voice ownership migration;
- the live Groq topic benchmark is a separate manual workflow job and receives GROQ_API_KEY only there;
- web build and browser playback tests run separately;
- dependency contract audit runs on Python 3.12/3.13;
- optional dependency smoke covers science-core, chemistry and language-nlp only.

The migration validation job checks nullable legacy owner rows, owner foreign key, index and cascade behavior, but it does not validate RLS, grants, function ACLs, state transitions or queue RPCs.

This batch maps security evidence to CI tiers, owners and release gates. No tests or workflows were modified or executed.

## 2. Current workflow evidence

### 2.1 MindLoom core tests
- triggers: pull request to main, push to main/work branches and manual dispatch;
- permissions: contents:read, actions:read;
- unit-tests job installs base requirements + science-core + pypdf/httpx and runs unittest discovery;
- migration-validation job uses disposable PostgreSQL 17 and validates the voice ownership migration;
- topic-benchmark job runs only on workflow_dispatch and receives GROQ_API_KEY; GitHub token is used to download a prior benchmark artifact;
- web-build job installs Node dependencies, runs voice mapping and Playwright E2E tests, then builds Next.js.

### 2.2 Engine dependency contract audit
- triggers on engine/dependency/test changes and manual dispatch;
- permissions: contents:read;
- contract-audit job runs Python 3.12 and 3.13;
- optional-adapter-smoke tests science-core, chemistry and language-nlp on Python 3.12/3.13;
- engine dependency inventory artifact has 30-day retention.

### 2.3 Migration validation boundary
The current PostgreSQL migration job:
- creates a disposable auth schema/users table;
- creates a simplified voice_generation_jobs base table;
- applies the ownership migration;
- confirms old row remains NULL-owner;
- checks owner/expiry index;
- checks foreign key cascade;
- verifies unknown owner UUID is rejected;
- verifies deleting auth user cascades to owned job.

It does not test:
- RLS policies or role grants;
- service_role BYPASSRLS;
- function owner/security/search_path/EXECUTE;
- voice-job legal transition enforcement;
- atomic queue claim, lease or fencing;
- idempotency/cancellation/reconciliation.

The test proves the ownership migration behavior under the simplified schema, not the complete production Supabase catalog.

## 3. Test tier model

| Tier | Environment | Scope | Secret policy | Release use |
|---|---|---|---|---|
| T0 Static/config | CI source checkout | secret patterns, dependency manifests, route/schema drift | fake values only | pre-merge blocker |
| T1 Deterministic unit | Python/Node CI | auth helpers, header construction, admin script logic, state-machine pure functions | no production secret | pre-merge blocker |
| T2 Disposable DB integration | ephemeral PostgreSQL/Supabase schema | migrations, RLS, grants, RPC, role membership, transition constraints | synthetic JWT/roles | pre-merge/release blocker |
| T3 Queue concurrency | disposable DB + controlled worker processes | atomic claims, leases, fencing, retry/cancel races | no provider key | release blocker before worker rollout |
| T4 Isolated worker integration | staging-like isolated process/container | dependency imports, native/parser/model boundaries, resource limits, cancellation | scoped test credentials only | per-worker release blocker |
| T5 Frontend artifact | production-mode Next build | bundle/source map secret scan, user JWT flow, admin UI authorization | publishable key only | every frontend release |
| T6 Provider staging | approved staging account | Groq/Google/Supabase external API compatibility, quotas, rotation | provider-specific staging secret | manual owner approval |
| T7 Production canary | exact production build and registry snapshot | operational SLO, worker readiness, rollback | production secret manager only | explicit owner sign-off |

A lower tier cannot substitute for a higher tier. Import smoke cannot substitute for adapter correctness; fake DB cannot substitute for RLS; a successful job cannot substitute for oracle verification.

## 4. Test ownership

| Test family | Accountable owner role | Reviewer role | Primary artifacts |
|---|---|---|---|
| API authentication/JWT | backend API owner | security reviewer | T1 auth test report |
| Supabase header/key compatibility | backend/platform owner | security reviewer | T1 header matrix |
| Admin role and grant script | platform/admin owner | security reviewer | T1 admin mutation report |
| RLS/grants/RPC | database owner | security reviewer | T2 catalog + authorization report |
| Queue/worker lifecycle | runtime/worker owner | backend + security | T3 state/lease/failure receipts |
| Native/parser/model isolation | worker owner | security/domain reviewer | T4 import/resource/security report |
| Frontend bundle | frontend owner | security reviewer | T5 artifact scan |
| Provider compatibility/rotation | provider owner | platform/security | T6 staging receipt |
| SLO/canary/release | operations owner | product/release owner | T7 canary/rollback evidence |

One person may hold multiple operational roles in a small team, but the reviewer should be independent for high-impact credential/RLS/admin changes.

## 5. Existing tests mapped to tiers

| Test file | Tier | Existing coverage | Missing work |
|---|---|---|---|
| test_student_access_boundaries.py | T1 | user JWT, admin bearer requirement, user_metadata role cannot grant admin | positive admin app_metadata path; revoked role |
| test_voice_job_api.py | T1 | owner filtering, anonymous denial, fake store, owner mutation guard | T2 RLS/grants and T3 worker lease |
| test_supabase_api_key_headers.py | T1 | modern secret key apikey-only, user JWT/publishable separation | admin script header behavior |
| test_rate_limiting.py | T1/T2 boundary | fail closed, service-role RPC request | real RPC privileges and role grants |
| test_engine_dependency_audit.py | T0/T1 | dependency inventory regression | full lock/native/worker verification |
| test_library_readiness.py | T1 | find_spec/inventory behavior | import/adapter/worker state semantics |
| migration-validation workflow | T2 partial | owner FK/index/cascade/legacy NULL row | RLS/grants/function/state-machine |
| Playwright browser tests | T5 partial | voice mapping and playback synchronization | elevated-key bundle scan |
| topic-benchmark job | T6 | manual live Groq benchmark | provider secret rotation and privacy review |

## 6. CI sequencing

### Pull request (fast, deterministic)
1. T0 static secret scan and manifest checks.
2. T1 auth/header/admin pure tests.
3. T1 core unittest suite with fake providers.
4. T2 disposable DB migration/RLS/RPC tests.
5. T5 frontend build and bundle scan.
6. T0/T1 dependency audit.

Do not run live Groq/Google calls in ordinary PR tests.

### Worker-specific release
1. T2 schema/RLS/role tests.
2. T3 concurrent queue/lease/fencing/failure-injection suite.
3. T4 dependency import, native asset and resource profile.
4. T6 staging provider tests if required.
5. T7 canary only after all previous gates pass.

### Artifact retention
- test reports contain synthetic data and no credentials;
- artifact upload uses allowlisted paths, not entire workspace;
- reports redact prompts, user IDs and provider responses;
- artifact retention is explicit per report class;
- benchmark artifacts must be checked for learner/privacy data before publication.

## 7. Non-flaky test design

- use fake clock for expiry/lease tests;
- use synchronization barriers for concurrent claims/cancel races;
- avoid arbitrary sleep/retry loops;
- use deterministic provider fakes;
- seed property-based tests and preserve minimized failures;
- use disposable DB schemas with known migrations;
- never share mutable fixtures between parallel test cases;
- distinguish environment setup failure from product assertion failure;
- record Python/Node/Postgres/runtime versions;
- keep test order independent;
- run slow native/resource tests in separate jobs with explicit timeouts.

## 8. Evidence artifacts and gate integration

Every test job emits:
- source commit/tree digest;
- workflow/run ID;
- environment and dependency lock digest;
- test suite version;
- scenario IDs and counts;
- PASS/FAIL/SKIP/INDETERMINATE;
- sanitized failure reason;
- evidence receipt digest;
- artifact retention classification.

Release gate consumes machine-readable evidence by exact contract/credential/worker identity. It must reject:
- missing artifact;
- expired receipt;
- wrong source/lock/registry digest;
- SKIP for required test;
- INDETERMINATE where PASS is required;
- stale test run against an earlier commit;
- artifact containing credential/learner data.

Do not manually edit the test report to mark a gate green.

## 9. Release gate mapping

| Security gate | Required CI tiers | Blocking condition |
|---|---|---|
| S0 credential inventory | T0 | unknown elevated-key consumer |
| S1 API auth | T1 | any unauthorized action succeeds |
| S2 key headers | T1/T6 | secret sent as Bearer or leaked |
| S3 admin | T1/T2 | unauthorized role change |
| S4 RLS/grants | T2 | cross-tenant read/write or broad worker grant |
| S5 queue/worker | T2/T3/T4 | stale lease, duplicate side effect or unsafe cancellation |
| S6 frontend | T5 | elevated credential in bundle/source map |
| S7 rotation | T6 | old key still active/consumer unresolved |
| S8 redaction | T0/T1/T4/T5 | credential appears in logs/traces/artifacts |
| S9 approval | T7 | no exact build/environment owner approval |

UNKNOWN/FAIL/SKIP on a required gate blocks activation. No averaging across gates.

## 10. Findings

| ID | Severity | Finding |
|---|---|---|
| EXEC427-01 | HIGH | current migration validation covers ownership FK/index/cascade, not RLS/grants/RPC/state machine |
| EXEC427-02 | HIGH | security tests need separate disposable DB and queue concurrency tiers |
| EXEC427-03 | HIGH | no tests exist for grant_admin.py modern key behavior or dry-run confirmation |
| EXEC427-04 | MEDIUM | current CI installs science-core into core unit environment, unlike Render base API |
| EXEC427-05 | MEDIUM | frontend build lacks evidenced elevated-key bundle scan |
| EXEC427-06 | MEDIUM | live provider benchmark is correctly separated from ordinary PR tests but needs explicit privacy/retention review |
| EXEC427-07 | LOW | existing workflow permissions are contents:read/actions:read in inspected workflows, a positive baseline |

## 11. Acceptance gates

- [ ] Every test family has an accountable owner and independent reviewer.
- [ ] T0–T7 tiers are separated by environment and secret policy.
- [ ] T2 tests actual RLS/grants/RPC/function security in disposable DB.
- [ ] T3 tests atomic claim, lease, fencing, retry and cancellation races.
- [ ] T5 scans built frontend bundles/source maps for elevated credentials.
- [ ] T6 uses provider-specific staging secrets and never runs in ordinary PR.
- [ ] Evidence artifacts are immutable, sanitized and bound to exact source/lock digests.
- [ ] Required SKIP/UNKNOWN/FAIL states block release.
- [ ] Existing CI permissions remain least-privileged or are tightened further.
- [ ] No tests, workflows, dependencies, code or deployment changed by this batch.

## 12. Status and next batch

D-01 remains PENDING. Security test ownership, T0–T7 execution tiers, CI sequencing, evidence artifacts and release-blocking gate integration are specified. Existing CI already has useful unit, migration, dependency, provider-benchmark and browser jobs, but database authorization and queue worker tests remain incomplete.

No tests, workflows, dependencies, code, credentials, database, API, PR, merge, activation or deployment changed.

**Next Batch 428 — D-01 Security Gate Coverage Gap Analysis and Minimal Test Suite Design.**

- Reconcile every required S0–S9 gate with actual existing tests/workflows.
- Identify the smallest non-duplicative test additions that close blockers.
- Define exact new test modules/fixtures and ordering without creating them.
- Separate tests that can run now from those blocked on queue/RPC implementation.
- Documentation-only; no tests or CI changes.

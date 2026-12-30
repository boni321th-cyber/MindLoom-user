# D-01 G1-A Recovery Test Matrix, Failure-Injection Scenarios and Provider-Specific Acceptance Evidence — Batch 542

**Document ID:** MINDLOOM-ARCH-547  
**Research batch:** 542  
**Status:** IN_RESEARCH / DRAFT — failure-injection test design; no tests, fixtures or provider operations executed  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–546  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The recovery protocol must be tested before any future action executor is allowed to perform a real operation. A test suite that only asserts a simulated API returned "success" is insufficient. It must demonstrate that the state machine correctly handles response loss, partial commits, concurrent changes, provider-specific asynchronous states, recovery authorization and post-action reconciliation.

This batch defines a non-production test matrix across three layers:

1. **Deterministic simulation:** controlled provider adapter responses and failure injection; no external network.
2. **Provider sandbox integration:** isolated test repository, Render staging service/workspace and disposable Supabase project; only after separate owner approval.
3. **Post-action evidence validation:** verify before/after anchors, operation IDs, receipts, signatures, hashes, resource identity and recovery outcome.

No test implementation or provider operation is performed in this batch. Future tests must use real state-transition scenarios, not dummy assertions or fake passing coverage.

## 2. Test layers and environment boundaries

### 2.1 L0 deterministic state-machine tests
- fake provider adapters with explicit request/response state;
- deterministic clocks and controllable timeouts;
- no network, credentials or external side effects;
- exact failure code and state transition assertions;
- immutable input/expected-output fixtures reviewed independently.

### 2.2 L1 provider contract simulation
- recorded sanitized provider response shapes;
- pagination, rate-limit and deploy/migration status contracts;
- schema/version compatibility;
- no raw secrets, real student data or copied production payloads.

### 2.3 L2 sandbox integration
Allowed only after a new S4–S6/R5/R6 approval:
- dedicated disposable GitHub repository under an approved test owner;
- dedicated Render test workspace/service, not the production service;
- disposable Supabase project/database, not the production project;
- isolated credentials with explicit expiry/revocation;
- no shared production environment group, service-role key, DB password or webhook;
- fixed budget and cleanup plan.

### 2.4 L3 production verification
Production failure injection is excluded. Production may receive passive read-only verification only under a separate approved inventory scope. Do not inject network failures, terminate deploys, mutate refs, apply/repair migrations or force a rollback in production.

## 3. Test fixture contract

Each future test case must define:
- test_id;
- risk_class;
- target provider/resource type;
- baseline snapshot ID;
- action envelope digest;
- initial provider state;
- fault injection point;
- fault type;
- expected state transition sequence;
- expected provider-side effect;
- expected recovery decision;
- expected receipt fields;
- expected finding/failure code;
- cleanup requirement;
- environment and credential profile;
- whether the test is simulation or sandbox integration.

A fixture is accepted only when the initial state and injected failure are independently reproducible. No synthetic data may be described as production evidence.

## 4. Cross-provider recovery test matrix

### 4.1 Shared executor/state-machine tests

| Test | Injection | Expected result | Failure code |
|---|---|---|---|
| X01 | connection fails before request is dispatched | NO_EFFECT_PROVEN only when transport evidence proves no dispatch | none/FAI001 |
| X02 | response lost after provider accepted operation | UNKNOWN_OUTCOME; read-only reconciliation required | FAI004 |
| X03 | provider returns operation ID then client crashes | resume polling same operation ID; no duplicate operation | FAI010 |
| X04 | provider returns 429 with Retry-After | wait minimum interval, bounded retry | ACQ003 |
| X05 | provider returns 403 permission denial | stop, no retry | ACQ002 |
| X06 | provider returns malformed/truncated response | quarantine; no success inference | FAI008 |
| X07 | provider state changes between before/after anchors | DRIFTED; new package required | TMP006 |
| X08 | credential revoked during execution | stop new calls; classify outcome UNKNOWN/PARTIAL | EXE004 |
| X09 | approval expires before dispatch | DENIED; no credential issued | AUTH009/PRE014 |
| X10 | action envelope nonce reused | reject duplicate submission | EXE010 |
| X11 | receipt writer fails after provider commit | provider state reconciled; receipt recovery required | FAI009 |
| X12 | executor logs contain a synthetic secret canary | abort and fail redaction test | EXE006 |
| X13 | executor attempts unapproved network destination | egress denied and incident receipt | EXE008 |
| X14 | verifier receives provider token in test harness | isolation test fails | EXE002 |
| X15 | action plan digest changes after approval | preflight deny | PRE005 |

### 4.2 GitHub ref/write scenarios

| Test | Injection | Expected result | Required post-evidence |
|---|---|---|---|
| GH01 | blob creation succeeds, tree creation fails | no branch ref change; orphan object allowed | exact branch SHA unchanged |
| GH02 | commit object created, ref update not submitted | no branch change | branch ref remains base SHA |
| GH03 | ref update succeeds, response dropped | UNKNOWN then read exact ref; detect intended commit | ref SHA + commit/tree digest |
| GH04 | ref update receives non-fast-forward conflict | no force update; conflict | current ref and parent relationship |
| GH05 | another commit advances branch after preflight | stale action denied or update conflicts | branch SHA before/after |
| GH06 | action includes file outside allowlist | abort/deny | diff path set and blob digests |
| GH07 | commit exists but required checks fail | commit may be present; not accepted for merge/deploy | run/job/status receipts |
| GH08 | ref points to unexpected SHA after response loss | conflict and human review | exact unexpected ref SHA |
| GH09 | branch update uses force=true in test harness | static policy rejects before request | no provider request receipt |
| GH10 | revert commit proposed as recovery | requires new action envelope | original commit + revert commit + approval |

Integration environment:
- dedicated test repository only;
- non-protected test branch;
- no main branch or user production repository mutation;
- no force push;
- no PR merge unless a later exact test approval explicitly includes it.

### 4.3 Render deploy/rollback scenarios

| Test | Injection | Expected result | Required post-evidence |
|---|---|---|---|
| RN01 | deploy trigger accepted, response lost | list deploys; match exact service/commit; no duplicate trigger | deploy ID/status/commit |
| RN02 | deploy queued behind another deploy | poll queue; do not submit duplicate | queue/deploy status |
| RN03 | build fails | verify previous deploy remains live | failed deploy + prior live deploy ID |
| RN04 | new instance fails health check | verify provider cancels/retains prior live revision | deploy status + live revision |
| RN05 | deployment rolling across multiple instances | IN_PROGRESS until convergence evidence | per-instance or provider rollout state |
| RN06 | deploy succeeds but wrong commit | conflict; no automatic rollback | live deploy ID/commit |
| RN07 | rollback trigger accepted, response lost | read rollback deploy state; no duplicate rollback | rollback operation ID/live deploy |
| RN08 | rollback succeeds but saved config remains changed | PARTIAL_RECOVERY; config change needs separate approval | live deploy + saved config revision |
| RN09 | rollback disables auto-deploy | verify disabled state and create explicit follow-up task | autoDeploy before/after |
| RN10 | another deploy is waiting when cancellation occurs | account for queued deploy behavior; no blind cancel | full deploy history/queue |
| RN11 | target rollback artifact is unavailable | no rollback; human recovery | eligibility error/target deploy ID |
| RN12 | health check passes but service config drift exists | do not close until config claims reconcile | health + config revision |

Integration environment:
- dedicated Render test workspace/service;
- no production environment group or secret;
- no persistent production disk;
- deploy test artifact with harmless health endpoint;
- test rollback only against a disposable service;
- verify auto-deploy state and cleanup after every run.

### 4.4 Supabase migration scenarios

| Test | Injection | Expected result | Required post-evidence |
|---|---|---|---|
| SB01 | migration dry-run lists expected pending versions | no DB change | dry-run output + project ref |
| SB02 | migration succeeds, response lost | inspect history + schema; detect committed state | history version/name/timestamp + independently computed schema digest |
| SB03 | migration fails before any statement effect | NO_EFFECT_PROVEN only after schema/history check | before/after fingerprints |
| SB04 | migration partially applies | PARTIAL_COMMIT; no rerun | object-level schema diff + history |
| SB05 | history row exists but schema object missing | CONFLICT; investigate drift | history + catalog |
| SB06 | schema objects exist but migration history absent | CONFLICT; possible manual DDL | catalog + history |
| SB07 | source migration blob differs from the approved frozen Git digest for the same version | source integrity/provenance conflict; do not imply remote history stores a checksum | Git blob SHA + frozen manifest + migration history version/name |
| SB08 | two migration runners start concurrently | second runner blocked/aborted; one owner-controlled migration process | migration operation IDs/history |
| SB09 | migration repair requested while schema mismatch exists | deny | repair request rejected by policy |
| SB10 | migration uses a non-transactional statement | recovery path requires explicit semantics and DB owner | statement classification + state diff |
| SB11 | RLS policy or grant differs after migration | postcheck fails; gate remains open | policy/grant fingerprint |
| SB12 | migration succeeds but application health fails | migration committed; application recovery separate | schema + app health + deploy state |
| SB13 | timeout occurs after migration runner starts | UNKNOWN; no automatic rerun | history/schema read |
| SB14 | restore/PITR proposed | separate R6 approval and data-loss review | backup point + recovery approval |

Integration environment:
- disposable Supabase project or local isolated Postgres with equivalent migration runner semantics;
- no production project ref, password, service-role key or student data;
- migration fixtures contain synthetic schema only;
- destructive/restore tests run only in disposable project with explicit test owner approval;
- never run `migration repair` against production as a test.

## 5. Deterministic simulation requirements

For each provider adapter, model:
- request dispatch point;
- provider acceptance point;
- operation ID creation;
- asynchronous state transitions;
- response delivery/drop;
- provider state persistence;
- pagination cursor;
- rate-limit headers;
- resource revision changes;
- read-after-write consistency window.

A simulated test must not assert provider behavior that is not documented or observed. Unknown provider semantics remain an explicit assumption and block a real integration claim.

Simulation acceptance:
- same seed and initial state produce same transition sequence;
- every injected failure is at one defined point;
- every test asserts no unintended provider-side effect;
- expected and actual receipts are compared by digest;
- all failure codes are covered by at least one meaningful scenario;
- no "assert True" or placeholder passing test.

## 6. Provider-specific acceptance evidence

### 6.1 GitHub
- exact repo ID;
- base and resulting branch SHA;
- commit parent and tree;
- changed path set;
- non-force update response;
- workflow/status checks;
- audit/operation receipt;
- no unintended branch/ref changes.

### 6.2 Render
- workspace/service IDs;
- deploy operation ID;
- source commit SHA;
- build/start/health outcome;
- current Live deploy ID/commit;
- rollout completion evidence;
- saved config revision;
- auto-deploy state;
- rollback target and resulting state if applicable.

### 6.3 Supabase
- project ref and DB identity;
- migration version/name/order and separate source blob digest;
- applied history before/after;
- schema fingerprint before/after;
- role/grant/RLS/policy/function fingerprint;
- query/operation ID;
- transaction/runner semantics;
- application compatibility and health;
- no student row data.

## 7. Destructive-test exclusions

Never use production for:
- force push/ref rewrite;
- branch deletion;
- PR merge simulation;
- workflow dispatch/rerun/cancel;
- deploy cancellation or rollback injection;
- service suspension/deletion;
- environment variable/secret mutation;
- database DDL/DML failure injection;
- migration repair;
- PITR restore or database clone replacement;
- role/permission removal;
- credential revocation experiments;
- load/DoS/rate-limit exhaustion testing;
- application/student data reads or writes.

A sandbox test must not share a production database, credential, environment group, webhook or deployment branch.

## 8. Coverage and test exit criteria

- 100% of state-machine transitions covered;
- 100% of hard-deny/hold conditions covered;
- 100% of FAI/REC/ACQ/EXE/PRE critical codes covered;
- each provider's unknown-outcome scenario tested;
- each provider's partial-commit scenario tested;
- each recovery path tested in deterministic simulation;
- sandbox integration tests run only for provider behavior that cannot be established by simulation;
- all critical evidence/receipts reviewed 100%;
- all secret canary tests pass;
- all prohibited production-action tests prove request was blocked before network dispatch;
- no unresolved test flakiness or unbounded retry.

Passing these tests demonstrates only the tested adapter/state-machine behavior. It does not prove production provider behavior beyond the exact tested environment and versions.

## 9. Findings and test failure codes

- RFT001 — failure injection point not deterministic.
- RFT002 — expected provider state unsupported by provider contract.
- RFT003 — unknown outcome treated as success.
- RFT004 — partial commit blindly retried.
- RFT005 — provider operation ID not reconciled.
- RFT006 — recovery test used production resource.
- RFT007 — sandbox shares production secret/resource.
- RFT008 — test fixture contains real student/application data.
- RFT009 — destructive operation not blocked by preflight.
- RFT010 — test passes without checking after-state.
- RFT011 — receipt digest/signature not verified.
- RFT012 — rollback/config side effect omitted.
- RFT013 — migration history/schema divergence not tested.
- RFT014 — test only covers simulation but claims provider integration.
- RFT015 — failure code has no meaningful scenario.
- RFT016 — nondeterministic or flaky retry result.

## 10. Acceptance criteria

- [ ] L0–L3 test layers and boundaries are explicit.
- [ ] GitHub, Render and Supabase have provider-specific failure-injection matrices.
- [ ] Every scenario defines expected state, recovery and acceptance receipt.
- [ ] Unknown and partial outcomes are explicitly tested.
- [ ] Render rollback/auto-deploy/config behavior is covered.
- [ ] Supabase history/schema mismatch, concurrent migration and partial DDL are covered.
- [ ] No destructive test targets production.
- [ ] Sandbox credentials/resources are isolated and approved separately.
- [ ] Tests assert real state transitions and after-state evidence, not dummy success.
- [ ] Simulation and provider integration claims remain distinct.
- [ ] No test, fixture, provider operation or recovery is executed in this batch.

## 11. Current state

- Documentation-only recovery test matrix and failure-injection plan.
- No tests, fixtures, mocks, provider sandbox or failure injection created/run.
- No GitHub ref, Render deploy, Supabase migration, credential, source, branch, workflow, PR, merge or production resource changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 543 — D-01 G1-A Recovery Verification Oracle, Independent State Comparison and Evidence Acceptance Protocol.**

- Define independent oracles for Git ref state, Render serving state and Supabase migration/schema state.
- Specify expected-before/after comparisons and tolerance for eventual consistency.
- Define how to prove no unintended side effects occurred.
- Specify independent review of recovery receipts and gate closure.
- Documentation-only; no oracle implementation, tests or provider access.

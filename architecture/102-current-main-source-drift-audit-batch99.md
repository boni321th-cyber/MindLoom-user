# 102 — Current Main Source-Drift Audit: Capability Metadata, Chemistry CI & Voice Ownership

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 99  
**Document ID:** MINDLOOM-MAIN-SOURCE-DRIFT-102  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-drift audit; CI pass and live deployment not verified  
**Repository:** boni321th-cyber/MindLoom-user  
**Source comparison:** main baseline 718a804fde8716289373b67d6e187ac02f135c3b → current main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Architecture branch at audit:** docs/mindloom-architecture-plan (current head must be read from GitHub branch metadata at each future audit)  
**Scope:** all source/config/test/migration changes on current main since the historical source baseline, with detailed review of dependency audit, adapter metadata, chemistry optional CI and voice-job ownership.  
**Change type:** Documentation only. No application code, tests, dependency files, migration, database, merge or deployment changed.

---

## 0. Executive result

The current main branch has advanced **53 commits** beyond the historical source baseline. The GitHub compare reports **18 changed files**. This source delta had not been comprehensively incorporated into the earlier architecture audit.

The changes are materially positive:
- SymPy is now imported only when the linear-equation capability executes.
- Capability manifests expose an adapter-binding label.
- A 423-line static dependency/test-binding inventory script was added.
- CI now audits all 25 subject-engine manifests and installs optional Chemistry adapters in a dedicated smoke job.
- Chemistry tests now exercise RDKit, ChemPy and Cantera when installed, or assert explicit unavailability.
- Voice jobs are now tied to authenticated Supabase user IDs; polling filters by owner and expired jobs are hidden.
- Guest lesson playback is explicitly text/board-only; voice requires sign-in.
- A migration adds nullable voice-job ownership with an Auth foreign key and owner/expiry index.

However, these changes do **not** establish production readiness or close all previously identified risks. Important residuals:
1. Chemistry optional-adapter CI runs on Python 3.13, while Render is configured for Python 3.12. Target-version parity is incomplete.
2. The Chemistry CI installs ChemPy, so its preferred path is exercised; the SymPy fallback path is not independently forced/tested in that job.
3. Chemistry tests are smoke/reference fixtures, not complete independent oracle suites.
4. The adapter-binding resolver inspects Python bytecode names/closures heuristically. It is not an explicit immutable handler/adapter declaration and can misidentify a factory/helper as the final callable.
5. Static AST test-binding extraction is evidence of source patterns, not proof that a test ran, passed, covered meaningful input boundaries or established correctness.
6. The 25-engine test exercises domain_query and knowledge_search across 25 subject contexts with RAG retrieval mocked to return an empty isolated store; it correctly asserts no_approved_evidence. Additional individual direct-engine smoke tests exist for selected capabilities, but the test does not prove all declared capabilities or 25 complete teaching engines are production-ready.
7. Voice job ownership is materially improved, but jobs still run through in-process FastAPI BackgroundTasks; process restart recovery and hard cancellation are not solved.
8. The same voice rate-limit bucket is consumed by both synthesis creation and polling. Frequent polling can consume the user's voice-generation quota.
9. Guest voice is intentionally disabled in the current frontend/API. This is a product/budget decision requiring owner acceptance, not an accidental backend failure.
10. The voice ownership migration is tested against a synthetic PostgreSQL schema, not the full live Supabase schema/RLS policy set.

No local tests were run by this audit. GitHub Actions metadata was queried for the exact main head SHA: one push run, “MindLoom core tests”, was returned with completed/success. No engine-dependency-audit run was returned for that head SHA in the queried push/pull_request result set. This does not prove that the workflow never ran on another commit/event; it means its successful execution at this exact head is not established by the available run lookup.

---

## 1. Exact main-branch source delta

GitHub compare result:
- Base: 718a804fde8716289373b67d6e187ac02f135c3b.
- Head: 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.
- 53 commits ahead; 0 behind; 18 changed files.

Changed paths:

| File | Change | Architecture relevance |
|---|---|---|
| .github/workflows/engine-dependency-audit.yml | Added | manifest/dependency/adapter CI and optional smoke matrix |
| .github/workflows/mindloom-tests.yml | Modified | migration validation and workflow changes |
| api/index.py | Modified | voice account authentication and owner-filtered job retrieval |
| app/page.tsx | Modified | guest voice disabled; text/board fallback notice |
| app/tests/e2e/lesson-playback.spec.ts | Modified | authenticated voice request and guest text-only E2E coverage |
| playwright.config.ts | Modified | E2E Supabase placeholder configuration |
| scripts/audit_engine_dependencies.py | Added | static capability/dependency/test-binding inventory |
| src/engines/capability_catalog.py | Modified | adapter_binding added to subject declarations |
| src/engines/demand_driven_subject_engine.py | Modified | heuristic loader target resolver |
| src/engines/library_readiness.py | Modified | current-process and declared-worker caveats |
| src/engines/mathematics_engine.py | Modified | lazy SymPy import |
| supabase/migrations/20261223160045_mindloom_voice_job_ownership.sql | Added | voice job owner FK and index |
| tests/test_chemistry_optional_adapters.py | Added | optional adapter smoke/reference tests |
| tests/test_engine_dependency_audit.py | Added | static inventory contract tests |
| tests/test_lesson_voice_failure_isolation.py | Modified | auth-aware voice test |
| tests/test_library_readiness.py | Modified | readiness semantics assertions |
| tests/test_subject_engine_batch.py | Modified | 25-subject retrieval routing smoke test |
| tests/test_voice_job_api.py | Modified | authentication/ownership/expiry tests |

This table is the complete changed-file list from the inspected compare response. It does not imply every change is fully audited at every transitive call site.

---

## 2. Positive source changes and evidence

### 2.1 SymPy lazy loading

Current source:
- mathematics_engine.py no longer imports SymbolicMathExecutor at module import.
- _solve imports SymbolicMathExecutor inside the handler after verifying equation is text.

Effect:
- importing MathematicsEngine/its capability manifest no longer requires SymPy.
- actual linear_equation execution still requires SymPy.
- This is a real improvement to demand-driven import behavior.

Remaining:
- graph_spec.py still imports NumPy/SymPy at module import; its separate graph validation/call path remains a different dependency concern.
- lazy import does not prove the package is installed or the solver is correct.

### 2.2 Capability metadata and dependency inventory

New capability manifest field:
- adapter_binding.

New capability catalogue exposes:
- adapter_binding;
- input field names but field_types="not_declared";
- output schema not declared;
- in_process execution target;
- resource_profile="unmeasured";
- timeout_policy="not_enforced";
- verification status not assessed by catalogue.

This is appropriately conservative. It exposes declaration gaps rather than claiming typed schemas or resource readiness.

### 2.3 Static dependency audit script

New script:
- enumerates all 25 subject engines;
- reads capability manifests;
- maps known adapter dependencies using an explicit package-binding table;
- statically extracts test source references and execution-test patterns;
- records optional requirement specifiers;
- distinguishes declaration/test-source evidence from CI pass status;
- validates that each capability has a resolved binding and known package group.

This improves inventory and CI visibility. It does not dynamically prove:
- that every inferred adapter binding is the callable ultimately returned by the loader;
- that test fixtures cover the capability's real semantic domain;
- that a test actually ran and passed;
- that package imports succeed on the deployed image;
- that a package's native runtime/model/mechanism is ready;
- that the capability is independently correct.

### 2.4 Chemistry optional adapter tests

New test module covers:
- reaction_balance with ChemPy, SymPy fallback or explicit unavailable state;
- molecule_analysis with RDKit or explicit unavailable state;
- chemical_equilibrium with Cantera or explicit unavailable state.

Useful reference assertions include:
- H2 + O2 → H2O coefficient mapping when ChemPy is installed;
- ethanol formula C2H6O and graph atom count 3 when RDKit is installed;
- Cantera output has positive temperature and returned mole fractions sum approximately to 1 for the selected fixture.

These are valuable smoke/reference checks. They are not full independent oracle coverage and do not resolve all semantic gaps in the chemistry appendix.

### 2.5 Voice-job owner binding

Current API:
- synchronous voice requires authenticated user;
- asynchronous job creation authenticates user before rate limiting;
- job insert sets user_id from verified auth result, not client-supplied payload;
- worker update rejects attempts to change user_id;
- polling requires auth and filters by both job ID and user_id;
- expired/legacy ownerless jobs are returned as 404;
- rate limiting is applied before job creation;
- API tests cover unauthenticated denial, owner access, cross-user 404, expiry, worker owner immutability and insert failure.

Migration:
- nullable user_id UUID references auth.users(id) ON DELETE CASCADE;
- index on (user_id, expires_at);
- existing ownerless rows remain NULL and are not accessible through the owner-filtered API.

This closes the earlier obvious bearer-job-ID ownership gap for newly created jobs, subject to actual migration application and deployed API version.

### 2.6 Guest lesson behavior

Current frontend explicitly:
- allows guest text/board lesson;
- disables voice when no session access token exists;
- shows a Bengali sign-in notice;
- preserves board writing/step navigation.

The E2E test asserts the guest lesson is text-only and does not call the voice endpoint.

This is a deliberate product policy visible in source. Owner must accept that guest lessons do not include synthesized teacher audio.

---

## 3. Residual audit findings

### 3.1 Adapter-binding resolution is heuristic

Source: demand_driven_subject_engine.py.

The new resolver:
- inspects loader.__code__.co_names;
- searches callable attributes on the engine;
- searches loader globals;
- inspects defaults and closure cells;
- returns the first callable it can identify.

This is not a semantic proof of the callable returned by the loader. For a loader such as a factory wrapper, decorator, functools.partial, callable object or multi-stage factory, the first callable name can be the factory/helper rather than the final handler. It may also vary with Python implementation/refactoring.

Recommendation:
- add an explicit immutable adapter_id/handler_binding to CapabilitySpec or use a small typed loader descriptor;
- require registration to supply the exact adapter binding;
- validate binding uniqueness and package-map consistency;
- keep runtime handler resolution separate from descriptive metadata;
- test wrappers, closures, partials, callable objects and factory functions.

Do not use bytecode introspection as the canonical adapter contract.

### 3.2 Static test binding must remain labelled static

The inventory script's AST approach is useful for locating:
- string references to capability IDs;
- literal execute/route calls;
- data-driven registration rows;
- shared capability matrix patterns.

But it cannot prove:
- the input is valid or representative;
- the result is asserted correctly;
- the test path is reachable;
- the test passed in CI;
- the test runs on the target Python/runtime;
- the oracle is independent.

The script currently includes explicit evidence caveats. Preserve those labels in any dashboard; do not promote execution_test_source_found to test_passed or independently_verified.

### 3.3 Python-version parity

Current target:
- Render runtime: Python 3.12.0.
- .python-version: 3.12.
- main unit/migration workflow: Python 3.12.
- engine-dependency-audit contract job: Python 3.13.
- optional adapter smoke matrix: Python 3.13.

Therefore Chemistry optional adapters are smoke-tested on Python 3.13, not the configured Render Python 3.12 target.

Recommendation:
- run Chemistry optional adapter import/smoke on Python 3.12 first;
- use the same OS family/architecture as the deployed target;
- record exact wheels, dependency versions and image digest;
- keep 3.13 as a forward-compatibility matrix, not a substitute for 3.12 readiness.

### 3.4 Chemistry fallback path is not forced in the optional CI job

requirements-optional/chemistry.txt installs ChemPy, Cantera and RDKit, but not SymPy. The chemistry smoke job therefore exercises the preferred ChemPy path for reaction_balance. It does not force ChemPy absent while SymPy is present.

Recommendation:
- add a separate isolated fallback job with ChemPy deliberately unavailable and SymPy installed;
- assert the fallback's exact coefficients and output schema;
- run both solver paths against the same independent atom-conservation corpus;
- verify output parity and stable schema;
- include an underdetermined system fixture.

Do not treat the conditional fallback branch in the test source as proof the configured CI actually executes it.

### 3.5 Chemistry tests remain smoke/reference evidence

Current assertions do not yet cover:
- RDKit implicit-vs-explicit hydrogen semantics;
- atom/bond/fragment complexity limits;
- stereochemistry and salts;
- ChemPy formula-bound bypass;
- solver-dependent output-shape normalization;
- underdetermined symbolic solutions;
- Cantera mechanism checksums/version and convergence status;
- composition string/species caps;
- hard process timeout/kill;
- independent equilibrium reference states.

The Chemistry appendix remains valid; update it with the new CI evidence but do not close its blockers.

### 3.6 Voice polling consumes generation quota

The helper _authenticated_voice_user performs authentication and consumes voice_limits(True) using user_bucket("voice", user_id).

It is called by:
- POST /api/lesson/voice;
- POST /api/lesson/voice/jobs;
- GET /api/lesson/voice/jobs/{job_id}.

Therefore each poll consumes the same per-minute and per-day voice quota as synthesis. A client polling frequently may exhaust the user's audio-generation budget without creating any additional audio.

Recommendation:
- separate voice_generate and voice_poll rate-limit buckets;
- apply a low-cost polling throttle to GET;
- do not charge polls against daily synthesis generation allowance;
- add a test proving many polls do not consume the generation quota.

### 3.7 Voice remains an in-process, non-durable job

The main-branch changes do not replace FastAPI BackgroundTasks with a durable worker queue. They do not add:
- job lease/claim;
- worker heartbeat;
- crash recovery;
- attempt count;
- durable retry;
- hard process cancellation;
- output streaming/object storage;
- pre-generation output byte/duration budget.

The voice ownership migration protects who may retrieve a job; it does not make the job execution durable or resource-isolated.

### 3.8 Migration test boundary

The migration validation job creates a synthetic PostgreSQL 17 schema:
- creates auth.users;
- creates a minimal voice_generation_jobs table;
- applies the one migration;
- verifies legacy NULL owner, owner index, FK and cascade.

This is a good migration-unit test. It does not:
- run the complete Supabase migration history;
- verify actual production table columns/defaults/constraints;
- verify RLS policies or authenticated PostgREST behavior;
- verify service-role privileges in the deployed project;
- prove that the migration has been applied to production.

Keep the evidence label as migration-unit-test, not live Supabase verified.

### 3.9 Guest voice is a product decision

The new API and frontend make voice account-only. Guest lessons remain available as text/board.

Possible rationale: protect TTS cost and abuse. Possible cost: guest learners lose the teacher-like voice experience.

Owner must explicitly decide whether:
- guest voice remains disabled;
- a smaller guest voice allowance is provided;
- guest voice uses a separate lower-cost provider/quota;
- sign-in is required for all audio.

Do not silently restore guest voice or silently treat account-only voice as accepted product policy.

---

## 4. Reconciliation with previous architecture audits

| Earlier finding | Current main change | Updated status |
|---|---|---|
| Mathematics manifest eagerly imports SymPy | moved import inside _solve | PARTIALLY RESOLVED |
| Adapter mapping absent from manifest | adapter_binding field added | PARTIALLY RESOLVED; resolver heuristic |
| Dependency inventory incomplete | audit script + CI added | IMPROVED; static/declared evidence only |
| Library readiness may imply worker presence | explicit current-process/declared-only labels | RESOLVED AS A CLAIM-CLARITY ISSUE |
| Chemistry optional dependencies untested | optional smoke tests/workflow added | PARTIALLY RESOLVED; Python mismatch/fallback gap |
| Voice job UUID acts as bearer capability | authenticated owner filter + FK/index | PARTIALLY RESOLVED; deployment/migration application still unverified |
| Guest voice not explicit | frontend/API now text-only for guest | PRODUCT DECISION REQUIRED |
| Voice job is non-durable | no queue/worker architecture change | OPEN |
| Voice poll shares generation quota | same helper/bucket | OPEN |
| Chemistry independent oracle/resource limits | smoke tests only | OPEN |
| Full 25-engine capability correctness | two retrieval routes tested per subject with RAG mocked | OPEN |

---

## 5. Updated readiness ledger

| Area | Current evidence | Status |
|---|---|---|
| 25 subject manifests | static audit script and CI configured | DECLARATION_AUDITED; CI result not checked |
| Adapter binding | inferred from loader code | HEURISTIC_METADATA |
| Dependency requirement mapping | explicit static map and requirement parsing | DECLARED; not target-ready |
| SymPy lazy loading | source change | IMPROVED; runtime tests not run in this audit |
| Chemistry optional imports | Python 3.13 smoke workflow configured | NOT_RENDER_PARITY |
| Chemistry independent correctness | selected fixed fixtures | PARTIAL_REFERENCE_ONLY |
| Voice owner isolation | code, tests and migration unit test | SOURCE_AND_TEST_COVERED; live migration unknown |
| Voice queue durability | FastAPI BackgroundTasks | NOT_DURABLE |
| Voice cancellation | thread/process boundary not fixed | UNVERIFIED |
| Voice poll quota separation | shared generation bucket | NOT_IMPLEMENTED |
| Guest voice | explicitly disabled | OWNER_DECISION_REQUIRED |
| Runtime resource budgets | no measured CPU/RSS/p95/p99 | UNKNOWN |
| Production admission | no capability-specific approval | NOT_APPROVED |

---

## 6. Next source-level work

1. Refresh the exact current main source files and blob digests for all earlier architecture claims, starting with API/GlobalCore/registry/engines/voice/knowledge/render/migrations.
2. Replace adapter-binding bytecode heuristics with explicit declarative adapter metadata proposal.
3. Design Python 3.12 Chemistry smoke and isolated ChemPy-absent/SymPy-present fallback job.
4. Separate voice generation and polling rate-limit policies.
5. Review account-only guest voice decision with product requirements.
6. Keep BackgroundTasks durability, hard cancellation, audio byte budgets and object storage as separate runtime architecture gaps.
7. Verify the voice migration on a staging Supabase project using actual authenticated user tokens and owner isolation.
8. Only after CI run results are available, update test status from configured to passed.

No benchmark or test was executed during this audit. No code or database changes were made.

---

## 7. Batch 99 exit gate

This batch:
- compares historical main source baseline with current main;
- enumerates all 18 changed paths;
- incorporates the lazy SymPy change;
- reviews adapter metadata and static dependency/test audit;
- reviews Chemistry smoke CI and test quality;
- reviews voice owner binding, migration and E2E behavior;
- identifies Python-version mismatch, unforced fallback, poll quota coupling and remaining non-durable queue;
- records explicit guest voice owner decision.

It does not:
- prove GitHub Actions passed;
- verify live Render or Supabase deployment;
- run application tests;
- implement the fixes;
- approve guest voice policy;
- merge or deploy.

**Final status:** IN_RESEARCH / DRAFT. Current main has materially improved dependency and voice ownership visibility, but adapter binding, Chemistry target parity/correctness, voice polling quota, durable worker execution and production resource evidence remain open.


### 8. Exact workflow-run evidence

For head SHA 56bb17cee4f6416a10aa33e1bd8664a921ac86aa, the GitHub commit workflow-run lookup returned:
- MindLoom core tests — event push — status completed — conclusion success.
- No run in the returned push result for Engine dependency contract audit.
- No pull_request run was returned for that SHA.

This is metadata evidence only. It does not replace job logs, and it does not establish the optional Chemistry matrix passed. The workflow file exists and is configured, but its execution at this exact main head remains UNVERIFIED from the available run result.

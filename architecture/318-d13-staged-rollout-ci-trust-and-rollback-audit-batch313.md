# D-13 Rollout Sequence Audit: Report-Only, Shadow Schema, Shadow Routing, Canary and Rollback Gates — Batch 313

**Document ID:** MINDLOOM-ARCH-318  
**Research batch:** 313  
**Status:** IN_RESEARCH / DRAFT — CI/deployment trust audit; no workflow or rollout changes  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 238, 266, 284–317

---

## 1. Executive result

The recorded rollout sequence (report-only → shadow schema → shadow routing → canary → parity → retire duplicate lists) remains the safest direction, but it must be separated from merge/deployment authority.

Current repository evidence:
- two GitHub Actions workflows exist: mindloom-tests.yml and engine-dependency-audit.yml;
- neither workflow deploys the application;
- both use read-only repository permissions; the test workflow also has actions:read;
- engine-dependency-audit runs on PRs and main pushes, but its main audit job uses Python 3.13 while the application Render runtime is Python 3.12;
- mindloom-tests runs Python 3.12 and validates the FastAPI entrypoint, unit tests, disposable PostgreSQL migration and browser build;
- live Groq topic benchmarking is a manual workflow_dispatch job and reads GROQ_API_KEY; it has no explicit protected-environment or main-ref guard in the inspected YAML;
- no repository rulesets were returned by the GitHub rulesets endpoint; branch protection could not be inspected because the integration received 403;
- Render manifest declares a free web service, but actual auto-deploy/branch settings are external account settings and were not verified.

**D-13 conclusion:** staged rollout remains recommended. The current workflows are not a PR0 report-only pipeline, and a passing report must not automatically authorize merge, learner-facing routing, Render/Vercel deployment or removal of duplicate lists. D-13 remains PENDING.

## 2. Source snapshot and workflow evidence

Main branch verified at:
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

Inspected:
- .github/workflows/mindloom-tests.yml — blob SHA 3e0199e343747893346564d20b847d38127bf20b;
- .github/workflows/engine-dependency-audit.yml — blob SHA 66bc04ce510439552b019767b6e59fade8de734b;
- render.yaml — blob SHA 02f46afd35cf1c6254127a2d6b5ea41846ce4f02;
- GitHub repository rulesets endpoint returned an empty list;
- branch-protection endpoint returned 403 Resource not accessible by integration.

The 403 does not prove branch protection is absent. It means branch protection status is unverified. Render auto-deploy settings and Vercel project integration are also external and not verified.

## 3. Existing CI workflow map

### 3.1 mindloom-tests.yml

Triggers:
- pull_request targeting main;
- push to main, work/** and vercel-native-migration;
- workflow_dispatch with optional resume_run_id.

Permissions:
- contents: read;
- actions: read.

Jobs:
- unit-tests: Python 3.12, installs runtime/science dependencies, imports API app and checks routes, runs unittest discovery;
- migration-validation: disposable PostgreSQL 17 validates voice ownership migration;
- topic-benchmark: manual workflow_dispatch only, requires GROQ_API_KEY and runs live model-aware benchmark across 25 subject contexts;
- web-build: Node 22, voice/browser tests, Playwright Chromium, Next.js build.

No deployment job exists in this workflow.

### 3.2 engine-dependency-audit.yml

Triggers:
- main push with engine/dependency/test paths;
- pull_request with engine/dependency/test paths;
- workflow_dispatch.

Permissions:
- contents: read.

Jobs:
- contract-audit: Python 3.13, installs requirements.txt, runs scripts/audit_engine_dependencies.py and its regression tests, uploads inventory artifact for 30 days;
- optional-adapter-smoke: Python 3.13, installs optional dependency groups and imports scientific/NLP packages before mapped tests.

No deployment job exists in this workflow.

### 3.3 Runtime/toolchain mismatch

The Render service and mindloom-tests workflow use Python 3.12, but engine-dependency-audit uses Python 3.13.

The PR0 parser should not silently inherit the Python 3.13 environment. Its parser/runtime grammar must match the pinned source/toolchain and be explicit. If the project intentionally tests both Python versions, the report must identify each runtime separately.

### 3.4 Existing audit script boundary

The existing scripts/audit_engine_dependencies.py is runtime-backed and imports application modules. It is not a safe substitute for the static no-import PR0 parser. PR0 should be a separate job with a distinct command, source scope and artifact contract.

## 4. CI trust boundary

Current workflow permissions are read-only, which is a good baseline. The manual topic-benchmark job uses GROQ_API_KEY and can be manually dispatched; the YAML does not explicitly restrict the job to refs/heads/main or a protected GitHub Environment.

Before using secrets in a manual or PR-adjacent workflow:
- restrict secret-bearing jobs to a protected branch/ref;
- use a protected Environment with required reviewers where appropriate;
- do not expose secrets to untrusted PR code;
- keep OIDC permissions absent from untrusted PR jobs;
- keep contents/actions permissions minimal;
- never grant id-token: write to a report-only PR job;
- do not let PR artifacts become trusted provenance or release attestations.

A workflow_dispatch trigger is manual, not automatically trusted. The selected ref and code being executed still matter.

The PR0 report-only job should require no application secrets, provider keys, database credentials or OIDC token.

## 5. Recommended staged rollout

### Stage 0 — Source and policy freeze
- Pin source commit/tree and file manifest.
- Resolve owner decisions needed for the stage.
- Freeze parser/schema/policy versions.
- Verify CI trigger and permissions.
- No runtime behavior changes.

Exit gate:
- all required source hashes verified;
- owner-approved scope and decision record;
- no unknown or guessed workflow path;
- no implementation or deployment implied.

### Stage 1 — PR0 report-only
- Run static parser without importing application modules.
- Produce COMPLETE/PARTIAL/FAILED report with candidate ledger and proof graph.
- Upload immutable report and receipt artifacts.
- Do not fail unrelated application CI solely because a new report finding is informational; define the initial reporting policy explicitly.
- Do not change router, planner, validator, API, persistence or deployment.

Exit gate:
- zero silent candidate omissions;
- deterministic report bytes/digests;
- FP/FN gold review complete;
- parser isolation and adversarial suite pass;
- no secret/OIDC access;
- artifact read-back verification passes.

### Stage 2 — Shadow schema
- Generate input/output schemas from approved contracts.
- Validate request/output copies without replacing live validators.
- Compare accepted/rejected inputs and outputs against current behavior.
- Record mismatches and compatibility impact.
- Never execute a capability solely because shadow schema passes.

Exit gate:
- all 58 subject-specific contracts plus inherited/shared capabilities have explicit scope;
- no unresolved required schema;
- strictness/extra/null/units/numeric policy approved;
- mismatches adjudicated by owner/domain reviewers.

### Stage 3 — Shadow routing
- Compute canonical route/disposition decisions in parallel with current routing.
- Do not dispatch the shadow-selected capability.
- Record subject, capability, schema version, disposition and mismatch reason.
- Compare against current router/planner/orchestrator/validator path.
- Keep BLOCKED and INTERNAL_ONLY candidates non-executable.

Exit gate:
- zero BLOCKED shadow selections that would have executed;
- zero cross-subject ownership mismatches;
- all LS/SIO distinctions enforced in the shadow report;
- policy parity and stale-plan tests pass;
- owner reviews mismatch metrics.

### Stage 4 — Canary
Canary is a separate runtime authorization, not a natural consequence of shadow success.

Prerequisites:
- D-01–D-14 decisions resolved as needed;
- measured resource budgets and dependency readiness;
- rollback/kill switch proven;
- API/guest/auth compatibility tests;
- approved cohort, exposure limit and duration;
- privacy/data-retention review;
- explicit owner approval for the exact commit and canary scope.

Start with internal/synthetic requests where possible. Do not use real learner traffic until separately approved.

### Stage 5 — Parity and controlled expansion
- compare live canonical contract, shadow decision and actual execution;
- monitor correctness failures, blocked routes, validator mismatches, timeouts, resource use and latency;
- expand only after the approved evidence threshold is met;
- keep previous path available until rollback window closes.

### Stage 6 — Retire duplicate lists
Only after sustained parity:
- generate router and validator projections from the canonical contract source;
- remove duplicate handwritten lists in a separate PR;
- retain compatibility aliases and migration evidence;
- preserve a rollback commit and kill switch;
- do not delete historical audit evidence.

## 6. Exit metrics and rollback triggers

Do not invent numerical performance thresholds before baseline measurement. The following correctness/security conditions should be zero-tolerance:
- any BLOCKED or INTERNAL_ONLY capability executed through learner routing;
- any cross-subject capability ownership violation;
- any unclassified required candidate or silent parser omission;
- any stale schema/policy/manifest accepted;
- any invalid or non-finite output released;
- any secret/OIDC permission exposed to untrusted PR code;
- any partial/failed report published as COMPLETE.

Performance thresholds (latency, CPU, RSS, queue wait, timeout rate, error rate) must be derived from measured baseline and owner-approved SLOs.

Immediate rollback triggers:
- route or validator policy mismatch that permits a blocked capability;
- wrong subject/capability identity;
- schema rejection of valid production traffic beyond approved tolerance;
- output correctness regression;
- timeout, resource exhaustion or worker crash above approved threshold;
- cancellation/kill switch fails;
- guest/authenticated lesson behavior changes unexpectedly;
- report/artifact provenance or digest verification fails;
- audit artifacts are missing or untrustworthy.

Rollback actions:
1. disable the new path with a server-side kill switch;
2. restore the last known route/validator behavior;
3. stop expansion and cancel queued new-path work safely;
4. preserve logs/reports and exact commit IDs;
5. do not perform database rollback unless a separately approved migration requires it;
6. do not deploy a new change automatically as a rollback.

## 7. CI status checks and branch protection

Before any PR0 check becomes required:
- verify branch protection/ruleset configuration with an authorized GitHub account;
- make the report job deterministic and secret-free;
- distinguish parser failure from source-scope drift and from policy findings;
- publish a stable job name;
- ensure partial reports cannot pass as complete;
- ensure workflow changes themselves are covered by path triggers;
- avoid a required check that can be skipped by path filters when its evidence is required;
- test fork PR behavior and manual dispatch branch selection.

The rulesets API returned an empty list, but branch-protection status could not be read. Therefore required-check enforcement is not confirmed.

## 8. Deployment boundary

The repository contains no deployment workflow in the two inspected workflow files. Render.yaml declares the free web service, but automatic deploy branch and deploy-hook behavior are controlled in the external Render account. Vercel deployment behavior is also not established by these workflow files.

Therefore:
- a passing CI workflow does not prove production deployed;
- a documentation branch update does not deploy;
- a merged PR may trigger external auto-deploy depending on account settings;
- merge and deployment require separate explicit approval (D-14).

## 9. Findings

- ROL001 — current workflows are tests/dependency audits, not PR0 report-only pipeline.
- ROL002 — existing audit script is runtime-backed and unsuitable for static no-import PR0.
- ROL003 — engine-dependency-audit uses Python 3.13 while app runtime and main tests use Python 3.12.
- ROL004 — no deployment job exists in the two inspected workflow files.
- ROL005 — live Groq benchmark uses a secret in workflow_dispatch without an explicit main-ref/protected-environment guard in the YAML.
- ROL006 — current workflows use read-only permissions; no OIDC permission is declared.
- ROL007 — rulesets endpoint returned an empty list; branch protection could not be verified due 403.
- ROL008 — Render/Vercel auto-deploy settings are external and unverified.
- ROL009 — report-only, shadow schema and shadow routing must not change live execution.
- ROL010 — canary, parity expansion, list retirement, merge and deployment require distinct gates/approvals.

## 10. Current status

- D-13: PENDING — rollout sequence is recommended, but CI trust, branch protection and external deploy settings require verification.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 CI workflow: NOT IMPLEMENTED.
- Canary/merge/deployment: NOT AUTHORIZED.
- No workflow, branch protection, environment, secret, OIDC, deployment, route, source or test changes.

## 11. References

- GitHub Actions workflow_dispatch: https://docs.github.com/actions/using-workflows/events-that-trigger-workflows#workflow_dispatch
- GitHub Actions permissions: https://docs.github.com/actions/security-guides/automatic-token-authentication
- GitHub Actions environments: https://docs.github.com/actions/deployment/targeting-different-environments/using-environments-for-deployment

## 12. Next batch

**Batch 314 — D-14 Approval Boundary Audit: Architecture Freeze, Implementation, Merge and Deployment as Separate Authorizations.**

- Reconcile owner decision record, branch workflow and external deployment uncertainty.
- Define exact approval artifacts and commit/PR/target binding for each action.
- Ensure "allow" for research never implies merge/deploy authority.
- Documentation-only; no branch settings, merge, release or deployment changes.

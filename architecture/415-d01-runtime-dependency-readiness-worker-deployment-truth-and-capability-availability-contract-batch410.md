# D-01 Runtime Dependency Readiness States, Worker Deployment Truth and Capability Availability Contract — Batch 410

**Document ID:** MINDLOOM-ARCH-415  
**Research batch:** 410  
**Status:** IN_RESEARCH / DRAFT — capability availability and health contract; no runtime or deployment changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 405, 408, 409 and 413  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

A package being listed, discoverable or importable does not mean a capability is integrated, deployable or safe to execute. Likewise, an API health endpoint returning `status=ok` does not mean all optional capabilities are operational.

This batch defines a layered capability availability contract:
- dependency declaration;
- package presence;
- import compatibility;
- model/native asset presence;
- adapter integration;
- typed contract readiness;
- worker deployment and health;
- resource admission;
- verification/display eligibility;
- owner-approved activation.

The current source shows:
- `library_readiness` uses `find_spec` only and reports `inventory_only` / `declared_only_unverified`;
- `GlobalCore.health()` returns `status=ready` and lists registered subject engines/shared tools, but does not test each handler dependency or worker;
- `/api/health` returns `status=ok`, configuration booleans, GlobalCore health and optional package discoverability;
- `/api/health/libraries` exposes the same discoverability inventory;
- inspected `render.yaml` declares one web service, `mindloom-api`; no separate worker service is declared there.

Thus current health signals must not be interpreted as per-capability production readiness.

## 2. Readiness dimensions

Do not compress these independent dimensions into one `ready` boolean.

| Dimension | States |
|---|---|
| source_declaration | UNKNOWN, DECLARED, SOURCE_RESOLVED, SOURCE_INVALID |
| dependency_declaration | UNKNOWN, NOT_REQUIRED, DECLARED, UNDECLARED_IMPORT |
| package_presence | UNKNOWN, PRESENT, MISSING |
| package_import | NOT_CHECKED, IMPORTABLE, IMPORT_FAILED, ABI_INCOMPATIBLE |
| native_asset | NOT_REQUIRED, PRESENT_VERIFIED, MISSING, VERSION_MISMATCH |
| model_data_asset | NOT_REQUIRED, PRESENT_VERIFIED, MISSING, STALE, LICENCE_REVIEW |
| adapter_integration | NOT_WIRED, WIRED_UNVERIFIED, INTEGRATION_TESTED, INTEGRATION_FAILED |
| contract_status | INCOMPLETE, COMPLETE_UNREVIEWED, APPROVED, REVOKED |
| worker_status | NOT_REQUIRED, NOT_DEPLOYED, REGISTERED, HEALTHY, DEGRADED, UNHEALTHY, STALE |
| resource_status | UNMEASURED, MEASURED_UNAPPROVED, APPROVED, OVER_BUDGET |
| verification_status | NOT_RUN, PARTIAL, PASS, FAIL, INDETERMINATE, EXPIRED, REVOKED |
| display_status | WITHHOLD, RETRIEVAL_ONLY, WARNING_ONLY, HUMAN_REVIEW, VERIFIED |
| owner_approval | PENDING, APPROVED, EXPIRED, REVOKED |

A capability can have package_presence=PRESENT and adapter_integration=NOT_WIRED. It remains unavailable.

## 3. Derived capability availability

The API should expose one safe derived status plus detailed internal dimensions.

| Availability state | Definition | Execution behavior |
|---|---|---|
| UNKNOWN | required evidence/status is missing | fail closed |
| DECLARED_ONLY | source declaration exists; runtime wiring is not established | no execution |
| DEPENDENCY_UNAVAILABLE | required package/asset missing or import incompatible | no execution |
| ADAPTER_NOT_WIRED | package exists but handler/adapter does not use it | no execution through that adapter |
| WORKER_UNAVAILABLE | required worker is not deployed, unhealthy or stale | no remote execution |
| CONTRACT_INCOMPLETE | typed input/output or semantic policy incomplete | no execution |
| POLICY_BLOCKED | route, risk, evidence or owner policy blocks execution | no execution |
| RESOURCE_BLOCKED | admission budget missing/exceeded | no execution |
| VERIFICATION_BLOCKED | required verification absent, failed or indeterminate | execute only if a separate approved non-display test policy permits; otherwise withhold |
| READY_FOR_ISOLATED_TEST | all test-environment gates pass; no learner traffic | isolated test only |
| READY_FOR_CANARY | all gates and exact owner approval pass for named cohort/time | only named canary scope |
| ACTIVE | exact registry/runtime version is approved and operational | normal traffic within policy |
| DEGRADED | capability has a safe reduced mode explicitly defined | only the named reduced behavior; no false result |
| REVOKED | approval/evidence/dependency has been revoked | stop admission and withhold cached results |

The derived status is computed from the dimensions and evidence ledger. It is not manually edited.

## 4. Dependency readiness state machine

Package state is not a monotonic ladder to capability activation. Each step requires distinct proof:

1. **DECLARED:** package is in a reviewed requirements/lock manifest.
2. **RESOLVED:** exact version, hash and target environment are pinned.
3. **PRESENT:** package is in the target environment.
4. **IMPORTABLE:** import succeeds in the target runtime/ABI.
5. **ASSETS_READY:** native libraries, model weights, mechanism files, vocabulary, fonts or datasets are present and version-matched.
6. **ADAPTER_WIRED:** a specific capability calls the dependency through a reviewed adapter.
7. **CONTRACT_TESTED:** input/output/error/semantic contract tests pass.
8. **RESOURCE_TESTED:** time, memory, output and cancellation profiles pass.
9. **VERIFICATION_READY:** required oracle/evidence receipts are current.
10. **WORKER_READY:** if a worker is required, it is deployed and reports the expected build/lock/asset digest.
11. **RELEASE_APPROVED:** all G0–G9 and owner approval pass.

A state may regress after a package update, worker restart, asset withdrawal, ABI mismatch or evidence expiry. Recompute from evidence; never assume it only moves forward.

## 5. Worker deployment truth

### 5.1 Current inspected deployment evidence
- `render.yaml` declares one Python web service named `mindloom-api`.
- No Render background worker or separate Python worker service appears in that file.
- `library_readiness` assigns logical locations such as python_worker, audio_worker, retrieval_worker, isolated_model_worker and others, but explicitly labels them `declared_only_unverified`.
- The code does not provide evidence that those worker processes are deployed, registered, healthy or consuming jobs.

Therefore the current worker topology is **NOT ESTABLISHED** from the inspected deployment configuration. A declared location is an architecture intent, not a deployed service.

### 5.2 Worker registration receipt

A real worker must report an authenticated, version-bound registration:

| Field | Meaning |
|---|---|
| worker_id | stable service/instance identity |
| worker_role | approved worker class |
| environment | dev/test/staging/production |
| service_version/build_digest | exact runtime artifact |
| lock_digest | exact Python environment |
| native_manifest_digest | OS/native libraries |
| model_asset_digest | exact model/data artifacts |
| supported_contract_ids | explicit capability allowlist |
| supported_contract_versions | supported versions per ID |
| registry_snapshot_digest | pinned registry |
| health_state | STARTING/READY/DEGRADED/UNHEALTHY/DRAINING |
| heartbeat_at | last authenticated heartbeat |
| concurrency_budget | approved worker admission |
| resource_budget_ref | measured profile |
| readiness_evidence_ref | gate evidence |
| registration_signature | authenticated worker identity |

Worker self-report is not enough: the control plane must compare reported digests against approved deployment artifacts and registry policy.

## 6. Health probe contract

Liveness, startup and readiness answer different questions. Kubernetes documentation is used here only for the general probe semantics; MindLoom's current Render service is not Kubernetes.

### 6.1 Service-level probes

| Probe | Question | Should check |
|---|---|---|
| Liveness | Is the API process alive and able to make progress? | event loop/request handler responsiveness; low-cost local checks |
| Startup | Has required base initialization completed? | base configuration/schema and required local initialization |
| Readiness | Can this API instance accept its intended class of traffic now? | required base dependencies, registry snapshot validity, queue/admission state and critical downstream connectivity if mandatory |

Liveness must not fail just because an optional chemistry or visualization package is missing; restarting the API will not install the package and may create a restart loop. Readiness should reflect dependencies required for the API's core traffic, not every optional capability.

Kubernetes distinguishes startup, liveness and readiness: liveness is for restart-worthy process failure, readiness controls traffic acceptance, and a failing readiness check should not automatically be treated as a reason to restart. [Kubernetes probe guidance](https://kubernetes.io/docs/concepts/workloads/pods/probes/).

### 6.2 Capability-level probe

A separate internal capability health view should report:
- contract identity/version;
- dependency package state;
- import state;
- asset state;
- adapter integration state;
- worker state and digest;
- resource profile status;
- verification/display status;
- availability reason code;
- last evidence update and expiry.

It must not execute expensive handlers on every health request. Use cached, bounded diagnostics and run active smoke tests only in controlled maintenance/test workflows.

### 6.3 Current endpoint interpretation

Current source behavior:
- `/api/health` reports status=ok, provider/Supabase configuration booleans, GlobalCore health and library discoverability;
- provider configured=true means an environment variable exists, not that the provider is reachable or quota-healthy;
- Supabase configured=true means expected environment variables exist, not that database/auth calls succeed;
- `GlobalCore.health()` reports registered subjects and declared shared capabilities, not per-capability contract/oracle/worker readiness;
- `/api/health/libraries` uses find_spec without importing heavy packages.

These endpoint meanings should be made explicit in documentation/monitoring. A generic status=ok must not be displayed as "all engines healthy".

## 7. API capability availability response

A route/planner should receive a typed availability result before execution:

- contract_id and version;
- availability_state;
- reason_code;
- missing_dependency/asset/worker reference (non-secret);
- required_input_model/output_model refs;
- registry snapshot digest;
- allowed execution stage;
- safe fallback policy;
- retryable boolean and retry_after only where justified;
- display decision;
- evidence/health receipt references.

Examples:
- package missing → CAPABILITY_DEPENDENCY_UNAVAILABLE;
- adapter not integrated → CAPABILITY_NOT_ROUTABLE;
- worker not deployed → CAPABILITY_UNAVAILABLE;
- policy blocked → CAPABILITY_BLOCKED;
- resource budget exceeded → CAPABILITY_RESOURCE_LIMIT;
- stale registry/worker digest → STALE_CONTRACT_SNAPSHOT.

Do not map all these to NO_MATCHING_CAPABILITY. Preserve the precise reason through ExecutionOrchestrator, AIEngine lesson context and API response.

## 8. Safe degradation rules

- If an optional capability is unavailable, unaffected capabilities may continue.
- If a required calculation/proof capability is unavailable, do not ask the general LLM to invent the final deterministic result.
- Conceptual teaching may continue only under the approved evidence mode and with a clear limitation label.
- If retrieval worker is unavailable, do not imply that sources were searched.
- If a language model asset is missing, use a separately approved deterministic fallback only if semantics are unchanged; otherwise report unavailability.
- If graph engine is blocked, do not replace it with a different unverified expression evaluator.
- If a worker heartbeat is stale, reject new jobs and cancel/drain according to its safe lifecycle.
- If API health is green but one capability is unavailable, report capability-level unavailability without marking the whole API dead.

## 9. Health and readiness data privacy

Public health responses must not disclose:
- secrets, tokens, full environment values;
- internal hostnames/private addresses;
- package paths or detailed vulnerable versions where disclosure increases attack surface;
- raw learner prompts, retrieved source text or user data;
- worker credentials or signed registration tokens.

Public responses may expose coarse availability and stable reason codes. Detailed dependency/worker diagnostics should be restricted to authenticated operational access.

## 10. Acceptance tests for future implementation

- [ ] A missing optional package does not mark the API process dead.
- [ ] `find_spec=True` cannot mark a capability operational.
- [ ] Import success cannot mark an adapter integrated.
- [ ] Adapter test success cannot mark a worker deployed.
- [ ] Worker heartbeat with wrong lock/build/asset digest is STALE or UNHEALTHY.
- [ ] GlobalCore health does not imply every handler is available.
- [ ] Provider/Supabase configuration booleans are not reported as connectivity tests.
- [ ] Required calculation blocked/unavailable cannot fall back to an LLM final result.
- [ ] Capability health probes do not execute expensive handlers.
- [ ] One optional capability failure does not disable unrelated capabilities.
- [ ] Revoked evidence or stale registry blocks new execution and cached display.
- [ ] Public health responses reveal no secrets or learner data.

## 11. Findings

| ID | Severity | Finding |
|---|---|---|
| AVAIL410-01 | BLOCKER | current package inventory is discoverability-only, not capability readiness |
| AVAIL410-02 | HIGH | current GlobalCore health says ready while only reporting registration/instance state |
| AVAIL410-03 | HIGH | inspected Render config declares no separate worker service; logical worker locations are unverified |
| AVAIL410-04 | HIGH | /api/health provider/Supabase flags mean configured, not connected/operational |
| AVAIL410-05 | HIGH | optional dependency failure must not be confused with API liveness failure |
| AVAIL410-06 | HIGH | availability reason must propagate as typed CAPABILITY_UNAVAILABLE/BLOCKED rather than generic no-match |
| AVAIL410-07 | MEDIUM | public and operational health detail need different disclosure scopes |

## 12. Status and next batch

D-01 remains PENDING. Runtime dependency states, worker deployment truth, service/capability health separation and safe unavailability propagation are specified. The inspected deployment file proves only the API web service; separate worker deployment remains unverified and must not be claimed.

No source, health endpoint, worker, dependency, test, API, database, migration, PR, merge, activation or deployment changed.

**Next Batch 411 — D-01 Worker Lifecycle, Job Admission, Heartbeat Expiry and Safe Shutdown Contract.**

- Define worker registration/heartbeat/lease lifecycle.
- Specify job admission, bounded queues, retries, idempotency, cancellation and draining.
- Bind each job to contract/registry/worker build and resource budgets.
- Define worker-loss recovery and no-duplicate execution behavior.
- Documentation-only; no worker or queue implementation.

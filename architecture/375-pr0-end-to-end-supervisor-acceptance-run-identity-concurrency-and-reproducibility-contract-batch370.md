# PR0 End-to-End Supervisor Acceptance Matrix, Run Identity, Concurrency and Reproducibility Contract — Batch 370

**Document ID:** MINDLOOM-ARCH-375  
**Research batch:** 370  
**Status:** IN_RESEARCH / DRAFT — integrated acceptance contract; no supervisor or runtime implementation  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 360–374

---

## 1. Executive result

Batches 360–369 define the individual controls. This batch connects them into one end-to-end acceptance contract for the future PR0 test probe.

The run is accepted only when every layer agrees on the same immutable identity:
- source commit/tree and source snapshot manifest;
- runtime image and dependency lock;
- host/runtime and OCI policy;
- environment, mount, network, seccomp and resource policy;
- test inventory and outcome set;
- telemetry event schema and integrity receipt;
- parent-generated final artifact.

A passing unittest exit code alone is not sufficient. A run is FAIL or INCOMPLETE if the source digest changes, the child sees credentials, a forbidden side effect succeeds, telemetry is lost, a descendant remains, a report is not parent-verified, or cleanup is uncertain.

The current status remains **NO_GO / NOT_RUN**. No source code, workflow, tests, dependency lock, supervisor, runtime or deployment has been changed.

## 2. End-to-end acceptance stages

| Stage | Input identity | Required checks | Output / gate |
|---|---|---|---|
| E00 Authorization | Owner instruction + run request | Explicit approval for this specific runtime probe | AUTHORIZED or NOT_RUN |
| E01 Source resolution | Repository + commit SHA | Commit/tree identity, complete recursive tree | SOURCE_PINNED |
| E02 Source materialization | Tree/blob manifest | Every path/mode/blob/size/hash verified; no forbidden file | SNAPSHOT_VERIFIED |
| E03 Snapshot sealing | Verified snapshot | Read-only mount; exact path/mode parity; no child write | SNAPSHOT_SEALED |
| E04 Image/dependencies | OCI image + lock | Immutable digest, exact Python, package hashes | IMAGE_VERIFIED |
| E05 Host preflight | Runtime host | Linux kernel, namespaces, cgroups, seccomp, no_new_privs, network, telemetry | HOST_GO |
| E06 Policy conformance | Disposable no-test child | NC01–NC12 pass; effective mount/network/process controls | CONFORMANCE_PASS |
| E07 Child bootstrap | Source/image/policy digests | Environment allowlist, audit hook, import path, telemetry already active | BOOTSTRAP_PASS |
| E08 Discovery-only | Test tree | 64 test modules + 3 support modules; no live benchmark/migration | DISCOVERY_RECEIPT |
| E09 Unit execution | Discovered test IDs | All required tests run; expected skips only; no external network | TEST_RECEIPT |
| E10 Event finalization | Python + OS + runtime telemetry | No gaps/overflow; hash chain valid; no forbidden success | EVENTS_VALID |
| E11 Child termination | Runtime/cgroup state | No remaining child process/task; exit/OOM/timeout known | CHILD_STOPPED |
| E12 Receipt verification | All prior receipts | Source/policy/image/test/event/cleanup identity reconciles | RECEIPT_VERIFIED |
| E13 Artifact publication | Verified report | Parent-only, redacted, hashed, immutable, unique artifact | ARTIFACT_PUBLISHED |
| E14 Cleanup | Container/temp/cgroup/snapshot | All resources removed or ephemeral host destroyed | CLEANED |
| E15 Final decision | All stages | No failed or unverified mandatory gate | COMPLETE or NO_GO |

No stage may be skipped. A stage that is not evaluated is not treated as passed.

## 3. Immutable run identity

### 3.1 Request identity

The deterministic request identity is built from:
- repository full name;
- commit SHA;
- tree SHA;
- source manifest digest;
- test suite selection and discovery configuration;
- runtime image digest;
- Python runtime/build;
- dependency lock digest;
- host profile version;
- OCI/security policy digests;
- telemetry schema/policy digest;
- report schema version.

The request key is SHA-256 over a canonical JSON representation of those fields. RFC 8785 JSON Canonicalization Scheme is a suitable canonicalization standard because it defines deterministic property ordering and serialization for hashable JSON. Use its exact rules; do not implement an informal "sort keys and dump" approximation. [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html)

### 3.2 Attempt identity

Separate per-attempt fields:
- run_id: unique for one execution attempt;
- execution_nonce: unique random value for one child launch;
- workflow_run_id and run_attempt;
- runner image release and host identity digest;
- started_at and finished_at;
- container ID, cgroup path and child process identity;
- artifact ID and upload receipt.

These fields must not be included in the deterministic request key.

### 3.3 Identity binding

Every receipt includes:
- request key;
- run ID;
- execution nonce digest;
- source commit/tree/manifest;
- runtime image/dependency lock;
- host and OCI policy;
- telemetry/report schema.

If any component differs, the receipts do not belong to the same run.

## 4. Concurrency and duplicate delivery

### 4.1 Parent-side lease is authoritative

The parent maintains an atomic lease for the request key:
- only one active attempt for a request key;
- lease owner is the run ID;
- lease expiry is not sufficient to relaunch if a child-start intent exists;
- stale lease recovery must query the runtime and cgroup first;
- ambiguous child start remains INCOMPLETE;
- lease release occurs only after child termination and cleanup.

The parent lease, not GitHub Actions concurrency syntax, is the actual duplicate-launch protection.

### 4.2 GitHub Actions concurrency is only an outer scheduler

GitHub Actions concurrency groups allow at most one running workflow/job in a group, with pending-run replacement behavior by default; enabling cancel-in-progress can cancel an active run. Group names are case-insensitive and ordering is not a strict FIFO guarantee. Therefore:
- use a stable coarse concurrency group for PR0 scheduling if needed;
- do not use cancel-in-progress for a test child unless the cancellation/whole-cgroup cleanup protocol is active;
- do not treat GitHub concurrency as the parent idempotency lock;
- record workflow run ID and run attempt;
- let the parent lease decide whether an identical request is already active.

GitHub documents the pending replacement and cancellation behavior; queue settings must be treated as scheduler semantics, not exactly-once execution. [GitHub Actions concurrency](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

### 4.3 Duplicate request behavior

| Condition | Required behavior |
|---|---|
| Same request key already active, no child started | Reject or queue; do not create second child |
| Same request key active, child running | Return existing run reference; no second launch |
| Same request key has completed verified run | Return existing receipt only if reuse policy explicitly permits |
| Same request key has failed/ambiguous run | Require new run ID and explicit retry decision |
| Same workflow event delivered twice | Deduplicate using event/run identity plus request key |
| Manual rerun increments run_attempt | New run ID; fresh temporary state; same request key if inputs unchanged |
| Policy/image/dependency digest changed | New request key |
| Commit changed | New request key |
| Same commit but different test selection | New request key |

Do not automatically retry an ambiguous or failed child run.

## 5. Test inventory and discovery contract

### 5.1 Expected source inventory

From the pinned baseline:
- 64 test_*.py modules;
- 3 support modules;
- 25 lazy GlobalCore factory targets in the execution closure;
- 55 direct subject-engine capability matrix cases in the existing direct matrix;
- 200 regression cases represented by dynamic test templates in the regression test module.

These are source/test design facts. The actual runtime-discovered test ID set and total count must be captured during E08; this document does not claim that the test suite has already run.

### 5.2 Discovery output

The parent records:
- test module paths and hashes;
- import order;
- support module imports;
- every discovered TestCase ID;
- generated test method IDs from dynamic registration;
- test suite nesting/ordering;
- duplicate test IDs;
- import errors and collection failures;
- skip decorators/reasons known before execution.

Python unittest sorts test method names according to string ordering. The runner must still record the actual flattened test ID sequence produced by the pinned Python 3.12.16 runtime and exact loader configuration. [Python 3.12 unittest](https://docs.python.org/3.12/library/unittest.html)

### 5.3 Required discovery checks

- all 64 expected test modules are present and importable;
- the three support modules are present but not miscounted as test modules;
- no unexpected test module is imported from outside the source snapshot;
- all generated regression test IDs are captured and compared with the declared template expansion;
- no duplicate TestCase IDs;
- API entrypoint import smoke is recorded as a separate bootstrap phase;
- no live topic benchmark main path or PostgreSQL migration job is invoked.

A missing expected test module is an incomplete run, not a smaller passing suite.

## 6. Outcome taxonomy

Every discovered test ID has exactly one terminal outcome:

| Outcome | Meaning |
|---|---|
| PASS | Test method completed successfully |
| FAIL | Assertion failure |
| ERROR | Unexpected exception |
| SKIP_EXPECTED | Skip is explicitly allowed by this test profile and has a recorded reason |
| SKIP_UNEXPECTED | Required test skipped due missing dependency/configuration or unexpected condition |
| TIMEOUT | Test or suite exceeded parent deadline |
| CANCELLED | Owner/workflow cancellation |
| NOT_RUN | Test discovered but suite stopped before execution |
| INFRA_ERROR | Runner/runtime/telemetry failure prevented reliable test result |

Final test-suite PASS requires:
- zero FAIL;
- zero ERROR;
- zero SKIP_UNEXPECTED;
- zero NOT_RUN;
- zero TIMEOUT/CANCELLED;
- all required test IDs executed;
- all policy and cleanup gates passed.

Optional dependency suites have their own explicit profile and expected skips; they must not silently weaken the default suite's requirements.

## 7. Reproducibility contract

### 7.1 Deterministic identity fields

Two runs can be compared as same-input runs only if these match:
- source commit/tree/manifest;
- Python runtime/build;
- OCI image digest;
- dependency lock digest;
- test suite/configuration;
- environment/mount/network/seccomp/resource policy digests;
- test discovery ID set;
- report/event schema versions.

### 7.2 Deterministic result fields

Expected to match across clean equivalent runs:
- discovered test ID set;
- expected generated regression test ID set;
- pass/fail/error/skip outcome for deterministic tests;
- policy findings and forbidden-operation count;
- source snapshot digest;
- test report schema and normalized summary;
- allowed write path classes and final temporary-file inventory categories;
- no-network/no-source-write/credential-isolation conclusions.

If an individual test is time/random/environment sensitive, it must be identified as nondeterministic and reviewed; do not hide it by comparing only aggregate pass counts.

### 7.3 Run-specific fields

Expected to differ:
- run ID and execution nonce;
- timestamps and monotonic durations;
- PIDs/TIDs/container IDs/cgroup IDs;
- host/runner image release instance;
- temporary absolute paths;
- event sequence numbers and fine-grained event ordering;
- CPU/RSS/IO metrics and scheduling delays;
- artifact ID and upload metadata.

Do not compare raw telemetry event streams byte-for-byte. Compare canonical event summaries, event categories, normalized path classes, policy decisions and completeness. Thread scheduling and timestamp order may vary even when the behavior is equivalent.

### 7.4 Reproducibility tiers

| Tier | Proof | Required for PR0 |
|---|---|---|
| R0 Source | Two clean parent snapshots have identical path/mode/blob manifest digest | Yes |
| R1 Environment | Runtime image, Python and dependency lock digests identical | Yes |
| R2 Discovery | Same test module and flattened TestCase ID set | Yes |
| R3 Outcome | Same outcome for all deterministic test IDs | Yes |
| R4 Policy | Same policy findings, no forbidden operation succeeds, writes stay in allowed paths | Yes |
| R5 Performance | Comparable CPU/RSS/duration distributions across repeated runs | Baseline first; not a correctness pass criterion |

### 7.5 Repeated runs

- At least two clean parent environments are required for source reproducibility.
- At least two deterministic suite runs are required before claiming outcome reproducibility.
- Any mismatch is investigated by test ID, import order, dependency version, event summary and environment digest.
- Do not rerun only the failed subset and claim full-suite reproducibility.
- Do not change seeds, time, locale or test ordering silently to force a match.

## 8. Canonical report contract

The final parent-owned report contains:

### 8.1 Identity
- report schema/version;
- repository/commit/tree;
- source manifest digest;
- request key/run ID/attempt;
- runtime image/Python/dependency lock;
- host profile and OCI policy digests;
- environment/mount/network/seccomp/resource policy digests.

### 8.2 Source and preflight
- tree counts and truncation status;
- blob/mode/hash parity counts;
- env-file/symlink/submodule/LFS/path checks;
- host preflight statuses;
- conformance negative-control outcomes.

### 8.3 Test inventory and outcomes
- expected/discovered module count;
- support module count;
- flattened test ID list digest;
- dynamic regression test count and IDs;
- outcome counts and per-test outcome;
- import errors and skip reasons.

### 8.4 Telemetry and side effects
- Python audit event counts;
- OS telemetry source and coverage;
- event hash-chain root, sequence range and dropped-event count;
- file path class summary;
- DNS/network/process/exec attempt summary;
- environment allowlist names/value digests;
- RAG DB/audio cache final path verification.

### 8.5 Resource and cleanup
- wall duration;
- peak RSS/CPU/PID/temp bytes;
- OOM/timeout/cancellation state;
- child/cgroup empty check;
- temp/snapshot/container cleanup status.

### 8.6 Publication
- final status;
- report SHA-256;
- artifact ID/digest/retention;
- publication timestamp;
- parent receipt chain root.

Use RFC 8785 JCS for deterministic JSON report digests where the data model conforms. Separate deterministic report payload from run-specific envelope fields. Keep raw logs and detailed event payloads out of the published summary.

## 9. Final status decision table

| Condition | Final status |
|---|---|
| Every mandatory stage PASS; all tests pass; telemetry complete; cleanup complete | COMPLETE |
| Test assertion/error failure with complete evidence and cleanup | FAIL_TEST |
| Forbidden operation succeeds or isolation policy violated | FAIL_POLICY |
| Source/tree/blob/report identity mismatch | FAIL_INTEGRITY |
| Telemetry loss, missing required OS source or incomplete event chain | INCOMPLETE |
| Host feature unsupported or preflight missing | NOT_RUN / UNSUPPORTED_HOST |
| Child exceeds deadline | TIMEOUT |
| cgroup OOM | OOM |
| Owner/workflow cancellation | CANCELLED |
| Cleanup or artifact publication uncertain | INCOMPLETE |
| Only some tests discovered or executed | INCOMPLETE |
| Optional dependency not installed but profile requires it | FAIL_ENVIRONMENT |

No aggregate "green" status may override a failed mandatory gate.

## 10. NO-GO to GO transition

### Current state
**NO_GO / NOT_RUN**

Reason:
- no parent supervisor implementation;
- no source materializer implementation;
- no OCI profile;
- no host preflight evidence;
- no conformance child;
- no runtime probe;
- no full test run under this policy;
- no verified dependency lock/image;
- no owner authorization to execute the runtime probe.

### Required transition
1. Documentation review accepted.
2. Separate explicit authorization to implement the parent/materializer/probe infrastructure.
3. Implementation reviewed and adversarial materializer/supervisor tests pass.
4. Host preflight and conformance child pass on actual runner.
5. Owner explicitly authorizes the first MindLoom test child.
6. First run completes with parent-verified receipt.
7. Independent second run reproduces source/environment/discovery/outcome tiers.
8. Only then may the profile be marked GO for this exact source/runtime/policy tuple.

A GO result is scoped to exact commit, runtime image, dependency lock, host profile and policy digest. Any change requires a new preflight and run.

## 11. Cross-batch unresolved items

- Exact host OS/kernel/runtime availability on the chosen GitHub-hosted runner remains NOT_EVALUATED.
- Exact OCI runtime selection (rootless Podman, rootless Docker or approved rootful isolated VM) remains NOT_EVALUATED.
- Exact dependency lock and image digest remain uncreated.
- Resource limits remain placeholders until baseline measurements.
- Parent-side OS telemetry backend remains unselected.
- Full test suite has not been run under no-network policy.
- Expected versus actual flattened test ID inventory remains unmeasured.
- Test nondeterminism inventory remains to be audited.
- No implementation approval has been given.

## 12. Acceptance gates

- [ ] Every E00–E15 stage has evidence and a terminal state.
- [ ] Request key and run ID are separate and canonical.
- [ ] Parent lease prevents duplicate concurrent child launches.
- [ ] GitHub concurrency is treated as scheduler control only.
- [ ] 64 test modules and three support modules are reconciled.
- [ ] Runtime-generated regression test IDs are captured and verified.
- [ ] Every test ID has exactly one terminal outcome.
- [ ] Expected skips are profile-declared; unexpected skips fail.
- [ ] Two clean runs satisfy R0–R4 before reproducibility is claimed.
- [ ] Run-specific fields are separated from deterministic identity.
- [ ] Final report is canonicalized, redacted and parent-owned.
- [ ] Final status cannot override incomplete telemetry or cleanup.
- [ ] NO_GO remains until all prerequisites and explicit owner authorization are satisfied.
- [ ] No supervisor, workflow, runtime, test, source, dependency, database, migration, merge or deployment changes in this batch.

## 13. References

1. RFC 8785 — JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
2. Python 3.12 unittest discovery and ordering: https://docs.python.org/3.12/library/unittest.html
3. GitHub Actions workflow/job concurrency semantics: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
4. Python 3.12 subprocess timeout/pipe behavior: https://docs.python.org/3.12/library/subprocess.html
5. Linux cgroup v2 whole-cgroup kill: https://docs.kernel.org/admin-guide/cgroup-v2.html
6. Linux fsync/rename durability: https://man7.org/linux/man-pages/man2/fsync.2.html and https://man7.org/linux/man-pages/man2/rename.2.html
7. GitHub Actions artifact IDs and retention: https://github.com/actions/upload-artifact/blob/main/README.md

## 14. Next batch

**Batch 371 — PR0 Test Nondeterminism Inventory, Hermetic Fixture Boundaries and Deterministic Execution Contract.**

- Audit all 64 test modules and three support modules for time, randomness, environment, filesystem, SQLite, network, concurrency and optional-dependency nondeterminism.
- Distinguish intentional randomized/property tests from accidental flakiness.
- Define deterministic seed/time/locale policy without silently changing application semantics.
- Specify per-test fixture cleanup and test isolation requirements.
- Documentation-only; no test or application modifications.


---

## Current-main supersession notice (Batch 375)

This document's counts and source observations are pinned to historical commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443. Current main is now 9fc8cbb210a758fcd88481487e007f64ad81f6ac (tree a14be715cb0614d1564bf00812a373df8ab0809e), 36 commits ahead. The current test tree has 65 test modules. Ten top-level test functions in tests/test_ai_engine_generation_retry.py (six) and tests/test_model_output_budgets.py (four) are not collected by the current python -m unittest discover -s tests -v workflow. See Batch 375 document 380 for the delta audit. Historical counts in this document remain valid only for its pinned commit; do not use them as current-main inventory.

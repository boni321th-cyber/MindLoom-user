# PR0 Historical CI Evidence Bundle Reconstruction and Provenance Completeness Matrix — Batch 286

**Document ID:** MINDLOOM-ARCH-291  
**Research batch:** 286  
**Status:** HISTORICAL EVIDENCE PARTIALLY RECONSTRUCTED; NO RETROACTIVE ARTIFACT CREATED  
**Repository:** boni321th-cyber/MindLoom-user  
**Workflow:** MindLoom core tests — ID 449945844  
**Run:** 51945077672 (run number 2613)  
**Source commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

---

## 1. Executive result

This batch reconstructs the historical CI evidence that can be proven from GitHub run/job metadata and logs, and explicitly marks information that was never captured or is not available through the connected GitHub actions.

The historical run did:
- migration validation successfully;
- frontend build successfully;
- voice test command successfully;
- two Playwright E2E tests successfully;
- 655 Python unittest cases successfully;
- skipped the topic-benchmark job.

The run did not upload any workflow artifacts. No machine-readable test result, source manifest, dependency receipt, CCM report, proof graph, benchmark output or SHA256SUMS bundle exists for this run.

The historical run can be summarized from logs, but it cannot be retroactively converted into a reproducible evidence artifact. This document is an evidence inventory, not a fabricated replacement receipt.

## 2. Workflow and run identity

| Field | Value | Evidence status |
|---|---|---|
| Repository | boni321th-cyber/MindLoom-user | DIRECT |
| Workflow name | MindLoom core tests | DIRECT |
| Workflow ID | 449945844 | DIRECT |
| Run ID | 51945077672 | DIRECT |
| Run number | 2613 | DIRECT |
| Event | push | DIRECT |
| Run conclusion | success | DIRECT |
| Source commit | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 | DIRECT |
| Branch/ref | not exposed in run wrapper | UNKNOWN |
| Run attempt | not exposed in run wrapper | UNKNOWN |
| Workflow YAML path | not exposed by available connector | UNVERIFIED |
| Workflow file blob SHA | not available | MISSING |
| Workflow file content | not available | MISSING |
| Check suite ID | not exposed | UNKNOWN |
| Artifact count | 0 | DIRECT |
| Artifact ID/name | none | NOT_APPLICABLE |

The run metadata response includes run ID, name, status, conclusion, run number, jobs URL, logs URL and workflow ID. It does not expose the workflow path, attempt number or check suite ID.

## 3. Job-level evidence

| Job | Job ID | Result | Evidence |
|---|---:|---|---|
| migration-validation | 160604096710 | success | steps and full log fetched |
| web-build | 160604096886 | success | steps and full log fetched |
| unit-tests | 160604096997 | success | steps and full log fetched |
| topic-benchmark | 160604096999 | skipped | job metadata fetched; no benchmark output |

The overall workflow success does not change the skipped benchmark status.

## 4. migration-validation evidence

Directly observed:
- disposable PostgreSQL service used;
- PostgreSQL 16.11.1 reported in service logs;
- migration validation command executed;
- migration application completed;
- SQL smoke checks included nullable legacy rows, foreign keys, indexes and cascade behavior;
- job concluded success.

Missing:
- machine-readable migration result;
- database image digest;
- full migration artifact/receipt;
- exact workflow YAML path and job-level permissions from source file;
- post-run database state snapshot.

Conclusion: migration-validation PASS for this run/commit, supported by job logs only. It is not a durable migration audit artifact.

## 5. web-build evidence

Directly observed:
- Node.js v24.11.1;
- npm 11.6.2;
- npm install executed;
- voice test command executed and succeeded;
- Playwright browser setup executed;
- Chromium installed;
- E2E suite reported 2 passed;
- npm run build completed;
- job concluded success.

Missing:
- machine-readable test report artifact;
- npm dependency lock digest bound to this run;
- browser binary digest;
- build output artifact;
- workflow YAML path and exact action source configuration.

The successful web-build result is a job-level CI signal. It does not prove that the frontend build artifact was retained.

## 6. unit-tests evidence

Directly observed:
- command: python -m unittest discover -s tests -v;
- CPython 3.12.16;
- Git 2.56.1;
- Ubuntu 26.04 hosted image release 20261214.36.1;
- 655 tests in 4.314 seconds;
- final unittest output: OK;
- 654 complete verbose result lines plus one ONNX Runtime warning-interleaved test record;
- reconstructed 655 unique fully qualified test IDs;
- zero failure/error/skip records in the summary.

Dependency installation command included:
- requirements.txt;
- requirements-optional/science-core.txt;
- pypdf;
- httpx.

This means the existing unit-test job installs more than the minimum dependencies needed for a static PR0 source parser. PR0 should not reuse this dependency installation path.

### 6.1 Checkout and token evidence
The unit-test log shows:
- actions/checkout@v4;
- fetch-depth 1;
- lfs false;
- submodules false;
- persist-credentials true;
- actions/setup-python@v5;
- python-version 3.12;
- check-latest false;
- GITHUB_TOKEN permissions shown as Actions: read, Contents: read, Metadata: read.

The resolved action commits were:
- checkout: 11d5960a326750d5838078e36cf38b85af677262;
- setup-python: a26af69be951a213d495a4c3e4e4022e16d87065.

Both emitted a Node.js 20 deprecation warning and were forced to run on Node.js 24.

The checkout action's credential persistence is a concern for a future static parser job: test/application code runs after checkout while the read-only token is configured in Git. PR0 should use persist-credentials=false and the minimum contents:read permission.

## 7. Historical evidence completeness matrix

Legend:
- DIRECT — directly present in fetched GitHub metadata/logs.
- RECONSTRUCTED — derived by deterministic analysis of direct logs.
- MISSING — artifact/data was not captured.
- UNKNOWN — connector response does not expose it.
- NOT_APPLICABLE — no corresponding artifact/action occurred.

| Evidence field | State | Notes |
|---|---|---|
| Repository identity | DIRECT | owner/repo |
| Source commit SHA | DIRECT | full 40-character SHA |
| Source tree SHA | UNKNOWN | not included in fetched run metadata |
| Workflow ID/name | DIRECT | workflow name and numeric ID |
| Workflow path | UNKNOWN | no workflow-list/tree endpoint |
| Workflow YAML SHA | MISSING | no source workflow file fetched |
| Run ID/number | DIRECT | 51945077672 / 2613 |
| Run attempt | UNKNOWN | not exposed |
| Event | DIRECT | push |
| Branch/ref | UNKNOWN | not exposed in wrapper |
| Job IDs/names/conclusions | DIRECT | four jobs |
| Job logs | DIRECT | fetched for three completed jobs |
| Skipped benchmark | DIRECT | topic-benchmark |
| Python runtime | DIRECT | CPython 3.12.16 |
| Node/npm versions | DIRECT | Node 24.11.1, npm 11.6.2 |
| PostgreSQL version | DIRECT | 16.11.1 |
| Git version | DIRECT | 2.56.1 |
| Runner image | DIRECT | Ubuntu 26.04 image release |
| Action references | DIRECT | checkout@v4, setup-python@v5 |
| Resolved action SHAs | DIRECT | from runner logs |
| Action YAML pinning | UNKNOWN | workflow source unavailable |
| GITHUB_TOKEN permission summary | DIRECT | Actions/Contents/Metadata read |
| Checkout credential persistence | DIRECT | persist-credentials true |
| Python dependency command | DIRECT | requirements + optional science + pypdf/httpx |
| Exact dependency versions | PARTIAL | install logs contain package activity; no lock receipt |
| Dependency lock digest | MISSING | not attached |
| Python test command | DIRECT | unittest discover |
| Test total 655 | DIRECT | unittest summary |
| Test line reconciliation | RECONSTRUCTED | 654 one-line + one split |
| Fully qualified unique IDs 655 | RECONSTRUCTED | deterministic log parser |
| Test result JSON/JUnit | MISSING | no artifact |
| Migration validation | DIRECT | job log and success |
| Frontend build | DIRECT | job log and success |
| Voice tests | DIRECT | command/output in web-build log |
| E2E tests | DIRECT | 2 passed |
| Topic benchmark result | NOT_APPLICABLE | job skipped |
| Benchmark artifact | MISSING | no artifact |
| CCM source manifest | MISSING | no artifact |
| CCM report | MISSING | no artifact |
| Proof graph | MISSING | no artifact |
| JCS digest | MISSING | no artifact |
| SHA256SUMS archive | MISSING | no artifact |
| Artifact ID/name | NOT_APPLICABLE | artifact list empty |
| Branch protection settings | UNKNOWN | no read action |
| Merge queue settings | UNKNOWN | no read action |

## 8. Evidence classes for historical receipts

Future historical reconstruction must use explicit per-field provenance:

- DIRECT_METADATA;
- DIRECT_LOG;
- RECONSTRUCTED_FROM_LOG;
- RECONSTRUCTED_FROM_SOURCE;
- MISSING_AT_RUN_TIME;
- NOT_EXPOSED_BY_API;
- NOT_APPLICABLE;
- UNKNOWN.

Never serialize a missing value as an empty string or false. Missing and false are different facts.

For every reconstructed field include:
- reconstruction method/version;
- input log digest;
- source line range or line identifiers;
- parsing rule;
- confidence class;
- reviewer status.

Do not invent artifact IDs, workflow paths, branch refs, run attempts or source-tree SHAs.

## 9. What cannot be reconstructed retroactively

The following cannot be recreated from this historical run without rerunning:
- exact test result JSON/JUnit file;
- exact dependency lockfile digest;
- CCM report/source manifest;
- parser proof graph;
- benchmark result;
- archive hash and artifact metadata;
- per-test structured duration/status fields beyond log output;
- exact action/workflow YAML file hash;
- source tree SHA if not separately fetched from the commit object.

A new run can produce these artifacts for the same commit if the commit remains available, but it is a new run with a new run ID and must not be presented as the original historical artifact.

## 10. Current conclusion

- Historical workflow and job outcomes: reconstructed with direct logs.
- 655 test count: reconciled.
- Workflow artifacts: none.
- Reproducible historical evidence bundle: impossible for this run because artifacts were not uploaded.
- Source/CI correctness: historical pass only; no independent oracle/resource readiness.
- Branch protection and merge queue: unknown.
- PR0 implementation: not authorized.
- No tests were rerun and no workflow/source/dependency/branch-protection settings were changed.

## 11. Next batch

**Batch 287 — PR0 Audit-Only Dependency Lock, Wheel Provenance and Minimal SBOM.**

- Reassess whether jcs and jsonschema are required or can be replaced with standard-library components safely.
- Define exact audit-only dependency boundary separate from production/science dependencies.
- Specify hash-locked wheel installation, transitive dependency review and offline wheelhouse.
- Define a minimal CycloneDX/SPDX-style component inventory and vulnerability review receipt.
- Documentation-only; no packages installed or dependency files changed.

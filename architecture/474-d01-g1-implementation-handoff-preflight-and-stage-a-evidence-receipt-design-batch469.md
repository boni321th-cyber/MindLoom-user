# D-01 G1 Implementation Handoff Preflight Checklist and Stage-A Baseline Evidence Receipt Design — Batch 469

**Document ID:** MINDLOOM-ARCH-474  
**Research batch:** 469  
**Status:** IN_RESEARCH / DRAFT — preflight and evidence protocol; no branch created and no tests executed  
**Application baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 459–473  
**Approval:** G1-A/B/C remain PENDING OWNER APPROVAL

---

## 1. Executive result

This batch turns the G1 branch-handoff design into a fail-fast preflight and a reproducible test-evidence receipt. It also rechecks the current main CI workflow and clarifies an important boundary:

- G1 test code must not call live providers, Supabase or production services.
- The existing GitHub Actions workflow itself performs package installation and includes an isolated disposable PostgreSQL migration-validation job and a frontend build job.
- A push to a `work/**` branch triggers the full `mindloom-tests.yml` workflow. The live Groq topic benchmark is workflow-dispatch-only and does not run on a normal `work/**` push.
- G1 must not claim that the entire CI workflow has no network or database activity. It may claim that the G1 test harness does not call live provider/Supabase services; unrelated workflow setup and migration jobs must be reported separately.

No implementation branch was created. No test command was run. No workflow was changed.

## 2. Current CI workflow evidence

Current-main workflow source was re-fetched at the pinned main baseline:

| File | Blob SHA | Relevant facts |
|---|---|---|
| `.github/workflows/mindloom-tests.yml` | `3e0199e343747893346564d20b847d38127bf20b` | core tests, migration validation, optional manual benchmark, frontend build |
| `.github/workflows/engine-dependency-audit.yml` | `688c8f23cd1b8a0296d63dfbbb82e0487b03f478` | dependency contract and optional adapter matrix |
| `requirements.txt` | `90fda6a87ec984f543e9f3d4bb28be4e973110d3` | current root dependency manifest |

### 2.1 Trigger matrix

`mindloom-tests.yml` triggers on:
- pull requests targeting main;
- pushes to main, `work/**` and `vercel-native-migration`;
- manual workflow dispatch.

A normal G1 implementation-branch push under `work/**` starts the workflow jobs below:

| Job | Runs on work/** push? | External/runtime behavior |
|---|---:|---|
| unit-tests | yes | installs root + science-core + pypdf/httpx; imports FastAPI app; runs unittest discovery |
| migration-validation | yes | starts disposable PostgreSQL 17 and validates an existing voice ownership migration |
| topic-benchmark | no | only when workflow_dispatch; requires live GROQ_API_KEY and performs live model-aware benchmark |
| web-build | yes | npm install, voice test, Playwright Chromium install, E2E test and Next.js build |

This distinction is critical:
- no live Groq benchmark is run by an ordinary branch push;
- the migration job uses a disposable CI PostgreSQL service, not the user's production Supabase database;
- package/Chromium installation requires CI network access;
- G1 unit tests must not call live Groq, Supabase or any external API;
- the web-build job is an existing workflow job, not a proposed G1 frontend change.

### 2.2 Core Python test contract

The core job uses:
- Python `3.12`;
- `python -m pip install -r requirements.txt -r requirements-optional/science-core.txt pypdf httpx`;
- a FastAPI entrypoint/route import check;
- `python -m unittest discover -s tests -v`.

The dependency-audit workflow separately runs Python 3.12 and 3.13 matrices. It is not triggered by a plain `work/**` push; it is triggered by main pushes with specified paths, pull requests with specified paths and manual dispatch. Do not infer that it has run for a G1 branch without a corresponding workflow receipt.

No G1-specific CI job or workflow edit is proposed.

## 3. Fail-fast implementation preflight

The preflight must run only after an explicit stage approval is recorded. If any required gate fails, stop before editing.

### P0 — Approval validity
- [ ] Owner approval explicitly names the stage.
- [ ] Approval explicitly permits source edits, test edits and deterministic test execution for that stage.
- [ ] Approval names the exact base-main SHA.
- [ ] Approval lists the exact allowed paths.
- [ ] No approval is inferred from general research/continuation wording.
- [ ] No dependency, CI, frontend, database, PR, merge or deployment permission is inferred.

### P1 — Main and branch ancestry
- [ ] Fetch current main head immediately before branch creation.
- [ ] Confirm it equals the approved base SHA.
- [ ] Create the implementation branch from that SHA, not from the documentation branch.
- [ ] Record branch ref SHA and tree SHA.
- [ ] Verify the branch ancestry points directly to the approved main snapshot.
- [ ] If main changed, mark approval stale and obtain owner reconfirmation.

### P2 — Source/test blob lock
- [ ] Re-fetch every stage-approved file from the new branch.
- [ ] Compare each blob SHA with the approval package.
- [ ] Confirm the source function signatures and line locations still match.
- [ ] Re-check call sites and import behavior affected by the stage.
- [ ] Confirm the new API test file is still absent before G1-B creation, unless a reviewed change already exists on the approved branch.
- [ ] Any relevant blob drift blocks implementation pending a refreshed audit.

### P3 — Working-tree and path allowlist
- [ ] Confirm clean working tree before edits.
- [ ] Confirm no staged, unstaged or untracked pre-existing files.
- [ ] Compare changed path set after the stage with its exact allowlist.
- [ ] Fail if a generated file, lockfile, workflow, frontend, migration or unrelated source path changes.
- [ ] Keep stage commits separated and reviewable.

### P4 — Runtime and dependency evidence
- [ ] Record OS, architecture, Python implementation/version and executable path.
- [ ] Record pip version and installed package versions.
- [ ] Record requirements and optional dependency manifest hashes.
- [ ] Record the dependency tier actually used.
- [ ] Do not add dependencies to make a test pass.
- [ ] Run the missing-optional-import test in a fresh child process with a controlled import blocker; do not rely on the full CI environment where science-core is installed.

### P5 — Test baseline before edits
- [ ] Run the exact approved baseline command before changing files.
- [ ] Record test collection, pass, fail, skip, error and unexpected-success counts.
- [ ] Preserve the complete stdout/stderr log and SHA-256 digest.
- [ ] Record failing tests as baseline failures; do not silently attribute them to G1.
- [ ] If baseline fails, stop and classify whether it is environment, pre-existing test failure or source drift before editing.
- [ ] Do not claim the G1 test design has passed merely because baseline tests pass.

### P6 — Network, provider and database isolation
- [ ] G1 test harness uses deterministic fake provider completion transport.
- [ ] No live GROQ_API_KEY or other provider credential is loaded.
- [ ] No live Supabase URL/service key is loaded.
- [ ] _sb_request is captured at the test boundary; no real PostgREST request is sent.
- [ ] No external HTTP request is made by G1 tests.
- [ ] Any local/disposable database activity in an unrelated CI job is labelled separately from G1 test behavior.
- [ ] Do not dispatch the manual topic benchmark for G1 validation.

### P7 — Test discovery and identity
- [ ] New API test module, when approved and created, uses unittest.TestCase/IsolatedAsyncioTestCase and test_* methods.
- [ ] Confirm discovery by the exact existing command.
- [ ] Record collected canonical case IDs and Python test method names separately.
- [ ] Every test method has a stable canonical case ID and primary oracle.
- [ ] Do not multiply requirement labels into duplicate test methods.
- [ ] Do not count source-defined methods as executed tests.

### P8 — Stage diff and exit
- [ ] Changed paths are within the stage allowlist.
- [ ] Each source change maps to a requirement and fixed safety invariant.
- [ ] Each test assertion has an independent expected value/oracle.
- [ ] Focused tests and required regression suite pass.
- [ ] No live provider/Supabase/network access from G1 test code.
- [ ] Diff review confirms no accidental behavior outside G1.
- [ ] Publish stage receipt and stop for independent review/owner next-stage approval.

## 4. Stage-specific preflight path allowlists

| Stage | Exact path allowlist |
|---|---|
| G1-A | `src/ai_engine.py`; `tests/test_lesson_graph_normalization_safety.py` |
| G1-B | `api/index.py`; `tests/test_api_graph_fail_closed.py` |
| G1-C | `api/index.py`; `tests/test_api_graph_fail_closed.py`; `tests/test_assessment_generation_limits.py` |

A file appearing in more than one stage is allowed only when that stage is explicitly approved. The allowlist is not cumulative permission to edit all five files at once.

## 5. Baseline and execution command identity

### 5.1 Baseline command

The authoritative existing CI core command is:

```powershell
python -m unittest discover -s tests -v
```

The environment used for a comparable baseline must install the same root and science-core dependency groups as the workflow. The command alone does not define a reproducible run; Python/dependency versions, source SHA, environment tier and test collection must also be recorded.

### 5.2 Focused stage commands

Candidate focused commands, to be executed only after stage approval:

**G1-A**
```powershell
python -m unittest tests.test_lesson_graph_normalization_safety -v
```

**G1-B/C API**
```powershell
python -m unittest tests.test_api_graph_fail_closed -v
```

**G1-C assessment**
```powershell
python -m unittest tests.test_assessment_generation_limits -v
```

**Required full regression**
```powershell
python -m unittest discover -s tests -v
```

A focused pass does not replace full regression. A full-suite pass does not replace the graph registry spy, route identity, captured persistence or prompt-content assertions.

## 6. Evidence receipt schema

A stage receipt should be one immutable JSON document with a detached log/artifact digest. The schema below is a field design, not a generated test result.

| Field | Required content |
|---|---|
| schema_version | receipt schema version |
| receipt_id | stable unique identifier |
| stage | G1-A / G1-B / G1-C |
| approval_id | exact owner approval receipt |
| base_main_sha | approved base commit |
| implementation_branch | exact branch name |
| branch_head_before | commit before stage edits |
| branch_head_after | commit containing stage edits |
| source_tree_sha | source tree used for the run |
| source_blobs | path → blob SHA for all stage files |
| changed_paths | sorted actual changed path list |
| diff_sha256 | hash of exact reviewed diff bytes |
| runtime | OS, architecture, Python implementation/version, executable |
| dependency_tier | root+science-core or isolated root-only child process |
| dependency_manifests | manifest paths and SHA-256 digests |
| installed_packages | exact relevant package/version inventory |
| command | exact argv array, working directory and invocation shell |
| environment | allowlisted non-secret variable names and safe state flags |
| network_policy | expected/observed external request count and instrumentation method |
| provider_access | fake/real flag; credential-present flag must be false |
| database_access | captured/no-live-write flag; local disposable CI DB separated |
| test_inventory | canonical case IDs and Python test names |
| counts | collected, pass, fail, skip, error, unexpected success, expected failure |
| duration | wall-clock duration and optional per-test duration |
| exit_code | exact process exit code |
| stdout_sha256 | digest of complete stdout bytes |
| stderr_sha256 | digest of complete stderr bytes |
| artifact_sha256 | digests for any attached logs/reports |
| workflow_receipt | optional Actions run ID, attempt, event, ref, SHA and job statuses |
| reviewer | independent reviewer identity and outcome |
| status | BASELINE_RECORDED / PASS / FAIL / BLOCKED / REVIEWED |

Never include secrets, raw tokens, provider keys, Supabase service keys, learner content or private request payloads. Redact only at capture time; keep original secret-bearing environment out of logs.

### 6.1 Canonical receipt integrity

- Serialize the receipt using a versioned canonicalization contract.
- Reject duplicate keys, NaN/Infinity and non-string object keys.
- Hash canonical bytes with SHA-256 and record the algorithm/version.
- Keep logs as separate artifacts with their own SHA-256 digests.
- A receipt is immutable after publication. Corrections produce a new receipt linked to the superseded receipt and reason.
- A receipt without source SHA, exact command, collection counts and exit code is incomplete.

Do not call Python's default `json.dumps(sort_keys=True)` an RFC 8785/JCS digest. The fixture digest in Document 464 is a distinct Python-JSON digest.

## 7. Workflow event receipt

When a branch push triggers Actions, record:
- workflow file blob SHA;
- workflow run ID and attempt;
- event name (push/pull_request/workflow_dispatch);
- ref and exact commit SHA;
- job names and conclusions;
- unit-test command and result counts;
- migration-validation job result, labelled as disposable PostgreSQL;
- web-build result, labelled as frontend CI and not G1 implementation scope;
- topic-benchmark job state (expected skipped/not scheduled on ordinary branch push);
- artifact names, retention and digests where available.

Do not claim that the entire workflow made no network or database activity. The correct claim is that the G1 tests did not call live provider/Supabase services, while the existing workflow performed its own package setup, disposable migration validation and frontend build. If a workflow_dispatch benchmark ran, the run is not an acceptable no-live-provider G1 receipt.

## 8. Stop conditions

Stop and do not edit further if:
- approval is missing, ambiguous, stale or revoked;
- branch base SHA differs from approval;
- a stage-approved source blob differs;
- documentation branch is used as implementation base;
- the working tree is not clean;
- an unapproved path changes;
- baseline test collection fails unexpectedly;
- a G1 test requires live provider/Supabase/network;
- expected result is derived from the same production function under test;
- the graph handler spy is not attached to the actual registry boundary;
- route deep-copy isolation cannot be proven;
- a test file is not collected by unittest;
- workflow receipt includes a live topic benchmark;
- a stage exit gate is not met.

No automatic fallback, retry, skipped gate or "best effort" approval is allowed.

## 9. Current state

- Current main source baseline remains the documented `9fc8cbb210a758fcd88481487e007f64ad81f6ac` at the time of this audit.
- No implementation branch exists.
- No G1 test command has been executed by this research.
- No source/test/CI/dependency/frontend/database changes have been made.
- G1-A/B/C remain PENDING OWNER APPROVAL.
- The only permitted continuation is read-only research and architecture documentation.

## 10. Next batch

**Batch 470 — D-01 G1 Evidence Receipt Semantic Validation, Reproducibility and Tamper-Detection Rules.**

- Define receipt schema validation and cross-field semantic constraints.
- Specify consistency between source SHA, branch ref, command, test IDs, counts and exit code.
- Define duplicate receipt, supersession, tamper, missing artifact and log-redaction handling.
- Specify deterministic re-run comparison and independent reviewer sign-off.
- Documentation-only; no branch creation, source/test edits, test execution, workflow or artifact changes.

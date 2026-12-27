# PR0 CI Workflow Integration, Permissions, Action Pinning and Artifact Retention Design — Batch 281

**Document ID:** MINDLOOM-ARCH-286  
**Research batch:** 281  
**Status:** IN_RESEARCH / DRAFT — workflow design only; no YAML edited  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 257, 264, 280 and 285

---

## 1. Executive result

The current successful push run for main commit 58b2f5a... is:
- workflow name: MindLoom core tests;
- workflow ID: 449945844;
- run ID: 51945077672;
- run conclusion: success.

The GitHub connector available in this session exposes run/job/log metadata but not a workflow-list or recursive repository-tree action. The exact workflow YAML path therefore remains **UNVERIFIED**. No path is guessed and no existing workflow file is edited.

The current job logs reveal two important workflow risks:
- actions/checkout@v4 resolved to commit 11d5960a326750d5838078e36cf38b85af677262.
- actions/setup-python@v5 resolved to commit a26af69be951a213d495a4c3e4e4022e16d87065.
- GitHub runner emitted a Node.js 20 deprecation warning for both actions, noting they were being forced to run on Node.js 24.

The PR0 job should be a separate, least-privilege, report-only workflow. It must use pull_request rather than pull_request_target, run without secrets, use read-only repository permissions, pin every action to a reviewed full commit SHA, avoid optional science dependencies and upload one validated archive with an explicit retention period.

## 2. Existing workflow evidence

### 2.1 Workflow/run metadata

| Field | Value |
|---|---|
| Workflow name | MindLoom core tests |
| Workflow ID | 449945844 |
| Run ID | 51945077672 |
| Commit | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 |
| Conclusion | success |
| Python job ID | 160604096997 |
| Python runtime | CPython 3.12.16 |
| Runner image | Ubuntu 26.04 image release 20261214.36 |
| Benchmark job | topic-benchmark skipped |

### 2.2 Existing action references resolved by runner

| Workflow reference | Resolved action commit | Log finding |
|---|---|---|
| actions/checkout@v4 | 11d5960a326750d5838078e36cf38b85af677262 | Node.js 20 deprecation warning |
| actions/setup-python@v5 | a26af69be951a213d495a4c3e4e4022e16d87065 | Node.js 20 deprecation warning |

The workflow YAML still references movable tags (v4/v5) rather than immutable commit SHAs. The log-resolved SHA is evidence of what this historical run executed, not approval to reuse those exact action revisions for a new PR0 workflow.

### 2.3 Path discovery blocker

- Run metadata does not expose the workflow path.
- The available GitHub connector actions do not expose list_workflows or recursive get_tree.
- GitHub code search in this session did not return a workflow YAML path.
- Therefore the current workflow filename and its existing top-level/job permissions remain unknown.
- Before any edit to the existing workflow, obtain the recursive Git tree or workflow metadata through a supported GitHub endpoint and verify the exact path. Do not try guessed names such as ci.yml, tests.yml or backend.yml.

A separate new PR0 workflow can be proposed, but its creation is not authorized in this batch.

## 3. Recommended workflow architecture

### 3.1 Separate job/workflow

Preferred proposed new workflow path (not created):
- .github/workflows/pr0-capability-audit.yml

Purpose:
- report-only CCM generation;
- parser/schema/JCS conformance;
- exact source tree/hash validation;
- proof graph and candidate completeness;
- one archive artifact;
- no application runtime tests, deployment or production service interaction.

This avoids expanding the existing broad CI job, which currently installs optional science-core packages and also builds the frontend and validates migrations.

### 3.2 Trigger policy

Recommended:
- pull_request targeting the protected default branch;
- workflow_dispatch for manual reruns after an authorized change;
- optional push to the protected default branch after merge, if owner approves.

Do not use:
- pull_request_target;
- workflow_run to process untrusted PR artifacts;
- deployment events;
- release events;
- scheduled scans that install moving dependencies.

Why:
- PR0 needs no secrets or write permissions.
- pull_request runs against the PR merge commit with the platform's read-only fork protections.
- pull_request_target is unnecessary and carries elevated trust; do not check out and execute untrusted PR code in that event.

### 3.3 Checkout policy

- Check out the exact event commit SHA, not a branch name.
- For pull_request, record the merge commit SHA that the workflow actually tests.
- persist-credentials=false.
- submodules=false.
- lfs=false.
- fetch-depth=1 is sufficient only if commit/tree/blob objects required by the manifest are present; fail closed if tree/blob acquisition fails.
- Do not run npm install, application tests or setup scripts from the repository.
- Do not fetch additional code or packages from moving Git refs during parser execution.
- Record checkout action SHA, Git version, commit SHA, tree SHA and runner image release.

## 4. Least-privilege permissions

Recommended workflow-level permissions:
- contents: read.

All unspecified permissions should be none when an explicit permissions map is present.

Do not grant:
- contents: write;
- pull-requests: write;
- issues: write;
- checks: write;
- actions: write;
- id-token: write;
- deployments: write;
- packages: write;
- secrets beyond platform-provided read-only token.

The workflow does not need to create comments, labels, commits, releases, deployments or attestations. Native job status and artifact upload are sufficient.

If a future feature needs additional permission, it must be separately justified and scoped to a single job.

## 5. Action supply-chain controls

- Pin every action to a full 40-character commit SHA.
- Verify the SHA belongs to the upstream action repository, not a fork.
- Review the action source at that exact commit.
- Record action repository, commit SHA, release tag, Node runtime, license and source provenance in the workflow evidence.
- Do not rely on movable major tags such as @v4 or @v5.
- Prefer current Node 24-compatible action releases to avoid the existing Node 20 deprecation warning.
- Use the minimum action set: checkout, setup-python, upload-artifact. Avoid unnecessary third-party actions.
- Do not use unpinned reusable workflows.
- If GitHub workflow dependency lockfiles are adopted, evaluate them as an alternative/additional control; otherwise full-SHA pins are required.

The exact new action SHAs must be selected only after reviewing current upstream release commits and compatibility. This batch does not select or pin them.

## 6. Python and dependency installation

Canonical runtime:
- CPython 3.12.16 exact.

Environment:
- dedicated audit-only virtual environment;
- no requirements.txt production install;
- no requirements-optional/science-core.txt;
- no Groq/provider, Supabase, voice, browser or database packages;
- no secrets or environment dumps;
- no pip cache in the first implementation;
- install only exact hashed wheels from the approved PR0 audit lock;
- use --require-hashes and binary-only artifacts;
- no VCS dependencies or unpinned URLs;
- do not execute setup.py from an untrusted source archive.

The parser itself uses Python standard-library AST/path/hash/JSON/subprocess modules. The only proposed third-party tooling is jcs 0.3.0 and jsonschema 4.26.0, both development-only and pending approval.

## 7. Network and runner isolation limitations

GitHub-hosted runners provide network access by default. A workflow permission map limits GitHub API token access; it does not itself disable outbound network egress.

Therefore:
- the PR0 code must contain no network client and must not request network resources;
- no secrets or deployment credentials are supplied;
- dependencies are installed from pinned artifacts before the static parsing step;
- the parser process runs after dependency setup with no credential-bearing environment variables;
- any requirement for hard network egress denial needs an additional runner/network policy and cannot be claimed from ordinary GitHub-hosted runner configuration alone.

If hard no-egress is a release requirement, block publication until an enforceable network boundary is available. Do not label a hosted runner as network-isolated merely because the parser has no network code.

## 8. Job isolation and runtime controls

Proposed job:
- runner: ubuntu-24.04 (provisional; runner image release recorded);
- timeout-minutes: 15 (initial planning value, to be calibrated);
- concurrency group keyed by workflow and PR ref;
- cancel-in-progress=true for superseded PR runs;
- no persistent cache;
- no service containers;
- no self-hosted runner;
- no Render/Vercel credentials.

The existing workflow currently ran on an Ubuntu 26.04 image under ubuntu-latest. A dedicated explicit runner label reduces silent runner-family drift, but image patch versions still change and must be recorded.

The 15-minute job timeout is a planning ceiling, not a measured parser runtime. Per-file parser timeouts remain separate.

## 9. Artifact upload and retention

- Upload one validated archive containing report, receipt, source manifest, proof graph summary, parser summary, schema/JCS test results and SHA256SUMS.
- Unique artifact name includes repository, commit prefix, run ID and run attempt.
- retention-days: 30 as an initial proposal; verify repository/organization retention ceiling.
- Do not overwrite earlier artifacts.
- Do not use a shared "latest" artifact name.
- Complete artifact upload is required for a successful job.
- PARTIAL/FAILED runs upload only a clearly labelled diagnostic archive if integrity checks pass.
- If the archive is absent or invalid, the job fails and no success report is published.

Artifact retention is separate from GitHub workflow log retention. The retention period must be set explicitly and reviewed for privacy/cost.

## 10. Required status and branch protection

After PR0 implementation is separately authorized:
- expose one stable check name, e.g. PR0 Capability Coverage Manifest;
- configure it as a required status check only after the first trusted run succeeds;
- require the check on protected branches before merge;
- do not make a skipped benchmark or optional runtime manifest job a required check;
- preserve a distinct result for COMPLETE vs PARTIAL/FAILED;
- do not merge the PR0 implementation or alter branch protection in this documentation batch.

Branch protection settings are repository administration changes and require separate owner authorization.

## 11. Proposed job stages

1. Checkout exact commit.
2. Verify repository root, commit and Git tree.
3. Verify required Git modes and blob IDs.
4. Setup exact CPython 3.12.16.
5. Install approved audit-only hashed wheels.
6. Run parser static source inventory in isolated workers.
7. Validate candidate ledger and proof graph.
8. Validate report schema with Draft202012Validator.
9. Run JCS conformance vectors and canonical report digest.
10. Build/verify one archive.
11. Upload complete or diagnostic artifact with explicit status.
12. Set CI conclusion based on report status and upload result.

No application runtime or deployment step is part of this workflow.

## 12. Workflow security test matrix

| Test | Expected outcome |
|---|---|
| PR from fork | read-only token; no secrets |
| pull_request_target accidentally added | policy review blocks |
| action tag instead of SHA | policy/lint failure |
| action SHA from fork | provenance review failure |
| contents: write added | permission review failure |
| id-token: write added | permission review failure |
| optional science-core installed | dependency-scope failure |
| provider/Supabase secret exposed | fatal security failure |
| parser makes network request | policy/code review failure |
| checkout credentials persisted | security review failure |
| submodule/LFS enabled | source-boundary review failure |
| artifact name reused | publication failure |
| retention not specified | workflow contract failure |
| parser returns PARTIAL but job green | CI acceptance failure |
| archive hash mismatch | no upload/success |
| workflow uses moving branch ref | source identity failure |
| workflow path not verified | no workflow edit authorized |

## 13. Current unresolved blockers

1. Exact existing workflow YAML path and current permissions remain unknown.
2. Current workflow action references are tags, and logs show Node 20 deprecation warning.
3. Exact new Node 24-compatible action commit SHAs are not yet selected.
4. GitHub-hosted runner egress is not disabled by default; hard no-network policy requires additional controls.
5. Audit-only lockfile does not exist and dependencies have not been installed.
6. PR0 parser, report schema and tests do not exist.
7. D-01–D-14 remain pending; architecture is not frozen; PR0 remains unauthorized.

## 14. External security references

- GitHub Actions secure use: https://docs.github.com/en/actions/reference/security/secure-use
- Securely using pull_request_target: https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target
- Workflow permissions syntax: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Workflow artifact retention: https://docs.github.com/en/actions/tutorials/store-and-share-data

## 15. Next batch

**Batch 282 — PR0 Required Check Semantics, Merge Gate and CI Evidence Provenance.**

- Define the exact required-check success contract and branch-protection integration boundary.
- Separate source/parser correctness, artifact integrity, workflow execution and repository merge permission.
- Define how skipped, cancelled, neutral, timed-out and rerun jobs affect required status.
- Specify CI run/artifact provenance binding to commit, run ID, attempt, workflow identity and action hashes.
- Documentation-only; no workflow, branch protection, source or deployment changes.

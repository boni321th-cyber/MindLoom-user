# PR0 Host Preflight Evidence Collection, Rootless/Rootful Runtime Decision and CI Runner Suitability Audit — Batch 366

**Document ID:** MINDLOOM-ARCH-371  
**Research batch:** 366  
**Status:** IN_RESEARCH / DRAFT — workflow/runtime audit; no runner probe or workflow edit  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Workflow source evidence:** mindloom-tests.yml SHA `3e0199e343747893346564d20b847d38127bf20b`; engine-dependency-audit.yml SHA `688c8f23cd1b8a0296d63dfbbb82e0487b03f478`  
**Parent:** Documents 360–370

---

## 1. Executive result

The current GitHub Actions workflows already use `ubuntu-latest` for the Python unit-test job, so they have a plausible Linux VM host for a future isolated probe. This is a candidate, not a passed preflight: no host commands, container launches or negative controls were executed in this batch.

GitHub documents that standard hosted runners (except single-CPU `ubuntu-slim`) are newly provisioned VMs and are decommissioned after the job. The current workflow uses `ubuntu-latest`, not `ubuntu-slim`. This is favorable for an ephemeral parent host, but the VM's actual namespaces, cgroup delegation, seccomp, network isolation and telemetry capabilities must still be measured on each runner image. [GitHub-hosted runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners) · [GitHub-hosted runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)

The workflow is **not currently a sandboxed PR0 probe**:
- it checks out the repository and runs tests directly in the runner workspace;
- `actions/checkout@v4` persists the token in local Git configuration by default;
- it installs Python packages from the network;
- it does not create a separate read-only source snapshot or child network namespace;
- the unit job has no explicit job timeout;
- Python `3.12` is a floating patch selection, not a fixed interpreter build.

The recommended future architecture is:
1. GitHub-hosted standard Ubuntu VM as an ephemeral parent, subject to preflight;
2. a parent-controlled immutable source snapshot with `.git` and credentials excluded;
3. a prebuilt, digest-pinned OCI image with all dependencies installed before the child starts;
4. rootless Podman or Docker only if the effective profile passes all required controls;
5. parent-side OS telemetry and independent receipt validation;
6. separate jobs remain isolated from PostgreSQL migration, live Groq benchmark and web-build workflows.

## 2. Actual workflow inventory

### 2.1 `.github/workflows/mindloom-tests.yml`

Pinned file SHA: `3e0199e343747893346564d20b847d38127bf20b`.

| Job | Runner | Work performed | PR0 disposition |
|---|---|---|---|
| `unit-tests` | `ubuntu-latest` | Checkout; setup Python 3.12; install base + science-core + pypdf + httpx; import FastAPI app and assert routes; run `python -m unittest discover -s tests -v` | Candidate parent host; test child must be separately isolated |
| `migration-validation` | `ubuntu-latest` + PostgreSQL 17 service | Starts disposable PostgreSQL, injects PG credentials, executes voice ownership migration and checks FK/index/cascade behavior | Excluded from PR0 unit probe |
| `topic-benchmark` | `ubuntu-latest`, workflow_dispatch only | Downloads prior artifact using GH_TOKEN; requires GROQ_API_KEY; calls Groq across 25 subjects; uploads benchmark report | Excluded; live provider and GitHub API workflow |
| `web-build` | `ubuntu-latest` | Node 22, npm install, Playwright Chromium install, voice/browser tests, Next.js build | Excluded from Python PR0 probe |

Specific unit job observations:
- `runs-on: ubuntu-latest` is a standard runner label, not `ubuntu-slim`.
- `actions/setup-python@v5` requests `python-version: "3.12"`; the selected patch build is not pinned by the workflow file.
- `pip install -r requirements.txt -r requirements-optional/science-core.txt pypdf httpx` downloads/install packages before tests; this must happen outside the no-network child and be replaced by an immutable image/lock for the probe.
- The entrypoint import step loads `api.index` before unit discovery. The PR0 discovery-only mode must capture this as a distinct bootstrap/import phase.
- Unit tests are run directly on the runner workspace; no OCI child, read-only source mount, explicit environment allowlist or network-denial policy appears in the workflow.
- No `timeout-minutes` is declared on `unit-tests`; the PR0 parent must enforce a bounded wall-clock timeout.
- Workflow permissions are `contents: read` and `actions: read`; they are limited permissions but still must not be exposed to the child.

### 2.2 Checkout credential exposure

The workflow uses `actions/checkout@v4` without an explicit `persist-credentials: false`. The action's v4 documentation states that the token is persisted in local Git config and removed by post-job cleanup; the default for `persist-credentials` is true. Therefore, during subsequent workflow steps, the checkout workspace's `.git/config` may contain the workflow token. [actions/checkout v4 README](https://github.com/actions/checkout/blob/main/README.md) · [actions/checkout action.yml](https://github.com/actions/checkout/blob/main/action.yml)

PR0 must not run the test child against that checkout directory. The parent must:
- verify the checked-out commit/tree;
- materialize a separate source-only directory containing tracked files and modes;
- exclude `.git`, `.env`, runner temp, caches and untracked files;
- mount only the separate source directory read-only into the child;
- ensure no token, runner credential file, `GITHUB_TOKEN`, `GH_TOKEN` or runtime socket enters the child environment or mounts.

Setting `persist-credentials: false` would be a useful future workflow hardening change, but it does not replace the separate source snapshot. No workflow change was made.

### 2.3 `.github/workflows/engine-dependency-audit.yml`

Pinned file SHA: `688c8f23cd1b8a0296d63dfbbb82e0487b03f478`.

| Job | Runner/matrix | Behavior | PR0 disposition |
|---|---|---|---|
| `contract-audit` | `ubuntu-latest`, Python 3.12 and 3.13 | Installs base requirements; runs engine dependency inventory script; runs dependency audit regression test; uploads JSON | Separate contract-audit job; can be evaluated as a later deterministic source-audit mode |
| `optional-adapter-smoke` | `ubuntu-latest`; Python 3.12/3.13; science-core, chemistry, language-nlp | Installs optional groups, imports selected modules, runs mapped tests | Separate optional-dependency jobs; must prebuild images and run with network disabled |

The optional smoke matrix explicitly covers:
- science-core: numpy, scipy, sympy, pint, pymunk, z3;
- chemistry: chempy, cantera, rdkit;
- language-nlp: spacy, nltk, rapidfuzz, language_tool_python.

Pip install and package download are not permitted inside the PR0 test child. Optional adapter smoke must use prebuilt, immutable images and separate policy digests for each dependency group.

## 3. GitHub-hosted runner suitability

### 3.1 Standard `ubuntu-latest`

GitHub states that standard hosted runners, other than single-CPU runners, are newly provisioned VMs for each job and decommissioned afterward. The `ubuntu-latest` workflow label is therefore a reasonable candidate for the parent supervisor, provided preflight verifies the actual runner image and kernel features.

However:
- GitHub-hosted runner images are updated regularly; record the exact image release from the workflow job log and do not treat `ubuntu-latest` as a fixed OS image.
- The workflow's `ubuntu-latest` label can change OS generation over time; a future hardened workflow should consider an explicit Ubuntu LTS label and still record the exact image release.
- GitHub-hosted runners require network access for Actions operations. This is acceptable for the parent checkout/image acquisition stage only; the test child must have no network.
- Nested virtualization is not officially supported. PR0 needs a container/OCI child, not a nested VM.
- A standard VM's existence does not prove user namespace, cgroup delegation, seccomp, no-new-privileges or parent tracing support.

### 3.2 `ubuntu-slim`

Do not use `ubuntu-slim` for PR0. GitHub documents it as a container on a shared VM, unprivileged, with operations requiring elevated privileges (mounting, Docker-in-Docker and low-level kernel features) unsupported. It is not suitable for this host-level preflight. [GitHub runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)

### 3.3 Candidate host decision

| Host candidate | Assessment | Gate |
|---|---|---|
| Standard GitHub-hosted `ubuntu-latest` | Preferred first candidate | Must pass all runtime/telemetry preflight checks |
| Explicit `ubuntu-24.04` hosted runner | Better OS-family stability candidate | Still mutable runner image; record image release and preflight |
| GitHub-hosted `ubuntu-slim` | Reject | Unprivileged container and low-level host controls unavailable |
| Dedicated ephemeral self-hosted Linux VM | Strong alternative | Must use ephemeral runner, wipe after job and forward logs securely |
| Persistent self-hosted runner | Reject for untrusted PR0 child | Cross-job persistence/credential exposure |
| Render production service | Reject | Not a dedicated sandbox host |
| Local Windows desktop/PowerShell | Reject for Linux OCI profile | Use remote/dedicated Linux VM only if it passes preflight |

GitHub recommends ephemeral self-hosted runners so one job is assigned to each runner, and recommends forwarding runner logs externally before destroying ephemeral hosts. [GitHub self-hosted runners](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)

## 4. Runtime comparison for this exact profile

### 4.1 Rootless Podman

**Candidate, not approved by name alone.**

Strengths:
- rootless user namespaces and explicit UID/GID mapping;
- per-container network namespace and `--network=none` option;
- read-only rootfs, read-only bind mounts and bounded tmpfs;
- cgroup resource flags where the host delegates required controllers;
- no Docker daemon socket required by the child.

Risks:
- rootless mode may use slirp4netns/pasta for networking unless explicitly disabled;
- controller delegation varies by host/systemd configuration;
- runtime options and defaults must be captured and verified;
- rootless does not imply parent OS telemetry is available.

### 4.2 Rootless Docker

**Candidate, with stricter cgroup preflight.**

Strengths:
- user namespace and UID/GID mapping;
- rootless daemon and container;
- mature CI integration.

Risks:
- Docker documents that cgroup-related resource flags are supported in rootless mode only when cgroup v2 and systemd conditions are satisfied; otherwise flags can be ignored.
- Typically only memory and PID controllers are delegated by default; CPU/cpuset/I/O may need systemd delegation.
- AppArmor and some host-level security features may not be supported in rootless mode.
- Child must never receive `DOCKER_HOST` or the rootless daemon socket.

Therefore a rootless Docker result with `--cpus` specified but no effective cpu controller is FAIL_CONFIG, not PASS. [Docker rootless tips](https://docs.docker.com/engine/security/rootless/tips/)

### 4.3 runc

**Underlying OCI runtime, not the preferred direct user interface.**

Strengths:
- reference OCI runtime implementation;
- config-level namespaces, mounts, capabilities, seccomp, cgroups and LSM integration;
- rootless support when host delegation is configured.

Risks:
- low-level runtime; the parent must manage image/rootfs, bundle, lifecycle, logs, cleanup and event collection;
- rootless cgroup v2 still depends on systemd delegation;
- direct use does not solve the missing parent telemetry problem.

runc documentation describes it as a low-level runtime and recommends a higher-level engine unless a specific use case requires direct use. [runc README](https://github.com/opencontainers/runc)

### 4.4 Decision rule

1. Test rootless Podman on the actual GitHub-hosted standard Ubuntu VM as first candidate.
2. If Podman cannot provide required cgroup controllers or independent telemetry, test rootless Docker.
3. If rootless mode cannot satisfy mandatory limits, consider a dedicated ephemeral Linux VM with a rootful parent runtime only after separate owner/security approval.
4. Do not use privileged mode, shared persistent runner, or host socket inside child.
5. Do not select a runtime until its effective profile passes the same negative controls.

This is a measured selection protocol, not a claim that Podman is universally more secure than Docker.

## 5. Preflight evidence acquisition plan

The host preflight must run before test imports and without executing application code.

### 5.1 Parent-side host evidence

Collect:
- runner OS, kernel release, architecture and image release;
- runtime name/version and immutable binary digest;
- rootless/rootful mode;
- user namespace and subordinate UID/GID mapping state;
- cgroup v2 presence and delegated controller list;
- parent ability to create a child cgroup and read back limits;
- available seccomp actions and architecture;
- parent tracing backend availability and permission;
- LSM availability and active profile;
- runtime network mode and egress enforcement;
- source mount and tmpfs support.

### 5.2 Minimal conformance child

A disposable, no-test child may be launched after parent-side static preflight, but before the test child. It must:
- contain no MindLoom code or credentials;
- execute only a tiny fixed conformance binary/script;
- inspect its own namespace identifiers, mount table, `NoNewPrivs`, `Seccomp`, effective capabilities and cgroup path;
- attempt only the negative controls approved in Batch 363/364;
- write no artifact outside tmpfs;
- be terminated and removed after the parent records results.

This child is a policy conformance probe, not the MindLoom test suite. It still requires owner authorization if it performs runtime operations on a host.

### 5.3 Parent receipt

The preflight report is parent-owned and includes:
- runner image/version and kernel;
- runtime and OCI config digest;
- cgroup controllers available/delegated;
- namespaces active;
- network egress negative-control result;
- seccomp/no-new-privileges/capability results;
- telemetry backend and event coverage;
- all findings and overall GO/NO_GO.

No host-specific credentials, raw token values or personal host labels are recorded.

## 6. Workflow suitability findings

| Finding | Evidence | Impact |
|---|---|---|
| CI001 — no separate sandbox child | Unit workflow executes unittest directly in runner workspace | Current CI is not PR0 isolation |
| CI002 — checkout credential persistence | checkout@v4 defaults persist-credentials to true | Child must not see checkout workspace/.git |
| CI003 — floating Python patch | setup-python requests "3.12" | Interpreter build not exact |
| CI004 — online dependency install | pip install runs before tests | Must move to prebuilt image/parent stage |
| CI005 — no explicit unit job timeout | unit-tests has no timeout-minutes | Parent timeout required |
| CI006 — no child network denial | Workflow does not create isolated network child | Live network not proven blocked |
| CI007 — source write protection absent | No read-only snapshot mount | Source integrity not enforced by workflow |
| CI008 — live migration service separate | PostgreSQL service + PG credentials | Must remain excluded |
| CI009 — live provider benchmark separate | GROQ_API_KEY and GH_TOKEN | Must remain excluded |
| CI010 — web build separate | npm/Playwright/Chromium network installs | Must remain excluded |
| CI011 — optional dependency matrix separate | science/chemistry/NLP groups | Separate prebuilt image and policy |
| CI012 — runner image mutable | ubuntu-latest label | Record actual image release and preflight each job |

These are workflow observations only. No workflow changes were made.

## 7. Future CI integration boundaries

When implementation is separately approved, the intended job topology is:

```text
GitHub-hosted standard Ubuntu VM (parent)
  ├─ checkout/source verification (credentials stay parent-only)
  ├─ materialize tracked source-only snapshot
  ├─ resolve immutable OCI image by digest
  ├─ host/runtime preflight
  ├─ disposable conformance child (no tests)
  ├─ isolated MindLoom test child (no network, no credentials)
  ├─ parent telemetry/receipt verification
  └─ publish parent-owned report artifact
```

Separate workflow jobs remain:
- PostgreSQL migration validation;
- live Groq topic benchmark;
- frontend build/Playwright;
- optional dependency smoke groups.

Do not combine these with the PR0 Python unit probe. The parent can use GitHub network access to fetch the repository and pinned image, but the test child remains offline.

## 8. Acceptance matrix

| Gate | Required evidence | Status in this batch |
|---|---|---|
| Workflow runner identified | Exact workflow source and runner labels | PASS — source inspected |
| GitHub standard runner VM model understood | Official GitHub docs | PASS — documented |
| Actual runner kernel/cgroup/seccomp | Host preflight output | NOT_EVALUATED |
| Rootless Podman effective profile | Runtime conformance receipt | NOT_EVALUATED |
| Rootless Docker effective profile | Runtime conformance receipt | NOT_EVALUATED |
| Parent OS telemetry available | Host trace test | NOT_EVALUATED |
| Source-only snapshot created | Parent materialization evidence | NOT_EVALUATED |
| Checkout token absent from child | Child env/mount/credential path test | NOT_EVALUATED |
| No-network conformance child | NC03/NC04 | NOT_EVALUATED |
| Test child isolated | Full OCI receipt | NOT_EVALUATED |

Overall: **NO_GO / NOT_RUN**. Static workflow inspection does not authorize a host probe or test execution.

## 9. References

1. GitHub-hosted runner lifecycle and image maintenance: https://docs.github.com/en/actions/concepts/runners/github-hosted-runners
2. GitHub-hosted runner reference, ubuntu-slim limitations and VM types: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
3. GitHub ephemeral self-hosted runners: https://docs.github.com/en/actions/reference/runners/self-hosted-runners
4. actions/checkout v4 credential persistence behavior: https://github.com/actions/checkout/blob/main/README.md
5. actions/checkout default `persist-credentials`: https://github.com/actions/checkout/blob/main/action.yml
6. Docker rootless mode and resource limitations: https://docs.docker.com/engine/security/rootless/tips/
7. runc cgroup v2 and controller delegation: https://github.com/opencontainers/runc/blob/main/docs/cgroup-v2.md
8. runc runtime role and threat model: https://github.com/opencontainers/runc

## 10. Next batch

**Batch 367 — PR0 Parent Supervisor Lifecycle, Source Snapshot Materialization and Credential-Separation Protocol.**

- Specify parent supervisor states from source acquisition through artifact publication and cleanup.
- Define tracked-file materialization without .git, checkout credentials, .env or untracked data.
- Define raw blob/mode verification, symlink policy, atomic source snapshot publication and cleanup.
- Specify how the parent keeps GitHub credentials out of the child while still verifying the pinned commit.
- Define cancellation, crash, timeout, cleanup and artifact-integrity behavior.
- Documentation-only; no workflow or runtime changes.

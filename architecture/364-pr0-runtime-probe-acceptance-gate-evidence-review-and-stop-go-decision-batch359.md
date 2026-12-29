# PR0 Runtime Probe Acceptance Gate, Evidence Review Checklist and Stop/Go Decision — Batch 359

**Document ID:** MINDLOOM-ARCH-364  
**Research batch:** 359  
**Status:** IN_RESEARCH / DRAFT — readiness decision; runtime probe NOT AUTHORIZED/NOT RUN  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Related:** Documents 351–358 and supplementary runtime receipt addenda

---

## 1. Executive decision

<badge color="danger">NO-GO — do not run the first runtime probe yet</badge>

The source and interpreter semantics are sufficiently researched to define a probe, but the current workflow does not provide the isolation and reproducibility guarantees required by the Batch 283–284 threat model.

Three newly verified workflow facts are decisive:
1. The unit-test job selects Python 3.12, not an exact patch version. CPython v3.12.16 is the source reference used in this research, not proof that the workflow currently runs that exact patch.
2. The workflow uses actions/checkout@v4 without setting persist-credentials: false. The v4 action persists the workflow token in local Git config by default. The unit-test job's token is read-only, but a child process that can read the checkout's .git/config can still access that credential.
3. The current unit-test job has no explicit network sandbox or job timeout. It installs dependencies from the network before tests; the probe worker must be separately isolated after installation.

A dedicated isolated probe remains possible after these prerequisites are resolved and the owner separately authorizes the runtime execution. This batch does not modify the workflow or run any test/probe.

## 2. Fresh source snapshot preflight

The pinned main commit was fetched through GitHub's Git object API and its recursive tree was independently summarized.

| Measure | Observed |
|---|---:|
| Commit | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 |
| Root tree | 60c7a46e0a10fffacf5b85f347ea25ff51f5c875 |
| Recursive tree truncated | false |
| Tree entries | 226 |
| Blob entries | 208 |
| Python files under tests/test_*.py | 64 |
| Python files under src/ | 64 |
| Python files under src/engines/ | 60 |
| Symlink/gitlink entries | 0 |

This corroborates the earlier full-tree inventory evidence for the same immutable commit/tree. It does not prove a later checkout workspace is clean or that the runtime probe's filesystem matches the Git object snapshot; that must be checked by the future parent process.

## 3. Current workflow evidence

Pinned workflow file:
- path: .github/workflows/mindloom-tests.yml
- blob SHA: 3e0199e343747893346564d20b847d38127bf20b

### 3.1 Unit-test job

Observed:
- runs-on: ubuntu-latest;
- actions/checkout@v4;
- actions/setup-python@v5;
- python-version: "3.12";
- pip install requirements, optional science-core, pypdf and httpx;
- a separate Python process imports api.index and checks required routes;
- another process runs python -m unittest discover -s tests -v;
- workflow permissions are contents: read and actions: read;
- the unit-tests job does not bind GROQ_API_KEY into its environment;
- no explicit unit-tests timeout-minutes is declared;
- no explicit network namespace/firewall restriction is declared.

The API entrypoint import is a separate Python process from the unittest process. It does not prepopulate sys.modules in the later unittest process.

### 3.2 Separate jobs

- migration-validation has a PostgreSQL service and must not be included in the import receipt probe.
- topic-benchmark is a separate workflow_dispatch job and receives GROQ_API_KEY; it runs the live model-aware benchmark and must not be included in the probe.
- The probe scope is only the standard-library unit-test invocation after dependencies are installed.

### 3.3 Python patch version

The setup-python selector "3.12" resolves a Python 3.12 patch build but does not pin the exact patch in the workflow file. The runtime receipt must record:
- sys.version;
- sys.implementation;
- platform and architecture;
- interpreter executable identity;
- runtime build/compiler metadata where available.

A single probe may record the exact runtime it actually used. A reproducibility claim across runs requires either an exact patch/build pin or a comparison that proves the resolved runtime/build is identical. Do not write CPython 3.12.16 into a receipt unless that is the observed runtime.

## 4. Checkout credential exposure

The current workflow uses actions/checkout@v4 with no explicit persist-credentials input.

The actions/checkout v4 documentation states that the auth token is persisted in local Git config by default and that persist-credentials: false opts out. The workflow grants contents: read and actions: read, so the token is least-privilege relative to a write token, but it remains a credential.

Source:
- https://github.com/actions/checkout/tree/releases/v4
- https://github.com/actions/checkout/blob/releases/v4/README.md

Consequences:
- no-secret environment inspection alone is insufficient;
- a child process with access to the checkout's .git/config may read the token;
- network access would create an exfiltration path;
- masking does not protect a token stored in a readable file.

### 4.1 Acceptable mitigation options

Option A — dedicated checkout:
- use a separately approved checkout step for the probe;
- explicitly set persist-credentials: false;
- do not grant write permissions;
- verify no credentials remain in Git config or runner temp paths accessible to the child.

Option B — source-only mount:
- trusted parent resolves and verifies the commit/tree/blob manifest;
- parent materializes a read-only source snapshot without the .git directory;
- child receives only source files, fixed configuration and a per-run output directory;
- commit/tree/blob identities are passed as inert metadata;
- parent retains the GitHub token outside the child boundary.

Option B is preferred for the isolated parser/receipt worker because it separates source bytes from Git credentials. The runtime test suite must be checked for any dependency on .git metadata before this option is selected.

Do not modify actions/checkout configuration without separate implementation approval.

## 5. Network and dependency boundary

The current job installs dependencies from PyPI before the unit-test command. The future probe can be launched after installation, but the child process must not inherit unrestricted network access.

Required:
- all dependency installation completes before the worker starts;
- no pip or package-manager command runs inside the worker;
- worker has no DNS, TCP, UDP, metadata endpoint or local service access;
- no proxy environment variables are inherited;
- no database/provider URLs or credentials are passed;
- worker source mount is read-only;
- output mount is a unique bounded per-run directory;
- parent controls process termination and output collection.

The current workflow does not declare such a network sandbox. A new container/OS isolation mechanism or separate trusted runner setup must be designed and approved.

## 6. Probe readiness matrix

| Gate | Evidence available | Status | Reason |
|---|---|---|---|
| Immutable source commit/tree | Git object API preflight | PASS for pinned snapshot | full tree not truncated |
| Tree special-file policy | recursive tree mode summary | PASS for this snapshot | no symlink/gitlink entries observed |
| Fixed source/test manifest identity | prior manifest work | PARTIAL | checkout workspace still needs pre-run verification |
| CPython import-event semantics | pinned v3.12.16 source/docs | PASS as reference | actual workflow patch not pinned |
| Actual workflow Python build | workflow selector only | BLOCKED | exact runtime not captured |
| TestLoader path semantics | pinned CPython source | PASS as reference | runtime phase snapshots not collected |
| Benchmark module alias candidate | static imports and path code | PARTIAL | same-process object identity unobserved |
| Audit-hook implementation | design only | NOT IMPLEMENTED | no sentinel or callback test |
| TestProgram parity wrapper | design only | NOT IMPLEMENTED | no parity run |
| Event buffer/sequence integrity | design only | NOT IMPLEMENTED | no concurrency/overflow verification |
| Parent receipt verifier | design only | NOT IMPLEMENTED | no schema/digest verifier |
| Read-only source isolation | architecture requirement | BLOCKED | current workflow has normal checkout workspace |
| Git credential isolation | checkout v4 default observed | BLOCKED | token persists in .git/config unless disabled |
| Network isolation | not present in current workflow | BLOCKED | no explicit worker sandbox |
| CPU/memory/time/output limits | no unit job timeout or worker cap | BLOCKED | not configured |
| No provider secret in unit job | workflow source inspection | PASS with caveat | GROQ key is separate job; GitHub token remains |
| Owner authorization for runtime probe | current scope | NOT GRANTED | permission covers research/docs, not execution |

## 7. Stop conditions

The probe must not start if any of the following is true:
- source commit/tree differs from the approved snapshot;
- required source/test path set changes;
- exact runtime identity is unknown;
- child can read .git/config or any checkout credential;
- child can reach network or local services;
- provider/database secrets are present in the child environment or mounted files;
- source mount is writable;
- resource limits are absent or ineffective;
- hook installation sentinel cannot be verified;
- TestProgram wrapper would change discovery arguments or module naming;
- parent receipt verifier is unavailable;
- test discovery errors or suite enumeration are unresolved;
- test suite would invoke the live topic benchmark;
- child output exceeds configured bounds;
- user has not explicitly authorized the runtime execution.

No condition may be waived by labelling the output diagnostic. Diagnostic-only status does not make an unsafe execution acceptable.

## 8. Go criteria for one isolated probe

A single first probe may be considered only after:
1. a separate read-only source snapshot is verified against the pinned Git blob manifest;
2. .git and checkout credentials are absent from the worker view, or a dedicated checkout explicitly disables credential persistence;
3. the exact Python patch/build is captured and the source semantics are checked against it;
4. all dependencies are installed before worker launch;
5. worker network access is disabled and tested;
6. CPU/memory/process/time/output limits are active and verified;
7. no provider/database secrets or live service sockets are available;
8. the hook sentinel and bounded callback are tested in a harmless isolated preflight;
9. TestProgram/TestLoader wrapper arguments match the current workflow exactly;
10. parent receipt schema/digest/result reconciliation is implemented and reviewed;
11. baseline test discovery and instrumented discovery parity plan is approved;
12. explicit owner authorization for the runtime probe is received.

The first probe should be limited to the unit-tests job scope. It must not run the entire workflow, because the workflow also contains migration validation and a separate live Groq benchmark job.

## 9. First-probe runbook after approval

### Preflight
- resolve commit/tree and verify manifest;
- create source-only read-only mount;
- verify no .git or credentials visible;
- record actual Python runtime;
- verify worker network/resource restrictions;
- verify output directory ownership and size cap.

### Baseline
- run the existing unittest CLI in a clean subprocess;
- capture exit code, test IDs/counts and loader errors using an approved reference method;
- do not parse console output as the sole authoritative result.

### Instrumented
- launch the TestProgram-compatible receipt wrapper;
- install hook and verify sentinel;
- capture before/after discovery and execution snapshots;
- execute one returned suite exactly once;
- close capture before serialization;
- write one bounded child receipt.

### Parent verification
- validate schema, source snapshot, sequence, buffer/drop counts, path/module digests, test IDs/results, exit code and artifact digest;
- compare baseline and instrumented test IDs/order/outcome categories;
- classify any mismatch as PARITY_FAILED;
- retain diagnostic evidence without publishing COMPLETE if any required gate fails.

No retry with a larger resource budget is permitted after worker exhaustion.

## 10. Expected evidence outcomes

| Probe outcome | Interpretation | Next action |
|---|---|---|
| Same test IDs/order/outcomes; hook sentinel; valid receipt | parity candidate passes | review alias/path evidence |
| Same tests but audit event coverage partial | test parity passes; import telemetry partial | retain limitations; do not claim complete import graph |
| Both benchmark module keys, same origin, distinct objects | duplicate module identities confirmed | assess whether cleanup/refactor is separately warranted |
| Both keys point to same object | alias keys observed | no duplicate-object finding |
| One key only | alias candidate not realized in this invocation | retain static candidate |
| Path delta without unique mutator evidence | path change observed, caller unresolved | do not attribute source line |
| Test IDs/order differ | wrapper changed discovery semantics | reject wrapper |
| Hook sentinel missing | hook not confirmed | stop telemetry probe |
| Token/network/source isolation fails | security boundary failure | terminate and do not retry |
| Parent receipt mismatch | receipt untrusted | reject and preserve restricted diagnostics |

## 11. New finding codes

- GATE001 — exact runtime patch/build is not recorded.
- GATE002 — source snapshot does not match approved commit/tree/blob manifest.
- GATE003 — checkout credential is visible to the probe child.
- GATE004 — worker network isolation is absent or unverified.
- GATE005 — CPU/memory/time/output bounds are absent or unverified.
- GATE006 — unit-test job scope includes an unrelated live benchmark or database service.
- GATE007 — instrumented discovery differs from the current CLI.
- GATE008 — hook sentinel or event coverage is not confirmed.
- GATE009 — parent receipt verifier is unavailable or fails.
- GATE010 — runtime probe executed without explicit owner authorization.

## 12. Final decision record

**Decision: NO-GO.**

Reason:
- current workflow's Python selector is floating at 3.12;
- actions/checkout@v4 persists a read-only GITHUB_TOKEN in local Git config by default;
- current workflow does not provide an explicit no-network worker boundary;
- no dedicated CPU/memory/time/output isolation is configured for the unit-test job;
- runtime hook, wrapper, parent verifier and parity checks remain design-only;
- no explicit authorization to execute a runtime probe has been granted.

This is not a claim that the existing CI workflow is broken. It is a decision that the current workflow is not yet a sufficiently isolated, reproducible environment for the proposed runtime telemetry experiment.

## 13. Next batch

**Batch 360 — PR0 Runtime Probe Read-Only Source Snapshot, Credential Separation and Sandbox Architecture.**

- Design the parent/child boundary that passes immutable source bytes without exposing .git or checkout credentials.
- Compare dedicated checkout with persist-credentials disabled against source-only materialization.
- Define a no-network worker mechanism and platform-specific resource enforcement.
- Specify how the parent binds runtime receipts to Git commit/tree without giving the worker Git credentials.
- Documentation-only; no workflow, runtime probe, tests, parser, source or infrastructure changes.

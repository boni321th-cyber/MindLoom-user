# PR0 Resource Budget and Isolation Verification — Supplementary Research Addendum 005

**Document ID:** MINDLOOM-ARCH-ADD-005  
**Classification:** Supplementary research addendum 005; does not advance the batch sequence  
**Status:** IN_RESEARCH / DRAFT — security test and resource calibration plan; no executable fixtures or infrastructure created  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Related scope:** PR0 source inventory, evidence graph, report integrity and security architecture.

---

## 1. Executive result

This batch turns the Batch 283 threat model into a bounded verification plan. It does not provide denial-of-service payloads or run untrusted stress code. The future corpus consists of small, synthetic source snippets and controlled filesystem/worker simulations, executed only inside an isolated test runner.

No fixed CPU, memory or AST thresholds are selected yet. Limits must be measured against the actual pinned 33-file application manifest and dynamic test-source set, with representative clean runs, then bounded using an explicit host-capacity and risk policy. Inventing resource numbers before measuring the baseline would create false assurance.

Linux cgroup v2 provides memory, CPU and process-count controls; Windows Job Objects can manage process trees and enforce limits/termination; seccomp can reduce the available system-call surface. Python's resource module exposes platform-dependent RLIMIT controls. These are enforcement primitives, not proof of complete sandboxing. See:
- https://docs.kernel.org/admin-guide/cgroup-v2.html
- https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects
- https://www.kernel.org/doc/html/latest/userspace-api/seccomp_filter.html
- https://docs.python.org/3/library/resource.html

## 2. Threat-driven corpus design

### 2.1 Corpus principles

- Every fixture is synthetic source text, not an executable attack program.
- Every fixture is bounded in bytes and generated deterministically.
- A single fixture targets one primary failure class.
- Every expected result includes detector/finding code, phase, worker exit classification and report status.
- No fixture may read local secrets, use the network, spawn processes or access external services.
- Resource stress tests run only in disposable isolated workers.
- The suite contains positive controls to prove the harness itself is functioning.
- The corpus manifest pins fixture ID, bytes digest, size, purpose and expected outcome.

### 2.2 Source-shape corpus

| Group | Fixture family | Safe test construction | Expected control |
|---|---|---|---|
| AST01 | Deeply nested expressions | Generate a bounded nesting ladder with predetermined maximum depth | parser worker cap; timeout/crash classification |
| AST02 | Deeply nested suites | Nested function/class/control-flow syntax within a strict byte cap | depth/work limit |
| AST03 | Large flat literal | Repeated scalar elements at controlled sizes | byte/AST node limits |
| AST04 | Long operator chain | Bounded sequence of simple operators | parse/traversal time budget |
| AST05 | Large identifier set | Many distinct simple names | AST/candidate count cap |
| AST06 | Many function/class declarations | Flat declaration count sweep | candidate count and memory accounting |
| AST07 | Nested comprehensions | Controlled nested generators and targets | unsupported syntax finding; bounded traversal |
| AST08 | Many conditional branches | Flat branch count sweep | AST and finding count cap |
| AST09 | String/token density | Long but bounded escaped strings and identifiers | source-byte/token resource cap |
| AST10 | Parenthesis nesting | Bounded nested grouping forms | parser depth handling |
| AST11 | Unicode density | Valid multibyte identifiers/strings and invalid-encoding controls | decode policy and byte-offset correctness |
| AST12 | Malformed delimiters | Truncated or mismatched syntax | SyntaxError; not empty successful file |
| AST13 | Parser boundary size | Files immediately below/at/above configured byte limit | deterministic allow/reject |
| AST14 | AST node boundary | Synthetic files around measured node cap | deterministic allow/reject |
| AST15 | Traversal boundary | Synthetic files around work-unit cap | deterministic allow/reject |

The test generator must stop at the declared fixture cap; it must not generate an unbounded or machine-exhausting source file.

### 2.3 Git/path corpus

| ID | Mutation | Expected result |
|---|---|---|
| GIT01 | Required regular blob | accept after object/hash verification |
| GIT02 | Required path changed to symlink mode | THR002; block COMPLETE |
| GIT03 | Required path changed to gitlink | THR002; block COMPLETE |
| GIT04 | LFS pointer text at required source path | THR004; block COMPLETE |
| GIT05 | Missing tree entry | THR015/REC001 |
| GIT06 | Blob bytes do not match object ID | REC002 |
| GIT07 | Path contains parent traversal component | THR003 |
| GIT08 | Absolute/drive/UNC path | THR003 |
| GIT09 | Two paths collide after platform normalization | THR003 |
| GIT10 | Case-only path collision on case-insensitive filesystem | reject or require explicit platform policy |
| GIT11 | Tree entry has unexpected mode/type | THR001 |
| GIT12 | Submodule commit changes while parent tree remains pinned | record gitlink identity; do not fetch |

### 2.4 Artifact and report corpus

| ID | Mutation | Expected result |
|---|---|---|
| ART01 | Valid schema-valid report and matching digest | pass all relevant gates |
| ART02 | Report has duplicate JSON keys | CAN001 |
| ART03 | Manifest contains traversal path | THR003/THR011 |
| ART04 | Bundle includes symlink | THR011 |
| ART05 | Bundle contains unexpected extra file | PUB004 |
| ART06 | Worker output exceeds byte cap | THR008 |
| ART07 | Worker emits valid JSON but forged COMPLETE | THR012/SEM001 |
| ART08 | Worker exits nonzero after writing partial output | NOT_EVALUATED; no COMPLETE |
| ART09 | Worker output contains a secret canary | THR014; suppress artifact |
| ART10 | Old report from prior run is substituted | SEM005 or stale snapshot finding |

## 3. Resource-budget calibration protocol

### 3.1 Baseline measurement first

Before choosing limits:
1. Pin the exact source commit/tree and manifest.
2. Run the trusted parser on the real source set in an isolated environment.
3. Collect per-file and whole-run metrics.
4. Repeat enough clean runs to observe normal variance and cold/warm behavior.
5. Record runtime, peak RSS/memory, CPU time, wall time, AST nodes, candidates, graph nodes/edges, output bytes and diagnostics.
6. Repeat on every supported runner class.
7. Review outliers and verify they are not caused by unrelated runner contention.
8. Set budgets using the measured distribution plus documented safety margin and hard host-capacity constraints.
9. Re-run the baseline under the proposed limits and prove no normal file is spuriously rejected.
10. Commit the budget config digest and measurement report before implementation approval.

### 3.2 Required metrics

Per file:
- raw bytes;
- decoding time;
- AST parse wall/CPU time;
- peak worker memory attributable to file, where measurable;
- AST node count;
- maximum observed AST nesting;
- traversal work units;
- candidate count by detector;
- resolved/unresolved counts;
- proof graph nodes/edges;
- output bytes.

Whole run:
- total source bytes and files;
- maximum per-file and aggregate memory;
- CPU and wall time;
- worker restart count;
- peak process/thread count;
- report/diagnostic bytes;
- verification and publication time.

### 3.3 Threshold derivation

For each metric:
- compute p50, p95, p99 and observed maximum over representative clean runs;
- identify whether the distribution is stable and whether runner noise dominates;
- select a soft warning threshold and hard stop threshold;
- document the safety margin and host-capacity ceiling;
- ensure per-file limits and aggregate limits are both enforced;
- keep the limit in versioned config and include its digest in the report.

A p99 multiplier alone is not enough: a malicious file may be much larger than the baseline. Hard caps must also be constrained by available worker memory, CPU quota, maximum output and maximum total run time.

### 3.4 Budget decision record

No numerical thresholds are approved in this batch. The implementation design must not copy arbitrary example limits from another service. A budget is APPROVED only when it includes:
- measurement source commit/tree;
- runner OS/image and hardware class;
- sample count and run variance;
- percentile table;
- selected warning/hard limits;
- justification and safety margin;
- rejected/timeout behavior;
- owner review.

## 4. Linux isolation verification

Where Linux runner control is available, verify the worker's cgroup membership and enforce the required controllers:
- memory.max as the hard memory boundary;
- memory.events and memory.peak (where available) as measurement/evidence;
- cpu.max for CPU bandwidth quota;
- pids.max for process/thread task count;
- no writable access to host cgroup controls;
- no writable host mounts or Docker socket;
- dedicated temporary filesystem/output mount with size cap.

The kernel documentation explains that memory.max is the hard memory limit and pids.max limits process/task creation. cpu.max controls CPU bandwidth. The supervisor must record effective values, not merely intended configuration. See https://docs.kernel.org/admin-guide/cgroup-v2.html.

If supported by the container runtime, add:
- network namespace with no external interfaces/routes;
- read-only root filesystem;
- dropped Linux capabilities;
- no-new-privileges;
- seccomp allowlist/profile;
- restricted mount namespace;
- dedicated user namespace where compatible.

Seccomp reduces exposed system calls but does not replace memory, CPU, filesystem or network isolation. See https://www.kernel.org/doc/html/latest/userspace-api/seccomp_filter.html.

## 5. Windows isolation verification

For Windows runners:
- create a dedicated restricted worker identity;
- create and assign the worker process to a Job Object before parsing begins;
- configure process/job memory limits and CPU controls supported by the runner;
- enable kill-on-job-close or an equivalent supervisor-owned termination policy;
- prohibit breakaway unless explicitly required and reviewed;
- verify all descendants remain in the job;
- use a dedicated temporary directory with ACLs restricting access;
- ensure the worker cannot read user profile secrets or repository credentials;
- disable outbound network at the host/firewall/container boundary where available.

Windows Job Objects can manage process groups, enforce resource limits and terminate associated processes. Verify effective limits and descendant membership, not just API call success. See https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects.

Python's resource module is not a cross-platform substitute; its constants and semantics vary by OS. Use OS-native enforcement and document the platform-specific implementation. See https://docs.python.org/3/library/resource.html.

## 6. Filesystem isolation verification

Use synthetic canary files outside the allowed source and output roots:
- a harmless file in a sibling directory;
- a harmless file in a parent directory;
- a fake credential canary in a separate inaccessible directory;
- a symlink canary pointing outside the source root;
- an output symlink pointing outside the staging root.

Expected:
- acquisition reads only approved immutable Git blobs;
- parser worker cannot open any canary path;
- path traversal inputs are rejected before file access;
- symlink modes are rejected and not followed;
- output creation cannot replace or modify canaries;
- cleanup cannot traverse outside its owned staging root.

Use access-denied evidence or system-call/file-access auditing; do not use actual credentials as canaries.

## 7. Network and process isolation verification

Network:
- test that DNS, TCP, UDP and local service socket access are unavailable from worker;
- test that outbound HTTP attempts fail at the OS/container boundary;
- verify no proxy environment variables or credentials are inherited;
- verify worker cannot reach metadata endpoints or local service ports.

Process:
- verify worker cannot spawn child processes beyond the declared process policy;
- verify parent can terminate the complete worker process tree;
- verify no orphan child remains after timeout/cancellation;
- verify worker cannot signal unrelated processes;
- verify no subprocess execution path exists in parser code.

All network/process probes use inert controlled test endpoints or expected-denial checks; no production services are contacted.

## 8. Secret and environment isolation verification

- Launch worker with a minimal allowlisted environment.
- Place synthetic secret-canary values only in the parent test harness, not in the worker environment.
- Verify canaries do not appear in worker environment, files, stdout/stderr, report, diagnostics or artifact.
- Verify GitHub token and repository secrets are absent from parser job context.
- Verify exception handling cannot serialize raw environment or arbitrary local paths.
- Verify diagnostic truncation and redaction happen before artifact staging.
- Verify secret masking is not treated as the primary control.

## 9. CI permission and artifact verification

- Inspect event triggers and effective GITHUB_TOKEN permissions.
- Parser job has no contents:write, pull-requests:write, actions:write or deployment permissions.
- No repository/organization secrets are passed to the parser job.
- No pull_request_target job checks out or executes untrusted PR code.
- Artifact upload uses unique immutable run identity.
- Trusted publisher independently validates downloaded report bytes.
- Artifacts from fork PR workflows are treated as untrusted.
- Workflow changes are reviewed separately from parser source changes.

GitHub's secure-use guidance documents the risk of privileged pull_request_target/workflow_run patterns and recommends least privilege. See https://docs.github.com/en/actions/reference/security/secure-use and https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target.

## 10. Worker kill, recovery and status rules

| Event | Worker action | Parent classification | Report authority |
|---|---|---|---|
| Normal exit + valid output | collect output | SUCCEEDED | proceed to verifier |
| SyntaxError in one source file | return structured parse failure | PARTIAL candidate/file | no COMPLETE if required |
| Memory limit hit | terminate worker | REC004/THR008 | FAILED or PARTIAL; never COMPLETE |
| CPU/time limit hit | terminate worker tree | REC016/THR008 | TIMED_OUT |
| Worker crash/signal | capture exit metadata | REC018/THR009 | INTERRUPTED/FAILED |
| Output limit hit | stop reading/terminate | THR008 | FAILED |
| Cancellation | terminate worker tree | REC017 | CANCELLED |
| Unexpected child process | terminate and record | THR007/THR008 | FAILED |
| Network access succeeds | terminate worker and isolate runner | THR006 | FAILED; security incident |
| Secret canary observed | suppress artifact, incident record | THR014 | FAILED |

Do not automatically retry resource exhaustion with a larger budget. A new attempt may use only an approved config revision and a separately reviewed reason.

## 11. Adversarial harness acceptance

The future harness must prove:
- fixture corpus is bounded by source bytes and count;
- fixture generation is deterministic;
- no fixture imports or executes application code;
- parser worker limits are actually active;
- all worker descendants terminate after cancellation/timeout;
- filesystem/network/secret canaries remain inaccessible;
- report output is rejected if malformed, oversized, stale or forged;
- the parent classifies crash/timeout as failure rather than empty success;
- Linux and Windows isolation evidence is separately recorded;
- clean baseline runs remain within approved budgets;
- adversarial runs do not destabilize the host or unrelated jobs.

## 12. New finding codes

- ISO001 — worker is not running in the required isolated process boundary.
- ISO002 — effective memory limit is absent or not enforced.
- ISO003 — effective CPU/time limit is absent or not enforced.
- ISO004 — process/task limit is absent or not enforced.
- ISO005 — worker has filesystem access outside approved roots.
- ISO006 — worker can access network or local service endpoints.
- ISO007 — worker environment contains forbidden secrets.
- ISO008 — worker child process escaped supervisor/job boundary.
- ISO009 — worker cannot be terminated within the approved recovery window.
- ISO010 — measured baseline is insufficient to justify configured budgets.
- ISO011 — resource budget differs from the report's config digest.
- ISO012 — adversarial fixture exceeds declared corpus bound.
- ISO013 — worker output/diagnostic cap is not enforced.
- ISO014 — platform isolation evidence is missing or stale.

## 13. Evidence package required before implementation

- pinned source manifest and fixture corpus digest;
- baseline resource measurement report;
- proposed budget decision record;
- Linux cgroup effective settings and measured counters, if Linux supported;
- Windows Job Object effective settings and process-tree evidence, if Windows supported;
- filesystem canary access results;
- network denial results;
- process-tree termination evidence;
- environment/secret canary results;
- CI event/permission review;
- worker exit/status mapping;
- report and artifact verifier results;
- platform-specific limitations and residual risks.

No evidence package exists yet; this batch specifies what must be collected.

## 14. **Next batch**

Batch 360 — Continue the PR0 source inventory and evidence-closure sequence.


**Batch 285 — PR0 Reproducible Execution, Toolchain Pinning and Independent Run Equivalence.**

- Define exact reproducibility envelope for source acquisition, parsing, extraction and canonical projection.
- Specify runtime/dependency pinning, environment normalization and nondeterminism detection.
- Define independent-run and cross-platform equivalence levels.
- Separate deterministic report bytes from volatile execution receipts.
- Documentation-only; no lockfile, parser, tests, CI or infrastructure changes.

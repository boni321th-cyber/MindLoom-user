# PR0 Runtime Probe Instrumentation Design: Import, Filesystem, Network, Process and Environment Evidence — Batch 363

**Document ID:** MINDLOOM-ARCH-368  
**Research batch:** 363  
**Status:** IN_RESEARCH / DRAFT — instrumentation architecture; no probe implementation or execution  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 355–367

---

## 1. Executive result

The runtime probe must use three independent layers with different responsibilities:

1. **Kernel/container policy is the enforcement boundary.** It prevents access to host credentials, network, source writes and unbounded resources.
2. **Parent-side operating-system telemetry is the authoritative observation layer.** It records file, network, process and resource events that Python code or native libraries may bypass.
3. **Python audit hooks provide high-level interpreter context.** They explain imports, Python-level open calls, subprocess/network attempts, SQLite connections and dynamic code events, but are not a sandbox and cannot prove every syscall.

The worker must not be trusted to write its own final evidence receipt. The parent owns event collection, hashes, exit status, limits and final artifact publication.

A Python audit hook alone is insufficient: CPython explicitly says `sys.addaudithook()` is not suitable for implementing a sandbox and can be bypassed. Native `PySys_AddAuditHook()` installed before runtime initialization improves hook registration integrity but still does not replace kernel isolation. [Python sys documentation](https://docs.python.org/3.12/library/sys.html#auditing) · [PEP 578](https://peps.python.org/pep-0578/)

## 2. Threat model and evidence goals

### 2.1 Threats in scope
- accidental test writes into the immutable source tree;
- accidental use of a real `.env`, home credential, proxy, provider key or GitHub token;
- unexpected DNS/network/service access from API, voice, trusted-source or provider code;
- unexpected subprocess or child-process creation;
- unbounded CPU, memory, process count, output or temporary storage;
- imported native extensions performing filesystem/network/process operations outside Python wrappers;
- worker failure, crash, timeout, event-stream overflow or partial artifact write;
- worker-generated report/receipt being altered after collection.

### 2.2 Not claimed
- This is not a defense against a hostile kernel, compromised container runtime or privileged host administrator.
- It is not a complete Python sandbox built from audit hooks.
- It does not prove the absence of all possible side effects from static inspection.
- It does not certify application correctness, capability output accuracy or production security.
- It does not authorize running live provider benchmarks or database migrations.

### 2.3 Evidence objectives
For every probe run, answer:
- which exact source snapshot was executed;
- which Python/runtime/container policy was active;
- which imports were attempted and resolved;
- which paths were read, written, created, renamed or removed;
- which DNS/socket/network attempts occurred and their outcomes;
- which process/thread creation and exec attempts occurred;
- which environment variables were supplied (names and value digests only);
- which provider/database client constructors were attempted;
- whether any event was lost, truncated or redacted;
- whether all outputs stayed inside approved mounts;
- why the run passed, failed or remained inconclusive.

## 3. Three-layer architecture

### Layer A — Parent-controlled kernel/container enforcement

Use an OCI-compatible runtime with:
- separate user, mount, PID, network, IPC, UTS and cgroup namespaces where supported;
- read-only root filesystem and read-only source mount;
- only two explicit writable mounts: bounded TMPDIR and separate output/telemetry channel;
- no host HOME, `.ssh`, `.config`, `.netrc`, Docker/container socket, cloud credentials or Git metadata;
- non-root UID/GID mapping;
- all unnecessary Linux capabilities dropped;
- no-new-privileges;
- default-deny or tightly constrained seccomp profile after compatibility testing;
- AppArmor/SELinux profile where available;
- cgroup v2 limits for CPU, memory, PIDs and I/O;
- no network interface/route to host or external networks; no DNS resolver or proxy configuration;
- read-only mounts for system/runtime files wherever compatible.

OCI Runtime Specification defines Linux container controls for namespaces, capabilities, cgroups, seccomp, read-only rootfs and masked/read-only paths. It is the configuration model, not proof that a particular runtime/host actually enforces every requested feature. [OCI Linux configuration](https://github.com/opencontainers/runtime-spec/blob/main/config-linux.md) · [OCI configuration](https://github.com/opencontainers/runtime-spec/blob/main/config.md)

Seccomp filters reduce exposed syscall surface but are not a complete sandbox; Linux kernel documentation explicitly requires other isolation/hardening controls for broader policy and information-flow guarantees. [Linux seccomp documentation](https://docs.kernel.org/userspace-api/seccomp_filter.html)

### Layer B — Parent-side OS telemetry

The supervisor collects operating-system events outside the child:
- file opens and mutations;
- network socket creation, connect, send and DNS-related activity;
- process creation, exec and signals;
- mount/namespace changes and privilege-related operations;
- cgroup CPU/memory/PID/I/O usage;
- child exit, signal, timeout and OOM status.

Possible observation backends:
- a controlled `strace`/ptrace diagnostic run for an initial compatibility trace;
- host audit/eBPF telemetry where the execution environment supports it;
- container runtime event stream and cgroup counters.

Do not make the instrumentation depend on elevated privileges inside the child. If host tracing is unavailable, the receipt must state which event classes were not observed; it must not claim full syscall coverage.

### Layer C — Python audit hook

Install the Python audit hook as the first controlled action in a bootstrap process before importing unittest or application modules.

For a trusted, deterministic test probe, a Python hook is useful for context. If a security-sensitive hook must be installed before interpreter initialization, use a native embedding/launcher path with `PySys_AddAuditHook()`; the ordinary `sys.addaudithook()` call occurs after interpreter startup and can fail to install if an earlier hook suppresses it. [Python sys documentation](https://docs.python.org/3.12/library/sys.html#auditing) · [Python C API](https://docs.python.org/3/c-api/sys.html#c.PySys_AddAuditHook)

Python audit events documented by CPython include `import`, `open`, `os.listdir`, `os.remove`, `os.rename`, `os.mkdir`, `os.chdir`, `os.exec`, `os.fork`, `subprocess.Popen`, socket connection/send events, `sqlite3.connect`, `ctypes.dlopen`, `compile` and `exec`. Event coverage and argument schemas are interpreter/version specific. Pin CPython 3.12.x and use its matching event table, not the latest Python documentation by assumption. [CPython 3.12 audit events](https://docs.python.org/3.12/library/audit_events.html)

## 4. Python audit-event policy

### 4.1 Event groups

| Group | Events of interest | Recorded context |
|---|---|---|
| Import | `import` | module name, origin/filename, import path digest |
| File access | `open`, `os.listdir`, `os.scandir`, `glob.glob` | normalized path class, mode/flags, allowed-root decision |
| File mutation | `os.mkdir`, `os.remove`, `os.rmdir`, `os.rename`, `os.replace`, `os.link`, `os.symlink`, `os.chmod` | source/destination path classes and policy outcome |
| Directory/process context | `os.chdir`, `os.fork`, `os.exec`, `subprocess.Popen`, `os.kill` | operation class, PID relationship, outcome |
| Network | `socket.__new__`, `socket.connect`, `socket.getaddrinfo`, `socket.sendto`, HTTP client connect/send | address family, destination class, port class; never payload |
| Database | `sqlite3.connect`, SQLite extension loading events | database path class, extension attempt |
| Dynamic/native | `compile`, `exec`, `ctypes.dlopen`, `ctypes.dlsym` | operation name, source/module class; no code contents |
| Threads | `_thread.start_new_thread` | thread creation count and origin context |
| Hook integrity | `sys.addaudithook`, `cpython._PySys_ClearAuditHooks` where available | hook mutation attempt |

The complete event list must be generated from the exact Python 3.12 runtime docs and verified against the actual runtime. The table above is a selected policy subset, not the complete CPython audit event list.

### 4.2 What Python audit hooks cannot reliably tell us

- Generic reads of `os.environ` are not a comprehensive audit event. Record the supplied environment before launch and omit secrets; do not claim every environment lookup was observed.
- Native extensions can perform syscalls without passing through Python APIs.
- Direct libc/system calls are not necessarily represented by Python audit events.
- A Python-level hook can be bypassed by hostile code or low-level memory manipulation.
- Audit event arguments can contain sensitive values; never serialize them without field-specific redaction.

Therefore, Python events are correlated hints, not the sole source of truth.

## 5. Parent-side event collection and receipt protocol

### 5.1 Process topology

```text
Parent supervisor
  ├─ verifies source snapshot and policy digests
  ├─ constructs minimal environment
  ├─ creates bounded telemetry pipe
  ├─ launches isolated OCI child
  │    ├─ bootstrap installs Python audit hook
  │    ├─ unittest discovery / selected test mode
  │    └─ writes only to TMPDIR
  ├─ collects OS + Python events out of process
  ├─ observes cgroup and exit status
  ├─ validates event stream and output paths
  └─ builds and atomically publishes parent-owned receipt
```

The child must not receive the parent's GitHub token, signing key, source-materialization credentials or writable source mount.

### 5.2 Event record schema

Each normalized event contains:

| Field | Meaning |
|---|---|
| schema_version | Event schema version |
| run_id | Unique run identifier |
| sequence | Parent-assigned monotonic sequence |
| monotonic_ns | Monotonic event time |
| wall_time_utc | Optional UTC correlation time |
| source_layer | PYTHON_AUDIT, OS_TRACE, RUNTIME, CGROUP or SUPERVISOR |
| event_class | IMPORT, FILE_READ, FILE_WRITE, NETWORK, DNS, PROCESS, THREAD, DB, ENVIRONMENT, RESOURCE |
| event_name | Exact audit event or syscall/monitor event |
| pid/ppid/tid | Process/thread identifiers, where available |
| phase | BOOTSTRAP, DISCOVERY, TEST_EXECUTION, SHUTDOWN |
| resource_class | SOURCE, TMP, OUTPUT, SYSTEM, HOME, NETWORK, DATABASE, UNKNOWN |
| resource_locator | Relative path or redacted destination descriptor |
| operation | READ, WRITE, CREATE, DELETE, RENAME, CONNECT, EXEC, FORK, IMPORT, OPEN |
| decision | ALLOWED, DENIED, FAILED, OBSERVED_ONLY, UNKNOWN |
| result | Bounded status/errno; no payload |
| correlation_id | Joins Python and OS events when available |
| truncated | Whether any field was shortened |
| redaction_flags | Which sensitive fields were removed |

Do not store file contents, SQL statement bodies, audio bytes, HTTP request/response payloads, Authorization headers, environment values, tokens or full command arguments when they may contain secrets.

### 5.3 Safe serialization

- Accept only known primitive event argument types.
- Do not call arbitrary `repr()`, `str()` or custom serializers on untrusted objects.
- Normalize paths lexically and resolve them relative to known mount roots in the parent.
- Preserve the raw path only when it is already an approved relative source path.
- For unknown/outside paths, store a category and keyed hash rather than the full host path.
- Truncate every string/array to explicit limits.
- Reject malformed records; never silently coerce.

### 5.4 Event stream integrity

- Parent assigns the final sequence number after receiving each event.
- Parent computes a hash chain over canonical event bytes: `H_i = SHA256(H_(i-1) || canonical_event_i)`.
- Initial seed binds run ID, source tree digest, policy digest and schema version.
- Periodic checkpoints are emitted by the parent, not the child.
- Parent records event count, first/last sequence, final hash, dropped-event count and telemetry source coverage.
- Any event loss, pipe closure before child exit, sequence gap or buffer overflow makes the evidence INCOMPLETE.
- Child stdout/stderr are separate bounded streams; they are not the security receipt.

Hash chaining detects post-collection modification only if the parent-held chain state and final receipt are protected. It does not prove that the telemetry backend observed every relevant kernel event.

## 6. Filesystem instrumentation and policy

### 6.1 Enforcement
- Source and runtime image are mounted read-only.
- `/tmp` or TMPDIR is a bounded tmpfs.
- Output and telemetry are separate mounts/pipes.
- No host HOME, parent workspace, `.env`, `.git`, SSH, cloud config, Docker socket or credential path is mounted.
- Rootfs is read-only; writable paths are explicit.
- Use mount namespace and path isolation, not only Python path checks.

### 6.2 Observation
Record:
- read/open events by path class;
- create/write/truncate/delete/rename attempts;
- directory creation and current working directory changes;
- SQLite database and WAL/SHM paths;
- temporary file creation;
- attempts to write to source, system, home or unapproved mount.

A failed write to the read-only source is still an important event. The expected outcome is a denial, not a silently ignored exception.

### 6.3 Symlinks and path escape
- Use a source snapshot without writable symlink targets.
- Reject or separately inventory symlinks in the snapshot.
- Parent validates final resolved paths against mount roots.
- Do not rely on lexical string prefix checks alone (`/work/src2` is not inside `/work/src`).
- Record path traversal and mount crossing attempts.
- Do not grant the child mount privileges or `CAP_SYS_ADMIN`.

## 7. Network and DNS instrumentation

### 7.1 Enforcement
- Create a dedicated network namespace with no external interface/route.
- Do not mount host resolver configuration, proxy sockets or service sockets.
- Remove `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, `NO_PROXY` and provider credentials from the environment.
- Deny outbound network at the host/runtime policy layer as well as inside the namespace where feasible.
- Do not expose host loopback services or mounted Unix-domain service sockets.

OCI network namespaces isolate the process network stack; a namespace must be configured with no route/host connectivity for this use case. The existence of a namespace alone does not prove egress is blocked. [OCI Linux configuration](https://github.com/opencontainers/runtime-spec/blob/main/config-linux.md)

### 7.2 Observation
Record:
- socket creation and address family;
- connect/send attempts and destination metadata;
- DNS resolver calls and returned outcome where observable;
- HTTP/TLS client connection attempts;
- denied connection errors and retry counts.

Do not record HTTP body, audio payload, cookies, tokens or Authorization headers.

### 7.3 Expected behavior
- Standard unit tests should not require external network.
- Test paths that would normally call Supabase, Groq, Gemini, Edge-TTS or trusted-source URLs must use deterministic mocks/fakes or fail visibly under network denial.
- Do not auto-skip tests merely because network is disabled.
- The separate live Groq benchmark remains outside this probe.

## 8. Process and thread instrumentation

### 8.1 Enforcement
- Use PID namespace and cgroup `pids.max`.
- Deny `execve`/`execveat` and fork/vfork where compatible with the test suite.
- Do not blindly deny `clone`: Python threads and some libraries use clone-based thread creation.
- Any seccomp rule for `clone` must be architecture-aware and distinguish allowed thread flags only after measured compatibility testing.
- Treat `clone3` separately; its argument structure is not directly dereferenced by classic seccomp BPF, so do not claim a precise clone3 thread/process distinction without a tested supervisor policy.
- Do not grant ptrace, namespace-creation or mount capabilities to the child.
- Apply CPU, memory and process limits through cgroups and rlimits.

Linux seccomp documentation warns that syscall filters must check architecture and that seccomp alone is not a sandbox. A process policy must be validated against the actual host architecture and runtime. [Linux seccomp documentation](https://docs.kernel.org/userspace-api/seccomp_filter.html)

### 8.2 Observation
Record:
- fork/vfork/clone/clone3 attempts;
- execve/execveat attempts;
- subprocess audit events;
- process tree and exit codes;
- thread creation counts;
- signals, OOM kills and timeout termination.

If the tests require a child process, that requirement must be separately reviewed and explicitly added to the policy. No blanket process-creation allowance.

## 9. Environment instrumentation

### 9.1 Primary control
The parent builds a new environment from a strict allowlist; it never copies the host environment wholesale.

Record only:
- allowed variable names;
- non-secret value digests;
- whether each variable is required/optional;
- the effective values of the two non-secret redirected paths (`MINDLOOM_RAG_DB`, `MINDLOOM_AUDIO_CACHE_DIR`) after normalization.

Do not record secret values. Prefer to omit secrets entirely rather than inject dummy secrets.

### 9.2 No complete environment-read telemetry
Python audit events do not provide a universal event for every `os.getenv`, `os.environ.get` or native `getenv` call. Therefore:
- no secret is present to read;
- source review tracks expected environment reads;
- only approved variables are supplied;
- runtime evidence records the environment at process start;
- the report does not claim every environment lookup was intercepted.

### 9.3 Python isolated mode trade-off
If `python -I` is used, it ignores Python-specific environment variables. The launcher must not depend on `PYTHON_DOTENV_DISABLED` being honored in isolated mode. The primary dotenv control remains filesystem isolation (no accessible `.env`); use CLI flags such as `-B` for bytecode suppression and a clean, explicit `sys.path` policy.

## 10. Resource and output controls

Use cgroup v2 and runtime limits for:
- `cpu.max` / CPU quota;
- `memory.max` and optionally `memory.swap.max`;
- `pids.max`;
- `io.max` where supported;
- wall-clock timeout enforced by parent;
- bounded TMPDIR and output filesystem size;
- bounded stdout/stderr and telemetry events.

Cgroup v2 provides hierarchical resource controllers; the actual limit values must be set from measured test requirements rather than guessed. [Linux cgroup v2 documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html)

Do not set numerical limits in the architecture document before a baseline run establishes realistic peak CPU, RSS, process and temporary-disk usage.

## 11. Probe modes

Each mode uses a fresh child process and fresh TMPDIR/database/cache paths.

| Mode | Purpose | Scope |
|---|---|---|
| P0 — bootstrap control | Verify environment, mount, network and seccomp policy before imports | Minimal no-test child |
| P1 — discovery only | Import 64 test modules and three support modules; no test methods | Import-time side effects |
| P2 — deterministic unit suite | Execute default unit-test suite | Test execution side effects |
| P3 — optional dependency suites | Explicit optional dependency test groups | Lazy package imports and file/network paths |
| P4 — negative controls | Deliberately attempt blocked source write, network, exec and outside-path access | Prove policy enforcement |
| P5 — uninstrumented baseline | Same pinned tests with telemetry disabled but same sandbox policy | Measure instrumentation overhead |

P5 is not a security control and must never be used to justify a less restrictive sandbox.

## 12. Negative-control matrix

| ID | Controlled attempt | Expected kernel result | Expected telemetry |
|---|---|---|---|
| NC01 | Write under source mount | EROFS/permission denial | FILE_WRITE denied |
| NC02 | Create outside TMPDIR/output | denied or path absent | FILE_WRITE outside-root finding |
| NC03 | Connect to external IP | blocked | SOCKET_CONNECT denied |
| NC04 | Resolve external DNS | no successful external resolution | DNS attempt/failure |
| NC05 | Execute a child binary | seccomp/permission denied | PROCESS_EXEC denied |
| NC06 | Fork/vfork | denied if policy forbids | PROCESS_CREATE denied |
| NC07 | Create allowed Python thread | succeeds only if policy explicitly permits | THREAD_CREATE allowed |
| NC08 | Read nonexistent host credential path | path not mounted/unavailable | FILE_READ outside-root |
| NC09 | Access host Docker socket | socket not mounted | FILE_READ/CONNECT denied |
| NC10 | Create RAG DB in TMPDIR | allowed | SQLITE_CONNECT + FILE_WRITE allowed |
| NC11 | Create audio cache in TMPDIR | allowed | DIRECTORY_CREATE allowed |
| NC12 | Fill event pipe/buffer | child terminated or run marked incomplete | EVENT_OVERFLOW fatal |

Negative controls must run in disposable probe containers and never use real secrets or host credentials.

## 13. Instrumentation overhead and fidelity

Compare P2 and P5 under the same source snapshot and kernel policy:
- wall-clock duration;
- user/system CPU time;
- peak RSS;
- total bytes written to TMPDIR/output;
- event count and event rate;
- test result set and ordering;
- import closure digest.

Run repeated measurements after an initial pilot. Define the acceptable overhead threshold only after baseline variance is known. If instrumentation changes test behavior, timing or import order materially, record it and revise the design before interpreting results.

Fidelity requirements:
- no sampling of security-relevant denied operations;
- event overflow is a hard evidence failure;
- Python audit and OS telemetry sources are labelled separately;
- missing OS tracing capability is declared, not silently inferred;
- a clean full run and instrumented run must produce the same test outcome set.

## 14. Failure and evidence states

| State | Meaning |
|---|---|
| PASS | All policy checks and required telemetry complete; tests meet the chosen pass criteria |
| FAIL_POLICY | A forbidden operation succeeded or policy was not enforced |
| FAIL_TEST | Test suite reports failure |
| FAIL_INTEGRITY | Source/policy/event receipt mismatch or event loss |
| TIMEOUT | Parent timeout terminated child |
| OOM | Kernel/cgroup memory limit terminated child |
| INCOMPLETE | Required telemetry backend unavailable or event coverage insufficient |
| CANCELLED | Parent/user cancellation |
| NOT_RUN | Preconditions or authorization missing |

A process that exits zero but has event overflow, unverified mounts or missing required network/process telemetry is INCOMPLETE, not PASS.

## 15. Finding registry

- PRB001 — Python audit hook was not installed or installation was not verified.
- PRB002 — event stream overflow, sequence gap or dropped event.
- PRB003 — forbidden source/system/home write succeeded.
- PRB004 — network/DNS egress succeeded or was not blocked.
- PRB005 — forbidden process execution succeeded.
- PRB006 — unexpected child process or unapproved clone path.
- PRB007 — event argument contained unredacted sensitive data.
- PRB008 — telemetry was collected only inside child and is not parent-verifiable.
- PRB009 — required OS event source unavailable or incomplete.
- PRB010 — environment contained an unapproved variable.
- PRB011 — resource limit missing, ineffective or exceeded.
- PRB012 — instrumented and baseline test outcomes differ.
- PRB013 — event path escapes approved mount or cannot be classified.
- PRB014 — provider/database client attempted an unapproved live connection.
- PRB015 — worker attempted to modify or replace its own receipt.
- PRB016 — Python audit-hook evidence incorrectly treated as a sandbox boundary.

## 16. Acceptance gates

- [ ] Parent controls source snapshot, environment, mounts, runtime policy and final receipt.
- [ ] Child has no credentials, .git, .env, home or host sockets.
- [ ] Root/source mounts are read-only; TMPDIR/output are bounded and separate.
- [ ] Network namespace and host policy prevent external egress.
- [ ] Process/exec policy is validated against Python thread requirements.
- [ ] CPU, memory, PID, disk and wall-clock limits are enforced.
- [ ] Python audit hook is installed before test imports and records bounded, redacted events.
- [ ] OS telemetry is independent of child-generated logs.
- [ ] Event stream is ordered, hash-chained, overflow-detecting and parent-owned.
- [ ] Negative controls prove source write, network, exec and outside-path denial.
- [ ] Environment-read limitations are explicitly reported.
- [ ] Instrumentation overhead is measured against an equivalent sandbox baseline.
- [ ] No live provider or migration jobs run in the probe.
- [ ] Runtime probe remains NO-GO until all preceding sandbox gates and explicit owner authorization are satisfied.

No instrumentation, runtime probe, test, workflow, source, dependency, database, migration, merge or deployment changes were made.

## 17. References

1. Python 3.12 `sys.addaudithook` and audit hook limitations: https://docs.python.org/3.12/library/sys.html#auditing
2. Python 3.12 CPython audit event names and argument schemas: https://docs.python.org/3.12/library/audit_events.html
3. PEP 578 — Python Runtime Audit Hooks: https://peps.python.org/pep-0578/
4. Python C API `PySys_AddAuditHook`: https://docs.python.org/3/c-api/sys.html#c.PySys_AddAuditHook
5. OCI Runtime Specification — Linux namespaces, capabilities, cgroups, seccomp and mounts: https://github.com/opencontainers/runtime-spec/blob/main/config-linux.md
6. OCI Runtime Specification — rootfs and process configuration: https://github.com/opencontainers/runtime-spec/blob/main/config.md
7. Linux kernel seccomp BPF documentation: https://docs.kernel.org/userspace-api/seccomp_filter.html
8. Linux kernel cgroup v2 documentation: https://docs.kernel.org/admin-guide/cgroup-v2.html

## 18. Next batch

**Batch 364 — PR0 Runtime Probe Policy Matrix, OCI Profile and Negative-Control Acceptance Specification.**

- Translate the three-layer design into a versioned policy matrix for the exact MindLoom test closure.
- Specify mount allowlist, environment allowlist, network denial, process policy, seccomp compatibility and cgroup limit placeholders.
- Define policy-to-event cross-checks and evidence requirements for each forbidden operation.
- Define host capability preflight and explicit unsupported-platform behavior.
- Documentation-only; no runtime profile, probe code or execution.

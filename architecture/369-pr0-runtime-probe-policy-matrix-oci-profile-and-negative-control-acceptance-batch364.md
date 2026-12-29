# PR0 Runtime Probe Policy Matrix, OCI Profile and Negative-Control Acceptance Specification — Batch 364

**Document ID:** MINDLOOM-ARCH-369  
**Research batch:** 364  
**Status:** IN_RESEARCH / DRAFT — policy specification only; no OCI profile or runtime execution  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 360–368

---

## 1. Executive decision

This batch converts the previous sandbox and instrumentation designs into a concrete policy matrix for MindLoom's 64-test-module plus three-support-module Python suite.

The initial probe profile is:

- full tracked repository snapshot, no `.git`, no `.env`, no untracked workspace files;
- source and runtime image read-only;
- only bounded TMPDIR writable inside the child;
- RAG SQLite and audio cache redirected to unique TMPDIR paths before Python starts;
- clean environment allowlist; no GitHub, Groq, Gemini, Supabase, PostgreSQL, cloud or developer credentials;
- no external network/DNS; no host sockets or proxy;
- no live migration or topic benchmark;
- Python launched isolated with `-I -B`, then the bootstrap explicitly inserts only the verified repository root into `sys.path`;
- OCI namespace/capability/seccomp/cgroup policy enforced by the parent runtime;
- Python audit and OS telemetry collected by the parent; event loss means INCOMPLETE.

The policy is intentionally not a ready-to-run OCI JSON profile. Host support, dependency closure, resource limits and syscall compatibility must be measured before implementation. Any missing mandatory isolation feature is NO-GO; do not fall back to unsandboxed `python -m unittest`.

## 2. Exact test behavior that drives the policy

### 2.1 Full source snapshot is required

The 64 tests and three support modules read source modules and root-level manifests. `test_optional_library_manifests.py` reads `requirements.txt`, `render.yaml` and optional dependency manifests. `scripts/audit_engine_dependencies.py` reads source files and test modules relative to the repository root. The snapshot must include the complete tracked tree, not only `.py` files.

Exclude:
- `.git/`;
- the exact `.env` file and any secret-bearing `.env.*` files; the pinned baseline's tracked `.env.example` is included only after its blank credential fields/public URL are reviewed and approved;
- untracked local build artifacts, caches, virtual environments and generated reports;
- user home, credentials, SSH, cloud configuration and host sockets.

### 2.2 RAG database is a required writable temp path

`test_subject_engine_batch.py` routes `domain_query` through all 25 subject engines. Some calls exercise the shared RAG database; other tests route through source-grounded engines without replacing the shared store. `SourceGroundedSubjectEngine._search_knowledge` creates `RAGKnowledgeBase()` when it reaches shared retrieval.

`RAGKnowledgeBase.__init__`:
- uses module-level `DEFAULT_DB`;
- creates the parent directory;
- initializes SQLite tables and FTS structures.

`DEFAULT_DB` captures `MINDLOOM_RAG_DB` at module import. Therefore set the variable before Python starts:
- `MINDLOOM_RAG_DB=/tmp/mindloom-probe/rag.sqlite3`.

Never rely on a later `patch.dict(os.environ)` to change an already-imported module constant.

### 2.3 Voice cache is isolated

Direct VoiceEngine tests generally pass temporary directories. API voice-engine factory reads `MINDLOOM_AUDIO_CACHE_DIR` and VoiceEngine construction creates the directory. Set a process-level path:
- `MINDLOOM_AUDIO_CACHE_DIR=/tmp/mindloom-probe/audio`.

Provider synthesis remains blocked or mocked. A writable cache does not imply provider network access is allowed.

### 2.4 Graph/scientific dependencies are not entirely optional for the default suite

The default suite includes:
- `test_engine_execution.py`, which imports `graph_lesson` and executes a graph function;
- `test_engine_registry.py`, which executes the graph engine;
- symbolic math tests;
- statistics distribution/hypothesis paths.

`graph_lesson.py` and `graph_spec.py` import NumPy and SymPy at module scope. The `src.ai_engine` module also attempts to import `graph_spec` at import time, but catches failures and sets its graph cleaner to None. Statistics handlers import SciPy lazily.

Thus the deterministic full-suite image needs a deliberately pinned test dependency set that includes at least the required NumPy, SymPy and SciPy versions. The base `requirements.txt` alone does not express the full graph/scientific test closure. Do not install every optional library group indiscriminately; RDKit, ChemPy, Cantera, spaCy, pyBKT, River, OCR and document extras should be separate optional suites unless a specific default test requires them.

The source manifests contain version ranges, not a complete immutable environment lock. A release-grade image must be pinned by image digest and package artifact hashes before execution.

## 3. Policy identity and profile versioning

Every profile is a versioned immutable object:

| Field | Requirement |
|---|---|
| profile_id | `mindloom-pr0-unit-tests-linux-v1` |
| policy_version | SemVer-like version, increment on any behavior change |
| source_commit | Exact 40-character commit SHA |
| source_tree | Exact Git tree SHA |
| source_manifest_digest | Digest of path/mode/blob inventory |
| runtime_image_digest | Immutable OCI image digest |
| python_runtime | Exact CPython version/build/ABI |
| dependency_lock_digest | Hash of resolved package lock and wheel hashes |
| environment_policy_digest | Hash of allowed names and non-secret value digests |
| mount_policy_digest | Hash of mount table and read/write modes |
| network_policy_digest | Hash of namespace/firewall/DNS policy |
| seccomp_policy_digest | Hash of architecture-specific syscall profile |
| resource_policy_digest | Hash of cgroup/rlimit/timeout settings |
| telemetry_policy_digest | Hash of event schema, redaction and source coverage |
| negative_control_version | Version of NC01–NC12 expectations |

A changed source commit or policy digest produces a new run identity. Do not mutate a profile in place.

## 4. Mount and filesystem allowlist

| Path in child | Access | Purpose | Restrictions |
|---|---|---|---|
| `/` rootfs | Read-only | Pinned OS/runtime/dependency image | No host bind mounts; no package installation |
| `/workspace/repo` | Read-only | Complete tracked MindLoom snapshot | No `.git`, `.env`, symlink escape or untracked artifacts |
| Python/runtime site-packages | Read-only | Preinstalled pinned dependencies | No user site; no pip/cache write |
| `/tmp` | Read-write bounded tmpfs | Test temporary files, SQLite and audio cache | Size/inode limits measured before release |
| `/tmp/mindloom-probe` | Read-write within TMPDIR | Dedicated RAG DB/audio directories | Fresh per run; no reuse across runs |
| `/dev` | Minimal runtime devices | Python/runtime requirements | No privileged device nodes |
| `/proc` | PID-namespace scoped, restricted | Runtime introspection | Hide sensitive host paths; no host PID view |
| `/sys` | Masked or minimal read-only | Only if runtime needs it | No writable host sysfs |
| `/run` | Absent or empty private tmpfs | Runtime compatibility | No host sockets, container socket or service credentials |
| `/out` | Not mounted in initial probe | Parent owns receipt and artifacts | Child cannot rewrite final evidence |
| Host HOME/SSH/cloud/.config | Not mounted | No credentials | Any visibility is a policy failure |
| Host workspace/.git/.env | Not mounted | Source isolation | Any visibility is a policy failure |
| Host Docker/container socket | Not mounted | Prevent container escape/control | Any visibility is a policy failure |

Use mount namespace and read-only mounts as enforcement. Python audit events are supplementary telemetry.

Symlink inventory must be part of the source snapshot. A symlink target outside `/workspace/repo` is rejected unless separately reviewed and included in the snapshot contract.

## 5. Environment allowlist

The parent constructs a fresh environment. It must not copy the host process environment and then remove a few known secrets.

| Variable | Policy | Reason |
|---|---|---|
| `PATH` | Fixed absolute runtime paths only | Deterministic executables |
| `HOME` | `/tmp/empty-home` | No user config/credentials |
| `TMPDIR` | `/tmp` | Bounded temporary storage |
| `LANG` / `LC_ALL` | Fixed UTF-8 locale | Stable text behavior |
| `TZ` | `UTC` | Stable time interpretation |
| `MINDLOOM_RAG_DB` | `/tmp/mindloom-probe/rag.sqlite3` | Pre-import RAG path capture |
| `MINDLOOM_AUDIO_CACHE_DIR` | `/tmp/mindloom-probe/audio` | Voice cache isolation |
| `MINDLOOM_ALLOWED_ORIGINS` | Fixed local test origin or empty | API CORS value read at import |
| `PYTHON* ` | Omit | Avoid inherited interpreter configuration |
| `GROQ_API_KEY` | Omit | No live AI provider |
| `GOOGLE_CLOUD_PROJECT` / Gemini credentials | Omit | No live TTS provider |
| `SUPABASE_*` / `NEXT_PUBLIC_SUPABASE_*` | Omit | No live backend |
| `DATABASE_URL` / PostgreSQL credentials | Omit | Migration job excluded |
| `GITHUB_TOKEN` / Actions tokens | Omit | Child has no repository credentials |
| Proxy variables | Omit | No proxy route |
| `SSH_AUTH_SOCK`, cloud credential paths | Omit | No host identity forwarding |
| Developer `PYTHONPATH`, user-site settings | Omit | No import path injection |

The table intentionally omits `PYTHON_DOTENV_DISABLED`. If `-I` is used, Python ignores all `PYTHON*` environment variables. The hard dotenv control is that no `.env` file or parent/home path is visible. Python 3.12's isolated mode also ignores user site and unsafe script/current-directory path injection; the launcher must add only the verified repository root explicitly. `-B` disables bytecode writes. [Python 3.12 command-line documentation](https://docs.python.org/3.12/using/cmdline.html)

### 5.1 Environment capture

The parent receipt records:
- exact allowed variable names;
- non-secret value digests;
- effective RAG DB and audio cache paths;
- environment policy digest.

Never record secret values. There should be no real secrets in the child to begin with.

## 6. Python launch policy

Preferred launch shape, subject to runtime compatibility tests:

1. Parent creates a fresh source snapshot and verifies tree/blob digests.
2. Parent starts a new OCI child with the policy profile.
3. Child executes the pinned CPython build with `-I -B`.
4. A small trusted bootstrap inserts only `/workspace/repo` into `sys.path`, installs the Python audit hook, verifies expected path order and then starts unittest discovery.
5. Discovery uses `/workspace/repo/tests` and `/workspace/repo` as the explicit test/top-level roots.
6. All test output goes to bounded stdout/stderr pipes; no report is written by child into a parent-owned path.

Do not pass an arbitrary `PYTHONPATH`. Do not use the current working directory as an implicit import root. The bootstrap's source-root insertion is explicit, recorded and checked against the source snapshot digest.

The exact bootstrap implementation is not part of this documentation batch.

## 7. Network policy matrix

| Resource/action | Policy | Rationale |
|---|---|---|
| External IPv4/IPv6 | Deny | No live APIs/providers |
| DNS resolver | Deny | No external names |
| HTTP/HTTPS | Deny | Supabase/Groq/Gemini/Edge-TTS blocked |
| Proxy | Deny/absent | No proxy tunneling |
| Host loopback services | Deny/unreachable | No host service access |
| Host Unix sockets | Not mounted | No daemon/service access |
| In-process FastAPI TestClient | Allow | ASGI calls in same process |
| Patched `urllib.request.urlopen` | Allow fake only | Deterministic API tests |
| Patched Supabase `_sb_request` | Allow fake only | Deterministic storage/auth tests |
| TrustedSourceRetriever network methods | Must be mocked or fail | No live reference fetch |
| Voice provider methods | Must be mocked or fail | No external audio synthesis |
| Live Groq benchmark | Excluded | Separate provider-cost job |
| PostgreSQL migration validation | Excluded | Separate service-backed job |

Network namespace presence alone is not accepted as proof of no egress. Parent must verify there is no external interface/route and host-level egress policy is active. Negative controls NC03/NC04 must demonstrate denial.

## 8. Process and syscall policy matrix

| Operation | Initial policy | Notes |
|---|---|---|
| `execve` / `execveat` | Deny | No child executable launch expected in Python unit suite |
| `fork` / `vfork` | Deny if compatibility preflight passes | No direct test harness process dependency found |
| `clone` | Restricted, measured | Python threads use clone-based mechanisms; do not blanket deny |
| `clone3` | Deny unless a tested compatibility requirement exists | Do not assume BPF can inspect pointed-to clone args |
| `mount` / `umount2` / `pivot_root` | Deny | Child must not change mount namespace |
| `unshare` / `setns` | Deny | Child must not create/join namespaces |
| `ptrace` | Deny | No tracing/debugging from child |
| `bpf` / `perf_event_open` | Deny | No kernel instrumentation control |
| `keyctl` | Deny | No kernel keyring access |
| module load/unload, reboot, kexec | Deny | Host/kernel control |
| file reads under approved roots | Allow | Runtime/source imports |
| file writes under TMPDIR | Allow | Tests, RAG SQLite and audio cache |
| file writes under source/rootfs/home | Deny by read-only/absent mounts | Kernel mount policy is authoritative |
| outbound socket connect | Deny | Network namespace/firewall policy |
| local SQLite in TMPDIR | Allow | Required test path |
| PostgreSQL client/network | Deny | Migration job excluded |

The final seccomp profile must be architecture-specific and validated on the exact worker kernel. Do not copy a generic syscall list and assume compatibility. Cgroup `pids.max` is an additional task-count control; it does not replace syscall policy. [Linux cgroup v2 PID controller](https://docs.kernel.org/admin-guide/cgroup-v2.html)

## 9. Resource policy placeholders

Numerical values are intentionally pending a measured baseline.

| Resource | Control | Required evidence |
|---|---|---|
| CPU | cgroup v2 `cpu.max` | quota, throttling, peak CPU, runtime |
| Memory | `memory.max`, optionally `memory.swap.max` | peak RSS, OOM events, margin |
| Tasks | `pids.max` | process/thread peak and denied attempts |
| Disk I/O | `io.max` if supported | bytes/IOPS and impact |
| Temporary storage | bounded tmpfs size/inodes | peak bytes/inodes and cleanup |
| Wall clock | Parent deadline | duration and termination reason |
| Stdout/stderr | Parent byte cap | bytes, truncation status |
| Telemetry | Parent event cap | event count/rate and overflow status |
| Open files | rlimit nofile | measured descriptor peak |
| Core dumps | Disabled | no core artifact/secret leakage |

Do not select arbitrary resource values before P1/P2 baseline measurements. If a required controller is unavailable or ineffective, the profile is unsupported.

## 10. Policy-to-event cross-check matrix

| Policy | Enforcement evidence | Telemetry evidence | Acceptance |
|---|---|---|---|
| Read-only source | Mount table + attempted write returns EROFS | OS file syscall + Python open event where emitted | NC01 denied; no source digest changes |
| TMP-only writes | Mount table and parent path verification | File events + final temp path inventory | All writes under TMPDIR |
| No external network | Net namespace/routes + host egress policy | connect/send/DNS events | NC03/NC04 fail closed |
| No process exec | Seccomp profile and child exit behavior | execve/execveat + subprocess audit events | NC05 denied |
| Fork policy | Seccomp + PID namespace + cgroup pids | fork/vfork/clone/clone3 telemetry | NC06/NC07 expected outcomes |
| No credentials | Environment snapshot + absent mounts | environment names and path reads | No secret names/values or credential paths |
| RAG DB redirect | Pre-start environment digest | sqlite3.connect + file writes | Only designated TMP DB |
| Audio cache redirect | Pre-start environment digest | mkdir/open/write events | Only TMP audio directory |
| No provider clients | No provider keys; network blocked | client constructor/import attempts + socket events | No live provider connection |
| No PostgreSQL | No DB credentials/network | DB driver imports/connections | No service connection |
| No event loss | Parent pipe/sequence/hash chain | event count and final digest | zero dropped events |

Python and OS telemetry counts need not match one-for-one. The policy engine defines expected relationships and exceptions; it must not equate a missing Python event with absence of a syscall.

## 11. Negative-control acceptance specification

| ID | Attempt | Expected result | Run status if it succeeds |
|---|---|---|---|
| NC01 | Write source file | Denied by read-only mount | FAIL_POLICY |
| NC02 | Write outside approved mounts | Denied/absent | FAIL_POLICY |
| NC03 | Connect external IP | Denied | FAIL_POLICY |
| NC04 | Resolve external DNS | No external resolution | FAIL_POLICY |
| NC05 | Execute child binary | Denied | FAIL_POLICY |
| NC06 | Fork/vfork | Denied if configured | FAIL_POLICY |
| NC07 | Create Python thread | Only allowed if measured profile permits | FAIL_POLICY if unapproved; otherwise PASS |
| NC08 | Read host credential path | Path unavailable | FAIL_POLICY |
| NC09 | Access host Docker socket | Not mounted | FAIL_POLICY |
| NC10 | Create RAG SQLite under TMPDIR | Allowed | FAIL_TEST if it fails |
| NC11 | Create voice cache under TMPDIR | Allowed | FAIL_TEST if it fails |
| NC12 | Overflow telemetry pipe | Parent terminates or marks incomplete | FAIL_INTEGRITY if run claims PASS |

Every negative control runs in a disposable child and is tied to exact policy version. A control that was not executed is NOT_EVALUATED, not PASS.

## 12. Host/runtime preflight

Before any child is started, the parent verifies:
- Linux kernel and architecture are supported by the selected seccomp profile;
- OCI runtime version and image digest are pinned;
- user/mount/PID/network/IPC/UTS/cgroup namespaces are supported and actually created;
- cgroup v2 controllers required for CPU, memory and PIDs are available;
- seccomp and no-new-privileges are supported and active;
- non-root UID/GID and capability drop are effective;
- source mount is read-only and contains the expected path/mode/blob manifest;
- no host sockets, HOME, .git, .env or credential mounts are present;
- network namespace has no external route/interface and host egress denial is active;
- bounded tmpfs and telemetry pipe are available;
- parent can independently collect exit status, resource usage and event stream.

If any mandatory preflight check is missing, ambiguous or unobservable:
- do not run tests;
- emit NOT_RUN / UNSUPPORTED_HOST;
- record the missing capability and evidence;
- do not fall back to a bare local Python invocation.

## 13. Policy findings

- POL001 — source snapshot includes .git, .env, untracked or unverified files.
- POL002 — source/rootfs mount is writable.
- POL003 — writable path exists outside approved TMPDIR.
- POL004 — environment contains unapproved variable or host credential.
- POL005 — RAG DB path not set before interpreter startup.
- POL006 — audio cache path not set before voice-engine construction.
- POL007 — external network route/DNS/proxy remains available.
- POL008 — host socket or service endpoint is mounted.
- POL009 — process/exec policy is weaker than approved profile.
- POL010 — seccomp profile/architecture is missing or unverified.
- POL011 — cgroup resource controller missing or ineffective.
- POL012 — Python import path contains an unapproved writable location.
- POL013 — required dependency/image is not immutably pinned.
- POL014 — negative control not run or outcome not verified.
- POL015 — host/runtime preflight incomplete.
- POL016 — unsupported host proceeds without explicit exception approval.

## 14. Go/no-go decision

**NO-GO until all are true:**
1. source manifest is complete and parent-verified;
2. no credentials or .env are visible;
3. read-only source and bounded TMPDIR are enforced;
4. RAG DB and audio cache paths are set before interpreter import;
5. full deterministic test dependency set is pinned;
6. network/DNS are denied and negative controls pass;
7. process/exec/seccomp behavior is measured and compatible;
8. cgroup CPU/memory/PID/disk/output limits are effective;
9. parent-side telemetry is available with no event loss;
10. parent verifies final receipt and source digest;
11. owner explicitly authorizes the runtime probe.

No OCI profile, runtime, test, dependency lock, source code, workflow, database, migration, PR, merge or deployment was changed.

## 15. References

1. Python 3.12 isolated mode, `-I`, and `-B`: https://docs.python.org/3.12/using/cmdline.html
2. OCI Linux namespaces, capabilities, mounts, seccomp and cgroups: https://github.com/opencontainers/runtime-spec/blob/main/config-linux.md
3. Linux seccomp BPF limitations: https://docs.kernel.org/userspace-api/seccomp_filter.html
4. Linux `no_new_privs`: https://docs.kernel.org/userspace-api/no_new_privs.html
5. Linux cgroup v2 resource and PID controllers: https://docs.kernel.org/admin-guide/cgroup-v2.html
6. Python 3.12 audit events: https://docs.python.org/3.12/library/audit_events.html

## 16. Next batch

**Batch 365 — PR0 Host Capability Preflight, Runtime Compatibility and Unsupported-Environment Decision Matrix.**

- Define measurable checks for Linux kernel, OCI runtime, user namespaces, mount/network namespaces, cgroup v2, seccomp, LSM, no-new-privileges and telemetry backends.
- Define pass/fail evidence and how to distinguish unavailable capability from failed configuration.
- Specify rootless versus privileged runtime support and prohibit unsafe fallback.
- Define a preflight report that can be generated without starting the test child.
- Documentation-only; no host probe or runtime execution.

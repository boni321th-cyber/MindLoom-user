# PR0 Host Capability Preflight, Runtime Compatibility and Unsupported-Environment Decision Matrix — Batch 365

**Document ID:** MINDLOOM-ARCH-370  
**Research batch:** 365  
**Status:** IN_RESEARCH / DRAFT — host preflight design; no host probe or container launch  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 360–369

---

## 1. Executive result

The PR0 sandbox is Linux-specific. A Windows or macOS development client is not itself the execution host for this OCI/Linux profile; it must delegate to a Linux VM/runner that independently satisfies every control. WSL2 or remote-container setups are neither automatically accepted nor automatically rejected: the actual Linux engine host, kernel features, cgroup delegation, network policy and parent telemetry access must be verified.

The preferred execution model is a **rootless OCI runtime** on a dedicated ephemeral Linux host. Rootless mode reduces the privileges of the daemon/runtime, but it does not guarantee that every required namespace, cgroup controller, network restriction or telemetry backend is available. Rootless support must be measured, not inferred.

A rootless host may expose only memory and PID cgroup controllers to the user by default; CPU/cpuset/I/O controllers can require explicit systemd delegation. Therefore a rootless runtime that silently ignores CPU limits is not an acceptable probe host. [runc cgroup v2 guidance](https://github.com/opencontainers/runc/blob/main/docs/cgroup-v2.md) · [Docker rootless resource limits](https://docs.docker.com/engine/security/rootless/tips/)

**Hard decision:** if any mandatory feature is unavailable, unobservable or only assumed, the preflight result is NO-GO. No fallback to unsandboxed Python, a privileged shared runner, the Render production service or a developer workstation.

## 2. Platform support boundary

| Host environment | Status | Conditions |
|---|---|---|
| Dedicated Linux VM, supported kernel, OCI runtime | Preferred | All namespace, cgroup, seccomp, mount, network and telemetry checks pass |
| Dedicated Linux bare-metal runner | Supported with review | Same requirements; host must be ephemeral/isolated and parent credentials separated |
| GitHub-hosted Linux runner | Candidate only | Actual runner kernel/runtime/cgroup delegation and OS telemetry must pass preflight on each runner image |
| Self-hosted Linux runner | Candidate only | Must be dedicated, ephemeral, patched, no persistent credentials, and independently preflighted |
| Rootless Podman/runc | Preferred if fully delegated | User namespace mapping, all required cgroup controllers, network denial, seccomp and parent telemetry pass |
| Rootless Docker | Candidate | Resource limits must be proven effective; do not assume CPU limits work |
| Rootful Docker/Podman/runc on dedicated VM | Conditional fallback | Parent-only privileged launcher; child non-root, no capabilities, no privileged mode, no shared runner |
| WSL2 Linux VM | Candidate only | Linux kernel/runtime inside VM must pass every test; parent telemetry and cgroup controls must be accessible |
| Docker Desktop on Windows/macOS | Candidate only | Actual Linux VM host and telemetry path must be inspectable; no assumption based on client OS |
| Native Windows container/PowerShell process | Unsupported for this profile | Does not provide the defined Linux OCI/seccomp/cgroup policy |
| Native macOS process/container host | Unsupported for this profile | Requires a Linux VM for the Linux-specific policy |
| Render production web service | Unsupported | Not an isolated CI probe host; must not execute this audit inside production API |
| Any environment with privileged mode as a shortcut | Rejected | Privileged mode removes required boundaries |
| Any environment without independent parent telemetry | Unsupported | Cannot claim complete runtime evidence |

runc is a Linux OCI runtime; the reference runtime configures Linux namespaces, cgroups, capabilities, seccomp and mount controls. [runc threat model](https://github.com/opencontainers/runc/blob/main/THREAT_MODEL.md)

## 3. Host preflight result model

Each check returns exactly one state:

| State | Meaning | Overall effect |
|---|---|---|
| PASS | Direct evidence confirms the required feature is active and effective | Eligible |
| FAIL_CONFIG | Feature exists but current configuration is wrong/ineffective | NO-GO |
| UNSUPPORTED | Kernel/runtime/host does not provide the required feature | NO-GO |
| NOT_EVALUATED | Evidence unavailable or check was not run | NO-GO |
| WARN | Non-mandatory defense-in-depth feature absent | Allowed only if policy says optional |

Overall status:
- **GO:** every mandatory check PASS; no FAIL_CONFIG/UNSUPPORTED/NOT_EVALUATED.
- **NO_GO:** at least one mandatory check is not PASS.
- **GO_WITH_REVIEW:** permitted only for a named non-mandatory WARN with owner approval; never for missing isolation controls.

A host version string is not sufficient evidence. Every check must verify the effective child container policy, not merely host support.

## 4. Host and kernel checks

| ID | Check | Evidence | Pass criteria |
|---|---|---|---|
| HC01 | Host kernel OS | Kernel uname/release and host identity digest | Linux kernel |
| HC02 | CPU architecture | Kernel architecture and runtime seccomp architecture | Explicitly supported architecture; profile matches |
| HC03 | Kernel version | Kernel release | Candidate baseline 5.2+; older versions require documented exception and feature-by-feature proof |
| HC04 | User namespace support | Runtime creates a distinct user namespace and UID/GID mapping | Non-root child identity, no host-root mapping |
| HC05 | Mount namespace support | Runtime creates isolated mount table | Child mount table differs from host and source is read-only |
| HC06 | PID namespace support | Child sees isolated PID namespace | Host process tree not visible |
| HC07 | Network namespace support | Child has separate network stack | No external route/interface and no host network |
| HC08 | IPC namespace support | Child IPC isolated | No host IPC namespace |
| HC09 | UTS namespace support | Child hostname isolated | No host UTS namespace |
| HC10 | Cgroup namespace | Child view isolated where supported | No ability to modify host cgroup hierarchy |
| HC11 | no_new_privs | Child status / runtime config | Effective bit set before untrusted test code |
| HC12 | Capabilities | Child effective/permitted/bounding capability sets | No unnecessary capability; CAP_SYS_ADMIN, CAP_SYS_PTRACE, CAP_NET_ADMIN absent |
| HC13 | LSM | Active AppArmor/SELinux profile if selected | Report profile and enforce result; otherwise WARN if not mandatory |
| HC14 | Device isolation | Runtime device policy and mount inventory | No host devices except minimal required nodes |
| HC15 | Host socket isolation | Mount/socket inventory | No Docker, Podman, containerd, SSH, DB or service socket exposed |

The recommended kernel baseline is 5.2 or later for runc cgroup-v2 use; runc documentation lists 4.15 as a minimum and 5.2+ as recommended. The profile should prefer the newer baseline rather than treating the minimum as a target. [runc cgroup v2 guidance](https://github.com/opencontainers/runc/blob/main/docs/cgroup-v2.md)

## 5. OCI runtime checks

| ID | Check | Evidence | Pass criteria |
|---|---|---|---|
| RT01 | Runtime identity | Runtime name, version, binary/image digest | Approved and pinned |
| RT02 | OCI spec compatibility | Supported OCI spec version and effective config | All required fields accepted |
| RT03 | Runtime privilege model | Rootless/rootful mode and parent identity | Rootless preferred; rootful only dedicated VM with approval |
| RT04 | Image immutability | OCI image digest and architecture | Digest-pinned image; no mutable tag-only reference |
| RT05 | Runtime security defaults | Effective seccomp, capability and no-new-privileges settings | Required controls active, not merely requested |
| RT06 | Mount enforcement | Effective mountinfo and read-only source write negative control | Read-only verified |
| RT07 | Network enforcement | Network namespace, routes, interfaces, resolver and egress negative control | No egress |
| RT08 | Parent/child separation | Process tree, mount list and environment policy | Parent credentials and sockets absent from child |
| RT09 | Runtime logs | Parent-observed container start/stop/error | Complete lifecycle evidence |
| RT10 | Cleanup | Container, tmpfs and cgroup cleanup receipt | No persistent child or temp artifacts |

Do not infer runtime security from the container CLI command alone. Capture the effective runtime configuration and the child's observed namespace/mount/capability state.

## 6. Rootless runtime preflight

### 6.1 User namespace prerequisites

For a Docker-style rootless host, check:
- `newuidmap` and `newgidmap` exist and are usable;
- `/etc/subuid` and `/etc/subgid` contain a valid subordinate range for the runtime user;
- container UID/GID mappings are distinct from host privileged IDs;
- rootless daemon socket is accessible only to the parent supervisor and is never mounted into the child.

Docker documents subordinate UID/GID ranges and the mapping helpers as rootless prerequisites. [Docker rootless prerequisites](https://docs.docker.com/engine/security/rootless)

### 6.2 Cgroup v2 delegation

Check the effective cgroup hierarchy:
- `/sys/fs/cgroup/cgroup.controllers` exists on the host;
- the runtime child is actually in cgroup v2;
- the parent can create/configure the delegated child cgroup;
- `cpu`, `memory` and `pids` are present in the effective delegated subtree;
- `io` is present if the policy requires I/O throttling;
- the child cannot write controller configuration;
- effective limits are read back after launch and match the requested values.

Rootless runc documentation notes that memory and PID controllers are commonly delegated by default, while CPU/cpuset/I/O may require additional systemd delegation. Docker likewise documents that resource flags can be ignored if rootless cgroup v2/systemd conditions are not met. Therefore the presence of cgroup v2 at the host root does not prove that the rootless user has the controllers required for this probe. [runc cgroup v2](https://github.com/opencontainers/runc/blob/main/docs/cgroup-v2.md) · [Docker rootless resource limits](https://docs.docker.com/engine/security/rootless/tips/)

### 6.3 Rootless networking

Rootless networking may use a user-space network implementation. Do not treat rootless as synonymous with offline. The runtime must be configured for no network, no resolver and no proxy, and the external-connect negative control must fail.

### 6.4 Rootless acceptance

Rootless is GO only if:
- all mandatory namespaces are active;
- UID/GID mappings are valid;
- source/rootfs mounts are read-only;
- CPU/memory/PID limits are effective in the delegated subtree;
- no egress route exists;
- seccomp/no-new-privileges are effective;
- parent telemetry is independently available;
- the child cannot access the rootless daemon socket.

Otherwise rootless is UNSUPPORTED for this profile. Do not quietly accept ignored resource flags.

## 7. Rootful runtime fallback

Rootful runtime is not an ordinary fallback for a shared CI worker.

It may be considered only when:
- the host is a dedicated ephemeral Linux VM/runner;
- the privileged launcher runs in the parent only;
- the test child runs as a non-root UID;
- user namespace or equivalent UID/GID isolation is enabled;
- all capabilities are dropped from the child;
- seccomp, no-new-privileges, read-only mounts, network isolation and cgroups are active;
- the Docker/Podman/runc control socket is not mounted in the child;
- the VM is destroyed after the run;
- a separate security review and explicit owner approval exist.

The following are prohibited:
- `--privileged`;
- host network or host PID namespace;
- host IPC namespace;
- host source mounted read-write;
- host HOME, .git, .env or credentials;
- Docker-in-Docker privileged mode;
- child access to the runtime socket.

Rootful mode must not be used merely because rootless resource delegation is inconvenient.

## 8. Seccomp and kernel telemetry preflight

| ID | Check | Evidence | Pass criteria |
|---|---|---|---|
| SC01 | Seccomp support | Kernel/runtime feature report | Supported |
| SC02 | Seccomp filter active | Child `/proc/self/status` and effective OCI config | Filter mode active |
| SC03 | Architecture match | Host arch + seccomp profile arch list | Exact match |
| SC04 | no_new_privs | Child status and parent runtime config | Set before test imports |
| SC05 | Deny-control behavior | Disposable negative-control child | Denied syscall returns expected result |
| SC06 | No child policy relaxation | Child cannot alter seccomp/namespace state | Denied |
| SC07 | Parent OS telemetry | strace/audit/eBPF or equivalent evidence | File/network/process event coverage available |
| SC08 | Telemetry permissions | Parent-side capability/ptrace/audit permission check | No privilege escalation inside child |
| SC09 | Event completeness | Parent stream and event counters | No dropped/gapped events |
| SC10 | Redaction | Test event corpus with synthetic markers | No sensitive values recorded |

Seccomp is architecture-sensitive; the exact filter must match the syscall ABI. A seccomp status flag only proves that some filter is active, not that the intended policy is correct. Negative controls and policy digest verification are mandatory.

If the host prevents parent-side OS telemetry, Python audit hooks alone are insufficient. Return UNSUPPORTED/NO_GO for the full evidence probe.

## 9. Telemetry backend compatibility matrix

| Backend | Host requirement | Advantages | Limitations | Role |
|---|---|---|---|---|
| Python audit hook | Python 3.12 runtime | Import/API-level event context | Bypassable; native syscalls may evade | Supplemental only |
| Native PySys_AddAuditHook | Trusted native launcher before interpreter init | Earlier and stronger hook installation | Requires native launcher maintenance; still not OS sandbox | Supplemental high-integrity Python telemetry |
| strace/ptrace | Parent permission to trace child | Clear syscall/path/process evidence | Overhead; ptrace restrictions; may not be available in managed runner | Initial diagnostic or full telemetry if approved |
| Linux audit subsystem | Host audit configuration and privilege | Kernel audit records | Host policy/permissions and log management required | Independent OS telemetry |
| eBPF tracing | Kernel/BPF support and host privileges | Low-overhead flexible event capture | May require elevated host permissions; event coverage must be validated | Independent OS telemetry |
| Container runtime events | OCI runtime/engine | Lifecycle, exit and configuration | Not full filesystem/network syscall trace | Lifecycle evidence only |
| cgroup counters | cgroup v2 controllers | Resource usage and OOM/PID evidence | Not file/network content telemetry | Resource evidence |

The selected backend must be declared in the preflight report. A missing telemetry source cannot be silently replaced by an unverified Python hook.

## 10. Windows, macOS, WSL2 and remote engine handling

### Windows/macOS clients
A client machine may invoke a remote Linux engine or VM. The policy is evaluated on the Linux engine host, not the UI/client OS. Native Windows/macOS process isolation does not satisfy this Linux OCI profile.

### WSL2
WSL2 provides a Linux kernel environment, but that alone does not prove that cgroup delegation, parent-side tracing, user namespaces or network controls are available. The actual runtime inside the WSL2 VM must pass the same preflight. If the parent cannot independently observe the child or enforce network/mount policy, mark UNSUPPORTED.

### Remote Docker/Podman
The daemon host is the actual execution host. Preflight evidence must come from that host/runtime. The client must not infer runtime capability from local CLI version. Parent credentials used to contact the remote daemon must not be forwarded to the child.

### Render
Render production is excluded. This architecture does not authorize running an isolated source audit in the live MindLoom API service or attaching the test child to production secrets/services.

## 11. Preflight report schema

The parent-owned preflight report includes:

| Field | Meaning |
|---|---|
| preflight_schema | Version |
| preflight_id | Unique run ID |
| host_identity_digest | Salted/opaque host identity; no personal host name |
| host_os | OS family |
| kernel_release | Kernel version |
| architecture | Host/runtime architecture |
| runtime_name/version/digest | OCI runtime identity |
| runtime_mode | ROOTLESS or ROOTFUL |
| oci_spec_version | Runtime spec version |
| namespace_checks | Per-namespace status and evidence |
| cgroup_version/controllers/delegation | Effective resource support |
| seccomp_status/profile_digest | Active filter and exact profile identity |
| no_new_privs | Effective state |
| capability_sets | Effective child capabilities |
| mount_checks | Read-only/writeable mount evidence |
| network_checks | Interface/route/resolver/egress evidence |
| telemetry_backend/status | Selected parent-side evidence source |
| policy_digest | Full policy hash |
| checks[] | Check ID, status, expected, observed, evidence locator, finding code |
| overall_status | GO, NO_GO or GO_WITH_REVIEW |
| created_at_utc | Parent timestamp |

No secret values, raw environment values, private IP inventory or user-identifying host labels are required in this report.

## 12. Finding registry

- HST001 — host OS is not Linux for the selected profile.
- HST002 — kernel version below approved baseline.
- HST003 — runtime/architecture is unsupported.
- HST004 — user namespace unavailable or mapping invalid.
- HST005 — subordinate UID/GID mapping prerequisites missing.
- HST006 — mount namespace unavailable or source read-only not effective.
- HST007 — PID namespace unavailable or not isolated.
- HST008 — network namespace unavailable or external route remains.
- HST009 — cgroup v2 unavailable.
- HST010 — required cgroup controller not delegated/effective.
- HST011 — seccomp unavailable or wrong architecture.
- HST012 — no_new_privs not active.
- HST013 — child capability set contains an unapproved capability.
- HST014 — parent OS telemetry unavailable/incomplete.
- HST015 — rootless runtime silently ignores resource controls.
- HST016 — rootful runtime is not on a dedicated ephemeral host or lacks owner approval.
- HST017 — WSL2/remote runtime host evidence is unavailable.
- HST018 — preflight report is incomplete or not parent-verifiable.

## 13. Acceptance gates

- [ ] Host OS and architecture are directly verified.
- [ ] Kernel version and required features are directly verified.
- [ ] OCI runtime and image are immutable/pinned.
- [ ] All required namespaces are active in the actual child.
- [ ] Rootless UID/GID mappings are valid where rootless is selected.
- [ ] cgroup v2 controllers are delegated and limits are read back from the effective child cgroup.
- [ ] Seccomp filter is active, architecture-matched and negative-control tested.
- [ ] no_new_privs is active.
- [ ] Child capability set is minimized and verified.
- [ ] Parent-side OS telemetry is available and independent of child.
- [ ] Network namespace has no external route and egress test fails.
- [ ] Mount table confirms source/rootfs read-only and only TMPDIR writable.
- [ ] No host runtime socket, credentials, .env or home mount is visible.
- [ ] Windows/macOS/WSL2/remote client cases are evaluated on the actual Linux engine host.
- [ ] Unsupported required capability yields NO_GO/NOT_RUN, never unsandboxed fallback.
- [ ] No test module is imported during preflight.

No host probe, container launch, runtime, test, source, workflow, dependency, database, migration, merge or deployment changes were made.

## 14. References

1. Docker rootless mode and UID/GID prerequisites: https://docs.docker.com/engine/security/rootless
2. Docker rootless cgroup resource limitations/delegation: https://docs.docker.com/engine/security/rootless/tips/
3. runc cgroup v2 host requirements and controller delegation: https://github.com/opencontainers/runc/blob/main/docs/cgroup-v2.md
4. runc threat model and Linux OCI isolation primitives: https://github.com/opencontainers/runc/blob/main/THREAT_MODEL.md
5. Podman tmpfs behavior and rootless UID/GID options: https://docs.podman.io/en/latest/markdown/podman-run.1.html
6. Linux cgroup v2 authoritative documentation: https://docs.kernel.org/admin-guide/cgroup-v2.html
7. OCI Linux runtime configuration: https://github.com/opencontainers/runtime-spec/blob/main/config-linux.md

## 15. Next batch

**Batch 366 — PR0 Host Preflight Evidence Collection, Rootless/Rootful Runtime Decision and CI Runner Suitability Audit.**

- Inspect the repository's actual CI workflow runner definitions and test job boundaries.
- Define which preflight evidence can be obtained from GitHub-hosted runners versus a dedicated self-hosted Linux VM.
- Specify a no-test minimal conformance child for validating effective namespaces, mounts, network denial, seccomp and cgroups.
- Compare rootless Docker, Podman and runc for this exact profile; record unsupported features and avoid generic preference claims.
- Documentation-only; no host probe, workflow, container or runtime execution.

# PR0 Runtime Probe Read-Only Source Snapshot, Credential Separation and Sandbox Architecture — Batch 360

**Document ID:** MINDLOOM-ARCH-365  
**Research batch:** 360  
**Status:** IN_RESEARCH / DRAFT — parent/child sandbox design; no workflow, container or runtime probe created  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Related:** Documents 283–284 and 355–359

---

## 1. Executive result

The runtime probe needs a strict parent/child trust boundary:

- **Parent:** trusted acquisition/verifier process with access to Git metadata and workflow context.
- **Child:** unprivileged test/receipt process with only a read-only source snapshot, preinstalled dependencies, a minimal environment and one bounded output location.
- **No .git directory, checkout token, provider secret, database credential, network or Docker socket is visible to the child.**

Two implementation options were assessed:

| Option | Git metadata visible to child? | Checkout credential risk | Source fidelity | Decision |
|---|---:|---:|---|---|
| Dedicated checkout with persist-credentials=false | yes, read-only Git metadata remains | reduced; must verify no token/credential files remain | normal checkout bytes may be affected by filters/line endings | acceptable fallback |
| Parent materializes source-only snapshot from verified Git blobs | no | strongest separation; token remains in parent | exact raw blob bytes and modes can be preserved | preferred |
| Existing checkout v4 without credential opt-out, full workspace mounted | yes | token in .git/config by default | normal checkout | rejected |

The preferred design uses the Git object API or local immutable Git blobs in the parent to materialize an exact read-only source snapshot. The child never receives .git. The worker runs in a digest-pinned container with network disabled, read-only root/source mounts, bounded writable output, and explicit CPU/memory/process/time limits.

This is architecture only. No workflow, Dockerfile, container, source snapshot or runtime probe was created.

## 2. Parent/child trust boundary

### 2.1 Parent responsibilities

The parent may:
- resolve the exact commit and root tree;
- read Git tree/blob metadata;
- verify blob IDs and raw SHA-256;
- construct a source-only snapshot;
- prepare the pinned dependency/runtime image;
- create the input manifest;
- launch and supervise the child;
- collect the child receipt and stdout/stderr;
- verify receipt schema, digest, exit code, path/module/test invariants;
- publish only a validated diagnostic artifact under the approved policy.

The parent must not execute repository-controlled scripts to build the snapshot. It reads Git objects as bytes and writes approved files.

### 2.2 Child responsibilities

The child may:
- import the approved Python runtime and installed dependencies;
- run the approved unittest discovery command through the reviewed wrapper;
- collect bounded audit events and phase snapshots;
- write one structured receipt to the dedicated output channel;
- write bounded test logs.

The child may not:
- access .git, GitHub tokens, runner credentials or secret files;
- access network, DNS, local service sockets or cloud metadata;
- install packages or run package managers;
- modify the source snapshot;
- write outside its per-run output and temporary filesystem;
- access the Docker socket or host mounts;
- publish artifacts or update CURRENT.

## 3. Source-only snapshot materialization

### 3.1 Input identity

Parent input manifest:
- repository identity;
- full commit SHA;
- root tree SHA;
- Git object format;
- complete recursive tree digest;
- source/test manifest digest;
- exact included paths and modes;
- each blob object ID, raw byte length and raw SHA-256;
- source encoding policy;
- excluded special entries and reason;
- parent snapshot builder version/digest.

The manifest is signed/authenticated only if an actual trusted signer is configured. Otherwise it is a parent-generated receipt whose integrity is checked by recomputation.

### 3.2 Materialization rules

Preferred method:
1. resolve the approved commit/tree in the parent;
2. enumerate the full tree and verify it is not truncated;
3. accept only approved regular blob modes;
4. read each blob by immutable object ID;
5. write exact raw blob bytes to a new staging directory;
6. preserve executable mode only where the Git tree requires it;
7. reject symlink/gitlink entries unless separately approved;
8. verify every written file against the raw SHA-256 and size in the manifest;
9. compare the complete path set and file modes;
10. make the completed source directory read-only;
11. pass the source root to the child as a read-only mount.

Do not use the working-tree copy as the sole evidence of exact blob bytes. Checkout filters, line-ending conversion and local modifications can make working-tree bytes differ from Git blobs.

### 3.3 Scope size

The pinned baseline tree preflight found 226 entries and 208 blobs, including 64 tests/test_*.py files, 64 Python files under src/ and 60 Python engine files, with no symlink/gitlink entries. The first snapshot may include the entire tracked tree minus .git rather than attempting an incomplete import-closure subset.

The exact included path set must still be reconciled with the frozen PR0 source manifest. The full-tree count is not a substitute for source manifest completeness.

### 3.4 Source write protection

- Source mount is read-only at the container boundary.
- The child runs as a non-root UID.
- No writable bind mount overlaps the source root.
- Temporary files go to a bounded tmpfs or separate output mount.
- After execution, the parent rehashes source files or verifies the read-only mount remained enforced.
- Any source digest drift invalidates the receipt.

## 4. Git credential separation

### 4.1 Existing workflow finding

The current workflow uses actions/checkout@v4 without persist-credentials: false. The v4 action defaults to persisting the auth token in local Git config. The workflow's contents: read/actions: read permissions make the token read-only, not non-sensitive.

Official action documentation:
https://github.com/actions/checkout/tree/releases/v4

### 4.2 Preferred mitigation

The child receives no .git directory. The parent:
- reads Git metadata before launching the child;
- supplies commit/tree/blob identity in an inert input manifest;
- does not pass GitHub token environment variables;
- does not mount the checkout's .git directory;
- does not mount runner temp credential files or home-directory credential stores;
- does not mount SSH agent sockets, .netrc, Git credential helpers or cloud metadata sockets.

The parent must inspect the child's effective mounts and environment before execution.

### 4.3 Fallback mitigation

If a dedicated checkout is used:
- set persist-credentials: false;
- verify the local Git config contains no authorization extraheader;
- verify no credential helper or credential file is present;
- verify no token environment variable is passed;
- keep .git read-only and ensure no hooks/config can execute;
- still disable network and apply the worker sandbox.

A workflow YAML setting alone is not evidence; the parent must verify the effective checkout state.

## 5. Runtime and dependency image

The current workflow uses setup-python with version selector 3.12, which does not specify an exact patch build. The probe image must instead pin:
- exact CPython patch version/build;
- OS base image digest;
- architecture;
- all dependency versions and package hashes;
- schema validator and canonicalizer versions;
- harness/runner build digest;
- locale, timezone and environment profile.

The image should be built in a trusted dependency-preparation stage, not inside the untrusted test worker. The worker runs no pip, uv, poetry, conda or OS package manager.

The runtime receipt records the actual interpreter version and image digest. It must not claim that CPython v3.12.16 was used merely because that version was the source reference for this research.

## 6. Container sandbox proposal

A Docker-compatible worker is the preferred Linux candidate because it can combine mount isolation, network isolation and resource controls.

Required runtime properties:
- image pinned by immutable digest;
- non-root UID/GID;
- no network: network mode none;
- read-only root filesystem;
- read-only source bind mount;
- dedicated bounded writable output mount;
- bounded tmpfs for temporary files;
- all Linux capabilities dropped;
- no-new-privileges;
- no Docker socket or host PID namespace;
- default or reviewed seccomp profile;
- memory limit and swap policy;
- CPU quota;
- process/task limit;
- file-size and open-file limits;
- wall-clock timeout enforced by parent;
- bounded stdout/stderr;
- kill entire container/process tree on timeout/cancellation.

Illustrative configuration is not yet approved. Exact values must come from Batch 284 measurement and the runner's effective capacity.

### 6.1 Network boundary

Network mode none should be verified by:
- no external interface/route;
- DNS lookup failure;
- TCP/UDP connection denial;
- metadata endpoint denial;
- no mounted Unix sockets to host services;
- no proxy variables;
- no outbound access from child.

Loopback may remain available inside the container; the security claim is no host/external network access, not necessarily absence of the loopback interface.

### 6.2 Resource boundary

The parent must inspect effective container settings after launch:
- memory cap;
- CPU quota;
- pids limit;
- read-only mount state;
- output filesystem size;
- timeout watchdog;
- process exit/signal.

A Docker command line containing flags is not proof that the runtime enforced them. Capture runtime inspection and effective cgroup counters.

### 6.3 Container trust

The parent uses the Docker daemon to launch the container. The child must not receive:
- /var/run/docker.sock;
- host root filesystem;
- runner workspace outside the source/output mounts;
- host process namespace;
- host network namespace;
- privileged mode;
- extra capabilities.

The container image itself is part of the trusted computing base and must be pinned and reviewed.

## 7. Parent-child input and output protocol

### 7.1 Parent input manifest

Contains:
- run ID;
- source commit/tree and manifest digest;
- source snapshot path identifier;
- Python runtime/image digest;
- exact unittest arguments;
- harness build digest;
- receipt schema version;
- resource budget profile digest;
- environment allowlist profile;
- output byte limit.

It contains no tokens or credentials.

### 7.2 Child output

Child writes:
- structured runtime receipt;
- event stream digest;
- path/module snapshot digests;
- test discovery/result summary;
- child exit state;
- bounded stdout/stderr or their digests.

Child output is untrusted until parent validation. The child must not choose output filenames or write outside the designated mount.

### 7.3 Parent verification

Parent recomputes:
- source snapshot identity and blob hashes;
- receipt schema/digest;
- event sequence/drop reconciliation;
- path transition digest;
- module snapshot/alias invariants;
- discovered test IDs and result counters;
- child exit code and signal;
- output size/path allowlist;
- no credential or forbidden environment data in output.

If the child reports COMPLETE but any parent check fails, the parent rejects the receipt.

## 8. Test-suite compatibility gates

The source-only snapshot and container may change behavior if tests depend on:
- .git metadata or Git CLI;
- repository root discovery based on .git;
- writable files under source directories;
- home-directory configuration;
- network services or localhost ports;
- system packages or shared libraries;
- environment variables inherited from the runner;
- absolute checkout paths;
- external data files not included in the snapshot.

Before approving the source-only design, perform a static dependency audit of all discovered test modules and imported support modules for these assumptions. Do not infer that .git is unnecessary simply because the current test command does not mention Git.

If any test requires .git or writable source, classify the dependency and decide whether to replace it with an explicit test fixture, provide a sanitized read-only metadata stub, or reject the source-only option. Do not silently mount the full credential-bearing checkout as a workaround.

## 9. Option comparison and recommendation

| Criterion | Checkout with credentials disabled | Parent source-only materialization |
|---|---|---|
| No checkout token in Git config | must verify | child has no .git |
| Exact Git blob bytes | must verify checkout filters | directly preserved |
| .git metadata available | yes | no |
| Test compatibility | closer to current workflow | requires .git/write dependency audit |
| Child access to Git history/config | yes | no |
| Path/mode integrity | checkout semantics | explicit blob/tree manifest |
| Complexity | lower | higher |
| Least privilege | moderate | strongest |
| Recommended use | fallback | preferred |

## 10. Stop conditions

Do not launch the worker if:
- source snapshot is not complete/hash-verified;
- .git or credential file is mounted into the preferred source-only child;
- any token/secret is present in child environment or accessible filesystem;
- network mode or outbound denial cannot be verified;
- source mount is writable;
- resource limits are missing;
- image digest/runtime identity is unknown;
- dependencies would need installation inside the worker;
- test suite requires unapproved Git metadata or writes outside output;
- parent cannot validate child output;
- owner authorization is absent.

## 11. New finding codes

- SBOX001 — child receives .git directory or Git credentials.
- SBOX002 — child environment contains forbidden token/secret.
- SBOX003 — source snapshot is not raw-blob verified.
- SBOX004 — source mount is writable.
- SBOX005 — network isolation is absent or unverified.
- SBOX006 — resource limits are not effective.
- SBOX007 — container image/runtime is not pinned.
- SBOX008 — Docker socket or host service socket is mounted.
- SBOX009 — child output escapes the designated output mount.
- SBOX010 — test suite has an unreviewed .git or writable-source dependency.
- SBOX011 — parent cannot independently verify source/receipt identity.
- SBOX012 — source snapshot path set/modes differ from the pinned tree.

## 12. Acceptance requirements

- [ ] Parent verifies exact commit/tree/blob manifest.
- [ ] Child source snapshot excludes .git.
- [ ] Source files are raw-blob verified and read-only.
- [ ] Child environment is allowlisted and secret-free.
- [ ] No checkout token or credential file is mounted.
- [ ] Python image/runtime and dependencies are pinned.
- [ ] Network is disabled and denial is tested.
- [ ] Resource controls are effective and measured.
- [ ] Docker socket/host mounts are absent.
- [ ] Child can write only to bounded output/tmpfs.
- [ ] Parent verifies receipt and child exit independently.
- [ ] Test suite .git/path/write/network dependencies are audited.
- [ ] Instrumented discovery parity remains intact.
- [ ] Owner authorizes the runtime probe before execution.

These are future gates; no container, workflow, source snapshot or runtime probe was created.

## 13. Next batch

**Batch 361 — PR0 Test-Suite Filesystem, Git-Metadata, Environment and Network Dependency Audit.**

- Audit the complete test/support-module closure for .git/Git CLI use, source-tree writes, external files, environment reads, network and local services.
- Determine whether the source-only snapshot is compatible with the current unit-test suite.
- Separate legitimate test dependencies from accidental environment coupling.
- Define the minimum input/output mounts and environment allowlist for the worker.
- Documentation-only; no tests, workflow, container, runtime probe, source or infrastructure changes.

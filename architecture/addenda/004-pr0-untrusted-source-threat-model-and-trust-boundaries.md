# PR0 Untrusted Source Threat Model and Trust Boundaries — Supplementary Research Addendum 004

**Document ID:** MINDLOOM-ARCH-ADD-004  
**Classification:** Supplementary research addendum 004; does not advance the batch sequence  
**Status:** IN_RESEARCH / DRAFT — security architecture; no parser or CI changes  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Related scope:** PR0 source inventory, evidence graph, report integrity and security architecture.

---

## 1. Executive result

PR0 reads repository source and test files as untrusted data. Git provenance and syntactic validity do not make a file safe. Python's AST documentation warns that relatively small inputs can cause memory exhaustion, C stack exhaustion, interpreter crashes or excessive CPU consumption, and does not recommend parsing untrusted data without protective controls. AST-only processing is necessary but insufficient: PR0 needs process isolation, resource bounds, least privilege, path safety and independent output verification. See https://docs.python.org/3/library/ast.html.

The threat model covers malicious source/tests, malicious Git tree entries, symlinks/gitlinks/LFS pointers, path traversal, parser resource exhaustion, compromised dependencies/toolchain, CI privilege escalation, poisoned/stale artifacts and consumer confusion.

Initial policy: inspect immutable Git objects; never execute repository code; avoid archive extraction; do not fetch submodules or LFS objects implicitly; do not use persistent caches; run parsing in a resource-bounded unprivileged process.

## 2. Assets and trust boundaries

### 2.1 Protected assets

| Asset | Security objective |
|---|---|
| GitHub repository/branches | No unauthorized write, merge or workflow mutation |
| CI tokens and secrets | Never readable by parser/source input |
| Developer workstation | No untrusted source execution or filesystem escape |
| Production credentials/services | No network or credential access from PR0 |
| Source inventory | Exact commit/tree/blob provenance |
| Report digest/status | No forged COMPLETE status or substituted report |
| Last-known-good report | No overwrite by failed/stale run |
| Runner | Contain parser crash/resource exhaustion |
| Artifact store | No cross-run mixing, poisoning or unsafe deserialization |
| Learner/private content | Never included in source audit output |

### 2.2 Trust zones

- **T0 — Git metadata/source objects:** untrusted names, modes, blobs, commit metadata and paths.
- **T1 — Acquisition:** small trusted reader that validates immutable Git objects.
- **T2 — Parser worker:** isolated process receiving only validated source bytes and fixed config.
- **T3 — Report verifier:** validates worker output, schema, graph, invariants and digest.
- **T4 — Artifact publisher:** writes immutable generations and updates CURRENT.
- **T5 — Consumer:** independently validates source snapshot, digest and status.
- **T6 — CI control plane:** workflow, runner identity, tokens and artifact permissions.

Parser output remains untrusted until T3 validates it. No untrusted data may become executable instructions at any boundary.

### 2.3 Security objectives

1. Source is data only: never import, compile, execute, install or run it.
2. Parser exhaustion cannot compromise host or privileged CI context.
3. Paths cannot escape approved source/output roots.
4. Symlinks/submodules cannot redirect reads to arbitrary local files or remote repositories.
5. Reports bind to exact Git objects and cannot be silently substituted.
6. Partial/failed/stale artifacts cannot be accepted as COMPLETE.
7. Workflows use least privilege and no unnecessary secrets.
8. Diagnostics disclose no credentials, environment values or learner data.

## 3. Threat actors and attack scenarios

| Actor | Control | Attack |
|---|---|---|
| Malicious PR contributor | Source, tests, filenames, PR workflow changes | AST bomb, path/symlink trick, workflow injection |
| Compromised collaborator | Branch/workflow/config | weaken allowlist/isolation, forge report |
| Compromised dependency maintainer | Parser/schema/canonicalizer package | execute in trusted verifier |
| Malicious artifact producer | Report/archive bytes | parser confusion, traversal, digest/status forgery |
| Compromised runner | Process, memory, filesystem during job | steal token, alter output, forge receipt |
| Stale concurrent run | Valid old job completes late | replace CURRENT with obsolete snapshot |
| Operator error | Ref/path/environment/schema | audit wrong commit or publish incomplete evidence |

Assume attackers control arbitrary bytes in repository source and tests. Do not assume they can alter protected default-branch workflow or secrets unless the scenario explicitly grants that capability.

## 4. Git object and tree-entry validation

Git trees distinguish regular files, executable files, symlinks, directories and gitlinks/submodules. Symlink entries are blobs containing a target path; gitlinks identify submodule commits. See https://git-scm.com/docs/gitdatamodel.html.

### 4.1 Allowed entries

For the fixed Python source/test manifest, accept only:
- mode 100644 regular blob;
- mode 100755 executable blob only if the manifest explicitly permits it.

Reject or explicitly classify:
- mode 120000 symlink;
- mode 160000 gitlink/submodule;
- unexpected tree/object type;
- missing/duplicate manifest paths;
- paths unsafe on supported platforms.

Never follow symlinks. Do not dereference symlink targets. Do not recursively initialize submodules. If a future scope requires a submodule, pin repository identity, commit, trust decision and acquisition policy separately.

### 4.2 Integrity rules

- Pin full commit SHA and root tree SHA.
- Verify every tree path, mode, object type and object ID.
- Read blobs by immutable object ID rather than mutable working-tree paths where possible.
- Verify Git object hash using declared object format and independently compute raw SHA-256.
- Record Git object hash algorithm; do not assume SHA-1 forever.
- Branch/tag names are ref lookups only; resolve them to immutable commit/tree/blob IDs.
- A shallow or partial working tree is not evidence of complete source coverage unless all required objects are independently available and verified.

## 5. Path normalization and filesystem containment

Repository paths are untrusted data.

- Store report paths as normalized repository-relative POSIX paths.
- Reject absolute paths, drive prefixes, UNC paths, NUL, empty segments, dot segments and parent traversal.
- Reject ambiguous Unicode/path-normalization collisions.
- Preserve original Git path bytes in acquisition metadata where needed.
- Never concatenate an untrusted path directly into an output path.
- Map approved manifest paths to generated staging filenames or use safe component-based joining with containment verification.
- Use exclusive creation and no-follow semantics where supported.
- Reject pre-existing symlinks in staging/output roots.
- Verify actual root/parent identity before writes.
- Do not use string-prefix checks as path containment validation.

OWASP recommends server-side allowlisted identifiers rather than user-controlled filesystem paths and warns about traversal and symlink/hardlink behavior during archive extraction. See https://cheatsheetseries.owasp.org/cheatsheets/Path_Traversal_Prevention_Cheat_Sheet.html.

## 6. LFS, submodules and archives

### 6.1 Git LFS
- Do not fetch external LFS objects implicitly.
- If a required path is an LFS pointer blob, classify LFS_POINTER_UNRESOLVED and block COMPLETE.
- Never treat pointer text as source contents.
- Any future LFS policy must pin object SHA-256, size, remote origin and authorization.

### 6.2 Submodules
- Gitlink is not an ordinary source blob.
- Do not initialize/update submodules recursively.
- Record expected path/commit as out-of-scope or unresolved.
- Required submodule blocks COMPLETE until separately approved and pinned.

### 6.3 Archives
Preferred policy: no ZIP/TAR extraction; acquire Git objects directly.

If archive use becomes unavoidable:
- extract into a fresh isolated temporary directory;
- reject absolute paths, traversal, drive prefixes, duplicate normalized names and path collisions;
- reject symlinks, hardlinks, device files, FIFOs and special entries;
- cap entry count, per-entry/total uncompressed bytes, compression ratio and nesting;
- verify every resolved path remains within the extraction root;
- never follow extracted links;
- verify extracted bytes against known blob hashes.

OWASP documents Zip Slip and archive symlink attacks. See https://cheatsheetseries.owasp.org/cheatsheets/Path_Traversal_Prevention_Cheat_Sheet.html and https://wstg.owasp.org/latest/14-Business_Logic/09-Upload_of_Malicious_Files/.

## 7. Parser worker isolation

### 7.1 Process boundary

Use a separate worker process with:
- dedicated unprivileged OS/container identity;
- read-only source snapshot;
- write access only to a per-run output directory;
- no GitHub token, repository write credential, cloud secret or production environment;
- network disabled at process/container boundary;
- no database, provider or application service sockets;
- bounded CPU, memory, process count, file descriptors, wall time, stdout/stderr and output size;
- parent supervisor able to terminate and classify worker exit.

A thread is not an adequate boundary for interpreter crashes or process-level memory exhaustion.

### 7.2 No-execution invariant

The worker must not:
- import MindLoom modules;
- call importlib or dynamic import;
- use compile/exec/eval on source;
- instantiate engines;
- invoke capability loaders, handlers or lambdas;
- run tests, pytest, setup.py, build backends, package installation or repository scripts;
- load source-controlled plugins, parser configuration or custom vocabularies.

Only pinned trusted standard-library and approved parser/verifier dependencies may be imported. Dependency loading is part of the trusted computing base.

### 7.3 Resource controls

Configure and record limits for:
- raw source bytes per file and total;
- AST parse time per file;
- AST nodes and nesting/depth;
- traversal work units;
- candidate and proof graph counts;
- parser output and diagnostics bytes;
- process memory, CPU, file descriptors and child processes.

A post-parse AST node limit does not protect AST construction itself. Enforce OS-level process limits and file-size caps before parsing. Repeated crashes on identical bytes/config are deterministic failures; do not retry with larger limits automatically.

### 7.4 Crash containment

- Parent records worker exit code/signal and run ID.
- Worker crash means affected source is NOT_EVALUATED, never an empty AST or zero candidates.
- Worker replacement is bounded; repeated identical failure is terminal.
- Timeout/crash cannot publish COMPLETE.
- Keep only minimal redacted diagnostic metadata by default.

## 8. Trusted toolchain and dependencies

- Pin exact Python runtime/build and dependency lock.
- Prefer standard library for AST parsing/hashing where practical.
- Keep schema validator and JCS canonicalizer dependencies minimal and reviewed.
- Pin package hashes, not only version ranges.
- Never install packages using the untrusted repository's setup/build configuration.
- Do not let source-controlled config choose parser plugins, validator classes, import paths or custom vocabularies.
- Maintain a small SBOM for the parser/verifier environment.
- Same source/config/runtime must produce identical canonical report bytes; mismatch blocks publication.

A compromised parser dependency can falsify the inventory. Independent consumer verification and a minimal trusted computing base reduce but do not eliminate this risk.

## 9. CI trust and workflow policy

For untrusted PRs:
- prefer pull_request with read-only repository permissions;
- do not expose secrets to parser jobs;
- set explicit minimal permissions, preferably contents: read only;
- do not use pull_request_target to check out or execute PR-controlled code;
- do not run build/test/install commands from untrusted source in a privileged workflow;
- do not restore privileged caches into untrusted jobs;
- treat artifacts from untrusted workflows as untrusted input;
- separate report generation from any job needing secrets or write permissions;
- if a trusted publisher job exists, pass only inert report bytes and independently validate them.

GitHub warns that pull_request_target runs with elevated base-repository trust; checking out and running fork-controlled code in that context can expose secrets and tokens. Its secure-use guidance also emphasizes least privilege and workflow_run artifact trust. See:
- https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target
- https://docs.github.com/en/actions/reference/security/secure-use

The PR0 parser job should not require a write token. Documentation updates remain a separate explicitly authorized action.

## 10. Parser output and artifact consumer

Treat worker output as untrusted:
- parse with duplicate-key rejection;
- validate schema;
- enforce size/count limits again in parent;
- validate every path, node ID, edge endpoint and digest;
- recompute graph/status invariants;
- reject unknown critical record kinds/features;
- verify source snapshot and canonical digest;
- reject symlinks, traversal paths and executable serialization;
- never deserialize pickle or arbitrary object formats.

Consumers recompute COMPLETE/PARTIAL from evidence and policy. Producer status alone is not trusted.

## 11. Secrets and diagnostic redaction

Never include in canonical report:
- tokens, passwords, API keys or private keys;
- environment variable values or raw process environments;
- absolute home/workspace paths unless redacted;
- full stack traces or arbitrary source snippets;
- learner uploads, lesson content or personal data.

Use stable finding codes, opaque error IDs, safe relative paths and bounded exception class names. Secret masking is defense in depth, not a guarantee. The parser must never receive secrets.

## 12. Threat-to-control matrix

| Threat | Control | Verification evidence |
|---|---|---|
| AST resource exhaustion | isolated worker, OS limits, source caps | stress/kill tests |
| Source execution | AST-only grammar; no import/compile/exec | code audit and process observation |
| Symlink escape | reject mode 120000; no-follow writes | tree-entry mutation tests |
| Submodule substitution | reject gitlink or pin commit | manifest tests |
| LFS confusion | pointer detection; no implicit fetch | pointer fixture |
| Path traversal | component-based validation | traversal/UNC/drive/path collision suite |
| Archive Zip Slip | avoid archives; otherwise safe extraction | archive adversarial suite |
| Malicious workflow | read-only pull_request; no privileged execution | workflow review |
| Token exfiltration | no secrets in parser job | permission manifest |
| Dependency compromise | pinned hashes/minimal TCB | lockfile/SBOM |
| Forged COMPLETE | consumer recomputes status | status-forgery suite |
| Artifact substitution | source-bound digest/manifest | tamper/stale artifact tests |
| Stale publisher | generation CAS/lock | concurrent run race test |
| Diagnostic leakage | redaction/output limits | secret-canary tests |
| Compromised runner | acknowledge trust boundary; provenance controls | runner receipt review |

## 13. Security finding codes

- THR001 — source object mode/type is not an approved regular blob.
- THR002 — symlink or gitlink encountered in required source scope.
- THR003 — path traversal or path normalization collision.
- THR004 — LFS pointer encountered without approved object acquisition.
- THR005 — archive entry escapes extraction root or contains prohibited link/special file.
- THR006 — parser worker has network/secret/production access.
- THR007 — repository-controlled code was imported, executed or installed.
- THR008 — parser worker exceeded CPU/memory/time/output limits.
- THR009 — worker crash was misreported as successful empty output.
- THR010 — untrusted workflow runs with privileged token/secrets.
- THR011 — artifact contains unsafe path/symlink or executable serialization.
- THR012 — consumer trusted producer status without recomputation.
- THR013 — parser dependency/toolchain identity is unpinned.
- THR014 — diagnostic output contains secret/private environment data.
- THR015 — source manifest does not bind to exact commit/tree/blob identities.
- THR016 — untrusted workflow artifact promoted without independent validation.

## 14. Acceptance requirements before implementation approval

- [ ] Threat model and trust boundaries reviewed.
- [ ] Source acquisition uses immutable Git object identities.
- [ ] Required manifest rejects symlinks/gitlinks unless explicitly approved.
- [ ] LFS/submodule policy defaults to no implicit fetch.
- [ ] Parser worker has no network, secrets, database or production access.
- [ ] Worker is process/container isolated with measured limits.
- [ ] No application module import or execution path exists.
- [ ] Path validation is component-based and tested on Windows/POSIX.
- [ ] CI permissions and event triggers are least-privilege.
- [ ] No pull_request_target workflow executes untrusted checkout content.
- [ ] Worker output is revalidated by trusted parent/verifier.
- [ ] Consumers recompute status and digest.
- [ ] Diagnostics are bounded and redacted.
- [ ] Malicious source/tree/path/archive/artifact cases are reviewed.
- [ ] Toolchain/dependency lock and SBOM are reproducible.

These are design gates; no security test, parser worker or workflow was created or executed in this batch.

## 15. Open decisions

- Container, OS sandbox or both for parser worker.
- Supported OS/runner matrix and enforceable resource limits.
- Direct Git object acquisition versus trusted minimal checkout.
- Whether any required source path is currently symlink/gitlink/LFS; requires pinned-tree audit.
- Whether a separate publisher job is needed in PR0 v1.
- Validator/canonicalizer dependencies passing trusted-toolchain review.
- Whether unsigned receipts plus content digests suffice for initial internal audit.

## 16. **Next batch**

Batch 359 — Continue the PR0 source inventory and evidence-closure sequence.


**Batch 284 — PR0 Threat-Driven Adversarial Corpus, Resource Budgets and Isolation Verification Plan.**

- Translate threat scenarios into a bounded source-only adversarial corpus.
- Define AST/parser denial-of-service classes without publishing executable payloads.
- Specify measured resource-budget calibration and kill/recovery criteria.
- Define isolation verification evidence for filesystem, network, process, secrets and CI permissions.
- Documentation-only; no parser, tests, workflow, container or infrastructure changes.

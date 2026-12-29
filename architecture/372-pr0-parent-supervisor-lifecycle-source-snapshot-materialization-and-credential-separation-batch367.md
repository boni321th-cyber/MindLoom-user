# PR0 Parent Supervisor Lifecycle, Source Snapshot Materialization and Credential-Separation Protocol — Batch 367

**Document ID:** MINDLOOM-ARCH-372  
**Research batch:** 367  
**Status:** IN_RESEARCH / DRAFT — parent orchestration and source materialization protocol; no implementation  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned Git tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 360–371

---

## 1. Executive result

The parent supervisor is the trust boundary between GitHub credentials and the MindLoom test child. It must materialize a separate source-only snapshot, verify every Git blob and file mode, seal the snapshot read-only, launch the child with a minimal environment and no credentials, collect telemetry outside the child, validate the receipt, publish artifacts itself and clean up all temporary resources.

The pinned baseline was independently inspected through the recursive Git tree:
- tree response: `truncated=false`;
- total tree entries: 226;
- blobs: 208;
- directories: 18;
- file modes observed: `100644` for blobs and `040000` for tree entries;
- symlinks (`120000`): 0;
- submodules/gitlinks (`160000`): 0;
- case-folded path collisions: 0;
- unsafe absolute, dot-segment, backslash or NUL paths: 0;
- `.gitattributes`: absent;
- `.gitmodules`: absent;
- tracked environment template: `.env.example` only; no exact `.env` file or other `.env.*` file was present.

The tracked `.env.example` was inspected. It contains blank credential slots and a public Supabase project URL; it does not contain populated Groq, Supabase service-role, publishable-key or Google credential values. It can remain in a full tracked snapshot after the required secret scan. It must not be copied into a runtime `.env` file. The exact `.env` file remains forbidden.

This is static tree/source evidence, not proof that a future materializer or runtime sandbox works. The source snapshot and child remain uncreated.

## 2. Trust boundaries

### 2.1 Parent supervisor

The parent may:
- use a narrowly scoped GitHub token to resolve a commit/tree and fetch blobs;
- verify Git object IDs and SHA-256 digests;
- build a source snapshot outside the child;
- access the OCI runtime and configure the container;
- create the child environment from a strict allowlist;
- collect Python/OS telemetry and child exit status;
- validate and publish final artifacts.

The parent must not import or execute MindLoom application modules. Its own code, runtime and dependencies must be separately pinned and reviewed.

### 2.2 Child

The child receives only:
- immutable source snapshot at `/workspace/repo`;
- pinned runtime/dependency image;
- minimal non-secret environment;
- bounded TMPDIR;
- required standard runtime devices and libraries;
- read-only stdin/limited stdout/stderr pipes;
- no GitHub token, Git metadata, host socket, cloud credentials, provider key, HOME contents or writable artifact directory.

The child cannot:
- fetch source or dependencies;
- contact GitHub;
- change the source snapshot;
- access the parent workspace;
- write the final receipt or artifact;
- access the OCI runtime socket;
- request a broader environment or mount.

### 2.3 GitHub credential boundary

The GitHub token remains in the parent process only. The parent can use a token with `contents: read` for the source commit/tree/blob API. The PR0 source acquisition path does not require `actions: read`, package write, repository write, deployment or secret permissions.

The current `mindloom-tests.yml` workflow has `actions: read` at workflow scope because other jobs download prior benchmark artifacts. A future dedicated PR0 workflow should request only the permissions it needs. No workflow change is made here.

The current workflow uses `actions/checkout@v4`, whose default `persist-credentials` is true; v4 persists the token in local Git config until post-job cleanup. Therefore, if checkout is retained for source acquisition, the parent must use `persist-credentials: false` where possible and must still build a separate snapshot. The child must never receive the checkout directory or `.git`. [actions/checkout v4 documentation](https://github.com/actions/checkout/blob/main/README.md)

## 3. Parent supervisor state machine

The supervisor is a deterministic state machine. Each transition emits a parent-owned event and has a defined failure exit.

```text
CREATED
  -> AUTHORIZATION_CHECKED
  -> SOURCE_COMMIT_RESOLVED
  -> TREE_RESOLVED
  -> TREE_ENUMERATED
  -> BLOBS_FETCHED
  -> SNAPSHOT_STAGED
  -> SNAPSHOT_VERIFIED
  -> SNAPSHOT_SEALED
  -> IMAGE_VERIFIED
  -> HOST_PREFLIGHTED
  -> CONFORMANCE_PASSED
  -> CHILD_STARTED
  -> EVENTS_COLLECTED
  -> CHILD_EXITED
  -> RECEIPT_VERIFIED
  -> ARTIFACT_PUBLISHED
  -> CLEANED
  -> COMPLETE
```

Terminal states:
- `NOT_RUN`: authorization or precondition missing;
- `FAILED_SOURCE`: source commit/tree/blob cannot be verified;
- `FAILED_POLICY`: host/runtime policy does not pass;
- `FAILED_CONFORMANCE`: minimal conformance child fails a required negative control;
- `FAILED_CHILD`: test child exits non-zero;
- `TIMEOUT`: parent deadline terminates child;
- `CANCELLED`: owner or workflow cancellation;
- `INCOMPLETE`: event loss, parent crash, cleanup failure or incomplete receipt;
- `COMPLETE`: only after artifact verification and cleanup.

Every failure state enters the cleanup path. No state transition is inferred from child stdout.

## 4. Source acquisition protocol

### 4.1 Commit resolution

1. Resolve the exact commit SHA from the workflow event/ref.
2. Validate that the SHA is a full 40-character object ID for this repository.
3. Fetch the commit object and record its tree SHA.
4. Bind run ID to repository, commit SHA, tree SHA and source acquisition time.
5. Never follow a moving branch name after this step.

The source baseline for this research batch is:
- commit: `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`;
- tree: `60c7a46e0a10fffacf5b85f347ea25ff51f5c875`.

### 4.2 Tree enumeration

Request the recursive Git tree for the pinned tree SHA.

If GitHub returns `truncated=true`:
- do not use the partial recursive response;
- fetch each subtree recursively using its tree SHA;
- preserve the parent path prefix;
- reconcile the full path set against every tree entry;
- require all subtree requests to complete;
- compute a canonical complete manifest digest.

A partial tree is a fatal source-integrity failure, not a smaller acceptable source snapshot.

### 4.3 Tree path and mode validation

For each entry:
- accept only blob and tree object types;
- accept regular file modes `100644` and `100755` only after checking the exact mode;
- reject symlink mode `120000` unless a future explicit symlink policy is approved;
- reject submodule/gitlink mode `160000` unless a future submodule manifest is pinned and verified;
- reject unknown/special modes;
- reject absolute paths, `.`/ `..` segments, backslashes, NUL/control characters and duplicate/case-folded collisions;
- preserve exact path bytes and case; do not normalize or rewrite Unicode path names;
- sort manifest entries deterministically by UTF-8 path bytes.

Pinned baseline evidence:
- 226 total entries / 208 blobs / 18 trees;
- no symlink or submodule modes;
- no case-folded collisions;
- no unsafe paths;
- no executable file modes (only `100644` regular blobs).

### 4.4 Blob acquisition

For every blob:
1. fetch the blob object by its exact SHA from the pinned tree;
2. decode the API's base64 content without newline or text normalization;
3. verify byte length against the tree's `size`;
4. recompute the Git blob object ID using the repository object format;
5. compute an independent SHA-256 over raw bytes;
6. reject if either object ID or size mismatches;
7. record path, mode, blob SHA, byte length and SHA-256.

Do not decode and re-encode source text. CRLF/LF, encoding and binary bytes must be preserved exactly.

### 4.5 Git LFS and generated pointer detection

- inspect `.gitattributes` and all path filters;
- scan every blob for the canonical Git LFS pointer prefix;
- if a pointer is found, either materialize and verify the referenced LFS object in the parent or fail source completeness;
- do not pass an unresolved pointer as if it were the actual file;
- do not download LFS data from inside the child.

Pinned baseline:
- `.gitattributes` is absent;
- 14 small 100–200 byte optional manifest files were inspected and none contains the LFS pointer header;
- the materializer must still scan all blobs, because the targeted manual sample is not a substitute for the runtime's complete pointer scan.

## 5. Environment-file handling correction

Batch 364 initially described excluding every `.env` variant. The pinned tree inspection shows one tracked `.env.example` template, so that wording is refined here.

Policy:
- exclude exact `.env`;
- exclude all secret-bearing `.env.*` files;
- include tracked `.env.example` only after a secret scan confirms it contains no populated credential values;
- never rename `.env.example` to `.env`;
- never call `load_dotenv()` from the parent;
- never use `.env.example` values to populate the child environment;
- do not copy host `.env`, HOME or shell environment files.

The current `.env.example` contains empty values for `GROQ_API_KEY`, Supabase keys and Google credentials, and a public Supabase project URL. The project URL is configuration, not an authentication secret. The source snapshot should preserve the tracked template unchanged, with a separate manifest record that its secret scan passed.

## 6. Source snapshot materialization

### 6.1 Staging

- create a fresh parent-owned staging directory outside the checkout workspace;
- create directories from validated path segments only;
- create each file exclusively (no overwrite, no symlink following);
- write exact blob bytes;
- set the Git file mode;
- flush and fsync each file;
- verify byte length, Git blob SHA and SHA-256 after writing.

Use descriptor-relative filesystem operations and no-follow semantics where available. Do not trust a path after only a string-prefix check.

### 6.2 Snapshot manifest

Canonical manifest fields:
- schema version;
- repository identity;
- commit SHA and tree SHA;
- tree response/truncation status;
- path, object type, mode, Git blob SHA, size and SHA-256 for each file;
- symlink/submodule/LFS scan outcomes;
- environment-file classification;
- total entry/blob/byte counts;
- manifest SHA-256.

Manifest canonicalization:
- UTF-8;
- deterministic path-byte order;
- stable key order;
- no timestamps inside the content digest;
- no machine-specific absolute path in the digest payload.

### 6.3 Verification and sealing

Before publication:
- re-read every staged file and recompute both hashes;
- reconcile staged path/mode set with the Git tree;
- reject unexpected files;
- reject missing files;
- reject altered permissions;
- ensure there are no symlinks or special files;
- run the secret-file scan on the snapshot;
- compare the canonical manifest digest to the parent-held expected digest.

Then:
- fsync directories;
- make the snapshot read-only;
- atomically rename staging to the final source-snapshot path;
- mount that final path read-only into the child;
- retain the manifest outside the child.

A read-only file mode alone is not sufficient; the OCI mount itself must be read-only.

### 6.4 Why not use the checkout directory directly?

The checkout directory may contain:
- `.git/config` with persisted GitHub credentials;
- untracked runner artifacts;
- cached dependencies;
- temporary files;
- local secrets;
- build outputs;
- mutable state from earlier workflow steps.

The source-only snapshot is the only repository path visible to the child.

## 7. Dependency image and pre-child preparation

All Python packages must be installed in a separate image-build stage before the child starts.

Requirements:
- exact CPython patch/build and ABI;
- immutable OCI image digest;
- package lock with exact versions and hashes;
- preinstalled base and required science-core dependencies;
- no pip/uv/conda install inside the child;
- no user site-packages;
- no package cache or writable site-packages;
- no runtime dependency resolution;
- no network access from child.

The image-build stage is a separate supply-chain step and has its own digest/attestation. A successful image build does not imply that the runtime child can access the image registry.

## 8. Child creation and credential separation

Before launch, the parent creates a new environment object from an explicit allowlist:
- PATH to pinned runtime executables;
- HOME to empty private path;
- TMPDIR;
- LANG/LC_ALL/TZ;
- MINDLOOM_RAG_DB;
- MINDLOOM_AUDIO_CACHE_DIR;
- MINDLOOM_ALLOWED_ORIGINS.

No host environment copy and no inherited variables.

Explicitly absent:
- GITHUB_TOKEN, GH_TOKEN, ACTIONS_RUNTIME_TOKEN;
- checkout token files and Git credential helpers;
- GROQ_API_KEY and Gemini credentials;
- SUPABASE_* and DATABASE_URL;
- SSH_AUTH_SOCK and cloud credentials;
- HTTP_PROXY/HTTPS_PROXY/ALL_PROXY;
- Docker/Podman/containerd socket variables;
- developer PYTHONPATH/PYTHONHOME and user-site configuration.

The parent creates the child using the OCI runtime API. The child receives no runtime control socket and no parent filesystem mount except the read-only source snapshot and bounded TMPDIR.

The parent may continue using GitHub credentials after the child exits to upload a verified artifact. Credentials must never be forwarded to the child or included in its event logs.

## 9. Parent/child lifecycle contract

### 9.1 Before child start
- authorization is present;
- commit/tree/blob manifest is verified;
- source snapshot is sealed;
- image digest and dependency lock are verified;
- host preflight is GO;
- minimal conformance child is PASS;
- environment/mount/network/seccomp/cgroup policy digests are frozen.

### 9.2 During execution
- parent starts event collector before child;
- parent records container ID, PID namespace and cgroup path;
- child gets bounded stdout/stderr and telemetry channels;
- parent enforces timeout and output/event caps;
- parent observes child process and cgroup state;
- no automatic retry of a failed test run under the same run ID.

### 9.3 After child exit
- parent waits for all child tasks to exit;
- parent drains remaining telemetry;
- parent records exit code/signal/OOM/timeout;
- parent verifies event sequence/hash chain and no overflow;
- parent verifies source digest unchanged;
- parent verifies all child writes stayed in TMPDIR;
- parent validates test report schema and output size;
- parent performs secret scan/redaction before publication.

Only the parent can write the final report.

## 10. Cancellation, crash and cleanup

| Failure | Required action | Final state |
|---|---|---|
| GitHub API error/rate limit | Bounded GET retry with backoff; no child start | NOT_RUN or FAILED_SOURCE |
| Truncated tree not reconciled | Abort materialization | FAILED_SOURCE |
| Blob hash/size mismatch | Delete staging; preserve failure evidence | FAILED_SOURCE |
| Snapshot contains unapproved file | Delete staging; do not launch | FAILED_SOURCE |
| Host preflight not GO | Do not launch child | NOT_RUN |
| Conformance control fails | Destroy conformance child; do not launch tests | FAILED_POLICY |
| Child timeout | Terminate container/process group; collect final events | TIMEOUT |
| Child non-zero exit | Collect evidence; do not retry automatically | FAILED_CHILD |
| Parent collector pipe failure | Terminate child; mark event stream incomplete | INCOMPLETE |
| Parent crash | No final receipt can be trusted | INCOMPLETE |
| Artifact schema/hash/secret scan fails | Do not publish artifact | INCOMPLETE |
| Cleanup fails | Preserve cleanup failure and destroy ephemeral runner | INCOMPLETE |
| Owner cancels | Stop child, drain evidence, cleanup | CANCELLED |

Cleanup is idempotent. The parent must not remove the source snapshot until the child is confirmed stopped and the final receipt has recorded the snapshot digest. After the receipt is published, delete temporary source/DB/audio paths according to retention policy. No persistent test database or audio cache is reused across runs.

## 11. Artifact publication

The child has no `/out` mount. The parent:
1. receives stdout/stderr and telemetry through bounded pipes;
2. validates test result schema and run/source/policy identity;
3. validates event-chain digest and no dropped events;
4. checks child exit/timeout/OOM status;
5. verifies no source write or path escape;
6. scans output for secret-like values and strips disallowed details;
7. writes the final artifact to a parent-owned temporary path;
8. fsyncs and atomically renames it;
9. uploads only the validated artifact using parent credentials.

Artifact contents:
- source commit/tree/manifest digest;
- runtime image and dependency lock digests;
- policy and telemetry digests;
- preflight/conformance status;
- test counts and outcomes;
- event counts, hash-chain root and missing telemetry list;
- resource metrics and exit status;
- cleanup status.

Do not publish full event arguments, HTTP payloads, audio bytes, learner content or secrets.

## 12. Materialization and lifecycle findings

- SNAP001 — recursive tree response truncated or incomplete.
- SNAP002 — blob SHA/size/raw-byte verification mismatch.
- SNAP003 — unsupported symlink/submodule/special file encountered.
- SNAP004 — path traversal, case-fold collision or invalid path.
- SNAP005 — unresolved Git LFS pointer.
- SNAP006 — unapproved .env or secret-bearing file.
- SNAP007 — .env.example copied as active runtime configuration.
- SNAP008 — checkout .git or credential path exposed to child.
- SNAP009 — source snapshot differs from tracked tree path/mode set.
- SNAP010 — source snapshot is not mounted read-only.
- SNAP011 — child receives unapproved environment variable or mount.
- SNAP012 — child can access GitHub/runtime/host socket.
- SUP001 — parent state transition invalid or skipped.
- SUP002 — parent supervisor imports or executes application code.
- SUP003 — child starts before all preconditions pass.
- SUP004 — child output is written to parent-owned artifact path.
- SUP005 — event collection starts after child execution.
- SUP006 — child/descendant remains after timeout/cancellation.
- SUP007 — parent cannot verify receipt/source/policy identity.
- SUP008 — cleanup failure or stale temp data remains.
- SUP009 — parent retries a non-idempotent test run without a new run ID.
- SUP010 — artifact published before integrity/secret validation.

## 13. Acceptance gates

- [ ] Exact commit and tree are pinned before any blob is fetched.
- [ ] Recursive tree is complete or all subtrees are reconciled.
- [ ] Every blob's mode, size, Git object ID and SHA-256 are verified.
- [ ] Symlink, submodule, LFS and path safety checks complete.
- [ ] Pinned baseline tree count is 226 entries / 208 blobs / 18 directories.
- [ ] Tracked .env.example is reviewed; exact .env and secret-bearing env files are excluded.
- [ ] Snapshot contains no .git, untracked files, credentials or runtime artifacts.
- [ ] Snapshot is atomically sealed and mounted read-only.
- [ ] Parent token has minimum source-read scope and never enters child.
- [ ] Child environment is constructed from allowlist, not inherited.
- [ ] Dependencies are preinstalled in digest-pinned image; child has no package network.
- [ ] Host preflight and conformance child are PASS before test child launch.
- [ ] Parent collector is active before child start.
- [ ] Parent enforces timeout/output/event/resource caps.
- [ ] Parent independently verifies child exit, receipt, source digest and write paths.
- [ ] Child cannot write final artifact.
- [ ] Cancellation/crash/timeout/cleanup failure produces non-PASS state.
- [ ] No runtime or workflow changes occur without separate approval.

No source snapshot, supervisor, runtime, workflow, tests, dependency lock, database, migration, merge or deployment was created or changed.

## 14. References

1. GitHub Git Trees API: https://docs.github.com/en/rest/git/trees
2. GitHub Git Blobs API: https://docs.github.com/en/rest/git/blobs
3. GitHub actions/checkout v4 credential behavior: https://github.com/actions/checkout/blob/main/README.md
4. GitHub actions/checkout inputs and default persist-credentials: https://github.com/actions/checkout/blob/main/action.yml
5. Git LFS pointer format: https://github.com/git-lfs/git-lfs/blob/main/docs/spec.md
6. OCI Runtime Specification: https://github.com/opencontainers/runtime-spec
7. Linux no_new_privs: https://docs.kernel.org/userspace-api/no_new_privs.html

## 15. Next batch

**Batch 368 — PR0 Source Snapshot Adversarial Integrity Catalogue and Materializer Acceptance Tests.**

- Define mutation/adversarial cases for truncated trees, blob tampering, path traversal, mode confusion, case collisions, symlinks, submodules, LFS pointers and env-file injection.
- Specify exact expected failure codes, cleanup outcomes and no-child-start guarantees.
- Define independent source snapshot reproducibility checks across two clean parent environments.
- Define the materializer gold manifest and path/mode/blob parity report.
- Documentation-only; no materializer implementation or tests.

# PR0 Source Manifest Acquisition, Repository-Root Containment and Symlink/Path Threat Model — Batch 270

**Document ID:** MINDLOOM-ARCH-275  
**Research batch:** 270  
**Status:** IN_RESEARCH / DRAFT — source acquisition and path-security specification; no implementation authorized  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 268–274

---

## 1. Executive result

PR0 must bind its source manifest to one immutable Git commit and exact Git blob objects. It must not scan an arbitrary working tree and then claim the result represents a commit.

**Preferred acquisition design:** use Git's object database inside the CI checkout:
1. resolve and verify the exact 40-character commit;
2. obtain the commit's tree;
3. enumerate tree entries with their Git modes and object IDs;
4. select only explicit manifest paths;
5. reject symlinks, submodules, missing paths and unexpected object types;
6. read source bytes by blob object ID using Git's object database;
7. verify blob size, Git blob identity and raw SHA-256;
8. parse only those verified bytes.

This avoids following filesystem symlinks and avoids working-tree transformations, line-ending conversion and Git clean/smudge filters. If the Git object database or required metadata is unavailable, the parser must fail closed; it must not silently fall back to reading a mutable working-tree path.

The current GitHub connector can fetch a file by commit ref and returns a Git blob SHA, but the available connector actions do not expose a recursive Git tree/mode listing. Therefore, the exact Git mode/symlink check belongs in the local CI checkout preflight using Git plumbing commands. The GitHub fetch result alone is insufficient to certify that no symlink was followed.

## 2. Source identity layers

Three identities must be recorded separately:

| Identity | Meaning | Source |
|---|---|---|
| Commit SHA | Immutable repository commit | Git commit object |
| Tree SHA | Exact repository tree snapshot referenced by commit | Commit's tree object |
| Blob SHA | Git object identity for exact file bytes | Tree entry |
| Raw SHA-256 | Independent digest of file content bytes | SHA-256 over cat-file bytes |

Git blob SHA and raw SHA-256 are not interchangeable. Git blob IDs use Git's object framing and hash algorithm; raw SHA-256 is computed over the content bytes only. Store both.

The manifest must bind:
- repository owner/name;
- full commit SHA;
- full tree SHA;
- normalized path;
- Git mode;
- object type;
- blob SHA;
- raw SHA-256;
- byte length;
- required/optional classification;
- parse status.

## 3. Exact-commit acquisition protocol

### 3.1 Preflight
- Require the full immutable commit SHA in configuration; branch names are not acceptable as final source identity.
- Resolve the repository root from the checked-out project root, not from current working directory.
- Verify Git is available and the exact commit object exists locally.
- Disable replacement-object interpretation for the audit process.
- Do not fetch missing objects from the network during parser execution.
- Fail if shallow checkout or missing object data prevents complete tree inspection.
- Record Git version and object format (SHA-1 or SHA-256) in the execution receipt.
- Verify the repository identity matches the configured owner/name and expected remote metadata where available; do not log credential-bearing remote URLs.

### 3.2 Tree enumeration
Use Git plumbing in argument-array form, never shell interpolation:
- resolve the commit object;
- obtain its tree object;
- enumerate all tree entries recursively with NUL-delimited output;
- parse mode, object type, object ID and raw path bytes;
- compare the explicit source manifest against the enumerated tree.

Expected source-file modes:
- 100644 — regular non-executable file;
- 100755 — regular executable file, only if the manifest explicitly allows it.

Reject for source inputs:
- 120000 — symbolic link;
- 160000 — gitlink/submodule;
- tree object where a blob is expected;
- missing path;
- unexpected file mode;
- path bytes that cannot be decoded under the repository's path policy.

### 3.3 Blob acquisition
- Read bytes by exact blob object ID, not by joining the path to the working tree.
- Enforce per-file and aggregate byte limits before accepting content.
- Confirm byte count equals the Git tree entry size.
- Compute raw SHA-256 over the exact blob bytes.
- Compare the blob object ID returned by tree enumeration with the expected source manifest if a baseline manifest exists.
- Do not run Git filters, LFS smudge, newline conversion or text decoding before hashes are computed.
- Reject Git LFS pointer content for required Python source files unless LFS is explicitly part of a separately approved source contract.
- Do not fetch submodules or LFS content.

## 4. Safe Git subprocess boundary

- Invoke Git with an argument list, never shell=True.
- Use an explicit working directory pinned to the repository root.
- Sanitize environment variables; do not inherit arbitrary GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE, GIT_OBJECT_DIRECTORY, GIT_ALTERNATE_OBJECT_DIRECTORIES or config overrides.
- Set GIT_OPTIONAL_LOCKS=0.
- Set GIT_NO_REPLACE_OBJECTS=1 or use the equivalent global option for every Git command.
- Set a bounded timeout and cap stdout/stderr bytes.
- Use read-only commands only; no checkout, reset, clean, fetch, pull, submodule update, worktree or index mutation.
- Record command identity and exit status, but redact environment and remote credentials.
- If Git returns ambiguous/malformed tree output, fail closed.

The exact command strings and output parser must be reviewed before implementation. Commands must use NUL delimiters because repository paths may contain whitespace, tabs or newlines.

## 5. Path normalization and containment

### 5.1 Manifest path grammar

The source manifest should use repository-relative POSIX paths only:
- forward slash separators;
- no leading slash;
- no drive letters or UNC prefixes;
- no backslash;
- no empty, "." or ".." path segments;
- no NUL;
- no percent-decoding or URL decoding;
- exact case-sensitive match to the Git tree path.

The manifest should be explicit and version-controlled. Do not use a broad glob such as all Python files as the required source set; a glob can silently expand the audit scope when new files are added.

### 5.2 Root containment

The preferred blob-by-object-ID approach does not resolve source paths on the host filesystem. This removes the primary symlink traversal risk.

If a local path-based fallback is ever proposed:
- resolve the root once;
- resolve each candidate without allowing missing final components;
- verify the resolved path remains beneath the canonical root;
- reject any symlink component, including symlinks that resolve back inside the root;
- reject junctions/reparse points on Windows;
- open with no-follow semantics where supported;
- compare file identity before and after reading;
- fail on any race or platform where the guarantee cannot be enforced.

Path-based fallback is not part of the recommended PR0 design.

## 6. Symlink and submodule threat model

| Threat | Example | Required response |
|---|---|---|
| Symlink escape | source path links to /etc or workspace secret | reject mode 120000 before reading |
| In-root symlink | source file points to another repository file | reject; do not dereference |
| Symlink chain | path component links through multiple targets | reject first symlink |
| Windows junction/reparse point | directory junction leaves root | path fallback forbidden unless reparse checks are enforced |
| Submodule pointer | source manifest points inside a gitlink | reject mode 160000 |
| LFS pointer | Python path stores LFS pointer rather than source | reject required source unless separately approved |
| Case collision | Foo.py and foo.py on case-sensitive tree | detect before any Windows checkout path use |
| Unicode-normalization collision | paths differ by normalization form | preserve raw path bytes; reject ambiguous normalization collisions |
| Traversal | ../secret.py | reject manifest path before Git lookup |
| Absolute path | C:\secret.py or /etc/passwd | reject |
| Git replace refs | replacement object changes commit interpretation | disable replacement objects |
| Alternate object database | object resolution points outside intended checkout | sanitize Git object environment |
| Partial/shallow clone | missing tree/blob objects | fail; do not auto-fetch |
| Working-tree tampering | file differs from commit blob | ignore working-tree bytes; use blob object |
| Filter transformation | CRLF/smudge changes content | hash raw blob bytes, no filters |

## 7. Cross-platform path collisions

Git paths are byte sequences. Windows and some macOS filesystems may apply case-insensitive or Unicode-normalization behavior that differs from Git's path identity.

The PR0 source manifest is currently composed of ASCII repository paths. Enforce that constraint unless a future path requires Unicode.

Before materializing any path on a filesystem:
- reject case-fold collisions across the entire manifest;
- reject path components with Windows reserved names or trailing dot/space if local materialization is unavoidable;
- reject Unicode normalization collisions;
- preserve original Git path bytes and normalized report representation separately.

The object-database reader should not need to materialize the source paths at all.

## 8. Completeness and missing-file behavior

- Every required manifest path must exist exactly once in the selected tree.
- Every required path must be a regular blob with an allowed mode.
- A required file missing from the tree is fatal source-integrity failure.
- An optional file missing is recorded as OPTIONAL_MISSING; it cannot satisfy a required invariant.
- Duplicate manifest paths are configuration errors.
- Two paths mapping to the same normalized report path are a configuration error.
- Unexpected extra files do not silently enter the parser; they are outside manifest scope. A separate tree-drift finding may report them if the manifest explicitly defines an expected directory set.
- A file with a changed blob SHA or raw SHA is a source snapshot change, not a parser success.
- No partial source manifest may be labelled COMPLETE.

## 9. GitHub API vs local Git object acquisition

The connected GitHub file fetch has already verified:
- exact main commit 58b2f5a... at Batch 263;
- individual source file blob SHAs for 41 critical files.

However, file fetch alone does not provide all recursive tree modes needed for symlink/submodule classification. The GitHub connector action inventory available in this conversation does not expose a read-tree endpoint. Therefore:
- use the GitHub connector for branch/commit metadata and independent file SHA checks;
- use the exact CI checkout's Git object database for full recursive tree/mode acquisition;
- do not use the GitHub file-content response as a substitute for mode verification;
- do not use public web search to infer repository tree contents;
- do not claim tree/symlink verification until the CI preflight records it.

## 10. Source manifest acceptance matrix

| Test | Expected outcome |
|---|---|
| Exact commit exists | pass |
| Branch name supplied without commit resolution | fail |
| Commit SHA malformed | fail |
| Tree object missing | fail |
| Required path absent | fail |
| Required path appears twice in manifest | fail |
| Git mode 100644 | accept |
| Git mode 100755 where not allowlisted | fail |
| Git mode 120000 | fail |
| Git mode 160000 | fail |
| Tree entry type not blob | fail |
| Blob byte count mismatch | fail |
| Raw SHA-256 mismatch | fail |
| Git blob SHA mismatch | fail |
| Git LFS pointer in required source | fail |
| Path includes .., absolute prefix or backslash | fail |
| Case-fold collision | fail |
| Unicode normalization collision | fail |
| Missing optional path | partial/optional missing |
| Missing required object in shallow checkout | fail; no network fetch |
| Working-tree file differs from blob | ignore working tree; use blob bytes |
| Git replacement object configured | disable and verify |

## 11. Findings to add to Document 271

- SRC014 — Git commit or tree object unavailable.
- SRC015 — required Git tree path missing or duplicated.
- SRC016 — source tree entry is a symlink.
- SRC017 — source tree entry is a submodule/gitlink.
- SRC018 — unexpected Git object type or mode.
- SRC019 — blob byte length mismatch.
- SRC020 — Git LFS pointer encountered for required source.
- SRC021 — manifest path traversal/absolute/backslash/invalid segment.
- SRC022 — case-fold or Unicode-normalization path collision.
- SRC023 — Git object replacement/alternate object environment not safely disabled.
- SRC024 — required blob unavailable in shallow/partial checkout.
- SRC025 — repository path encoding is unsupported.

## 12. Open decisions

- Whether the PR0 CI runner will use Git SHA-1 object format only or support Git SHA-256 repositories.
- Exact source manifest path list and whether tests/requirements files are all required or some optional.
- Whether unexpected files in selected source directories should be reported as drift or remain outside the explicit manifest.
- Whether Windows path collision checks are required if source is never materialized.
- Final Git subprocess timeouts and output caps after measuring tree size.
- Owner approval and PR0 implementation authorization remain pending.

No Git commands were run in the application repository during this research batch. No source, test, dependency, schema, parser, workflow, API, database, migration, merge or deployment changed.

## 13. Next batch

**Batch 271 — PR0 Source Manifest Coverage, Explicit Path Set and Commit-to-Report Traceability Matrix.**

- Freeze the proposed exact source path set by subsystem and evidence purpose.
- Map each manifest file to one or more extractor IDs and expected record kinds.
- Define expected vs optional files and directory drift behavior.
- Define source-span traceability from raw Git blob bytes to extracted record and report finding.
- Documentation-only; no manifest file or implementation created.

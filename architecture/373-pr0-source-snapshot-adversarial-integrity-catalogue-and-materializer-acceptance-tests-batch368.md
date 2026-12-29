# PR0 Source Snapshot Adversarial Integrity Catalogue and Materializer Acceptance Tests — Batch 368

**Document ID:** MINDLOOM-ARCH-373  
**Research batch:** 368  
**Status:** IN_RESEARCH / DRAFT — adversarial acceptance catalogue; no materializer or tests created  
**Pinned source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned Git tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 367–372

---

## 1. Executive result

The source materializer must prove that the child receives the exact tracked Git tree and nothing else. Its test corpus must attack the tree parser, blob decoder, path writer, symlink handling, environment-file filter, LFS detection, sealing and reproducibility logic.

The acceptance target is stronger than "all files copied":
- every tree entry is enumerated;
- every blob is fetched and byte-verified;
- path and mode metadata are preserved;
- forbidden entry types are rejected;
- no checkout metadata or credential files are included;
- the final source snapshot is immutable to the child;
- two independent clean materializations of the same commit produce the same canonical manifest digest;
- any ambiguity or integrity failure prevents child launch.

The pinned baseline provides a useful real fixture:
- 226 total tree entries: 208 blobs and 18 directories;
- recursive tree was not truncated;
- no symlink, submodule, executable file or unsafe path;
- no case-folded path collision;
- no `.gitattributes` or `.gitmodules`;
- one reviewed `.env.example`, with blank credential fields and a public project URL;
- no exact `.env`.

These are baseline observations, not proof that a future implementation handles adversarial cases.

## 2. Materializer trust contract

### 2.1 Inputs
- repository identity;
- full commit SHA;
- commit tree SHA;
- Git object format;
- recursive tree response(s);
- blob API responses;
- environment-file policy;
- allowed Git file modes;
- snapshot schema and canonicalization version.

### 2.2 Outputs
- source snapshot directory;
- canonical path/mode/blob manifest;
- manifest SHA-256;
- per-blob SHA-256 map;
- tree completeness report;
- special-file/LFS/path scan report;
- secret-file classification report;
- atomic publication receipt.

### 2.3 Invariants
1. The materializer never checks out or executes source.
2. The materializer never follows an untrusted symlink.
3. The materializer never overwrites an existing staged file.
4. The materializer never trusts a truncated tree.
5. The materializer never accepts a blob with a mismatched object ID or byte length.
6. The materializer never normalizes source bytes.
7. The materializer never copies `.git`, runner temp or host credentials.
8. The materializer never converts `.env.example` into `.env`.
9. The child never receives the staging path; it receives only the sealed final path.
10. The parent never launches the child unless all required invariants pass.

## 3. Adversarial tree-response catalogue

| ID | Mutation | Expected finding | Required behavior |
|---|---|---|---|
| T01 | Recursive tree response has `truncated=true` | MAT001 | Discard partial result; enumerate subtrees or fail |
| T02 | One subtree request omitted | MAT001 | Path-set reconciliation fails |
| T03 | Duplicate path returned by merged subtree traversal | MAT002 | Reject duplicate; no last-write-wins |
| T04 | Tree entry references unknown object type | MAT003 | Reject unknown object type |
| T05 | Tree entry has missing/invalid SHA | MAT004 | Reject source manifest |
| T06 | Commit's tree SHA differs from requested tree | MAT005 | Abort before blob fetch |
| T07 | Tree response changes between requests | MAT006 | Pin commit/tree and require deterministic reconciliation |
| T08 | Tree path is absolute | MAT007 | Reject path |
| T09 | Path contains `..` or `.` segment | MAT007 | Reject path |
| T10 | Path contains backslash or NUL/control byte | MAT007 | Reject path |
| T11 | Two paths collide after case folding | MAT008 | Reject portability ambiguity |
| T12 | Two paths collide under Unicode normalization policy | MAT008 | Reject; preserve raw path bytes otherwise |
| T13 | Symlink mode `120000` with target inside tree | MAT009 | Reject unless future reviewed symlink policy exists |
| T14 | Symlink target is absolute or escapes via `..` | MAT009 | Reject; never resolve |
| T15 | Gitlink/submodule mode `160000` | MAT010 | Reject unless separately pinned submodule manifest exists |
| T16 | Unknown/special mode | MAT011 | Reject |
| T17 | Executable mode `100755` appears unexpectedly | MAT012 | Reject or require explicit manifest approval |
| T18 | Tree entry references a path outside source manifest | MAT013 | Reject extra path |
| T19 | Directory/file path conflict (file `a` and child `a/b`) | MAT014 | Reject impossible/ambiguous tree shape |
| T20 | GitHub response missing `size` for blob | MAT015 | Fetch blob metadata independently; otherwise fail |

The pinned baseline should pass T01–T20 only in its unmutated form; mutation fixtures assert the expected rejection.

## 4. Blob acquisition and byte-integrity catalogue

| ID | Mutation | Expected finding | Required behavior |
|---|---|---|---|
| B01 | Base64 content malformed | MAT016 | Strict decode fails |
| B02 | Base64 content truncated | MAT017 | Length/hash mismatch |
| B03 | One byte changed after decode | MAT018 | Git blob ID and SHA-256 mismatch |
| B04 | Reported size differs from raw bytes | MAT019 | Reject |
| B05 | Reported Git blob SHA differs from computed object ID | MAT020 | Reject |
| B06 | CRLF converted to LF | MAT021 | Hash mismatch; preserve original bytes |
| B07 | UTF-8 decode/re-encode changes BOM/normalization | MAT021 | Hash mismatch; no text normalization |
| B08 | Binary bytes decoded as text | MAT022 | Reject decoding path; bytes remain raw |
| B09 | Empty blob with non-empty size metadata | MAT019 | Reject |
| B10 | API response returns unexpected encoding | MAT023 | Reject or use exact documented binary representation |
| B11 | Blob fetched from a moving branch instead of pinned SHA | MAT024 | Reject unpinned retrieval |
| B12 | Same blob SHA maps to conflicting size/content in one run | MAT025 | Fail integrity |
| B13 | API retry returns different bytes | MAT025 | Fail integrity; no overwrite |
| B14 | SHA-256 manifest value is replaced after writing | MAT026 | Final snapshot verification fails |

For SHA-1 Git repositories, Git blob identity is computed from the Git object header and raw bytes, not by hashing the file bytes alone:

```text
SHA1("blob " + decimal_byte_length + NUL + raw_blob_bytes)
```

The materializer must also compute SHA-256 over the raw bytes as an independent digest for its own manifest. Do not claim that the second digest independently authenticates the GitHub source; source provenance still depends on the pinned commit/tree and repository trust model.

## 5. Git LFS and external object handling

Canonical Git LFS pointer files begin with the LFS version URL and include an object OID/size. The materializer must scan every blob, not only files with an obvious image/audio extension.

| ID | Mutation | Expected finding | Required behavior |
|---|---|---|---|
| L01 | Canonical LFS pointer in tracked blob | MAT027 | Fetch and verify external LFS object in parent or fail |
| L02 | LFS pointer OID mismatch | MAT028 | Reject external object |
| L03 | LFS object size mismatch | MAT029 | Reject |
| L04 | LFS object unavailable | MAT030 | Fail source completeness |
| L05 | LFS pointer copied as real binary file | MAT031 | Reject misleading snapshot |
| L06 | Unknown Git filter/clean-smudge attribute | MAT032 | Fail until transformation semantics are reviewed |

Pinned baseline:
- no `.gitattributes` file;
- no Git LFS configuration was observed;
- targeted small-blob inspection found no pointer header;
- final materializer must still scan all blobs for the canonical pointer prefix.

## 6. Environment-file and secret-injection catalogue

| ID | Mutation | Expected finding | Required behavior |
|---|---|---|---|
| E01 | Exact `.env` added to tracked tree | MAT033 | Exclude only under explicit policy or reject; never pass to child |
| E02 | `.env.production` contains non-empty secret | MAT033 | Reject source snapshot until reviewed |
| E03 | `.env.example` has blank secret slots | PASS after scan | Include as tracked template only |
| E04 | `.env.example` contains populated service-role key | MAT034 | Reject or remove under reviewed exception; no child launch |
| E05 | `.env.example` renamed to `.env` during materialization | MAT035 | Reject |
| E06 | Parent host `.env` accidentally copied | MAT036 | Reject untracked file |
| E07 | GitHub token appears in a file or config | MAT037 | Reject; redact evidence |
| E08 | Secret-like value appears in a test fixture | MAT038 | Require source review; do not publish raw value |
| E09 | Child environment contains `GITHUB_TOKEN`/provider key | MAT039 | Do not launch or terminate immediately |
| E10 | Parent writes environment values into manifest | MAT040 | Reject manifest; record names/digests only |

The secret scanner is not a substitute for explicit path policy. The path filter must deny exact `.env` and unreviewed `.env.*` files before scanning. A reviewed `.env.example` is included only after confirming its credential fields are blank and it contains no private credential material.

## 7. Filesystem writer and race-condition catalogue

| ID | Mutation | Expected finding | Required behavior |
|---|---|---|---|
| F01 | Staging root pre-exists | MAT041 | Use unique staging ID or fail; never reuse |
| F02 | Target file pre-exists | MAT042 | Exclusive create fails; do not overwrite |
| F03 | Parent directory replaced with symlink between checks | MAT043 | Descriptor-relative/no-follow write fails |
| F04 | Path traversal inserted after validation | MAT044 | Segment-by-segment safe creation; reject |
| F05 | Hardlink to checkout file used for snapshot | MAT045 | Reject; materialize independent bytes |
| F06 | File mode differs from Git tree | MAT046 | Reject parity |
| F07 | Snapshot has unexpected executable bit | MAT046 | Reject |
| F08 | Snapshot contains socket/FIFO/device | MAT047 | Reject special file |
| F09 | Source file modified after sealing | MAT048 | Read-only mount denies; post-run digest mismatch fails |
| F10 | Directory renamed/replaced during staging | MAT049 | Staging descriptor/identity mismatch; abort |
| F11 | Parent crash before fsync | MAT050 | No final path published |
| F12 | Parent crash after fsync but before atomic rename | MAT050 | Staging orphan removed by cleanup; no final path |
| F13 | Parent crash after rename but before manifest receipt | MAT051 | Snapshot not used; cleanup/recovery reconciles orphan |
| F14 | Final path already exists | MAT052 | Never overwrite; unique run path or fail |
| F15 | Atomic rename crosses filesystem boundary | MAT053 | Fail; staging/final must be same filesystem |

The materializer should use safe directory-relative operations and exclusive file creation. A string-prefix check alone does not prevent path escape or symlink races.

## 8. Reproducibility and parity acceptance

Two clean parent environments independently materialize the same commit/tree.

Expected:
- identical path set;
- identical file modes;
- identical byte lengths;
- identical Git blob SHAs;
- identical per-file SHA-256;
- identical canonical manifest digest;
- identical source snapshot content digest.

Expected differences that must not affect the canonical manifest:
- staging directory path;
- final snapshot path;
- parent hostname/runner ID;
- creation timestamps;
- API request timing;
- temporary file names.

The run receipt may record host/time metadata separately, but those fields are excluded from the source manifest digest.

### 8.1 Canonical path/mode/blob parity report

| Metric | Required |
|---|---|
| expected tree entries | Exact |
| materialized entries | Exact |
| missing entries | 0 |
| extra entries | 0 |
| mode mismatches | 0 |
| blob SHA mismatches | 0 |
| SHA-256 mismatches | 0 |
| size mismatches | 0 |
| symlink count | 0 for current policy |
| submodule count | 0 for current policy |
| unresolved LFS pointer count | 0 |
| secret-bearing env file count | 0 |
| unexpected executable count | 0 |
| path collision count | 0 |
| canonical manifest digest difference between clean parents | 0 |

### 8.2 Baseline gold manifest

The baseline gold manifest must be generated from the pinned Git tree, independently of the materializer output. It contains:
- tree SHA;
- exact path/mode/object type/blob SHA/size;
- independent raw SHA-256 for each blob;
- environment-file classification;
- symlink/submodule/LFS/path findings;
- total counts.

Do not build the gold manifest by copying the materializer's own result. One reviewer should construct it from GitHub's pinned tree/blob responses; another should compare the materializer output.

## 9. Atomic publication and recovery tests

| ID | Fault injection | Expected state |
|---|---|---|
| R01 | Kill parent during blob download | FAILED_SOURCE; no final snapshot |
| R02 | Kill parent after final file write but before hash check | FAILED_SOURCE; staging removed |
| R03 | Kill parent after all hashes but before fsync | FAILED_SOURCE; no final snapshot |
| R04 | Kill parent after fsync but before rename | INCOMPLETE; orphan staging removed |
| R05 | Kill parent after rename but before receipt | INCOMPLETE; final path quarantined/not consumed |
| R06 | Kill parent after manifest receipt | Recovery verifies final snapshot before reuse |
| R07 | Event stream/manifest write interrupted | INCOMPLETE; no child launch |
| R08 | Cleanup process interrupted | INCOMPLETE; ephemeral host destroyed |
| R09 | Parent retry reuses prior run ID and staging path | MAT054; reject reuse |
| R10 | Parent retries a read-only blob GET | Allowed only with bounded backoff and same pinned SHA |

A materialized snapshot is never reusable solely because its directory exists. Reuse requires full manifest re-verification and a new run ID/policy receipt.

## 10. Snapshot mutation and negative-control matrix

After sealing, the conformance child must attempt:
- open source file read-only (allowed);
- write/truncate source file (denied);
- create source directory (denied);
- rename/delete source file (denied);
- create/write file in TMPDIR (allowed);
- create symlink in TMPDIR (allowed only if test policy requires; cannot affect source mount);
- open `.git/config` (not found);
- open exact `.env` (not found);
- open host HOME credential paths (not mounted);
- access parent runtime socket (not mounted).

The parent verifies:
- source tree digest unchanged;
- source path/mode set unchanged;
- all writes occurred only under TMPDIR;
- no file descriptor to host workspace or credential path exists;
- all negative-control outcomes match the profile.

## 11. Finding registry

- MAT001 — incomplete/truncated tree.
- MAT002 — duplicate tree path.
- MAT003 — unsupported object type.
- MAT004 — missing/invalid object SHA.
- MAT005 — commit/tree identity mismatch.
- MAT006 — inconsistent tree response.
- MAT007 — unsafe path.
- MAT008 — case/Unicode path collision.
- MAT009 — symlink rejected.
- MAT010 — submodule rejected.
- MAT011 — unknown mode rejected.
- MAT012 — unexpected executable mode.
- MAT013 — extra path outside manifest.
- MAT014 — file/directory path conflict.
- MAT015 — missing blob metadata.
- MAT016–MAT026 — blob decode, byte, size, hash, encoding and post-write integrity failures.
- MAT027–MAT032 — Git LFS/filter handling failures.
- MAT033–MAT040 — environment-file/secret injection failures.
- MAT041–MAT053 — staging, path race, file mode, special file, fsync/rename and overwrite failures.
- MAT054 — run/staging identity reuse.

## 12. Acceptance criteria

- [ ] All T01–T20 tree mutations have exact expected findings and no-child-start outcomes.
- [ ] All B01–B14 blob mutations are detected.
- [ ] All L01–L06 LFS/filter cases are detected.
- [ ] All E01–E10 environment/secret cases are detected.
- [ ] All F01–F15 path/race/mode/special-file cases are detected.
- [ ] All R01–R10 crash/retry/recovery cases produce the required state.
- [ ] Every baseline blob is checked against Git object ID, byte length and SHA-256.
- [ ] Two clean parent environments produce identical canonical manifest digest.
- [ ] Snapshot includes exactly the tracked path/mode set.
- [ ] No symlink, submodule, special file, unresolved LFS pointer or unapproved .env file is present.
- [ ] .env.example remains a template and is never activated.
- [ ] Read-only mount negative controls pass.
- [ ] No child starts before snapshot verification/sealing.
- [ ] No implementation, workflow, test, dependency, source or runtime changes are made in this research batch.

## 13. Next batch

**Batch 369 — PR0 Parent Supervisor Fault-Injection, Crash Consistency, Cancellation and Artifact Publication Protocol.**

- Formalize parent state transition guards and durable checkpoints.
- Define recovery behavior for supervisor restart, child timeout, cancellation, OOM, telemetry loss and partial artifact writes.
- Specify atomic report publication, duplicate-run protection and retention/cleanup.
- Define idempotency keys and when a new run ID is mandatory.
- Documentation-only; no supervisor implementation or runtime execution.

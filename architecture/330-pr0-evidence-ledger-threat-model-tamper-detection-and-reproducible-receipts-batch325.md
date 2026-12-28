# PR0 Evidence Ledger Threat Model, Tamper Detection and Reproducible Acquisition Receipts — Batch 325

**Document ID:** MINDLOOM-ARCH-330  
**Research batch:** 325  
**Status:** IN_RESEARCH / DRAFT — evidence integrity and acquisition protocol; no parser or signing infrastructure  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned main baseline:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 323, 328 and 329

---

## 1. Executive result

An evidence ledger is only useful if it resists accidental and adversarial corruption. A SHA-256 field by itself does not prove who acquired an artifact, whether the source snapshot was complete, whether a stale branch was used, or whether an artifact belongs to the claim it supports.

This batch separates five properties:

1. **Content integrity** — the bytes still match the captured digest.
2. **Source identity** — the bytes belong to a specific repository commit/tree/path.
3. **Acquisition provenance** — the method, time, actor/tool and response are recorded.
4. **Authenticity** — the acquisition/approval was made by an authorized identity.
5. **Freshness** — the evidence is still applicable to the currently claimed source snapshot.

These properties must not be collapsed into one "verified" boolean.

The current GitHub compact commit fetch returned author/committer metadata but did not expose an explicit commit-signature verification object, parent list or tree field in its compact response. The source identity therefore remains pinned through the independently recorded commit/tree evidence; cryptographic signer verification is NOT_VERIFIED from that compact action.

No signing key, attestation service, parser, report, test, CI workflow or application code was created.

## 2. Threat model

| Threat | Failure mode | Required defense |
|---|---|---|
| EV001 | Wrong branch/ref used while claiming pinned main | bind commit SHA and root tree SHA |
| EV002 | Branch moves after evidence capture | immutable snapshot ID; new snapshot for new commit |
| EV003 | Partial/truncated Git tree accepted as complete | explicit truncated flag and subtree receipt chain |
| EV004 | Directory path guessed or omitted | complete tree path inventory; no search-only completeness |
| EV005 | File bytes replaced after hash capture | recompute raw SHA-256 from fetched bytes |
| EV006 | Git object SHA confused with raw file SHA-256 | store both in separate fields |
| EV007 | Git LFS pointer treated as actual payload | identify pointer and separately verify LFS object |
| EV008 | Symlink target silently followed | record link blob/mode; no implicit follow |
| EV009 | Submodule contents attributed to parent repository | record gitlink commit; separate repository snapshot |
| EV010 | Stale test/CI result applied to newer commit | bind test/CI run to exact commit and workflow SHA |
| EV011 | Old DB schema dump applied to current project | bind DB evidence to target, schema version and acquisition time |
| EV012 | Receipt copied/replayed as a new acquisition | receipt ID, acquisition sequence and duplicate detection |
| EV013 | Reviewer/author metadata treated as cryptographic identity | separate metadata attribution from verified signature |
| EV014 | Evidence artifact detached from claim | typed provenance edges and anti-orphan validation |
| EV015 | Contradictory artifact silently removed | preserve CONTRADICTS edge and supersession history |
| EV016 | Digest computed from nondeterministic JSON | raw-byte hashes plus D-06/JCS gate for canonical reports |
| EV017 | Malicious artifact contains secret or learner data | redaction gate and artifact scanning |
| EV018 | Evidence from a different commit/tree reused | source-snapshot compatibility check |
| EV019 | CI artifact overwritten or downloaded from wrong run | run ID, artifact ID and content SHA-256 |
| EV020 | A planned query is recorded as an executed query | acquisition receipt requires actual response status and output hash |

## 3. Integrity layers

### 3.1 Git object identity

For the current repository, the observed commit/tree/blob identifiers are 40-character Git object SHAs. Store the Git object SHA exactly as returned by the repository.

Do not treat a Git object SHA as a substitute for a separately computed raw SHA-256. They are different algorithms and different identities.

### 3.2 Raw file-byte integrity

For each fetched blob:
- preserve exact bytes;
- compute SHA-256 over those bytes;
- record byte length;
- compare the Git object SHA to the tree entry;
- do not normalize CRLF/LF, Unicode or trailing whitespace before hashing;
- retain a separate parsed/text representation if needed, with its own derived-artifact identity.

A parsed source representation must never overwrite the raw-source artifact.

### 3.3 Tree integrity

A source manifest is complete only if:
- the commit resolves to the expected root tree;
- every subtree is traversed;
- every entry is recorded;
- no response is truncated without recursive fallback;
- every required blob is fetched and checked;
- every symlink/gitlink/LFS pointer is separately classified;
- the final unique path set reconciles with the tree.

A root-tree digest or a sorted manifest digest is useful for comparison, but it does not replace the individual path and blob evidence.

### 3.4 Evidence output integrity

For every test, query, CI run or schema export:
- hash the exact output bytes;
- record the command/query/config identity;
- bind it to source commit and environment;
- preserve exit status and errors;
- record redaction operations;
- never silently edit the evidence artifact after capture.

If a report needs correction, create a new artifact and link it with SUPERSEDES. Never overwrite the earlier receipt.

## 4. Reproducible acquisition receipt

Every acquisition receipt should contain:

| Field | Purpose |
|---|---|
| receipt_id | Unique identity of this acquisition event |
| acquisition_method | GitHub API, local checkout, CI artifact, read-only DB catalog |
| target_repository | owner/repository |
| target_commit | pinned commit SHA where relevant |
| target_tree | pinned root tree SHA where relevant |
| target_path_or_query | exact path, subtree or query ID |
| request_method | GET, local Git command, SELECT-only query |
| request_target | URL path/command/query identifier; never credentials |
| api_version | GitHub/PostgreSQL/Supabase CLI version where relevant |
| response_status | HTTP/result/exit status |
| response_request_id | server request ID where available |
| response_bytes | exact response byte count |
| response_sha256 | SHA-256 of exact response bytes |
| artifact_ids | output artifacts created |
| acquired_at | UTC timestamp |
| actor_or_tool | authenticated tool/account identity or local operator |
| signature_status | VERIFIED, NOT_VERIFIED, NOT_SUPPORTED |
| redaction_status | NONE_REQUIRED, REDACTED, BLOCKED |
| limitations | truncation, permissions, unsupported output, etc. |

Do not store:
- Authorization headers;
- cookies;
- tokens;
- private keys;
- full database URLs;
- secret environment values.

### 4.1 GitHub API receipt

Record:
- exact endpoint path;
- pinned commit/tree/path;
- API version and Accept media type;
- HTTP status;
- response body SHA-256;
- GitHub request ID if exposed;
- pagination/subtree state;
- rate-limit metadata only if useful and non-sensitive.

A mutable branch URL is only a locator. Resolve it to a commit SHA first. Every subsequent tree/blob request should use immutable object IDs.

### 4.2 Local checkout receipt

If a verified local checkout is used:
- record `git rev-parse HEAD`;
- record `git rev-parse HEAD^{tree}`;
- record `git status --porcelain=v1`;
- require the checkout to be clean for source snapshot acquisition;
- record `git ls-tree -r -z --full-tree HEAD` output hash;
- record every path/mode/type/object SHA;
- retrieve exact blob bytes with Git object access and compute raw SHA-256;
- do not include untracked files in the commit manifest, but record their existence separately if they affect a local execution;
- do not follow symlinks or submodules without a separate acquisition record.

This is an alternative acquisition procedure, not a command executed in this batch.

### 4.3 Database catalog receipt

For read-only DB evidence:
- record target project/database identity in redacted form;
- record effective read-only role;
- record transaction_read_only=true;
- record exact query text SHA-256 and query ID;
- record PostgreSQL version;
- record exact output bytes SHA-256 and row count;
- record permission-denied or unsupported-column errors;
- confirm no application row data was selected.

## 5. Authenticity and reviewer attribution

Content hashes prove that bytes match a captured digest. They do not prove who captured the bytes or whether the source author is trusted.

Use separate fields:
- `content_integrity_status`;
- `source_identity_status`;
- `acquisition_authenticity_status`;
- `reviewer_attribution_status`;
- `freshness_status`.

### 5.1 Commit signature

- If GitHub provides a verified commit-signature result, store the exact verification status and signer identity.
- If signature metadata is unavailable, mark signature_status NOT_VERIFIED or NOT_SUPPORTED.
- Do not infer a verified signature from the author login, committer name, email, avatar or HTTPS API response.
- Do not require signed commits for all historic evidence unless the owner explicitly adopts that policy.

### 5.2 Reviewer approval

A reviewer decision must be a separate record with:
- reviewer identity;
- claim/finding/gate reviewed;
- exact artifact IDs and hashes;
- decision;
- timestamp;
- scope and limitations.

A GitHub documentation commit proves that a file was committed to a branch; it does not prove the architecture decision was owner-approved.

### 5.3 No new signing infrastructure

This batch does not introduce:
- GPG key provisioning;
- Sigstore;
- OIDC;
- GitHub artifact attestations;
- KMS signing;
- new secrets or CI permissions.

If signed attestations are later required, they need a separate threat model, key lifecycle, signer authorization, verification and recovery plan.

## 6. Freshness and stale-evidence rejection

Every claim must declare its source-snapshot dependency.

### 6.1 Snapshot compatibility

Evidence is applicable only if:
- its commit/tree matches the claim's declared snapshot; or
- a documented compatibility rule proves the relevant dependency paths are unchanged.

Do not assume that a passing test on an older commit proves a newer commit.

### 6.2 Path-level invalidation

When a path blob changes:
1. create a new source snapshot;
2. create a new PathEntry for the changed path;
3. mark old path evidence SUPERSEDED for the new snapshot, not deleted;
4. traverse DEPENDS_ON and DERIVED_FROM edges;
5. invalidate claims depending on the changed path;
6. invalidate findings/gates whose predicates consume those claims;
7. re-run only the required extractors/tests after reviewing dependency scope;
8. preserve unrelated evidence only when its exact source dependencies are unchanged.

### 6.3 Cross-file dependency invalidation

A changed file can invalidate claims about another file:
- a changed base class invalidates derived-inheritance records;
- a changed shared registration helper invalidates subject capability expansions;
- a changed dataclass invalidates constructor field interpretation;
- a changed router allowlist invalidates route/validator parity;
- a changed test helper invalidates all test-reference forwarding claims;
- a changed SQL function invalidates RPC security claims even when API Python is unchanged;
- a changed workflow invalidates CI trust claims even when tests are unchanged.

The proof graph, not filename similarity, determines invalidation.

### 6.4 Branch movement

If main moves from commit A to commit B:
- A's snapshot remains immutable historical evidence;
- B requires a new SourceSnapshot and tree acquisition;
- unchanged blobs may be reused as content artifacts but must be re-bound to B's path entry and acquisition receipt;
- no claim about "current main" may cite A after B becomes current without an explicit compatibility proof.

## 7. Truncation, pagination and object-type controls

- Git Trees recursive `truncated=true` requires nonrecursive subtree traversal.
- Every subtree request gets its own receipt.
- Contents API pagination, if used, must be fully traversed and page cursors recorded.
- A directory listing limit or missing page blocks COMPLETE.
- LFS pointer files are not the LFS payload; capture the pointer and payload separately.
- Submodules are separate repositories and commits.
- Symlink entries are recorded as links; do not automatically follow their target.
- Large or inaccessible blobs remain explicit NOT_FETCHED/BLOCKED records.
- No empty directory is inferred from a failed fetch.

## 8. Replay, duplicate and tamper checks

Required future checks:
- same receipt_id with different response_sha256 → FAILED;
- same snapshot_id with different root_tree_sha → FAILED;
- same path_id with different Git object SHA → FAILED;
- same artifact_id with different content SHA → FAILED;
- same source path and same snapshot but conflicting modes → FAILED;
- exact duplicate receipt → DUPLICATE_ACQUISITION, not a new independent verification;
- receipt with no response artifact → PARTIAL or NOT_VERIFIED;
- artifact from unknown commit/tree → BLOCKED;
- tree response missing subtree → PARTIAL/FAILED according to whether the loss is detected;
- altered evidence after capture → hash mismatch and FAILED;
- superseded evidence remains queryable with a supersession link.

## 9. Reproducibility test vectors

| ID | Scenario | Expected |
|---|---|---|
| RCP001 | Fetch same pinned blob twice | identical raw SHA-256 and byte length |
| RCP002 | Fetch same branch after branch moves | new snapshot ID, old snapshot retained |
| RCP003 | Same content appears at two paths | two PathEntries, one or two Artifact records according to origin policy |
| RCP004 | Same artifact hash attached to different claims | allowed only with separate SUPPORTS edges |
| RCP005 | Tree response truncated | source snapshot cannot be COMPLETE |
| RCP006 | One subtree omitted | manifest reconciliation fails |
| RCP007 | Symlink target changes | link blob unchanged but target artifact must be refreshed separately |
| RCP008 | Submodule pointer changes | parent path entry changes; submodule snapshot re-resolved |
| RCP009 | LFS pointer fetched but payload missing | pointer evidence only; payload NOT_FETCHED |
| RCP010 | Test artifact from old commit attached to new snapshot | reject as stale |
| RCP011 | CI artifact same filename but different bytes | separate artifact IDs and hashes |
| RCP012 | DB catalog query run under write-capable role | reject as read-only evidence receipt |
| RCP013 | DB output contains learner rows | redaction/privacy gate blocks artifact |
| RCP014 | Commit author metadata present but signature unavailable | source identity may be pinned; signature NOT_VERIFIED |
| RCP015 | Reviewer approval references different artifact hash | approval invalid for current artifact |
| RCP016 | Old finding marked resolved without new evidence | reject |
| RCP017 | Branch alias recorded without resolved commit SHA | source snapshot incomplete |
| RCP018 | Hash mismatch after re-download | FAILED; do not overwrite original artifact |
| RCP019 | Duplicate acquisition receipt replayed | duplicate receipt detected; no extra verification weight |
| RCP020 | Changed base class invalidates inherited rows | dependent claims and gates marked stale |

## 10. Findings

- INT001 — content integrity, source identity, acquisition provenance, authenticity and freshness are separate properties.
- INT002 — Git object SHA and raw SHA-256 must be stored separately.
- INT003 — commit author/committer metadata is not a verified signature.
- INT004 — current compact GitHub commit fetch does not expose signature verification, parent list or tree in its returned shape; do not claim those properties from that action.
- INT005 — branch refs are mutable and cannot be used as immutable evidence identity.
- INT006 — tree truncation, pagination, LFS, symlink and submodule states must be explicit.
- INT007 — source changes invalidate dependent claims through the provenance graph, including cross-file relationships.
- INT008 — duplicate/replayed receipts must not count as independent verification.
- INT009 — no new signing infrastructure or secret was introduced.
- Implementation: NOT AUTHORIZED; no parser, tests, signing or CI changes.

## 11. External technical references

- GitHub Git Trees API: https://docs.github.com/en/rest/git/trees
- GitHub commit verification API: https://docs.github.com/en/rest/commits/commits
- GitHub Git Blobs API: https://docs.github.com/en/rest/git/blobs
- Git object format: https://git-scm.com/book/en/v2/Git-Internals-Git-Objects
- Git LFS specification: https://github.com/git-lfs/git-lfs/blob/main/docs/spec.md

## 12. Next batch

**Batch 326 — PR0 Source Snapshot Diff, Dependency Invalidation and Incremental Re-Audit Rules.**

- Define the exact comparison model between two source snapshots.
- Distinguish changed path bytes, changed path metadata, moved/renamed files, additions, deletions and submodule/LFS changes.
- Define the dependency closure algorithm for invalidating claims, findings and gates.
- Specify when unchanged evidence can be safely reused across commits and when a full audit is required.
- Documentation-only; no parser, report generator, tests, dependencies, source, database, CI, merge or deployment changes.

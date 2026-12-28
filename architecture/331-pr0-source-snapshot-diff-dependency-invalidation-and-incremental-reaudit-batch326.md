# PR0 Source Snapshot Diff, Dependency Invalidation and Incremental Re-Audit Rules — Batch 326

**Document ID:** MINDLOOM-ARCH-331  
**Research batch:** 326  
**Status:** IN_RESEARCH / DRAFT — snapshot comparison and incremental evidence invalidation specification  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 323, 328–330

---

## 1. Executive result

An incremental audit may save time, but it must never allow stale evidence to survive a source change merely because the changed file is not an obvious direct dependency.

This batch defines:
- exact tree-to-tree comparison;
- explicit path-change classes;
- conservative rename/copy detection;
- reverse dependency closure for claims, findings and gates;
- rules for reusing immutable source artifacts;
- rules that force re-extraction or re-testing;
- separate treatment for commit identity, tree/content identity, database state and CI evidence.

**Core rule:** every new commit requires a complete path-set comparison. Only the expensive parsing/extraction work may be incrementally reused for byte-identical blobs under unchanged parser/grammar versions. A partial path comparison cannot prove the new repository snapshot is complete.

No parser/cache/invalidation code was created or run.

## 2. Snapshot identities

Keep three identities separate:

### 2.1 Commit snapshot

Identified by:
- repository;
- commit SHA;
- root tree SHA;
- parent commit list;
- commit metadata/verification receipt.

This binds provenance and CI run identity.

### 2.2 Tree/content snapshot

Identified by:
- root tree SHA;
- complete path/mode/type/object SHA manifest;
- raw SHA-256 for fetched required blobs.

Two commits can have different commit SHAs but the same root tree SHA. Their source content is the same, but their commit provenance and CI run identities differ.

### 2.3 External database snapshot

Identified by:
- target project/database identity;
- schema/catalog projection digest;
- migration history projection;
- PostgreSQL/Supabase version;
- acquisition receipt and time.

A Git commit change does not automatically change the live database. A remote migration or manual schema change does not automatically change Git. These are separate snapshots connected by explicit migration/deployment claims.

## 3. Tree comparison algorithm

Inputs:
- old complete SourceSnapshot A;
- new complete SourceSnapshot B;
- exact tree entry maps for both;
- path normalization and object-type rules from Batch 318/329.

Algorithm:
1. Verify both snapshots are pinned to exact commits and root tree SHAs.
2. Reject comparison if either tree is truncated or subtree coverage is incomplete.
3. Build a unique path map for A and B.
4. For each path in A∪B, compare mode, object type and Git object SHA.
5. Compute raw SHA-256 only for blobs whose bytes were fetched; do not infer raw SHA from Git object SHA.
6. Emit one primary change class for every path.
7. Run conservative potential-rename/copy matching only after the exact path diff.
8. Attach all changed paths to the source dependency graph.
9. Compute reverse dependency closure to claims, artifacts, findings and gates.
10. Preserve both snapshots and all previous evidence receipts.

The output is a change-set artifact, not a replacement for either source manifest.

## 4. Path change classification

| Class | Definition | Default consequence |
|---|---|---|
| ADDED | Path absent in A, present in B | classify new path; relevant unknown path blocks manifest COMPLETE |
| DELETED | Path present in A, absent in B | invalidate claims depending on path; review removed records |
| CONTENT_MODIFIED | Same path/mode/type, object SHA differs | refetch and reparse blob; invalidate dependent claims |
| MODE_CHANGED | Same path/content, mode differs | re-evaluate executable/symlink/submodule semantics |
| TYPE_CHANGED | Same path but blob/tree/commit type changes | full reclassification; block affected extraction |
| PATH_METADATA_CHANGED | Path entry differs in a non-content attribute | review affected role/scope and provenance |
| UNCHANGED | Same path/mode/type/object SHA | source blob may be reused after verification |
| POTENTIAL_RENAME | Deleted path and added path share a blob or similarity signal | reviewer confirmation; never auto-merge identities |
| POTENTIAL_COPY | New path reuses an existing blob | new PathEntry; same content artifact may be referenced |
| SUBMODULE_COMMIT_CHANGED | Gitlink path points to another commit | separate submodule snapshot required |
| LFS_POINTER_CHANGED | Pointer file bytes differ | new pointer evidence and separate payload verification |
| SYMLINK_TARGET_CHANGED | Symlink blob content differs | link entry changed; target must be independently resolved if allowed |

Git does not store a canonical rename identity in the tree. Rename detection is a heuristic over delete/add pairs. The manifest must preserve the original deleted and added paths even if a reviewer later marks them as a rename.

## 5. Potential rename and copy policy

Potential rename criteria may use:
- exact same blob SHA;
- exact same raw SHA-256;
- high textual similarity as a secondary hint.

Rules:
- identical content at a new path is not proof of rename;
- multiple deleted/added candidates create ambiguity;
- a rename cannot erase the old PathEntry;
- the new path receives its own PathEntry in snapshot B;
- source locator IDs change when path changes;
- semantic record identity may remain equivalent only after owner/reviewer adjudication;
- parser scope/role mappings must be re-evaluated for the new path;
- no automatic rewrite of historical citations, tests or findings.

## 6. Dependency graph and invalidation closure

### 6.1 Graph model

Nodes:
- PathEntry;
- EvidenceArtifact;
- Claim;
- Finding;
- Gate;
- Decision.

Relevant edges:
- DERIVED_FROM;
- SUPPORTS;
- CONTRADICTS;
- DEPENDS_ON;
- IMPLEMENTS;
- AFFECTS;
- REQUIRES_DECISION;
- VERIFIED_BY;
- SUPERSEDES.

### 6.2 Reverse dependency closure

Given changed path set C:
1. mark all PathEntry nodes in C as changed;
2. find every artifact DERIVED_FROM or located in a changed path;
3. find every claim supported by or depending on those artifacts;
4. recursively traverse DEPENDS_ON to dependent claims;
5. mark findings attached to invalidated claims for re-evaluation;
6. mark gates affected by invalidated claims/findings;
7. identify decisions whose scope predicates depend on those gates;
8. emit the full invalidation closure with a reason path for each node.

No downstream node may be marked current merely because its own source file did not change.

### 6.3 Invalidation states

- Historical evidence remains stored and may become SUPERSEDED for the new snapshot.
- Current claim status becomes NOT_VERIFIED until re-evaluated.
- A missing required dependency produces BLOCKED.
- A failed new acceptance test produces FAILED.
- A partial incremental run remains PARTIAL.
- A new source snapshot does not inherit COMPLETE from its parent snapshot.

## 7. Extractor dependency map

| Extractor family | Source dependencies | Required invalidation |
|---|---|---|
| EX01 factories | GlobalCore module map/factory comprehension | factory and subject mapping claims |
| EX02 aliases | GlobalCore alias/global subject declarations | alias and canonical-subject claims |
| EX03 direct declarations | 14 engine module declaration sites and CapabilitySpec definition | declaration fields, handler binding, counts |
| EX04 shared registrations | shared registration helper, subject constructors, base class chain | inherited rows and shared handler bindings |
| EX05 inheritance | all engine class bases, SourceGroundedSubjectEngine, DemandDrivenSubjectEngine | inherited capability and subject propagation claims |
| EX06 global registry | EngineRegistry and EngineCapability definitions | shared tool registration and handler claims |
| EX07–EX09 contracts | router contract maps and allowed-subject/capability maps | router policy and parity claims |
| EX10 validator | EngineOutputValidator branches and IDs | validator allowlist and release-policy claims |
| EX11–EX12 API | LessonRequest schema, API route/persistence mapping | HTTP accepted subject and stored subject claims |
| EX13–EX17 tests | direct matrix, helper methods, templates and test files | test reference and test coverage claims |
| EX18 imports | imports in every required source file | import provenance and dependency references |
| FE family | app/page.tsx, subject picker, API client and types | browser/API parity claims |
| DB family | SQL migrations, schema files, RPC definitions and catalog receipts | table/RLS/grant/function claims |
| CI family | workflow files, actions and permissions | CI trust and test evidence claims |
| PKG family | package manifests, lockfiles, Python versions and requirements | dependency reproducibility claims |
| DEP family | Vercel/Render/Docker/worker manifests | deployment topology claims |

A changed shared helper can invalidate all subject rows derived from it. The dependency graph must represent that relationship explicitly rather than relying on a filename list.

## 8. Evidence reuse policy

### 8.1 Safe reuse

A raw source blob artifact may be reused if:
- Git object SHA matches;
- raw SHA-256 matches;
- exact bytes and size match;
- source object type is unchanged.

A parsed AST cache entry may be reused if:
- raw source SHA-256 matches;
- Python grammar/runtime version matches;
- parser version matches;
- AST traversal version matches;
- source encoding handling is identical.

An extractor result may be reused only if:
- all source blob dependencies are unchanged;
- extractor grammar version is unchanged;
- binding resolver version is unchanged;
- relevant scope and path roles are unchanged;
- no dependency in the proof graph is invalidated.

### 8.2 Unsafe reuse

Do not reuse as current:
- CI results bound to a different commit;
- database catalog snapshots from a different target or time without compatibility evidence;
- runtime results after handler/dependency changes;
- oracle results after test-vector, tolerance or reference-version changes;
- source claims after parser/grammar changes;
- canonical report digests after canonicalization/schema changes;
- approvals after the approved scope or base commit changes.

### 8.3 Commit versus tree reuse

If commit SHA changes but tree SHA is identical:
- raw source blobs and source-derived AST results can be reused;
- commit-bound CI evidence remains tied to the original commit;
- branch protection, status checks and review approvals must be re-evaluated for the new commit;
- new SourceSnapshot identity is still required;
- do not claim the new commit was tested merely because an identical tree was tested under a previous commit.

## 9. Full versus incremental audit triggers

### Full path inventory required every commit
- resolve exact commit and root tree;
- enumerate every path;
- compare additions/deletions/renames/modes/types;
- reconcile all path entries;
- check truncation/subtrees;
- update unique path count and source-set status.

### Incremental extraction may be allowed
- only when the full tree comparison is complete;
- unchanged blobs are hash-identical;
- parser/grammar/binding versions are unchanged;
- dependency closure is complete;
- no relevant new path or unresolved syntax exists.

### Full extraction required
- parser version changes;
- AST traversal/scope resolver changes;
- broad candidate detector rules change;
- extractor grammar changes that affect global relationships;
- canonical record identity policy changes;
- path manifest is incomplete;
- shared base class or registration helper changes;
- source tree comparison is truncated or unavailable.

### Full DB evidence refresh required
- migration file added/changed/deleted;
- RPC body/signature/grants changed;
- table/column/constraint/policy/index/trigger changed;
- remote migration history changed;
- Supabase/PostgreSQL version changes materially affect behavior;
- evidence target/project changes;
- previous catalog receipt is older than the owner-approved freshness window.

## 10. Deterministic change-set record

A ChangeSet should include:
- old snapshot ID;
- new snapshot ID;
- old/new commit and tree SHA;
- tree completeness flags;
- path change counts by class;
- exact path entries;
- potential rename/copy candidates and review state;
- raw blob hashes where available;
- invalidated artifact/claim/finding/gate IDs;
- reusable artifact/claim candidates;
- full-audit-required boolean and reason codes;
- acquisition receipts;
- reviewer status.

Do not hash arbitrary JSON serialization as a canonical digest while D-06 remains pending. The change-set may have an internal length-prefixed ID as specified in Batch 324 and a raw output SHA-256 receipt.

## 11. Validation scenarios

| ID | Scenario | Expected result |
|---|---|---|
| DIF001 | New source file under required path group | ADDED; role classification required |
| DIF002 | Delete a required engine file | DELETED; manifest/gates blocked |
| DIF003 | Change one handler line | CONTENT_MODIFIED; handler and dependent claims invalidated |
| DIF004 | Move file to a new path, same blob | POTENTIAL_RENAME; preserve both paths |
| DIF005 | Copy file to new path | POTENTIAL_COPY; new PathEntry |
| DIF006 | Change executable mode only | MODE_CHANGED; re-review execution assumptions |
| DIF007 | Replace blob with symlink | TYPE_CHANGED; block normal parser handling |
| DIF008 | Change submodule commit | SUBMODULE_COMMIT_CHANGED; fetch separate snapshot |
| DIF009 | Change LFS pointer OID | LFS_POINTER_CHANGED; payload re-fetch required |
| DIF010 | Change shared registration helper | invalidate all EX04 derived subject rows |
| DIF011 | Change base class subject normalization | invalidate EX05 subject propagation |
| DIF012 | Change test helper forwarding | invalidate dependent EX13–EX17 test claims |
| DIF013 | Change CI workflow permissions | invalidate CI trust claims even if test source unchanged |
| DIF014 | Change package manifest but not source code | invalidate dependency reproducibility claims |
| DIF015 | Commit changes but tree identical | new commit snapshot; source AST reusable; CI evidence not transferred |
| DIF016 | Tree response truncated | no COMPLETE snapshot or incremental audit |
| DIF017 | Parser grammar version changes | re-run broad candidates and affected extractors |
| DIF018 | JCS policy changes | invalidate report digests, not raw blob hashes |
| DIF019 | SQL migration changes | invalidate DB schema/RLS/RPC claims and migration replay |
| DIF020 | Database target changes | no reuse of live schema/security evidence |

## 12. Findings

- DIF001 — complete tree comparison is mandatory for every new source snapshot.
- DIF002 — Git does not provide a canonical rename identity; rename/copy classification remains conservative and reviewable.
- DIF003 — source content identity and commit provenance are separate; same tree does not transfer commit-bound CI evidence.
- DIF004 — incremental reuse requires exact blob, parser, grammar, scope and dependency compatibility.
- DIF005 — shared helpers/base classes create cross-file invalidation dependencies.
- DIF006 — CI, package, DB and deployment claims have distinct dependency domains.
- DIF007 — source manifest completeness cannot be inherited from a previous snapshot.
- DIF008 — no parser/cache/change-set implementation or tests were created.

## 13. Next batch

**Batch 327 — PR0 Evidence Cache Safety, Deterministic Replay and Resource-Bounded Incremental Processing.**

- Define safe cache keys and cache isolation across repository, commit, blob, parser and grammar versions.
- Specify deterministic replay of source acquisition and report generation.
- Set bounds for manifest size, file bytes, AST nodes/depth, dependency graph edges and output volume.
- Define cancellation, partial reports and recovery after interrupted acquisition.
- Documentation-only; no cache, parser, tests, dependencies, source, database, CI, merge or deployment changes.

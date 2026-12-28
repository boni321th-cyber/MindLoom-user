# PR0 Evidence Ledger Normalization and Cross-Document Consistency Audit — Batch 323

**Document ID:** MINDLOOM-ARCH-328  
**Research batch:** 323  
**Status:** IN_RESEARCH / DRAFT — documentation consistency audit  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned application main HEAD rechecked:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned main tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 238, 268, 321–327

---

## 1. Executive result

This batch rechecked the current documentation branch's master plan, README, recent source/DB handoff documents and main commit search.

The main source commit remains:
`58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`.

The master plan and README agree that the research history is through Batch 322 and that Batch 323 is next. The six latest documents (Batch 317–322; document IDs 322–327) exist and were fetched from the documentation branch.

Three stale README statements were found and corrected:
1. the current main HEAD was still described as verified at Batch 263, although Batch 316 reverified it;
2. the CI workflow path was still described as unidentified, although Batches 316–317 fetched two exact workflow files;
3. the "no changes" statement stopped at Batch 265, although Batches 266–322 were also documentation-only.

A fourth historical statement named a documentation-branch SHA as the last query before Batches 264–265. It was not a current branch-head statement, but it was easy to misread as current. It has been clarified as a historical snapshot and separated from current branch status.

The source counts remain intentionally unmerged:
- 41 historical critical files;
- 20 supplementary files;
- 22 paths directly fetched in Batch 317.

These are overlapping evidence sets. A unique path count is not calculated until the full Git tree is available and the path sets are deduplicated.

## 2. Cross-document consistency results

| Item | Master plan | README | Recent evidence docs | Result |
|---|---|---|---|---|
| Latest batch | 322 | 322 | Batch 322 | MATCH |
| Next batch | 323 | 323 | Batch 322 points to 323 | MATCH |
| Plan version | 9.69 before this correction | not versioned | not applicable | incremented to 9.70 |
| Main HEAD | 58b2f5a... | 58b2f5a... | Batches 316–323 same | MATCH |
| Main tree | stated in Batch 316/321/322 | was not shown in current status | 60c7a46... | MATCH; README now includes it |
| Critical source count | 41 | 41 | 41/41 SHA match | MATCH |
| Supplementary source count | 20 | not previously stated | 20 SHA-bound | preserved |
| Batch 317 path set | 22 direct fetches | selected files | 22 listed | not added arithmetically |
| Subject picker | 14/25 canonical | new Batch 317 status | Batch 317/321/322 | MATCH |
| Database evidence | unverified | unverified | Batch 318–322 | MATCH |
| D-01–D-14 | pending | pending | Documents 238/266/327 | MATCH |
| PR0 authorization | not authorized | not authorized | Batches 321/322 | MATCH |
| CI workflow paths | historical unknown | stale unknown | Batch 316/317 fetched exact files | README corrected |

## 3. Corrected README status statements

The README current-status section now:
- states that main HEAD and tree were reverified at Batch 316;
- identifies the two fetched workflow files:
  - `.github/workflows/mindloom-tests.yml`;
  - `.github/workflows/engine-dependency-audit.yml`;
- limits the statement about unchanged application files to the verified documentation-only research range Batches 241–323;
- clarifies that the previously listed documentation branch SHA is a historical point-in-time snapshot, not the current branch HEAD;
- adds the latest source-tree, migration, RLS/RPC and evidence-ledger research focus.

No application file or workflow was edited. The README correction itself is a documentation-only change on the architecture branch.

## 4. Normalized evidence ledger model

The next PR0 report should use separate record types rather than one overloaded "evidence" object.

### 4.1 Source snapshot

| Field | Purpose |
|---|---|
| snapshot_id | Stable source snapshot identity |
| repository | Canonical repository name |
| commit_sha | Exact Git commit |
| root_tree_sha | Exact root Git tree |
| acquired_at | Noncanonical acquisition timestamp |
| acquisition_method | Git Trees API, local checkout or verified export |
| tree_truncated | Whether any recursive response was truncated |
| source_set_status | COMPLETE, PARTIAL or FAILED |
| manifest_digest | Digest only under approved canonicalization decision |

### 4.2 Path entry

| Field | Purpose |
|---|---|
| path_id | Stable ID derived from snapshot and normalized path |
| path | Repository-relative normalized path |
| mode | Git mode (100644, 100755, 040000, 120000, 160000) |
| object_type | blob, tree or commit |
| git_object_sha | Exact Git object SHA |
| raw_sha256 | SHA-256 of fetched blob bytes, where applicable |
| size_bytes | Blob size where available |
| roles | One or more source roles |
| scope_disposition | REQUIRED, OPTIONAL, EXTERNAL_DEPENDENCY or EXCLUDED_WITH_APPROVAL |
| fetch_status | FETCHED, NOT_FETCHED, ACCESS_DENIED, NOT_APPLICABLE |
| sha_status | MATCH, MISMATCH, NOT_CHECKED |

### 4.3 Evidence artifact

| Field | Purpose |
|---|---|
| artifact_id | Stable evidence artifact ID |
| artifact_kind | source file, test output, schema dump, query output, CI run, etc. |
| subject_ids | Related source paths/claims |
| source_snapshot_id | Exact source snapshot if relevant |
| content_sha256 | Raw bytes digest |
| media_type | File/output format |
| redaction_status | NONE_REQUIRED, REDACTED or BLOCKED |
| acquisition_receipt_id | How and by whom it was acquired |

### 4.4 Claim and finding

A **claim** is a narrow, falsifiable statement. A **finding** is the review result for one or more claims.

Required claim fields:
- claim_id;
- claim_text;
- claim_scope;
- subject path/table/function/capability;
- evidence artifact IDs;
- evidence level;
- verification method;
- confidence/status;
- limitations;
- reviewer decision.

Finding fields:
- finding_id;
- severity;
- finding_code;
- affected claim IDs;
- source locations;
- impact;
- remediation boundary;
- owner decision dependency;
- gate IDs;
- status.

### 4.5 Decision and gate

A decision record must bind:
- D-01–D-14;
- current owner status;
- approved choice or alternative;
- decision evidence/reference;
- affected packages;
- deferred scope and explicit limitations.

A gate record must bind:
- gate ID;
- required claims/artifacts;
- acceptance predicate;
- current status;
- failure action;
- approving owner.

## 5. Evidence level vocabulary

Use evidence labels with explicit meaning:

| Level | Meaning | Example |
|---|---|---|
| E0 — Declared | A source file or document declares a value | UI option literal |
| E1 — Static source | Source syntax/structure was fetched and inspected | route definition, migration SQL |
| E2 — Deterministic test | Reproducible test passed in a pinned environment | pgTAP or unit test |
| E3 — Runtime observation | Behavior observed in a specific live/test environment | endpoint response or DB catalog snapshot |
| E4 — Independent verification | Result checked by an independent oracle or independent implementation | independent numerical oracle |
| E5 — Authoritative review | Qualified domain/security owner or authoritative source validates the claim | legal/clinical/regulated review |

Do not use "verified" without identifying the evidence level and target. For example:
- a source blob can be E1 hash-verified;
- a test result can be E2 test-verified;
- live RLS cannot be called verified from a migration file alone.

## 6. Count and identity reconciliation rules

- 41 critical files, 20 supplementary paths and 22 Batch 317 paths remain three evidence-set counts until full-tree deduplication.
- A path appearing in multiple batches has one canonical path entry and multiple acquisition/evidence receipts.
- Git blob SHA and raw SHA-256 are distinct identifiers; never substitute one for the other.
- A file renamed without content changes has a new path entry but may share a blob SHA.
- A source path with multiple roles remains one path entry with multiple role tags.
- 25 canonical engine subjects are not the same count as UI subject choices or API accepted strings.
- 58 subject-specific capability declarations, 111 raw registration rows, aliases and inherited expansions are different record populations; never sum them without an explicit population definition.
- 14/25 frontend subject selection is a ratio of canonical engine subjects exposed by the UI, excluding `general` and `science` global-AI choices.
- The 8 table and 2 RPC counts are current source-reference counts, not proof of total live schema object count.

## 7. Status vocabulary normalization

Use the following states consistently:

- **VERIFIED** — exact evidence supports the stated claim at a named evidence level.
- **PARTIAL** — some required evidence exists, but scope or proof is incomplete.
- **NOT_VERIFIED** — evidence has not been inspected or does not establish the claim.
- **NOT_ACCESSED** — no attempt was made to access the external system.
- **BLOCKED** — an identified prerequisite prevents progress.
- **NOT_AUTHORIZED** — action requires explicit approval that has not been granted.
- **FAILED** — an acceptance predicate was evaluated and failed.
- **NOT_APPLICABLE** — the evidence requirement does not apply, with reason.

Avoid ambiguous phrases such as "done", "ready", "complete" or "verified" without a scoped subject and status.

## 8. Document/link audit

The following latest documents were fetched from `docs/mindloom-architecture-plan` and their content was non-empty:
- Document 322 / Batch 317 — frontend, migration and deployment scope audit;
- Document 323 / Batch 318 — Git-tree enumeration and database contract closure;
- Document 324 / Batch 319 — database threat model, RLS and RPC invariants;
- Document 325 / Batch 320 — read-only catalog queries and synthetic security tests;
- Document 326 / Batch 321 — source manifest closure and safe handoff;
- Document 327 / Batch 322 — owner handoff and decision dependency map.

The master plan and README links for these documents were checked against exact paths. No duplicate document ID was introduced by this batch.

## 9. Remaining cross-document blockers

- Full recursive Git tree remains NOT ENUMERATED.
- Unique merged source manifest count remains NOT CALCULATED.
- Complete migration and SQL schema inventory remains NOT VERIFIED.
- Remote migration history and actual live schema remain NOT ACCESSED.
- RLS, grants and RPC function ACLs remain NOT VERIFIED.
- Assessment replay/rate-limit concurrency tests remain NOT RUN.
- Frontend subject picker still lacks 11 canonical engine subjects; this is an observed source issue, not changed here.
- D-01–D-14 remain PENDING.
- Architecture freeze and PR0 implementation remain NOT AUTHORIZED.

## 10. Current status

- Main HEAD rechecked: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.
- Main tree retained: 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.
- Master plan: version 9.70, history through Batch 323.
- README: stage through Batch 323, next pointer aligned.
- Source manifest: PARTIAL.
- Database evidence: UNVERIFIED.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No application source, tests, dependencies, database, migrations, CI workflows, merge or deployment changes.

## 11. Next batch

**Batch 324 — PR0 Evidence Ledger Schema Validation, Provenance and Status Transition Rules.**

- Define exact field-level constraints and stable ID derivation for source, path, artifact, claim, finding, decision and gate records.
- Specify provenance edge types and anti-orphan referential rules.
- Define allowed status transitions and prohibit upgrading PARTIAL to COMPLETE without required evidence.
- Define schema validation and deterministic test vectors without choosing a canonical digest contrary to D-06.
- Documentation-only; no parser, report generator, tests, dependencies, source, database, workflow, merge or deployment changes.

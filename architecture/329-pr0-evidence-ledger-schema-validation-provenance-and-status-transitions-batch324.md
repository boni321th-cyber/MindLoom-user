# PR0 Evidence Ledger Schema Validation, Provenance and Status Transition Rules — Batch 324

**Document ID:** MINDLOOM-ARCH-329  
**Research batch:** 324  
**Status:** IN_RESEARCH / DRAFT — evidence-ledger contract specification; no parser or schema implementation  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned main baseline:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 268 and 323–328

---

## 1. Executive result

Batch 323 introduced a normalized evidence ledger. This batch specifies the validation, provenance and status rules that prevent that ledger from becoming another untyped collection of loosely related JSON objects.

The ledger must prove:
- every claim has a defined scope and evidence;
- every source path belongs to an exact snapshot;
- every artifact has a reproducible origin and content hash;
- every finding points to affected claims and gates;
- every gate declares its acceptance predicate and required evidence;
- every owner decision is explicit and independently recorded;
- no status is promoted without satisfying its transition requirements.

The ledger's internal identity derivation is separate from the cross-language canonical report digest. D-06/JCS remains pending. The report may not claim a JCS digest or canonical cross-language identity until that decision and its tests are approved.

No JSON Schema file, parser, report generator, test, dependency or application code was created.

## 2. Ledger entity contract

The minimum record types are:

1. SourceSnapshot
2. PathEntry
3. AcquisitionReceipt
4. EvidenceArtifact
5. Claim
6. Finding
7. ProvenanceEdge
8. Decision
9. Gate
10. ValidationRun

Every record has:
- `record_type`;
- `record_schema_version`;
- `record_id`;
- `status` where applicable;
- `created_at` and `updated_at` as UTC timestamps;
- `supersedes` or `superseded_by` links where applicable;
- explicit source/owner scope.

Unknown record types or unsupported schema versions must fail validation rather than be silently ignored.

## 3. Field-level validation rules

### 3.1 SourceSnapshot

Required:
- `snapshot_id`;
- `repository`;
- `commit_sha`;
- `root_tree_sha`;
- `acquisition_method`;
- `tree_truncated`;
- `source_set_status`.

Constraints:
- commit/tree SHA must match the exact Git object identifier format accepted by the acquisition source;
- repository must be a canonical owner/repository pair;
- tree_truncated must be boolean;
- COMPLETE is prohibited if tree_truncated is true or subtree traversal is incomplete;
- acquisition_method must be an enumerated method, not free text;
- timestamps are UTC and are acquisition metadata, not deterministic identity inputs.

### 3.2 PathEntry

Required:
- `path_id`;
- `snapshot_id`;
- `path`;
- `mode`;
- `object_type`;
- `git_object_sha`;
- `roles`;
- `scope_disposition`;
- `fetch_status`;
- `sha_status`.

Constraints:
- path is repository-relative and uses forward slashes;
- reject absolute paths, NUL bytes, empty segments, `.` and `..` segments;
- preserve original Git path bytes; do not Unicode-normalize two distinct Git paths into one;
- file modes and object types must be valid pairs;
- blob-only fields are forbidden for tree/commit objects;
- REQUIRED paths cannot have fetch_status NOT_FETCHED in a COMPLETE snapshot;
- SHA MISMATCH is a blocking finding;
- EXCLUDED_WITH_APPROVAL requires a decision/approval artifact;
- one snapshot cannot contain two conflicting entries with the same normalized path.

### 3.3 AcquisitionReceipt

Required:
- `receipt_id`;
- `acquisition_method`;
- `acquired_at`;
- `actor_or_tool`;
- `target_ref`;
- `result_status`;
- `response_artifact_id` where a response artifact exists.

Constraints:
- the receipt describes what was actually fetched or queried;
- it must not claim an operation that was only planned;
- failures and permission denials are preserved;
- a new acquisition does not erase an older failed receipt;
- branch names are recorded as mutable refs, never substituted for pinned commit identity.

### 3.4 EvidenceArtifact

Required:
- `artifact_id`;
- `artifact_kind`;
- `content_sha256`;
- `byte_length`;
- `media_type`;
- `redaction_status`;
- `origin_locator`;
- `acquisition_receipt_id`.

Constraints:
- SHA-256 is exactly 64 lowercase hexadecimal characters;
- byte_length is a non-negative integer;
- an artifact with redaction_status REDACTED must preserve a redaction receipt;
- learner rows, auth secrets, JWTs, API keys and database credentials are prohibited;
- schema-only evidence must declare that no application row data was collected;
- identical content from different origins may share content_sha256 but must not collapse distinct provenance identities.

### 3.5 Claim

Required:
- `claim_id`;
- `claim_code`;
- `claim_text`;
- `claim_scope`;
- `evidence_level`;
- `verification_method`;
- `status`;
- `evidence_artifact_ids`;
- `limitations`.

Constraints:
- claim text is falsifiable and narrow;
- evidence_level is E0–E5 from Document 328;
- VERIFIED requires at least one supporting artifact and a named verification method;
- E0 declaration alone cannot establish runtime correctness;
- source-only claims cannot be promoted to database/runtime claims;
- contradictory evidence must be represented by CONTRADICTS edges, not omitted;
- missing evidence is recorded as NOT_VERIFIED or BLOCKED, never silently treated as false or true.

### 3.6 Finding

Required:
- `finding_id`;
- `finding_code`;
- `severity`;
- `affected_claim_ids`;
- `impact`;
- `remediation_boundary`;
- `gate_ids`;
- `status`.

Constraints:
- every finding references at least one existing claim;
- severity and status are separate fields;
- a finding may be RESOLVED only when new evidence proves the acceptance condition;
- a documentation correction does not resolve an application/runtime finding;
- a finding cannot be marked RESOLVED merely because a fix is planned.

### 3.7 Decision

Required:
- `decision_id` (D-01 through D-14);
- `decision_text`;
- `owner_status`;
- `approved_choice` or explicit null;
- `rationale`;
- `approver`;
- `approved_at`;
- `approval_artifact_id`.

Constraints:
- PENDING requires approved_choice, approver and approved_at to be null;
- APPROVED requires an explicit choice and approval artifact;
- REVISED requires an explicit alternative and rationale;
- no tool or research batch can change a PENDING decision to APPROVED;
- approval scope must distinguish architecture, implementation, CI, merge and deployment.

### 3.8 Gate

Required:
- `gate_id`;
- `gate_name`;
- `required_claim_ids`;
- `required_artifact_kinds`;
- `acceptance_predicate`;
- `status`;
- `failure_action`;
- `owner_approval_required`.

Constraints:
- COMPLETE requires all required claims VERIFIED and all required artifacts present;
- any unresolved blocking finding keeps the gate BLOCKED or PARTIAL;
- owner_approval_required gates cannot complete without an approval artifact;
- a gate cannot inherit COMPLETE from a parent gate if one of its own predicates is false.

## 4. Stable identity derivation without JCS

D-06 remains pending, so the ledger must not derive IDs by hashing arbitrary JSON serialization.

For source-bound record identity, use a versioned, domain-separated, length-prefixed byte sequence. Conceptually:

```text
identity_bytes =
  domain_tag
  || schema_version
  || field_count
  || for each field in fixed order:
       field_byte_length
       || field_utf8_bytes

record_id = SHA256(identity_bytes)
```

Requirements:
- each record type has its own domain tag;
- field order is fixed by the record type;
- lengths are encoded unambiguously;
- null and empty string have distinct encodings;
- UTF-8 bytes are preserved;
- no locale-dependent collation or platform path separator is used;
- algorithm version is included;
- no Python `hash()`, unordered map iteration or timestamp is used.

Suggested identities:
- SourceSnapshot: repository + commit SHA + root tree SHA;
- PathEntry: snapshot ID + exact Git path bytes;
- EvidenceArtifact: artifact kind + origin locator + content SHA-256;
- Claim: claim code + source locator IDs + raw semantic key + extractor version;
- Finding: finding code + primary claim ID + primary source locator;
- Decision: fixed D-01…D-14 identifier;
- Gate: fixed gate identifier and gate-definition version.

These IDs are internal ledger keys. They are not a canonical JSON report digest and do not approve D-03 capability identity grammar.

## 5. Provenance edge contract

Allowed edge types:

| Edge | From → To | Meaning |
|---|---|---|
| DERIVED_FROM | Artifact → PathEntry/Artifact | artifact was derived from this source |
| SUPPORTS | Artifact → Claim | artifact supports the claim |
| CONTRADICTS | Artifact → Claim | artifact conflicts with the claim |
| DEPENDS_ON | Claim → Claim | one claim requires another |
| AFFECTS | Finding → Gate | finding blocks or changes this gate |
| REQUIRES_DECISION | Gate → Decision | gate requires owner decision |
| VERIFIED_BY | Claim → Artifact | artifact is a test/verification receipt |
| SUPERSEDES | Artifact/Claim/Finding → prior same-kind record | newer evidence replaces prior state |
| IMPLEMENTS | PathEntry → Claim/Decision | source path is evidence of implementation of the contract |

Validation:
- every edge endpoint must exist;
- edge type must allow its endpoint record types;
- no self-edge;
- DERIVED_FROM and DEPENDS_ON subgraphs must be acyclic;
- SUPERSEDES must not create a cycle;
- contradictory evidence must remain visible;
- a missing edge cannot be inferred from similar names or nearby source lines.

## 6. Status vocabulary and transitions

### 6.1 Evidence status

Allowed:
- NOT_ACCESSED;
- NOT_VERIFIED;
- PARTIAL;
- VERIFIED;
- BLOCKED;
- FAILED;
- NOT_APPLICABLE;
- SUPERSEDED.

### 6.2 Action authorization status

Separate allowed values:
- NOT_AUTHORIZED;
- AUTHORIZED_WITH_SCOPE;
- AUTHORIZED;
- REVOKED;
- COMPLETED;
- FAILED.

Evidence status and action authorization must never share a single field. A VERIFIED source file does not authorize editing it; an authorized action does not prove it succeeded.

### 6.3 Evidence transition matrix

| From | To | Required condition |
|---|---|---|
| NOT_ACCESSED | NOT_VERIFIED | acquisition attempted but no supporting proof obtained |
| NOT_ACCESSED | VERIFIED | direct evidence acquired and all claim predicates pass |
| NOT_VERIFIED | PARTIAL | some required evidence exists but coverage incomplete |
| NOT_VERIFIED | VERIFIED | all required evidence acquired and reviewed |
| NOT_VERIFIED | BLOCKED | a concrete prerequisite prevents evaluation |
| PARTIAL | VERIFIED | all missing evidence supplied; all acceptance predicates pass |
| PARTIAL | FAILED | an acceptance predicate is evaluated and fails |
| BLOCKED | NOT_VERIFIED | blocker removed; fresh evaluation required |
| BLOCKED | PARTIAL | some evidence acquired after blocker removal |
| FAILED | PARTIAL | remediation evidence supplied but full acceptance not yet met |
| FAILED | VERIFIED | corrected state is independently re-tested and passes; prior failure remains in history |
| VERIFIED | SUPERSEDED | a newer snapshot/claim replaces it without erasing the old receipt |
| NOT_APPLICABLE | any other state | prohibited unless scope definition changes with rationale |

### 6.4 Forbidden transitions

- PENDING decision → APPROVED without explicit owner artifact.
- PARTIAL → VERIFIED because a document was written.
- NOT_ACCESSED → VERIFIED based on a search snippet.
- FAILED → VERIFIED without a new test/evidence receipt.
- NOT_AUTHORIZED → AUTHORIZED based on "next" or generic research permission.
- Source manifest PARTIAL → COMPLETE without full tree and path reconciliation.
- Database evidence NOT_ACCESSED → VERIFIED based only on a migration test.
- Runtime claim E0/E1 → E3/E4 without runtime/oracle evidence.

## 7. Gate evaluation algorithm

A gate may be COMPLETE only if:
1. gate definition version is pinned;
2. every required claim ID resolves;
3. each required claim is VERIFIED at or above the minimum evidence level;
4. each required artifact exists and hash matches;
5. no blocking finding remains unresolved;
6. all required decisions are APPROVED;
7. owner approval is present where required;
8. scope and source snapshot match the gate's pinned baseline.

Otherwise:
- BLOCKED if a prerequisite/approval is missing;
- PARTIAL if some evidence exists but not all;
- FAILED if an evaluated acceptance predicate fails;
- NOT_ACCESSED if no acquisition/evaluation was attempted.

A gate evaluator must emit the exact unmet predicate list. It must not return a single generic false.

## 8. Validation test vectors

The future schema validator should test at least:

| Vector | Input defect | Expected |
|---|---|---|
| L01 | duplicate path_id | reject |
| L02 | duplicate normalized path in same snapshot | reject |
| L03 | path contains `..` segment | reject |
| L04 | blob mode paired with tree object_type | reject |
| L05 | SHA string has uppercase or wrong length | reject |
| L06 | VERIFIED claim has no supporting artifact | reject |
| L07 | E0 claim marked as runtime verification | reject |
| L08 | orphan SUPPORTS edge | reject |
| L09 | DEPENDS_ON cycle | reject |
| L10 | SUPERSEDES cycle | reject |
| L11 | PENDING decision contains approver | reject |
| L12 | APPROVED decision has no approval artifact | reject |
| L13 | COMPLETE gate contains PARTIAL required claim | reject |
| L14 | source snapshot tree_truncated=true but status COMPLETE | reject |
| L15 | SHA mismatch path marked VERIFIED | reject |
| L16 | NOT_AUTHORIZED action marked COMPLETED | reject |
| L17 | same content hash but distinct origin collapsed to one artifact | reject |
| L18 | timestamp used as deterministic record ID input | reject |
| L19 | null and empty string encode identically | reject |
| L20 | unknown schema version silently accepted | reject |

These are validation specifications, not tests that were created or executed.

## 9. Data minimization and privacy

The ledger stores evidence about software contracts, not learner records.

Prohibited fields:
- raw user emails or profile rows;
- access tokens, refresh tokens, API keys or database credentials;
- raw voice audio;
- assessment answer submissions tied to real users;
- rate-limit bucket contents;
- environment variable values;
- raw production SQL data.

Permitted:
- table/column/function metadata;
- schema-only definitions;
- synthetic UUIDs;
- redacted query receipts;
- aggregate row counts only where safe and explicitly approved.

## 10. Findings

- LED001 — ledger records require explicit type/version and stable field constraints.
- LED002 — source path identity, artifact content identity and semantic claim identity are distinct.
- LED003 — length-prefixed domain-separated IDs avoid relying on noncanonical JSON hashing while D-06 remains pending.
- LED004 — provenance edges require endpoint/type validation and acyclic dependency constraints.
- LED005 — evidence status and action authorization must be separate state machines.
- LED006 — COMPLETE status must be computed from all required claims, artifacts, findings and decisions.
- LED007 — failed evidence must remain in history when a later run supersedes it.
- LED008 — the ledger must not store learner rows, secrets or provider payloads.
- Implementation: NOT AUTHORIZED; no schema/parser/tests were created.

## 11. Next batch

**Batch 325 — PR0 Evidence Ledger Threat Model, Tamper Detection and Reproducible Acquisition Receipts.**

- Threat-model forged, replayed, truncated, reordered and cross-snapshot evidence artifacts.
- Define source artifact integrity, receipt authenticity and reviewer attribution without assuming a signing infrastructure.
- Specify deterministic replay and stale-evidence rejection.
- Define how the ledger detects evidence from a different commit/tree or branch.
- Documentation-only; no parser, schema, tests, dependencies, source, database, CI, merge or deployment changes.

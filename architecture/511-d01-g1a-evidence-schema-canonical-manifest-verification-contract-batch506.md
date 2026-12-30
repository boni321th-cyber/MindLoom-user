# D-01 G1-A Evidence Schema, Canonical Manifest and Verification Report Contract — Batch 506

**Document ID:** MINDLOOM-ARCH-511  
**Research batch:** 506  
**Status:** IN_RESEARCH / DRAFT — logical schema contract; no schema file or validator created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–510  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 505 defines evidence integrity and audit-chain rules. This batch makes the evidence model precise enough for a later validator implementation by defining versioned logical schemas, required/null semantics, canonical manifest construction and deterministic verification report behavior.

The contract is intentionally technology-neutral. It does not yet select JSON Schema, a database schema, a serialization library or a file format for the production artifact store. JSON Schema Draft 2020-12 is a suitable candidate for structural validation, while RFC 8785 is a separate canonicalization standard for deterministic JSON bytes. Schema validation and canonicalization solve different problems and must not be conflated.

No example in this document is a real approval, event, action or test receipt. Illustrative values are symbolic schema placeholders only.

## 2. Schema family and versioning

Each top-level object has:
- schema_id;
- schema_version;
- object_id;
- created_at;
- producer_id;
- data;
- integrity.

Required schema families:

| Schema ID | Purpose |
|---|---|
| approval-package/v1 | frozen scope/approval evidence |
| evidence-manifest/v1 | package-level artifact index |
| evidence-artifact/v1 | artifact descriptor and provenance |
| approval-event/v1 | immutable approval event |
| action-intent/v1 | admitted action/outbox record |
| action-receipt/v1 | dispatch/completion/reconciliation evidence |
| test-receipt/v1 | test workflow/run evidence |
| review-decision/v1 | reviewer decision and findings |
| recovery-incident/v1 | recovery and reconciliation record |
| verification-report/v1 | deterministic package verification outcome |

A breaking change requires a new major schema version. Additive optional fields may use a minor schema revision only if old validators safely reject unknown required semantics and preserve canonicalization rules. Every artifact declares its exact schema version.

## 3. Universal field semantics

### 3.1 Required

A required field must be present and valid. Missing required data causes schema failure; a default must not be invented.

### 3.2 Optional

An optional field may be absent. Absence means the value is not supplied; it does not imply an empty string, zero, false or a default value.

### 3.3 Nullable

A nullable field may be present with explicit null only where the schema says so. Null means known to be inapplicable or intentionally absent; it is not equivalent to missing or unknown.

### 3.4 Unknown/unavailable

Unknown information uses a typed status, not null:
- UNKNOWN;
- NOT_EVALUATED;
- NOT_PRESENT;
- REDACTED;
- UNAVAILABLE;
- NOT_APPLICABLE.

These statuses must not be collapsed. For example, NOT_PRESENT means the artifact was checked and is absent; NOT_EVALUATED means the verifier did not check it.

### 3.5 Additional properties

- Top-level schemas reject unrecognized properties by default.
- Extension data is allowed only under a namespaced extensions object with its own schema/version.
- A verifier must preserve the raw artifact bytes for forensic comparison even when schema validation fails, subject to sensitivity policy.
- Unknown fields cannot be ignored if they could alter authorization meaning.

## 4. Evidence manifest contract

Required manifest fields:
- schema_id and schema_version;
- package_id;
- package_type;
- repository_id;
- stage_id;
- approval_id (explicit null only before approval exists);
- base_commit_sha;
- scope_digest;
- created_at;
- producer_id;
- artifact_count;
- artifacts;
- canonicalization_id;
- digest_algorithm;
- manifest_digest.

Artifact entries are sorted by stable artifact_id before canonicalization. Duplicate artifact IDs or duplicate logical paths within the same namespace are rejected unless the schema explicitly defines a multi-version artifact collection.

Artifact descriptor required fields:
- artifact_id;
- artifact_type;
- logical_path;
- media_type;
- byte_length;
- content_digest;
- schema_id/schema_version for structured artifacts;
- sensitivity_class;
- retention_class;
- provenance;
- availability_status.

Optional fields:
- redacted_from_artifact_id;
- external_reference;
- source_commit_sha;
- source_blob_sha;
- remote_operation_id;
- captured_at;
- transformation_id.

External references must include a locator, access class and expected digest. A URL alone is not proof that the referenced content remains available or unchanged.

## 5. Provenance contract

Every artifact provenance object identifies:
- producer component and version;
- input artifact IDs;
- source repository/commit/blob where relevant;
- transformation name/version where derived;
- creation event or action ID;
- actor reference and role;
- capture time and clock source;
- evidence origin class (LOCAL_LEDGER / GITHUB_API / CI_PROVIDER / MANUAL_REVIEW / DERIVED).

A derived artifact must name all source artifacts needed to reproduce its derivation. A manually transcribed observation must be labeled MANUAL_REVIEW and must not masquerade as provider-originated evidence.

## 6. Approval-event contract

Required:
- event_id;
- approval_id;
- stage_id;
- stream_sequence;
- event_type;
- payload_schema_version;
- canonical_payload_digest;
- previous_event_digest;
- event_digest;
- received_at;
- actor_reference;
- previous_state_version;
- resulting_state_version;
- outcome;
- reason_code.

Event payload fields are event-type-specific and validated against a discriminated schema. An APPROVE event must carry the exact base SHA, scope digest, permitted action set and expiry. A REVOKE event must identify the approval_id and revocation reason. A RECONFIRM event creates a new approval_id; it does not mutate the old stream.

Events are immutable. Corrections are new events referencing the incorrect event and correction rationale.

## 7. Action intent and receipt contracts

### 7.1 Action intent

Required:
- action_id;
- approval_id;
- stage_id;
- action_type;
- admitted_state_version;
- admitted_fencing_epoch;
- baseline_digest;
- scope_digest;
- admission_event_id;
- created_at;
- status.

Optional but typed:
- worker_claim_id;
- lease_expires_at;
- dispatch_attempt_id;
- remote_operation_id;
- idempotency_key_reference (never raw secret);
- cancellation_event_id.

### 7.2 Action receipt

Required:
- receipt_id;
- action_id;
- approval_id;
- action_type;
- admission evidence reference;
- dispatch state;
- remote outcome state;
- result classification (CURRENT / HISTORICAL_ONLY / UNKNOWN / INVALID);
- baseline/scope digests;
- captured_at;
- evidence artifact references.

A receipt cannot set its own result classification without a verifier checking the approval state, baseline and source/action links.

## 8. Test-receipt contract

Required:
- test_receipt_id;
- provider;
- repository_id;
- workflow identity;
- run identity and attempt;
- ref;
- source SHA;
- workflow SHA or workflow definition identity;
- test suite selector;
- started_at and completed_at where known;
- provider conclusion;
- receipt classification;
- evidence artifact references.

If a provider does not expose one of these values, record its availability status and do not fabricate it. A green status for an old SHA is HISTORICAL_ONLY when the approved baseline has changed.

## 9. Verification report contract

### 9.1 Top-level report fields

- report_schema_id/version;
- report_id;
- package_id;
- package_manifest_digest;
- verifier_name/version;
- verification_policy_version;
- started_at/completed_at;
- overall_status;
- check_count;
- checks;
- findings;
- unresolved_count;
- report_digest.

### 9.2 Check result

Each check contains:
- check_id;
- check_category;
- subject_artifact_id or explicit package-level scope;
- status;
- expected;
- observed;
- finding_codes;
- evidence_refs;
- verifier_rule_version.

Status enum:
- PASS;
- FAIL;
- NOT_EVALUATED;
- INCOMPLETE;
- NOT_APPLICABLE.

### 9.3 Overall status

| Condition | Overall status |
|---|---|
| all required checks PASS; optional checks explicitly N/A | PASS |
| any required check FAIL | FAIL |
| any required check missing, inaccessible or not evaluated | INCOMPLETE |
| verification interrupted before all required checks | INCOMPLETE |
| schema invalid or manifest digest invalid | FAIL |
| report cannot establish which policy version ran | FAIL |

There is no WARN state that can be interpreted as PASS. Informational findings may coexist with PASS only when no required check is unresolved.

## 10. Deterministic failure precedence

When multiple findings occur, preserve all findings but choose a primary status in this order:

1. INTEGRITY_FAILURE (manifest/artifact digest mismatch, broken chain);
2. SCHEMA_FAILURE (invalid/missing required fields or unknown major schema);
3. PROVENANCE_FAILURE (source/approval/action linkage mismatch);
4. AUTHORIZATION_FAILURE (stale/revoked/expired/wrong scope);
5. EVIDENCE_COMPLETENESS_FAILURE (required evidence missing/unavailable);
6. REDACTION_OR_ACCESS_FAILURE (required evidence unreadable or unsafe disclosure);
7. POLICY_VERSION_FAILURE (unknown or unsupported verifier policy);
8. PASS only when no required failure exists.

A lower-precedence finding must not hide a higher-precedence failure. Primary status is deterministic; the full finding set remains available.

## 11. Canonicalization and compatibility

- Structural schema validation occurs before canonicalization.
- Canonicalization algorithm and version are explicit.
- The manifest digest excludes its own digest field and any detached signature/checkpoint field; this exclusion rule is versioned.
- Artifact array ordering is deterministic by artifact_id.
- Map/object keys follow the selected canonicalization standard.
- Timestamps use one exact UTC representation; equivalent offsets must normalize before canonicalization.
- Integers and decimals must obey a defined number policy; do not permit non-finite numbers.
- Schema version changes do not silently change the meaning of existing digest fields.
- Verification reports include the canonicalization and digest algorithm IDs used.

## 12. Compatibility and migration rules

- New optional field: old readers may ignore only if it is declared non-authoritative.
- New required field: new major schema version.
- Enum expansion: new values must fail closed in old validators.
- Renamed field: new major version and explicit migration map.
- Changed canonicalization: new canonicalization ID and digest field; preserve old digest.
- Changed redaction rule: new transformation ID and derived artifact.
- Changed verification policy: new policy version; old reports remain historical.
- Never rewrite old artifacts to the newest schema in place; create a derived migrated view linked to the original.

## 13. Validation and adversarial cases

Future validator tests must cover:
- missing required field;
- optional field absent versus explicit null;
- null versus UNKNOWN status;
- duplicate artifact_id;
- duplicate logical path;
- unknown schema version;
- unknown enum value;
- additional property at top level;
- malformed digest or wrong algorithm ID;
- manifest artifact_count mismatch;
- artifact byte_length mismatch;
- artifact digest mismatch;
- invalid previous-event digest;
- event sequence rollback;
- action receipt references wrong approval_id;
- test receipt references old SHA;
- redacted artifact missing original reference;
- report claims PASS while a required check is NOT_EVALUATED;
- unsupported verifier policy version;
- timestamp ambiguity;
- canonicalization mismatch;
- extension namespace collision.

No synthetic approval, event or successful test fixture is created in this research batch.

## 14. Acceptance criteria

- [ ] All ten schema families have explicit field contracts.
- [ ] Required/optional/nullable/unknown semantics are distinct.
- [ ] Unknown enum values fail closed.
- [ ] Top-level additional properties are rejected by default.
- [ ] Manifest and artifact IDs are unique and deterministically ordered.
- [ ] Provenance links are complete for derived artifacts.
- [ ] Event and action receipts bind to approval/baseline/scope versions.
- [ ] Test receipts identify exact workflow/ref/SHA/run attempt or explicitly mark unavailable.
- [ ] Verification report uses PASS/FAIL/NOT_EVALUATED/INCOMPLETE/N/A.
- [ ] Failure precedence is deterministic and full findings are retained.
- [ ] Schema/canonicalization/policy migrations preserve old evidence.
- [ ] No schema file, validator, fixture, evidence package or test is created.

## 15. References

- JSON Schema Specification, Draft 2020-12: https://json-schema.org/specification
- RFC 8785 — JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html

JSON Schema validates structure and constraints; RFC 8785 defines canonical JSON representation for consistent hashing/signing. Neither alone proves the truth of evidence or the identity/authority of an actor.

## 16. Current state

- Documentation-only logical schema contract.
- No schema, validator, evidence package, artifact or test was created.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 17. Next batch

**Batch 507 — D-01 G1-A Evidence Verification Test Matrix, Negative Cases and Independent Reviewer Protocol.**

- Convert every schema, integrity, provenance, authorization and retention requirement into a verification matrix.
- Define negative and adversarial package mutations.
- Specify independent reviewer checks and evidence reproducibility.
- Define coverage and release gates for a future validator.
- Documentation-only; no validator, schema, fixtures or tests are created.

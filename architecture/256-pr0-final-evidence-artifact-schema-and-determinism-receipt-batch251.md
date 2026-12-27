# PR0 Final Evidence Artifact Schema and Cross-Process Determinism Receipt — Batch 251

**Document ID:** MINDLOOM-ARCH-256  
**Research batch:** 251  
**Status:** IN_RESEARCH / DRAFT — schema and receipt specification only; no generator/tests executed  
**Parent:** Document 255  
**Schema dialect recommendation:** JSON Schema Draft 2020-12  
**Canonical digest:** RFC 8785 JCS + SHA-256

---

## 1. Purpose

This batch defines the final report artifact envelope and the separate evidence bundle needed for PR0 acceptance. It does not implement the report generator, canonicalizer, import guard or tests.

The artifact must answer five independent questions:
1. What exactly was inventoried at a specific source commit?
2. Was the inventory complete and internally consistent?
3. Was runtime manifest enumeration performed safely and compared with static source?
4. Which CI/oracle/resource/owner evidence exists for this exact commit?
5. Which conclusions remain unknown, blocked or pending?

A single boolean success flag is prohibited because it would conflate source inventory, test execution, independent correctness, resource admission and owner approval.

## 2. Artifact separation

Use three distinct artifacts:

### A. CCM report JSON
Stable, machine-readable source inventory, findings, count assertions and evidence references. It is the object canonicalized by JCS.

### B. Evidence bundle
External, potentially large evidence:
- exact-commit CI run metadata;
- clean-subprocess import guard output;
- manifest runtime output;
- parser diagnostics;
- Python/TypeScript JCS golden-vector output;
- test/oracle receipts;
- resource measurements if later authorized;
- source files or diffs only as immutable references, not copied code.

The report references evidence by stable evidence ID, artifact URI and SHA-256. Do not embed large logs or arbitrary exception dumps in the report.

### C. Owner decision/approval record
Separate record of D-01–D-14 decisions and implementation authorization. A report digest does not prove that the owner approved the architecture. An owner approval must bind to the exact report/decision-record digest and identify which decisions were approved or revised.

## 3. Top-level report schema

Recommended schema identifier:
`https://mindloom.example/schemas/ccm-report-1.0.0.json`

Recommended schema dialect:
`https://json-schema.org/draft/2020-12/schema`

Top-level shape:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://mindloom.example/schemas/ccm-report-1.0.0.json",
  "title": "MindLoom Capability Coverage Manifest Report",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "report_schema_version",
    "generator_version",
    "repository",
    "source",
    "status",
    "summary",
    "records",
    "findings",
    "evidence_refs",
    "report_digest"
  ],
  "properties": {
    "report_schema_version": {"const": "1.0.0"},
    "generator_version": {"type": "string", "minLength": 1},
    "repository": {"$ref": "#/$defs/repository"},
    "source": {"$ref": "#/$defs/source"},
    "status": {"$ref": "#/$defs/status"},
    "summary": {"$ref": "#/$defs/summary"},
    "records": {"$ref": "#/$defs/records"},
    "findings": {
      "type": "array",
      "items": {"$ref": "#/$defs/finding"}
    },
    "evidence_refs": {
      "type": "array",
      "items": {"$ref": "#/$defs/evidenceRef"}
    },
    "generated_at": {"type": "string", "format": "date-time"},
    "report_digest": {"$ref": "#/$defs/digest"}
  }
}
```

This is the envelope outline, not a final validated schema file. All nested definitions must be completed and validated before PR0 implementation.

## 4. Nested record definitions

### 4.1 Repository and source

Repository:
- repository_full_name;
- source_branch;
- default_branch;
- source_commit (40-character lowercase hex);
- source_commit_verified (boolean);
- source_tree_digest (SHA-256);
- source_file_records (array).

SourceFileRecord:
- path (repository-relative POSIX path);
- sha256;
- byte_length (non-negative safe integer);
- role (subject_engine | shared_registry | base_engine | global_core | router | validator | api | test | schema | other);
- start/end line references where relevant;
- parse_status;
- source_commit.

Do not include local absolute paths. File paths are relative to the repository and are digest-bound.

### 4.2 Status

Required status dimensions:
- inventory_status: complete | partial | failed;
- source_commit_status: verified | unverified | mismatch;
- ast_parse_status: passed | partial | failed;
- runtime_manifest_status: passed | unknown | failed;
- parity_status: passed | partial | failed | unknown;
- routing_parity_status: passed | partial | failed | unknown;
- validator_parity_status: passed | partial | failed | unknown;
- import_guard_status: passed | failed | unknown;
- ci_execution_status: passed | failed | partial | unknown;
- oracle_status: passed | failed | partial | unknown;
- resource_status: admitted | blocked | unmeasured;
- owner_decision_status: pending | approved | revised;
- implementation_authorization: not_authorized | authorized;
- production_readiness: const false for a PR0 report.

Status fields are evidence-backed, not inferred from count totals.

### 4.3 Summary counts

Every count is a non-negative integer within JavaScript's exact integer range.

Required count fields:
- subject_manifest_count;
- alias_count;
- inherited_retrieval_registration_count;
- direct_capability_declaration_count;
- discipline_shared_declaration_count;
- subject_specific_declaration_count;
- subject_scoped_registration_count;
- global_shared_registration_count;
- raw_registration_count;
- candidate_behavior_identity_count (nullable/pending until D-02);
- router_domain_query_count;
- router_knowledge_search_count;
- router_custom_capability_pair_count;
- router_total_entry_count;
- router_allowed_subject_count;
- validator_subject_allowlist_count;
- validator_shared_branch_count;
- direct_test_reference_count;
- missing_direct_test_count;
- unresolved_record_count;
- p0/p1/p2/unknown finding counts.

Counts are computed from records. Expected counts are acceptance assertions only.

### 4.4 RegistrationRecord

Required fields:
- registration_id (current raw identity; not normalized);
- scope: subject | global_shared;
- subject_id (required for subject scope);
- capability_id;
- registration_origin: inherited | direct | discipline_shared | global_shared;
- version;
- required_fields array;
- description_expression;
- description_rendered (nullable if unresolved);
- handler_binding_expression;
- handler_binding_static_target (nullable);
- schema_status;
- resource_status;
- verification_status;
- source_refs array.

Do not invent input types, output schemas, units, risk class or timeouts. Represent missing values as explicit status fields rather than omitted claims.

### 4.5 PolicyRecord

RouterPolicyRecord:
- policy_id;
- subject_id;
- capability_id;
- policy_kind;
- required_fields;
- optional_fields;
- grounding_policy;
- disposition_id;
- source_ref.

ValidatorPolicyRecord:
- policy_id;
- capability identity;
- policy_kind: allowlist | shared_branch;
- structural_checks;
- semantic_checks;
- independent_oracle_status;
- release_status_behavior;
- display_allowed_behavior;
- source_ref.

### 4.6 TestReferenceRecord

- test_reference_id;
- subject_id;
- capability_id;
- test_file_ref;
- test_method;
- test_kind;
- defined_status;
- executed_status;
- source_commit;
- ci_evidence_ref (nullable);
- oracle_evidence_ref (nullable).

For current source, the 55 test cases are defined; execution status remains unknown until exact-commit CI evidence is attached.

### 4.7 Finding

- finding_id (stable);
- severity: P0 | P1 | P2;
- evidence_status: confirmed_source | runtime_confirmed | test_confirmed | inferred | unknown;
- category;
- title;
- description;
- affected_record_ids;
- affected_decision_ids;
- affected_pr_packages;
- required_resolution;
- resolution_status;
- resolution_evidence_refs.

### 4.8 EvidenceRef

- evidence_id;
- evidence_type: source_static | manifest_runtime | import_guard | ci_test | oracle | resource | owner_approval | manual_review;
- evidence_status;
- repository/source_commit;
- producer/version;
- artifact_uri (optional);
- artifact_sha256 (optional);
- exact command/workflow/run/attempt where applicable;
- timestamp;
- notes.

An evidence URI without an artifact digest is a locator, not immutable evidence.

## 5. Canonical payload and digest rules

### 5.1 Canonicalization

- Canonicalize the report payload with RFC 8785 JSON Canonicalization Scheme.
- Encode canonical JSON as UTF-8.
- Compute SHA-256 over the canonical bytes.
- Emit lowercase 64-character hexadecimal digest.
- Python and TypeScript/Node must produce identical canonical bytes and digest for the same payload.

### 5.2 Digest inclusion

Include:
- report_schema_version;
- generator_version;
- repository identity;
- source branch and exact source commit;
- source file paths and SHA values;
- all record arrays;
- count assertions;
- findings and their evidence states;
- policy snapshots;
- owner decision statuses;
- test/oracle/resource evidence status;
- inventory completeness.

### 5.3 Digest exclusion

Exclude:
- generated_at;
- report_digest itself;
- run nonce/process ID;
- machine-local absolute paths;
- temporary directories;
- wall-clock durations and volatile logs;
- unordered diagnostic stack traces;
- environment secrets.

If runtime measurements are later included, store deterministic measurement summaries in the report only if they are part of a defined evidence schema; keep raw logs in the evidence bundle.

### 5.4 Number and Unicode policy

- No floating-point numeric values in report schema v1.
- Counts and line/byte lengths are non-negative integers within 2^53−1.
- Exact decimal measurements are strings with explicit units and a declared decimal grammar.
- Timestamps are RFC 3339 date-time strings.
- Reject NaN, Infinity, -Infinity, undefined and invalid Unicode.
- Reject duplicate JSON object keys before ordinary object construction.
- Preserve Bangla/Unicode code points exactly; do not normalize or transliterate text as part of digest canonicalization.
- JCS property ordering follows RFC 8785, not locale sorting or Python dict insertion order.
- Arrays are explicitly sorted by stable identity where order is not semantic; source order is preserved only where the schema declares it meaningful.

## 6. Cross-process determinism receipt

The evidence bundle should include a DeterminismRunReceipt for each run:

Fields:
- receipt_id (outside report digest);
- source_commit;
- report_schema_version;
- generator_version;
- runtime_name/version;
- OS/platform/architecture;
- PYTHONHASHSEED;
- process_isolation_profile;
- input_source_tree_digest;
- canonical_payload_sha256;
- report_digest;
- report_artifact_sha256;
- exit_code;
- elapsed_ms and peak_rss_bytes (evidence only);
- forbidden_import_attempts;
- handler_execution_attempts;
- network/database/filesystem-write attempts;
- evidence_artifact_uri and SHA.

Required run pair:
- Run A: fresh process, PYTHONHASHSEED=1.
- Run B: fresh process, PYTHONHASHSEED=987654321.
- Same exact source commit and generator version.
- Separate temporary output locations.
- Same canonical payload bytes and same report_digest.
- No forbidden imports, handler calls, network/database/secret access or project writes.
- Runtime environment differences must be recorded; any difference affecting report bytes is a determinism failure.

A deterministic report does not mean the application is correct; it means the inventory artifact is reproducible.

## 7. Python/TypeScript JCS golden vectors

The evidence bundle must contain cross-language receipts for:
1. nested object property order;
2. Bangla text;
3. supplementary-plane Unicode property names;
4. escaped control characters;
5. array order preservation;
6. negative zero behavior;
7. integer safe-range rejection policy;
8. decimal-as-string handling;
9. non-finite rejection;
10. duplicate-key rejection;
11. lone surrogate rejection;
12. generated_at and digest exclusion behavior.

Each vector has:
- vector_id;
- input bytes;
- expected canonical bytes;
- expected SHA-256;
- Python output;
- TypeScript/Node output;
- pass/fail.

No report digest is accepted until all required vectors pass.

## 8. Strict JSON parsing note

Python's standard JSON decoder can be configured with object_pairs_hook to reject duplicate keys and parse_constant to reject non-finite values. The eventual implementation must do this before building the canonical payload.

JavaScript JSON.parse does not expose duplicate object keys after parsing. If the TypeScript/Node verifier must reject duplicate keys in untrusted incoming report bytes, use a strict parser that exposes object member pairs or validate raw tokens before object materialization. Do not assume JSON.parse can detect duplicates after the fact.

## 9. Owner approval record binding

Owner approval is not embedded as a mutable boolean in the report. It is a separate record containing:
- decision_record_version;
- exact D-01..D-14 IDs;
- each decision's approved/revised/pending status;
- selected option/default;
- rationale;
- report_digest and decision-document SHA being approved;
- approver identity/role as authorized by the repository process;
- approval timestamp;
- implementation scope authorized (PR0 only or broader).

The report may reference this record by evidence ID and digest. No approval should be inferred from the fact that research continued or documentation was updated.

## 10. PR0 artifact layout proposal

Repository artifact layout after explicit approval:

- architecture/reports/ccm/report.json — canonical CCM report;
- architecture/reports/ccm/evidence/ — small machine-readable receipts and references;
- CI artifact — raw logs and import guard output, not committed secrets;
- architecture/reports/ccm/README.md — how to verify digest and interpret status.

Do not commit:
- API keys;
- provider environment snapshots;
- local absolute paths;
- raw learner data;
- large arbitrary logs;
- secrets or database dumps.

The actual paths and whether report.json is committed or published as a CI artifact require owner approval. No directory or file is created in this batch.

## 11. Acceptance criteria

1. JSON Schema Draft 2020-12 validates the report envelope.
2. Unknown fields are rejected at all levels unless a versioned extension point explicitly permits them.
3. Every record has stable identity and source provenance.
4. Summary counts equal array lengths and documented grouped totals.
5. Partial inventory cannot be labelled complete.
6. Runtime/test/oracle/resource unknown states remain explicit.
7. Report payload is canonical JCS and digest reproducible across Python/TypeScript.
8. Two independent processes produce identical canonical bytes and digest.
9. Source commit and file SHA values match the pinned commit.
10. Owner approval record is separate and binds the exact report digest.
11. PR0 production_readiness remains false.
12. No code, test, dependency, CI or runtime behavior changes in the schema-design package.

No schema file, generator, report artifact or determinism test was created or executed in this batch.

## 12. Next batch

**Batch 252 — PR0 Evidence Bundle Verification, CI Run Identity and Artifact Retention Policy.**

- Define exact GitHub Actions run identity and stale-run rejection.
- Specify how source commit, workflow attempt, test command, runner environment and artifact digest are bound.
- Define artifact retention and verification without storing secrets or learner data.
- Reconcile report digest, evidence bundle digest and owner approval digest.
- Documentation-only; no CI workflow or generator implementation until explicit owner approval.

## 13. References

- RFC 8785 — JSON Canonicalization Scheme.
- JSON Schema Draft 2020-12 — report schema validation.
- Documents 231–233 — CCM/JCS/import guard/determinism test design.
- Documents 252–255 — inventory, AST parser, source map and severity model.

No generator, schema file, report, test or import guard was implemented or executed. No source, dependency, CI, API, database, migration, merge or deployment changed.

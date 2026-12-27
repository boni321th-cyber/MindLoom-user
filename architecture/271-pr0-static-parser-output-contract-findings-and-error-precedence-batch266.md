# PR0 Static Parser Output Contract, Finding Code Registry and Error Precedence — Batch 266

**Document ID:** MINDLOOM-ARCH-271  
**Research batch:** 266  
**Status:** IN_RESEARCH / DRAFT — output contract only; no schema or parser created  
**Parent:** Documents 253, 255, 256, 263, 268–270  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

---

## 1. Purpose

The PR0 CCM report must be machine-readable, deterministic, auditable and honest about partial evidence. It must not collapse “unknown”, “not parsed”, “not present” and “failed” into one empty list or green status.

This document defines:
- top-level report contract;
- record identity and status;
- stable finding codes;
- severity and blocking rules;
- deterministic ordering and finding IDs;
- root-cause/error precedence;
- digest scope;
- source span semantics;
- partial/failed report behavior.

## 2. Top-level report contract

The report contains two layers:

### 2.1 Deterministic inventory payload

Required:
- schema_version;
- report_type;
- source_commit;
- source_tree_identity;
- parser_version;
- parser_grammar_version;
- runtime_python_version;
- source_files;
- counts;
- records;
- findings;
- inventory_status;
- inventory_digest.

This payload contains no generated timestamp, random identifier, absolute path or host-specific path.

### 2.2 Volatile evidence receipt

Separate from the deterministic payload:
- workflow_run_id;
- job_id;
- run_attempt;
- generated_at;
- runner identity;
- command;
- exit code;
- artifact URI;
- artifact SHA-256;
- signer/attestation identity if used.

The evidence receipt binds the deterministic inventory digest to the execution event. It is not part of the inventory digest itself.

## 3. Record types

### 3.1 SourceFileRecord
- source_path: repository-relative POSIX path;
- source_sha256;
- source_size_bytes;
- parse_status;
- parser_python_version;
- source_encoding;
- source_span_count;
- unsupported_node_count.

### 3.2 SubjectRecord
- subject_id;
- factory_source_ref;
- module_path;
- constructor_source_ref;
- canonical_subject_status;
- alias_refs;
- capability_record_refs.

### 3.3 AliasRecord
- alias_value;
- canonical_subject_id;
- source_ref;
- alias_kind;
- normalized_collision_status.

### 3.4 CapabilityRecord
- capability_id;
- qualified_capability_id;
- subject_id or shared scope;
- declaration_kind: direct | shared | inherited | global_shared;
- handler_reference;
- required_fields;
- optional_fields;
- version;
- description_expression_status;
- source_ref;
- registration_refs;
- record_status.

Do not render a dynamic description expression as though it were a resolved literal.

### 3.5 RouterPolicyRecord
- subject_id;
- capability_id;
- input_contract_ref;
- selectable_disposition;
- source_ref;
- record_status.

### 3.6 ValidatorPolicyRecord
- capability_id;
- allowlist_or_branch;
- validation_kind;
- release_behavior;
- source_ref;
- record_status.

### 3.7 TestReferenceRecord
- subject_id;
- capability_id;
- test_file;
- test_symbol/template;
- reference_kind: direct_matrix | shared_handler | generated_regression | optional_adapter | validator | metamorphic | integration;
- exact_source_ref;
- evidence_status.

### 3.8 GeneratedTestTemplateRecord
- template_id;
- subject_id;
- capability_id;
- loop_bound;
- generated_case_count;
- name_template;
- source_ref;
- parse_status.

It records the restricted syntax template and literal loop bound. It does not execute or materialize arbitrary generated test code.

## 4. Record and evidence status vocabulary

### 4.1 Record status

| Status | Meaning |
|---|---|
| CONFIRMED | literal source declaration parsed and cross-file identity resolved |
| PARTIAL | some fields parsed, but one or more required details unresolved |
| UNRESOLVED | required identity/handler/contract could not be statically established |
| CONFLICT | two or more sources disagree or duplicate identity exists |
| NOT_APPLICABLE | the record type does not apply to this source |

### 4.2 Evidence status

| Status | Meaning |
|---|---|
| PRESENT | evidence record exists and matches the pinned source commit |
| MISSING | evidence is required but no record exists |
| UNKNOWN | not established by inspected evidence |
| STALE | evidence refers to an older source/data version |
| BLOCKED | evidence cannot be accepted due to a policy/license/safety block |

Never substitute an empty array for UNKNOWN or MISSING.

## 5. Finding code registry

Each finding contains:
- finding_id;
- code;
- severity;
- category;
- source_ref(s);
- affected_record_refs;
- message;
- details;
- root_cause_finding_id (nullable);
- blocks_report;
- blocks_capability;
- suggested_resolution;
- status.

### 5.1 Source integrity and parsing

| Code | Severity | Meaning |
|---|---|---|
| CCM-SRC-001 | P0 | source file missing |
| CCM-SRC-002 | P0 | source SHA mismatch |
| CCM-SRC-003 | P0 | strict UTF-8 decode failure |
| CCM-SRC-004 | P0 | Python syntax error |
| CCM-SRC-005 | P1 | unsupported source encoding/BOM handling |
| CCM-SRC-006 | P1 | required AST source span unavailable |
| CCM-SRC-007 | P0 | source commit not bound to report |

### 5.2 AST grammar and dynamic expressions

| Code | Severity | Meaning |
|---|---|---|
| CCM-AST-001 | P0 | unsupported AST node in required identity expression |
| CCM-AST-002 | P0 | dynamic subject identity |
| CCM-AST-003 | P0 | dynamic capability identity |
| CCM-AST-004 | P1 | dynamic description/metadata expression |
| CCM-AST-005 | P0 | unsupported dynamic registration |
| CCM-AST-006 | P1 | dynamic registration condition |
| CCM-AST-007 | P1 | unresolved handler binding |
| CCM-AST-008 | P0 | generated test loop outside restricted grammar |
| CCM-AST-009 | P1 | generated test count unknown |
| CCM-AST-010 | P0 | AST traversal limit exceeded |

### 5.3 Identity and registration

| Code | Severity | Meaning |
|---|---|---|
| CCM-ID-001 | P0 | duplicate subject factory key |
| CCM-ID-002 | P0 | duplicate alias |
| CCM-ID-003 | P0 | alias target unknown |
| CCM-ID-004 | P1 | alias chain not permitted by policy |
| CCM-ID-005 | P0 | alias/canonical collision |
| CCM-ID-006 | P0 | duplicate qualified capability ID |
| CCM-ID-007 | P1 | invalid capability ID grammar |
| CCM-REG-001 | P0 | shared registration call missing |
| CCM-REG-002 | P0 | shared registration tuple arity invalid |
| CCM-REG-003 | P0 | registration subject mismatch |
| CCM-REG-004 | P0 | inherited expansion count/identity mismatch |
| CCM-REG-005 | P1 | required/optional field overlap |
| CCM-REG-006 | P1 | shared handler definition not found |

### 5.4 Router, validator and API parity

| Code | Severity | Meaning |
|---|---|---|
| CCM-ROUTE-001 | P0 | router subject unknown |
| CCM-ROUTE-002 | P0 | router capability unknown for subject |
| CCM-ROUTE-003 | P0 | router input contract unresolved |
| CCM-VAL-001 | P0 | validator allowlist unresolved |
| CCM-VAL-002 | P0 | validator branch unresolved |
| CCM-PARITY-001 | P0 | LLM-selectable router capability has no validator policy |
| CCM-PARITY-002 | P1 | validator-only capability not declared as a router choice |
| CCM-PARITY-003 | P1 | API subject/alias schema differs from canonical registry |
| CCM-PARITY-004 | P1 | unreachable/dead router branch |

### 5.5 Test references and report integrity

| Code | Severity | Meaning |
|---|---|---|
| CCM-TEST-001 | P1 | duplicate direct test pair |
| CCM-TEST-002 | P1 | unresolved test identity |
| CCM-TEST-003 | P1 | capability has no test reference |
| CCM-TEST-004 | P2 | capability absent from direct matrix but has another test kind |
| CCM-TEST-005 | P1 | optional adapter success path unproven |
| CCM-REPORT-001 | P0 | required inventory count mismatch |
| CCM-REPORT-002 | P0 | required source map incomplete |
| CCM-REPORT-003 | P0 | report schema validation failed |
| CCM-REPORT-004 | P0 | JCS canonicalization mismatch |
| CCM-REPORT-005 | P0 | cross-process digest mismatch |
| CCM-REPORT-006 | P0 | import/side-effect guard violation |

### 5.6 Oracle, resource and license evidence

| Code | Severity | Meaning |
|---|---|---|
| CCM-EVID-001 | INFO | independent oracle unknown |
| CCM-EVID-002 | INFO | authoritative/human review unknown |
| CCM-EVID-003 | INFO | resource profile unmeasured |
| CCM-EVID-004 | INFO | full integrated learner path not established |
| CCM-EVID-005 | P1 | evidence refers to stale source commit |
| CCM-LIC-001 | P1 | reference dataset license unknown |
| CCM-LIC-002 | P0 | prohibited data redistribution attempted |
| CCM-LIC-003 | P1 | attribution/share-alike obligations unresolved |

The exact numeric severity can be refined after D-09/D-10 approval, but code identity must remain stable once published.

## 6. Severity policy

- **P0:** invalidates the report's completeness/trust boundary or creates a safety/legal violation. Report status becomes FAILED.
- **P1:** material unresolved inventory/parity/evidence issue. Report may be PARTIAL but cannot support production readiness.
- **P2:** non-blocking warning or coverage limitation. Report may be COMPLETE if all required inventory is present.
- **INFO:** evidence status unknown or not measured; not a parser failure but blocks any claim that the evidence exists.
- **UNKNOWN:** use as an evidence status, not a severity.

A report can be COMPLETE while containing INFO findings such as oracle/resource evidence not yet collected. COMPLETE means the static inventory is complete, not that the product is production-ready.

## 7. Error precedence

When multiple conditions exist, report root causes in this order:

1. source identity/commit/SHA integrity;
2. byte decoding and source encoding;
3. Python syntax parsing;
4. AST grammar support and dynamic expressions;
5. subject/capability identity and duplicate collisions;
6. registration ownership and inherited expansion;
7. router/validator/API parity;
8. test-reference extraction;
9. count and completeness assertions;
10. report schema, JCS digest and cross-process determinism;
11. oracle/resource/license evidence statuses.

Do not emit downstream false errors when an upstream source is unavailable or unparsable.

Example:
- If global_core.py SHA mismatches, emit CCM-SRC-002.
- Mark subject factory/alias records from that file UNRESOLVED.
- Do not emit 25 separate “missing subject” findings from the same absent source.
- Emit one dependent completeness finding referencing the root source finding.

## 8. Stable finding ID and deterministic ordering

### 8.1 Finding ID

Compute finding_id from a canonical object containing:
- source_commit;
- code;
- repository-relative source path;
- start/end line and UTF-8 byte offsets;
- qualified subject/capability identity, if known;
- stable details discriminator.

Use JCS then SHA-256. Do not include:
- generated_at;
- runner hostname;
- absolute filesystem path;
- stack trace;
- random UUID;
- unordered dictionary iteration output.

### 8.2 Ordering

Sort records by:
1. record type;
2. subject_id;
3. qualified capability ID;
4. source path;
5. start line;
6. start UTF-8 byte offset.

Sort findings by:
1. severity order P0, P1, P2, INFO;
2. source path;
3. start line;
4. start UTF-8 byte offset;
5. code;
6. finding_id.

All lists must have deterministic ordering before canonicalization.

## 9. Source span semantics — important Python AST detail

Python AST source positions:
- lineno/end_lineno are 1-based line numbers;
- col_offset/end_col_offset are UTF-8 byte offsets, not Unicode code-point columns;
- end positions are optional.

Bangla/Unicode source text makes this distinction important. The report must label column offsets as UTF-8 bytes and must not display them as character indexes.

The parser should store:
- start_line;
- start_col_utf8_bytes;
- end_line;
- end_col_utf8_bytes;
- source_segment_digest;
- source_segment when safe and bounded.

Do not slice a Python Unicode string directly using AST UTF-8 byte offsets without converting correctly.

Also, do not use ast.literal_eval as a blanket safe parser for untrusted or large AST expressions. Python's own documentation warns that literal_eval does not execute arbitrary Python code but can still exhaust memory or the C stack. Manually interpret only the small allowlisted literal node forms and enforce node/depth/size limits.

## 10. Digest scope

- inventory_digest = SHA-256(JCS(deterministic_inventory_payload_without_inventory_digest)).
- Evidence receipt contains inventory_digest plus workflow/run/runner/time fields.
- Do not include inventory_digest inside its own digest input.
- Do not include volatile evidence receipt fields in deterministic payload.
- A P0 report may still produce a diagnostic digest, but status must remain FAILED.
- A PARTIAL report must include all known records plus explicit unresolved findings; never silently omit unsupported declarations.

## 11. Report status

| Status | Condition |
|---|---|
| COMPLETE | all required source files parsed, required inventory extracted, no P0, count and parity rules satisfied |
| PARTIAL | no source-integrity/syntax failure, but P1/unresolved grammar/parity or evidence gaps remain |
| FAILED | any P0 source/identity/count/schema/digest/import-guard failure |
| UNAVAILABLE | required source commit/files cannot be retrieved or bound |

Do not equate COMPLETE with production-ready, A1/A2 verified or safe for learner-facing release.

## 12. Next batch

**Batch 267 — PR0 Finding-to-Remediation Map, Evidence Status Transitions and Report Consumer Contract.**

- Define which findings can be resolved by source correction, owner decision, independent oracle, license review or resource benchmark.
- Define status transitions and immutable resolution history.
- Define what CI annotations and PR comments can display without exposing secrets.
- Define report consumer rules for master plan, architecture dashboard and later PRs.
- Documentation-only; no parser/report implementation.

## 13. References

- [Python 3.12 AST documentation](https://docs.python.org/3.12/library/ast.html): AST line numbers are 1-based; column offsets are UTF-8 byte offsets; end positions can be optional.
- [Python ast.literal_eval documentation](https://docs.python.org/3.12/library/ast.html#ast.literal_eval): does not execute arbitrary code, but can still cause memory/stack exhaustion on malicious input.
- [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12).
- [RFC 8785 — JSON Canonicalization Scheme](https://www.rfc-editor.org/rfc/rfc8785).

No schema, parser, finding registry, test, dependency, CI, source, API, database, migration, merge or deployment changed.

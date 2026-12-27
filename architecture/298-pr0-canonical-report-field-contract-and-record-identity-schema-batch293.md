# PR0 Canonical Report Field-Level Contract and Record Identity Schema — Batch 293

**Document ID:** MINDLOOM-ARCH-298  
**Research batch:** 293  
**Status:** IN_RESEARCH / DRAFT — field-level report contract; no schema files created  
**Schema version proposal:** 1.0.0  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 266, 274–295

---

## 1. Executive result

This batch defines the proposed canonical PR0 report structure and identity model.

The report is an immutable, source-bound inventory of:
- the exact source snapshot;
- parser/toolchain identity;
- source files and parse outcomes;
- broad candidate ledger;
- subjects, aliases and capability records;
- router, validator, API and test references;
- bounded binding proof receipts;
- proof graph;
- semantic invariants and findings;
- derived summary and report status.

It must not include raw source files, learner data, environment secrets, local absolute paths, runtime object representations or its own report digest. The report digest belongs in the separate execution receipt to avoid circularity.

## 2. Canonical report top-level structure

Proposed top-level object:

| Field | Type | Required | Purpose |
|---|---|---:|---|
| schema_id | string | yes | Immutable report schema ID |
| schema_version | string | yes | Semantic schema version |
| report_id | string | yes | Stable identity for source/parser/schema snapshot |
| report_status | enum | yes | Derived COMPLETE/PARTIAL |
| source_snapshot | object | yes | Commit/tree/manifest identity |
| parser_identity | object | yes | Runtime/parser/extractor/config identity |
| source_files | array | yes | Per-file hashes, sizes, parse status and counts |
| subjects | array | yes | Canonical subject factory records |
| aliases | array | yes | Alias-to-canonical subject mappings |
| capability_templates | array | yes | Two inherited base templates |
| capabilities | array | yes | Direct/shared/inherited/global records |
| router_entries | array | yes | QuestionRouter contracts |
| validator_policies | array | yes | Subject validator IDs and shared branches |
| api_contracts | array | yes | Accepted subject values and persistence map |
| test_references | array | yes | Direct, shared, metamorphic, optional and template references |
| candidates | array | yes | Broad AST candidate ledger |
| binding_proofs | array | yes | EX01–EX18 binding/pattern proof receipts |
| proof_graph | object | yes | Typed graph nodes and edges |
| invariants | array | yes | Semantic invariant results |
| findings | array | yes | Deterministic unresolved/error/warning records |
| summary | object | yes | Derived counts and gate results |

No top-level field may be silently omitted. Empty arrays are represented as empty arrays, not null.

## 3. Source snapshot contract

### 3.1 source_snapshot
- repository_full_name;
- source_commit_sha;
- source_tree_sha;
- git_object_format;
- source_manifest_version;
- source_manifest_digest;
- required_file_count;
- acquired_file_count;
- parsed_file_count;
- source_path_set_digest.

### 3.2 source_files item
- file_id;
- path (repository-relative, forward slash);
- git_mode;
- git_blob_sha;
- raw_sha256;
- size_bytes;
- encoding_policy;
- parse_status;
- python_ast_node_count;
- candidate_count;
- unresolved_candidate_count;
- source_line_count;
- findings[].

The report contains hashes and metadata only, not the full source bytes.

## 4. Parser identity contract

Required:
- parser_name;
- parser_version;
- parser_implementation;
- python_implementation;
- python_version_full;
- python_major_minor;
- python_grammar_family;
- ast_module_contract_digest;
- extractor_grammar_version;
- detector_rules_version;
- scope_resolver_version;
- proof_graph_version;
- semantic_validator_version;
- source_encoding_policy_version;
- source_span_mapping_version;
- report_schema_version;
- jcs_package_name/version;
- jcs_domain_version;
- parser_config_digest;
- audit_lock_digest.

Execution-specific timestamps, runner and job IDs remain in execution_receipt.json, not the stable report.

## 5. Source locator contract

Every source-derived candidate/record/proof/finding must refer to one or more source locators.

Fields:
- locator_id;
- file_id;
- path;
- git_blob_sha;
- raw_sha256;
- start_byte;
- end_byte (exclusive);
- start_line (1-based);
- start_col_utf8 (0-based UTF-8 byte column);
- end_line (1-based);
- end_col_utf8 (0-based UTF-8 byte column);
- ast_node_type;
- source_span_sha256.

Rules:
- 0 <= start_byte <= end_byte <= size_bytes;
- start/end line and byte-column mapping must agree with Document 277;
- path and blob hashes must match source_files;
- no local absolute path;
- no raw source excerpt in canonical report;
- zero-length spans are permitted only for explicitly documented synthetic/module-level anchors.

## 6. Subject and alias records

### 6.1 Subject record
- subject_record_id;
- subject_id;
- module_path;
- module_stem;
- engine_class_name;
- factory_pattern_id;
- source_locators[];
- resolution_class.

Semantic ID: subject:<subject_id>.

### 6.2 Alias record
- alias_record_id;
- alias;
- canonical_subject_id;
- source_locators[];
- resolution_class.

Semantic ID: alias:<alias>.

Aliases are direct mappings. No runtime alias lookup or normalization is performed by the report reader.

## 7. Capability record contract

A single capability record shape supports four declaration kinds:
- DIRECT;
- SHARED;
- INHERITED_EXPANSION;
- GLOBAL_SHARED.

Fields:
- record_id;
- namespace (SUBJECT or SHARED);
- owner_subject_id (present for SUBJECT; omitted for SHARED);
- capability_id;
- description;
- required_fields[];
- version;
- declaration_kind;
- handler_ref;
- source_locators[];
- proof_id;
- resolution_class;
- capability_spec_schema_version.

Identity grammar:
- subject-scoped: subject:<subject_id>:<capability_id>;
- shared: shared:shared:<capability_id>.

The exact D-03 grammar remains subject to owner approval in Document 238. This field contract does not mark D-03 approved.

### 7.1 Handler reference
- handler_kind (TOP_LEVEL_FUNCTION, INSTANCE_METHOD, LOCAL_FUNCTION);
- symbol_name;
- defining_file_id;
- defining_scope_id;
- source_locator_id;
- import_binding_id (only when one exact import binding is supported).

No callable object or Python repr is serialized.

### 7.2 Inherited template record
- template_id;
- capability_id;
- source_locators[];
- base_class_name;
- loader_method_name;
- version;
- resolution_class.

### 7.3 Inherited expansion record
- record_id subject-qualified;
- template_id;
- owner_subject_id;
- inheritance_proof_id;
- subject_constructor_proof_id;
- source_locators[] for both template and subclass.

The two templates are not counted as extra raw registration rows. The 50 subject-qualified expansions are counted.

## 8. Router, validator and API records

### 8.1 Router entry
- router_record_id;
- subject_id;
- capability_id;
- required_fields[];
- optional_fields[];
- source_locators[];
- target_capability_record_id;
- resolution_class.

Identity: router:<subject_id>:<capability_id>.

### 8.2 Validator policy
- validator_record_id;
- validator_namespace (SUBJECT or SHARED);
- subject_id (only for SUBJECT);
- capability_id or branch_id;
- policy_kind (SUBJECT_ALLOWLIST or SHARED_BRANCH);
- source_locators[];
- target_record_id if resolved;
- resolution_class.

Identity: validator:<namespace>:<owner>:<target>.

### 8.3 API contract
One API contract object contains:
- request_schema_subject_values[];
- canonical_persisted_subject_ids[];
- accepted_to_persisted_map[];
- fallback_subject_id;
- source_locators[];
- resolution_class.

Each mapping item:
- accepted_value;
- persisted_value;
- mapping_kind (IDENTITY, SPECIAL, FALLBACK).

No accepted value may be omitted from the mapping.

## 9. Test reference records

### 9.1 Direct/shared test reference
- test_record_id;
- test_id (fully qualified unittest ID);
- test_kind (DIRECT_MATRIX, SHARED_HANDLER, METAMORPHIC, OPTIONAL_ADAPTER);
- subject_id;
- capability_id;
- expectation (EXPECTED_SUCCESS, EXPECTED_FAILURE, OPTIONAL_SUCCESS, OPTIONAL_UNAVAILABLE);
- helper_proof_id;
- source_locators[];
- target_record_id;
- resolution_class.

### 9.2 Regression template
- template_record_id;
- template_id;
- subject_id;
- capability_id;
- literal_loop_bound;
- template_call_count;
- represented_case_count;
- source_locators[];
- target_record_id;
- resolution_class.

A template represents N cases; it does not create N synthetic test source records.

### 9.3 Metamorphic reference
- test_record_id;
- test_id;
- target_record_id;
- property_id if literal;
- source_locators[];
- oracle_class = SAME_ENGINE_OR_METAMORPHIC_ONLY unless independent evidence is proven elsewhere.

Test references prove invocation/coverage, not independent correctness.

## 10. Candidate ledger contract

Each candidate:
- candidate_id;
- extractor_id;
- detector_rule_ids[];
- file_id;
- scope_id;
- node_locator_id;
- ast_node_type;
- syntactic_role;
- parent_scope_ids[];
- control_flow_ancestry[];
- terminal_classification (RESOLVED_R0, RESOLVED_R1, RESOLVED_R2, PARTIAL_R3, DYNAMIC_R4, UNSUPPORTED_R5, EXCLUDED_WITH_REASON, NOT_A_CANDIDATE);
- matched_pattern_id;
- output_record_ids[];
- finding_ids[];
- exclusion_reason (only if excluded);
- resolution_method_version.

No candidate is silently omitted. Every candidate has exactly one terminal classification.

## 11. Binding proof receipt contract

Each proof:
- proof_id;
- extractor_id;
- pattern_id;
- pattern_version;
- resolution_class;
- ordered_binding_edges[];
- source_locator_ids[];
- scope_ids[];
- interprocedural_depth;
- mutation_scan_status;
- shadowing_scan_status;
- control_flow_ancestry[];
- proof_outcome;
- failure_reason_code (only on non-pass).

A proof receipt explains why a record is associated with a subject, handler, router entry or test reference. It is static source evidence, not a runtime correctness proof.

## 12. Proof graph contract

Graph object:
- graph_version;
- nodes[];
- edges[];
- node_count;
- edge_count;
- topological_order_digest;
- graph_digest.

Node:
- node_id;
- node_type;
- source_locator_ids[];
- semantic_record_id (optional);
- content_digest;
- status.

Edge:
- edge_id;
- edge_type;
- from_node_id;
- to_node_id;
- rule_id;
- rule_version;
- source_locator_ids[];
- resolution_status.

All endpoints must exist. IDs are unique. The proof dependency graph is acyclic. Relationship cycles are represented and reported separately from proof dependency cycles.

## 13. Invariant and finding contract

### 13.1 Invariant
- invariant_id;
- invariant_version;
- phase;
- severity;
- required (boolean);
- status (PASS, PARTIAL, FAIL, NOT_EVALUATED);
- input_record_ids[];
- source_locator_ids[];
- actual_count (if applicable);
- expected_baseline_count (only for baseline comparison);
- finding_ids[].

### 13.2 Finding
- finding_id;
- code;
- severity;
- status_effect;
- extractor_id (optional);
- invariant_id (optional);
- source_locator_ids[];
- affected_record_ids[];
- related_node_ids[];
- message_template_id;
- parameters object;
- truncated flag (if aggregation capped).

Do not embed arbitrary source lines, stack traces, raw Python reprs or secrets.

## 14. Summary contract

Derived counters:
- source_file_count;
- parsed_file_count;
- candidate_count;
- terminal classification counts R0–R5/excluded/not-a-candidate;
- subject_count;
- alias_count;
- direct_declaration_count;
- shared_registration_count;
- inherited_template_count;
- inherited_expansion_count;
- global_shared_tool_count;
- subject_specific_declaration_count;
- raw_registration_row_count;
- router_entry_count;
- router_subject_count;
- validator_subject_id_count;
- validator_shared_branch_count;
- API_request_subject_count;
- persisted_subject_count;
- direct_test_reference_count;
- regression_template_count;
- regression_represented_case_count;
- shared_test_count;
- metamorphic_test_count;
- invariant status counts;
- finding severity counts;
- unresolved_required_count;
- unclassified_candidate_count;
- not_evaluated_required_count.

All summary counts are recomputed from arrays. The semantic validator rejects mismatched declared counters.

## 15. Identity and stable ID derivation

Use domain-separated JCS hashing for source/proof-derived IDs.

Generic:
- ID = prefix + SHA256(domain_prefix || JCS(identity_payload)).

Examples:
- source locator: source blob/path/span/node type;
- candidate: source locator + extractor ID + semantic role;
- proof: pattern ID/version + ordered source locators + binding edges;
- relationship: edge type + from ID + to ID;
- finding: finding code + source locators + related IDs + invariant ID.

Semantic record IDs use stable domain keys and should survive formatting-only changes:
- subject ID from canonical subject key;
- capability ID from namespace/owner/capability;
- router ID from subject/capability;
- validator ID from namespace/target;
- test ID from fully qualified test identity.

Source locator IDs and proof IDs change when source bytes/spans change. Semantic record IDs may remain stable if the meaning and identity remain unchanged.

IDs must not depend on:
- array position;
- dict insertion order;
- process hash seed;
- timestamp;
- local machine path;
- branch name;
- random UUID;
- Python object repr.

## 16. Null/omission policy

- Omit absent optional fields.
- Use null only where null is a meaningful domain value explicitly defined by schema.
- Do not emit null for unknown values.
- Unknown/unresolved values are represented by resolution_class and finding references; the value field is omitted.
- Empty arrays are emitted as [].
- Empty object is emitted only where schema defines a valid object with no members.
- No default values are injected during report serialization.

This keeps absent, empty, unknown and not-applicable states distinct.

## 17. Report digest boundary

The canonical report object does not contain:
- its own report digest;
- archive digest;
- artifact ID/URL;
- execution timestamp;
- runner hostname;
- volatile job duration.

These are bound in the separate execution receipt/post-upload metadata as defined in Documents 287 and 290.

The report digest is computed over the schema-validated semantic projection using JCS and a fixed domain prefix. The execution receipt binds that digest to run/toolchain identity.

## 18. Acceptance criteria

- [ ] Every top-level field is versioned and required/optional status explicit.
- [ ] Source files and source locators are byte-bound.
- [ ] Capability IDs follow the proposed D-03 grammar pending owner approval.
- [ ] Inherited templates and expansions are distinct.
- [ ] Router/validator/API/test records carry explicit target IDs.
- [ ] Candidate ledger has one terminal classification per candidate.
- [ ] Binding proofs are source-bound and versioned.
- [ ] Proof graph endpoints/IDs are validated.
- [ ] Summary counts are derived from arrays.
- [ ] Stable semantic IDs are separated from source locator/proof IDs.
- [ ] Null/omission semantics are explicit.
- [ ] Report digest is external to report payload.
- [ ] No timestamps/secrets/local paths/raw source content in canonical report.

## 19. Next batch

**Batch 294 — PR0 Stable ID Hashing, Canonical Report Projection and Schema Evolution Compatibility.**

- Define exact ID domain prefixes and JCS identity payloads for every node/record type.
- Specify semantic ID stability across whitespace-only/source-location changes.
- Define canonical array ordering and report projection selection.
- Define schema migration compatibility and old-report verification policy.
- Documentation-only; no schemas, parser, IDs or tests implemented.

# PR0 Stable ID Hashing, Canonical Report Projection and Schema Evolution Compatibility — Batch 294

**Document ID:** MINDLOOM-ARCH-299  
**Research batch:** 294  
**Status:** IN_RESEARCH / DRAFT — identity and serialization protocol; no implementation created  
**Schema version proposal:** 1.0.0  
**Parent:** Documents 293–298

---

## 1. Executive result

The report needs separate identity layers:

1. **Semantic record ID:** stable domain identity, such as a subject/capability pair.
2. **Source locator ID:** exact source blob/path/byte-span identity.
3. **Candidate ID:** source locator plus detector/extractor identity.
4. **Binding/proof ID:** exact static resolution path and pattern version.
5. **Relationship ID:** typed edge between stable graph endpoints.
6. **Finding ID:** stable issue identity from code/invariant/source/affected records.
7. **Report ID:** source commit + schema version + parser configuration identity.
8. **Report digest:** JCS canonical projection + domain-separated SHA-256.
9. **Execution receipt digest:** separate run/toolchain provenance.

These identities must not be conflated. Formatting-only edits may preserve semantic record IDs while changing source locators, proof IDs and the report digest.

## 2. Domain-separated hash construction

For hash-derived identities:

- payload is a strict JSON-compatible value;
- identity payload is normalized according to the identity type's field ordering rules;
- canonical bytes are produced by the pinned JCS implementation;
- digest is SHA-256 over a fixed domain prefix plus canonical bytes;
- output is lowercase hexadecimal.

Generic definition:

[
ID = prefix ; || ; hex(SHA256(domain ; || ; 0x00 ; || ; JCS(payload)))
]

Each domain prefix is immutable and versioned. Do not reuse a prefix across identity types.

## 3. Exact identity payloads

### 3.1 Source locator

Domain: MINDLOOM-SOURCE-LOCATOR-v1

Payload:
- path;
- raw_sha256;
- start_byte;
- end_byte;
- ast_node_type.

Prefix: src_

The locator changes when source bytes or byte offsets change, even if semantic meaning remains the same.

### 3.2 Scope

Domain: MINDLOOM-SCOPE-v1

Payload:
- file_id;
- parent_scope_id;
- scope_kind;
- qualified_name;
- scope_source_locator_id.

Prefix: scope_

### 3.3 Binding

Domain: MINDLOOM-BINDING-v1

Payload:
- scope_id;
- name;
- binding_kind;
- definition_locator_id.

Prefix: bind_

Shadowed/reassigned states are attributes/findings; they do not create a second identity for the same lexical definition.

### 3.4 Candidate

Domain: MINDLOOM-CANDIDATE-v1

Payload:
- source_locator_id;
- extractor_id;
- detector_rule_ids (sorted because this is a set);
- syntactic_role.

Prefix: cand_

A candidate ID is tied to exact source location and detector contract. Formatting changes can create a new candidate ID.

### 3.5 Proof

Domain: MINDLOOM-PROOF-v1

Payload:
- extractor_id;
- pattern_id;
- pattern_version;
- ordered_binding_edges;
- source_locator_ids in proof order;
- interprocedural_depth.

Prefix: proof_

The order of binding edges is meaningful and must be preserved. The proof outcome is an attribute, not part of the identity payload, so a changed resolver can compare the same proof target across outcomes when the proof path remains identical.

### 3.6 Relationship/graph edge

Domain: MINDLOOM-RELATIONSHIP-v1

Payload:
- edge_type;
- from_node_id;
- to_node_id;
- rule_id;
- rule_version.

Prefix: edge_

### 3.7 Finding

Domain: MINDLOOM-FINDING-v1

Payload:
- finding_code;
- invariant_id;
- rule_version;
- sorted affected_record_ids;
- sorted source_locator_ids.

Prefix: find_

Human-readable message text, timestamps and arbitrary parameters are not part of finding identity.

### 3.8 Report identity

Report ID is a readable composite, not a random UUID:

ccm:<source_commit_sha>:<schema_version>:<parser_config_digest_prefix>

The full parser configuration digest remains in the report. If parser config or schema version changes, report ID changes even when source commit is identical.

## 4. Semantic record IDs

Semantic records use domain keys where human readability and stability matter.

| Record | Proposed semantic ID |
|---|---|
| Subject | subject:<subject_id> |
| Alias | alias:<alias> |
| Subject capability | subject:<subject_id>:<capability_id> |
| Shared/global capability | shared:shared:<capability_id> |
| Router entry | router:<subject_id>:<capability_id> |
| Subject validator | validator:subject:<subject_id>:<capability_id> |
| Shared validator branch | validator:shared:<branch_id> |
| API accepted value | api:request-subject:<accepted_value> |
| API persistence target | api:persisted-subject:<persisted_value> |
| Test reference | test:<fully_qualified_test_id> |
| Regression template | test-template:<template_qualified_id> |
| Invariant | fixed invariant code, e.g. SEM010 |
| Source file | file:<normalized_repository_path> |

The D-03 capability grammar remains a proposal until the owner explicitly approves it in Document 238. The schema must not silently claim that this decision has been accepted.

## 5. Graph node identity

Use the semantic record ID for nodes representing domain records. Use hash-derived IDs for:
- blobs;
- source locators;
- scopes;
- bindings;
- candidates;
- proofs;
- findings;
- synthetic graph nodes.

A node ID must be unique across the complete graph. The node type remains explicit and cannot be inferred only from the prefix.

## 6. Canonical report projection

JCS sorts object keys, but it does not sort arrays. PR0 must explicitly order every semantically unordered array before canonicalization.

### 6.1 Arrays treated as sets and sorted
- source_files by normalized path;
- subjects by subject_id;
- aliases by alias;
- capability_templates by template_id;
- capabilities by namespace, owner_subject_id and capability_id;
- router_entries by subject_id and capability_id;
- validator_policies by namespace, owner and target;
- API accepted values/mappings by accepted_value;
- test_references by fully qualified test_id and test_kind;
- candidates by file path, start_byte, extractor_id and detector_rule_ids;
- binding_proofs by proof_id;
- graph nodes by node_id;
- graph edges by edge_id;
- invariants by invariant_id;
- findings by severity rank, code, path, start_byte and finding_id;
- summary maps by fixed key order before JCS.

### 6.2 Arrays with meaningful order
Preserve order for:
- binding_edges within a proof;
- control_flow_ancestry from outer to inner;
- constructor argument positions;
- tuple fields;
- loop-unpacked variable order;
- ordered source path through an interprocedural proof;
- arrays explicitly defined as ordered by schema.

### 6.3 String arrays representing sets
- required_fields;
- optional_fields;
- detector_rule_ids;
- affected_record_ids;
- source_locator_ids when not a proof path;
- alias sets.

Sort these using a deterministic comparator. Field names and IDs should be restricted to ASCII where possible; for unrestricted Unicode strings, use UTF-16 code-unit ordering consistent with JCS.

## 7. Stable report projection contents

Include:
- source commit/tree and source manifest digest;
- parser/extractor/scope/proof/semantic validator versions;
- schema version and schema manifest digest;
- all source file hashes and parse states;
- candidate ledger;
- extracted records;
- proof receipts and graph;
- invariant outcomes;
- findings;
- summary counts;
- derived report status.

Exclude:
- report's own digest;
- archive digest;
- artifact ID/URL;
- workflow run ID/attempt;
- wall-clock timestamps;
- runner hostname;
- local absolute paths;
- console log content;
- raw source excerpts;
- environment variables/secrets.

The execution receipt binds the stable report digest to the run/toolchain. This separation prevents circular digest construction and keeps report content independent of a particular CI attempt.

## 8. Domain prefixes

The following domain strings are proposed and must be frozen before implementation:

- MINDLOOM-SOURCE-LOCATOR-v1
- MINDLOOM-SCOPE-v1
- MINDLOOM-BINDING-v1
- MINDLOOM-CANDIDATE-v1
- MINDLOOM-PROOF-v1
- MINDLOOM-RELATIONSHIP-v1
- MINDLOOM-FINDING-v1
- MINDLOOM-CCM-REPORT-v1
- MINDLOOM-UNIT-TEST-RESULTS-v1
- MINDLOOM-EXECUTION-RECEIPT-v1
- MINDLOOM-SBOM-v1

Every prefix is followed by a NUL byte before canonical payload bytes. No domain prefix may be repurposed for a new artifact type.

## 9. Schema evolution and compatibility

### 9.1 Version rules
- Major: breaking type, required-field, identity, semantic meaning or validation changes.
- Minor: additive optional fields or new explicitly supported record kinds.
- Patch: descriptions/metadata only, with no validation or semantic behavior change.

### 9.2 Strict reader behavior
Because the schema rejects unknown properties by default:
- an older reader must reject an unknown schema version rather than guessing;
- a reader validates a report using the exact schema version declared by the report;
- all schema versions remain available for historical verification;
- no schema is overwritten in place;
- unknown minor versions are not automatically accepted by an older validator.

If forward-compatible extensions are needed, place them inside an explicitly versioned extensions object with namespaced keys. Core fields remain closed.

### 9.3 Historical verification
To verify an old report:
1. load its exact schema version and schema digest;
2. load its JCS algorithm/package identity;
3. strict-parse the stored report;
4. validate under that schema;
5. recompute the JCS report digest;
6. verify the original execution receipt separately.

Do not validate an old report using the newest schema by default.

### 9.4 Explicit migration
A schema migration creates a new artifact:
- old report ID/digest;
- old schema ID/version/digest;
- transformation tool/version;
- new report ID/schema/digest;
- migration timestamp in external receipt;
- source commit unchanged or explicitly changed.

Never overwrite the old report or claim that the migrated artifact was the original CI output.

## 10. Identity stability matrix

| Change | Semantic record ID | Source locator ID | Proof ID | Report digest |
|---|---|---|---|---|
| whitespace-only formatting | stable | changes | changes | changes |
| line-ending normalization | stable | changes | changes | changes |
| comments added | stable if extracted meaning unchanged | changes for shifted spans/blob | changes | changes |
| description text changed | stable key, record content changes | changes | changes | changes |
| handler function renamed | stable capability key, handler_ref changes | changes | changes | changes |
| capability ID changed | changes | changes | changes | changes |
| subject owner changed | changes | changes | changes | changes |
| extractor grammar changed | usually stable semantic key | same if source same | changes | changes |
| schema version changed | stable semantic IDs | stable | stable if proof contract unchanged | changes |
| JCS implementation version changed | stable semantic IDs | stable | stable | report identity/digest changes because parser identity changes |

The report digest changes on every source commit change because the source commit and source manifest are part of the stable projection, even if a particular record's semantic ID remains stable.

## 11. Identity collision and determinism tests

- same payload in fresh processes produces identical ID;
- different PYTHONHASHSEED values produce identical ID;
- dict insertion order changes do not change ID;
- set-like array insertion order changes do not change ID after normalization;
- meaningful proof path order changes do change proof ID;
- source byte/span changes alter locator/candidate/proof IDs;
- semantic key changes alter semantic record ID;
- no ID uses timestamp, random UUID or array index;
- duplicate graph IDs are rejected;
- identity payload contains only allowed JSON types;
- JCS library version and domain prefix are included in the identity contract.

## 12. Acceptance criteria

- [ ] Every hash-derived ID has a fixed domain prefix and payload schema.
- [ ] Semantic IDs are separated from source/proof IDs.
- [ ] Set-like arrays are sorted before JCS; ordered arrays preserve semantics.
- [ ] Report ID binds commit/schema/parser config.
- [ ] Report digest excludes its own digest and volatile run metadata.
- [ ] Execution receipt binds report digest to run identity.
- [ ] Old schema versions remain available for verification.
- [ ] Unknown schema versions fail closed.
- [ ] Schema migration creates a new artifact and receipt.
- [ ] Identity stability matrix is tested.
- [ ] No random/timestamp/array-index identity fields exist.

## 13. Next batch

**Batch 295 — PR0 Canonical Serialization Pipeline, Deterministic Ordering and Digest Golden-File Protocol.**

- Define exact pre-canonical projection construction and array sort comparators.
- Specify golden report fixtures and expected canonical bytes/digests.
- Test fresh-process determinism, hash-seed independence and cross-language digest equality.
- Define how report/receipt/SBOM/test-result domains remain separate.
- Documentation-only; no serializer, schema, ID generator or tests implemented.

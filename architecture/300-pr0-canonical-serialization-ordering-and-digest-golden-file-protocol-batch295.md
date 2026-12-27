# PR0 Canonical Serialization Pipeline, Deterministic Ordering and Digest Golden-File Protocol — Batch 295

**Document ID:** MINDLOOM-ARCH-300  
**Research batch:** 295  
**Status:** IN_RESEARCH / DRAFT — serialization/golden-file protocol; no serializer or tests created  
**Canonicalization:** JCS RFC 8785, candidate jcs 0.3.0  
**Parent:** Documents 287–299

---

## 1. Executive result

The canonical serialization path must be a pure, deterministic transformation:

1. validate the report's in-memory data types;
2. derive a new report projection without mutating source records;
3. sort every semantically unordered array using an explicit comparator;
4. preserve every semantically ordered array;
5. validate the projection against the exact schema;
6. run semantic invariants;
7. canonicalize once with JCS;
8. compute domain-separated SHA-256 digests;
9. independently recompute/read-back verify the stored bytes.

No default JSON serializer may be used as a fallback. If the projection or JCS operation fails, the report is FAILED.

## 2. Pipeline contract

### Stage 1 — Build
- Construct typed internal records from parser outputs.
- No report digest fields are present.
- No timestamps or run IDs are added to the stable report.
- No mutation of source AST, binding tables or proof graph.

### Stage 2 — Normalize
- Validate allowed JSON value types.
- Convert internal sets to explicit arrays.
- Normalize repository paths to forward slashes.
- Reject non-string object keys.
- Reject non-finite numbers and unsafe report integers.
- Preserve original Unicode exactly; no NFC/NFD conversion.

### Stage 3 — Order
- Sort all unordered record arrays using the comparator registry in Section 3.
- Preserve semantically ordered arrays.
- Reject duplicate identities rather than deduplicating.
- Do not use source array order or Python dictionary insertion order as an implicit rule.

### Stage 4 — Validate
- Validate against exact Draft 2020-12 report schema.
- Run semantic invariants.
- Confirm counts match arrays.
- Confirm all source/proof references resolve.

### Stage 5 — Canonicalize
- Call the pinned JCS library once.
- Require bytes output.
- Require UTF-8 validity.
- No pretty-printing, whitespace injection or custom post-processing.

### Stage 6 — Digest
- Compute source manifest digest separately.
- Compute canonical report digest with report domain prefix.
- Compute execution receipt digest separately.
- Compute test result and SBOM digests under their own domains.

### Stage 7 — Read-back verification
- Persist exact canonical bytes.
- Strict-parse them again.
- Revalidate schema/semantics.
- Recanonicalize and compare exact bytes.
- Recompute digest and compare.
- Only then allow artifact archive creation.

## 3. Canonical array comparator registry

All comparators are explicit and versioned.

### 3.1 String comparator
For unrestricted Unicode strings:
- encode as UTF-16 big-endian code units;
- compare lexicographically as unsigned bytes;
- reject invalid/lone surrogate strings before sorting.

This comparator aligns array ordering with JCS property-name ordering.

### 3.2 Numeric comparator
- byte offsets and counts sort as integers;
- no numeric value is converted to string for ordering;
- all numeric values are already safe-range validated.

### 3.3 Composite comparator
Compare tuple components in order:
1. primary string key using UTF-16 comparator;
2. secondary string key;
3. numeric offset/count;
4. stable ID.

No locale-sensitive sorting.

### 3.4 Required array order

| Array | Comparator / ordering |
|---|---|
| source_files | normalized path |
| subjects | subject_id |
| aliases | alias |
| capability_templates | template_id |
| capabilities | namespace, owner_subject_id, capability_id |
| router_entries | subject_id, capability_id |
| validator_policies | namespace, owner_subject_id, target_id |
| API accepted values | accepted_value |
| API mappings | accepted_value, persisted_value |
| test_references | test_id, test_kind, target_record_id |
| candidates | path, start_byte, end_byte, extractor_id, candidate_id |
| binding_proofs | proof_id |
| proof_graph.nodes | node_id |
| proof_graph.edges | edge_id |
| invariants | invariant_id |
| findings | severity_rank, invariant_id, path, start_byte, code, finding_id |
| required_fields/optional_fields | UTF-16 string order |
| detector_rule_ids | UTF-16 string order |
| affected_record_ids | UTF-16 string order |
| source_locator_ids | UTF-16 string order unless a proof path defines order |
| binding_edges | preserve proof sequence |
| control_flow_ancestry | preserve outer-to-inner sequence |
| constructor argument sequence | preserve source order |
| tuple field sequence | preserve source order |

If a new array is added to the schema, it must be classified as ordered or unordered before implementation.

## 4. Canonical projection purity

The projection builder must:
- return a new immutable/isolated data structure;
- avoid in-place sorting of original parser records;
- avoid repr() or str() conversion of unknown values;
- avoid implicit defaults;
- avoid environment-dependent paths;
- avoid wall-clock time;
- avoid random IDs;
- avoid process-local object IDs;
- avoid dictionary/set iteration order;
- avoid platform-native path separators.

The projection should be independently testable from parser execution.

## 5. Golden-file layout

Proposed fixture layout (not created):

- tests/fixtures/ccm/canonicalization/v1/primitive/
- tests/fixtures/ccm/canonicalization/v1/unicode/
- tests/fixtures/ccm/canonicalization/v1/numbers/
- tests/fixtures/ccm/canonicalization/v1/ordering/
- tests/fixtures/ccm/canonicalization/v1/report/
- tests/fixtures/ccm/canonicalization/v1/invalid/

Each positive fixture contains:
- fixture_id;
- input.json (human-readable source form);
- expected.canonical (exact UTF-8 bytes);
- expected.canonical.sha256;
- expected.report-domain.sha256 where relevant;
- expected metadata JSON with source RFC/requirement and test intent.

Each negative fixture contains:
- fixture_id;
- input bytes;
- expected rejection layer;
- expected error code;
- expected report status;
- no expected canonical output.

Golden canonical bytes must be produced/reviewed independently from the implementation under test. Do not generate expected output from the Python JCS function and then test that same function against its own output.

## 6. Golden report fixtures

At least these full report fixtures are required:
1. minimal COMPLETE report with one subject, one capability, one source locator;
2. full baseline-shaped report with all 25 subjects and 111 raw registration rows;
3. PARTIAL report with a single unresolved candidate;
4. PARTIAL report with known router/validator parity findings;
5. report with inherited capability template and expansion records;
6. report with direct/shared/global capability namespaces;
7. report with test templates and represented-case counts;
8. report with proof graph and multiple source locators;
9. report with Unicode identifiers/descriptions;
10. invalid report with duplicate IDs/count mismatch/dangling references.

Full report fixtures should be compact and hand-reviewed. The full baseline fixture must not invent handler semantics or oracle correctness.

## 7. Determinism test protocol

For the same source commit and parser configuration:
- run projection builder in fresh processes;
- vary PYTHONHASHSEED (0, 1, 42, random);
- vary source dictionary insertion order;
- permute set-like arrays before projection;
- preserve and test ordered arrays;
- run Python JCS and ECMAScript reference canonicalizer;
- compare canonical bytes exactly;
- compare all digest values;
- verify output after write/read-back.

Required:
- at least 5 fresh process runs;
- at least 4 hash seeds;
- same report projection bytes;
- same report digest;
- same semantic record IDs;
- same proof graph node/edge IDs;
- no timing fields in stable projection.

A change in source commit, parser config, schema version or extractor grammar may legitimately change report digest.

## 8. Mutation tests for array ordering

- reverse subjects input order → same canonical output after projection;
- randomize capabilities input order → same output;
- permute required_fields → same output;
- reverse binding_edges → different proof identity/output;
- reverse control_flow_ancestry → different proof identity/output;
- change tuple field order → proof failure, not silent normalization;
- reverse source_files → same output after path sort;
- duplicate one record → rejection, not deduplication;
- change one source span → locator/proof/report digest changes;
- change description text → semantic record ID stable, record content/report digest changes.

## 9. Digest domains and exact bytes

Stable report digest:

[
D_{report}=SHA256(
	exttt{"MINDLOOM-CCM-REPORT-v1\0"} || canonical_report_bytes
)
]

Other domains:
- source manifest: MINDLOOM-SOURCE-MANIFEST-v1;
- unit test results: MINDLOOM-UNIT-TEST-RESULTS-v1;
- execution receipt: MINDLOOM-EXECUTION-RECEIPT-v1;
- SBOM: MINDLOOM-SBOM-v1.

Each domain prefix includes exactly one NUL byte before canonical bytes. The digest itself is lowercase 64-character hexadecimal.

Do not:
- hash pretty JSON;
- hash a Python repr;
- hash a UTF-16 string;
- hash bytes after newline conversion;
- include the digest field in the same payload being hashed;
- reuse the report prefix for receipts or artifacts.

## 10. Receipt and artifact linkage

- report.json contains stable report projection only;
- execution_receipt.json contains report digest and run/toolchain identity;
- artifact_manifest.json contains exact member paths and member SHA-256 values;
- post-upload metadata contains artifact ID, archive SHA-256, run ID and attempt;
- no self-referential archive digest is included inside the archive itself.

The archive is valid only when every member digest verifies and all identities match.

## 11. Failure handling

- projection build error → FAILED;
- unknown array ordering rule → FAILED;
- duplicate record identity → FAILED;
- JCS exception → FAILED;
- Python/JS byte mismatch → FAILED;
- fresh-process digest mismatch → FAILED;
- read-back mismatch → FAILED;
- schema/semantic mismatch → FAILED;
- artifact/member digest mismatch → FAILED.

Do not publish a PARTIAL/FAILED report as COMPLETE.

## 12. Acceptance criteria

- [ ] Every array has an explicit ordering classification.
- [ ] Every unordered array has a stable comparator.
- [ ] Every ordered array preserves its order.
- [ ] Projection builder is pure and does not mutate source records.
- [ ] Golden canonical bytes come from independent review/reference.
- [ ] Full baseline-shaped report fixture is source-grounded.
- [ ] Python/ECMAScript outputs match byte-for-byte.
- [ ] Hash-seed and fresh-process determinism pass.
- [ ] Read-back canonicalization reproduces exact bytes.
- [ ] Digest domains are unique and versioned.
- [ ] No timestamp/runner/artifact ID contaminates report projection.
- [ ] No fallback serializer exists.

## 13. Next batch

**Batch 296 — PR0 Report/Receipt/Artifact Integrity Chain and Post-Upload Verification Protocol.**

- Define the exact integrity chain from source manifest through report, receipt, archive and GitHub artifact metadata.
- Specify what is inside vs outside the archive and how circular digests are avoided.
- Define post-upload read-back/download verification and artifact identity binding.
- Specify tamper detection and retention/retrieval behavior.
- Documentation-only; no serializer, artifact, workflow or source changes.

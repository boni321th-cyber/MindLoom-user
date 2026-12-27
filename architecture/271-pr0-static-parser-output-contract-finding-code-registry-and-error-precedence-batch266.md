# PR0 Static Parser Output Contract, Finding Code Registry and Error Precedence — Batch 266

**Document ID:** MINDLOOM-ARCH-271  
**Research batch:** 266  
**Status:** IN_RESEARCH / DRAFT — report contract specification only; no implementation authorized  
**Parent:** Documents 252–270  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Architecture freeze:** NOT APPROVED

---

## 1. Executive decisions proposed

PR0 should emit one versioned, deterministic, declaration-only evidence report. Its purpose is to state exactly what the static parser observed in pinned source bytes, what it could not resolve, which invariants passed or failed, and what source evidence supports each record.

The report must never imply that:
- a declaration is executable;
- a capability has valid input/output semantics;
- a handler is correct;
- a dependency is available or production-ready;
- an independent oracle passed;
- a resource budget is enforced;
- the learner-facing route uses the declaration;
- CI green means every optional benchmark ran.

The proposed contract separates:
1. source snapshot identity;
2. parser/tool identity;
3. extracted source records;
4. unresolved syntax;
5. cross-file relationships;
6. invariant results;
7. findings and their severity;
8. deterministic integrity digests;
9. execution/evidence limitations.

No report field may silently default an unknown fact to a successful or empty state.

## 2. Report envelope

Proposed top-level object:

| Field | Type | Required | Meaning |
|---|---|---:|---|
| schema_id | string | yes | Stable report schema identifier |
| schema_version | string | yes | Semver-like report schema version |
| report_kind | enum | yes | `static_capability_inventory` only in PR0 |
| report_status | enum | yes | COMPLETE, PARTIAL, FAILED |
| generated_at | string/null | yes | UTC timestamp for display; excluded from deterministic content digest |
| source_snapshot | object | yes | Commit and exact source file manifest |
| parser | object | yes | Parser version, Python version, grammar version and config digest |
| counts | object | yes | Observed counts and expected invariant counts |
| records | object | yes | Extracted declarations grouped by record type |
| relationships | array | yes | Cross-file edges with source spans |
| unresolved | array | yes | Dynamic/unsupported constructs requiring review |
| invariants | array | yes | Named comparisons with observed and expected values |
| findings | array | yes | Stable machine-readable findings |
| limitations | array | yes | Evidence types that this report cannot establish |
| integrity | object | yes | JCS digest algorithm, canonical payload digest and source-manifest digest |
| execution_receipt | object | yes | Process/environment limits and actual execution mode |

### 2.1 Report status

- COMPLETE: all required source files were read and hash-verified, all required parsers completed, and no unresolved construct affects a required inventory or invariant.
- PARTIAL: some files/constructs were unreadable, dynamic or unsupported; available records are still useful but cannot support a full inventory assertion.
- FAILED: source integrity, parser safety, schema or deterministic integrity gate failed. Records may be retained for diagnostics but must not be treated as a valid inventory.
- A COMPLETE report may still contain non-blocking informational findings; it may not contain unresolved required records or failed required invariants.

### 2.2 Time and determinism

`generated_at`, runner ID, job URL and elapsed duration are volatile metadata. They must not be included in the canonical content digest. The digest covers a defined `integrity.canonical_payload` projection that includes the exact source commit, source file hashes, parser identity, grammar/config digest, records, relationships, unresolved items, invariant results and stable findings.

A separate receipt digest may cover volatile execution metadata when artifact provenance is added later. It must not be confused with the deterministic inventory digest.

## 3. Source snapshot contract

Required fields:
- `repository`: canonical owner/repository;
- `ref_name`: branch or tag name used for checkout;
- `commit_sha`: full 40-character immutable commit;
- `tree_sha`: exact Git tree SHA where available;
- `source_manifest_digest`: digest of the sorted path/hash/byte-length manifest;
- `files[]`: repository-relative path, Git blob SHA if available, SHA-256 of fetched bytes, byte length, UTF-8 status and parse status.

Rules:
- Every path must be normalized with forward slashes and remain inside the repository root.
- The report must bind both the Git blob SHA and raw-content SHA-256; do not assume one substitutes for the other.
- File order is ordinal by normalized path.
- Missing required file is a source-integrity failure, not an empty file.
- Optional files must be explicitly listed as optional in the parser configuration; omission is never implicit.
- No current branch name is accepted as immutable evidence without the resolved commit SHA.

## 4. Parser identity and configuration contract

Required parser fields:
- `name`;
- `parser_version`;
- `grammar_version`;
- `python_implementation`;
- `python_version`;
- `ast_feature_version` or explicit null;
- `extractor_config_sha256`;
- `max_file_bytes`;
- `max_total_source_bytes`;
- `max_ast_nodes`;
- `max_ast_depth`;
- `max_records`;
- `wall_timeout_seconds`;
- `memory_limit_bytes` or `ENFORCEMENT_UNAVAILABLE`;
- `isolation_mode` (`separate_process`, `runner_container`, `unisolated`);
- `application_imports_performed` (must be zero);
- `network_access_expected` (must be false).

A missing or unenforced limit must be reported as unknown/unenforced. A configured timeout value is not evidence that an operating-system memory limit was enforced.

## 5. Record contract

Every extracted record uses a common envelope:

| Field | Type | Required | Rule |
|---|---|---:|---|
| record_id | string | yes | Stable ID derived from record kind + source identity + semantic identity |
| record_kind | enum | yes | SUBJECT_FACTORY, SUBJECT_ALIAS, GLOBAL_SUBJECT, DIRECT_CAPABILITY, SHARED_REGISTRATION, INHERITED_TEMPLATE, INHERITED_EXPANSION, GLOBAL_SHARED_TOOL, ROUTER_ENTRY, ALLOWED_SUBJECT, VALIDATOR_ID, VALIDATOR_BRANCH, TEST_REFERENCE, REGRESSION_TEMPLATE |
| semantic_key | string | yes | Raw identity exactly as represented in source |
| normalized_key | string/null | yes | Normalized comparison key; raw value is retained |
| source | object | yes | Path, file SHA-256, line/column start/end, AST node type |
| raw_syntax | object | yes | Node type and bounded source segment or structural summary |
| extracted_values | object | yes | Explicit literal values only |
| resolution_status | enum | yes | RESOLVED_LITERAL, PARTIALLY_RESOLVED, UNRESOLVED_DYNAMIC, UNSUPPORTED_SYNTAX |
| evidence_class | enum | yes | STATIC_SOURCE_ONLY |
| notes | array | yes | Stable explanatory notes |

Never store executable AST objects, Python reprs of arbitrary objects, or imported module objects in the report. Raw source snippets must be length-bounded and secret-scanned.

### 5.1 Identity rules

- `record_id` must be stable across process runs for the same source commit and parser grammar.
- Source line numbers are part of provenance but must not replace semantic identity.
- Duplicate semantic declarations must remain separate raw records with distinct source locations.
- Deduplication may occur only in a derived comparison view, preserving the original raw record list.
- Alias expansion must record both the raw alias and resolved canonical subject; alias chains or cycles become findings.

## 6. Relationship contract

Relationships are explicit directed edges:

| Field | Meaning |
|---|---|
| relationship_id | Stable ID from edge kind + source/target record IDs |
| relationship_kind | ALIAS_OF, FACTORY_FOR, REGISTERS, INHERITS, EXPANDS_TO, ROUTES_TO, VALIDATED_BY, TEST_REFERENCES, GENERATED_FROM |
| source_record_id | Source record |
| target_record_id | Target record or null if unresolved |
| resolution_status | RESOLVED, UNRESOLVED, AMBIGUOUS |
| source | Exact source span that establishes the relationship |

A relationship may be resolved only from an explicit supported source pattern. Name similarity is not evidence.

## 7. Unresolved syntax contract

Every unsupported construct that could influence a required record must produce an unresolved item:

- `unresolved_id`;
- `source` (path/hash/span/node type);
- `affected_extractor`;
- `reason_code`;
- `raw_syntax_summary`;
- `possible_record_kinds`;
- `blocks_completeness`;
- `review_status` (UNREVIEWED, ACCEPTED_AS_DYNAMIC, GRAMMAR_SUPPORT_REQUIRED, SOURCE_DEFECT).

Unresolved items must be deterministically sorted. They must not be silently dropped or guessed into resolved values.

## 8. Finding registry

Finding IDs are stable codes; each instance has a deterministic finding key based on code, source path, span, semantic key and related record IDs. Severity describes impact on report trust, not learner harm.

### 8.1 Fatal — report invalid

| Code | Trigger |
|---|---|
| SRC001 | Required source file missing |
| SRC002 | Source path escapes repository root or resolves through a forbidden symlink |
| SRC003 | Git commit/blob/raw SHA mismatch |
| SRC004 | Invalid encoding, NUL or undecodable required source |
| PAR001 | Parser process crash, timeout or resource-limit violation |
| PAR002 | Parser implementation/config digest mismatch |
| RPT001 | Report fails its declared JSON Schema |
| INT001 | Canonical payload digest mismatch |
| INT002 | Duplicate record_id or relationship_id |
| ENV001 | Application module import or forbidden side effect observed during static phase |

### 8.2 Error — report PARTIAL or FAILED depending on affected scope

| Code | Trigger |
|---|---|
| PAR010 | SyntaxError in a required source file |
| PAR011 | AST node/depth/record limit exceeded |
| PAR012 | Parser exception not safely classified |
| GRM001 | Required declaration uses unsupported AST grammar |
| GRM002 | Dynamic expression affects required identity/registration |
| IDN001 | Duplicate semantic identity where uniqueness is required |
| IDN002 | Alias target missing |
| IDN003 | Alias cycle or ambiguous alias resolution |
| REL001 | Relationship target missing |
| REL002 | Cross-file ownership contradiction |
| INV001 | Required observed count differs from baseline |
| INV002 | Required record is unresolved or missing |
| INV003 | Router/validator/test reference parity mismatch |
| INV004 | Expected subject/capability ownership mismatch |
| SEC001 | Source manifest contains path traversal or unsafe file type |
| SEC002 | Source snippet exceeds safe report-output bound |
| SEC003 | Secret-like value detected in report output |

### 8.3 Warning — report may remain COMPLETE only if not required for completeness

| Code | Trigger |
|---|---|
| WRN001 | Optional source file unavailable |
| WRN002 | Non-critical dynamic expression not used by a required extractor |
| WRN003 | Test name/string reference found without an execution call |
| WRN004 | Source comment/docstring contradicts executable declaration |
| WRN005 | Deprecated AST node or Python grammar feature encountered |
| WRN006 | Runtime manifest comparison was not run |
| WRN007 | External oracle evidence is outside PR0 scope |
| WRN008 | Resource profile is unmeasured |
| WRN009 | CI job succeeded but a separate benchmark job was skipped |
| WRN010 | Volatile receipt metadata omitted from deterministic digest |

### 8.4 Informational

| Code | Trigger |
|---|---|
| INF001 | Source file parsed and hash-verified |
| INF002 | Explicit literal declaration extracted |
| INF003 | Alias resolved from explicit literal mapping |
| INF004 | Test execution reference found by supported syntax |
| INF005 | Duplicate raw registration preserved for review |
| INF006 | Source record intentionally excluded by documented scope |

No warning or informational finding may downgrade a fatal/error finding.

## 9. Error precedence and failure propagation

The parser must use a fixed precedence order so a single source defect does not create unstable cascades:

1. **SOURCE_INTEGRITY** — repository/commit/path/file bytes/hash/encoding.
2. **PARSER_SAFETY** — process timeout/crash/resource limit/import guard.
3. **SYNTAX** — source parse success.
4. **GRAMMAR_RESOLUTION** — allowlisted AST forms vs unsupported/dynamic expressions.
5. **IDENTITY** — canonical IDs, aliases, duplicates and ownership.
6. **RELATIONSHIP** — factory/registration/inheritance/router/validator/test edges.
7. **PARITY_AND_COUNTS** — source-derived invariants and cross-file comparisons.
8. **REPORT_SCHEMA** — structural validation of the assembled report.
9. **CANONICAL_INTEGRITY** — JCS and digest verification.
10. **EVIDENCE_LIMITS** — non-blocking disclosure of what the report does not prove.

### 9.1 Cascade suppression

- If a required file fails SOURCE_INTEGRITY, do not emit downstream missing-record or count-mismatch findings for records that could only come from that file. Emit one root cause plus dependent checks marked NOT_EVALUATED.
- If syntax parsing fails for one file, do not emit a zero-count declaration finding for every extractor. Emit PAR010 and mark that file's dependent extractor checks INCOMPLETE.
- If grammar is unresolved for a registration, preserve the raw source finding and mark dependent relationship/parity results PARTIAL. Do not guess the missing identity.
- Identity collision is reported once per collision group; dependent route/test mismatches reference the same finding key.
- A report-schema failure is not rewritten as a source/parser failure.
- Digest mismatch is evaluated only after canonical payload construction; it does not erase underlying findings.
- Findings are sorted by precedence rank, then severity, code, path, start line, start column and stable finding key.

### 9.2 Status derivation

- Any fatal finding → FAILED.
- No fatal but any required source/syntax/grammar/identity/relationship/parity blocker → PARTIAL.
- No blockers and all required checks evaluated/passed → COMPLETE.
- A check not evaluated due to an upstream failure must be `NOT_EVALUATED`, never pass.
- `UNKNOWN` and `NOT_EVALUATED` are not equivalent: UNKNOWN means the evidence source does not establish the fact; NOT_EVALUATED means the check could not run because a prior gate blocked it.

## 10. Deterministic canonical payload

The deterministic projection excludes:
- generated_at;
- runner/job identifiers;
- wall-clock durations;
- absolute workspace paths;
- hostnames and usernames;
- temporary directory names.

It includes:
- schema ID/version;
- report kind/status;
- exact commit and source manifest digest;
- parser and grammar versions;
- normalized relative file paths, byte lengths and hashes;
- records and relationships;
- unresolved syntax;
- invariant results;
- stable findings;
- explicit limitations.

JCS must be implemented by a conforming, pinned library or a separately reviewed implementation. Sorting Python dictionaries with `json.dumps(sort_keys=True)` is not sufficient. JCS constrains input to I-JSON, rejects duplicate property names and non-finite numbers, preserves Unicode strings as-is, recursively sorts object properties using UTF-16 code units and emits UTF-8. Arrays preserve their element order. The JCS digest is computed over the exact canonical UTF-8 bytes. RFC 8785 conformance vectors, including Unicode, number serialization and nested object ordering, are required before a digest can be labelled JCS. See RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html.

The current report must not silently normalize Bengali strings or reorder array elements to make hashes stable. Stable ordering of arrays is the responsibility of the report builder and must be specified per collection.

## 11. Evidence separation

| Evidence | PR0 field/status | What it proves |
|---|---|---|
| Git commit + file hashes | source_snapshot | Exact source bytes scanned |
| AST extraction | records | Explicit syntactic declarations |
| Static relationship map | relationships | Explicit source references |
| Unresolved syntax | unresolved | Where static analysis cannot determine structure |
| Count/parity checks | invariants | Agreement with declared source-derived baselines |
| JCS digest | integrity | Deterministic representation of the report |
| CI job | execution_receipt | Parser/report process ran under recorded CI context |
| Runtime manifest | OUT OF SCOPE / separate stage | Runtime declaration output, if separately approved |
| Unit-test pass | OUT OF SCOPE / separate receipt | Test suite result, not independent correctness |
| Oracle correctness | NOT ESTABLISHED | Requires PR5 independent oracle evidence |
| Resource limits | NOT ESTABLISHED | Requires measured and enforced resource receipts |
| Learner-facing release | NOT ESTABLISHED | Requires PR6 evidence/provenance integration |

## 12. Proposed acceptance tests

Before PR0 implementation can be reviewed:
- every top-level field has an explicit schema type, requiredness and null policy;
- every record kind has a versioned field contract;
- every finding code has exactly one trigger and documented severity;
- finding IDs are stable across process runs;
- cascade suppression tests prove upstream failures do not generate misleading downstream zeros;
- status derivation tests cover fatal, partial, complete, unknown and not-evaluated cases;
- JCS golden vectors pass in the selected implementation;
- report digest excludes only explicitly volatile fields;
- Unicode/Bangla strings round-trip without normalization;
- no application imports occur in the static parser process;
- all source records retain file SHA and exact source spans.

## 13. Decisions still open

- JCS library and license selection.
- JSON Schema validator and schema version pin.
- Whether `generated_at` is omitted entirely or retained outside canonical payload.
- Exact schema versioning policy for additive vs breaking report changes.
- Whether a Git blob SHA can be obtained for every input file in the selected source acquisition path.
- OS-level memory isolation availability in the chosen GitHub runner.
- Exact workflow YAML path and permissions.

These are unresolved decisions, not implementation blockers that may be silently defaulted.

## 14. Next batch

**Batch 267 — PR0 Report Schema Draft, JSON Schema Validator Compatibility and JCS Library Selection.**

- Convert this report contract into a complete JSON Schema Draft 2020-12 proposal.
- Compare available Python JCS implementations against RFC 8785 vectors, maintenance, licenses and dependency footprint.
- Specify cross-language golden-vector requirements without adding frontend implementation.
- Define additive/breaking report schema evolution rules.
- Documentation-only; no schema file, parser, tests or dependencies created.

No parser, schema file, test, fixture, dependency, CI workflow, source, API, database, migration, merge or deployment changed in this batch.

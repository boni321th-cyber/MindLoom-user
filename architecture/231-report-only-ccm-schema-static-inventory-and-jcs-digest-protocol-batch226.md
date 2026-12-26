# Report-Only CCM Artifact Schema, Static Inventory and Cross-Language Digest Protocol

**Document ID:** MINDLOOM-ARCH-REPORT-231  
**Research batch:** 226  
**Status:** IN_RESEARCH / DRAFT — artifact contract design only; no generator or report created  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parents:** Documents 226–230.

## 1. Executive decision

The first CCM-related artifact should be a deterministic, read-only **source inventory report**, not an executable capability manifest and not a runtime policy switch.

It must report what the repository declares and where policy diverges. It must not infer that a capability is safe, correct, resource-admitted or production-ready.

The report must also avoid calling GlobalCore.capability_manifest for every engine if doing so imports optional engine dependencies. The source path must be proven import-safe first. A static AST inventory is the safer first implementation candidate, with unresolved/dynamic declarations reported explicitly rather than executed.

## 2. Scope and non-goals

### In scope
- Enumerate canonical subject factories and aliases.
- Enumerate raw subject/shared capability registrations.
- Preserve scope-qualified identity.
- Identify alias candidates and duplicate bare names.
- Snapshot router and validator policy as currently written.
- Report schema, dependency, test, oracle and resource evidence states.
- Generate a stable report digest from a deterministic projection.

### Not in scope
- Execute any capability handler.
- Import optional scientific/NLP/visualization dependencies.
- Call AI providers or network services.
- Read/write Supabase, RAG storage or learner records.
- Change router/planner/orchestrator/validator behavior.
- Enable a capability or mark it production-ready.
- Generate placeholder input/output schemas.
- Treat the report as a signed authorization or runtime CCM.

## 3. Report schema v1

The artifact is a JSON object with these top-level fields:

| Field | Type | Required | Digest inclusion |
|---|---|---:|---|
| report_schema_version | string | yes | yes |
| source_commit | 40-char git SHA | yes | yes |
| generator_version | string | yes | yes |
| generated_at | RFC3339 UTC string | yes | no |
| source_inventory_status | enum | yes | yes |
| subjects | array of SubjectRecord | yes | yes |
| registrations | array of RegistrationRecord | yes | yes |
| shared_callables | array of SharedCallableRecord | yes | yes |
| aliases | array of AliasRecord | yes | yes |
| duplicate_names | array of DuplicateNameRecord | yes | yes |
| router_snapshot | RouterSnapshot | yes | yes |
| validator_snapshot | ValidatorSnapshot | yes | yes |
| evidence_summary | EvidenceSummary | yes | yes |
| unresolved_findings | array of Finding | yes | yes |
| report_digest | lowercase SHA-256 hex | yes | no (self-reference excluded) |

The digest is computed over a canonical payload containing every field except generated_at and report_digest. The exclusion rules are fixed by report_schema_version and must not change silently.

### 3.1 SubjectRecord
- subject_id: canonical string;
- module_path: repository-relative source path;
- factory_symbol: source symbol name;
- aliases: exact alias IDs that resolve to this subject;
- base_class: source-declared engine base;
- inherited_capabilities: explicit inherited declarations, each with origin;
- local_registration_count: integer;
- inventory_state: complete | partial | unresolved.

### 3.2 RegistrationRecord
- registration_id: raw historical registration identifier;
- scope: subject | shared;
- subject_id: canonical subject ID or null for shared;
- capability_id: bare local name;
- canonical_id_candidate: proposed qualified identity;
- alias_of_candidate: qualified canonical target or null;
- alias_decision: pending | approved_alias | distinct_behavior;
- declaration_origin: local | inherited | shared_registry;
- source_file and source_symbol;
- required_fields: ordered source declaration list, not a typed schema;
- input_schema_state: missing | partial | typed;
- output_schema_state: missing | partial | typed;
- adapter_binding_state: explicit | unresolved | dynamic;
- route_policy_state: listed | absent | alias_only | unresolved;
- validator_policy_state: listed | absent | profile_only | unresolved;
- execution_state: declaration_only | direct_tested | integrated_tested | blocked | unknown;
- assurance_state: none | structural | independent_oracle | source_review | expert_review;
- dependency_state: declared | installed_in_ci | import_tested | runtime_verified | unknown;
- resource_state: unmeasured | measured | enforced | unknown.

Do not store callable objects, repr(loader), closure internals, source snippets containing secrets, or runtime object addresses.

### 3.3 AliasRecord
- alias_id;
- canonical_id_candidate;
- alias_scope;
- source_file;
- resolver_location;
- collision_status;
- decision_status.

Aliases are separate from executable registrations. A compatibility alias must not inflate behavior counts.

### 3.4 RouterSnapshot and ValidatorSnapshot
Record exact legacy policy:
- policy_source_file;
- source symbol;
- canonical subject key;
- bare capability name;
- required/optional fields where statically declared;
- source line/range;
- status.

Do not derive router or validator state from capability declarations. The point of the report is to show the mismatch.

### 3.5 EvidenceSummary
- raw_subject_registration_count;
- raw_shared_registration_count;
- unique_bare_name_count;
- proposed_canonical_behavior_count (clearly marked pending);
- direct_test_case_count;
- per-capability direct_test_reference_count;
- integrated_test_status;
- oracle_status;
- resource_measurement_status;
- last_run_status: pass | fail | unknown;
- workflow_run_ref if a real exact-commit run artifact is available.

A test function existing in source is not evidence that it passed. If the generator cannot retrieve exact-commit CI evidence, last_run_status must be unknown.

## 4. Static inventory extraction strategy

### 4.1 Why not instantiate every engine by default
GlobalCore.capability_manifest creates an engine instance to read declarations. It avoids populating the long-lived runtime cache and does not execute handlers, but it still imports each engine module through its factory. Some engine modules may import optional modules at module scope. Therefore, "manifest-only" is not automatically equivalent to "zero optional dependency imports".

Before using this method for all 25 subjects, inspect import graphs and prove the imports are lightweight. Until then, use static source parsing.

### 4.2 AST inventory rules
A static parser may inspect:
- literal _ENGINE_MODULES and _ALIASES mappings;
- class base names;
- CapabilitySpec constructor calls with literal capability IDs, required_fields and version;
- known registration function calls with literal subject and capability mapping;
- EngineRegistry declarations and callable registration metadata;
- QuestionRouter _ENGINE_CONTRACTS and _ALLOWED_SUBJECTS literals;
- EngineOutputValidator allowlist literals.

It must not:
- import or execute inspected modules;
- evaluate arbitrary AST expressions;
- resolve dynamic function calls by execution;
- invoke lambda loaders;
- import optional dependencies;
- use eval/exec;
- infer runtime success from static declarations.

For a declaration whose ID/fields cannot be extracted statically, emit inventory_state=unresolved and include a bounded diagnostic code. Never guess.

### 4.3 Inherited declarations
SourceGroundedSubjectEngine contributes domain_query and knowledge_search to all inheriting engines. The report should represent:
- one inherited declaration per subject and capability name;
- source origin at SourceGroundedSubjectEngine;
- raw registration ID preserved;
- proposed alias relationship separate from raw registration count.

If a subject overrides or changes the inherited capability, the report must mark that registration as overridden and require review.

### 4.4 Shared callable declarations
EngineRegistry contains three shared callable tools. They must be represented once with shared scope. A subject-specific tool with the same bare name is a different qualified identity, not a collision after qualification.

## 5. Deterministic canonicalization and digest

### 5.1 Recommended algorithm
Use RFC 8785 JSON Canonicalization Scheme (JCS), followed by SHA-256 over the UTF-8 canonical byte sequence.

RFC 8785 defines deterministic JSON serialization, recursively sorted object properties, UTF-16 code-unit property-name ordering and ECMAScript-compatible number serialization. It constrains inputs to the I-JSON subset and rejects NaN/Infinity and invalid Unicode. Sources: https://www.rfc-editor.org/rfc/rfc8785.html and https://datatracker.ietf.org/doc/html/rfc8785.

Python json.dumps(sort_keys=True, separators=...) is not a complete cross-language JCS implementation. In particular, sorting rules and number serialization must match the RFC, not merely Python's local JSON output.

### 5.2 Report data restrictions
To simplify deterministic interoperability:
- report counts use non-negative integers within JavaScript's exact integer range;
- no floating-point measurements in v1; represent decimals as canonical decimal strings with explicit units;
- timestamps are RFC3339 strings;
- no NaN, Infinity, -Infinity, undefined or lone surrogate strings;
- duplicate object keys rejected before canonicalization;
- object keys sorted by JCS; array order preserved unless the schema explicitly defines the array as a set and the generator sorts it before serialization;
- required_fields, aliases, registration records and findings are sorted deterministically by declared keys where their order has no semantics;
- no locale-sensitive sorting.

### 5.3 Digest payload
Canonical payload includes:
- report_schema_version;
- source_commit;
- generator_version;
- inventory records;
- policy snapshots;
- evidence states;
- unresolved findings.

It excludes:
- generated_at;
- report_digest itself;
- machine-local paths;
- runtime addresses;
- volatile logs;
- unbounded exception strings.

The report_digest is SHA-256 of JCS(canonical_payload). This is an integrity digest, not a signature, approval or proof of source authenticity.

## 6. Cross-language golden vectors

Before any digest is used in plan/receipt enforcement, Python and TypeScript/Node implementations must pass identical golden vectors.

Required vectors:
1. Property order: input object with keys b,a must canonicalize as a,b.
2. Nested object sorting: recursively sort nested object keys.
3. Array order: preserve array element order exactly.
4. Bangla string: preserve Bengali code points without normalization or transliteration.
5. Supplementary-plane key: property ordering must follow UTF-16 code units, not Unicode code-point ordering.
6. Control characters: canonical escapes match RFC 8785.
7. Number forms: equivalent permitted IEEE-754 values serialize identically; -0 canonicalization matches RFC.
8. Unsafe integers: reject values outside the chosen safe-integer profile or encode exact integer quantities as decimal strings.
9. Decimal quantities: serialize as canonical strings, not binary float.
10. Non-finite numbers: reject.
11. Duplicate keys: reject before model validation/canonicalization.
12. Lone surrogate: reject.
13. Different object insertion order: same canonical bytes and digest.
14. Different semantically ordered arrays: different digest.
15. generated_at-only change: same report_digest.
16. source_commit change: different report_digest.

Use RFC 8785 sample vectors as conformance anchors. Add MindLoom-specific vectors for Bengali text and canonical capability IDs. Do not invent expected digest values without running a known-conformant implementation; record canonical expected byte strings and independently verified SHA-256 outputs.

## 7. Pydantic v2 relationship

Document 226 recommends CapabilitySpec plus referenced Pydantic v2 input/output models as the canonical editable contract source. This report-only artifact is a separate diagnostic report, not the capability source of truth.

Pydantic's model_json_schema and TypeAdapter.json_schema generate JSON Schema Draft 2020-12/OpenAPI 3.1-compatible projections. Source: https://pydantic.dev/docs/validation/latest/concepts/json_schema/.

For future typed models:
- strict validation must be configured deliberately;
- extra fields should be forbidden unless explicitly extensible;
- test Python-mode and JSON-mode validation separately where their behavior differs;
- do not assume strict mode means every JSON value has identical Python-mode semantics;
- test bool/int distinctions, numeric coercion, null/omission, Decimal and nested collections;
- generated schema must be checked against the chosen JSON Schema dialect;
- report-only inventory must not create fake Pydantic models for declarations without schemas.

Pydantic's default coercion can convert numeric strings into integers; strict mode exists to reject unintended coercion. Source: https://pydantic.dev/docs/validation/latest/get-started/why/ and https://pydantic.dev/docs/validation/latest/concepts/models/.

## 8. Acceptance protocol for a report-only generator

### Safety
- no handler execution;
- no optional dependency import;
- no AI/network/database access;
- no runtime cache mutation;
- no write to production data;
- no runtime behavior change.

### Completeness
- 25 subject factory mappings or explicit unresolved findings;
- all 108 raw subject-scoped registrations accounted for (including inherited alias names);
- 3 shared callables accounted for;
- all aliases and collisions reported;
- router and validator snapshots match the source revision;
- no missing schema silently filled.

### Determinism
- two runs from the same source commit produce identical report_digest;
- Python and TypeScript canonical bytes match;
- generated_at does not change digest;
- report source_commit matches exact Git revision;
- all sorted arrays use documented keys.

### Evidence integrity
- test declarations and test pass results are distinct;
- no pass without exact-commit workflow evidence;
- oracle evidence and resource measurements are separate;
- source registration does not imply executable readiness;
- report cannot set production_approved=true.

### Review
- report schema reviewed independently;
- static parser behavior tested on known declarations and dynamic/unparseable cases;
- every unresolved finding reviewed;
- report-only PR contains no runtime switch.

## 9. Unresolved implementation questions

- Should the report-only parser use AST-only extraction for all source files, or a small explicit metadata export that is import-safe?
- How should dynamic cross-discipline registration be represented when handlers are built from a registry map?
- Which JCS implementation is acceptable for Python and TypeScript, and what license/dependency impact does it introduce?
- Should the report be committed as a generated JSON artifact or emitted only as a CI artifact?
- How long should raw legacy alias registrations remain visible after canonicalization?

These are implementation decisions; no choice is assumed here.

## 10. Status and next work

- Report schema: designed, not implemented.
- Static source inventory: source surfaces identified; no generator run.
- JCS: recommended; no library selected or installed.
- Golden vectors: requirements defined; expected hashes not generated.
- Pydantic capability models: none created.
- Owner decisions: pending.
- No source/test/dependency/CI/API/database/migration/merge/deployment changes.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 227 — inspect the import graph of all 25 subject modules and the shared registration/registry modules to prove whether manifest-only enumeration is actually safe; then choose static AST extraction vs an import-safe metadata export. No source code changes before approval.

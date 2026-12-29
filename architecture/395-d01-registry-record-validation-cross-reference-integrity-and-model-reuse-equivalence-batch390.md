# D-01 Registry Record Validation, Cross-Reference Integrity and Model Reuse Equivalence Rules — Batch 390

**Document ID:** MINDLOOM-ARCH-395  
**Research batch:** 390  
**Status:** IN_RESEARCH / DRAFT — record validation and equivalence specification; no implementation created  
**Parent:** Documents 389–394  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

A registry record is valid only when its syntax, identity, source provenance, model references, validator references, policies, resource/dependency profiles and lifecycle state are mutually consistent.

A valid JSON object is not necessarily a valid contract record. A resolvable model class is not necessarily semantically equivalent to another model class. Equal JSON Schema digests do not prove equal domain meaning, units, defaults or display policy.

This batch defines:
- registry-record structural validation;
- identity and cross-record invariants;
- referential integrity rules;
- model reuse equivalence evidence;
- fatal REF001–REF020 findings;
- release-state conditions.

## 2. Registry record validation layers

| Layer | Validates | Failure outcome |
|---|---|---|
| R0 JSON parsing | UTF-8, duplicate keys, non-finite values, size/depth limits | reject snapshot |
| R1 record schema | required properties, primitive types, enums, formats, array bounds, unknown properties | reject record/snapshot |
| R2 identity invariants | contract ID, scope/subject consistency, uniqueness, version rules | reject snapshot |
| R3 source provenance | source path/blob/span, handler symbol, declaration owner | reject record |
| R4 model reference integrity | static symbol exists, model class is approved, schema digest matches | reject record |
| R5 semantic validator integrity | validator exists, version compatible, no forbidden imports/side effects | reject executable status |
| R6 policy integrity | route/auth/admission/verification/display policies resolve and are compatible | reject executable status |
| R7 cross-record integrity | supersedes graph, model reuse proofs, subject manifests, registry counts | reject snapshot |
| R8 lifecycle/approval | owner approval, blocker state, enabled status, rollout gates | keep non-active |
| R9 digest | canonicalization profile and hash chain | reject snapshot |

The record schema should use JSON Schema Draft 2020-12 for structural validation. Domain meaning and cross-record relationships require separate deterministic validators.

## 3. Canonical record invariants

### 3.1 Identity

- contract_id is unique and immutable for a semantic identity.
- scope is subject or global.
- subject scope requires a canonical subject_id from the 25-subject allowlist.
- global scope requires subject_id=null.
- capability_id is normalized lowercase snake_case.
- contract_version follows an approved version grammar.
- identity key is (scope, subject_id|null, capability_id, contract_version).
- duplicate identity keys are fatal even if the handler/model refs match.
- two subjects may share the same capability_id but remain distinct contract records.

### 3.2 Handler/source provenance

Executable or approved records require:
- handler_symbol_ref;
- handler_source_path;
- handler_source_blob_sha256;
- source locator span;
- declaration owner kind;
- static binding proof reference;
- current source hash matches the pinned source snapshot.

A handler reference must resolve through the static source inventory. It cannot be created from a request string or arbitrary module path.

### 3.3 Model references

Each contract requires:
- input_model_ref;
- output_model_ref;
- model schema version;
- validation schema digest;
- serialization schema digest;
- schema dialect;
- Pydantic and pydantic-core versions;
- model reuse equivalence reference where reused.

A missing model reference is allowed only for an explicitly non-executable draft record. It is never allowed for an enabled executable contract.

### 3.4 Policy references

Every record requires versioned references to:
- route policy;
- authorization/learner-data policy;
- admission/resource policy;
- verification policy;
- display policy;
- compatibility adapter policy.

If a record is blocked, it must still carry a blocked_reason and a review owner. A blocked record may lack a resource budget only if it cannot execute.

### 3.5 Lifecycle consistency

| State | enabled allowed? | Required metadata |
|---|---:|---|
| DRAFT | no | owner and source evidence |
| IN_RESEARCH | no | evidence refs and unresolved findings |
| BLOCKED | no | blocked_reason, owner, review status |
| APPROVED | not yet by default | approval reference, all mandatory refs |
| CANARY | yes, scoped | canary policy, kill switch, rollback target |
| ACTIVE | yes | all release gates passed, active snapshot |
| DEPRECATED | no new execution | deprecated_by, migration window |
| REVOKED | no | revocation reason and timestamp |

The record must reject contradictory combinations such as enabled=true with route_disposition=BLOCKED, or ACTIVE with missing output model.

## 4. Cross-reference integrity

### 4.1 Model reference graph

For each input/output model reference:
- resolve through static symbol map;
- confirm class derives from approved Pydantic BaseModel or approved TypeAdapter binding;
- generate validation and serialization schema;
- verify schema dialect;
- verify schema digests;
- confirm model source package is lightweight;
- confirm no handler import or dynamic import;
- confirm all local $ref/$defs resolve;
- confirm model class and schema version are approved;
- verify model is not deprecated or revoked.

### 4.2 Validator reference graph

Each semantic validator reference must:
- resolve to one code-owned callable;
- declare the input/output model refs it accepts;
- declare deterministic behavior and bounded complexity;
- expose stable validation error codes;
- declare dependency profile;
- not invoke a handler or external provider;
- not import scientific packages unless an explicit isolated oracle/verification policy authorizes it;
- have source hash/version and golden vectors.

Input semantic validators and output verification/oracle functions are different roles. Do not reuse a handler as its own semantic validator or independent oracle.

### 4.3 Policy reference graph

Route policy:
- LLM_SELECTABLE;
- STRUCTURED_INPUT_ONLY;
- INTERNAL_ONLY;
- BLOCKED.

Authorization policy determines whether the caller may invoke the contract and which learner/context fields may be used.

Admission policy requires:
- maximum request bytes;
- maximum string/array/matrix sizes;
- CPU/wall-time budget;
- memory budget or isolation class;
- concurrency class;
- output byte/row/point cap;
- cancellation/idempotency behavior;
- dependency availability behavior.

Verification policy requires:
- A0/A1/A2/A3 level;
- independent oracle/reference;
- comparison/tolerance;
- assumptions and limitations;
- human-review requirement.

Display policy determines whether a result can be shown, requires warnings/review, or must be withheld. It is not implied by schema validity.

### 4.4 Dependency profile

Dependency profile must list:
- required package names;
- exact locked versions;
- optional package behavior;
- lazy import module;
- import boundary;
- known platform restrictions;
- resource implications;
- no-network/no-provider assumptions for deterministic CI.

If an optional package is absent, the contract may be unavailable or use an explicitly approved fallback. Silent backend switching without output provenance is not allowed.

## 5. Cross-record invariants

The full registry snapshot must prove:
- 50 inherited identities, exactly two per subject;
- 27 direct custom identities;
- 31 shared custom identities;
- three global identities;
- 111 unique total identities;
- no duplicate handler binding under one identity;
- every subject has a canonical engine factory;
- all subject-specific identities reference a known subject;
- all global tools have global scope and no subject;
- every route-map entry resolves to a registry identity;
- every output-validator entry resolves to a registry identity;
- every enabled contract has input/output models, validator/policy refs, resource profile and verification/display decisions;
- no blocked/internal-only contract is publicly routable;
- no contract supersedes itself;
- supersedes/deprecation graph is acyclic;
- reused models have valid equivalence evidence;
- registry snapshot digest covers all included record refs.

## 6. Model reuse equivalence

### 6.1 Three equivalence levels

| Level | What must match | Permits |
|---|---|---|
| E0 Primitive reuse | exact primitive type, strictness and normalization | reuse field aliases/annotated types only |
| E1 Structural model equivalence | field names, types, aliases, required/optional/null/default, constraints, nested models, serialization schema | same model class may be referenced by multiple contracts if semantic meaning also matches |
| E2 Full contract-model equivalence | E1 plus units, domain meaning, cross-field rules, validators, output/error variants and compatibility behavior | model class reuse for those identities |

A matching JSON Schema digest proves structural projection equivalence only. It does not prove E2 domain equivalence.

### 6.2 Required equivalence proof record

| Field | Purpose |
|---|---|
| equivalence_id | stable proof ID |
| model_ref | shared model symbol |
| contract_ids | all identities referencing the model |
| equivalence_level | E0/E1/E2 |
| model_class_identity | exact Python class symbol/hash |
| validation_schema_digest | structural schema comparison |
| serialization_schema_digest | output projection comparison |
| field_semantics | units, meaning, coercion, default/null policy |
| semantic_validator_refs | exact validator identity/version |
| error_behavior | stable error code and field-path equivalence |
| compatibility_policy | legacy behavior compatibility |
| source_evidence | source handler/declaration refs |
| reviewer/approval | owner and review status |

### 6.3 Reuse rules for MindLoom

Safe candidate:
- The 50 inherited domain_query/knowledge_search identities share one query input model and one retrieval output model, because they use the same base declarations and handler structure. Subject-specific retrieval scope and policy remain separate contract metadata.

Not automatically safe:
- Bangla and English text_profile have similar text input, but English has optional spaCy model behavior and a different output union. A bounded text primitive may be reused; the full output model should remain distinct unless E2 equivalence is proven.
- descriptive_statistics, Pearson correlation and z_score_standardization share numeric-vector primitives but have different cardinality, pairwise and output semantics.
- multiple engineering measurements may share finite-number primitives but units and cross-field equations differ.
- shared registration handlers are reused across source code but each subject/capability identity remains separate. Model reuse is per contract proof, not per handler identity.

### 6.4 No implicit model merging

Do not:
- merge models because their field names look similar;
- merge different units under a generic float without a unit discriminator;
- merge input and output models;
- reuse a model with different defaults/nullability;
- share an output model across backend variants without a discriminator;
- treat identical Pydantic schemas as proof of same domain truth;
- let a model equivalence proof merge subject authorization or source scope.

## 7. Reference resolution order

1. Validate record syntax and schema version.
2. Normalize and validate contract identity.
3. Resolve declaration owner and handler source.
4. Resolve model refs from static symbol map.
5. Generate and compare schema digests.
6. Resolve semantic validator refs.
7. Resolve route/auth/admission/verification/display policies.
8. Resolve dependency profile and locked package versions.
9. Verify model equivalence records.
10. Verify supersedes/deprecation relationships.
11. Verify all 111 identity counts and router/validator parity.
12. Verify lifecycle and owner approval.
13. Compute record/subject/registry digests.
14. Permit snapshot staging only if every mandatory gate passes.

No downstream ref is trusted before its upstream identity and source provenance are verified.

## 8. Referential-integrity findings

| Code | Finding | Severity |
|---|---|---|
| REF001 | MODEL_REF_NOT_FOUND | blocker |
| REF002 | MODEL_SCHEMA_DIGEST_MISMATCH | blocker |
| REF003 | VALIDATOR_REF_NOT_FOUND | blocker |
| REF004 | VALIDATOR_VERSION_MISMATCH | blocker |
| REF005 | RESOURCE_PROFILE_MISSING | blocker for execution |
| REF006 | DEPENDENCY_PROFILE_MISSING | blocker for execution |
| REF007 | VERIFICATION_POLICY_MISSING | blocker |
| REF008 | DISPLAY_POLICY_MISSING | blocker |
| REF009 | HANDLER_SOURCE_REF_NOT_FOUND | blocker |
| REF010 | ROUTE_POLICY_INVALID | blocker |
| REF011 | SCHEMA_DIALECT_UNSUPPORTED | blocker |
| REF012 | POLICY_CONTRACT_SCOPE_MISMATCH | blocker |
| REF013 | SUPERSEDES_CYCLE | blocker |
| REF014 | MODEL_EQUIVALENCE_UNPROVEN | blocker for reuse |
| REF015 | REUSED_MODEL_SEMANTICS_MISMATCH | blocker |
| REF016 | PYDANTIC_RUNTIME_MISMATCH | blocker |
| REF017 | BLOCKED_RECORD_ENABLED | blocker |
| REF018 | EXECUTABLE_WITHOUT_ADMISSION_POLICY | blocker |
| REF019 | SOURCE_HASH_STALE | blocker |
| REF020 | EXTERNAL_SCHEMA_REF_UNAPPROVED | blocker |

## 9. Registry release status algorithm

A record is:
- SOURCE_COMPLETE when its declaration, handler and source evidence resolve;
- MODEL_COMPLETE when both models and schema digests resolve;
- POLICY_COMPLETE when all required policy refs resolve;
- VERIFICATION_COMPLETE when its assurance/oracle evidence is approved;
- RELEASE_ELIGIBLE only when all applicable gates pass and route disposition permits execution;
- ACTIVE only after snapshot activation and rollout policy.

The full snapshot is:
- COMPLETE when all 111 records exist and cross-reference integrity passes;
- PARTIAL when every issue is surfaced but some non-executable records remain unresolved;
- FAILED when an identity is silently missing, duplicated, wrongly scoped or has a stale source/model digest;
- NOT_RELEASEABLE when any enabled contract lacks a required model/policy/resource/verification/display gate.

Do not equate a COMPLETE source inventory with a release-ready runtime.

## 10. Acceptance gates

- [ ] Registry record schema validates every record.
- [ ] Scope and subject nullability are mutually consistent.
- [ ] Every identity is unique.
- [ ] Every handler source ref resolves to a pinned blob/span.
- [ ] Every model ref resolves through the static symbol map.
- [ ] Validation and serialization schema digests match.
- [ ] Every validator and policy ref resolves to an approved version.
- [ ] Resource/dependency profiles exist for executable records.
- [ ] Verification/display policy exists for all records.
- [ ] All cross-record counts and subject mappings reconcile to 111.
- [ ] Model reuse has E0/E1/E2 evidence and reviewer approval.
- [ ] No structural schema equality is treated as semantic proof.
- [ ] Supersedes/deprecation graph is acyclic.
- [ ] Blocked/internal-only records cannot be enabled or publicly routed.
- [ ] Registry digest is computed only after integrity validation.

## 11. Status and next batch

D-01 remains PENDING. The registry record's structural, identity, provenance, model, validator, policy and lifecycle integrity rules are now defined. Model reuse requires explicit proof and does not merge subject-specific policy or identity.

**Next Batch 391 — D-01 Contract Registry Validation Error Taxonomy, Deterministic Diagnostics and Safe Failure Mapping.**

- Define stable error codes and severity for record/schema/reference/semantic/policy/digest failures.
- Specify deterministic error ordering, deduplication and source/model/field paths.
- Define safe public errors vs internal diagnostics and redaction rules.
- Define how partial inventories remain inspectable without becoming executable.
- Documentation-only; no validator implementation or tests created.

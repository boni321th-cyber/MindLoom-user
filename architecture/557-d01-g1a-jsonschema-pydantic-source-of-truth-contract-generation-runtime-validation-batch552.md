# D-01 G1-A JSON Schema/Pydantic Source-of-Truth Decision, Contract Generation and Runtime Validation Architecture — Batch 552

**Document ID:** MINDLOOM-ARCH-557  
**Research batch:** 552  
**Status:** IN_RESEARCH / DRAFT — schema ownership decision; no schema file or validator created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–556  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive decision

**Decision: hand-authored JSON Schema Draft 2020-12 is the single source of truth for D-01 evidence contracts.**

The standalone verifier will validate untrusted evidence JSON with jsonschema's Draft202012Validator after a strict byte parser has rejected duplicate keys, invalid Unicode and non-finite numbers.

Pydantic remains in MindLoom's existing application/API model layer. It will not be used to define a second copy of the evidence schema. The evidence verifier will not import the full MindLoom application or Pydantic runtime.

Reasons:
- the evidence contract is an external, versioned interchange format;
- it needs portable JSON Schema files and strict Draft 2020-12 semantics;
- Pydantic-generated schemas are compliant with Draft 2020-12, but model validators and runtime behavior can be more expressive than the generated schema;
- Pydantic's default validation can coerce values unless strict mode is configured;
- validation and serialization schema modes can differ;
- a second hand-maintained Pydantic model for every evidence record would create two sources of truth.

The decision avoids duplicating field definitions and keeps the offline verifier smaller than the application runtime.

## 2. Comparison

| Dimension | Hand-authored JSON Schema | Pydantic-generated JSON Schema |
|---|---|---|
| External interchange contract | native format | generated representation |
| Draft 2020-12 | explicit dialect | generated output supports 2020-12 |
| Runtime validation | jsonschema validator | Pydantic core |
| Coercion | JSON Schema validates instance types without coercion | default mode can coerce; strict mode must be explicit |
| Custom Python validators | semantic layer outside schema | model validators may not be fully represented in generated schema |
| Composed schemas | supports allOf/oneOf/$ref/unevaluatedProperties | generated model schema plus custom schema hooks |
| Schema stability | schema file changes are explicit/versioned | output may change with Pydantic versions/config |
| External language clients | direct schema consumption | can consume generated schema but generation must be pinned |
| Dependency boundary | jsonschema in isolated verifier | Pydantic dependency in verifier |
| Duplicate keys | rejected by strict parser before validator | parser behavior must be separately controlled |
| Best fit | canonical evidence package contract | internal application/API DTOs |

Pydantic documents that its generated JSON Schemas conform to Draft 2020-12 and that it supports validation and serialization schema modes. It also documents strict mode and default type coercion behavior. These are useful capabilities, but they do not justify maintaining Pydantic models as a parallel source of truth for this external evidence package. [Pydantic JSON Schema](https://pydantic.dev/docs/validation/latest/concepts/json_schema/) [Pydantic strict mode](https://pydantic.dev/docs/validation/latest/get-started/why/).

## 3. Authoritative schema package layout

Planned layout (not created):
- schemas/evidence/common-v1.schema.json
- schemas/evidence/repository-v1.schema.json
- schemas/evidence/github-policy-ci-v1.schema.json
- schemas/evidence/render-v1.schema.json
- schemas/evidence/supabase-v1.schema.json
- schemas/evidence/linkage-v1.schema.json
- schemas/evidence/finding-v1.schema.json
- schemas/evidence/manifest-v1.schema.json
- schemas/evidence/attestation-v1.schema.json
- schemas/evidence/claim-registry-v1.schema.json

Rules:
- every schema has exact $schema Draft 2020-12 and immutable $id;
- schemas are versioned and reviewed like source contracts;
- shared structures live in common-v1 and are referenced by local $ref;
- no remote/network $ref resolution at runtime;
- the verifier loads only a pinned, bundled schema registry;
- schema files are canonical JSON but their canonical bytes are not automatically their JCS digest unless the schema's own digest rule specifies that;
- unknown schema major version is rejected;
- schema IDs are never silently repointed to new content.

## 4. Strict object closure and composition

### 4.1 additionalProperties versus unevaluatedProperties
For simple, standalone objects:
- use additionalProperties=false when all allowed fields are declared in that same schema object.

For composed schemas:
- prefer unevaluatedProperties=false at the final composition boundary when properties are introduced through allOf/oneOf/$ref;
- avoid closing a reusable base object too early if provider-specific schemas need to add fields;
- test every composition branch so an unrecognized field cannot pass.

This avoids a common schema composition error where a base schema's additionalProperties rule rejects fields defined by another allOf branch.

### 4.2 Tagged record unions
Use:
- oneOf branches;
- a required record_type field;
- const value per branch;
- provider-specific required fields;
- closed object boundaries.

Do not rely on OpenAPI discriminator metadata as the only validator. The JSON Schema oneOf/const rules must independently select exactly one record variant.

### 4.3 Unknown fields
- unknown critical field: reject;
- explicitly declared extension namespace: accept only according to the extension policy;
- unknown major schema: reject;
- unknown minor extension: ignore only if marked ignorable and the validator understands the namespace contract.

## 5. Schema versus semantic validation

JSON Schema handles structural constraints:
- type/required/enum/const;
- bounded strings/arrays/objects;
- patterns and numeric ranges;
- oneOf/anyOf/allOf;
- dependentRequired/dependentSchemas;
- property closure;
- local references.

A separate semantic layer handles:
- unique evidence IDs across multiple files;
- no dangling provenance references;
- evidence class compatible with claim;
- provider resource ID matches linkage edge;
- E0 cannot entail E4;
- manifest digest self-exclusion;
- timestamp interval/freshness rules;
- before/after provider anchor consistency;
- migration source digest vs remote version/timestamp history vs live schema;
- no G12 approval inferred from reviewer acceptance;
- no package COMPLETE while required evidence is partial/conflicted/stale;
- environment value_captured=false;
- Supabase application_rows_captured=false.

Do not encode complex cross-record graph checks as obscure schema tricks. Keep them explicit, named and independently testable.

## 6. Strict runtime validation pipeline

1. Read bounded bytes into quarantine.
2. Verify file type and maximum size.
3. Decode UTF-8 strictly.
4. Parse JSON with duplicate-key detection.
5. Reject NaN/Infinity and unsupported numeric values.
6. Resolve schema ID from a local pinned registry.
7. Validate the schema itself against Draft 2020-12 meta-schema at build/release time.
8. Run Draft202012Validator against the instance.
9. Run explicit semantic validators.
10. Run redaction and prohibited-data checks.
11. Canonicalize sanitized record using JCS.
12. Verify record and manifest digests.
13. Verify DSSE signature over exact payload bytes.
14. Validate provenance/claim graph and final package state.

The exact order of signature and parse operations is controlled by the DSSE envelope: signature verification must use the exact payload bytes and authenticated payload type before any transformation can be accepted as the signed content. The validated instance is then parsed/checked using those same verified bytes.

The jsonschema library exposes Draft202012Validator and check_schema for validating schemas against the meta-schema. Its documentation also confirms that format is not automatically asserted by default; a format checker must be explicitly supplied. [jsonschema validation API](https://python-jsonschema.readthedocs.io/en/stable/validate/) [jsonschema format behavior](https://python-jsonschema.readthedocs.io/en/latest/faq/).

## 7. Format and timestamp policy

Do not install jsonschema format extras by default.

Instead:
- use JSON Schema format annotations for interoperability;
- implement a small explicit allowlist of critical formats;
- validate RFC 3339 timestamp syntax and offset semantics with a strict, tested parser;
- reject timezone-free timestamps;
- use explicit regex for SHA-256 digest notation;
- validate provider IDs using bounded patterns/known schemas;
- validate URLs with allowed scheme/host policies where relevant;
- reject unsupported leap-second behavior if the implementation cannot safely represent it, and document that narrower contract.

A missing optional format dependency must never silently cause a critical format check to pass.

## 8. Pydantic boundary

Pydantic remains appropriate for:
- FastAPI request/response models;
- application domain objects;
- existing lesson/API validation.

It is not used to:
- generate D-01 schema files;
- parse signed manifest bytes before signature verification;
- coerce external evidence values;
- replace jsonschema for published evidence contracts;
- validate cross-file provenance graphs.

If the application later consumes a validated evidence record:
- the verifier returns an immutable validated mapping or a minimal typed wrapper;
- the wrapper does not re-define every schema field;
- validation remains bound to the exact schema ID/version and payload digest.

## 9. Contract generation and release process

No automatic schema generation from Python models.

Future process:
1. author/edit schema file;
2. run Draft 2020-12 meta-schema validation;
3. run schema positive/negative fixtures;
4. compare schema diff and version impact;
5. validate examples against schema;
6. run semantic invariant tests;
7. compute schema artifact digest;
8. review compatibility and migration policy;
9. update schema registry manifest;
10. release immutable schema version.

A schema file cannot be regenerated from Pydantic on every build because that could change the external contract when the model library version changes.

## 10. Source-of-truth invariants

- exactly one authoritative schema definition per record type/version;
- no hand-maintained Pydantic mirror;
- no schema generated dynamically from untrusted payload;
- no network $ref;
- no type coercion in the evidence validation path;
- no unknown property acceptance by default;
- semantic checks are explicit, named and tested;
- schema version and verifier version are recorded in every package;
- schema changes require a version/compatibility decision;
- all existing application Pydantic models remain unchanged in this batch.

## 11. Acceptance tests for the source-of-truth decision

- [ ] Every schema file validates against Draft 2020-12 meta-schema.
- [ ] Every valid evidence example passes the exact schema.
- [ ] Unknown properties fail at the correct composition boundary.
- [ ] allOf/oneOf/$ref composition does not reopen closed objects.
- [ ] record_type selects exactly one schema branch.
- [ ] date-time/digest/URI checks do not silently depend on optional extras.
- [ ] duplicate keys fail before jsonschema validation.
- [ ] numeric strings are not coerced into numeric fields.
- [ ] null/missing/empty/false remain distinct.
- [ ] semantic graph checks are separate from structural schema checks.
- [ ] schema generation is not dependent on Pydantic version.
- [ ] Pydantic app models remain unchanged and are not imported by verifier.
- [ ] No schema file, code, dependency, test or CI workflow is created in this batch.

## 12. Decision status

<badge color="success">Source-of-truth decision made</badge>

- D-01 evidence contract: hand-authored JSON Schema Draft 2020-12.
- Runtime validator candidate: jsonschema Draft202012Validator.
- Pydantic: existing application/API model layer only.
- Semantic/provenance/claim rules: separate deterministic validation layer.
- No implementation or dependency change is authorized by this decision.

## 13. Current state

- Documentation-only schema ownership and runtime validation decision.
- No JSON Schema file created.
- No Pydantic model created/changed.
- No dependency, lockfile, validator, test, CI, source, provider, credential, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN until remaining design decisions and independent review are complete.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Next batch

**Batch 553 — D-01 G1-A Schema Contract Partitioning, Shared Definitions and Provider-Specific Record Union Design.**

- Partition common/provider schemas into immutable reusable definitions.
- Define exact record_type unions and shared field ownership.
- Specify extension namespaces, local reference resolution and schema registry behavior.
- Map every claim family to one or more schema record types.
- Documentation-only; no schema files or validator code.

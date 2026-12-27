# PR0 JSON Schema Contract Architecture, Structural vs Semantic Validation and Local Reference Registry — Batch 290

**Document ID:** MINDLOOM-ARCH-295  
**Research batch:** 290  
**Status:** IN_RESEARCH / DRAFT — schema architecture; no schema files or code created  
**Schema dialect:** JSON Schema Draft 2020-12  
**Validator candidate:** jsonschema 4.26.0  
**Parent:** Documents 266, 269, 287, 289 and 294

---

## 1. Executive result

PR0 should separate three validation layers:

1. **Strict JSON admission:** bytes, encoding, duplicate keys, number/Unicode policy, depth and size.
2. **Structural JSON Schema validation:** types, required properties, enums, bounds, patterns, local references and versioned object shapes.
3. **Semantic proof validation:** uniqueness, cross-record references, source spans, graph integrity, counts, status derivation and digest relationships.

JSON Schema cannot prove that a record points to a real source span, that a capability belongs to the declared subject, that a router entry references a real capability, or that an evidence graph is acyclic. These remain deterministic semantic-validator responsibilities.

Use Draft 2020-12 explicitly, validate schemas against the bundled meta-schema, use a local-only reference registry, and keep format annotations separate from domain validation.

## 2. Schema module layout

Proposed paths (not created):

| File | Responsibility |
|---|---|
| schemas/ccm/1.0.0/report.schema.json | Canonical COMPLETE/PARTIAL CCM report |
| schemas/ccm/1.0.0/diagnostic.schema.json | FAILED/PARTIAL diagnostics not publishable as CCM |
| schemas/ccm/1.0.0/worker-envelope.schema.json | Per-file parser worker IPC |
| schemas/ccm/1.0.0/execution-receipt.schema.json | Workflow/run/toolchain identity |
| schemas/ccm/1.0.0/test-results.schema.json | Structured unittest results |
| schemas/ccm/1.0.0/sbom.schema.json | CycloneDX 1.6 SBOM envelope or wrapper |
| schemas/ccm/1.0.0/schema-manifest.json | Schema file paths, IDs, versions and SHA-256 hashes |

The canonical report schema should own its reusable $defs where practical. Separate files should be used only for independently versioned artifacts, not to fragment every small object.

## 3. Dialect and identity

Every schema file must declare:
- $schema = https://json-schema.org/draft/2020-12/schema;
- a stable, versioned $id;
- title and description;
- schema version;
- explicit type at root.

Proposed schema IDs:
- urn:mindloom:ccm:1.0.0:report;
- urn:mindloom:ccm:1.0.0:diagnostic;
- urn:mindloom:ccm:1.0.0:worker-envelope;
- urn:mindloom:ccm:1.0.0:execution-receipt;
- urn:mindloom:ccm:1.0.0:test-results.

Use immutable versioned IDs. A breaking schema change creates a new major version/ID. Additive optional fields may increment minor version only when consumers can safely ignore them. Clarifying descriptions without validation change may increment patch version.

The report schema version, extractor grammar version, Python AST contract, JCS implementation and source commit are separate identities.

## 4. Structural schema contents

The report schema should define:
- report identity and status;
- source commit/tree/manifest;
- parser/toolchain identity;
- source files and blob digests;
- AST/scope/binding/candidate records;
- extracted capability declarations;
- router/validator/API/test records;
- proof graph nodes/edges;
- invariants and findings;
- counts and reconciliation;
- digest metadata.

For each object:
- type=object;
- properties explicitly listed;
- required fields explicit;
- additionalProperties=false unless a reviewed extensibility field exists;
- string minLength/maxLength and patterns;
- arrays with minItems/maxItems;
- uniqueItems for primitive ID arrays where appropriate;
- integer minimum/maximum inside safe range;
- enums for statuses and resolution classes;
- const for fixed schema/report identifiers.

Schema validation must reject unknown properties by default. New fields require a schema version update.

## 5. Composition and closed-object strategy

Prefer simple, explicit object schemas over deep allOf/oneOf composition.

- Use $defs and $ref for reusable complete object definitions.
- Use additionalProperties=false on self-contained objects.
- Use unevaluatedProperties=false only when composition genuinely requires properties to be evaluated across multiple subschemas.
- Do not put additionalProperties=false inside independent allOf branches when properties are declared by sibling branches; that pattern can reject valid composed objects.
- Keep status-specific requirements in explicit if/then/else or oneOf variants.
- Use discriminator-like const fields such as report_status and evidence_kind.
- Avoid $dynamicRef/$dynamicAnchor in the first schema version.

For a root report with all fields declared in one properties object, additionalProperties=false is sufficient and simpler. A separate diagnostic schema may model FAILED artifacts.

## 6. COMPLETE/PARTIAL/FAILED schema variants

### 6.1 COMPLETE report
Required:
- report_status=COMPLETE;
- source manifest complete;
- all required files parsed;
- all candidates classified;
- all required records resolved;
- no blocking findings;
- unclassified=0;
- not_evaluated=0;
- schema/semantic/JCS gates pass;
- report digest present.

Some of these are semantic invariants, not merely structural schema checks.

### 6.2 PARTIAL report
Required:
- report_status=PARTIAL;
- source snapshot integrity still valid;
- every unresolved candidate is represented with a finding;
- affected downstream records marked NOT_EVALUATED/UNRESOLVED;
- no false claim of production readiness;
- publishable=false.

### 6.3 FAILED diagnostics
- use diagnostic.schema.json;
- include fatal finding and execution/worker state where available;
- publishable=false;
- do not use the canonical CCM report artifact name.

A schema-valid PARTIAL diagnostic is useful for review but must still fail the required CI gate.

## 7. Local reference registry

Use jsonschema 4.26.0 with Draft202012Validator and a local referencing.Registry.

Recommended:
- load all approved schema files from the pinned repository path;
- validate each schema with Draft202012Validator.check_schema;
- register resources by their immutable $id;
- permit only references to registered schema IDs or local JSON Pointers;
- do not supply an HTTP/HTTPS retrieval handler;
- unknown references fail closed;
- reject schema files whose SHA-256 differs from schema-manifest.json;
- do not fetch meta-schema or $ref resources over the network during CI.

The current referencing.Registry design does not automatically retrieve remote references unless a retrieval function is configured. PR0 should not configure one.

Do not use the deprecated RefResolver API.

## 8. Format annotations vs domain validation

JSON Schema format is annotation by default in jsonschema unless a FormatChecker is explicitly supplied. Enabling broad format checking can introduce optional dependencies.

Initial policy:
- no jsonschema format extras;
- no global FormatChecker;
- use patterns for simple ASCII SHA/ID grammars;
- use semantic validators for date/time, URI, Git path, semantic version, source span and cross-record identifiers;
- if a format checker is later required, register only the specific format and test its dependency/behavior.

A field with format="date-time" is not considered valid merely because the schema declares that format. The semantic validator must verify the actual value.

## 9. Structural vs semantic validation boundary

| Rule | Structural JSON Schema | Semantic validator |
|---|---:|---:|
| report_status is enum | yes | no |
| required field exists | yes | no |
| string length/pattern | yes | optionally recheck |
| count is safe integer | yes | no |
| arrays bounded | yes | no |
| no unknown object property | yes | no |
| IDs unique across records | no | yes |
| referenced record exists | no | yes |
| source span within blob | no | yes |
| source SHA matches bytes | no | yes |
| capability belongs to subject | no | yes |
| router entry references declaration | no | yes |
| validator parity | no | yes |
| graph acyclic | no | yes |
| candidate counts reconcile | no | yes |
| report status derived correctly | partial structural | yes |
| report digest matches canonical bytes | no | yes |
| worker response path/hash matches request | no | yes |
| action/run provenance matches workflow | no | yes |

Schema success must never be described as semantic correctness or independent oracle validation.

## 10. Deterministic error ordering and limits

jsonschema iter_errors is lazy. PR0 must convert validation errors into a stable internal finding format.

For each error record:
- instance JSON Pointer;
- schema JSON Pointer;
- validator keyword;
- stable error code;
- sanitized parameter metadata;
- source schema ID/version.

Ordering:
1. instance pointer;
2. schema pointer;
3. validator keyword;
4. stable code.

Do not use the library's human-readable error message as a stable identifier; wording may change between versions.

Validation errors should be capped. Proposed initial cap:
- collect at most 201 errors;
- report first 200 after deterministic sorting;
- set truncated=true and error_count_at_least=201 if overflow occurs;
- never treat truncated validation as success.

To make collection order deterministic:
- use fixed schema files and schema property order;
- use deterministic normalized object key order before validation;
- preserve array order;
- pin jsonschema version;
- test error ordering across fresh processes.

If validation error overflow occurs, report status is FAILED/PARTIAL according to the artifact type, never COMPLETE.

## 11. Schema and validator versioning

Schema manifest records:
- schema ID;
- schema version;
- dialect;
- path;
- raw SHA-256;
- local reference dependencies;
- validator package/version;
- golden schema fixtures.

Versioning:
- breaking required-field/type/enum changes → major;
- new optional fields or additional accepted enum values → minor only if consumers are forward-compatible;
- descriptions/metadata only → patch;
- never change semantics under the same schema version;
- never silently update schema digest on main without a reviewed commit.

A schema change invalidates structural validation and report digest; source AST/extraction nodes remain source-valid unless the extractor contract also changes.

## 12. Schema test matrix

Positive:
- complete report with every required field;
- partial report with unresolved candidate and source provenance;
- worker envelope with matching path/hash/config;
- receipt with exact runtime/run identity;
- test-results document with all result categories;
- local $ref resolution;
- optional fields omitted;
- status-specific if/then constraints.

Negative:
- unknown property;
- missing required field;
- wrong type;
- unknown status;
- invalid safe integer;
- overlong string;
- invalid SHA pattern;
- wrong schema version;
- wrong $schema dialect;
- missing local $ref;
- remote $ref;
- schema file hash mismatch;
- COMPLETE report with unresolved count;
- PARTIAL report with no finding for unresolved candidate;
- FAILED report presented as canonical CCM;
- validator error overflow;
- unknown format assumed valid.

## 13. Acceptance criteria

- [ ] Every schema declares Draft 2020-12 and immutable $id.
- [ ] Schema manifest hashes every schema file.
- [ ] All schemas pass Draft202012Validator.check_schema.
- [ ] Local Registry resolves only bundled schema resources.
- [ ] Remote retrieval is unavailable.
- [ ] Deprecated RefResolver is not used.
- [ ] Format annotations are not treated as assertions.
- [ ] Structural and semantic validators are separate.
- [ ] COMPLETE/PARTIAL/FAILED variants are unambiguous.
- [ ] Unknown properties are rejected.
- [ ] Error ordering is deterministic.
- [ ] Error cap/truncation cannot pass.
- [ ] Cross-record references/counts/source spans are checked semantically.
- [ ] Schema version and digest are bound into report receipt.

## 14. References

- JSON Schema Draft 2020-12 Core: https://json-schema.org/draft/2020-12/json-schema-core
- jsonschema 4.26.0 validation and Draft202012Validator.check_schema: https://python-jsonschema.readthedocs.io/en/stable/validate/
- jsonschema 4.26.0 referencing.Registry and no automatic remote retrieval: https://python-jsonschema.readthedocs.io/en/v4.26.0/referencing/
- JSON Schema format annotation behavior: https://python-jsonschema.readthedocs.io/en/stable/validate/

## 15. Next batch

**Batch 291 — PR0 Semantic Validator Invariants, Cross-Record Referential Integrity and Status Derivation.**

- Enumerate every semantic invariant for source, candidate, capability, router, validator, API, tests, proof graph and report.
- Define uniqueness keys and reference-integrity checks.
- Specify count reconciliation and status derivation for COMPLETE/PARTIAL/FAILED.
- Define deterministic semantic error aggregation and mutation fixtures.
- Documentation-only; no schemas, parser, validator code, tests or dependencies changed.

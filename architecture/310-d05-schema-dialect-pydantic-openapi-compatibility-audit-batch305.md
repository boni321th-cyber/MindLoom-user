# D-05 Schema Dialect and Validation Compatibility Audit: Pydantic v2, JSON Schema 2020-12 and OpenAPI 3.1.2 — Batch 305

**Document ID:** MINDLOOM-ARCH-310  
**Research batch:** 305  
**Status:** IN_RESEARCH / DRAFT — standards/framework compatibility audit; no dependency or schema changes  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 226, 238, 266, 304, 305 and 307

---

## 1. Executive result

The D-05 standards choice is broadly coherent but not yet an executable compatibility contract.

The current repository:
- declares Python 3.12;
- declares fastapi>=0.115.0 and pydantic>=2.9.0 without upper bounds or an exact lock in requirements.txt;
- creates FastAPI(title="MindLoom API", version="1.2.0") without overriding app.openapi_version;
- has four API Pydantic request models but no capability-specific Pydantic schemas (Batch 302);
- does not currently generate or validate standalone capability JSON Schema artifacts.

Official documentation confirms:
- Pydantic v2 generates JSON Schema Draft 2020-12 and OpenAPI 3.1-compatible schemas through model_json_schema and TypeAdapter.json_schema;
- FastAPI documents its generated OpenAPI version as 3.1.0 by default;
- OpenAPI 3.1.2 Schema Objects are a superset of JSON Schema Draft 2020-12;
- JSON Schema Draft 2020-12 separates format annotation from format assertion; format is not automatically a guaranteed validation assertion;
- Pydantic strict mode reduces coercion, but strict JSON validation can still accept certain JSON representations (for example date strings) that strict Python-object validation rejects.

**D-05 conclusion:** standalone capability schemas can target JSON Schema Draft 2020-12. The API document must reflect the version actually generated and validated by the pinned FastAPI/toolchain. Do not simply change FastAPI's openapi_version string to 3.1.2 and assume the emitted schema has been upgraded. D-05 remains PENDING.

## 2. Repository evidence

Main branch was verified at:
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

| File | Blob SHA | Relevant evidence |
|---|---|---|
| .python-version | e4fba2183587225f216eeada4c78dfab6b2e65f5 | Python version is 3.12 |
| requirements.txt | 90fda6a87ec984f543e9f3d4bb28be4e973110d3 | fastapi>=0.115.0; pydantic>=2.9.0 |
| render.yaml | 02f46afd35cf1c6254127a2d6b5ea41846ce4f02 | Render PYTHON_VERSION=3.12.0; installs requirements.txt |
| api/index.py | c288ab37654eb93cd88c575644b135dcce62fdee | FastAPI app created without openapi_version override; imports BaseModel/Field |

The API application is declared as FastAPI(title="MindLoom API", version="1.2.0"). The version "1.2.0" is the application's API version, not the OpenAPI specification version.

No requirements lock file was identified in the inspected repository root. This statement is limited to the root directory listing at the pinned main commit; it is not a claim that no transitive lock exists in external deployment tooling.

## 3. Pydantic v2 schema generation compatibility

Official Pydantic documentation states that:
- BaseModel.model_json_schema() generates a JSON-schema dictionary for a model;
- TypeAdapter.json_schema() generates a schema for an arbitrary adapted type;
- generated schemas target JSON Schema Draft 2020-12 and OpenAPI 3.1-compatible schema conventions.

The generated schema is a projection, not proof that all runtime semantics are portable to JSON Schema. Pydantic validators, custom Python logic, external reference lookups and runtime-only constraints may not be fully represented in the generated schema.

### 3.1 Input and output schema modes

Pydantic supports separate schema generation modes for validation input and serialization output. MindLoom must not assume one schema is sufficient for both:
- input schema describes accepted request values;
- output schema describes serialized values returned to clients;
- custom serializers and types may make these shapes differ.

For every capability, the report must identify which mode was generated and validate both schemas independently.

### 3.2 TypeAdapter

TypeAdapter can produce schemas and validate non-BaseModel types, unions and structured types. It is useful for shared scalar/collection types, but it does not automatically provide a complete capability contract:
- the capability still needs a named/versioned identity;
- field provenance, units and domain constraints need explicit definitions;
- the input/output envelope and error policy remain application-owned.

### 3.3 Custom validators

Pydantic validators can enforce cross-field/domain constraints at runtime. A generated JSON Schema may not fully encode arbitrary validator code. Therefore:
- schema structural validation and semantic validation are separate layers;
- each semantic validator needs a stable rule ID and test evidence;
- the CCM must reference the semantic validation profile;
- a schema pass must not be reported as domain correctness or independent oracle verification.

## 4. FastAPI/OpenAPI version compatibility

Official FastAPI documentation says FastAPI generates OpenAPI version 3.1.0 by default. The inspected MindLoom app does not override app.openapi_version.

The D-05 owner default specifies OpenAPI 3.1.2. This creates a version declaration mismatch that must be resolved deliberately.

Important distinction:
- OpenAPI 3.1.2 is a published specification version;
- FastAPI's documented default generator output is 3.1.0;
- Pydantic documents generated schemas as compatible with OpenAPI 3.1.0;
- OpenAPI 3.1.2 Schema Objects are a superset of JSON Schema Draft 2020-12.

The fact that the Schema Object is compatible with Draft 2020-12 does not mean FastAPI emits an OpenAPI 3.1.2 document header or that every downstream tool accepts that exact version.

FastAPI documents overriding app.openapi_version as a way to influence the emitted version string and warns that this can be a hack that does not make the generated schema itself different. Therefore, setting app.openapi_version="3.1.2" alone is not an acceptable compatibility proof.

### 4.1 Options

**Option A — FastAPI-generated OpenAPI 3.1.0; standalone capability schemas Draft 2020-12**
- Keep the actual generated API document honest about FastAPI's output.
- Generate standalone capability schemas with explicit Draft 2020-12 $schema.
- Validate interoperability between both representations.
- Revisit 3.1.2 only when the generator/toolchain supports and tests it directly.

**Option B — Upgrade/replace the OpenAPI generation toolchain**
- Pin a compatible FastAPI/Pydantic/toolchain combination.
- Prove it emits a conformant 3.1.2 document without changing only the version string.
- Validate Swagger UI, OpenAPI validators, TypeScript client generation and downstream consumers.

**Option C — Post-process the OpenAPI document**
- Only if the post-processor performs a documented, schema-preserving transformation.
- Verify the final document against the 3.1.2 specification/schema.
- Preserve a reproducible before/after diff and golden document.
- Do not relabel 3.1.0 output as 3.1.2 without conformance evidence.

No option is approved here.

## 5. JSON Schema Draft 2020-12 validation semantics

### 5.1 Meta-schema validation

Every generated standalone schema should:
- declare the exact dialect URI https://json-schema.org/draft/2020-12/schema;
- validate against the official 2020-12 meta-schema;
- resolve all local/external references deterministically;
- reject unresolved references and unknown required vocabularies;
- be checked by a pinned validator implementation and version.

A meta-schema pass proves that the schema document conforms structurally to the dialect. It does not prove that the schema accurately describes a handler or that the handler is correct.

### 5.2 Format annotation versus assertion

Draft 2020-12 separates:
- format-annotation vocabulary;
- format-assertion vocabulary.

Under the default meta-schema, format is annotation-oriented. A validator may collect format values without rejecting an invalid date/time/URI. Format assertion requires explicit vocabulary/implementation support.

Therefore:
- do not assume "format": "date-time" alone enforces valid date-time values;
- explicitly choose the format assertion policy and validator support;
- use application-level validation for units, coordinate ranges, physical constraints and domain semantics;
- include positive and negative format test vectors.

### 5.3 Type constraints

JSON Schema keywords are type-applicable; format and pattern do not implicitly require the expected type. A schema must explicitly specify type alongside pattern/format where necessary.

### 5.4 Numeric semantics

JSON Schema operates over JSON numbers; Python int/float/Decimal behavior and JavaScript number precision are not identical. MindLoom must define:
- integer versus real/decimal/rational fields;
- maximum magnitude and precision;
- safe serialization rules for exact quantities;
- tolerance/rounding policy;
- whether decimal quantities are encoded as JSON strings or numbers;
- cross-language handling of large integers and IEEE-754 limits.

Do not assume a Python Decimal field and its generated schema guarantee exact arithmetic in JavaScript clients.

## 6. Pydantic strictness and JSON/Python input boundary

Pydantic defaults to coercion in many cases. Strict mode reduces coercion but is not a universal "JSON bytes are now strict" guarantee.

Official Pydantic documentation specifically notes that strict mode can be looser for JSON input than for Python-object input. For example, a date string may be accepted by strict JSON validation while the same string is rejected by strict Python-object validation.

MindLoom therefore needs an explicit validation path:
1. cap raw request bytes before JSON parsing;
2. decode UTF-8 and reject malformed input;
3. reject duplicate object keys and non-finite numeric tokens at the raw JSON layer;
4. parse JSON with a pinned parser policy;
5. validate the resulting data using the selected Pydantic entry point;
6. record strict/lax policy and schema version;
7. run domain semantic validators;
8. bind validated input digest to the execution receipt.

Do not assume FastAPI's normal request parsing path is equivalent to Pydantic model_validate_json. The actual request path and custom decoder must be tested.

## 7. Existing API models and strictness

The four existing API request models in api/index.py are:
- LessonRequest;
- LessonVoiceRequest;
- AssessmentGenerateRequest;
- AssessmentSubmitRequest.

They use BaseModel and Field constraints, but the inspected declarations do not define a model_config with strict=True or extra="forbid".

This means the current API request models are not evidence that MindLoom already has a strict capability schema policy. They are transport models with selected field constraints.

Before changing their strictness, test compatibility:
- strings versus numeric JSON values;
- bool versus int/float;
- unknown extra keys;
- missing versus null fields;
- Unicode and normalization;
- date/time/UUID representations;
- nested object/list sizes;
- duplicate keys and non-finite JSON numbers.

A strictness change can reject inputs that the existing application currently coerces; it must be rolled out separately from capability model introduction.

## 8. Proposed compatibility matrix

| Layer | Target | Must prove |
|---|---|---|
| Python runtime | CPython 3.12.x | exact patch/toolchain recorded |
| Pydantic | pinned v2 release | input/output schema generation and validation behavior |
| FastAPI | pinned release | actual emitted OpenAPI version and schema |
| Standalone schema | JSON Schema Draft 2020-12 | meta-schema validation and reference resolution |
| API document | actual supported OAS version | OpenAPI conformance and consumer compatibility |
| Format validation | explicit annotation/assertion policy | invalid/valid vectors for each used format |
| TypeScript | pinned generator/runtime | numeric precision, nullable/optional and union compatibility |
| Semantic validators | versioned rule IDs | negative/positive tests and oracle evidence |
| Canonical digest | RFC 8785 JCS + SHA-256 | cross-language golden byte/digest equality |
| Dependency reproducibility | exact lock or hash-locked requirements | repeatable environment and upgrade review |

## 9. D-05 decision options and recommendation

The existing owner default can be retained for standalone capability schemas: JSON Schema Draft 2020-12.

For the API document, the technical recommendation is:
- initially accept FastAPI's actual generated OpenAPI 3.1.0 output if that remains the pinned framework behavior;
- do not falsely claim 3.1.2 by changing only the version string;
- revisit OAS 3.1.2 after an actual generator/validator/client compatibility test;
- keep the standalone capability schema dialect at Draft 2020-12 regardless of the API document patch version.

This is a technical recommendation, not an owner-approved change to D-05.

## 10. Required evidence before D-05 approval

1. Exact Python/FastAPI/Pydantic/Starlette versions and lock strategy.
2. Generated OpenAPI document from the pinned app and its declared version.
3. Standalone capability schema examples for both pilot capabilities.
4. Draft 2020-12 meta-schema validation receipts.
5. OpenAPI document validation receipts against the selected OAS version.
6. Input-mode and serialization-mode schema comparisons.
7. Format annotation/assertion policy and negative test vectors.
8. Strict JSON versus strict Python validation behavior matrix.
9. Duplicate-key/non-finite/invalid UTF-8/oversize ingress tests.
10. TypeScript client generation and runtime parity.
11. JCS golden vectors across Python and TypeScript.
12. Explicit semantic validator inventory for constraints that schemas cannot express.

## 11. Findings

- SCH001 — requirements.txt uses lower-bound FastAPI/Pydantic dependencies, not exact pins.
- SCH002 — FastAPI app has no explicit OpenAPI version override; official FastAPI default is 3.1.0.
- SCH003 — D-05 recommends OAS 3.1.2, which does not match the documented default generator output.
- SCH004 — Pydantic v2 generates Draft 2020-12/OpenAPI 3.1-compatible schemas, but this does not prove full OAS 3.1.2 toolchain conformance.
- SCH005 — JSON Schema format defaults to annotation semantics unless format assertion is explicitly selected and supported.
- SCH006 — Pydantic strict mode differs between JSON input and Python-object validation for some types.
- SCH007 — existing API BaseModels do not explicitly set strict=True or extra="forbid".
- SCH008 — no capability schema artifacts or capability-specific Pydantic models currently exist (Batch 302).
- SCH009 — Pydantic custom validators and domain rules require separate semantic evidence beyond generated structural schemas.
- SCH010 — exact dependency lock and cross-language schema/digest compatibility remain unproven.

## 12. References

- Pydantic JSON Schema generation: https://pydantic.dev/docs/validation/latest/concepts/json_schema/
- Pydantic strict mode: https://pydantic.dev/docs/validation/latest/concepts/strict_mode/
- Pydantic migration notes for JSON Schema generation: https://github.com/pydantic/pydantic/blob/main/docs/migration.md
- FastAPI OpenAPI version behavior: https://fastapi.tiangolo.com/reference/fastapi/
- FastAPI OpenAPI extension behavior: https://fastapi.tiangolo.com/how-to/extending-openapi/
- OpenAPI 3.1.2 specification: https://spec.openapis.org/oas/v3.1.2.html
- JSON Schema specification index: https://json-schema.org/specification
- JSON Schema 2020-12 validation vocabulary: https://json-schema.org/draft/2020-12/json-schema-validation
- JSON Schema 2020-12 release notes: https://json-schema.org/draft/2020-12/release-notes

## 13. Current status

- D-05: PENDING — standards direction plausible; FastAPI/OpenAPI emitted-version compatibility unresolved.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No dependency, schema, model, tests, CI, API, source, merge or deployment changes.

## 14. Next batch

**Batch 306 — D-06 Canonical Digest Audit: RFC 8785 JCS, Python json.dumps and Cross-Language Numeric Semantics.**

- Compare current capability_catalog digest behavior with RFC 8785 requirements.
- Identify canonicalization hazards for Unicode, number serialization, key ordering, duplicate keys and arrays.
- Define the exact digest input projection and domain separation required for Python/TypeScript parity.
- Documentation-only; no serializer, package, tests, schema or source changes.

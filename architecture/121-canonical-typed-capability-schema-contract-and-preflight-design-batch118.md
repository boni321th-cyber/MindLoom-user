# 121 — Canonical Typed Capability Schema Contract & Admission Preflight Design

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 118 — Typed capability contract and preflight boundary  
**Document ID:** MINDLOOM-TYPED-CAPABILITY-CONTRACT-121  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded contract proposal; no implementation authorized  
**Parents:** 117, 118, 119, 120 and the existing Runtime Execution Contract  
**Scope:** define a single typed input/output contract for all 58 capabilities, resolve current field-name/required-field contradictions, and specify the validation order from raw HTTP bytes to handler invocation.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

The current repository already has three different contract layers, but none is a complete typed schema authority:

1. `CapabilitySpec` declares only `required_fields: tuple[str, ...]`.
2. `EngineCapability` declares `input_fields` and `output_fields`, also only names.
3. `capability_catalog.py` emits an object schema with `field_types: "not_declared"` and output `type: "not_declared"` for subject capabilities.

The runtime checks that required keys exist, then calls the handler. It does not centrally validate field types, nested shapes, numeric ranges, nullability, cross-field constraints, units, output structure, or unknown keys.

**Critical result:** registration metadata is not a typed contract. A manifest with `required_fields` cannot safely generate API schemas, router payloads, runtime admission or output validation.

This batch proposes CapabilitySpec + referenced Pydantic v2 input/output model classes as the canonical source. CapabilityCatalog serializes those declarations/models into the versioned CCM manifest and JSON Schema 2020-12 projections. Handler-level validation remains defense in depth. It does not propose hand-writing 58 duplicate validators or duplicating the 31 shared helper implementations.

## 1. Direct source audit: exact gaps in current code

### 1.1 CapabilitySpec

Source:
- `src/engines/demand_driven_subject_engine.py`
- `src/engines/capability_catalog.py`

Confirmed:
- `CapabilitySpec` fields are capability_id, description, loader, required_fields, version.
- `declare_capability` validates the declaration structure, not payload semantics.
- `execute` checks only whether each required key is present.
- Unknown keys are passed through.
- A present key with `None`, wrong type, bool-as-number or excessive magnitude reaches the handler.
- Output validation checks only that the handler returned a dict with boolean `ok`.
- `capability_catalog` explicitly publishes `field_types: "not_declared"`.

### 1.2 Shared EngineRegistry

Source: `src/engines/engine_registry.py`

Confirmed:
- `EngineCapability` stores input_fields and output_fields as tuples of strings.
- `execute` checks input key presence only.
- Unknown fields pass through.
- Handler output is accepted if it is a dict containing `ok`; the value is coerced with `bool()`.
- The registry does not enforce declared output_fields against the returned object.

### 1.3 Consequence

The current system has three non-equivalent notions:
- required field exists;
- field is valid for the handler;
- field is valid according to a published schema.

Only the first is centrally checked. The second is distributed across handlers. The third is not implemented.

The new schema contract must make these separate checks explicit and observable.

---

## 2. Source-confirmed contract mismatches

These mismatches must be resolved before schema generation. Do not silently rename request fields in a schema generator.

| Capability | Declaration/source evidence | Conflict | Required resolution |
|---|---|---|---|
| economics:price_elasticity | Current handler reads `quantity_initial`, `quantity_final`, `price_initial`, `price_final` | Some earlier research matrix labels the same fields as `initial_price`, `final_price`, `initial_quantity`, `final_quantity` | Use handler keys as current wire-contract evidence; mark old aliases deprecated only after route/client search |
| computer_science:python_static_analysis | CapabilitySpec requires `code`; handler reads `code` | Earlier matrix calls the field `source_code` | Canonical key is `code`; do not invent `source_code` |
| physics:projectile_motion | CapabilitySpec requires `speed_m_s`, `angle_deg`; handler additionally accepts `gravity_m_s2` default 9.80665 and `initial_height_m` default 0 | Required-only manifest omits optional values/default semantics | Declare 2 required + 2 optional, with explicit default provenance and model assumptions |
| physics:work_and_energy | CapabilitySpec requires `force_n`, `displacement_m`, `mass_kg`, `speed_m_s`; handler also accepts `angle_deg` default 0 | Required-only manifest omits optional angle/default | Declare angle optional with explicit default and sign/domain policy |
| electronics:ohms_law | CapabilitySpec lists all three fields as required; handler requires exactly two non-null values | Required-field check conflicts with two-of-three semantics | Use an explicit tagged union/oneOf contract for the three valid pairs; do not model all three as required |
| statistics:probability_distribution | CapabilitySpec requires `distribution`, `parameters`, `operation` | Handler has operation default in its function body, but declaration makes it required | Resolve by inspecting all call paths and intended API contract; do not assume a default while registry rejects omission |
| statistics:hypothesis_test | CapabilitySpec requires only `test` | Handler has many test-dependent fields and nested group/table shapes | Use discriminated union per test type; a generic `dict` is not an adequate schema |
| statistics:one_sample_t_test | CapabilitySpec requires values/population_mean | optional alternative/confidence_level have defaults | Explicitly declare optional fields, allowed enum and range |
| music:midi_pitch_frequency | CapabilitySpec requires midi_note; handler accepts `concert_a_hz` default 440 | Earlier matrix uses `tuning_hz` | Current handler key is `concert_a_hz`; avoid an undocumented alias |

**Important:** These are source-snapshot findings on the architecture branch. A pre-implementation reconciliation must re-fetch the exact main commit and compare route callers, tests, UI payloads and any deployed API contract. The docs branch alone is not permission to alter production clients.

---

## 3. Canonical Capability Contract Manifest (CCM)

One manifest record per capability. The manifest is declarative metadata; it must not embed Python callable objects, runtime state, secrets or arbitrary executable expressions.

### 3.1 Identity and compatibility

Required fields:
- `manifest_schema_version`;
- `manifest_version`;
- `capability_id` (namespaced, e.g. `physics:linear_kinematics`);
- `subject_id`;
- `capability_version`;
- `contract_version`;
- `input_schema_id` and version;
- `output_schema_id` and version;
- `adapter_id`, implementation reference and adapter version;
- source commit and handler digest;
- `deprecated_input_aliases` with removal policy, if any.

Capability identity, schema identity and implementation identity are separate. A handler code change can invalidate oracle/resource evidence even if the public schema did not change.

### 3.2 Field metadata projection (not a second schema class)

The following is the conceptual metadata visible in the Pydantic model and its generated JSON Schema. Do not create a separate hand-maintained FieldContract dataclass or parallel JSON field registry; documents 26 and 40 select Pydantic model classes referenced by CapabilitySpec as the canonical typed schema source.

Each field definition must state:
- field name and JSON type;
- required / optional;
- nullable / non-nullable;
- default state: none / server_default / user_default / derived;
- default value and default-policy version when present;
- enum / literal / discriminator;
- min/max length, item count, numeric range and exclusive/inclusive semantics;
- integer bit/digit budget where relevant;
- unit ID, dimension and semantic quantity kind where relevant;
- locale/script profile where relevant;
- normalization policy (none / narrow / canonical token only);
- accepted aliases and their lifecycle;
- sensitive-data classification and persistence policy;
- validation rule IDs and error code mapping.

A default is not a hidden convenience. It is a semantic input and must be echoed in the result's assumptions/provenance when it affects a calculation.

### 3.3 Object and cross-field contract

The schema must support:
- nested objects with explicit properties;
- arrays with item schema and aggregate maximum;
- discriminated unions;
- oneOf/anyOf where alternatives are genuinely mutually exclusive;
- cross-field invariants (e.g. exactly two of three electrical values);
- dimension compatibility;
- dependent required fields;
- conditional ranges;
- output size/item bounds;
- unknown-field policy.

No free-form `dict[str, Any]` is permitted for a public capability input unless a separately bounded, typed sub-schema defines the dictionary keys and values.

### 3.4 Correctness and execution metadata

Keep these distinct from structural schema:
- `validation_profile_id`;
- `oracle_profile_id`;
- dependency requirements and adapter readiness;
- input complexity policy;
- output-byte policy;
- resource profile ID;
- execution class and target;
- timeout/cancellation policy;
- production admission state.

A valid JSON object is not necessarily correct, safe to execute, independently verified or resource-admitted.

---

## 4. Schema projection and validation technology

### 4.1 Canonical source: CapabilitySpec + Pydantic v2 models

Follow the already-established decisions in documents 24, 26 and 40: CapabilitySpec owns capability identity/metadata and references reviewed Pydantic v2 input/output model classes. Those Pydantic classes are the canonical typed schema source. CapabilityCatalog serializes the CCM manifest and publishes JSON Schema Draft 2020-12 projections using the models' schema export.

JSON Schema is the language-neutral projection, not a second editable source of truth. Do not hand-author a parallel JSON Schema registry and then generate Pydantic models from it. Every non-structural invariant must have a stable rule ID and an executable Pydantic/code-owned validator mapping.

References:
- JSON Schema 2020-12 Core: https://json-schema.org/draft/2020-12/json-schema-core
- JSON Schema object/unknown-property semantics: https://json-schema.org/understanding-json-schema/reference/object
- Pydantic v2 strict mode: https://docs.pydantic.dev/2.9/concepts/strict_mode/
- Pydantic v2 model config: https://docs.pydantic.dev/2.9/concepts/config/

### 4.2 Strictness

For engine-bound numeric data:
- reject bool where a numeric measurement is expected;
- reject numeric strings at the engine boundary;
- reject NaN and infinities;
- do not silently coerce float to integer;
- do not silently truncate decimals to integer;
- reject unknown fields unless the schema explicitly defines an extension object;
- distinguish missing from null;
- distinguish omitted optional from explicit null;
- enforce cross-field constraints after individual field checks.

Pydantic strict mode reduces coercion, but its JSON and Python validation paths have different conversion rules for some types. Therefore the exact entry path must be fixed and tested. Do not assume `strict=True` alone proves every JSON numeric token is preserved exactly.

### 4.3 Exact numeric intent

JSON numbers are not sufficient to preserve the learner's original numeric spelling (trailing zeros, Bengali digits, exponent style, Unicode minus). For calculations requiring source-precision evidence:
- keep the raw learner lexeme in the separate QuantityEvidence receipt;
- parse exact decimal/rational intent in the deterministic quantity pipeline;
- validate the normalized engine payload against the capability schema;
- only then convert to the handler's approved runtime numeric type.

Do not replace source lexeme provenance with a float's string representation.

### 4.4 Unknown properties

Set the object contract to reject unknown fields. In JSON Schema 2020-12, use `unevaluatedProperties: false` or `additionalProperties: false` according to composition structure. Test composed schemas: an over-broad additionalProperties rule can reject legitimate fields introduced by a branch, while an omitted closure can accidentally permit extras.

### 4.5 Schema compatibility

A change is:
- **breaking:** required field added; field type narrowed; unit meaning changed; nullability removed; enum value removed; numeric bound tightened below previously accepted values; output field removed/renamed or meaning changed.
- **potentially breaking:** default changed; normalization changed; rounding/precision policy changed; optional field made required; error/status semantics changed.
- **usually additive:** new optional output field only if consumers tolerate unknown outputs; new optional input field only if default/absence semantics are defined and no old client can be misrouted.

Use explicit major/minor/patch contract versions. Never infer compatibility from a Python class name.

---

## 5. Runtime preflight: raw bytes to handler

The schema validator runs too late to protect raw request parsing unless the transport boundary has already bounded bytes and parser behavior.

### Stage 0 — transport envelope
- enforce raw request-body byte limit before full JSON materialization;
- enforce content type and supported encoding;
- reject oversized declared Content-Length early, but count actual received bytes too;
- apply route-specific body caps for small calculations vs document/audio uploads;
- bound decompression expansion if compressed bodies are accepted.

Starlette's documented RequestBodyLimitMiddleware counts actual body bytes and can reject before/while consuming the request. Do not assume a Pydantic field max length protects the raw HTTP body.

Reference: https://www.starlette.io/middleware/#requestbodylimitmiddleware

### Stage 1 — strict JSON parse
Python 3.12's standard JSON decoder:
- accepts NaN, Infinity and -Infinity by default despite these not being valid JSON numbers;
- exposes parse_constant to reject them;
- exposes object_pairs_hook, which can be used to detect duplicate keys;
- exposes parse_int/parse_float hooks for bounded/exact number parsing.

Required parser policy:
- reject duplicate object keys (never silently use first/last);
- reject NaN/Infinity/-Infinity;
- bound integer digit count before constructing arbitrarily large Python integers;
- bound numeric token length/exponent before Decimal/Fraction creation;
- reject malformed UTF-8;
- define nesting-depth and total-node limits before expensive recursive validation.

Reference: https://docs.python.org/3.12/library/json.html

### Stage 2 — envelope and identity
Validate:
- request ID and idempotency key format/length;
- manifest version/digest;
- namespaced capability ID;
- subject ownership;
- schema version;
- caller authorization receipt;
- route mode and explicit subject constraints.

A client cannot set its own admission state, execution class, resource budget or oracle status.

### Stage 3 — schema validation
- select the exact schema by manifest version and capability ID;
- validate required/optional/null semantics;
- validate nested array/object structure;
- reject unknown fields;
- enforce per-field bounds;
- enforce aggregate counts and cross-field invariants;
- return stable field-path error codes, not raw exception strings.

### Stage 4 — semantic normalization
- validate unit ID and dimension;
- validate quantity role and sign/axis semantics;
- normalize only according to approved locale policy;
- apply exact conversion only through versioned rules;
- preserve original source evidence;
- create the server-owned normalized payload.

### Stage 5 — resource admission
- estimate cost from measured profile ID, not model-generated estimates;
- reserve bounded worker capacity;
- enforce input/output byte caps and aggregate item caps;
- verify dependency readiness on the selected execution target;
- select only an admitted execution class;
- reject if budget cannot be reserved.

### Stage 6 — handler invocation
Only a validated, normalized, authorized and admitted payload can reach the handler. Handler checks remain in place as defense in depth.

### Stage 7 — output validation
- require an explicit output schema;
- reject extra output fields unless schema permits;
- validate type/range/nullability/enum;
- enforce output byte and collection limits before persistence/response;
- verify mathematical/domain invariants with the assigned oracle/validation profile;
- attach provenance, assumptions and limitation IDs.

### Stage 8 — learner release
Release policy evaluates independent dimensions: execution, schema, internal checks, oracle, dependency, resource, source support and teaching quality. No single `ok: true` is sufficient.

---

## 6. Direct 27 capability schema inventory

This is the source-grounded inventory of required field names from current engine declarations. It is not yet the final per-field type/range schema. The latter must be generated only after the source mismatches in §2 and the remaining field semantics are reconciled.

| Subject | Capability | Declared required keys | Schema-specific condition |
|---|---|---|---|
| astronomy | kepler_orbital_period | semi_major_axis_au, central_mass_solar | positive finite; no approved magnitude bounds |
| bangla | text_profile | text | non-empty; <=20,000 chars |
| biology | dna_sequence_analysis | sequence | normalize whitespace/U→T; alphabet A/C/G/T/N; <=2,000,000 chars |
| chemistry | molecule_analysis | smiles | <=10,000 chars; post-parse graph limits not declared |
| chemistry | reaction_balance | reactants, products | 1–24 total species; formula validation must be common across solver paths |
| chemistry | chemical_equilibrium | temperature_k, pressure_atm, composition | positive finite T/P; mechanism optional/default semantics need full source schema; composition cap missing |
| computer_science | python_static_analysis | code | <=100,000 chars; <=20,000 AST nodes; AST depth/output findings require additional bounds |
| economics | market_equilibrium | demand_intercept, demand_slope, supply_intercept, supply_slope | finite; demand slope >0, supply slope >=0; magnitude limits missing |
| economics | price_elasticity | quantity_initial, quantity_final, price_initial, price_final | positive finite; prices differ; names conflict with older matrix |
| electronics | ohms_law | voltage_v, current_a, resistance_ohm | exactly two non-null values; oneOf/tagged-union needed |
| english | text_profile | text | non-empty; <=20,000 chars; spaCy model must not be request-selected |
| geography | great_circle_distance | lat1, lon1, lat2, lon2 | finite; latitude [-90,90], longitude [-180,180] |
| geography | spherical_polygon_area | coordinates | 3–10,000 coordinate pairs; geometry semantics incomplete |
| ict | base_conversion | value, source_base, target_base | value <=4,096 chars; bases 2/8/10/16; digit grammar |
| ict | truth_table | operator | allowlist AND/OR/NOT/XOR/NAND/NOR/XNOR |
| ict | boolean_expression_truth_table | expression | <=160 chars; <=128 AST nodes; 1–8 single-letter variables |
| mathematics | linear_equation | equation | <=160 chars; <=128 AST nodes; degree <=4; literal magnitude <=1e9 |
| music | midi_pitch_frequency | midi_note | integer 0–127; optional concert_a_hz default 440; derived frequency finite check needed |
| physics | projectile_motion | speed_m_s, angle_deg | optional gravity_m_s2=9.80665 and initial_height_m=0; angle [0,90] |
| physics | linear_kinematics | initial_velocity_m_s, acceleration_m_s2, time_s | finite; time >=0; practical magnitude limits not approved |
| physics | work_and_energy | force_n, displacement_m, mass_kg, speed_m_s | optional angle_deg=0; finite; displacement>=0, mass>0, speed>=0 |
| statistics | descriptive_statistics | values | 1–100,000 finite numeric values; output modes may amplify |
| statistics | frequency_table | values | 1–100,000 finite numeric values; up to 100,000 output rows |
| statistics | pearson_correlation | x, y | each 2–100,000; equal length; non-constant |
| statistics | probability_distribution | distribution, parameters, operation | 16-name allowlist; operation default/declaration mismatch |
| statistics | hypothesis_test | test | discriminated union required; aggregate group limit missing |
| statistics | one_sample_t_test | values, population_mean | 2–100,000; optional alternative/confidence_level |

The shared 31 capabilities require Pydantic input/output models referenced by their existing wrapper CapabilitySpec entries, based on the 119 source audit. Do not collapse the two inventories into one generic schema or clone the shared functions into subject-specific implementations.

---

## 7. Shared 31 capability schema strategy

The 31 helpers should each receive an explicit input/output schema reference, but implementation logic remains in the shared module.

Schema families can reuse typed building blocks:
- finite scalar;
- bounded integer;
- bounded text;
- ISO date;
- bounded list;
- bounded rectangular matrix;
- category-count map;
- party allocation list;
- color hex;
- structural text section;
- bounded session record;
- engineering quantity with unit metadata;
- finance decimal/currency/period value.

Reuse a field schema only when the semantics are genuinely identical. A field named `value` in two domains is not proof of shared meaning.

Critical capability-specific schemas:
- categorical_crosstab: sparse output or product-of-cardinalities guard before allocation;
- cronbach_alpha: matrix rows × columns aggregate cap and output schema;
- dhondt_seat_allocation: integer bit-length, tie policy and output row cap;
- financial_ratios/DCF: currency/period metadata and decimal policy;
- engineering helpers: typed units and conversion provenance;
- chronology_audit: date parsing and bounded complexity;
- legal_citation_completeness/IRAC/argument_structure: structural-only validation labels, never factual correctness.

---

## 8. Output schemas are mandatory, not optional metadata

Every output schema must declare:
- success vs failure variants;
- required fields per variant;
- exact JSON types;
- nullable fields;
- allowed enums;
- numeric finite/range requirements;
- nested array/object limits;
- output byte cap;
- truncation semantics;
- provenance/assumptions/limitations;
- validation profile linkage.

The current EngineRegistry's `output_fields` are not an output validator. The current DemandDrivenSubjectEngine's `ok` check is not an output schema.

Do not require all success outputs to share one flat shape. Use capability-specific success models plus a common outer execution envelope. Failure outputs should use stable codes and bounded safe detail, not raw exception messages.

---

## 9. Canonical error model

Suggested stable categories:
- TRANSPORT_BODY_TOO_LARGE;
- INVALID_CONTENT_TYPE;
- INVALID_UTF8;
- INVALID_JSON;
- DUPLICATE_JSON_KEY;
- NONSTANDARD_JSON_NUMBER;
- JSON_NESTING_LIMIT;
- JSON_NODE_LIMIT;
- UNKNOWN_CAPABILITY;
- SUBJECT_CAPABILITY_MISMATCH;
- STALE_MANIFEST;
- SCHEMA_VERSION_UNSUPPORTED;
- MISSING_FIELD;
- NULL_NOT_ALLOWED;
- UNKNOWN_FIELD;
- TYPE_MISMATCH;
- VALUE_OUT_OF_RANGE;
- AGGREGATE_LIMIT_EXCEEDED;
- UNIT_UNSUPPORTED;
- DIMENSION_MISMATCH;
- SEMANTIC_AMBIGUITY;
- DEPENDENCY_UNAVAILABLE;
- RESOURCE_BUDGET_UNAVAILABLE;
- OUTPUT_SCHEMA_INVALID;
- OUTPUT_TOO_LARGE;
- ORACLE_FAILED;
- EXECUTION_TIMEOUT;
- EXECUTION_CANCELLED.

Each error carries:
- code;
- capability_id;
- schema_version;
- field_path (if applicable);
- safe learner-facing message ID;
- retryable boolean;
- correlation/run ID.

Never expose arbitrary exception text, filesystem path, model path, SQL detail, package internals or stack traces to the learner.

---

## 10. Schema and manifest integrity

The CCM digest must cover:
- manifest schema version;
- capability identity/version;
- input/output schema IDs and versions;
- field definitions and constraints;
- default and alias policies;
- adapter identity/version/source digest;
- validation/oracle profile references;
- resource profile ID and admission policy version.

It must exclude:
- generated timestamp;
- runtime counters;
- secrets;
- environment-specific access tokens;
- mutable status values that do not belong to the immutable contract.

Canonicalization must be formally specified. RFC 8785 JCS is a candidate for JSON hashing/signing, but its IEEE-754 number serialization rules mean exact decimal/rational quantities should be represented as strings or structured numerator/denominator values in the manifest. Do not hash Python `json.dumps(sort_keys=True)` and assume it is cross-language RFC 8785.

Reference: https://www.rfc-editor.org/rfc/rfc8785.html

Any schema, adapter or semantic rule change invalidates dependent route/oracle/resource evidence as defined by the evidence dependency graph.

---

## 11. Required generated artifacts and CI gates

From one CCM, generate:
1. JSON Schema files for all 58 inputs and outputs.
2. Pydantic v2 runtime validators or TypeAdapters.
3. OpenAPI route schemas where applicable.
4. QuestionRouter allowlist/intent metadata.
5. TaskPlanner input validation and capability eligibility.
6. EngineOutputValidator dispatch table.
7. test-reference coverage map.
8. oracle profile coverage map.
9. dependency readiness inventory.
10. resource/admission report.
11. compatibility diff between manifest versions.

CI gates:
- every registered callable has exactly one namespaced manifest entry;
- no manifest entry points to a missing implementation;
- no manifest field is absent from the source adapter contract without an explicit adapter mapping;
- no required field conflicts with optional/null/default policy;
- all public input schemas reject unknown fields;
- all schema references resolve;
- output schema validates actual fixtures;
- generated artifacts are deterministic;
- manifest digest stable across clean builds;
- route, planner and validator consume the same manifest digest;
- schema-only changes do not accidentally mark oracle/resource evidence current;
- code/adapter changes invalidate stale evidence;
- tests cover positive, negative, boundary, null, unknown-key, aggregate and output-amplification cases.

A passing schema CI does not prove independent numerical correctness or production resource readiness.

---

## 12. Safe staged implementation order (not approved)

1. **Report-only:** extend current CapabilitySpec declarations and Pydantic model references; CapabilityCatalog serializes candidate CCM, with no routing changes.
2. **Source reconciliation:** resolve §2 mismatches against main, callers, tests and API clients.
3. **Schema pilot:** define one low-risk direct capability and one second direct capability as separate Pydantic model pilots.
4. **Shadow validation:** validate copies of existing requests without changing handler payloads or learner output; log only privacy-minimized error codes.
5. **Contract migration:** add Pydantic input/output models for all direct and shared capabilities.
6. **Generated routing:** switch router/planner/validator to CapabilityCatalog projections only after parity tests.
7. **Cohort admission:** enable capabilities individually after independent oracle, dependency and resource gates.
8. **Legacy removal:** remove duplicate handwritten lists only after production parity and rollback window.

Do not implement 58 schemas in one uncontrolled migration. Do not modify the canonical CapabilitySpec constructor until the constructor compatibility audit and manifest consumers are reconciled.

---

## 13. Open decisions and evidence gaps

- CCM-D23: RESOLVED — JSON Schema 2020-12 is the generated language-neutral projection; CapabilitySpec + referenced Pydantic v2 models remain canonical source.
- CCM-D24: strict unknown-field policy and compatibility window for legacy clients.
- CCM-D25: raw JSON duplicate-key/nonstandard-number rejection boundary.
- CCM-D26: schema and manifest digest canonicalization policy (RFC 8785 or equivalent proven cross-language canonical form).
- CCM-D27: whether exact numeric source lexemes are required for every quantitative capability or only selected high-risk domains.
- CCM-D28: whether capability-specific HTTP body limits are configured at application, router or route boundary.
- Exact current main commit and route/client payload parity still require a fresh main-branch audit.
- No schema validator was generated or run in this batch.
- No CPU/RSS/latency budget was assigned.
- No independent oracle was implemented.
- No capability was production-admitted.

## 14. Exit state

| Area | Status |
|---|---|
| Current declaration/runtime gap | SOURCE_CONFIRMED |
| Typed schema design | PROPOSED |
| 27 direct required-key crosswalk | SOURCE_CONFIRMED, with known mismatch rows |
| 31 shared schema strategy | DESIGN ONLY |
| Output schema coverage | NOT ESTABLISHED |
| Raw request byte/JSON parser policy | DESIGN ONLY; route integration not audited |
| CCM generator | NOT IMPLEMENTED |
| Generated Pydantic validators | NOT IMPLEMENTED |
| Generated JSON Schema | NOT GENERATED |
| CI contract tests | NOT RUN |
| Independent correctness | NOT ESTABLISHED |
| Resource benchmarks | NOT RUN |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. The next evidence task is a main-branch route/client compatibility audit and a two-capability schema pilot design. No implementation or production change is authorized by this document.

---

## References

1. Python 3.12 JSON decoder behavior: https://docs.python.org/3.12/library/json.html
2. Pydantic 2.9 strict mode: https://docs.pydantic.dev/2.9/concepts/strict_mode/
3. Pydantic 2.9 model config: https://docs.pydantic.dev/2.9/concepts/config/
4. JSON Schema Draft 2020-12 Core: https://json-schema.org/draft/2020-12/json-schema-core
5. Starlette request body limits: https://www.starlette.io/middleware/#requestbodylimitmiddleware
6. RFC 8785 JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
7. MindLoom current source files: capability_catalog.py, demand_driven_subject_engine.py, engine_registry.py, physics_engine.py, economics_engine.py, electronics_engine.py, statistics_engine.py, chemistry_engine.py, ict_engine.py, mathematics_engine.py, computer_science_engine.py, python_static_analysis.py, geography_engine.py, music_engine.py, biology_engine.py, english_engine.py, bangla_engine.py, astronomy_engine.py.


---

## Canonical-source consistency correction

This document's earlier wording treated JSON Schema 2020-12 as the canonical source and suggested generating Pydantic validators from it. That is superseded by documents 26 and 40. The canonical source is CapabilitySpec + referenced Pydantic v2 model classes; JSON Schema/CCM are generated projections. The field descriptor in §3.2 is explanatory metadata only, not a second class/registry. The linear kinematics output uses document 40's canonical `formula_ids` and `assumption_id`, not free-form `equations`/`assumption` fields.

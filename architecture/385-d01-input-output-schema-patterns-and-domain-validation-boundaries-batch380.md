# D-01 Input/Output Schema Design Patterns and Domain-Specific Validation Boundaries — Batch 380

**Document ID:** MINDLOOM-ARCH-385  
**Research batch:** 380  
**Status:** IN_RESEARCH / DRAFT — schema architecture research only; no model code or owner decision  
**Application source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 207, 231, 238, 266, 327, 384

---

## 1. Executive result

D-01 remains PENDING. This batch designs model patterns for the 58 subject capabilities and three shared tools without generating or implementing any model.

The governing separation is:

1. **Transport boundary:** raw request bytes, JSON parsing, duplicate-key/non-finite rejection and request limits (D-07).
2. **Structural input model:** exact field types, required/optional/null/default semantics, cardinality and extra-field policy.
3. **Semantic/domain validation:** units, cross-field rules, grammar, physical/statistical assumptions and domain bounds that a structural schema cannot fully express.
4. **Policy/resource admission:** route disposition, authorization, risk and measured execution budget (D-09/D-11).
5. **Handler execution:** only after input and admission pass.
6. **Structural output model:** typed success/failure result, output fields, units, warnings and limitations.
7. **Independent verification:** separate computational oracle or authoritative evidence (A1/A2/A3).
8. **Display policy:** whether a structurally valid result is allowed to be shown, reviewed or withheld.

A Pydantic model is a structural contract and validation mechanism. It is not a mathematical oracle, scientific authority, legal reviewer, clinical assessment or resource sandbox.

## 2. Validation pipeline and responsibility boundaries

| Stage | Input/output | Responsible control | Must not claim |
|---|---|---|---|
| V0 | raw bytes → parsed JSON | body byte cap, duplicate-key rejection, JSON constant policy, nesting limits | Pydantic model has already protected parser memory |
| V1 | JSON → typed input model | Pydantic strict fields, required/optional/null/extra policy | Domain correctness |
| V2 | typed input → validated domain values | explicit validators, units, cross-field constraints, parser grammar | Independent verification |
| V3 | validated request → admitted execution | route disposition, user policy, measured resource budget | Schema validity alone authorizes execution |
| V4 | admitted request → handler result | bounded handler, timeout/cancellation and resource controls | Handler success means correct result |
| V5 | raw result → typed output model | output model, finite values, stable status/error codes | Truth or oracle verification |
| V6 | typed result → verification receipt | independent oracle/reference/human review | Self-comparison is independent verification |
| V7 | verified/limited result → display decision | display policy, uncertainty, warnings, scope | Valid JSON means safe learner-facing claim |

The stages must remain separately observable in the final result receipt.

## 3. Model architecture

### 3.1 One canonical model reference per capability

For each capability:
- one code-owned input model reference;
- one code-owned output model reference;
- one contract version;
- one explicit schema generation mode;
- one verification policy reference;
- one route/risk disposition reference.

The model reference must be a statically declared code-owned symbol. Do not accept model class names, Python import paths or arbitrary module paths from the learner, LLM, API request or database.

For shared EngineCapability tools, use the same contract-reference pattern as subject capabilities. Do not create a separate weaker schema system for global tools.

### 3.2 Separate input and output models

Do not use one model for both directions simply because some fields overlap:
- input models represent what the learner/orchestrator may provide;
- output models represent what a trusted handler is permitted to return;
- output-only fields such as assumptions, method, limitations, verification and diagnostics must not be accepted as input;
- input-only fields such as raw source, private configuration or user-supplied measurements must not leak into outputs unless explicitly selected.

Pydantic supports distinct JSON Schema modes for validation and serialization. Both projections must be generated and reviewed when the input and output representation differs. [1]

### 3.3 Shared reusable types

Use reusable strict field types for common primitives, but do not flatten domain-specific meaning into generic names.

Reusable primitives may include:
- finite non-boolean numeric scalar;
- positive/nonnegative numeric scalar;
- strict integer count;
- bounded UTF-8 text;
- bounded numeric vector;
- ISO calendar date;
- latitude/longitude pair;
- normalized canonical identifier;
- explicit unit enum;
- stable error code.

A reusable type must carry its semantic constraints and documentation. It must not imply that two values with the same Python primitive type are interchangeable (for example, pressure in atm and pressure in Pa).

### 3.4 Avoid generic untyped payloads

The following are not sufficient capability contracts:
- dict[str, Any];
- list[Any];
- a generic "parameters" map;
- required_fields without types;
- output dict with only ok: bool;
- arbitrary SciPy family/operation name without a discriminated union;
- generic number with no unit or scale.

A generic envelope may wrap a typed result, but the capability-specific payload remains typed.

## 4. Required/optional/null/default semantics

Pydantic v2 distinguishes whether a field is required from whether it accepts null. The schema must explicitly model these separate states.

| Meaning | Model semantics | Contract rule |
|---|---|---|
| Required, non-null | T with no default | Must be supplied and valid |
| Required, nullable | T ∣ None with no default | Must be present; null is a distinct accepted value |
| Optional, non-null | T with explicit default | May be omitted; null is rejected |
| Optional, nullable | T ∣ None with explicit default | May be omitted or explicitly null |
| Domain default | explicit default plus provenance/assumption | Only if mathematically/domain safe and disclosed |
| Derived value | not accepted from client unless explicitly permitted | Handler computes it and output model validates it |

Do not use None to mean both "missing" and "unknown" without an explicit policy. Avoid implicit defaults that silently introduce scientific constants, dates, units, confidence levels or financial assumptions.

Every default needs:
- source/standard or explicit product policy;
- unit and version where relevant;
- whether the learner may override it;
- whether it is included in output assumptions;
- compatibility behavior if the default changes.

## 5. Strictness, coercion and extra fields

Pydantic's normal validation can coerce values; its documentation gives numeric strings to integers as an example. Strict mode is available at model, field or validation-call level, but strict behavior has some JSON-vs-Python input distinctions. [2]

Recommended owner-review defaults:
- strict validation for numeric/boolean/integer distinctions;
- explicitly reject bool where a number is expected;
- explicitly configure extra-field policy, normally forbid for capability payloads;
- no silent string-to-number conversion unless an individual capability contract deliberately allows it;
- no arbitrary coercion of dates, units, enum values or identifiers;
- test both JSON-originating values and direct Python payloads;
- validate serialized output separately.

Strict mode is not a substitute for domain validators. For example, a strict float can still be physically nonsensical, use the wrong unit or violate a cross-field constraint.

## 6. Field and semantic validation pattern catalogue

### 6.1 Numeric scalar and physical measurements

Examples: kepler_orbital_period, projectile_motion, linear_kinematics, work_and_energy, ohms_law, thermal_expansion, axial_member_analysis.

Structural model:
- strict numeric fields;
- explicit finite/non-boolean check;
- min/max/exclusive bounds;
- unit-specific field names or an explicit unit enum;
- optional values modelled separately.

Semantic validator:
- exactly two of V/I/R supplied for Ohm's law;
- time and acceleration conventions;
- angle domain and gravity positivity;
- compatible unit combinations;
- derived values finite and within declared domain;
- assumptions such as ideal projectile/no air resistance disclosed.

JSON Schema can represent many numeric bounds, but it cannot establish that units are dimensionally compatible unless a domain-specific validator enforces that.

### 6.2 Numeric vectors and statistical samples

Examples: descriptive_statistics, pearson_correlation, one_sample_t_test, z_score_standardization, gini_coefficient.

Structural model:
- list item type strict numeric;
- explicit minimum/maximum length;
- bool rejected as numeric;
- finite values;
- optional labels/weights only when supported by the handler.

Semantic validator:
- paired arrays have equal length;
- minimum sample size;
- constant-vector policy;
- sample vs population convention;
- missing-value policy;
- quantile interpolation method;
- confidence/alternative enum;
- overflow-safe aggregation.

A list with 100,000 numbers may still be too large at the HTTP byte level. V0 byte caps and V3 resource admission are separate from item-count validation.

### 6.3 Categorical records and nested arrays

Examples: categorical_crosstab, session_training_load, weekly_training_load_summary, chronology_audit, propositional_argument_validity.

Structural model:
- typed list of nested objects;
- bounded row count and per-field string length;
- explicit key set;
- item-level required fields;
- maximum nesting/depth where applicable.

Semantic validator:
- each record has valid category/date/value;
- no duplicate or conflicting key policy unless explicitly allowed;
- arrays have exact lengths when mathematically required (seven daily loads);
- date order and range checks;
- consistent variable names across truth-table inputs;
- bounded Cartesian expansion before allocation.

### 6.4 Text and language analysis

Examples: Bangla text_profile, English text_profile, IRAC structure, legal citation completeness.

Structural model:
- strict string;
- explicit UTF-8 byte and Unicode character limits;
- non-empty/whitespace rules;
- locale/language enum only where supported;
- separate display text from identifiers.

Semantic validator:
- Bangla script analysis uses documented Unicode block rules;
- English tokenizer/model path is versioned and cannot download models implicitly;
- IRAC checks structure, not legal correctness;
- citation completeness is not source authority;
- tokenization claims remain descriptive and limited.

Do not normalize away learner text or silently rewrite it before analysis.

### 6.5 Scientific grammar and parser-bound inputs

Examples: molecule_analysis (SMILES), reaction_balance (chemical formulas), python_static_analysis (source code), boolean_expression_truth_table.

Structural model:
- bounded text field;
- explicit encoding;
- byte cap before parser;
- syntax family or parser version enum;
- bounded nested structures where available.

Semantic validator:
- parser accepts only the documented grammar;
- parser output and complexity bounds are checked;
- atom/species/variable/node counts are limited;
- no arbitrary code execution;
- no network/model downloads;
- syntax validity is not domain correctness.

JSON Schema patterns are not a replacement for SMILES, formula, Python or Boolean parser semantics.

### 6.6 Distribution and hypothesis-test families

Examples: probability_distribution and hypothesis_test.

Do not model these as one large generic dict with arbitrary parameter names.

Use a discriminated union:
- family discriminator;
- operation discriminator where relevant;
- family-specific parameter model;
- family-specific sample/array model;
- alternative/tail policy;
- explicit confidence/alpha;
- assumption metadata;
- output model appropriate to that family.

Reject unsupported family/operation/parameter combinations before importing SciPy or allocating large arrays. Keep distribution-specific bounds and support checks in semantic validation.

### 6.7 Finance, accounting and economics

Examples: financial_ratios, cash_conversion_cycle, discounted_cash_flow, market_equilibrium, unit_economics, inventory_turnover.

Structural model:
- Decimal or explicitly chosen numeric representation;
- currency/period/day-count fields where required;
- explicit sign/denominator constraints;
- exact required/optional values;
- no generic float where precision policy is material.

Semantic validator:
- aligned accounting periods;
- same currency and scale;
- discount-rate period matches cash-flow period;
- zero denominator and negative value rules;
- cohort/churn assumptions;
- no valuation/investment recommendation from a calculator.

Pydantic's JSON Schema projection can represent Decimal differently from its runtime/serialized form; this must be tested deliberately rather than assumed. [1]

### 6.8 Dates, history and timelines

Examples: chronology_audit and timeline_interval_analysis.

Structural model:
- explicit ISO date format;
- distinguish date from datetime;
- timezone required for instants, not silently inferred;
- bounded event arrays;
- source field lengths and references.

Semantic validator:
- real calendar date;
- start/end ordering;
- inclusive vs exclusive duration;
- historical source evidence is separate from chronological sorting.

A date parser accepting a date string does not prove the historical event is real.

### 6.9 Geography and coordinate inputs

Examples: great_circle_distance and spherical_polygon_area.

Structural model:
- latitude and longitude as separate bounded numeric fields;
- explicit coordinate reference/datum;
- bounded coordinate arrays;
- polygon ring closure/order policy.

Semantic validator:
- latitude in [-90, 90];
- longitude in the approved interval;
- antimeridian/pole handling;
- coordinate ordering and polygon validity;
- Earth radius or ellipsoid convention.

Do not accept unlabelled coordinate pairs or infer the coordinate reference.

### 6.10 Global tools

Examples: safe_arithmetic, symbolic_math, graph_engine.

- safe_arithmetic: bounded expression text, exact grammar/version, AST/node/depth limits, no eval.
- symbolic_math: equation grammar, variable-count/degree/complexity bounds, explicit solution semantics.
- graph_engine: bounded single-variable expression, domain/range sampling limits and output point count.

Each global tool needs its own input/output model reference. The shared nature of the tool does not justify an untyped payload.

## 7. Capability-to-schema pattern coverage map

| Capability group | Model pattern | Semantic validation beyond model | Output pattern |
|---|---|---|---|
| Astronomy kepler_orbital_period | bounded physical scalars + units | mass/axis positive; model assumptions | numeric period result + assumptions |
| Bangla/English text_profile | bounded text + language profile | tokenizer/model/version policy | counts/metrics + method/limitations |
| Biology dna_sequence_analysis | bounded sequence string | alphabet, ambiguity, strand, sequence limits | composition/sequence metrics |
| Chemistry molecule_analysis | SMILES text | parser/sanitization/atom limits | formula/descriptors + parser provenance |
| Chemistry reaction_balance | species/coefficient structure | atom/charge conservation and solver bounds | balanced coefficients + proof status |
| Chemistry chemical_equilibrium | temperature/pressure/composition | mechanism/species compatibility and convergence | equilibrium state + assumptions |
| Economics market_equilibrium/price_elasticity | finite numeric scalar groups | sign, singularity and midpoint convention | numeric result + model convention |
| Electronics ohms_law | optional 3-field union | exactly two known values; unit consistency | complete V/I/R + equation |
| Geography distance/polygon | coordinate tuples/arrays | CRS, antimeridian, closure and geometry validity | distance/area + reference convention |
| ICT base_conversion/truth tables | enums + bounded string/expression | digit grammar, AST and variable cap | converted value/table |
| Mathematics linear_equation | equation text | grammar, one variable, solution cases | solution/status + substitution receipt |
| Music midi_pitch_frequency | integer note + tuning scalar | MIDI range, temperament and tuning | frequency/note metadata |
| Physics calculations | measurement scalar groups | unit consistency, physical assumptions | result quantities + assumptions |
| Statistics descriptive/frequency/Pearson/one-sample | numeric vectors and categorical data | estimator conventions, lengths, variance, sample design | statistics + method/CI |
| Statistics distribution/hypothesis | discriminated union by family | family-specific parameters/assumptions | family-specific test/distribution output |
| Computer Science python_static_analysis | bounded source text | AST isolation, parser resource limits | static findings; no safety certification |
| Accounting & Finance | decimal statement fields | accounting period, currency, ratios | ratios + definitions/limitations |
| Arts & Design | RGB/HSL strict models | color-space, WCAG version, alpha policy | palette/contrast metrics |
| Business Management | monetary/cash-flow models | time period, cohort, margin assumptions | break-even/NPV/turnover + limitations |
| Engineering | physical material/beam models | unit/material/linear model and structural assumptions | engineering calculation + non-design disclaimer |
| Health & Sports Science | bounded session/time/RPE arrays | scale, period, missing days, human review | descriptive training metrics only |
| History | event/date/source list | calendar, chronology and source verification | sorted timeline + provenance |
| Law | jurisdiction/citation/IRAC models | current authority and jurisdiction review | structural completeness only |
| Philosophy & Ethics | premise/conclusion/formal grammar models | parser semantics and truth-functional bounds | structure/validity + counterexamples |
| Political Science | party/count/seat models | tie-break, quota and method rules | allocation/turnout + method |
| Psychology | response matrix/item models | reverse-key, missingness, scale validation and review | psychometric descriptive metrics |
| Sociology & Anthropology | record/count/vector models | sampling, category, missingness and interpretation | crosstab/diversity/inequality metrics |

This is a schema pattern map, not a declaration that any model exists or any capability is production-ready.

## 8. Output model design

### 8.1 Typed result union

The output contract should distinguish success and failure structurally:
- success: ok=true, status=success, typed result, assumptions, limitations, warnings, provenance;
- failure: ok=false, stable error_code, safe message, field_errors, retryable only if explicitly justified.

Use a discriminator rather than loosely optional fields that permit contradictory states (for example ok=true with an error_code and no result).

### 8.2 Verification is a separate envelope

Suggested separate verification metadata:
- verification_level: NONE/A0/A1/A2/A3;
- verification_status: NOT_RUN/PASSED/FAILED/NEEDS_REVIEW;
- verifier_id/version;
- reference/evidence receipt ID;
- input/output digest;
- tolerance and method;
- reviewer role/date where required.

A handler must not be able to self-promote its output to A1/A2 merely by returning a field such as verified=true.

### 8.3 Error stability

Error model must:
- use stable machine codes;
- include a safe field path where useful;
- distinguish invalid input, unsupported domain, resource limit, timeout, handler error and output-contract failure;
- avoid raw payloads, secrets, stack traces and arbitrary exception text;
- retain internal diagnostic detail only in access-controlled logs.

## 9. Pydantic JSON Schema projection and dialect

Pydantic v2 documentation states that BaseModel.model_json_schema and TypeAdapter.json_schema generate JSON Schema, targeting Draft 2020-12 and OpenAPI 3.1-compatible extensions. It supports validation and serialization schema modes. [1]

Requirements:
- pin exact Pydantic version in the future runtime image;
- select validation mode for input schemas;
- select serialization mode for output schemas;
- make the schema dialect explicit;
- review generated $defs/$ref, aliases and nested models;
- define a stable title/description/field-order policy;
- compare generated schemas against checked-in reviewed golden vectors;
- canonicalize report bytes using the separately approved D-06 JCS process;
- do not assume Pydantic's generated schema encodes arbitrary Python validators or domain semantics;
- test OpenAPI projection against the selected OAS dialect.

Pydantic's strict mode is not a universal no-coercion guarantee across every JSON/Python type; test the actual input path. [2]

## 10. Schema ownership and source layout proposal

For owner review only:
- keep contract models in a lightweight contracts package, separate from engine implementations;
- split by broad domain or capability group, not by topic/chapter;
- do not import RDKit, Cantera, SciPy, SymPy, browser libraries or model weights just to import a schema;
- CapabilitySpec references input/output model symbols explicitly;
- EngineCapability uses the same contract reference pattern;
- CapabilityCatalog imports only the lightweight contract layer when generating a canonical schema projection;
- no model class path comes from untrusted runtime data;
- no circular dependency from contracts back to handlers.

A schema package can remain lightweight because Pydantic is already in requirements.txt. No new validation framework is recommended at this stage.

## 11. Validation test catalogue (design only)

| ID | Test family | Expected evidence |
|---|---|---|
| VAL001 | required field missing | stable missing-field error |
| VAL002 | optional field omitted | explicit default/absence semantics |
| VAL003 | required nullable field omitted vs null | distinction enforced |
| VAL004 | extra unknown field | forbidden or explicitly accepted |
| VAL005 | bool passed as number | rejected where numeric measurement expected |
| VAL006 | numeric string passed to strict number | rejected unless explicit coercion policy |
| VAL007 | NaN/infinity/overflow | rejected at raw/schema/domain boundary |
| VAL008 | boundary min/max/exclusive | exact inclusive/exclusive behavior |
| VAL009 | unit mismatch | semantic validator rejects |
| VAL010 | array below/above bounds | reject before expensive allocation |
| VAL011 | duplicate categories/keys | explicit duplicate policy |
| VAL012 | malformed SMILES/formula/code | parser error with bounded resources |
| VAL013 | cross-field inconsistency | semantic validator rejects |
| VAL014 | output missing required field | output contract failure |
| VAL015 | output extra field | explicit output extra policy |
| VAL016 | output non-finite numeric | rejected |
| VAL017 | validation vs serialization schema | distinct golden vectors |
| VAL018 | schema $ref/$defs ordering | deterministic projection |
| VAL019 | Pydantic version drift | schema diff fails review |
| VAL020 | custom validator not represented in JSON Schema | runtime semantic test required |
| VAL021 | old/new contract versions | compatibility matrix |
| VAL022 | no eager heavy imports | model import does not load handler dependencies |
| VAL023 | handler not loaded before validation | import/loader receipt confirms order |
| VAL024 | independent oracle vs schema validation | separate result channels |
| VAL025 | output verification field spoofing | untrusted handler cannot self-assert oracle success |

No test files or models are created by this document.

## 12. Implementation sequence after owner approval

1. Freeze D-01 model ownership and D-05 schema dialect.
2. Freeze D-06 canonical digest independently.
3. Build a schema coverage register for all 58 declarations and three shared tools.
4. Model the highest-risk BLOCKED declarations first, but do not change their routing dispositions.
5. Add input models and output models in a separate contracts-only package.
6. Add CapabilitySpec/EngineCapability model references in a separately reviewed compatibility change.
7. Validate payloads before any handler loader is invoked.
8. Validate outputs immediately after handler execution.
9. Add schema golden vectors and domain semantic tests.
10. Keep independent oracle tests separate.
11. Shadow-compare current handler acceptance with typed model acceptance before enforcing.
12. Roll out per capability only after D-09/D-10/D-11 and D-13 gates pass.

No implementation is authorized by this sequence.

## 13. Owner decisions and status

- D-01: PENDING — Pydantic v2 input/output models as canonical contract source not approved.
- D-05: PENDING — JSON Schema/OpenAPI dialect not approved.
- D-06: PENDING — JCS report digest not approved.
- D-09: PENDING — capability routing/assurance disposition not approved.
- D-10: PENDING — validator source-of-truth not approved.
- D-11: PENDING — resource admission not approved.
- D-14: PENDING — separate implementation approval remains mandatory.

No model code, schema, source, test, dependency, database, migration, PR, merge or deployment changed.

## 14. References

1. Pydantic JSON Schema generation and validation/serialization modes: https://pydantic.dev/docs/validation/latest/concepts/json_schema/
2. Pydantic strict mode and coercion behavior: https://pydantic.dev/docs/validation/2.11/concepts/strict_mode/
3. Pydantic schema API: https://pydantic.dev/docs/validation/latest/api/pydantic/json_schema/
4. JSON Schema Draft 2020-12: https://json-schema.org/specification
5. OpenAPI 3.1.2: https://spec.openapis.org/oas/v3.1.2.html

## 15. Next batch

**Batch 381 — D-01 58-Capability Input/Output Model Coverage Blueprint and Schema Golden-Vector Strategy.**

- Build the per-capability model coverage blueprint for all 58 subject declarations plus three shared tools.
- Map required/optional/default/null semantics, input model pattern, output model pattern, domain validator and verification dependency for every capability.
- Define a minimal golden-vector set per schema family and the expected validation/serialization schema comparison process.
- Prioritize blocked capabilities without changing their route dispositions.
- Keep D-01 PENDING; documentation-only, no model code or tests.

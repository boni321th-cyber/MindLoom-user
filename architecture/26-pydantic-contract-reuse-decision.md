# 26 — Pydantic v2 Reuse Decision for Capability Input/Output Contracts

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Existing Validation Dependency Reuse Research  
**Document ID:** MINDLOOM-PYDANTIC-CONTRACT-026  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — research recommendation; no code change approved  
**Parent documents:** 00–25 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** determine whether the existing Pydantic v2 dependency can provide the canonical capability input/output schemas, validation and JSON Schema projections without adding a second validation library or duplicate contract registry.  
**Change type:** Documentation only. No application code, dependency, test, database, merge or deployment changed.

---

## 0. Executive conclusion

**Recommendation: reuse Pydantic v2 already declared in requirements.txt. Do not add jsonschema, Marshmallow, Cerberus or another validation dependency for the first vertical slice.**

The repository directly declares:
- fastapi>=0.115.0;
- pydantic>=2.9.0.

api/index.py already uses Pydantic BaseModel request types. Pydantic v2 provides the required primitives:
- strict typed validation with model_validate();
- JSON Schema generation with model_json_schema();
- field constraints and nested models;
- model/field validators for cross-field rules;
- explicit handling of extra fields and non-finite numbers.

The recommended architecture is:
- Pydantic input/output models are the canonical typed schemas;
- CapabilitySpec references those model classes plus route/verification/resource metadata;
- CapabilityCatalog serializes their JSON Schema and schema versions;
- QuestionRouter uses a compact projection of the same schema;
- TaskPlanner/Runtime Admission call model_validate();
- EngineOutputValidator validates outputs with the matching output model and applies the verification policy.

This avoids maintaining a handwritten FieldContract schema and a separate Pydantic validation model for the same capability.

---

## 1. Dependency evidence

requirements.txt directly declares FastAPI >=0.115.0 and Pydantic >=2.9.0. The API already imports BaseModel from pydantic and defines request models.

Therefore:
- Pydantic is not a new dependency for this work;
- no package installation is required;
- no scientific or native dependency is added;
- Pydantic v2 APIs are available under the declared lower bound.

The requirements file is range-based rather than a fully hash-locked runtime environment. Exact Pydantic/FastAPI versions still need to be captured in the deployment environment evidence and benchmark records.

---

## 2. Options compared

| Option | Advantages | Risks/cost | Decision |
|---|---|---|---|
| Pydantic v2 BaseModel per capability | Already installed; typed validation; JSON Schema; nested constraints; validators; integrates with FastAPI | Schema versioning and custom validator semantics must be explicit | RECOMMENDED |
| Custom frozen FieldContract dataclasses | No Pydantic model classes in engine declarations; simple metadata | Requires writing and maintaining a generic validator, JSON Schema generator and error mapper; duplicates Pydantic | Do not choose for first slice |
| Handwritten JSON Schema + jsonschema package | Standard schema format; broad interoperability | Adds dependency and still needs custom domain verification/resource policy | Not justified |
| Keep required_fields only | No changes | Presence-only checks; no types, units, bounds or output schema | Not acceptable for public admission |

---

## 3. Proposed CapabilitySpec shape

CapabilitySpec should retain the existing positional fields and append optional metadata:

- input_model: Pydantic BaseModel subclass or None;
- output_model: Pydantic BaseModel subclass or None;
- route_contract: immutable route metadata or None;
- verification_policy: explicit policy identifier/configuration;
- resource_profile_ref: evidence/profile reference;
- risk_tier: reviewed risk category.

Do not place Pydantic instances or raw request data inside CapabilitySpec. Store model classes; serialize their schema when producing the manifest.

Existing capabilities without input_model/output_model remain legacy/non-admitted for the new public execution path. Do not infer a typed schema from required_fields.

### 3.1 Example — linear kinematics input model

Illustrative shape only; not implementation code:

- model_config: strict=true, extra="forbid", allow_inf_nan=false;
- initial_velocity_m_s: int or float, signed, required;
- acceleration_m_s2: int or float, signed, required;
- time_s: int or float, required, greater than or equal to zero;
- reject bool as numeric;
- upper/lower magnitude bounds remain pending the approved educational scope.

The schema must accept normal JSON integers and decimals while rejecting booleans, strings, null and non-finite numbers. Avoid a strict float-only field if that would reject ordinary JSON integer values; use an explicitly tested int/float union or a before-validator.

### 3.2 Example — output model

- final_velocity_m_s: finite number;
- displacement_m: finite number;
- average_velocity_m_s: finite number or null when t=0;
- equations: bounded list of strings;
- assumption: bounded string;
- ok: strict boolean.

A model-level validator should ensure:
- average_velocity_m_s is null exactly when the contract says t=0;
- otherwise it matches the declared calculation semantics;
- extra output keys are rejected unless explicitly allowed.

Pydantic validation does not prove that the numerical result is true; it proves only that the output conforms to the declared schema.

---

## 4. Pydantic JSON Schema is not the whole manifest

model_json_schema() serializes fields, types, descriptions and many constraints. It does not fully capture arbitrary Python validator semantics or independent correctness policy.

Therefore the canonical manifest must include separate explicit versions/IDs for:
- input schema version;
- output schema version;
- route contract version;
- custom constraint policy version;
- verification policy version;
- resource profile reference.

The manifest hash must include:
- canonical JSON Schema for input and output;
- explicit schema/validator versions;
- route metadata;
- verification policy ID/version;
- resource profile reference;
- handler capability version.

Never assume the JSON Schema alone represents every Python validator or verification rule.

---

## 5. How each component should consume the models

### CapabilitySpec
Owns the input/output model references and the non-schema policy metadata.

### CapabilityCatalog
Calls model_json_schema() and emits deterministic JSON-compatible schemas. It must not serialize the Python class object or model instance.

### QuestionRouter
Uses a compact route projection:
- capability ID;
- intent description;
- field names/types/units;
- required vs optional fields;
- concise descriptions;
- question-grounding constraints.

Do not dump the entire JSON Schema into every prompt. Project only the selected subject's approved routeable capabilities.

### TaskPlanner
Checks:
- capability is declared;
- routeable is approved;
- schema version matches manifest hash;
- payload contains no unrecognized fields.

It should not run the handler.

### Runtime Admission
Calls input_model.model_validate(payload) before execution. It also performs resource/authorization/dependency/cancellation admission; Pydantic does not replace these controls.

### EngineOutputValidator
Calls output_model.model_validate(result), then applies the verification policy:
- structural schema pass;
- internal recomputation;
- independent oracle;
- human review.

Do not promote schema-valid output to independently verified.

### Teaching Delivery
Receives a server-computed release state and warning. It does not infer verification status from Pydantic validation success.

---

## 6. Strict validation and common pitfalls

1. **Boolean is an integer subclass in Python.** Strict numeric schemas must reject true/false as numeric inputs.
2. **NaN/Infinity:** configure and test allow_inf_nan=false; JSON transport behavior must not be assumed.
3. **String coercion:** strict mode should reject "5" when a JSON number is required.
4. **Unknown fields:** use extra="forbid" to prevent silently ignored input.
5. **Optional vs nullable:** distinguish an omitted optional field from a field explicitly set to null.
6. **Units:** Pydantic does not perform safe unit conversion automatically; canonical units and conversion policy must be explicit.
7. **Cross-field constraints:** use reviewed model validators, but include their policy version because generated JSON Schema may not encode the full behavior.
8. **Output schemas:** validate every promised output, not only two selected numerical fields.
9. **Large collections:** Pydantic validates types; explicit max_items/max_length/depth and request byte limits are still required.
10. **Resource admission:** Pydantic cannot enforce CPU/RSS limits, worker isolation or hard cancellation.

---

## 7. Performance and lazy-loading implications

Pydantic is already part of the API dependency set, but per-request model construction should still be avoided.

Recommended:
- define model classes once at module import;
- cache model_json_schema() per capability/schema version;
- use model_validate() on each request;
- avoid dynamic create_model() on the hot path;
- do not load scientific libraries to validate a simple input schema;
- benchmark validation overhead separately from handler and AI generation latency.

The validation overhead should be measured, not assumed negligible. For a three-number linear-kinematics payload it is expected to be small, but only the target-runtime benchmark can confirm.

---

## 8. Migration strategy

1. Keep CapabilitySpec's existing field order unchanged.
2. Add optional input_model/output_model fields after version.
3. Add models only for linear_kinematics.
4. Include model JSON Schema and schema versions in CapabilityCatalog.
5. Generate QuestionRouter's one-capability projection.
6. Validate payload before GlobalCore.route.
7. Validate every output field after handler execution.
8. Add Decimal oracle tests separately.
9. Preserve legacy route/validator behavior for unmigrated capabilities.
10. Migrate other capabilities only one at a time after their schema/oracle/resource evidence is ready.

No new dependency or second generic validator should be added.

---

## 9. Required tests

- model accepts valid integer and decimal JSON numbers;
- model rejects bool, string, null, NaN, Infinity, missing and extra fields;
- time_s rejects negative values;
- average velocity null semantics at t=0;
- model_json_schema output is deterministic;
- custom validator policy version contributes to manifest hash;
- schema version change invalidates the planner hash;
- Pydantic validation occurs before handler invocation;
- output model validates all numerical and descriptive fields;
- validation pass never sets independent_truth_verification=true by itself;
- model schema caching does not leak stale versions;
- target runtime benchmark captures validation overhead.

---

## 10. Open decisions

- Should Pydantic models live in the same engine module or a small contracts package?
- Should route metadata be a separate frozen dataclass or a Pydantic model?
- What exact educational magnitude range is approved for linear kinematics?
- What error format should TaskPlanner/Runtime Admission return to the learner?
- Should the three EngineRegistry tools adopt the same contract model in a later migration?

These are not blockers to researching the first slice, but they must be resolved before implementation.

---

## 11. Audit limitations and next batch

This document relies on the repository's declared Pydantic v2 dependency and inspected API usage. It does not:
- create Pydantic models;
- add new dependencies;
- benchmark validation overhead;
- audit every Pydantic configuration in the repository;
- approve a change to CapabilitySpec.

**Next batch:** define the exact linear_kinematics Pydantic input/output model contract and its JSON Schema projection, then cross-check the proposed constraints against the current handler, QuestionRouter extraction and Decimal oracle. Keep all upper magnitude bounds unset until the educational scope is approved.

**Current conclusion:** Pydantic v2 is already installed and is the simplest single validation system for the first slice. Use it as the typed input/output contract source, while keeping independent correctness, authorization, resource admission and release status as separate evidence dimensions.


### Supplemental schema-generation finding

An exploratory Pydantic 2.13.5 test found that a constrained int|float union can serialize a ge constraint as a non-standard JSON Schema "ge" keyword. A float field with strict=False and a before-validator that rejects bool/string/non-finite values generated the standard type=number and minimum=0 schema while accepting JSON integer/decimal inputs. See architecture/27-linear-kinematics-pydantic-contract.md. The target Pydantic version must be verified in CI.

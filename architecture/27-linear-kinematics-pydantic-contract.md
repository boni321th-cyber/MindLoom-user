# 27 — Linear Kinematics Pydantic Contract & JSON Schema Projection

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** First Typed Capability Contract Specification  
**Document ID:** MINDLOOM-LINEAR-KINEMATICS-CONTRACT-027  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — exact contract proposal; not implemented or approved  
**Parent documents:** 00–26 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** define the proposed Pydantic v2 input/output models, schema projection, unit policy, cross-field validation and evidence-version semantics for physics:linear_kinematics.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The first capability contract should use Pydantic v2 models as the single typed schema source:

- Input model: three required finite numeric fields with strict JSON-number semantics.
- Output model: final velocity, displacement, average velocity/null, two equations and an assumption.
- Extra fields rejected.
- SI units explicit in field metadata.
- No guessed upper magnitude limits.
- Cross-field output validation receives the original validated input.
- Pydantic schema validation is not an oracle and cannot set independent_truth_verification=true.
- Runtime release remains NEEDS_REVIEW until the versioned Decimal oracle evidence is approved.

An exploratory Pydantic 2.13.5 check found a schema-generation pitfall: a constrained int|float union can emit a non-standard "ge" keyword rather than standard JSON Schema "minimum". A float field with strict=False plus a before-validator that rejects bool/string/non-finite values emitted a standard number/minimum schema and accepted JSON integer/decimal values. Target runtime compatibility still needs CI verification against the resolved Pydantic version.

---

## 1. Input model contract

### 1.1 Canonical fields

| Field | JSON type | Required | Unit | Constraints |
|---|---|---:|---|---|
| initial_velocity_m_s | number | Yes | m/s | Signed; finite; no approved magnitude bound yet |
| acceleration_m_s2 | number | Yes | m/s² | Signed; finite; no approved magnitude bound yet |
| time_s | number | Yes | s | Finite; minimum 0; no approved upper bound yet |

### 1.2 Proposed model behavior

Model configuration:
- strict model by default;
- extra="forbid";
- allow_inf_nan=false;
- numeric fields use float with strict=False only so ordinary JSON integers can be accepted and normalized to float;
- a before-validator rejects bool, string, null and non-number inputs before coercion;
- a before-validator rejects non-finite numeric values;
- time_s has a nonnegative minimum;
- no default values for required fields.

Why not use int | float with a field-level ge constraint?
- In an exploratory Pydantic 2.13.5 run, int | float with Field(ge=0) produced a schema extension "ge": 0 rather than the standard JSON Schema "minimum": 0.
- Runtime validation still rejected negative values, but external JSON Schema consumers may not understand that extension.
- Using a float field with strict=False and a before-validator to reject bool/string/non-finite values produced standard type=number and minimum=0 in the generated schema.

The Pydantic 2.9 minimum declared in requirements must be tested in CI before finalizing this behavior.

### 1.3 Proposed illustrative Python shape

This is a design example, not repository code:

```python
from math import isfinite
from pydantic import BaseModel, ConfigDict, Field, field_validator

class LinearKinematicsInput(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        allow_inf_nan=False,
    )

    initial_velocity_m_s: float = Field(
        strict=False,
        description="Signed initial velocity in metres per second.",
        json_schema_extra={"x-unit": "m/s"},
    )
    acceleration_m_s2: float = Field(
        strict=False,
        description="Signed constant acceleration in metres per second squared.",
        json_schema_extra={"x-unit": "m/s^2"},
    )
    time_s: float = Field(
        strict=False,
        ge=0,
        description="Elapsed time in seconds; non-negative.",
        json_schema_extra={"x-unit": "s"},
    )

    @field_validator(
        "initial_velocity_m_s",
        "acceleration_m_s2",
        "time_s",
        mode="before",
    )
    @classmethod
    def validate_json_number(cls, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("must_be_json_number")
        if not isfinite(float(value)):
            raise ValueError("must_be_finite")
        return value
```

The before-validator is important: Python bool is a subclass of int, and a non-strict float field can otherwise coerce strings or booleans. This model deliberately rejects them.

---

## 2. Output model contract

### 2.1 Canonical fields

| Field | JSON type | Required | Constraints |
|---|---|---:|---|
| ok | boolean literal true | Yes | Must be true for successful result |
| final_velocity_m_s | number | Yes | Finite; unit m/s |
| displacement_m | number | Yes | Finite; signed; unit m |
| average_velocity_m_s | number or null | Yes | Finite if numeric; null only when time_s=0 |
| equations | array[string] | Yes | Exactly two entries; each bounded string |
| assumption | string | Yes | Non-empty; bounded length |

### 2.2 Cross-field validation

Output model validation alone cannot establish the t=0 relationship because the output model does not know the original input. The validator must receive both:
- validated output model;
- original validated input model.

Cross-field checks:
- if time_s == 0, average_velocity_m_s must be null;
- if time_s > 0, average_velocity_m_s must be numeric;
- average_velocity_m_s must match displacement_m / time_s within the documented tolerance;
- equations must match the approved formula identifiers/content;
- assumption must state constant acceleration;
- final velocity and displacement must match the Decimal oracle evidence policy.

The current validator only recomputes final velocity and displacement. It must not treat the other output fields as verified until these checks are added.

---

## 3. Generated JSON Schema projection

The exploratory Pydantic 2.13.5 projection for the input model produced:
- type=object;
- additionalProperties=false;
- required fields: initial_velocity_m_s, acceleration_m_s2, time_s;
- all three fields type=number;
- time_s minimum=0;
- x-unit annotations for m/s, m/s² and s.

This is the desired machine-readable shape. The exact generated schema should be captured as a golden fixture only after the repository's resolved Pydantic version is pinned and CI confirms the same projection.

Do not hand-copy the schema into QuestionRouter. Generate the compact route projection from model_json_schema() plus route metadata.

---

## 4. Unit normalization policy

Initial slice policy:
- canonical input units are m/s, m/s² and seconds;
- the route must not silently treat km/h as m/s;
- if the learner supplies non-canonical units, either use an explicit deterministic conversion adapter or ask for clarification;
- the model may not perform an unverified unit conversion and insert the converted value without preserving source unit and conversion provenance.

A minimal conversion adapter may support explicitly approved common units later. Do not add Pint solely for this three-field capability.

The route contract should include:
- detected source unit;
- canonical target unit;
- conversion factor/method;
- normalized value;
- original text span or evidence that the value/unit came from the question.

---

## 5. Magnitude bounds and numeric safety

No upper magnitude cap is established by current source. Do not mark the input model production-ready until the owner approves the educational scope.

Required bounds must consider:
- finite float input;
- derived final velocity overflow;
- displacement overflow from a*t²;
- average velocity stability;
- unrealistic physical magnitudes that would mislead a school-level lesson.

The handler already rejects non-finite derived results. This is a useful final guard but not a substitute for admission bounds.

The benchmark and oracle corpus must include values near approved bounds and just outside them.

---

## 6. Verification policy

Pydantic model validation proves only:
- required fields are present;
- values have the expected types;
- declared numeric/length/collection constraints are satisfied;
- output shape matches the schema.

It does not prove:
- the formulas are correct;
- the physical model is appropriate;
- the model's assumptions match the problem;
- the generated lesson preserves the result;
- the answer is pedagogically clear.

Proposed release states:
- SCHEMA_VALIDATED;
- INTERNAL_CROSS_CHECK_PASSED;
- ORACLE_VERIFIED_WITHIN_SCOPE;
- NEEDS_REVIEW;
- BLOCKED.

Only ORACLE_VERIFIED_WITHIN_SCOPE may be described as independently verified. The Fraction/Decimal oracle test run must be linked to exact handler digest, input/output schema versions, tolerance policy version and fixture digest.

---

## 7. Error handling contract

Input validation errors should be:
- deterministic;
- field-specific;
- safe to display;
- free of Python traceback/internal model class names;
- clear enough to ask the learner for missing or corrected information.

Examples:
- missing time_s → ask for elapsed time;
- time_s negative → explain elapsed time cannot be negative;
- "36 km/h" where SI-only route is active → ask for m/s or use an approved conversion adapter;
- boolean/string/NaN → reject as invalid numeric input;
- out-of-approved-scope magnitude → ask for a supported range or route to explanation.

Do not silently fall back to guessed defaults.

---

## 8. Required tests

- integer JSON values accepted and normalized;
- decimal JSON values accepted;
- bool rejected;
- string rejected;
- null rejected;
- NaN/Infinity rejected;
- negative time rejected;
- extra field rejected;
- missing field rejected;
- t=0 requires average velocity null;
- t>0 requires average velocity numeric;
- incorrect average velocity rejected;
- incorrect equations/assumption rejected;
- JSON Schema contains standard minimum=0, not a non-standard ge extension;
- x-unit metadata is stable;
- Pydantic 2.9+ target environment projection matches expected schema;
- changing any field constraint changes the manifest/schema digest.

---

## 9. Remaining decisions

- Approved upper bounds for school-level or broader kinematics.
- Whether common non-SI unit conversion is in scope for the first slice.
- Exact formula string canonicalization.
- Tolerance policy for float-vs-Decimal comparison.
- Whether output assumption text is exact literal or an enum/assumption ID.

No implementation should begin while these decisions remain unresolved.

---

## 10. Audit limitations and next batch

This document uses an exploratory local Pydantic 2.13.5 model to test strict number handling and schema generation. It does not prove the same behavior in the deployed Render image or the minimum Pydantic 2.9 version. It does not add models, tests or runtime validation.

**Next batch:** define the Decimal oracle tolerance and test-vector policy for linear kinematics, including exact rational fixtures, float conversion error, boundary cases and independent metamorphic properties. Then compare it with the current handler and validator semantics. No code changes until owner approval.

**Current conclusion:** Pydantic v2 can provide a single typed schema source without a new package, but schema correctness depends on strict number handling, standard JSON Schema projection, explicit custom-validator versioning and a separate independent oracle.

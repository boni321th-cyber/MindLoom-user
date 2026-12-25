# 85 — Typed Physical Quantities, Dimensional Contracts & Capability Schema

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 82 — typed quantity model and executable capability contract  
**Document ID:** MINDLOOM-TYPED-QUANTITY-CAPABILITY-CONTRACT-085  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — contract proposed; D21 OPEN  
**Parent documents:** 00, 40, 46, 72, 81, 82, 83, 84  
**Repository:** boni321th-cyber/MindLoom-user  
**Inspected branch:** main  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The main-branch capability declarations do not currently define typed physical input/output schemas.

Source evidence:
- EngineRegistry capability entries declare input/output field names only.
- EngineRegistry.execute checks required fields but does not enforce field types, dimensions, units, semantic kinds, sign rules or extra-field rejection.
- DemandDrivenSubjectEngine CapabilitySpec has required_fields but no typed schema.
- DemandDrivenSubjectEngine.execute checks missing fields but does not enforce a complete semantic type contract.
- capability_catalog explicitly reports field_types=not_declared, output type=not_declared, resource_profile=unmeasured and timeout_policy=not_enforced.
- QuestionRouter's required/optional field contract does not bind physical dimensions or units.

**Recommendation:** introduce a typed Quantity model and versioned CapabilityContract. Physical dimension and semantic quantity kind must be separate fields. Dimension alone cannot distinguish speed from velocity, distance from displacement, or initial from final velocity.

A capability must declare:
- typed input/output quantity schemas;
- allowed input combinations;
- unit registry/parser/lexicon versions;
- sign, axis and reference-frame constraints;
- model assumptions;
- arithmetic and resource budgets;
- independent verification policy;
- release-state behavior.

The design preserves one broad Physics Subject Engine. Kinematics, piecewise motion and other functions remain internal capabilities, not new topic-specific subject engines.

New owner decision D21 is proposed for semantic type coercion.

## 1. Main-branch source audit

| Source file | Blob SHA | Confirmed behavior |
|---|---|---|
| src/engines/capability_catalog.py | fec7fbb5365bc224d9609f020cc9f830e32f90c7 | Explicitly emits field_types=not_declared and resource/timeout unknown |
| src/engines/engine_registry.py | 92ffa773d1ffc447bb87d98f334a791b5337991c | EngineCapability declares input_fields/output_fields only; execute checks missing fields |
| src/engines/demand_driven_subject_engine.py | c7c86332a13e3eae19970c10f346ea555f179b51 | CapabilitySpec has required_fields only; execute checks missing fields |
| src/engines/task_planner.py | c0eaedb5f42f33ab292735fbf6defce3f5169e42 | Plans from declaration IDs; no typed physical schema |
| src/engines/question_router.py | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | Required/optional field keys and presence-only number grounding |
| src/engines/physics_engine.py | 532ac1668edc4c65babfef0f270a6125536a85d2 | Converts kinematics inputs to float |
| src/engines/output_validator.py | 8801dbb55406bb51b5f92f52933346db778960a6 | Recomputes same formulas from same float inputs |
| api/index.py | c288ab37654eb93cd88c575644b135dcce62fdee | Lesson API accepts question text and routing metadata, not typed QuantityEvidence |

### 1.1 Capability catalogue gap

The capability catalogue is intentionally honest about its limits:
- subject declarations expose required field names;
- input schema says field_types=not_declared;
- output schema says type=not_declared;
- resource profile is unmeasured;
- timeout policy is not enforced;
- verification is not assessed by the catalogue.

This is a good declaration-only boundary, but it is not yet an executable type contract.

### 1.2 Registry execution gap

EngineRegistry currently verifies:
- capability exists;
- subject is supported;
- payload is a dictionary;
- required fields exist;
- handler returns a dictionary containing ok.

It does not verify:
- unknown/extra fields;
- numeric versus string versus boolean types;
- semantic field types;
- unit IDs;
- dimensions;
- axis/frame compatibility;
- sign constraints;
- source evidence references;
- numeric/resource budgets.

The handler currently bears too much responsibility for input safety.

### 1.3 Demand-driven engine gap

DemandDrivenSubjectEngine CapabilitySpec records:
- capability ID;
- description;
- lazy loader;
- required fields;
- version.

This is suitable for lifecycle/registration but not sufficient as a complete scientific capability contract.

Do not overload the lifecycle registry with all scientific semantics. Keep lifecycle metadata and typed capability schema separate but version-linked.

## 2. Dimension vector versus semantic quantity kind

### 2.1 SI dimension vector

Represent physical dimensions using a fixed base-dimension exponent vector. For the current kinematics slice, only length L and time T are nonzero.

| Quantity | Dimension |
|---|---|
| position | L |
| displacement | L |
| path distance | L |
| elapsed time | T |
| speed | L T⁻¹ |
| velocity | L T⁻¹ |
| acceleration | L T⁻² |
| deceleration magnitude | L T⁻² |

Dimensions catch unit errors but do not capture all semantic distinctions.

### 2.2 Semantic quantity kind

Use a separate closed semantic-kind identifier:

- position_coordinate;
- displacement_component;
- path_length;
- elapsed_duration;
- time_instant;
- speed_magnitude;
- velocity_component;
- acceleration_component;
- deceleration_magnitude;
- average_speed;
- average_velocity_component.

Initial/final are temporal roles, not separate physical dimensions:
- initial_velocity_component;
- final_velocity_component;
- instantaneous_velocity_component.

The schema must not collapse these into a generic float called value.

### 2.3 Sign domain

Each kind declares a sign policy:

| Kind | Sign policy |
|---|---|
| position_coordinate | signed |
| displacement_component | signed |
| path_length | nonnegative |
| elapsed_duration | nonnegative |
| time_instant | frame-relative; may be signed |
| speed_magnitude | nonnegative |
| velocity_component | signed |
| acceleration_component | signed |
| deceleration_magnitude | nonnegative |
| average_speed | nonnegative |
| average_velocity_component | signed |

A finite check alone does not enforce these semantic constraints.

## 3. Reference frame and axis typing

Position and vector components require a frame/axis identity.

Candidate metadata:
- frame_id;
- origin_id;
- axis_id;
- positive_direction;
- coordinate_convention_version.

Rules:
- positions can be subtracted only in the same frame and coordinate origin;
- displacement components can be added only on the same axis;
- velocity and acceleration components must use the same axis convention;
- direction words (north, south, left, right, upward) must be resolved against the axis;
- if the axis is unknown, do not infer the sign of acceleration from a deceleration phrase.

The first one-dimensional solver can use one declared axis. It must not pretend to be a general vector mechanics engine.

## 4. Canonical Quantity value model

Candidate internal Quantity:

| Field | Purpose |
|---|---|
| quantity_id | Stable ID |
| semantic_kind | Closed semantic type |
| dimension | SI base-dimension exponent vector |
| exact_value | Rational, algebraic expression or certified interval |
| canonical_unit_id | Versioned unit registry reference |
| sign_domain | signed/nonnegative/positive/zero-allowed |
| frame_id | Reference frame where required |
| axis_id | One-dimensional component axis where required |
| temporal_role | initial/final/instantaneous/interval |
| value_origin | learner_given/derived/assumption |
| evidence_ref | QuantityEvidence or computation reference |
| precision_metadata | Source decimal scale/significant digits |
| uncertainty | Explicit uncertainty, if supplied |
| schema_version | Typed quantity schema version |

QuantityEvidence (doc 81) remains separate:
- raw source token;
- source unit;
- semantic cue spans;
- exact source rational;
- exact SI conversion receipt;
- parser/lexicon/unit registry versions.

The Quantity is the canonical normalized value; QuantityEvidence proves where it came from.

## 5. Typed arithmetic rules

### 5.1 Allowed operations

- velocity_component + acceleration_component × elapsed_duration → velocity_component;
- velocity_component × elapsed_duration → displacement_component;
- acceleration_component × elapsed_duration² / 2 → displacement_component;
- displacement_component / elapsed_duration → average_velocity_component;
- path_length / elapsed_duration → average_speed;
- position_coordinate − position_coordinate (same frame) → displacement_component;
- velocity_component squared and acceleration_component × displacement_component may participate in the 1D constant-acceleration relation after axis compatibility checks.

### 5.2 Forbidden implicit coercions

Do not implicitly:
- convert speed_magnitude to velocity_component without direction;
- convert path_length to displacement_component;
- convert displacement_component to path_length;
- convert deceleration_magnitude to signed acceleration without velocity direction;
- convert time_instant to elapsed_duration without subtraction;
- add position coordinates from different frames;
- combine velocity/acceleration components on different axes;
- interpret gram g as g-force G;
- infer initial/final temporal role from unit dimension alone.

### 5.3 Explicit conversions

An explicit server-owned conversion may be allowed when evidence is complete:
- speed magnitude + explicit direction + axis → velocity component;
- deceleration magnitude + known velocity direction + axis → signed acceleration component;
- two positions in the same frame → displacement;
- endpoint time minus start time → elapsed duration.

Every conversion creates a typed derivation record. The LLM cannot perform or attest to the conversion.

## 6. CapabilityContract

CapabilityContract is the versioned scientific contract. It is separate from the lifecycle registry.

Candidate fields:

| Contract field | Purpose |
|---|---|
| capability_id | Stable capability identifier |
| contract_version | Immutable schema/behavior version |
| subject_id | Owning Subject Engine |
| input_schema | Typed input quantity definitions |
| output_schema | Typed output quantity definitions |
| accepted_input_sets | Explicit supported input combinations |
| model_assumptions | Mathematical model and validity assumptions |
| formula_ids | Versioned formula definitions |
| unit_registry_version | Exact unit conversion contract |
| numeric_grammar_version | Accepted source token grammar |
| semantic_lexicon_version | Approved field-binding rules |
| axis_frame_policy | Frame/axis constraints |
| numeric_budget_id | Token, magnitude, precision and bit budgets |
| resource_profile_id | CPU/RSS/concurrency/timeout limits |
| verification_policy_id | Independent oracle and tolerance policy |
| release_policy_id | Mapping to canonical release states |
| dependency_profile | Standard-library/optional-library needs |
| evidence_requirements | Required source and calculation evidence |

The catalogue must expose the schema hash and version. It must not label an untyped declaration as a validated capability.

## 7. Example contract — narrow forward kinematics

Candidate capability:
- ID: physics.linear_kinematics.forward;
- version: 1.0;
- model: one-dimensional constant acceleration;
- inputs:
  - initial_velocity_component (L/T, signed, m/s);
  - acceleration_component (L/T², signed, m/s²);
  - elapsed_duration (T, nonnegative, s);
- outputs:
  - final_velocity_component (L/T, signed, m/s);
  - displacement_component (L, signed, m);
  - average_velocity_component (L/T, signed, undefined when t=0);
- assumptions:
  - acceleration constant over the interval;
  - one fixed axis and reference frame;
  - no unmodelled impulses/collisions;
  - all inputs converted exactly to SI before calculation;
- accepted input set: exactly (u,a,t);
- unknown fields: rejected;
- missing fields: rejected;
- booleans: rejected as numeric values;
- oracle: exact rational calculation for rational inputs;
- release state: only oracle-verified within the declared scope may be labelled verified.

This contract mirrors the current source behavior but does not imply it is already enforced.

## 8. Future capability contracts within the same Physics engine

Potential internal capabilities:
- physics.linear_kinematics.any_three;
- physics.piecewise_constant_acceleration;
- physics.target_position_events;
- physics.path_distance.

These are capabilities, not separate Subject Engines. Each has its own typed contract, evidence and budget. The Physics Subject Engine remains broad and topic-independent.

Do not expose future capability IDs as executable until their contract, handler, tests, oracle and resource profile are approved.

## 9. Structural schema versus semantic validation

JSON Schema/Pydantic-style structural validation can enforce:
- object shape;
- required fields;
- string/number/container types;
- array lengths;
- numeric lexical strings;
- unknown-field rejection.

It cannot by itself fully prove:
- speed versus velocity semantics;
- distance versus displacement;
- sign relative to axis;
- frame compatibility;
- exact unit conversion;
- source token binding;
- physical model assumptions.

Use two layers:
1. structural schema validation;
2. domain semantic/type validation.

Both must run before the scientific handler. The handler should receive typed, normalized quantities rather than a raw dictionary.

## 10. New owner decision D21 — Strict semantic quantity typing and coercion

**Question:** may the system implicitly coerce between quantities that share dimensions but have different physical meanings?

Options:
- **A. Strict semantic typing:** no implicit coercion; only explicit server-owned conversion rules with complete evidence are allowed.
- **B. Contextual automatic coercion:** permit inference from surrounding language without a deterministic rule.
- **C. LLM-directed coercion:** rejected for verified calculations.

Recommendation: A. A dimensionally compatible value is not necessarily semantically interchangeable. Explicit conversions (e.g. speed plus direction to velocity) must be typed, evidenced and independently validated.

Owner approval required. D21 is OPEN.

## 11. Required adversarial acceptance matrix

Future tests must include:
- same dimension, different semantic kind;
- speed versus velocity;
- distance versus displacement;
- position versus displacement;
- time instant versus elapsed duration;
- deceleration magnitude versus signed acceleration;
- same field with wrong unit dimension;
- correct dimension but wrong semantic role;
- different reference frames;
- different axes;
- explicit speed+direction conversion;
- missing direction for speed→velocity;
- explicit deceleration+velocity direction conversion;
- negative acceleration that increases speed;
- extra unknown payload field;
- missing required field;
- bool passed as numeric;
- numeric string with unsupported grammar;
- exact rational and algebraic root value representation;
- schema version mismatch;
- unit registry version mismatch;
- evidence reference stale or missing;
- resource budget absent;
- unmeasured capability cannot be promoted to production-ready.

These are test designs, not executed tests.

## 12. Batch exit gate

This research pass:
- audits the current registry/catalogue schema gap;
- separates dimensions from semantic quantity kinds;
- defines sign/frame/axis constraints;
- defines typed arithmetic and forbidden coercions;
- proposes CapabilityContract and a forward-kinematics example;
- preserves the broad Physics Subject Engine architecture;
- introduces D21.

It does not implement schemas, change registry code or approve D21.

## 13. References

1. MindLoom capability_catalog.py, main SHA fec7fbb5365bc224d9609f020cc9f830e32f90c7.
2. MindLoom engine_registry.py, main SHA 92ffa773d1ffc447bb87d98f334a791b5337991c.
3. MindLoom demand_driven_subject_engine.py, main SHA c7c86332a13e3eae19970c10f346ea555f179b51.
4. MindLoom task_planner.py, main SHA c0eaedb5f42f33ab292735fbf6defce3f5169e42.
5. MindLoom docs 40, 46, 81–84.

---

**Final status:** IN_RESEARCH / DRAFT. Typed quantity and capability contract proposed; D21 OPEN. No code, tests, dependencies, database, merge or deployment changed.

## Addendum — Batch 85 acceleration temporal semantics

The acceleration semantic type must also include temporal behavior:
- constant_acceleration_component;
- average_acceleration_component;
- instantaneous_acceleration_component;
- piecewise_constant_acceleration;
- time_dependent_acceleration_function;
- acceleration_temporal_behavior_unknown.

These share dimension L T⁻² but do not support the same equations. A bare acceleration value must not automatically be treated as constant over the interval.

See doc 88. CapabilityContract must include model-validity evidence and equation-specific assumption requirements.

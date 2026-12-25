# 29 — QuestionRouter Grounding, Quantity Semantics & Unit Safety Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Natural-Language Input Grounding and Unit Semantics  
**Document ID:** MINDLOOM-ROUTER-GROUNDING-029  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded; no routing code changed  
**Parent documents:** 00–28 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** QuestionRouter's contract prompt, numeric grounding algorithm, field/unit association, semantic defaults, sign interpretation, Bengali/English units and shared-tool claims for the linear_kinematics route.  
**Change type:** Documentation only. No application code, prompt, test, dependency, database, merge or deployment changed.

---

## 0. Executive findings

1. QuestionRouter's current direct capability contract contains only required/optional field-name sets. For linear_kinematics it lists initial_velocity_m_s, acceleration_m_s2 and time_s, but no field types, units or unit-conversion rules.
2. The model is instructed to use only values explicitly present in the question and not invent missing values. This is a useful conservative rule.
3. The post-model grounding check counts numeric literals in the question and verifies that each numeric payload value appears in that multiset. It does not verify that the number is assigned to the correct physical field.
4. The grounding check does not parse or validate unit tokens. A number with the wrong unit can still pass. For example, 36 km/h could be returned as 36 m/s and pass the numeric-presence check.
5. The check does not perform deterministic unit conversion. If the model converts 36 km/h to 10 m/s, the value 10 is absent from the question and the route is rejected.
6. The grounding check accepts some string payloads when the normalized string is a substring of the question. It does not enforce numeric field types. A value such as "5 seconds" may pass grounding but later fail when the handler converts it to float.
7. Semantic zero values such as “from rest” are not numeric tokens. The current grounding algorithm therefore rejects a model-supplied zero unless the learner literally wrote 0.
8. The sign of acceleration is not verified against phrases such as “slowing down” or “decelerating”. A wrong sign can pass if the magnitude appears in the question.
9. The current unitless contract can confuse a distance, speed, acceleration and time when the question contains several numbers. Presence in the question is not proof of correct semantic association.
10. The prompt says OCR and document capabilities are global tools. The actual EngineRegistry has three callable tools (safe_arithmetic, symbolic_math, graph_engine); OCR/document ingestion are separate modules without a callable EngineRegistry registration. This prompt statement overstates current tool availability.
11. The existing QuestionRouter test checks one valid SI-unit linear_kinematics example and one invented numeric value. It does not test unit conversion, wrong-field assignment, “from rest”, deceleration sign, Bengali unit phrases or ambiguous dimensions.

---

## 1. Current QuestionRouter contract

The static Physics contract declares:
- domain_query: required query;
- projectile_motion: speed_m_s, angle_deg; optional gravity_m_s2, initial_height_m;
- linear_kinematics: initial_velocity_m_s, acceleration_m_s2, time_s;
- work_and_energy: force_n, displacement_m, mass_kg, speed_m_s; optional angle_deg.

For linear_kinematics, the contract is a pair of field-name sets. It does not state:
- JSON value types;
- units;
- whether values may be signed;
- whether values are magnitudes or signed components;
- how to treat “from rest”;
- how to interpret “slowing down”;
- accepted unit aliases;
- conversion factors;
- missing-unit behavior.

The prompt asks the model to return only values explicitly present in the question. This prevents some invented values but does not provide a typed quantity parser.

---

## 2. Current grounding algorithm

After the model returns JSON:
1. required keys must be present;
2. payload keys must be within required/optional sets;
3. the question's numeric literals are extracted by regex;
4. Bengali digits are translated to ASCII digits before extraction;
5. numbers are normalized through Decimal strings and counted;
6. each numeric payload value consumes one matching number from the counter;
7. string payloads are accepted if numeric text matches or the normalized string is a substring of the normalized question;
8. lists/dictionaries are recursively checked;
9. if any value is not grounded, engine_capability and engine_payload are cleared.

### 2.1 What this protects against

- model invents a new numeric value absent from the question;
- model combines separate question numbers into a new arithmetic expression;
- duplicate use of a numeric literal beyond its count is rejected;
- Bengali numeral tokens can be compared after digit translation.

### 2.2 What this does not protect against

- wrong number-to-field association;
- wrong unit-to-field association;
- incorrect sign interpretation;
- unit conversion error;
- semantic defaults such as “from rest”;
- string values that are substrings but not valid numeric payloads;
- wrong semantic role for a number (distance mistaken for initial velocity);
- ambiguous units such as minutes vs seconds;
- unsupported units.

Numeric grounding is evidence that a number occurred in the question, not evidence that the model understood its physical meaning.

---

## 3. Concrete failure scenarios

| Student question | Current risk | Safe behavior required |
|---|---|---|
| “Initial velocity 10 m/s, acceleration 2 m/s², time 5 s” | Current test covers a similar SI case; field association still relies on model output | Preserve source spans and verify each field/unit |
| “A car starts from rest and accelerates at 2 m/s² for 5 s” | zero is not present as a numeric token, so the route may be cleared | Apply a reviewed semantic rule from_rest → initial_velocity=0 |
| “A car moves at 36 km/h, accelerates at 2 m/s² for 5 s” | 36 may be treated as 36 m/s; converting to 10 m/s fails the current numeric-presence check | Parse 36 + km/h, then apply a deterministic approved conversion or ask |
| “A car travels 10 m, accelerates at 2 m/s² for 5 s” | 10 may be incorrectly assigned to initial_velocity_m_s | Reject distance as a velocity input; require a velocity quantity |
| “A car moving at 10 m/s slows down at 2 m/s² for 3 s” | +2 may be assigned as acceleration even though deceleration should oppose velocity | Apply a documented sign convention or ask clarification |
| “A car moves at 10 m/s for 5 minutes” | 5 may be treated as 5 seconds | Convert minutes deterministically or ask |
| “A car starts from rest and slows down” | required acceleration/time may be absent | Ask for missing values; do not invent them |
| Bengali: “স্থির অবস্থা থেকে ২ মি/সে² ত্বরণে ৫ সেকেন্ড” | semantic zero and Bengali unit aliases are not modelled in the contract | Use approved Bengali phrase/unit mapping and preserve evidence |
| Bengali: “৩৬ কিমি/ঘণ্টা বেগে...” | no deterministic km/h normalization | Convert via approved fixed rule or ask |

---

## 4. Proposed quantity-evidence model

Do not pass the LLM's raw engine_payload directly to the handler.

The route should preserve a separate quantity evidence record for each required field:

| Field | Purpose |
|---|---|
| field_id | Canonical capability input field |
| source_text | Exact source phrase, e.g. “36 km/h” |
| source_span | Start/end character offsets in the original question |
| raw_numeric_value | Parsed numeric value before conversion |
| source_unit | Unit parsed from the original phrase |
| canonical_value | Value after deterministic normalization |
| canonical_unit | Expected unit from InputContract |
| conversion_rule_id | Exact approved conversion, or NONE |
| semantic_rule_id | For phrases such as “from rest” |
| grounding_state | GROUNDED, AMBIGUOUS, UNSUPPORTED_UNIT, MISSING |

The handler receives only canonical values after the evidence record has passed deterministic validation. The evidence record remains attached to ExecutionContext for audit and lesson explanation.

The LLM may propose the field mapping, but a deterministic verifier must confirm:
- the source span exists exactly in the original question;
- the number and unit are parsed from that span;
- the field accepts that dimension;
- the conversion rule is approved;
- the normalized value passes Pydantic input validation.

---

## 5. Unit policy for the first slice

### 5.1 Conservative initial scope

First release should accept canonical SI units:
- velocity: m/s;
- acceleration: m/s²;
- time: seconds.

If the learner uses another unit, do not silently reinterpret the number. Either:
- apply a reviewed deterministic conversion adapter; or
- ask the learner to convert/provide SI units.

### 5.2 Candidate deterministic conversions for later approval

Examples:
- km/h to m/s: multiply by 5/18;
- cm/s to m/s: multiply by 1/100;
- minutes to seconds: multiply by 60;
- hours to seconds: multiply by 3600.

The conversion table must be dimension-specific, versioned and tested. Do not let the language model calculate conversion factors.

Do not add Pint for the first three-field capability. A small reviewed conversion table is sufficient if the owner approves these units. More complex unit systems can use the existing optional Pint group later.

### 5.3 Preserve provenance

For every conversion, retain:
- original value/unit;
- normalized value/unit;
- conversion rule ID/version;
- source span.

The lesson may then explain “36 km/h = 10 m/s” with an auditable conversion rather than silently changing the input.

---

## 6. Semantic defaults and sign conventions

### 6.1 “From rest”

A reviewed phrase rule may map:
- English: “from rest”, “starts at rest”, “initially at rest”;
- Bengali: “স্থির অবস্থা থেকে”, “প্রথমে স্থির ছিল”;

to initial_velocity=0, with a semantic_rule_id and exact source phrase. This is not an invented number; it is a deterministic domain interpretation.

### 6.2 “Constant velocity”

“Constant velocity” can imply zero acceleration under a fixed one-dimensional direction. “Constant speed” alone does not necessarily imply zero acceleration if direction changes. Do not treat the two phrases as interchangeable.

### 6.3 “Slowing down” / deceleration

The sign depends on the chosen positive axis and initial direction. For a one-dimensional example, the product must define a convention such as:
- positive axis follows the initial direction of motion;
- slowing down means acceleration opposes initial velocity.

If direction is unclear or motion is multidimensional, ask for clarification rather than guessing.

### 6.4 Signed velocity

A speed is nonnegative magnitude; velocity is signed. Do not silently use a speed magnitude as a signed velocity when direction is material.

---

## 7. Safe extraction pipeline

Proposed pipeline:

1. QuestionRouter identifies subject/intent and proposes candidate capability.
2. A quantity parser extracts number+unit spans from the original question.
3. A field mapper associates quantity mentions with input fields using capability schema and question context.
4. A deterministic grounding verifier confirms exact spans, units and field dimensions.
5. A deterministic unit normalizer converts supported units to canonical units.
6. Semantic aliases such as “from rest” are applied only through reviewed phrase rules.
7. Pydantic InputModel validates canonical values.
8. TaskPlanner binds the normalized payload and evidence digest to manifest/schema hash.
9. Runtime Admission executes the capability.
10. ExecutionContext retains source evidence for the lesson and audit record.

If any field is ambiguous:
- do not call the handler;
- request one concise clarification or use domain_query/explanation;
- preserve the missing/ambiguous field reason.

---

## 8. Required route tests

Positive:
- SI velocity/acceleration/time;
- Bengali digits and SI units;
- “from rest” semantic zero;
- supported unit conversion with exact conversion rule;
- negative acceleration with explicit deceleration context;
- zero initial velocity stated numerically.

Negative/ambiguous:
- distance token offered as velocity;
- speed without direction where sign matters;
- “constant speed” without straight-line assumption;
- minutes interpreted as seconds;
- unsupported unit;
- conversion value invented by model;
- duplicate numeric values assigned to wrong fields;
- missing time;
- numeric string payload;
- source span absent;
- wrong sign for slowing down;
- extra unrelated numbers in question.

Every test must inspect:
- selected capability;
- raw quantity evidence;
- normalized payload;
- conversion/semantic rule IDs;
- final handler input;
- rejection/clarification reason.

---

## 9. Global tool prompt correction

QuestionRouter currently says shared graph, diagram, arithmetic, OCR and document capabilities are global tools. The current EngineRegistry only exposes three callable tools:
- safe_arithmetic;
- symbolic_math;
- graph_engine.

Diagram generation has a separate module/path. PDF ingestion and OCR modules exist but are not registered as callable EngineRegistry tools or exposed through the current API upload path.

The prompt should describe only tools that are actually registered and admitted. Do not tell the model that OCR/document tools are callable until they have a real adapter, schema, dependency readiness, worker boundary and route.

This is a prompt-truthfulness issue, not a request to implement OCR now.

---

## 10. Audit limitations and next batch

This audit inspected QuestionRouter source and its unit tests. It did not:
- run a live LLM routing request;
- measure route extraction accuracy;
- add a quantity parser;
- implement unit conversion;
- authorize a semantic phrase dictionary;
- change global tool prompts.

**Next batch:** design the exact QuantityEvidence and deterministic unit-normalization contract for linear_kinematics, including Bengali/English source spans and semantic aliases. Then define a minimal evaluation corpus to measure false field assignments, false conversions and unnecessary clarifications. No code changes until owner approval.

**Current conclusion:** the current numeric-presence check prevents some invented values but does not prove correct field/unit meaning. The first vertical slice needs quantity-aware grounding and deterministic normalization before the Pydantic model receives canonical SI inputs.

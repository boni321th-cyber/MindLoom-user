# 30 — QuantityEvidence & Deterministic Unit-Normalization Contract

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Quantity Grounding Contract Design  
**Document ID:** MINDLOOM-QUANTITY-EVIDENCE-030  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — proposed shared input-grounding contract; not implemented or approved  
**Parent documents:** 00–29 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** generic quantity mention extraction, field assignment evidence, deterministic unit normalization, semantic aliases, signed-direction policy and evaluation corpus for linear_kinematics.  
**Change type:** Documentation only. No application code, parser, prompt, test, dependency, database, merge or deployment changed.

---

## 0. Executive recommendation

Do not let the language model directly invent canonical numeric values for a capability payload.

Use a two-stage process:
1. deterministic parser extracts quantity mentions (number + unit + exact source span);
2. the model proposes which mention belongs to which capability field, but deterministic validation checks dimension, unit, sign and source span before normalization.

The model may identify intent and field association. It must not perform unit conversion or silently assign semantic defaults. Those operations belong to a reviewed deterministic normalizer.

This should be a shared QuantityEvidence utility, not a new Subject Engine or topic-specific parser.

---

## 1. Data model

### 1.1 QuantityMention

A parser-created quantity mention:

| Field | Type | Purpose |
|---|---|---|
| mention_id | Stable ID within request | Reference from router output |
| start_char | Integer | Start offset in original question |
| end_char | Integer | End offset in original question |
| raw_text | String | Exact source substring |
| raw_number_text | String | Exact numeric token before conversion |
| normalized_number_text | String | Digit-normalized token (e.g. Bengali digits to ASCII) |
| raw_unit_text | String or null | Exact unit substring |
| unit_id | Canonical enum or UNKNOWN | Parsed unit identity |
| dimension | velocity, acceleration, time, length, mass, etc. | Prevent cross-dimension assignment |
| sign | positive, negative, explicit_zero, unsigned | Preserve signed semantics |
| parse_status | PARSED, AMBIGUOUS, UNSUPPORTED_UNIT, INVALID | Parser result |

### 1.2 FieldAssignment

A model-proposed, deterministic-verified mapping:

| Field | Type | Purpose |
|---|---|---|
| field_id | Canonical input field | e.g. initial_velocity_m_s |
| mention_id | QuantityMention reference or null | Source quantity |
| semantic_rule_id | Rule ID or null | e.g. FROM_REST_ZERO_V1 |
| canonical_value_text | Exact decimal/rational text | Value after normalization |
| canonical_unit_id | Canonical unit | e.g. velocity.m_per_s |
| conversion_rule_id | Rule ID or NONE | Exact conversion provenance |
| grounding_state | GROUNDED, AMBIGUOUS, MISSING, REJECTED | Admission status |

### 1.3 QuantityEvidenceReceipt

The immutable receipt attached to ExecutionContext:
- original question digest;
- parser version;
- mention list;
- field assignments;
- unit normalization version;
- semantic rule IDs;
- normalized payload digest;
- schema/manifest hash.

Avoid persisting the entire raw learner question in a long-lived audit store unless required by the privacy/retention policy. A source span plus request digest may be sufficient for some cases; exact retention must be reviewed.

---

## 2. Deterministic extraction rules

The parser should:
- normalize Bengali digits to ASCII while preserving raw_text;
- recognize signed integers and decimal numbers;
- preserve leading sign and decimal separator;
- parse adjacent/nearby unit tokens;
- record exact character spans;
- avoid substring-only matching;
- reject ambiguous unit abbreviations;
- never infer a missing quantity;
- never treat every number as interchangeable.

The parser should not attempt full natural-language understanding. It extracts candidate quantities; the model maps them to fields; deterministic validators decide whether the mapping is valid.

### 2.1 Supported first-slice quantity dimensions

- velocity;
- acceleration;
- time.

A number with length dimension cannot be assigned to velocity, even if its numeric value appears in the question.

### 2.2 Ambiguous unit handling

- "m" alone can mean metre in a length context or minute in an ambiguous shorthand; do not accept it as a time unit without an approved alias/context.
- "s" is seconds only when attached to a quantity/context that supports time.
- "m/s" and "m/s²" are different dimensions and must not be confused.
- superscript ², caret notation ^2 and common slash notation may normalize to the same acceleration unit only through an explicit parser rule.
- unsupported unit strings remain UNSUPPORTED_UNIT.

---

## 3. First-slice unit registry

### 3.1 Canonical units

| Dimension | Canonical unit ID | Canonical symbol |
|---|---|---|
| Velocity | velocity.m_per_s | m/s |
| Acceleration | acceleration.m_per_s2 | m/s² |
| Time | time.second | s |

### 3.2 Candidate aliases

English:
- velocity: m/s, mps, metres per second, meters per second;
- acceleration: m/s², m/s^2, metres per second squared, meters per second squared;
- time: s, sec, second, seconds.

Bangla:
- velocity: মি/সে, মিটার/সেকেন্ড;
- acceleration: মি/সে², মি/সে^2, মিটার/সেকেন্ড²;
- time: সেকেন্ড.

The alias corpus must be reviewed by Bangla language/domain reviewers. Do not assume every local abbreviation is unambiguous.

### 3.3 Optional conversions requiring owner approval

If the first slice supports common non-SI units, use exact rational conversion factors:

| Source unit | Target | Exact factor |
|---|---|---:|
| km/h | m/s | 5/18 |
| cm/s | m/s | 1/100 |
| cm/s² | m/s² | 1/100 |
| minute | second | 60 |
| hour | second | 3600 |

Examples:
- 36 km/h × 5/18 = 10 m/s;
- 250 cm/s × 1/100 = 2.5 m/s;
- 2 cm/s² × 1/100 = 0.02 m/s²;
- 5 minutes × 60 = 300 seconds.

Do not let the LLM perform these conversions. The normalizer applies a versioned rational factor and records conversion_rule_id. Convert to float only after the canonical value passes magnitude and precision bounds.

If the owner chooses SI-only for the first slice, all non-SI units return UNSUPPORTED_UNIT and trigger one concise clarification.

---

## 4. Semantic aliases

Some physical values can be expressed without numeric tokens. They require reviewed, deterministic rules.

### 4.1 From rest

Candidate phrase aliases:
- English: "from rest", "starts at rest", "initially at rest";
- Bangla: "স্থির অবস্থা থেকে", "প্রথমে স্থির ছিল".

Rule:
- field_id=initial_velocity_m_s;
- canonical_value=0;
- semantic_rule_id=FROM_REST_ZERO_V1;
- source phrase span retained.

This is a semantic interpretation, not an invented numeric literal.

### 4.2 Constant velocity

"Constant velocity" under a fixed one-dimensional direction can imply zero acceleration. "Constant speed" alone is not equivalent because direction may change.

Only accept a zero-acceleration semantic rule when the question explicitly establishes constant velocity/straight-line direction.

### 4.3 Deceleration

Candidate rule:
- positive axis follows the initial direction of motion;
- "slowing down" means acceleration opposes initial velocity;
- if initial velocity is positive under this convention, acceleration is negative.

If direction or sign is ambiguous, request clarification. Preserve explicit signed numeric acceleration if the learner provides it.

Do not infer sign from the word "deceleration" alone when direction conventions are not established.

---

## 5. Model interaction contract

The model should not return normalized numeric values as the source of truth.

Instead it receives:
- original question;
- list of parser-created QuantityMention IDs and dimensions;
- selected capability's required field descriptions and units;
- supported semantic rule IDs.

It returns:
- selected capability;
- field_id → mention_id mapping;
- optional semantic_rule_id for fields with no numeric mention;
- ambiguity/clarification status.

The deterministic layer then:
1. verifies mention IDs exist;
2. verifies source spans match the original question;
3. checks dimension compatibility;
4. checks unit alias is approved;
5. applies exact rational conversion;
6. applies reviewed semantic aliases;
7. validates canonical values with Pydantic InputModel;
8. emits engine_payload plus QuantityEvidenceReceipt.

The model cannot override the conversion factor, change the source unit, or create a new mention.

---

## 6. Linear-kinematics assignment rules

| Input field | Accepted dimension | Required semantics |
|---|---|---|
| initial_velocity_m_s | velocity | Signed velocity or reviewed from-rest alias |
| acceleration_m_s2 | acceleration | Signed acceleration or reviewed deceleration/constant-velocity rule |
| time_s | time | Nonnegative elapsed duration |

Reject:
- length assigned to velocity;
- velocity assigned to acceleration;
- time assigned to any other field;
- unsupported unit;
- missing required field;
- model-provided numeric value with no source mention or semantic rule;
- duplicate mention assigned to multiple fields unless explicitly allowed by contract;
- sign interpretation not supported by source phrase/convention.

---

## 7. Error/clarification policy

| State | Action |
|---|---|
| GROUNDED | Continue to Pydantic validation |
| MISSING | Ask for the one missing essential quantity |
| AMBIGUOUS | Ask one concise clarification |
| UNSUPPORTED_UNIT | Ask for canonical unit or supported conversion |
| DIMENSION_MISMATCH | Reject mapping and explain expected dimension |
| SIGN_AMBIGUOUS | Ask direction/sign clarification |
| INVALID | Reject before handler execution |

Do not fall back to an invented zero or arbitrary unit. Do not silently switch to a direct calculation if a required field is missing.

A conceptual explanation may still be generated without executing the calculation capability, but it must be labelled as no_engine_result or general_model_explanation.

---

## 8. Evaluation corpus design

Create a hand-labelled route corpus before implementation. Each example includes:
- exact question;
- language;
- quantity mention spans;
- expected dimensions/units;
- expected field assignment;
- expected normalized values;
- expected semantic rule IDs;
- expected route/clarification result.

Corpus strata:
1. English SI units;
2. Bangla SI units and Bengali numerals;
3. supported non-SI conversions (only if approved);
4. semantic zero ("from rest");
5. deceleration/sign;
6. missing units;
7. wrong-dimension distractor numbers;
8. repeated numbers;
9. unsupported/ambiguous abbreviations;
10. mixed units;
11. negative values;
12. adversarial/instruction-like text inside the question.

Metrics:
- exact field-assignment accuracy;
- unit-dimension accuracy;
- normalized numeric exactness/tolerance;
- false accepted route rate;
- wrong-field assignment rate;
- wrong-sign rate;
- false conversion rate;
- clarification precision/recall;
- unsupported-unit rejection correctness.

Safety target for the curated test corpus:
- zero false-accepted wrong-dimension assignments;
- zero false-accepted unsupported units;
- zero invented numeric values;
- zero unapproved conversions.

The corpus is a test artifact, not a source of production topics or hard-coded topic engines.

---

## 9. Integration with the canonical capability contract

QuantityEvidence belongs to the generic input-grounding/runtime layer.

CapabilitySpec should reference:
- input model;
- canonical unit per numeric field;
- allowed unit aliases/conversions;
- semantic rule IDs;
- required evidence policy.

CapabilityCatalog serializes the contract/version. QuestionRouter receives the compact field/unit projection. TaskPlanner binds the evidence receipt digest to the manifest hash. Runtime Admission validates the normalized payload. Teaching Delivery can explain any conversion or semantic assumption.

Do not store unit maps separately in QuestionRouter, handler, API and frontend.

---

## 10. Audit limitations and next batch

This document proposes a generic quantity evidence and normalization contract. It did not:
- implement a parser;
- approve non-SI units;
- approve Bengali alias lists;
- change QuestionRouter;
- run a labelled routing corpus;
- benchmark parsing overhead.

**Next batch:** create the hand-labelled English/Bangla evaluation corpus specification and quantify the minimum evidence needed to trust field assignment. Include hard negatives for wrong units, wrong field, semantic zero and deceleration sign. Then decide which unit conversions belong in the first slice. No code changes until owner approval.

**Current conclusion:** a numeric multiset check is not sufficient for physics input grounding. The learner's number, unit, field, sign and source span must stay connected until deterministic normalization produces the canonical Pydantic payload.

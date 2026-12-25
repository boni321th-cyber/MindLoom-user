# 59 — Question Numeric-Token & Unit-Evidence Pipeline Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 56 — user-question numeric token, semantic mapping and unit audit  
**Document ID:** MINDLOOM-NUMERIC-INPUT-PIPELINE-059  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source gaps confirmed; replacement contract proposed  
**Parent documents:** 00, 34, 38, 40, 46, 50, 55, 56, 57, 58  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch inspected:** main  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The original learner's numeric values are not submitted as structured JSON numbers. The public lesson API accepts one question string. This means the original text—including its decimal notation and units—survives the API's initial Pydantic validation as text.

The loss and ambiguity happen later:
1. an LLM extracts a JSON engine_payload from the question;
2. Python json.loads converts JSON integers to int and real numbers to float;
3. QuestionRouter checks numeric presence with a limited regular expression;
4. the LLM-produced payload is passed to the subject engine;
5. the Physics handler converts values to float and interprets them as SI values based on field names.

A source audit confirms:
- the regex supports only ASCII-style signed integers/decimals after translating Bengali digits;
- it does not correctly parse scientific notation, grouping separators, leading-decimal notation or Unicode minus;
- decimal normalization removes trailing-zero precision metadata;
- numeric grounding checks whether a value appears anywhere in the question, not whether it belongs to the correct semantic field;
- the Physics capability contract has no unit field or unit evidence;
- the execution path validates capability declaration and output, but does not enforce a typed quantity schema for input values.

This creates concrete failure modes:
- a Unicode minus can be lost and a negative quantity can be treated as positive;
- 1e-3 can be split into 1 and 3 rather than one scientific-notation token;
- 1,000 can be split into 1 and 000;
- .5 is not captured;
- 1.20 is normalized to 1.2, losing the trailing-zero precision signal;
- a value of 60 from “60 km/h” can be grounded and passed into a field named initial_velocity_m_s without proving unit conversion. The handler then treats it as 60 m/s.
- a correctly converted value such as 16.67 m/s from 60 km/h may fail the numeric-presence check because 16.67 does not appear in the original question.

**Recommended architecture:** a deterministic, source-span-preserving numeric/unit scanner creates token IDs and exact value evidence. The LLM maps semantic fields to token IDs; it must not invent or reformat numeric values. A deterministic server-side normalizer validates dimensions/units and constructs the canonical engine payload.

## 1. Source files and exact revisions inspected

| Source | Branch | Blob SHA | Audit scope |
|---|---|---|---|
| api/index.py | main | c288ab37654eb93cd88c575644b135dcce62fdee | LessonRequest and /api/lesson |
| src/engines/question_router.py | main | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | LLM extraction, number regex and grounding |
| src/engines/task_planner.py | main | c0eaedb5f42f33ab292735fbf6defce3f5169e42 | Plan binding |
| src/engines/execution_orchestrator.py | main | 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124 | Plan and output validation |
| src/engines/engine_registry.py | main | 92ffa773d1ffc447bb87d98f334a791b5337991c | Required-field-only registry validation |
| src/engines/demand_driven_subject_engine.py | main | c7c86332a13e3eae19970c10f346ea555f179b51 | Capability required-field validation |
| src/engines/global_core.py | main | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | Subject capability routing |
| src/engines/physics_engine.py | main | 532ac1668edc4c65babfef0f270a6125536a85d2 | Float conversion and kinematics execution |

These are source snapshots on main, not evidence that a deployed Render service runs the same commit.

## 2. API input boundary

### 2.1 LessonRequest

In api/index.py, LessonRequest contains:
- question: string, minimum length 1, maximum length 6000;
- subject: bounded enum-like string;
- level: optional beginner/intermediate/advanced value.

It does not accept typed physics numeric fields such as initial_velocity_m_s, acceleration_m_s2 or time_s.

### 2.2 Consequence

The learner's numeric lexemes are embedded inside question text. For example:
- 1.20 m/s;
- ১.২০ মি/সে;
- 1e-3 m/s;
- −2 m/s;
- 1,000 m.

The public API receives these as characters inside a string. Adding Decimal fields to LessonRequest alone would not solve the current natural-language extraction path. The source text already contains the evidence; the system needs to preserve and map it rather than asking the LLM to reconstruct numeric values.

## 3. QuestionRouter numeric extraction audit

### 3.1 Current source behavior

QuestionRouter:
- sends the full question to the AI model;
- requests JSON fields including engine_capability and engine_payload;
- parses the response using json.loads(raw);
- stores the model-produced engine_payload;
- scans the original question using a regex;
- normalizes numeric values through Decimal(str(value)).normalize() and format(..., "f");
- uses a Counter to ensure extracted values appear in the question;
- accepts a payload when required keys are present, no unapproved keys exist, and each value is “grounded”.

The regex in source is:

    (?<![\w.])[+-]?\d+(?:\.\d+)?

Before matching, Bengali digits ০–৯ are translated to ASCII digits 0–9.

### 3.2 Confirmed parser behavior examples

The same regex/normalization behavior was reproduced in an isolated local Python check. This was not a repository test.

| Original question token | Current extracted tokens | Problem |
|---|---|---|
| 1e-3 | 1 and 3 | Scientific notation is split |
| ১.২০ | 1.20, normalized to 1.2 | Trailing zero/precision signal lost |
| 1,000 | 1 and 000, normalized to 1 and 0 | Grouped integer not recognized |
| .5 | no token | Leading-decimal form rejected |
| −2 (U+2212 minus) | 2 | Sign is lost |
| 1.20 | 1.20, normalized to 1.2 | Numeric value matches but original lexeme is discarded |

### 3.3 Additional limitations

- The pattern does not parse scientific exponent syntax such as 1e-3 or 1E+6.
- It does not parse multiplication notation such as 1×10⁻³.
- It does not distinguish grouping comma from decimal comma.
- It does not recognize Bengali decimal/grouping conventions as a grammar.
- It does not preserve the original start/end character offsets.
- It does not retain unit text as structured evidence.
- It does not distinguish a number used as a year, count, time, speed, acceleration or unrelated value except through the LLM's payload mapping.
- It does not semantically bind a numeric token to a field; it only checks that the number appears somewhere in the question.

## 4. Semantic field and unit-binding gap

### 4.1 Physics contract

QuestionRouter's Physics contract defines:
- linear_kinematics requires initial_velocity_m_s, acceleration_m_s2 and time_s;
- optional fields are empty;
- no unit field or source-token reference is present.

The prompt asks the LLM to copy values explicitly present in the question. It does not define a deterministic unit-conversion stage.

### 4.2 Concrete unit ambiguity

Question: “A car moves at 60 km/h. Find its displacement after 10 s.”

If the LLM emits:
- initial_velocity_m_s = 60;
- time_s = 10;

the numeric-presence check may accept the values because 60 and 10 appear in the question. But the handler interprets 60 as metres per second, not kilometres per hour.

If the LLM instead converts 60 km/h to approximately 16.67 m/s, the value 16.67 does not appear in the original question and may fail the numeric-presence check.

This means the current grounding rule can reject a correct conversion and accept an incorrect unit interpretation.

### 4.3 Presence is not semantic grounding

The current numeric check does not prove:
- which number is initial velocity;
- which number is acceleration;
- which number is time;
- whether the sign is correct;
- whether the unit is compatible;
- whether the value was converted correctly;
- whether two identical numeric tokens refer to different quantities.

A model can map an existing number to the wrong field and still pass presence-only grounding.

## 5. Downstream input validation audit

### 5.1 TaskPlanner

TaskPlanner checks whether the requested capability is declared in the subject catalogue and includes the route's engine_payload as an executable candidate. It does not type-check physical quantities or validate units/ranges.

### 5.2 ExecutionOrchestrator

ExecutionOrchestrator:
- verifies the plan matches the route and current capability catalogue;
- executes the selected capability;
- invokes EngineOutputValidator on successful results.

It does not independently validate the semantic mapping of raw question numbers to typed physical quantities before execution.

### 5.3 EngineRegistry and DemandDrivenSubjectEngine

The generic registry/capability lifecycle checks:
- payload is a dictionary;
- required field names are present;
- capability is registered and available.

It does not enforce a per-field numeric type, unit, dimension, exponent, magnitude or provenance schema.

### 5.4 PhysicsEngine

The current handler converts values using float(value), rejects bool, checks finiteness and requires t ≥ 0. It then treats the values as SI units according to field names.

This downstream conversion cannot recover:
- original decimal trailing zeros;
- original exponent notation;
- a Unicode minus that was already lost;
- a unit that was not parsed;
- a number mapped to the wrong semantic field.

## 6. JSON parsing clarification

Python's official JSON documentation states that default JSON decoding maps integer tokens to int and real-number tokens to float. It also provides parse_float and parse_int hooks that receive the original JSON number text and can construct Decimal or another representation.

Official reference: https://docs.python.org/3.12/library/json.html

However, in MindLoom's current public lesson endpoint, the user's numbers are inside a question string, not separate JSON numeric values. Therefore:
- the user lexeme survives as text at the API boundary;
- the model-generated engine_payload is a separate JSON document parsed by json.loads;
- parse_float=Decimal on the model response could preserve the model's JSON numeric token, but it would not recover the original learner token or prove semantic correctness;
- the better source of truth is a deterministic scanner over the original question string.

Python Unicode support provides decimal/digit/numeric character properties and normalization facilities through unicodedata:
https://docs.python.org/3.12/library/unicodedata.html

Use Unicode properties carefully; do not normalize the entire question with NFKC and lose original offsets or transform superscript unit symbols into standalone numbers. Preserve original text and use normalized views only for matching.

## 7. Proposed source-preserving numeric evidence pipeline

### 7.1 Stage A — Deterministic lexical scan

Scan the original question string and produce immutable numeric token records.

Proposed token fields:
- token_id;
- raw_lexeme;
- normalized_lexeme;
- exact_decimal_or_rational_value;
- original start/end code-point offsets;
- sign token and sign code point;
- decimal separator;
- exponent text/value;
- grouping style;
- unit raw text;
- unit normalized alias;
- surrounding context span;
- source language hint;
- parser version.

No numeric value should be silently normalized without retaining raw_lexeme.

### 7.2 Stage B — Unit tokenization

Attach a unit token or unit expression to each numeric token where the grammar supports it.

Examples:
- m, meter, metre, মিটার;
- km, kilometer, কিমি;
- m/s, m s−1, মি/সে;
- km/h, কিমি/ঘণ্টা;
- m/s², m/s^2, মি/সে².

This is a candidate alias inventory, not an approved conversion catalogue. Ambiguous grouping/decimal notation or unknown units must trigger clarification rather than guessing.

### 7.3 Stage C — LLM semantic mapping by token ID

The LLM should return mappings such as:
- initial_velocity → token_id N2;
- acceleration → token_id N4;
- elapsed_time → token_id N5.

It must not return numeric literals for deterministic engine input. It may propose a semantic role and unit interpretation, but the server validates them.

### 7.4 Stage D — Deterministic quantity normalization

A trusted server component:
- resolves the unit alias;
- validates physical dimension;
- applies only approved exact conversion factors;
- preserves source token and conversion provenance;
- computes canonical exact Decimal/Fraction value;
- converts to float only at the handler boundary if that capability requires float.

If unit conversion is not approved for the requested unit, the system must ask for an accepted unit or clarify. Do not interpret a value as SI merely because the engine field name ends in _m_s.

### 7.5 Stage E — Typed QuantityEvidence

A proposed QuantityEvidence record should contain:
- raw value token and source span;
- exact decimal/rational value;
- source unit and canonical unit;
- physical dimension;
- conversion factor and conversion policy version;
- semantic field role;
- parser/normalizer version;
- evidence status;
- ambiguity/uncertainty notes.

This should extend the existing QuantityEvidence direction in doc 34, not create a competing evidence schema.

### 7.6 Stage F — Server-built engine payload

The server builds the numeric engine payload from validated QuantityEvidence records. The model cannot override the numeric value or unit.

The engine receives:
- canonical numeric value;
- unit/dimension contract;
- source evidence reference;
- numeric policy/model profile version.

This maintains topic-independent Subject Engines and avoids model-generated numeric literals becoming trusted calculation inputs.

## 8. Unicode and numeric grammar requirements

The first parser version should explicitly specify:
- Bengali digits ০–৯ and ASCII digits;
- Unicode minus U+2212 and approved minus variants;
- plus sign;
- decimal point;
- leading-decimal values such as .5;
- scientific notation 1e-3 and 1E+6;
- multiplication/power notation such as 1×10⁻³ if supported;
- thousands grouping, including Bangladesh/Indian grouping patterns;
- ambiguity policy for comma decimal separators;
- exact fraction notation such as 1/2 if supported;
- superscript digits in units, kept distinct from numeric literals;
- whitespace and nonbreaking spaces;
- Bengali and English unit aliases.

Do not claim “full Unicode numeric support” just because Bengali digits are translated. The parser needs an explicit grammar, supported locale conventions and adversarial acceptance corpus.

## 9. Required acceptance matrix

No tests were added or run. These are future acceptance requirements.

| ID | Input | Expected behavior |
|---|---|---|
| NT-01 | 1.20 | Preserve raw token and three significant digits |
| NT-02 | ১.২০ | Preserve Bengali raw token; normalized exact value 1.20 |
| NT-03 | −2 | Preserve negative sign; never silently convert to +2 |
| NT-04 | -2 | Same semantic value as NT-03, distinct raw lexeme |
| NT-05 | .5 | Parse as exact 0.5 while retaining raw form |
| NT-06 | 1e-3 | Parse as one token with exponent −3 |
| NT-07 | 1×10⁻³ | Parse only if the chosen scientific-notation grammar supports it |
| NT-08 | 1,000 | Apply explicit grouping policy; do not split into 1 and 0 |
| NT-09 | ১,০০,০০০ | Apply Bangladesh/Indian grouping policy or request clarification |
| NT-10 | 1,20 (comma ambiguous) | Do not guess decimal vs grouping |
| NT-11 | 60 km/h | Keep 60 and km/h linked; no implicit SI interpretation |
| NT-12 | 60 km/h → m/s | Convert only through approved exact unit factor and record provenance |
| NT-13 | repeated 2 values for different fields | Preserve occurrence IDs; map each field to the correct occurrence |
| NT-14 | same number appears in unrelated context | Presence alone must not validate semantic field assignment |
| NT-15 | model emits 16.67 for question containing 60 km/h | Server validates conversion evidence; does not reject solely for token mismatch or accept without conversion proof |
| NT-16 | model emits wrong sign | Reject against raw token evidence |
| NT-17 | unknown unit | Ask clarification or return unsupported-unit status |
| NT-18 | non-finite or malformed model JSON number | Reject before capability execution |
| NT-19 | huge coefficient/exponent | Enforce lexical/resource budget before Fraction/Decimal construction |
| NT-20 | Unicode superscript in m/s² | Unit parser does not count ² as an unrelated numeric input |

## 10. Recommendation

1. Treat the original question string as the source of truth for learner numeric lexemes.
2. Replace numeric-value generation by the LLM with token-ID semantic mapping.
3. Preserve raw lexeme, source span, sign, exponent and unit association.
4. Implement deterministic numeric and unit parsing before any physical engine execution.
5. Keep unit conversion behind D04 approval and exact conversion evidence.
6. Upgrade capability input contracts from required-field presence to typed QuantityEvidence and physical-dimension validation.
7. Ensure the server—not the LLM—constructs canonical numeric engine payloads.
8. Keep the current Physics handler's float conversion as an implementation detail behind a validated input boundary.
9. Do not add an external numeric-parsing dependency until the supported grammar proves that standard-library parsing is insufficient.
10. Do not implement this pipeline until the schema is reconciled with docs 34, 38, 40 and 47 and the owner approves D04/D01 scope.

**D01 remains OPEN.** This source audit shows that exact arithmetic inside the Physics handler is not enough: the system must preserve and semantically bind the learner's original numeric token and unit before execution.

## 11. Next research sequence

1. Formalize the numeric token grammar for Bangla and English, including exponent, grouping and sign variants.
2. Formalize the unit alias/dimension/conversion registry for the first kinematics profile.
3. Reconcile QuantityEvidence fields with the canonical result/evidence contract.
4. Define LLM token-ID mapping output and deterministic server validation.
5. Create a source-grounded gold corpus for unit conversion, semantic field mapping and numeric token preservation.
6. Only after owner approval, implement the scanner and input contract as a separate bounded batch.

**Audit statement:** research/documentation only. Main-branch source inspected; no code, tests, dependencies, database, merge or deployment changed.

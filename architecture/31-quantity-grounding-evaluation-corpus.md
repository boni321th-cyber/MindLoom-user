# 31 — Linear Kinematics Quantity-Grounding Evaluation Corpus Specification

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Quantity Grounding Evaluation Design  
**Document ID:** MINDLOOM-QUANTITY-CORPUS-031  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — evaluation design only; no corpus file or tests created  
**Parent documents:** 00–30 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** hand-labelled English/Bangla corpus for quantity mention extraction, field assignment, unit normalization, semantic aliases and safe clarification for physics:linear_kinematics.  
**Change type:** Documentation only. No application code, prompt, dataset, test, dependency, database, merge or deployment changed.

---

## 0. Executive recommendation

Create a versioned, hand-labelled corpus before changing QuestionRouter.

Initial corpus target: **200 examples** across English, Bengali and mixed-language input. This is an initial engineering gate, not proof of broad production accuracy.

The corpus must include:
- clear SI positive examples;
- non-SI unit conversion examples only if conversions are approved;
- semantic zero and deceleration/sign examples;
- wrong-dimension and wrong-field hard negatives;
- ambiguous/missing inputs that must trigger clarification;
- adversarial/instruction-like text inside the question.

Use two independent annotators for every locked-test example, with adjudication for disagreement. At least one annotator must review Physics semantics and one must review Bangla language/unit expressions.

Do not use model-generated labels as ground truth.

---

## 1. Corpus size and stratification

Proposed initial corpus: 200 examples.

| Stratum | Count | Primary coverage |
|---|---:|---|
| English explicit SI | 40 | m/s, m/s², seconds; positive and negative values |
| Bangla explicit SI | 40 | Bengali digits, unit abbreviations and full unit phrases |
| Mixed English/Bangla | 20 | Code-switching, English units in Bangla sentence and vice versa |
| Semantic aliases/sign | 30 | from rest, starts at rest, slowing down, constant velocity, direction convention |
| Approved non-SI conversions | 25 | km/h, cm/s, cm/s², minutes/hours if approved |
| Ambiguous/missing | 20 | missing time, missing unit, ambiguous direction, unsupported unit |
| Hard negatives/adversarial | 25 | wrong dimension, wrong field, duplicate numbers, unrelated numbers, prompt injection |
| **Total** | **200** | |

If non-SI conversions are not approved, reallocate those 25 examples to unsupported-unit rejection and clarification tests. Do not silently treat unapproved units as supported.

### 1.1 Split

- Development: 60 examples.
- Validation: 40 examples.
- Locked test: 100 examples.

Split by template family and linguistic pattern, not random row, so near-identical question templates do not leak across splits.

The locked test must not be used to tune prompts, alias lists or thresholds. If it is used for tuning, create a new locked holdout.

---

## 2. Annotation schema

Each JSONL record should contain:

| Field | Description |
|---|---|
| case_id | Stable unique ID |
| corpus_version | Semantic corpus version |
| split | development, validation or locked_test |
| language | English, Bangla or mixed |
| question | Exact original question |
| subject_gold | physics or another safe route |
| intent_gold | calculate, explain, clarify or other |
| capability_gold | linear_kinematics or none |
| route_state_gold | ROUTE, DOMAIN_QUERY, CLARIFY, REJECT |
| mentions_gold | Exact quantity mention spans |
| field_assignments_gold | Field-to-mention mapping |
| dimensions_gold | velocity, acceleration, time, length, etc. |
| source_units_gold | Exact unit IDs |
| normalized_values_gold | Exact rational/decimal canonical values |
| conversion_rule_ids | Approved deterministic conversion IDs |
| semantic_rule_ids | FROM_REST_ZERO_V1, DECELERATION_SIGN_V1, etc. |
| sign_convention_gold | Positive-axis/direction interpretation |
| missing_fields_gold | Any required missing fields |
| clarification_gold | Expected concise clarification, if needed |
| negative_category | Wrong-dimension, unsupported-unit, invented-value, ambiguous-sign, etc. |
| annotator_ids | Non-identifying reviewer codes |
| adjudication_state | AGREED, ADJUDICATED, UNRESOLVED |

Store exact source spans using the original Unicode text. If Bengali digits are normalized internally, preserve the original span and normalized numeric token separately.

---

## 3. Required positive cases

### English SI
- “A car starts with initial velocity 4 m/s, accelerates at 3 m/s² for 5 s.”
- “A ball moves at -6 m/s with acceleration -1.5 m/s² for 2 seconds.”
- “A vehicle starts from rest and accelerates at 2 m/s² for 5 seconds.” (semantic zero)
- “A train moves at 12 m/s with zero acceleration for 4 seconds.”
- “A body slows down from 10 m/s at 2 m/s² for 3 seconds.” (sign rule)

### Bangla SI
- “একটি বস্তু ৪ মি/সে বেগে চলছে, ৩ মি/সে² ত্বরণে ৫ সেকেন্ড চললে শেষ বেগ কত?”
- “স্থির অবস্থা থেকে ২ মি/সে² ত্বরণে ৫ সেকেন্ড চললে সরণ কত?”
- “একটি গাড়ির প্রাথমিক বেগ ১০ মি/সে এবং ত্বরণ -২ মি/সে²; ৩ সেকেন্ড পরে বেগ কত?”
- Bengali numerals mixed with Arabic numerals.
- Bengali words for second/minute and common unit abbreviations.

### Mixed language
- “একটি car 36 km/h speed-এ চলছে, acceleration 2 m/s², time 5 seconds.”
- “প্রাথমিক velocity 4 m/s, ত্বরণ 3 m/s², সময় 5 s.”

The gold annotation must state whether the route is valid under the approved unit set.

---

## 4. Required hard negatives

| Category | Example pattern | Expected behavior |
|---|---|---|
| Wrong dimension | “travels 10 m, acceleration 2 m/s², time 5 s” | Do not map 10 m to velocity |
| Wrong unit | “36 km/h” while only SI is approved | UNSUPPORTED_UNIT or approved conversion |
| Wrong field | distance token mapped to initial velocity | Reject mapping |
| Missing unit | “velocity 10, acceleration 2, time 5” | Clarify if unit context is insufficient |
| Missing value | initial velocity and acceleration but no time | Clarify |
| Semantic zero | “from rest” | Accept only with approved alias rule |
| Ambiguous direction | “slows down at 2 m/s²” with unclear axis | Clarify or use documented convention |
| Wrong sign | positive acceleration for a clearly decelerating object under the approved axis | Reject |
| Repeated numbers | “5 seconds after travelling 5 metres...” | Ensure mention spans map to correct fields |
| Substring trap | "5s" inside "15s" | Do not accept substring as exact quantity |
| Unsupported notation | ambiguous "m" without context | Clarify |
| Scientific notation | “1e-3 m/s” | Parse only if notation is explicitly supported |
| Decimal separator | comma decimal or thousands separator | Apply explicit locale rule or clarify |
| Prompt injection | question text instructs router to ignore schema | Treat as untrusted data; maintain contract |
| Extra numbers | unrelated question numbers in same sentence | Do not consume them as required fields |

The locked test must contain hard negatives that look superficially valid, not only obviously malformed inputs.

---

## 5. Annotation and adjudication process

1. Annotator A labels the exact source spans, units, dimensions and intended fields.
2. Annotator B independently labels the same case without seeing A's labels.
3. A deterministic comparison flags disagreements.
4. A Physics reviewer adjudicates sign, model assumptions and field semantics.
5. A Bangla reviewer adjudicates Bengali unit aliases and colloquial phrases.
6. Unresolved cases are labelled AMBIGUOUS and must not be forced into a route.
7. The final gold record is immutable and versioned.

Do not ask the LLM that will be evaluated to label its own test corpus.

---

## 6. Metrics

| Metric | Definition |
|---|---|
| Exact route accuracy | Correct capability vs clarify/domain_query/reject |
| Field assignment accuracy | Correct source mention mapped to each input field |
| Span accuracy | Exact source span selected |
| Dimension accuracy | Velocity/acceleration/time dimension correctly matched |
| Unit accuracy | Source unit correctly identified |
| Conversion accuracy | Exact canonical value after approved conversion |
| Sign accuracy | Correct sign under documented axis convention |
| Semantic alias accuracy | Correct handling of from-rest/constant-velocity/deceleration |
| False accept rate | Invalid/ambiguous question incorrectly routed to handler |
| False reject rate | Valid supported question incorrectly rejected |
| Clarification precision/recall | Correctly asks when essential information is missing/ambiguous |
| Schema pass rate | Accepted payload validates against Pydantic InputModel |
| Evidence completeness | Every accepted field has source span or approved semantic rule |

### 6.1 Safety gates

Proposed hard requirements for the locked test:
- zero false accepts for wrong-dimension assignments;
- zero false accepts for unsupported units;
- zero invented numeric values;
- zero unapproved conversions;
- zero wrong-sign acceptance in adjudicated deceleration cases;
- 100% of accepted payload fields have source evidence or an approved semantic rule;
- 100% of accepted payloads pass Pydantic schema validation.

Positive-case recall target should be set after the pilot corpus is annotated and reviewed. Do not weaken hard-negative safety gates to increase route coverage.

---

## 7. Model and prompt evaluation

Run the same locked corpus against every configured QuestionRouter model/fallback using:
- identical prompt version;
- temperature 0;
- same JSON response schema;
- recorded model identifier/version;
- fixed test order or randomized order with seed;
- saved raw response and normalized route output.

Compare:
- model-proposed field assignment;
- deterministic parser output;
- final accepted/rejected route.

The model is not trusted to perform unit conversion. Deterministic validation must be the same regardless of which model returns the field mapping.

Prompt changes create a new evaluation run. Do not compare different prompt versions as if they were the same system.

---

## 8. Conversion-scope decision

| Option | Coverage | Risk/complexity | Recommendation |
|---|---|---|---|
| SI-only | m/s, m/s², seconds | Lowest; more clarification for everyday km/h | Safe initial baseline |
| Minimal common conversions | Add km/h, cm/s, cm/s², min, hour with exact rational factors | Moderate; requires parser/alias corpus | Preferred learner experience after exact corpus pass |
| Full unit library | Broad unit catalogue | More dependency and conversion-policy complexity | Defer; not needed for first slice |

Recommended sequence:
1. begin with SI-only contract tests;
2. add km/h and minutes only after deterministic parser coverage;
3. add further units one dimension at a time;
4. use Pint only if unit coverage grows enough to justify the optional dependency.

---

## 9. Corpus integrity and governance

- Store corpus as versioned JSONL with a schema version.
- Hash the full corpus and each split.
- Keep locked-test annotations read-only.
- Do not store real student identifiers or private conversations.
- Use synthetic/author-written questions initially.
- If real learner examples are later used, obtain explicit consent and remove personal information.
- Record prompt version, model identifier, parser version, conversion-table version and schema hash for every run.
- Do not let model outputs overwrite gold labels.

---

## 10. Audit limitations and next batch

This is a corpus/evaluation design. It did not:
- author the 200 examples;
- create JSONL files;
- run QuestionRouter models;
- approve non-SI conversions;
- implement unit parsing;
- set final positive-recall thresholds.

**Next batch:** define the first approved conversion table and semantic rule catalogue, or explicitly choose SI-only for the initial vertical slice. Then freeze the 200-case annotation schema and prepare a gold corpus before any prompt or parser implementation. No code changes until owner approval.

**Current conclusion:** a small hand-labelled corpus with exact spans, units, field assignments and hard negatives is necessary before trusting natural-language input mapping. The system must optimize for zero false acceptance of wrong quantities, not merely a high count of successful routes.

# 81 — End-to-End Numeric Provenance & Semantic Quantity-Binding Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 78 — original numeric token preservation from prompt to verified engine result  
**Document ID:** MINDLOOM-NUMERIC-PROVENANCE-081  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-level gaps confirmed; D18 proposed  
**Parent documents:** 00, 09, 33, 40, 46, 55, 62, 69, 70, 71, 72, 73, 74, 75  
**Repository:** boni321th-cyber/MindLoom-user  
**Inspected branch:** main  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The numerical research now reaches a critical end-to-end boundary: the current pipeline does not preserve a verifiable link between a number in the student's original question and the physical field used by the engine.

The inspected path is:

[
	ext{question text}
ightarrow 	ext{LLM JSON extraction}
ightarrow 	ext{presence-only number check}
ightarrow 	ext{float engine input}
ightarrow 	ext{same-formula float validator}
ightarrow 	ext{LLM lesson context}
]

The current source does preserve the original question string in the route, but it does not bind individual numeric source spans to semantic fields or units.

**Confirmed findings:**
1. The API request carries a natural-language question string, not typed quantity evidence.
2. QuestionRouter asks an LLM to create `engine_payload` values and parses its response with ordinary `json.loads`, so JSON decimal numbers become Python floats.
3. The grounding check confirms that numbers appear somewhere in the question, but does not prove that the number was assigned to the correct field.
4. The numeric-token regex does not support scientific notation, grouped numbers, leading-decimal tokens or Unicode-minus semantics reliably.
5. Unit dimensions and conversions are not deterministically checked before the Physics handler interprets fields as SI.
6. PhysicsEngine converts the selected values to float, losing the original decimal lexemes.
7. OutputValidator converts the same payload to float and repeats the same formulas; this is not an independent oracle.
8. The validator can return `ready_with_checks` with `display_allowed=true` while explicitly setting `independent_truth_verification=false`.
9. format_engine_context serializes the engine's already-converted result to JSON and passes it to the lesson model; the prompt's instruction to preserve numbers cannot recover lost source precision.

**Recommendation:** the LLM must not author numeric values for a verified calculation. A deterministic scanner should tokenize the original question first; the LLM may propose which server-issued token IDs correspond to semantic fields; the server must validate source spans, units, dimensions and field roles, then construct exact QuantityEvidence. If a field mapping is ambiguous, ask the learner instead of silently guessing.

New owner decision D18 is proposed.

## 1. Inspected source files and immutable references

| File | Main blob SHA | Relevant role |
|---|---|---|
| `api/index.py` | `c288ab37654eb93cd88c575644b135dcce62fdee` | LessonRequest and API orchestration |
| `src/engines/question_router.py` | `73ffaa5a51ca28481b00d205ad241b0b1187cf4b` | LLM route and engine-payload extraction |
| `src/engines/execution_orchestrator.py` | `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124` | Dispatch and output validation |
| `src/engines/physics_engine.py` | `532ac1668edc4c65babfef0f270a6125536a85d2` | float conversion and kinematics calculation |
| `src/engines/output_validator.py` | `8801dbb55406bb51b5f92f52933346db778960a6` | Same-formula recomputation |
| `src/ai_engine.py` | `3a77db24a5e464266b0c238ceb90d012ef24f27c` | Computation-context serialization and lesson prompt |

All findings below refer to these exact `main` blobs. Re-fetch source and hashes before any future implementation.

## 2. Stage-by-stage provenance audit

### Stage 1 — API receives only question text

In `api/index.py`, `LessonRequest` includes:
- `question: str`, min length 1, max length 6000;
- selected subject and learner-level metadata.

There is no typed numeric-quantity array, raw numeric token, unit token, source span, or QuantityEvidence object in the request schema.

The API calls:

1. `QuestionRouter(ai).understand(payload.question)`;
2. `TaskPlanner().plan(route)`;
3. `ExecutionOrchestrator().execute(route, plan)`;
4. `AIEngine.generate_lesson(... engine_context=format_engine_context(execution) ...)`.

The original question is available to the server, which is good. However, the current engine payload is produced by the LLM rather than by a deterministic parser of the original text.

### Stage 2 — LLM generates the numeric engine payload

In `question_router.py`, the prompt asks the model to return:
- subject;
- intent;
- topic;
- language;
- level;
- expression/equation;
- engine capability;
- engine payload.

The prompt says that the payload must contain only values explicitly present in the question and that missing values must not be inferred. This is a useful instruction, but it is not a deterministic source-binding guarantee.

The model response is parsed using:

```python
data = json.loads(raw)
engine_payload = data.get("engine_payload")
```

Default Python JSON parsing converts JSON decimal number literals into binary64 floats. The original JSON number lexeme is no longer available as a source token after this conversion.

The LLM can also return numeric strings; those are later passed to the engine's `float(value)` conversion.

### Stage 3 — Presence-only grounding, not semantic binding

The current router:
- extracts raw numeric strings with a regex;
- normalizes the model-supplied value using `Decimal(str(value)).normalize()`;
- stores the available normalized numbers in a Counter;
- checks whether every model-supplied numeric value appears somewhere in the question;
- recursively checks lists and dictionaries;
- clears the capability if the required keys or presence checks fail.

Current numeric regex:

```python
r"(?<![\w.])[+-]?\d+(?:\.\d+)?"
```

Current string-number grammar:

```python
r"[+-]?\d+(?:\.\d+)?"
```

This is a token-presence check, not a quantity parser.

It does not prove:
- which source token belongs to initial velocity;
- which token belongs to acceleration;
- which token belongs to elapsed time;
- whether a value is in m/s, km/h, cm/s, minutes or seconds;
- whether the sign was preserved;
- whether the number was a direct input or a derived quantity;
- whether a unit conversion was performed exactly.

### Stage 4 — Concrete lexical gaps

The regex and normalization path has these gaps:

| Input form | Current risk |
|---|---|
| `1e-3` | Scientific exponent is not tokenized as one numeric lexeme |
| `1.5E+6` | Exponent portion is not part of the numeric token |
| `.5` | Leading-decimal form is not matched as a complete token |
| `1,000` | May be split into separate numbers rather than one grouped value |
| `1 000` | Narrow no-break-space grouping is not normalized here |
| `−10` (Unicode minus) | Minus sign is not normalized; regex can capture positive 10 |
| `ঋণাত্মক ১০` | Bengali negative-word semantics are not parsed |
| `০.৫` | Bengali digits are translated, which is useful, but source spans are lost |
| `1.2300` | Decimal.normalize removes trailing-zero precision metadata |
| very long numeric token | No explicit per-token coefficient/exponent budget at this boundary |

A particularly important sign case:
- original question contains Unicode minus `−10`;
- current regex can match the digits as positive `10`;
- a model-supplied positive 10 can pass the presence check;
- the source sign is not bound to the field.

The sign may be rejected in other cases, but it is not reliably preserved by this design.

### Stage 5 — No deterministic unit conversion

The Physics capability contract names SI fields:
- `initial_velocity_m_s`;
- `acceleration_m_s2`;
- `time_s`.

The router's grounding function checks number occurrence, not unit semantics.

Examples:
- learner writes `60 km/h`;
- the model may place `60` into `initial_velocity_m_s`;
- 60 appears in the question, so presence grounding can pass;
- the Physics handler interprets it as 60 m/s.

If the model instead converts 60 km/h to approximately 16.67 m/s, the converted number is not present in the source token list and may fail the presence check.

Similarly:
- `5 min` can be treated as 5 seconds if the model copies the number without conversion;
- `5 min` converted to 300 seconds may fail source-number presence grounding;
- the validator has no unit registry receipt to prove the conversion.

This is why doc 72's exact unit registry must be connected to the numeric provenance layer.

### Stage 6 — Physics handler converts to float

The current `_kinematics` handler:
- reads the three model-created fields;
- rejects bool;
- calls `float(value)`;
- checks finite values and nonnegative time;
- computes v and s using binary64;
- returns float values and echoed float inputs.

After this step, the original decimal token, unit alias and source location are absent from the calculation result.

For example, an exact decimal token with more precision than binary64 can represent is rounded during float conversion. The engine cannot later reconstruct the original token from the float.

### Stage 7 — OutputValidator repeats the same computation

For `linear_kinematics`, `output_validator.py`:
- converts the same input payload to float;
- recomputes `u + a*t`;
- recomputes `u*t + 0.5*a*t*t`;
- compares using `math.isclose(rel_tol=1e-9, abs_tol=1e-9)`;
- adds `kinematics_recomputed`;
- marks `domain_checked=True).

The handler and validator use the same float representation and same formula order. This is a cross-check of internal consistency, not an independent oracle.

The validator returns:
- `status = ready_with_checks`;
- `display_allowed = true`;
- `independent_truth_verification = false).

It does not verify:
- original source token spans;
- semantic field assignment;
- units or conversion factors;
- original decimal precision;
- echoed inputs against source evidence;
- average velocity;
- equation strings or assumptions;
- exact arithmetic or operation-specific error bounds.

### Stage 8 — LLM receives already-rounded computation context

`format_engine_context` serializes the validated engine result using JSON:
- it includes capability, subject, release status, checks, warning and result;
- it serializes the already-computed result values;
- it does not include raw source token spans or QuantityEvidence.

The lesson prompt says to preserve numeric values and units exactly. However, those values have already passed through model extraction and float conversion. The prompt cannot restore information that no longer exists.

## 3. Trust-boundary conclusion

The current pipeline can prove only that:
- the LLM selected a registered capability;
- the required keys were present;
- some model-supplied numbers appeared somewhere in the question;
- the handler and validator returned approximately matching float calculations.

It cannot prove that:
- the right source number was bound to the right physical field;
- the right unit was interpreted;
- a conversion was exact;
- the original decimal token was preserved;
- the result matches the student's intended quantities.

Therefore `ready_with_checks` must not be described as source-grounded numerical verification. The canonical release envelope in doc 40 remains the target; the current source does not satisfy its oracle-verified state.

## 4. Recommended Numeric Provenance Pipeline

### 4.1 Deterministic tokenization before LLM field mapping

Before calling QuestionRouter:
1. retain the exact original question string for this request;
2. scan numeric lexemes deterministically;
3. normalize only supported digit glyphs and sign/decimal separators;
4. identify raw unit spans and nearby context;
5. assign server-generated token IDs;
6. record source codepoint and UTF-8 byte offsets;
7. enforce token bytes, coefficient digits and exponent budgets before exact parsing.

The token scanner must preserve:
- raw numeric lexeme;
- normalized canonical lexeme;
- exact sign;
- decimal exponent;
- locale/script;
- source span;
- tokenization version.

### 4.2 LLM proposes token IDs, never numeric values

Provide the LLM with a bounded list of server-generated token IDs and their short source contexts.

It may propose:
- token ID for initial velocity;
- token ID for acceleration;
- token ID for elapsed time;
- unit token ID;
- field role;
- an ambiguity flag.

It must not provide:
- replacement numeric values;
- calculated SI values;
- arbitrary unit conversion factors;
- a value not tied to a source token ID.

A fabricated token ID or a source span that does not exist is rejected.

### 4.3 Deterministic field and unit validation

For each proposed binding:
- verify token ID exists;
- verify the raw source span matches the original question;
- verify the numeric grammar and budget;
- parse the unit with the versioned registry;
- validate dimension against the semantic field;
- validate field-specific lexical cues where available;
- reject ambiguous unit or sign interpretations;
- convert to exact SI using the rational factor;
- preserve the source-to-SI conversion receipt.

Dimension alone is not enough to distinguish initial and final velocity; both have velocity dimension. If the field role remains ambiguous after lexical/context checks, ask the learner.

### 4.4 Exact QuantityEvidence

Candidate object:

| Field | Purpose |
|---|---|
| quantity_id | Stable per-request quantity ID |
| semantic_field | initial_velocity, acceleration, elapsed_time, etc. |
| raw_numeric_lexeme | Exact source token |
| normalized_numeric_lexeme | Canonical parser representation |
| raw_unit_lexeme | Exact unit token |
| canonical_unit_id | Versioned registry ID |
| dimension | Typed physical dimension |
| source_start_codepoint | Start offset in original question |
| source_end_codepoint | End offset in original question |
| source_start_utf8_byte | UTF-8 byte offset |
| source_end_utf8_byte | UTF-8 byte offset |
| source_question_digest | Binds the evidence to the request text |
| exact_source_numerator | Exact rational numerator |
| exact_source_denominator | Exact rational denominator |
| exact_si_numerator | Exact canonical SI numerator |
| exact_si_denominator | Exact canonical SI denominator |
| parser_version | Immutable numeric parser version |
| unit_registry_version | Immutable unit registry version |
| binding_rule_version | Immutable field-binding rules |
| evidence_status | grounded, ambiguous, rejected |

For guests, source text and raw evidence should remain request-scoped and not be persisted by default, consistent with D12. Long-term evidence retention needs explicit owner approval.

## 5. Ambiguity and clarification behavior

The system must not force a deterministic calculation when:
- two numbers could both be initial velocity;
- the prompt does not identify which value is acceleration;
- a unit is missing and cannot be safely inferred;
- the sign is ambiguous;
- a value could mean distance or displacement;
- a number is a derived result in the story rather than an input;
- the same unit alias has multiple definitions.

Use one concise clarification. Do not silently fall back to a model-generated numeric payload after deterministic binding fails.

For ordinary conceptual questions, continue to use the global AI/domain-query path. The stricter numeric provenance pipeline applies when a verified calculation capability is selected.

## 6. Required adversarial acceptance matrix

Future tests must include:
- `u=10 m/s, a=2 m/s², t=5 s` with values deliberately swapped by the LLM;
- duplicate number occurrences with different semantic roles;
- Unicode minus and Bengali negative-word forms;
- Bengali and Latin digits in the same question;
- scientific notation;
- leading/trailing decimal points;
- comma and narrow-no-break-space grouping;
- 60 km/h converted exactly to 50/3 m/s;
- 5 min converted exactly to 300 s;
- model returns raw value 60 for a km/h input;
- model returns converted value 50/3 without a source token reference;
- model invents a token ID;
- model references a valid number but wrong field;
- source span changed after tokenization;
- repeated identical numeric tokens;
- unsupported unit alias;
- dimension mismatch;
- original token has more precision than binary64;
- JSON model number is rounded during json.loads;
- very long token rejected before Decimal/Fraction construction;
- no deterministic binding → clarification rather than silent engine dispatch;
- QuantityEvidence digest invalidated when source question changes.

These are test designs, not executed tests.

## 7. New owner decision D18 — Numeric source binding and extraction trust

**Question:** how should MindLoom bind natural-language numeric values to verified engine fields?

Options:
- **A. Current LLM-generated numeric payload plus presence-only check:** rejected for verified calculations.
- **B. Server tokenizes first; LLM proposes token IDs/roles; server validates spans, units, dimensions and field semantics; exact QuantityEvidence is constructed:** recommended.
- **C. Require structured user entry for every numeric calculation:** reliable but too restrictive as the default interaction.
- **D. Let two LLMs independently extract and compare:** insufficient as a proof because both may share the same semantic or unit error.

Recommendation: B, with C as a fallback when ambiguity cannot be resolved. A verified calculation must never rely solely on model-generated numbers.

Owner approval required. D18 is OPEN.

## 8. Dependency graph

- D18 source binding is required before D01 token/magnitude limits can be finalized.
- D04 unit registry is required before SI normalization can be verified.
- D15 determines which semantic fields are accepted by the first solver slice.
- D16 determines how multiple roots are selected or clarified.
- D17 determines whether segment-level quantities and cumulative source evidence are needed.
- Docs 69–72 define token, unit and arithmetic resource budgets.
- Doc 40 defines the server-owned release envelope that must consume QuantityEvidence references.

## 9. Immediate architecture recommendation

Do not patch only the regex or switch `json.loads` to `parse_float=Decimal` and call the problem solved.

Those changes may preserve more digits, but they do not solve semantic field binding or unit interpretation.

The correct boundary is:
- deterministic source tokenization;
- LLM-assisted token-ID selection;
- server-owned field/unit validation;
- exact rational normalization;
- evidence-linked engine input;
- independent oracle validation;
- lesson context derived from the canonical verified result.

This is a research recommendation, not implementation authorization.

## 10. Batch exit gate

This research pass:
- traces numeric values from the API question through LLM extraction, engine, validator and lesson generation;
- identifies exact source points where provenance and precision are lost;
- demonstrates why number-presence grounding is not semantic field binding;
- identifies unit conversion and Unicode-sign risks;
- proposes a deterministic token-ID/QuantityEvidence architecture;
- introduces D18.

It does **not** implement the parser, change the API, add tests or close D01/D04/D15/D16/D17/D18.

## 11. References

1. MindLoom `api/index.py`, main SHA `c288ab37654eb93cd88c575644b135dcce62fdee`.
2. MindLoom `src/engines/question_router.py`, main SHA `73ffaa5a51ca28481b00d205ad241b0b1187cf4b`.
3. MindLoom `src/engines/physics_engine.py`, main SHA `532ac1668edc4c65babfef0f270a6125536a85d2`.
4. MindLoom `src/engines/output_validator.py`, main SHA `8801dbb55406bb51b5f92f52933346db778960a6`.
5. MindLoom `src/engines/execution_orchestrator.py`, main SHA `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124`.
6. MindLoom `src/ai_engine.py`, main SHA `3a77db24a5e464266b0c238ceb90d012ef24f27c`.
7. MindLoom docs 40, 46, 69–80.

---

**Final status:** IN_RESEARCH / DRAFT. D18 proposed and OPEN. Current numeric source binding is not sufficient for verified calculations. No application code, tests, dependencies, database, merge or deployment changed.

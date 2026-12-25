# 140 — Numeric Lexer & QuantityEvidence Reachability Audit, Exact-Token Bridge Corpus (Batch 137)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 137 — Source numeric lexer, QuantityEvidence reachability and exact-token bridge  
**Document ID:** MINDLOOM-NUMERIC-LEXER-QUANTITY-EVIDENCE-REACHABILITY-140  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source audit and corpus design only  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 34, 40, 46, 59, 60, 70, 72, 82, 83, 87, 125–139  
**Scope:** verify whether a deterministic numeric lexer and canonical QuantityEvidence pipeline exist in current source; audit the current QuestionRouter numeric grounding; reconcile grammar/offset contracts; define a source-preserving token→field→unit→exact value→float-v1 acceptance corpus.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive conclusion

The canonical numeric lexer and QuantityEvidence pipeline are **not implemented in the audited main source**. They exist as architecture research and schema proposals only.

The actual production path still asks the LLM to emit numeric engine payload values and then applies a limited regex + value-presence Counter. That check does not prove which occurrence was assigned to which physical field, what unit the number used, or whether a conversion was correct.

### Confirmed source gaps

1. No numeric lexer, QuantityEvidence, FieldAssignment, unit registry or semantic quantity module exists in the current source tree.
2. The only subject-engine numeric grounding in `QuestionRouter` uses:
   `(?<![\\w.])[+-]?\\d+(?:\\.\\d+)?`
3. Bengali digits are translated to ASCII before matching, but the raw lexeme, source span, script, grouping, sign code point and trailing-zero precision are discarded.
4. Scientific notation, Bangladesh/Indian grouping, leading-decimal notation and Unicode minus are not correctly tokenized.
5. Numeric payload fields are checked against a Counter of values found anywhere in the question; no source token IDs or semantic field assignment are created.
6. Unit text is not parsed or normalized. The same number can be accepted with the wrong unit interpretation.
7. `DemandDrivenSubjectEngine` checks required key presence, not physical dimensions, units, exponent, magnitude or evidence provenance.
8. Existing `ai_engine._numbers`, `claim_evidence_auditor._numbers` and `EvidenceVerifier` are unrelated source-grounding/claim-overlap helpers, not a numeric input lexer or QuantityEvidence pipeline.
9. The current QuestionRouter tests cover a typical positive payload and an invented number, but not token spans, grouping, unit conversion, semantic field swaps, signed-zero or exact decimal preservation.

**Result:** kinematics must not be described as source-grounded numeric execution until the server constructs the payload from validated token IDs and QuantityEvidence. Pydantic models alone cannot close this gap.

---

## 1. Exact source inventory

### 1.1 Repository-tree search

The audited main tree contains no source file named or clearly dedicated to:
- numeric lexer/tokenizer;
- QuantityEvidence or FieldAssignment;
- unit registry/normalizer;
- semantic quantity binding;
- exact decimal/rational input bridge.

Relevant existing files are:

| File | Actual role | Does not provide |
|---|---|---|
| `api/index.py` | Receives natural-language question as text; invokes QuestionRouter | Numeric token extraction or QuantityEvidence |
| `src/engines/question_router.py` | LLM route/payload proposal and simple numeric occurrence grounding | Token IDs, offsets, unit parsing, field-binding proof |
| `src/engines/physics_engine.py` | Converts three values to float and computes forward kinematics | Source lexeme, unit conversion, exact value evidence |
| `src/engines/demand_driven_subject_engine.py` | CapabilitySpec and required-key presence checks | Pydantic models, dimensions, provenance |
| `src/engines/global_core.py` | Subject engine loading and dispatch | Numeric evidence construction |
| `src/engines/output_validator.py` | Output shape and second-path arithmetic recomputation | Independent source-token oracles |
| `src/ai_engine.py` | Lesson context and source-note number checks | Learner-question numeric lexer |
| `src/engines/claim_evidence_auditor.py` | Claim/source lexical overlap and simple number overlap | Quantity parsing, units, physical field binding |
| `src/engines/evidence_verifier.py` | Source URL/hash/freshness and lexical overlap | Numeric correctness or quantity evidence |

### 1.2 API input boundary

`LessonRequest` currently accepts:
- `question: str`, 1–6,000 characters;
- selected subject;
- optional level.

The learner's physical values arrive inside the question string. Adding Decimal fields to LessonRequest would not solve this natural-language input path. The source string is available; the system must tokenize and preserve its values rather than asking the model to reconstruct them.

### 1.3 QuestionRouter current behavior

Current sequence:
1. Sends the original question to the model.
2. Requests a JSON `engine_capability` and `engine_payload`.
3. Parses the model JSON with `json.loads`.
4. Looks up the static required/optional field set.
5. Extracts simple numeric substrings from the original question.
6. Normalizes both extracted and model-proposed numbers through `Decimal(...).normalize()`.
7. Consumes matching values from a Counter.
8. Accepts the payload if every proposed value is present somewhere and field names are allowed.

The regex is:

```python
r"(?<![\\w.])[+-]?\\d+(?:\\.\\d+)?"
```

The current path does not preserve token occurrence IDs, original codepoint offsets or exact numeric lexemes.

### 1.4 Confirmed parser behavior defects

| Learner text | Current extracted/normalized behavior | Consequence |
|---|---|---|
| `1e-3` | `1` and `3` | exponent split; wrong numeric values |
| `১.২০` | Bengali digits converted; then `1.20` normalized to `1.2` | trailing-zero precision lost |
| `1,000` | `1` and `000` | grouped integer split |
| `.5` | no numeric token | valid leading-decimal input missed |
| `−2` (U+2212) | `2` | negative sign lost |
| `1.20` | normalized to `1.2` | raw lexeme and lexical precision lost |
| `১,২৩,৪৫৬` | separate numeric fragments | Bangla 3+2 grouping not recognized |
| `1×10⁻³` | fragments/operators not one quantity | scientific notation not recognized |
| `m/s²` | no unit parser | superscript unit exponent has no structured meaning |

The above behavior is documented in Batch 56 (document 59) and is consistent with the current regex/normalization source. No new repository test was run in this audit.

---

## 2. Presence-only grounding is not field grounding

### 2.1 Wrong-field assignment can pass

Question:

`Initial velocity is 4 m/s, acceleration is 3 m/s², time is 5 s.`

A model could emit:
- `initial_velocity_m_s = 5`;
- `acceleration_m_s2 = 4`;
- `time_s = 3`.

All three values occur in the question. The current Counter consumes each once, so the values can pass even though the semantic assignments are wrong.

A correct field-binding system must bind each field to a distinct source mention/token ID, not merely a numeric value found anywhere.

### 2.2 Unit mismatch can pass while correct conversion fails

Question:

`A car moves at 60 km/h. Find its displacement after 10 s.`

Possible model payload A:
- `initial_velocity_m_s = 60`;
- `time_s = 10`.

The current presence check can accept both numbers, but the Physics handler interprets 60 as m/s, not km/h.

Possible model payload B:
- `initial_velocity_m_s = 16.666666...`;
- `time_s = 10`.

This is the correct conversion from 60 km/h, but the converted value does not appear in the original question and may fail presence-only grounding.

Thus the current check can accept a wrong unit interpretation and reject a correct exact conversion.

### 2.3 Duplicate values require occurrence identity

Question:

`The first interval lasts 5 s; the second interval also lasts 5 s.`

The two occurrences have equal numeric values but different semantic roles/source spans. A Counter tracks multiplicity, not identity. It cannot prove which 5-second mention was assigned to which field or segment.

### 2.4 Sign and semantic meaning are separate

- Negative sign glyph is lexical evidence.
- “Deceleration” is a direction-relative physical relation.
- Negative acceleration is not always deceleration; if velocity is negative, deceleration may have positive signed acceleration.
- Bangla “বেগ” can be used loosely; speed and signed velocity are not interchangeable.
- Distance and displacement are not interchangeable.

The numeric lexer should identify sign and unit tokens. The semantic resolver should bind quantity roles. Neither stage should guess the other stage's job.

---

## 3. QuantityEvidence reachability status

The canonical QuantityEvidence contract in document 40 defines:
- QuantityMention with source codepoint offsets and raw numeric/unit text;
- FieldAssignment with field ID, mention ID, semantic rule ID, exact canonical value text, canonical unit and conversion rule;
- QuantityEvidenceReceipt with parser/registry/rule/schema/manifest/evidence digests.

**Current source status: ABSENT.**

No source module creates these records. No API response or execution receipt carries a QuantityEvidence reference. No current handler receives a token/mention ID or unit-conversion receipt. No current test asserts that the payload was built by the server from source evidence.

The current QuestionRouter returns the model-produced `engine_payload` directly after presence checks. That is the opposite of the proposed source-of-truth boundary.

### 3.1 Required server-owned mapping contract

The LLM should propose only semantic assignments by ID, for example:

```json
{
  "assignments": [
    {
      "field_id": "initial_velocity_m_s",
      "mention_id": "N2",
      "semantic_rule_id": null
    },
    {
      "field_id": "acceleration_m_s2",
      "mention_id": "N4",
      "semantic_rule_id": null
    },
    {
      "field_id": "time_s",
      "mention_id": "N5",
      "semantic_rule_id": null
    }
  ]
}
```

The LLM must not supply trusted:
- numeric literal values;
- canonical SI values;
- conversion factors;
- dimensions;
- accepted/grounded states;
- evidence digests.

The server validates each mention and constructs the final QuantityEvidence and capability payload.

### 3.2 Deterministic acceptance rules

For every assignment:
1. mention ID exists exactly once in the current request;
2. start/end codepoint offsets are valid and end-exclusive;
3. raw substring equals the stored raw lexeme/span;
4. parser state is PARSED, not ambiguous/unsupported;
5. unit ID is approved or an explicit source-profile convention is recorded;
6. unit dimension matches the target field;
7. semantic type matches (e.g. velocity component vs speed magnitude);
8. sign is supported by the source/axis convention;
9. exact normalized value equals the approved rational conversion;
10. duplicate/overlapping assignments are rejected unless the contract explicitly allows them;
11. every required field has exactly one valid assignment;
12. the server, not the LLM, builds the final payload.

A model_candidate can never set grounding_state=accepted by itself.

---

## 4. Canonical grammar and offset conflict reconciliation

### 4.1 Locale/script policy candidate

The latest grammar research (document 82, CLDR 49) supports a controlled first-slice profile:

- Bengali digits `০১২৩৪৫৬৭৮৯` and Latin digits `0123456789`;
- per-token script consistency; mixed Bengali/Latin digits inside one token are rejected;
- different tokens in the same question may use different scripts;
- Bangla grouping pattern primary 3 / secondary 2 (e.g. `১,২৩,৪৫৬`);
- English grouping 3-3 (e.g. `1,234,567`);
- period decimal separator for the first bn/en profiles;
- comma is grouping only under an approved grouping profile; ambiguous `1,20` is not guessed as a decimal;
- U+2212 mathematical minus may be accepted only when grammatically attached to a number;
- en dash and em dash are not numeric signs;
- leading decimal `.5` may normalize to `0.5` if boundaries are clear;
- trailing decimal `5.` is ambiguous and should not be consumed as a completed decimal;
- E/e scientific notation is first-slice candidate;
- multiplication-by-ten notation `×10^n` is a later extension;
- slash fractions are unsupported unless a separate grammar is approved;
- no broad NFKC normalization of the original question;
- invisible controls inside a numeric token are rejected.

D19 remains OPEN; this is not an approved public parser grammar.

### 4.2 Source-offset contradiction

Two documents conflict:

- Canonical document 40 says use `start_codepoint/end_codepoint`; browser UTF-16 offsets are derived presentation values.
- Document 82 proposes storing codepoint, UTF-8 byte and UTF-16 code-unit offsets.

This creates three persisted offset representations that can drift after normalization or Unicode transformations.

**Recommended canonical resolution:**
- persist only `start_codepoint/end_codepoint` in QuantityMention, matching document 40;
- preserve the exact original question string for the request lifetime;
- derive UTF-8 byte and UTF-16 code-unit offsets from the original string only at a boundary that needs them;
- never calculate offsets after whole-question normalization;
- if a future byte-stream source requires canonical byte offsets, add a separately versioned evidence extension with a proven round-trip invariant.

This is a proposed correction. Do not silently change the canonical schema until the decision register is updated.

### 4.3 Unit grammar is separate

The unit scanner must preserve exact source spans and distinguish:
- `km/h/s` → acceleration factor 5/18 m/s²;
- `km/h²` → acceleration factor 1/12960 m/s².

These factors differ by 3,600. Stripping slashes/superscripts or using fuzzy alias matching can produce a severe physical error.

D04 remains OPEN. Candidate aliases/factors in documents 60 and 72 are research data, not an approved unit registry.

---

## 5. Exact-token to current float-handler bridge

The canonical path must preserve exact source value before converting to the current handler's float representation.

### 5.1 Required stages

1. Capture original raw numeric lexeme and source span.
2. Normalize approved Bengali/Latin digit and sign forms without modifying original text.
3. Validate grouping and decimal/exponent grammar.
4. Preserve coefficient, fraction-digit count, exponent lexeme and lexical precision.
5. Apply numeric preflight before constructing arbitrary-precision values.
6. Parse exact Decimal/Fraction value under a versioned parser profile.
7. Resolve unit and dimension.
8. Apply approved exact rational SI factor with conversion receipt.
9. Store `canonical_value_text` as exact decimal/rational text.
10. Apply D01 input/exponent/bit-growth profile.
11. Convert to float only at the current v1 handler adapter.
12. Reject overflow, nonzero-to-zero underflow and unsupported subnormal behavior.
13. Preserve exact QuantityEvidence alongside the float execution input.
14. Bind evidence/schema/adapter/manifest digests to the execution receipt.

### 5.2 Pre-allocation constraints

Never call `Fraction(untrusted_numeric_string)` before preflight.

The preflight must bound:
- raw UTF-8 bytes and codepoints;
- coefficient digit count;
- exponent digit count;
- exponent magnitude;
- exact numerator/denominator bit lengths;
- arithmetic intermediate bit lengths;
- operation count;
- output digits/bytes.

Use a bounded linear scanner. Compare exponent magnitude using saturating accumulation before constructing `10**exp`. Use conservative integer-only bit estimates. Do not assume GCD reduction will make an oversized intermediate safe.

No numeric endpoint or bit budget is approved. D01 remains OPEN.

### 5.3 Float bridge invariants

For current float-only Physics v1:
- exact zero may convert to float zero while retaining original sign metadata;
- nonzero exact value that converts to 0.0 is underflow and must not be treated as learner-entered zero;
- exact value that converts to infinity is overflow and is rejected;
- subnormal values remain a separate classified state and require a reviewed tolerance policy;
- field-domain and D01 bounds are checked before handler execution;
- the handler cannot recover lost source precision, so the receipt remains authoritative for provenance.

---

## 6. Proposed source implementation boundaries

These are proposed paths, not existing modules and not implementation authorization.

| Proposed component | Responsibility | Must not do |
|---|---|---|
| `src/contracts/numeric/lexer.py` | Bounded Unicode numeric scanner and source token records | Assign physical semantic roles |
| `src/contracts/numeric/grammar.py` | Versioned bn/en grouping, sign and exponent grammar | Fuzzy unit matching |
| `src/contracts/quantity_evidence.py` | Canonical QuantityMention, FieldAssignment and receipt models | Accept LLM-grounded state without server verification |
| `src/contracts/units/registry.py` | Static approved unit IDs, aliases, dimensions and exact rational factors | Dynamic user-defined unit expressions |
| `src/contracts/units/normalizer.py` | Exact rational conversion and receipt | Convert through float |
| `src/contracts/quantity_binding.py` | Validate LLM token-ID/semantic-role proposals | Accept numeric literals from the LLM |
| `src/contracts/numeric_preflight.py` | Coefficient/exponent/bit-growth and allocation guards | Construct huge Fraction before admission |
| `src/contracts/numeric_float_adapter.py` | Checked exact→float bridge for current v1 handler | Discard exact evidence |
| `src/engines/question_router.py` | Ask model for subject/intent and token-ID semantic proposals | Treat model numeric values as trusted |
| `src/engines/global_core.py` / subject execution boundary | Validate canonical server-built payload and dispatch | Bypass evidence checks |
| `src/engines/capability_catalog.py` | Bind schema/rule/adapter profile IDs into CCM | Maintain a second unit registry |

If an equivalent module is created in another approved batch, reuse it rather than creating duplicates. No file above currently exists in the audited source tree.

---

## 7. Exact-token bridge acceptance corpus

The following corpus is required before a source-grounded Physics capability can pass. These are test specifications, not executed tests.

### 7.1 Numeric lexeme preservation

| ID | Input | Required result |
|---|---|---|
| NQ-001 | `1.2` | exact nominal 6/5; 1 decimal place; 2 significant figures |
| NQ-002 | `1.20` | exact nominal 6/5; 2 decimal places; 3 significant figures |
| NQ-003 | `১.২০` | raw Bengali lexeme preserved; exact nominal 6/5; precision preserved |
| NQ-004 | `0.00450` | exact nominal 9/2000; 3 significant figures |
| NQ-005 | `1e3` | one token; exact 1000; exponent lexeme retained |
| NQ-006 | `1.0e3` | exact 1000; lexical precision differs from NQ-005 |
| NQ-007 | `1e-3` | one token; exact 1/1000 |
| NQ-008 | `১.৫E+৩` | one Bengali-digit token; exact 1500 |
| NQ-009 | `.5` | accepted only if leading-decimal rule approved; exact 1/2 |
| NQ-010 | `5.` | ambiguous/incomplete; clarification, not silent parse |
| NQ-011 | `−2` | U+2212 sign retained; exact negative two |
| NQ-012 | `–2` | en dash rejected as numeric sign |
| NQ-013 | `১,২৩,৪৫৬` | Bangla 3-2 grouping → 123456 |
| NQ-014 | `1,234,567` | English 3-3 grouping → 1234567 |
| NQ-015 | `১23` | mixed-script token rejected |
| NQ-016 | `1\u200b2` | zero-width control inside token rejected |
| NQ-017 | `0e1000000000` | rejected by exponent budget despite zero coefficient |
| NQ-018 | `1e1000000000` | rejected before power-of-ten allocation |
| NQ-019 | 100K-digit coefficient | rejected before int/Decimal/Fraction construction |
| NQ-020 | two separate occurrences of `5` | two distinct mention IDs and spans |

### 7.2 Unit and semantic binding

| ID | Question fragment | Required result |
|---|---|---|
| QB-001 | `60 km/h` | value and unit linked; no SI assumption |
| QB-002 | `60 km/h to m/s` | exact factor 5/18; exact value 50/3 m/s |
| QB-003 | `10 km/h/s` | acceleration factor 5/18 |
| QB-004 | `10 km/h²` | acceleration factor 1/12960 |
| QB-005 | `5 g` in motion problem | ambiguous; do not assume standard gravity |
| QB-006 | `5 g_n` | resolve only if approved constant alias exists |
| QB-007 | `speed 10 m/s` mapped to signed initial velocity | require direction/axis evidence or clarification |
| QB-008 | `deceleration 2 m/s²` with positive velocity | signed acceleration may be negative only under approved axis |
| QB-009 | `deceleration 2 m/s²` with negative velocity | signed acceleration may be positive; never force a<0 |
| QB-010 | `distance` assigned to displacement | reject unless source semantics establish displacement |
| QB-011 | number `5` also appears as chapter number | chapter mention cannot satisfy time field |
| QB-012 | repeated `5` in two distinct intervals | separate mention IDs, correct field binding |
| QB-013 | model proposes 60 as m/s for source 60 km/h | reject semantic/unit mismatch |
| QB-014 | model proposes 50/3 m/s for source 60 km/h | accept only after deterministic conversion receipt |
| QB-015 | unknown unit alias | clarification/unsupported-unit state |
| QB-016 | ambiguous `m` symbol | resolve by exact context/dimension or clarify |

### 7.3 Field binding and evidence integrity

| ID | Attack/failure case | Required result |
|---|---|---|
| EV-001 | model swaps u and t values that both appear | reject wrong token-to-field mapping |
| EV-002 | model reuses one mention for two required fields | reject unless explicit semantic rule permits |
| EV-003 | model invents a value not present | reject |
| EV-004 | model returns correct converted value without conversion proof | reject |
| EV-005 | model changes source sign | reject |
| EV-006 | source span does not match stored raw lexeme | reject |
| EV-007 | token ID from another request | reject |
| EV-008 | duplicate/overlapping source spans | reject or apply explicit grammar rule |
| EV-009 | unit dimension mismatches field | reject before handler |
| EV-010 | manifest/parser/unit-registry digest stale | reject before handler |
| EV-011 | exact nonzero input converts to float 0.0 | NUMERIC_FLOAT_UNDERFLOW |
| EV-012 | exact input converts to infinity | NUMERIC_FLOAT_OVERFLOW |
| EV-013 | handler called on invalid evidence | test must prove call count is zero |
| EV-014 | valid evidence | handler call count exactly one |

### 7.4 Offset and Unicode round-trip

- Original Unicode source string remains unchanged.
- `start_codepoint/end_codepoint` are end-exclusive and point to the exact raw substring.
- Bengali combining marks before/after the token do not shift source offsets.
- UTF-8 and UTF-16 offsets, if needed by a client, are derived from the original string and round-trip to the same codepoint span.
- No offset is computed after whole-question NFC/NFKC normalization.
- Different occurrences with identical lexemes have different mention IDs.

---

## 8. Test and evidence plan

### 8.1 Test layers

1. **Pure lexer unit tests:** grammar, raw lexeme, source offsets, script and grouping.
2. **Exact parser/preflight tests:** exact rational values, exponent limits, allocation-before-reject assertions.
3. **Unit tests:** exact factor, dimension, case sensitivity and alias collisions.
4. **Semantic mapping tests:** token IDs to fields, sign/direction, speed/velocity, distance/displacement.
5. **Property tests:** round-trip token normalization, exact rational conversion, offset reconstruction.
6. **Adversarial tests:** huge coefficient/exponent, zero-width controls, malformed grouping, duplicate mention IDs.
7. **Integration tests:** QuestionRouter receives token IDs only; server builds payload from evidence.
8. **Handler boundary tests:** exact→float bridge rejects underflow/overflow and calls handler once.
9. **API/E2E tests:** Bengali and English natural-language questions reach the right capability and the lesson explains the converted value correctly.

### 8.2 Gold corpus record

Each corpus row should store:
- corpus_case_id;
- locale/profile version;
- raw question fixture (synthetic);
- expected token records and codepoint spans;
- expected normalized lexemes and exact values;
- expected unit IDs/dimensions;
- expected field assignments;
- expected ambiguity/error code;
- expected canonical QuantityEvidence digest;
- expected handler payload;
- expected float conversion state;
- reviewer/adjudication status.

The corpus must use synthetic questions and not contain real learner submissions. Store a corpus hash and reviewer metadata. Do not persist raw learner questions in operational telemetry.

### 8.3 Independence

- Lexer expected token records are manually adjudicated fixtures, not generated by the production scanner.
- Unit conversion expected values are derived from exact rational factors in a separate oracle module.
- Field assignment gold labels are reviewed by Physics/Bangla reviewers.
- The production handler and output validator must not generate their own expected fixtures.
- A test passing because the model repeated its own generated payload is not independent evidence.

---

## 9. Canonical contract corrections and unresolved decisions

### 9.1 Offset canonicalization

Document 40 remains the canonical QuantityEvidence field owner. Document 82's additional persisted UTF-8/UTF-16 offsets conflict with it.

Recommended resolution:
- canonical stored offsets: codepoints only;
- browser UTF-16 and UTF-8 byte offsets: derived;
- update document 82 with a supersession/correction note after owner approval.

### 9.2 Locale and unit decisions

- D19 locale/script/grouping policy remains OPEN.
- D04 unit allowlist/conversion policy remains OPEN.
- D18 server-owned token-ID field binding remains OPEN.
- D20 bilingual lexicon remains OPEN.
- D05 sign/axis semantics remain OPEN.
- D21 semantic coercion remains OPEN.
- D01 numeric/exponent/bit budgets remain OPEN.
- D03 exact decimal/precision semantics remain OPEN.
- D09 signed-zero behavior remains OPEN.
- D23 precision/uncertainty policy remains OPEN.

No candidate alias, locale rule or conversion factor is treated as approved because it appears in an architecture document.

---

## 10. Recommended next implementation sequence (not authorized)

1. Owner approves D19 grammar scope and D04 unit scope.
2. Freeze canonical QuantityEvidence/offset fields from document 40; resolve doc 82 conflict.
3. Implement only the bounded lexer and immutable token record model in a separate PR.
4. Add manually adjudicated token corpus; do not connect it to the LLM yet.
5. Implement exact numeric preflight and unit parser against the corpus.
6. Implement LLM token-ID mapping output with no numeric values.
7. Add server-side semantic assignment verifier and QuantityEvidence receipt.
8. Build server payload and checked float-v1 adapter.
9. Integrate with GlobalCore/CapabilitySpec and output evidence.
10. Only then allow a shadow pilot route; production remains blocked pending oracle/resource/owner gates.

No new dependency should be added until the standard-library implementation is shown insufficient by a documented grammar requirement and benchmark.

---

## 11. Exit state

| Area | Status |
|---|---|
| Numeric lexer source module | ABSENT |
| QuantityEvidence source model | ABSENT |
| FieldAssignment source model | ABSENT |
| Unit registry/normalizer | ABSENT in audited execution path |
| QuestionRouter numeric regex audit | COMPLETE |
| Semantic field-binding gap | CONFIRMED |
| Unit conversion gap | CONFIRMED |
| Bangla/English grammar research | DOCUMENTED; D19 OPEN |
| Exact preflight algorithm | DOCUMENTED; numeric limits UNKNOWN |
| Offset contract conflict | IDENTIFIED; owner resolution required |
| Acceptance corpus | SPECIFIED; not implemented |
| Repository tests | NOT RUN |
| Implementation approval | NOT GRANTED |
| Production admission | NONE |

**Final status:** IN_RESEARCH / DRAFT. This batch closes the source-level numeric lexer/QuantityEvidence reachability audit and defines the exact-token acceptance corpus. The current route remains LLM-numeric-payload plus presence-only grounding; it must not be treated as verified physical quantity evidence. No code, tests, dependencies, database, merge or deployment changed.

---

## 12. References

### Repository sources (audited main commit)

- [QuestionRouter](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/question_router.py)
- [Lesson API](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/api/index.py)
- [PhysicsEngine](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/physics_engine.py)
- [DemandDrivenSubjectEngine](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/src/engines/demand_driven_subject_engine.py)
- [QuestionRouter tests](https://github.com/boni321th-cyber/MindLoom-user/blob/56bb17cee4f6416a10aa33e1bd8664a921ac86aa/tests/test_question_router.py)

### Canonical architecture documents

- [40 — Canonical Linear Kinematics Contract](40-linear-kinematics-canonical-contract-baseline.md)
- [46 — Linear Kinematics Domain Decision Register](46-linear-kinematics-domain-decision-register.md)
- [59 — Question Numeric-Token & Unit-Evidence Pipeline Audit](59-question-numeric-token-unit-evidence-pipeline-audit.md)
- [60 — Bangla/English Numeric Grammar & Kinematics Unit Registry](60-bangla-english-numeric-grammar-and-kinematics-unit-registry.md)
- [70 — Numeric Lexeme Preflight & Allocation Guards](70-numeric-lexeme-preflight-exact-parse-complexity-and-allocation-guards.md)
- [82 — Bangla/English Numeric Lexeme Grammar & Unicode Contract](82-bangla-english-numeric-lexeme-grammar-locale-grouping-and-unicode-sign-contract.md)
- [83 — Bilingual Physics Semantic Lexicon](83-bangla-english-physics-semantic-lexicon-unit-aliases-and-deceleration-sign.md)
- [87 — Decimal Precision and Uncertainty](87-decimal-precision-significant-figures-measurement-uncertainty-and-rounding.md)

### External references

- Unicode CLDR 49 Bangla locale: https://unicode.org/cldr/charts/49/summary/bn.html
- CLDR TR35 number formatting: https://www.unicode.org/reports/tr35/tr35-79/tr35-numbers.html
- Python 3.12 fractions: https://docs.python.org/3.12/library/fractions.html
- Python 3.12 Decimal: https://docs.python.org/3.12/library/decimal.html
- Python 3.12 integer conversion limit: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation

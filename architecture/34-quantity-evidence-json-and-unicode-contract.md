# 34 — QuantityEvidence JSON Contract, Corpus Record Shape & Unicode Collision Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Evidence Schema and Unicode Safety  
**Document ID:** MINDLOOM-QUANTITY-SCHEMA-034  
**Version:** 0.1  
**Status:** SUPERSEDED DRAFT — retained as historical research; canonical field names, offsets and status vocabulary are defined in document 40. Do not implement this draft schema.  
**Parent documents:** 00–32 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** freeze a machine-readable QuantityEvidence receipt, define the JSONL gold-corpus record, audit English/Bangla alias collisions and establish Unicode/source-span handling.  
**Change type:** Documentation only. No application code, parser, dataset, test, dependency, database, merge or deployment changed.

---

## 0. Executive recommendation

Use a versioned JSON contract for QuantityEvidence and the evaluation corpus. Preserve the original question and source spans; do not normalize the entire question before recording offsets.

The safest parsing sequence is:
1. scan original Unicode text for numeric tokens and adjacent unit aliases;
2. record source offsets against the original Python string;
3. normalize only the captured numeric/unit token;
4. map it to a canonical unit ID;
5. let the model map mention IDs to fields;
6. deterministically validate dimensions and conversions;
7. emit canonical decimal text and a normalized payload.

Avoid whole-string NFKC transformations before span extraction because compatibility normalization can change string length and invalidate offsets.

---

## 1. QuantityEvidence receipt schema

Proposed top-level JSON shape:

```json
{
  "schema_version": "1.0.0",
  "parser_version": "quantity-parser-1.0.0",
  "normalization_version": "quantity-normalization-1.0.0",
  "semantic_rules_version": "kinematics-semantics-1.0.0",
  "conversion_table_version": "kinematics-units-1.0.0",
  "request_digest": "sha256:<digest>",
  "source_locale": "en|bn|mixed|unknown",
  "mentions": [
    {
      "mention_id": "q1",
      "start_char": 18,
      "end_char": 25,
      "raw_text": "36 km/h",
      "raw_number_text": "36",
      "normalized_number_text": "36",
      "raw_unit_text": "km/h",
      "unit_id": "velocity.km_per_h",
      "dimension": "velocity",
      "sign_state": "positive",
      "parse_state": "PARSED"
    }
  ],
  "assignments": [
    {
      "field_id": "initial_velocity_m_s",
      "mention_id": "q1",
      "semantic_rule_id": null,
      "source_value_text": "36",
      "source_unit_id": "velocity.km_per_h",
      "conversion_rule_id": "VELOCITY_KMH_TO_MS_V1",
      "canonical_value_text": "10",
      "canonical_unit_id": "velocity.m_per_s",
      "grounding_state": "GROUNDED"
    }
  ],
  "direction_policy_id": "INITIAL_DIRECTION_POSITIVE_V1",
  "input_schema_version": "1.0.0",
  "manifest_hash": "<capability-manifest-hash>",
  "evidence_state": "GROUNDED"
}
```

The digest placeholder is not a real value. The actual request digest must be SHA-256 of the original question's UTF-8 bytes.

### 1.1 Required enums

mention.parse_state:
- PARSED
- AMBIGUOUS
- UNSUPPORTED_UNIT
- INVALID

assignment.grounding_state:
- GROUNDED
- MISSING
- AMBIGUOUS
- DIMENSION_MISMATCH
- UNSUPPORTED_UNIT
- SIGN_AMBIGUOUS
- REJECTED

receipt.evidence_state:
- GROUNDED
- NEEDS_CLARIFICATION
- REJECTED

### 1.2 Offset semantics

- start_char is inclusive; end_char is exclusive.
- Offsets count Unicode code points in the original Python string, not UTF-8 bytes.
- raw_text must equal original_question[start_char:end_char].
- Do not calculate offsets against a normalized copy.
- If a later system uses UTF-16 offsets (e.g. browser selection), convert explicitly at the API boundary; never silently reinterpret code-point offsets.

### 1.3 Exact numeric representation

- raw_number_text preserves the original numeric token.
- normalized_number_text is ASCII-digit normalized but still decimal text.
- canonical_value_text is exact decimal/rational text after conversion.
- Do not convert to float until after unit normalization and magnitude admission.
- The handler boundary may then convert the approved canonical value to float.

### 1.4 Privacy-minimized persistence

The full receipt is useful in request memory and test artifacts. Persist only the minimum required evidence:
- parser/rule/schema versions;
- request digest;
- field-to-mention IDs;
- canonical values/units;
- conversion/semantic rule IDs;
- release state.

Persist raw question text only under an explicit retention/privacy policy. Do not store student identifiers inside the receipt.

---

## 2. Gold-corpus JSONL record schema

Each line in the corpus should be one immutable example:

```json
{
  "case_id": "LK-EN-SI-001",
  "corpus_version": "1.0.0",
  "split": "development",
  "language": "en",
  "question": "A car starts at 10 m/s and accelerates at 2 m/s^2 for 5 s.",
  "expected_route_state": "ROUTE",
  "expected_capability": "physics:linear_kinematics",
  "expected_mentions": [
    {
      "mention_id": "q1",
      "raw_text": "10 m/s",
      "dimension": "velocity",
      "unit_id": "velocity.m_per_s"
    },
    {
      "mention_id": "q2",
      "raw_text": "2 m/s^2",
      "dimension": "acceleration",
      "unit_id": "acceleration.m_per_s2"
    },
    {
      "mention_id": "q3",
      "raw_text": "5 s",
      "dimension": "time",
      "unit_id": "time.second"
    }
  ],
  "expected_assignments": [
    {
      "field_id": "initial_velocity_m_s",
      "mention_id": "q1",
      "canonical_value_text": "10",
      "canonical_unit_id": "velocity.m_per_s"
    }
  ],
  "expected_semantic_rule_ids": [],
  "expected_conversion_rule_ids": [],
  "expected_route_payload": {
    "initial_velocity_m_s": 10,
    "acceleration_m_s2": 2,
    "time_s": 5
  },
  "expected_clarification_code": null,
  "negative_tags": [],
  "annotation_state": "ADJUDICATED"
}
```

The example is illustrative and incomplete: a real record must include assignments for all three fields, exact source offsets, complete expected values and reviewer metadata. Do not use this example as an actual gold row.

Required corpus record properties:
- no real learner identifiers;
- stable case_id;
- exact Unicode question;
- immutable corpus version and split;
- exact mention spans;
- expected dimension/unit/field mapping;
- expected canonical values;
- expected conversion/semantic rules;
- expected route or clarification;
- annotation/adjudication state.

---

## 3. Unicode normalization strategy

### 3.1 Preserve source text

Store the exact original question unchanged. The parser scans it and records spans before any transformation.

### 3.2 Normalize captured tokens only

Recommended targeted normalization:
- Bengali digits ০–৯ → ASCII 0–9;
- Arabic-Indic digits only if explicitly approved;
- Unicode minus U+2212 → ASCII minus for numeric parsing;
- fullwidth plus/minus only if present and reviewed;
- NFC normalization for captured unit tokens;
- English casefolding for alias matching;
- NBSP/narrow NBSP treated as whitespace within captured unit text;
- targeted slash variants normalized only inside unit tokens;
- superscript ² and caret ^2 matched by explicit unit aliases;
- preserve raw_text/raw_unit_text exactly.

Do not apply whole-string NFKC before offset extraction.

### 3.3 Numeric syntax

First version should support:
- optional plus/minus;
- integer;
- decimal point;
- Bengali digits;
- leading decimal only if the corpus explicitly includes it.

Defer unless reviewed:
- comma decimal separators;
- thousands separators;
- scientific notation;
- mixed fractions;
- Unicode vulgar fractions.

Ambiguous numeric syntax must clarify rather than guess.

---

## 4. Alias collision audit

| Alias/pattern | Collision risk | Decision |
|---|---|---|
| m | metre vs minute shorthand; broad substring | REJECT as standalone |
| s | can appear inside other tokens | Accept exact token only in time context |
| sec | can be part of a longer word | Exact token boundary |
| min | may occur inside “minimum” | Exact token boundary |
| h/hr | single-letter ambiguity | Accept only exact token after numeric mention and in time context |
| m/s | overlaps m/s² prefix | Longest-match rule |
| m/s² | superscript/caret variants | Explicit alias alternatives |
| cm/s | shares suffix with m/s | Longest-match rule |
| km/h | no ambiguity when exact | Accept exact token |
| mps | can appear in unrelated text | Exact token boundary |
| মি | ambiguous abbreviation | REJECT standalone |
| মি/সে | velocity compound | Accept after Bangla reviewer approval |
| মি/সে² | acceleration compound | Longest-match before মি/সে |
| সে | possible seconds shorthand/word fragment | Defer standalone; allow only in approved compound |
| মিনিট | full word | Accept after reviewer approval |
| ঘণ্টা / ঘন্টা | spelling variants | Map to one canonical time unit |
| কিমি/ঘণ্টা | velocity compound | Accept after reviewer approval |
| সেমি/সে | velocity compound | Accept after reviewer approval |

### 4.1 Longest-match rule

When multiple aliases share a prefix:
- prefer the longest valid alias;
- verify token boundary after the match;
- verify expected dimension against target field;
- reject if more than one unit interpretation remains.

Examples:
- m/s² must not be truncated to m/s;
- মি/সে² must not be truncated to মি/সে;
- cm/s must not be interpreted as m/s starting at the second character.

---

## 5. Parser implementation constraints

The parser should be a small deterministic utility:
- no external NLP dependency;
- no model call;
- no dynamic regex from user input;
- compiled allowlisted patterns;
- bounded question length;
- bounded number of mentions;
- deterministic ordering;
- exact source spans;
- no code execution;
- no arbitrary unit expression parsing.

The parser returns candidate mentions only. It does not decide field semantics by itself.

The model may map mention IDs to capability fields, but the verifier must reject:
- non-existent mention IDs;
- overlapping/duplicated assignments where disallowed;
- incompatible dimensions;
- unsupported unit IDs;
- conversion rule mismatch;
- semantic rule without matching source phrase;
- ungrounded numeric values.

---

## 6. Corpus integrity checks

Before accepting a corpus release:
- validate every JSONL row against the corpus Pydantic model;
- verify case_id uniqueness;
- verify split membership and counts;
- verify every source span reproduces raw_text;
- verify mention spans do not overlap unexpectedly;
- verify unit_id belongs to the declared dimension;
- verify conversion_rule_id matches source/target unit;
- verify canonical value equals exact rational conversion;
- verify semantic rule preconditions;
- verify all locked-test rows are adjudicated;
- hash the file and each split;
- ensure no private learner data exists.

The corpus itself must not contain executable expressions or user-supplied code.

---

## 7. Required Unicode/alias tests

- Bengali digits preserve raw source span and normalize correctly.
- Unicode minus and ASCII minus map to the same sign while raw text remains unchanged.
- Superscript ² and ^2 map to the same approved acceleration unit.
- NFC variants map to the same alias only when the reviewed canonical token matches.
- NBSP/narrow NBSP do not break unit recognition.
- zero-width characters do not create false alias matches.
- m/s² wins over m/s by longest match.
- মি/সে² wins over মি/সে by longest match.
- standalone m/মি/সে are rejected or clarified according to policy.
- substring traps do not match inside longer words.
- code-point spans remain correct for mixed Bengali/English text before and after non-ASCII characters.
- source spans reproduce the exact original substring.
- Unicode normalization never changes the saved original question.

---

## 8. Remaining decisions

- Whether Arabic-Indic digits are supported in addition to Bengali digits.
- Whether comma decimals are supported.
- Whether scientific notation is supported.
- Whether standalone “sec”, “min”, “hr” aliases are approved for Bangla mixed-language input.
- Whether raw question text may be retained with the evidence receipt, and for how long.
- Whether the first release enables non-SI conversions.

No implementation should begin until the alias list and privacy/retention choices are reviewed.

---

## 9. Audit limitations and next batch

This document defines JSON shapes and a Unicode safety policy. It did not:
- create a JSON Schema/Pydantic class;
- create JSONL corpus rows;
- implement Unicode normalization;
- test the parser against real Bengali text;
- receive language-review approval.

**Next batch:** conduct a source-level review of the current API request size/character limits and identify where QuantityEvidence should be created, passed, hashed and discarded. Define privacy-safe persistence and the exact API boundary without changing application code. No code changes until owner approval.

**Current conclusion:** source spans must be measured on the original Unicode string. Normalize only captured tokens, use longest-match aliases, and keep raw/canonical values linked. This is essential for trustworthy Bengali/English quantity grounding.


### Supersession notice

Document 40 is the canonical contract baseline. This draft's start_char/end_char and other provisional names are historical only. New work must use start_codepoint/end_codepoint, the canonical QuantityEvidence field registry and document 40's display_state/persistence_state enums.

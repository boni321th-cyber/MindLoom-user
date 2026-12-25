# 61 — Numeric Lexer Adversarial Grammar, Ambiguity & Exact-Value Policy

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Document ID:** MINDLOOM-NUMERIC-LEXER-061  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — threat model and policy proposal; no parser implementation  
**Parent documents:** 30, 34, 38, 40, 59, 60  
**Scope:** adversarial lexical parsing, locale ambiguity, Unicode signs, grouping, scientific notation, exact rational conversion, significant figures, denial-of-service bounds and parser rollback.  
**Change type:** Documentation only. No code, tests, dependencies, dataset, database, merge or deployment changed.

---

## 0. Executive conclusion

The numeric lexer must be a bounded deterministic scanner, not a permissive "find every number" regular expression.

Canonical policy:
1. Preserve the original question and code-point spans.
2. Detect locale/script profile before parsing grouped numbers.
3. Parse one complete numeric token at a time.
4. Reject malformed grouping rather than splitting it into smaller values.
5. Preserve raw lexeme and exact decimal value separately.
6. Keep superscript unit exponents out of numeric-token extraction.
7. Parse scientific notation as one token with bounded coefficient/exponent.
8. Perform unit parsing and field assignment as separate linked stages.
9. Preserve rational conversion exactly until the handler boundary.
10. Apply significant-figure formatting only to learner display, never to internal calculation.
11. Treat ambiguity as NEEDS_CLARIFICATION, not best-effort coercion.

D01/D03/D04/D06 remain open. No grammar or conversion is approved for implementation.

---

## 1. Threat model

### 1.1 Assets to protect

- Original learner numeric meaning.
- Sign and decimal precision metadata.
- Number-to-unit association.
- Unit-to-physical-dimension association.
- Semantic field assignment.
- Deterministic canonical input payload.
- Bounded CPU, memory and output during parsing.
- Evidence integrity across API, router, planner and handler.

### 1.2 Adversarial and accidental inputs

The lexer must handle malformed grouping, mixed Bengali/Latin digits, Unicode minus/dash confusion, superscript unit exponents, very long coefficients, huge scientific exponents, repeated identical values, adjacent quantities without whitespace, unknown unit suffixes, prose containing years or unrelated numbers, visually confusable Unicode characters, and embedded instructions attempting to override parser policy.

### 1.3 Security boundary

The learner question is untrusted data. It must never:
- construct a regex pattern;
- select a parser implementation or unit library;
- supply arbitrary Python expressions to evaluate;
- choose a filesystem path or model name;
- change unit conversion factors;
- override numeric policy version;
- bypass deterministic schema/dimension checks.

The LLM output is also untrusted. It may nominate token IDs and semantic roles, but cannot create numeric tokens, change exact values, or select arbitrary conversion factors.

---

## 2. Locale/script profile selection

### 2.1 Candidate v1 profiles

- bn: Bengali locale numeric formatting, Bengali and Latin digits subject to script policy, decimal point, comma grouping with primary 3/secondary 2.
- en: explicitly selected English locale profile; initial implementation should choose one declared convention (e.g. en-US), not claim all English locales.
- mixed: question contains multiple languages/scripts; numeric grammar must be selected from explicit context or per-token evidence, not one global assumption.
- unknown: insufficient locale evidence; only unambiguous ungrouped forms may be parsed automatically.

### 2.2 Do not infer locale from one comma alone

Examples:
- 1,234 is a valid grouped integer in both common en-US and Bangla grouping; numeric value is 1234.
- 1,234,567 is valid western grouping but not Bangla 3+2 grouping.
- 1,23,456 is valid Bangla/Indian grouping but not en-US grouping.
- 1,00,000 is valid Bangla/Indian grouping but invalid en-US grouping.
- 1,20 is invalid grouping under both profiles and must not silently mean 1.20.
- 1.234 is decimal under both candidate profiles because CLDR Bangla decimal marker is dot.

If two profiles parse a token to different values, require clarification. If both produce the same exact value, preserve the selected profile and raw grouping style.

### 2.3 Mixed digit scripts

Candidate v1 rule:
- Bengali-only digits in a token: accept under bn/mixed profile.
- ASCII-only digits: accept under bn/en profile.
- Bengali and ASCII digits mixed within one token: reject as MIXED_SCRIPT_NUMERAL unless D06 explicitly enables it.
- Different tokens in one question may use different scripts, but each token retains its own script metadata.

---

## 3. Deterministic numeric grammar

The scanner should use a finite, ordered grammar with bounded token length. A regular expression may identify candidate starts, but a state machine/parser must consume and validate the complete token.

### 3.1 Decimal integer and decimal fraction

Candidate forms:
- 123
- ১২৩
- +123
- −123
- 12.5
- ১২.৫
- .5, only if owner approves tolerant input
- ০.৫
- 1.20, preserving the raw precision signal while retaining exact value 1.20

### 3.2 Grouped integer

The parser validates grouping by locale:
- en-US candidate: first group 1–3 digits, following groups exactly 3;
- bn candidate: rightmost group exactly 3, preceding groups exactly 2, first group 1–2;
- grouping separators must be consistent within a token;
- no empty groups;
- no group separator adjacent to decimal/exponent separator;
- malformed grouping rejects the entire candidate numeric token.

Do not parse 1,00,000 as tokens 1, 00, 000. It is one malformed token under en-US, or one valid token under bn.

### 3.3 Scientific notation

Candidate forms:
- 1e-3
- 1E+6
- ১.২E−৩
- 1.2 × 10⁻³
- 1.2×10^-3

The entire scientific expression is one token. Exponent digits must never leak as separate numeric mentions.

Multiplication notation requires a separate grammar production: coefficient, multiplication sign ×, base exactly 10, exponent marker/superscript or caret exponent, signed exponent. Do not treat arbitrary 1×2 as scientific notation.

### 3.4 Fraction and ratio syntax

Defer in v1:
- 1/2
- 3:4
- 1 1/2
- ½

These may represent a rational number, ratio, unit quotient, or separate values. Support requires a field/context-specific grammar and corpus evidence.

---

## 4. Unicode sign and confusable policy

### 4.1 Candidate minus characters

- U+002D HYPHEN-MINUS: -
- U+2212 MINUS SIGN: −
- U+FF0D FULLWIDTH HYPHEN-MINUS: －
- U+FE63 SMALL HYPHEN-MINUS: ﹣

Only treat a sign as numeric when it occurs in a valid sign position directly attached to a numeric token, allowing only explicitly approved spacing.

Do not automatically convert en dash U+2013, em dash U+2014 or figure dash U+2012 in prose to a negative sign. Preserve the original code point in raw lexeme and record normalized sign.

### 4.2 Bidirectional and zero-width controls

- Do not strip invisible Unicode controls from the original source.
- If bidi controls or zero-width characters occur inside a numeric/unit token, mark the token suspicious/invalid unless an explicitly approved script rule permits it.
- Keep raw text and code-point offsets intact.
- Never allow invisible characters to create a false unit alias or change token order.

### 4.3 Superscript distinction

- m/s²: the ² belongs to the unit exponent.
- 1.2 × 10⁻³: superscript ⁻³ belongs to the numeric exponent.
- standalone ²: not a decimal digit token.
- 2² in a mathematics expression is not a physical quantity and must be handled by mathematical-expression grammar, not the Physics quantity lexer.

The lexer needs state/context to distinguish superscript exponents in a unit from scientific notation and ordinary mathematical notation.

---

## 5. Exact numeric representation

### 5.1 Preserve three representations

Each token keeps:
1. raw_lexeme: exact original source characters;
2. normalized_lexeme: normalized ASCII numeric syntax;
3. exact_value: Decimal or Fraction value.

Do not overwrite one with another.

### 5.2 Decimal precision

Decimal("1.20") retains exponent/scale information that Decimal("1.2") does not. Preserve:
- coefficient digits;
- decimal scale;
- exponent;
- significant digit count as source metadata;
- exact numeric value.

Significant digit count is not automatically measurement uncertainty. The learner may write 1.20 as a formatting convention rather than a formal uncertainty statement. Do not infer uncertainty without context.

### 5.3 Exact unit conversion

Represent conversion factors as rational numerator/denominator.

Example:
60 km/h × 5/18 = 50/3 m/s.

The exact canonical value is 50/3 m/s, not the rounded decimal 16.67 m/s.

Rules:
- retain exact Fraction/Decimal representation through normalization;
- do not round intermediate values;
- convert to binary64 only at the current handler boundary if the handler requires float;
- record the exact conversion rule ID and rational factor;
- record the final float representation used by the handler for oracle binding.

### 5.4 Repeating decimal display

For 60 km/h:
- exact value: 50/3 m/s;
- possible display: 16.7 m/s or 16.67 m/s depending on input precision/lesson convention;
- calculation uses exact 50/3 until the float handler boundary;
- display must state that the decimal is rounded if it is not exact.

Do not select significant-figure rounding until D03 and the relevant curriculum convention are approved.

### 5.5 Significant figures and uncertainty

Separate source lexical precision, measurement uncertainty, arithmetic precision and display rounding.

A token such as 1.20 has three significant figures under common conventions, but this does not prove the measured quantity has known uncertainty. Unit conversion preserves relative precision but may produce a repeating decimal. A derived result's significant figures depend on the problem's measurement/rounding convention, not simply on the Python float.

First release should preserve source precision metadata, avoid claiming uncertainty, show exact fractions where pedagogically useful, and use a documented display rounding policy only after owner/domain approval.

---

## 6. Resource and denial-of-service bounds

The lexer must bound work before Decimal/Fraction construction.

Candidate engineering safeguards, to be calibrated and approved:
- maximum numeric token raw length;
- maximum coefficient digit count;
- maximum exponent digit count;
- maximum absolute decimal exponent;
- maximum numeric tokens per question;
- maximum unit expression length;
- maximum unit-expression nesting depth;
- maximum total source characters scanned;
- maximum ambiguous candidate alternatives per token.

Do not invent numeric values for these caps. Derive them from the 6,000-character API question bound, school/HSC curriculum value ranges, exact Decimal/Fraction operation cost, parser corpus maximum valid cases and target-runtime benchmarks.

Reject huge exponent strings before constructing Decimal values with enormous exponents or Fractions with enormous powers of ten. Reject oversized grouped tokens before integer conversion.

Use a single-pass scanner with linear-time behavior in question length. Avoid nested unbounded regex backtracking. Unit alias lookup should use a compiled trie or longest-match table with a fixed maximum alias count and length.

---

## 7. Unit parser boundary

Numeric lexing and unit parsing are separate grammars.

The numeric scanner returns numeric token span, exact raw numeric lexeme, exact value, script/grouping/sign metadata.

The unit scanner returns unit token span, exact raw unit lexeme, canonical unit ID, dimension vector, conversion rule ID or unsupported state, and unit-registry version.

The quantity assembler binds them only when:
- number and unit are adjacent under approved whitespace rules;
- no intervening unrelated token exists;
- dimension matches the field candidate;
- alias resolution is unique.

Do not let a unit suffix become part of a numeric lexeme. Do not let ² in m/s² become a second numeric mention.

---

## 8. Ambiguity matrix

| Input | Potential interpretations | Required behavior |
|---|---|---|
| 1,234 | Grouped 1234 under en and bn profiles | Accept only with recorded locale/grouping profile; exact value same |
| 1,234,567 | en grouping vs invalid bn grouping | Require en profile; otherwise clarify/reject |
| 1,23,456 | bn/Indian grouping | Accept only bn-compatible profile |
| 1,00,000 | bn/Indian grouping vs invalid en grouping | Accept only bn profile |
| 1,20 | malformed grouping vs decimal comma | Clarify; never guess |
| 1.20 | Decimal | Accept; preserve trailing zero |
| −2 | Unicode minus numeric sign | Accept only as attached numeric sign |
| –2 | En dash vs negative | Clarify/reject unless explicit rule |
| 1e-3 | Scientific notation | One token |
| 1.2 × 10⁻³ | Scientific multiplication notation | One token only if enabled |
| m/s² | Acceleration unit | Unit token; no numeric token 2 |
| 2² | Mathematical power | Not a Physics quantity without unit/context |
| 60km/h | Number+unit without space | Accept only if no-space rule approved |
| 5 g | Gram, standard gravity, variable g | Clarify; no implicit constant mapping |
| 5 ms | Millisecond | Not metre-second |
| 5 m s | Product of units | Not millisecond; likely unsupported for kinematics |
| ১2 | Mixed Bengali/ASCII digits | Reject under strict v1 script policy |
| zero-width character inside numeric phrase | Confusable token | Mark suspicious; no silent stripping |

---

## 9. Parser output and failure codes

Suggested internal states:
- PARSED_EXACT;
- PARSED_WITH_NORMALIZATION;
- AMBIGUOUS_LOCALE;
- INVALID_GROUPING;
- MIXED_SCRIPT_NUMERAL;
- INVALID_SIGN_POSITION;
- INVALID_SCIENTIFIC_NOTATION;
- EXPONENT_LIMIT_EXCEEDED;
- TOKEN_LENGTH_EXCEEDED;
- UNSUPPORTED_NUMERIC_FORM;
- UNIT_NOT_FOUND;
- UNIT_AMBIGUOUS;
- UNIT_DIMENSION_MISMATCH;
- NUMBER_UNIT_ASSOCIATION_AMBIGUOUS.

Do not collapse these into a generic invalid-number state. The learner-facing clarification should be concise and localized, while internal diagnostics preserve exact code and span.

---

## 10. Versioning and rollback

Each parser release must bind:
- parser_semver;
- locale_data_version (CLDR release);
- numeric_grammar_version;
- unit_registry_version;
- conversion_policy_version;
- semantic_rule_version;
- corpus_digest;
- schema_digest.

A change to grouping acceptance, sign aliases, exponent grammar, Unicode normalization, unit aliases, conversion factors or semantic rules invalidates prior route-accuracy evidence and triggers the locked corpus again.

Rollback must restore the complete compatible bundle, not just parser code. A parser must never emit a newer unit ID than the runtime manifest supports.

---

## 11. Adversarial acceptance tests

Add locked-corpus cases:
1. Long repeated separators.
2. Thousands of sign characters.
3. Exponent with thousands of digits.
4. Nested-looking unit expressions.
5. Repeated Unicode combining marks.
6. Bidi controls inside number/unit spans.
7. Zero-width characters between digits.
8. Visually confusable Latin/Bengali digits.
9. Repeated same values assigned to different fields.
10. Number followed by unknown alphabetic suffix.
11. Malformed grouping at the end of a 6,000-character question.
12. Scientific notation adjacent to a unit exponent.
13. Model mapping a distance token to velocity.
14. Model inventing a converted value with no approved conversion receipt.
15. Stale unit-registry version in the TaskPlan.
16. Parser rollback where old evidence must not be accepted by new manifest.

For every rejected case, verify bounded scan time, no large Decimal/Fraction allocation, no handler invocation, no silent token splitting, stable error code and original source span preservation.

---

## 12. Decision status

| Decision | Status |
|---|---|
| Bengali decimal/grouping profile | Evidence-backed candidate; approval pending |
| Mixed digit scripts | Strict reject candidate; approval pending |
| Unicode minus | Accept as numeric sign only in strict position; approval pending |
| Scientific E notation | Candidate; grammar/bounds approval pending |
| Multiplication/superscript scientific notation | Defer until separate grammar test pass |
| Fractions/ratios | Defer |
| Number-unit no-space | Defer |
| Exact rational conversion | Recommended design; D04 unit allowlist still open |
| Significant-figure display | Preserve metadata; display policy open |
| Exponent/token budgets | Must be measured/approved; not assigned |
| Parser dependency | Standard library candidate; no package added |

No owner decision is inferred.

---

## 13. Next research sequence

1. Reconcile this threat model with canonical QuantityEvidence schema in document 40.
2. Build a 100-case parser adversarial corpus that includes the high-risk cases in section 11.
3. Compare locale grouping behavior against CLDR for bn, bn-BD and the selected English locale.
4. Verify exact rational factors and named constants against BIPM/NIST sources.
5. Define parser resource caps from the 6,000-character question maximum and target benchmarks.
6. Obtain Bangla Physics reviewer approval for aliases and semantic phrases.
7. Present D03/D04/D06 decisions in the owner brief.
8. Only after explicit approval, implement the scanner as an isolated shared utility.

**Audit statement:** research/documentation only. No application code, parser, tests, dependencies, database, merge or deployment changed.

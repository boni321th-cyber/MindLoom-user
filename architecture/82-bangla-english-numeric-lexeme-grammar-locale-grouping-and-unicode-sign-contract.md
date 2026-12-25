# 82 — Bangla/English Numeric Lexeme Grammar, Locale Grouping & Unicode Sign Contract

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 79 — locale-aware numeric source tokenization  
**Document ID:** MINDLOOM-BN-EN-NUMERIC-GRAMMAR-082  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — grammar proposal; D19 OPEN  
**Parent documents:** 00, 46, 60, 69, 70, 72, 81  
**CLDR reference:** Unicode CLDR 49, release 2026-10-22  
**Runtime target:** Python 3.12  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The current MindLoom numeric-grounding regex does not preserve all number forms used in Bangla and English questions. It is particularly unsafe for Unicode minus and incomplete for scientific notation, grouping and source-span preservation.

The current Unicode CLDR 49 data gives a concrete locale baseline:
- Bangla bn default numbering system: beng;
- Bangla native numbering system: beng;
- Bengali digits: ০১২৩৪৫৬৭৮৯;
- decimal separator: period;
- grouping separator: comma;
- plus sign: plus;
- minus sign: hyphen-minus;
- exponential symbol: E;
- Bangla standard decimal grouping pattern: #,##,##0.### (South Asian 3-2 grouping);
- English standard decimal grouping pattern: #,##0.### (3-3 grouping).

The bn_BD CLDR file inherits the Bangla language data; the Bengali digit system is defined in CLDR's supplemental numbering systems data.

**Recommendation:** pin a small, static CLDR-derived locale profile for bn-BD and en; support Bengali and Latin digit sets as explicitly recognized scripts; preserve raw tokens and source spans; normalize only approved digits/separators/signs; reject mixed-script numeric tokens by default; and validate grouping rather than deleting commas.

Scientific notation must be treated as one numeric lexeme. Unicode mathematical minus U+2212 may be accepted as a carefully scoped sign alias, while en dash/em dash must not be silently converted to minus.

New owner decision D19 is proposed for mixed-script and grouping policy.

## 1. CLDR 49 source evidence

### 1.1 Bangla locale

Inspected:
- Repository: https://github.com/unicode-org/cldr
- Ref: release-49
- File: common/main/bn.xml
- Blob SHA: a0535c240157ea87811a98c33e591a924d0f86a4

The source records:
- defaultNumberingSystem=beng;
- native=beng;
- Bengali decimal/group/plus/minus/exponential symbols inherited through CLDR locale data;
- a Bangla decimal pattern with South Asian grouping.

The bn_BD.xml file is a small locale override and inherits the bn number data.

### 1.2 Bengali digits

Inspected:
- File: common/supplemental/numberingSystems.xml;
- Blob SHA: e0bdfe12b5c81f2ed94b3b5aa3001087f345801a.

CLDR defines numbering system beng as the digit set:

০১২৩৪৫৬৭৮৯

### 1.3 Bangla and English grouping patterns

CLDR 49 Bangla summary:
- standard decimal pattern: #,##,##0.###.

CLDR 49 English standard decimal pattern:
- #,##0.###.

The Bangla grouping convention is:
- rightmost group: 3 digits;
- preceding groups: 2 digits each;
- leftmost group: 1–2 digits.

Examples:
- ১২,৩৪,৫৬৭
- 12,34,567

The English grouping convention uses groups of three:
- 1,234,567

### 1.4 Symbol data

The CLDR 49 Bangla summary lists:
- decimal: period;
- group: comma;
- plus: plus;
- minus: hyphen-minus;
- exponential: E.

Do not infer that a comma is a decimal separator in the supported bn-BD/en first-slice parser.

Sources:
- CLDR 49 release note: https://cldr.unicode.org/downloads/cldr-49
- CLDR 49 Bangla summary: https://unicode.org/cldr/charts/49/summary/bn.html
- CLDR source bn.xml: https://github.com/unicode-org/cldr/blob/release-49/common/main/bn.xml
- CLDR numbering systems: https://github.com/unicode-org/cldr/blob/release-49/common/supplemental/numberingSystems.xml
- CLDR number specification: https://www.unicode.org/reports/tr35/tr35-79/tr35-numbers.html

## 2. Supported digit sets

### 2.1 Latin digits

0123456789

### 2.2 Bengali digits

০১২৩৪৫৬৭৮৯

### 2.3 Script-mixing policy

A numeric token should not silently mix Bengali and Latin digit scripts.

Examples:
- ১২৩.৪৫: Bengali-only token;
- 123.45: Latin-only token;
- ১২৩.45: mixed-script token;
- 1২3: mixed-script token.

Recommended first-slice rule:
- accept Bengali-only or Latin-only digits within a numeric token;
- allow different tokens in the same question to use different scripts;
- reject mixed-script digits inside one token as NUMERIC_MIXED_DIGIT_SCRIPTS;
- ask the learner to restate the number rather than silently normalize it.

This prevents visually confusing or accidental script mixing from becoming an unreviewed calculation input.

## 3. Sign grammar

### 3.1 CLDR locale sign

CLDR's locale minus sign is U+002D HYPHEN-MINUS; plus is U+002B PLUS SIGN.

### 3.2 Mathematical minus alias

U+2212 MINUS SIGN is commonly used in mathematical text. It may be accepted as a sign alias only when:
- immediately precedes a numeric token;
- the token boundary is unambiguous;
- the sign is preserved in the raw source span;
- the canonical normalized sign is recorded separately.

Do not normalize:
- U+2013 EN DASH;
- U+2014 EM DASH;
- ordinary hyphenated prose.

A dash surrounded by whitespace is not automatically a numeric sign.

### 3.3 Word-based sign cues

Bangla/English words such as “negative”, “minus”, “ঋণাত্মক”, “বিয়োগ”, “positive”, “ধনাত্মক” and “প্লাস” are semantic cues, not numeric glyphs.

They belong to the D18 field-binding/context layer, not the low-level numeric lexer. For example, “subtract 10” may describe an operation rather than a negative quantity.

If the sign word's role is ambiguous, ask.

## 4. Decimal grammar

Candidate canonical grammar after narrow locale normalization:

- number = optional sign + significand + optional exponent;
- significand = grouped integer with optional fraction, ungrouped integer with optional fraction, or leading-decimal form;
- exponent = E/e + optional sign + one or more digits.

Rules:
- at least one digit is required;
- decimal separator is period for bn/en profiles;
- grouping separator is comma and appears only in the integer part;
- group separators must follow an approved grouping pattern;
- no whitespace may appear inside a numeric token in the first slice;
- trailing decimal point (e.g. 5.) is ambiguous in prose and should not be consumed as a complete decimal without a following digit;
- leading decimal (e.g. .5) may be accepted as 0.5 if token boundaries are clear;
- exponent digits are part of the same token;
- NaN, Infinity, Inf and sNaN are rejected;
- slash fractions are unsupported in the decimal quantity grammar.

## 5. Grouping validation

Do not delete commas blindly.

### 5.1 Bangla 3-2 pattern

Valid examples:
- ১,২৩৪;
- ১২,৩৪৫;
- ১,২৩,৪৫৬;
- ১২,৩৪,৫৬৭;
- 1,23,456.

Invalid examples under strict Bangla grouping:
- ১২৩,৪৫৬;
- ১,২,৩৪৫;
- ১২,৩৪৫৬;
- ১,২৩,৪৫,৬৭.

### 5.2 English 3-3 pattern

Valid examples:
- 1,234;
- 12,345;
- 123,456;
- 1,234,567.

Invalid examples under strict English grouping:
- 1,23,456;
- 12,34,567;
- 1,2345.

### 5.3 Mixed Bangla/English prose

A Bangla question may contain Latin digits and English-style grouping. A user may also use Bengali grouping with Latin digits.

A safe parser can:
- select the default locale profile from the UI/question language;
- try only the approved grouping patterns for that request;
- require at least one complete valid parse;
- record which grouping pattern was used;
- if multiple accepted profiles produce different numeric values, ask for clarification;
- if both produce the same value, retain the raw grouping style as metadata.

Do not silently reinterpret comma as a decimal separator in the first slice.

## 6. Scientific notation

### 6.1 E notation

Support a bounded scientific-notation grammar:

- 1.5e3
- 1.5E+3
- ১.৫e৩
- ১.৫E-৩

The exponent must remain part of the same token. It must pass doc 70's exponent-digit and exponent-magnitude preflight before exact construction.

The parser must not split 1e-3 into separate numbers 1 and 3.

### 6.2 Multiplication-by-ten notation

Common scientific notation also appears as:
- 1.5 × 10^3;
- ১.৫ × ১০^৩;
- 1.5×10³.

This is a separate mathematical notation production, not the same lexical grammar as E notation.

Recommended staging:
- first release: support E notation only;
- later extension: support ×10^n with explicit power marker and bounded exponent;
- superscript digits/signs require a dedicated allowlist;
- do not treat every × expression as scientific notation.

### 6.3 Unit exponents are not numeric exponents

The superscript ² in m/s² belongs to the unit expression, not the preceding numeric token. The number lexer and unit lexer must return separate source spans.

## 7. Unicode normalization and source offsets

### 7.1 Narrow normalization only

Do not apply broad NFKC normalization to the entire question. It can change mathematical symbols, superscripts, unit notation and compatibility characters.

Use a narrow mapping table for:
- Bengali digits → ASCII digits;
- Latin digits → unchanged;
- U+2212 mathematical minus → canonical sign, when valid;
- CLDR decimal/group symbols → canonical separators.

Preserve the original source lexeme exactly.

### 7.2 Offset representation

The source question may contain Bengali text, combining marks and supplementary Unicode characters.

Store:
- start/end Unicode codepoint offsets;
- start/end UTF-8 byte offsets;
- start/end UTF-16 code-unit offsets for JavaScript UI highlighting;
- original raw substring;
- normalized token separately.

Never calculate offsets after normalizing the full question. Tokenize the original string and retain a mapping to normalized characters.

### 7.3 Invisible and formatting characters

Do not silently strip arbitrary zero-width or bidirectional formatting controls from inside a numeric token.

If an invisible control appears within a token:
- reject as NUMERIC_INVISIBLE_CONTROL;
- preserve the source span for diagnostics;
- do not join digits across the control.

Whitespace outside a numeric token may be handled by the language tokenizer; whitespace inside a token is accepted only if a specific locale grammar explicitly defines it as a grouping separator.

## 8. Parser architecture

Recommended deterministic pipeline:

1. Preserve original question bytes/string.
2. Detect request language/profile (bn-BD, en, mixed).
3. Scan bounded source codepoints.
4. Recognize approved digit scripts and signs.
5. Build numeric token candidates with exact source spans.
6. Validate grouping and decimal syntax.
7. Attach exponent as part of the same token.
8. Enforce raw bytes, coefficient digits, exponent digits and magnitude limits.
9. Normalize token to canonical ASCII lexeme.
10. Parse exact rational value.
11. Return token ID, raw token, normalized token, script/grouping profile and source offsets.
12. Pass token IDs to the LLM for semantic field proposals.
13. Validate field and unit binding server-side as in doc 81.

The lexer must be linear in the already-bounded source length. Avoid unbounded backtracking regular expressions.

## 9. Candidate parser errors

| Error | Meaning |
|---|---|
| NUMERIC_MIXED_DIGIT_SCRIPTS | Bengali and Latin digits mixed in one token |
| NUMERIC_GROUPING_INVALID | Grouping does not match an approved pattern |
| NUMERIC_DECIMAL_SEPARATOR_AMBIGUOUS | Separator interpretation not unique |
| NUMERIC_SIGN_AMBIGUOUS | Sign glyph/word cannot be bound safely |
| NUMERIC_INVISIBLE_CONTROL | Hidden control inside numeric token |
| NUMERIC_EXPONENT_MALFORMED | Scientific exponent incomplete/invalid |
| NUMERIC_EXPONENT_OUT_OF_BUDGET | Exponent exceeds parser budget |
| NUMERIC_TOKEN_TOO_LONG | Raw token exceeds byte/character budget |
| NUMERIC_LEXEME_UNSUPPORTED | Unsupported notation |
| NUMERIC_SCRIPT_UNSUPPORTED | Digit script not in allowlist |

Errors must not echo an unbounded raw token.

## 10. Required adversarial test matrix

Future tests must include:
- all ten Bengali digits individually and in long sequences;
- all ten Latin digits;
- mixed digit scripts in one token;
- Bengali and Latin tokens in the same question;
- Bengali 3-2 grouping;
- English 3-3 grouping;
- malformed comma grouping;
- same numeric value expressed in both grouping styles;
- decimal point in Bengali and Latin tokens;
- leading decimal .5;
- trailing decimal 5.;
- Unicode minus U+2212;
- ASCII hyphen-minus U+002D;
- en dash/em dash rejection as numeric sign;
- Bengali negative words in quantity and subtraction contexts;
- 1e-3 and ১.৫E+৩;
- malformed exponent;
- exponent-digit and exponent-magnitude budget boundaries;
- ×10^3 and superscript scientific notation;
- unit exponent m/s² not merged into number;
- zero-width control inside digits;
- codepoint/UTF-8/UTF-16 offset round-trip;
- duplicate numeric tokens with distinct source spans;
- no broad NFKC transformation of the original question.

These are test designs, not executed tests.

## 11. New owner decision D19 — Locale and mixed-script numeric policy

**Question:** which locale/script/grouping combinations should the first numeric parser accept?

Options:
- **A. Strict locale-only:** bn-BD accepts Bengali digits and 3-2 grouping; en accepts Latin digits and 3-3 grouping.
- **B. Bangla-first with Latin-digit support:** bn-BD accepts Bengali/Latin digits but applies only Bangla grouping.
- **C. Controlled dual-profile acceptance:** accept Bengali and Latin digits; validate Bangla and English grouping patterns explicitly; preserve script/grouping metadata; reject mixed-script tokens and ambiguous parses.
- **D. Accept all Unicode decimal digits and strip separators:** rejected; too permissive and can hide confusables/incorrect grouping.

Recommendation: C, with strict per-token script consistency and no ambiguous interpretation. Owner approval required. D19 is OPEN.

## 12. Batch exit gate

This research pass:
- pins CLDR 49 Bangla and English number conventions;
- confirms Bengali digits and Bangla 3-2 grouping;
- defines a source-preserving numeric grammar;
- separates scientific notation from unit exponents;
- defines Unicode minus handling;
- defines codepoint/UTF-8/UTF-16 source offsets;
- proposes D19.

It does not implement the parser, approve all locale variants or establish numeric resource limits.

## 13. References

1. Unicode CLDR 49 release note (2026-10-22): https://cldr.unicode.org/downloads/cldr-49
2. CLDR 49 Bangla locale summary: https://unicode.org/cldr/charts/49/summary/bn.html
3. CLDR 49 number specification: https://www.unicode.org/reports/tr35/tr35-79/tr35-numbers.html
4. CLDR 49 Bangla data: https://github.com/unicode-org/cldr/blob/release-49/common/main/bn.xml
5. CLDR 49 numbering systems: https://github.com/unicode-org/cldr/blob/release-49/common/supplemental/numberingSystems.xml
6. MindLoom docs 70 and 81.

---

**Final status:** IN_RESEARCH / DRAFT. D19 proposed and OPEN. No parser code, tests, dependencies, database, merge or deployment changed.


---

## Canonical offset clarification — Batch 137 / document 140

The offset list in Section 7.2 was a proposed research extension and must not be interpreted as an approved change to the canonical QuantityEvidence schema.

Document 40 is the canonical field owner and defines:
- persisted `start_codepoint`;
- persisted `end_codepoint` (exclusive);
- UTF-16 offsets as derived presentation values.

Until a separately approved schema version says otherwise:
- persist only codepoint offsets in QuantityMention;
- derive UTF-8 byte and UTF-16 code-unit offsets from the original, unnormalized source string at the boundary that needs them;
- never persist multiple independently mutable offset representations;
- never compute offsets after whole-question normalization.

This resolves the document 40/document 82 wording conflict for the current proposed contract. It does not approve the numeric lexer implementation or D19.


---

## CLDR 49 default/native numbering-system correction (Batch 138)

The locale grammar in this document is a candidate acceptance grammar, not a statement that Bengali digits and 3-2 grouping are the default for every Bangla question.

CLDR 49's Bangla (`bn`) locale summary reports:
- default numbering system `latn`;
- native numbering system `beng`;
- default/Latin decimal pattern `#,##0.###` (3-3 grouping);
- native Bangla-digit decimal pattern `#,##,##0.###` (primary group 3, secondary group 2);
- decimal point `.` and grouping comma `,`.

Accordingly:
- D19 must define separate `bn-latn` and `bn-beng` profiles;
- do not select a grouping profile from the language label alone;
- accept both only under an explicit controlled dual-profile policy;
- preserve the exact script/grouping profile used for each token;
- ask for clarification if accepted profiles yield different numeric values.

The standards-reconciled profile and detailed examples are in document 141. D19 remains OPEN; no parser implementation is authorized.

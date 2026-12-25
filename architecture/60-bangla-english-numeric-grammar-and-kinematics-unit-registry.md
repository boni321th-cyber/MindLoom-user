# 60 — Bangla/English Numeric Grammar & Kinematics Unit Registry Research

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 57 — locale-aware numeric grammar and unit registry  
**Document ID:** MINDLOOM-NUMERIC-UNIT-GRAMMAR-060  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — grammar and candidate unit table; D04 approval pending  
**Parent documents:** 00, 34, 46, 50, 55, 56, 59  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

This batch turns the source audit into a candidate locale-aware grammar and a small Physics unit registry.

Primary evidence:
- Unicode CLDR's Bangla locale uses Bengali digits as its default numbering system and also supports Latin digits.
- The Bangla decimal pattern is #,##,##0.###, which means Indian/Bangladesh-style grouping with a three-digit primary group and two-digit secondary groups.
- Bangla CLDR symbols use decimal point, comma grouping, plus, minus and E for scientific notation; the superscripting exponent symbol is ×.
- Python 3.12's unicodedata.decimal() distinguishes decimal digits from other numeric-looking characters such as superscript ².
- BIPM says a quantity's number precedes its unit with a space, and its decimal marker may be point or comma depending on language/context.
- BIPM/NIST identify m/s and m/s² as the coherent SI units for velocity and acceleration.

**Key design:** numeric lexing, unit parsing and semantic field mapping must be separate but linked by source spans. The parser must preserve original lexemes and unit strings, then produce exact values and dimensions. The LLM may map semantic roles to token IDs but must not supply trusted numeric values or perform unrecorded unit conversion.

No final unit allowlist is approved. D04 remains OPEN.

## 1. Authoritative locale and Unicode evidence

### R1 — Unicode CLDR Locale Data Summary for Bangla (bn), CLDR 49

- URL: https://unicode.org/cldr/charts/49/summary/bn.html
- Retrieved source lines: 17–24 show Bengali and Latin characters and numeric signs; lines 36–40 show lenient sign/separator parsing; lines 59–60 show numbering systems; lines 3231–3239 show decimal/group/minus/exponent symbols; lines 3267–3273 show numeric formatting patterns.
- Findings:
  - The default numbering system is beng; latn is also supported.
  - Bengali digits ০–৯ and Latin digits are in the supported character repertoire.
  - Decimal separator is dot (.).
  - Group separator is comma (,).
  - Plus is +; minus is -.
  - Exponential symbol is E; superscripting exponent symbol is ×.
  - Bangla decimal pattern is #,##,##0.###.
  - The pattern represents primary grouping size 3 and secondary grouping size 2.
  - CLDR lenient parsing recognizes multiple minus and comma variants, but a parser must still use token context and strict grammar.
- Limitation: this is the language locale bn, not a complete proof of every bn-BD-specific application convention. The bn-BD ICU summary also reports decimal point, comma grouping and Bengali zero digit, but is a secondary mirror.
- Use: default locale profile candidate for Bangla educational text; preserve a separate locale identifier and parser version.

### R2 — Unicode CLDR Technical Standard #35, Numbers

- URL: https://unicode.org/reports/tr35/tr35-numbers.html
- Findings:
  - Grouping uses primary and secondary grouping sizes.
  - A pattern with primary group 3 and secondary group 2 produces forms such as 12,34,56,789.
  - Number symbols and parsing leniency are locale data, not universal punctuation rules.
- Use: implement locale-configured grouping rather than a single ASCII regex.

### R3 — Python 3.12 official unicodedata documentation

- URL: https://docs.python.org/3.12/library/unicodedata.html
- Findings:
  - decimal() returns the decimal value assigned to decimal digits.
  - digit() also recognizes digit characters outside the decimal-digit category, such as superscript numerals.
  - category() exposes the Unicode general category.
  - normalize() supports NFC/NFD/NFKC/NFKD; NFKC applies compatibility decomposition.
- Use:
  - use decimal() for ordinary Bengali/Latin digit normalization;
  - do not use isdigit()/digit() as the only number-token test;
  - handle superscript exponents in a separate scientific-notation/unit grammar;
  - preserve the original text and offsets; never replace the entire learner question with an NFKC-normalized copy.

### R4 — BIPM SI Brochure 9th edition, §5.4.3–5.4.4

- URL: https://www.bipm.org/documents/d/guest/si-brochure-9-en-pdf
- Retrieved source lines: 916–943.
- Findings:
  - Number precedes the unit; a space separates number and unit.
  - Unit products and quotients follow algebraic rules.
  - Decimal marker may be a point or comma depending on customary language/context.
  - For values between −1 and +1, the decimal marker is preceded by zero (e.g. −0.234, not −.234).
  - Large numbers may be grouped by spaces in groups of three; dots/commas should not be inserted as separators in that international style.
- Use: canonical output formatting and a strict unit grammar; accept common learner input variants without losing original form.

### R5 — NIST Writing with SI Units

- URL: https://www.nist.gov/pml/owm/writing-si-metric-system-units
- Findings: SI quantity values use a number followed by a space and unit symbol; prefix symbols are joined to unit symbols.
- Use: canonical display and prefix parsing.

## 2. Locale-aware numeric grammar

### 2.1 Supported numbering systems for the first profile

Candidate:
- Bengali decimal digits: ০১২৩৪৫৬৭৮৯.
- Latin decimal digits: 0123456789.
- Do not silently mix Bengali and Latin digits inside a single token in v1; either reject/clarify or accept only under an explicit mixed-script rule.
- Preserve raw_lexeme and normalized_lexeme separately.

Use Unicode decimal() for digit value. Superscript ² is not a decimal digit; it belongs to unit/scientific exponent parsing.

### 2.2 Bangla grouping

CLDR Bangla decimal pattern:

#,##,##0.###

Examples:
- ১,০০০ = 1000
- ১,০০,০০০ = 100000
- ১,২৩,৪৫৬ = 123456
- ১,২৩,৪৫৬.৭ = 123456.7

This is a three-digit primary group and two-digit secondary grouping. Do not split these strings into independent numeric tokens.

### 2.3 English grouping

A common English/Latin pattern is:
- 1,000
- 1,234,567

The scanner should use the declared locale/context profile. If a number is valid under multiple interpretations but yields different values, request clarification.

### 2.4 Decimal marker

For the initial Bangla profile, CLDR uses dot as decimal marker:
- ১.২০ = 1.20
- ০.৫ = 0.5

Do not interpret comma as a decimal marker in the Bangla profile unless a separate locale/profile explicitly authorizes it. If comma grouping is malformed or ambiguous, ask rather than guess.

### 2.5 Signs

Candidate sign characters:
- ASCII hyphen-minus: -
- Unicode minus sign: −
- fullwidth hyphen-minus: －
- small hyphen-minus: ﹣

CLDR also lists dash-like variants for lenient parsing. Do not automatically normalize every en dash/em dash in prose to a negative sign. Sign normalization must occur only when the character is grammatically attached to a numeric token in a sign position.

Preserve the original sign code point and raw token.

### 2.6 Decimal forms

Candidate supported forms:
- integer: 12
- decimal: 12.5
- leading decimal input: .5, normalized to 0.5 while preserving raw lexeme
- signed: −12.5
- scientific E notation: 1.2e-3, 1.2E+6
- multiplication scientific notation: 1.2 × 10⁻³ or 1.2×10^-3

Canonical output should follow BIPM formatting, including a leading zero for magnitudes below one. User input can be more permissive, but the original token remains stored.

### 2.7 Grouping spaces

BIPM allows digit grouping with spaces of three. Candidate accepted separators:
- thin space U+2009;
- narrow no-break space U+202F;
- no-break space U+00A0 only under an explicit grouping rule.

Ordinary spaces are ambiguous because they also separate values and units. Do not absorb arbitrary spaces into a numeric token.

Do not mix comma grouping and space grouping in one token unless the grammar explicitly supports that exact combination.

### 2.8 Fractions and ratios

Forms such as 1/2, 3:4 and 1 1/2 can have multiple meanings:
- rational number;
- ratio;
- unit quotient;
- two separate values.

Do not parse these in v1 without an explicit grammar and context. Preserve the text and ask for clarification when the meaning affects a calculation.

## 3. Scientific-notation grammar

Candidate accepted forms:
- 1e-3
- 1E+6
- ১.২E−৩
- 1.2 × 10⁻³
- 1.2×10^-3

Rules:
1. Parse the entire scientific form as one numeric token.
2. Do not emit exponent digits as separate quantities.
3. Bound coefficient digits and exponent length before constructing Decimal/Fraction.
4. Preserve coefficient lexeme and exponent lexeme separately.
5. Preserve sign of both coefficient and exponent.
6. If exponent syntax is malformed or exceeds resource policy, return a clear parse/resource state rather than partial numeric tokens.

The CLDR Bangla locale uses E and × as exponent symbols. This supports both computer-style E notation and scientific multiplication notation, subject to the parser's explicit grammar.

## 4. Unit grammar and dimension model

### 4.1 Canonical dimensions for the current kinematics slice

Use dimension vectors in terms of length L and time T:

| Quantity | Dimension |
|---|---|
| displacement/distance | L¹T⁰ |
| elapsed time | L⁰T¹ |
| velocity/speed | L¹T⁻¹ |
| acceleration | L¹T⁻² |

Velocity and speed share the same physical dimension but differ semantically (signed vector component vs nonnegative scalar magnitude). The quantity role must not be inferred from dimension alone.

### 4.2 Canonical SI units

BIPM identifies:
- metre: m;
- second: s;
- speed/velocity: metre per second, m/s;
- acceleration: metre per second squared, m/s².

The unit parser must retain:
- original symbol/name;
- canonical unit;
- dimension vector;
- exact conversion factor;
- source/evidence ID;
- unit-registry version.

### 4.3 Case sensitivity and token boundaries

- SI symbols are case-sensitive.
- Unit aliases written as words may be case-insensitive under a language profile.
- Do not casefold all unit symbols.
- Distinguish m (metre) from M (mega prefix) and ms (millisecond) from m s (metre-second).
- Distinguish h (hour) from unrelated symbol meanings through unit grammar and field dimension.
- Superscript ² in m/s² belongs to the unit exponent, not a standalone numeric token.

### 4.4 Number-unit association

BIPM requires a space between a quantity number and unit symbol. For user input, a parser may accept a small set of common no-space variants such as 60km/h, but:
- preserve the raw input;
- record that noncanonical formatting was used;
- ensure the unit boundary is unambiguous;
- never concatenate a numeric token with a unit by guessing.

## 5. Candidate unit alias registry for linear kinematics

This is a candidate inventory for review, not an approved conversion allowlist.

| Quantity | Candidate aliases | Canonical unit |
|---|---|---|
| length | m, metre, meter, মিটার, km, kilometre, kilometer, কিমি, cm, centimetre, centimeter, সেমি | m |
| time | s, sec, second, সেকেন্ড, min, minute, মিনিট, h, hr, hour, ঘণ্টা/ঘন্টা | s |
| velocity | m/s, metre per second, meter per second, মিটার/সেকেন্ড, km/h, kmph, কিমি/ঘণ্টা, mi/h, mph, ft/s, cm/s | m/s |
| acceleration | m/s², m/s^2, m s^-2, metre per second squared, মিটার/সেকেন্ড², cm/s², ft/s², km/h/s, km/h² | m/s² |

Ambiguous abbreviations:
- g may mean gram, standard gravity or a variable name;
- sec may mean second but is a text alias, not the SI symbol;
- h may be hour or another symbol;
- m may appear as a variable or metre;
- kmph is common text but not the preferred SI unit symbol.

Only use an alias when its context and dimension are unambiguous. Otherwise ask for clarification.

## 6. Candidate exact conversion factors

The factors below are exact rational candidates derived from exact unit relationships where available. Store them as rational numerator/denominator, not rounded binary floats.

| From | To | Exact factor |
|---|---|---|
| km/h | m/s | 5/18 |
| mi/h (international mph) | m/s | 1397/3125 |
| ft/s | m/s | 381/1250 |
| cm/s | m/s | 1/100 |
| min | s | 60 |
| h | s | 3600 |
| km | m | 1000 |
| cm | m | 1/100 |
| mm | m | 1/1000 |
| cm/s² | m/s² | 1/100 |
| ft/s² | m/s² | 381/1250 |
| km/h/s | m/s² | 5/18 |
| km/h² | m/s² | 1/12960 |
| mph/s | m/s² | 1397/3125 |

Sources:
- NIST Appendix B.8 lists mile = 1609.344 m, mile/hour = 0.44704 m/s, minute = 60 s and other conversion factors.
- NIST Appendix B.9 lists velocity conversions including km/h, mi/h and ft/s.
- BIPM defines the SI units and unit algebra.

Important:
- NIST's displayed km/h factor 0.2777778 is rounded. Do not store it as the exact factor. Derive 1000/3600 = 5/18 from exact kilometre and hour relationships.
- The international mile factor 1397/3125 is valid for the international mile, not the U.S. survey mile or nautical mile.
- A standard gravity value such as g_n = 9.80665 m/s² is a named conventional acceleration constant, not a unit alias. It must be handled as a constant with its own evidence and not confused with gram.
- No conversion is approved merely because a factor is listed here. D04 owner approval and curriculum evidence remain required.

## 7. Parsing architecture

Proposed deterministic stages:

1. **Raw source capture:** preserve exact question string and original character offsets.
2. **Script/digit scan:** identify Bengali/Latin decimal digits and approved sign code points.
3. **Number grammar:** parse integer, decimal, grouping and scientific notation according to locale profile.
4. **Exact numeric construction:** create Decimal/Fraction from raw lexeme under coefficient/exponent budgets.
5. **Unit span association:** attach a unit expression only when token boundaries are unambiguous.
6. **Unit parser:** parse unit expression into canonical symbols, prefixes, exponents and dimensions.
7. **Quantity role mapping:** LLM maps token IDs to semantic fields; it does not supply values.
8. **Deterministic dimension check:** ensure the mapped unit dimension matches the field.
9. **Exact conversion:** apply approved rational conversion factor and preserve provenance.
10. **Canonical payload construction:** server creates QuantityEvidence and numeric engine payload.
11. **Independent validation:** engine/output validator verifies input echo, units and result evidence.
12. **Learner display:** show original input, normalized value/unit and any conversion explanation.

## 8. Dependency policy

The first kinematics parser can likely use Python 3.12 standard-library components:
- unicodedata;
- re;
- Decimal;
- Fraction;
- dataclasses/typed structures.

No Babel, Pint or heavy locale package should be installed for this first slice unless a measured grammar requirement proves the standard library insufficient.

A small versioned unit table is enough for the candidate kinematics units. A larger general unit system may later use Pint lazily for scientific capabilities, but that is a separate dependency/readiness decision.

## 9. Acceptance matrix

No tests were added or run. These are future requirements.

| ID | Input | Expected behavior |
|---|---|---|
| UG-01 | ১.২০ | Bengali digits parse; raw trailing zero preserved |
| UG-02 | 1.20 | Latin digits parse; raw trailing zero preserved |
| UG-03 | ১,০০,০০০ | Bangla grouping parses to 100000 |
| UG-04 | ১,২৩,৪৫৬.৭ | Bangla 3+2 grouping and decimal parse |
| UG-05 | 1,234,567 | English grouping parses only under the matching locale grammar |
| UG-06 | 1,00,000 under en-US | Do not silently accept wrong locale grouping |
| UG-07 | 1,234 under bn | Value is unambiguous; preserve grouping style |
| UG-08 | 1,20 | Do not guess comma decimal/grouping |
| UG-09 | −2 | Negative sign preserved |
| UG-10 | –2 in prose | Dash is not automatically treated as negative without numeric-token context |
| UG-11 | 1e-3 | One scientific-notation token |
| UG-12 | ১.২ × ১০⁻³ | One token if the configured grammar supports Bengali scientific notation |
| UG-13 | m/s² | Superscript ² remains a unit exponent, not a numeric token |
| UG-14 | ² as a standalone character | Not accepted as a decimal digit |
| UG-15 | 60 km/h | Unit associated with 60; no SI interpretation without conversion |
| UG-16 | 60km/h | Accepted only under explicit tolerant input rule; raw form preserved |
| UG-17 | 60 km/h to m/s | Exact factor 5/18 and conversion provenance |
| UG-18 | 60 mph | Resolve international mile/hour only when alias is explicit |
| UG-19 | 10 km/h² | Acceleration dimension; factor 1/12960 |
| UG-20 | 10 km/h/s | Acceleration dimension; factor 5/18 |
| UG-21 | 5 g in a motion question | Ambiguous; do not assume standard gravity |
| UG-22 | 5 g_n | Resolve only if standard-gravity constant is explicitly supported |
| UG-23 | 5 ms | Millisecond, not metre-second |
| UG-24 | 5 m s | Product of metre and second, not millisecond |
| UG-25 | 5 M/s vs 5 m/s | Preserve case and reject unsupported prefix/quantity semantics |
| UG-26 | unknown unit alias | Clarification/unsupported-unit state |
| UG-27 | unit dimension mismatch | Reject before engine execution |
| UG-28 | exponent exceeds resource budget | Reject before Decimal/Fraction construction |
| UG-29 | mixed Bengali and Latin digits | Apply explicit mixed-script policy; do not silently normalize |
| UG-30 | no unit in a context requiring units | Ask clarification or apply a documented curriculum convention, never guess silently |

## 10. Owner decisions still required

- D04: initial accepted unit allowlist and conversion policy.
- D03: whether raw decimal precision/trailing-zero preservation is mandatory in first release.
- D06: Bangla/English alias scope and whether other scripts/locales are included in v1.
- Whether comma grouping accepts both bn and en styles when a learner mixes languages.
- Whether leading-decimal shorthand such as .5 is accepted or normalized only at display.
- Whether scientific multiplication notation with superscripts is included in first release.
- Whether no-space number-unit input is accepted.
- Which domain reviewer approves the alias list and exact conversion factors.

No owner decision is inferred from this research.

## 11. Recommendation

1. Use CLDR locale data as a versioned grammar source, not as a single regex.
2. For Bangla, implement the 3+2 grouping pattern and decimal point from CLDR; support Bengali and Latin digits with explicit script policy.
3. Use Unicode decimal() for numeric digits and a separate grammar for superscript exponents.
4. Preserve raw lexeme, source span, sign, exponent and unit text.
5. Keep unit symbols case-sensitive and dimensions explicit.
6. Store conversion factors as exact rationals and convert only after D04 approval.
7. Start with a small Physics unit table; do not install Pint/Babel for this narrow capability without evidence.
8. Let the LLM map token IDs to semantic roles only; the server resolves units and builds the canonical payload.
9. Ask for clarification whenever grouping, sign, unit or dimension is ambiguous.
10. Do not implement until the parser schema is reconciled with QuantityEvidence and the owner approves D04.

**D01 and D04 remain OPEN.** This batch establishes a sourced grammar and candidate unit registry; it does not approve conversions or numeric limits.

## 12. Next research sequence

1. Reconcile the exact Bangladesh textbook vocabulary for units and numeric notation against official Class 9–10 and HSC PDF pages.
2. Build a dimension/alias conflict table and unit conversion provenance schema.
3. Formalize exact rational conversion and significant-figure handling after conversion.
4. Define locale/script selection and mixed-language behavior.
5. Design adversarial parser corpus and parser versioning/rollback rules.
6. Request owner approval for D04 only after the evidence package is complete.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.


---

## Standards correction — CLDR 49 and repeated-slash unit aliases (Batch 138)

The earlier candidate profile must be read with the following corrections from the independent CLDR/BIPM audit in document 141:

1. CLDR 49 Bangla (`bn`) default numbering system is `latn`; native numbering system is `beng`. The default `latn` decimal pattern is `#,##0.###` (3-3 grouping), while the native `beng` pattern is `#,##,##0.###` (primary 3, secondary 2). Do not describe 3-2 grouping as the sole/default Bangla format.
2. BIPM states that a solidus must not be used more than once in a unit expression without brackets to remove ambiguity. Therefore `km/h/s` and `mph/s` are not approved canonical unit symbols.
3. Keep the distinct acceleration expressions:
   - `km/h²` → 1/12960 m/s²;
   - `km/(h·s)` → 5/18 m/s².
   These differ by a factor of 3,600.
4. Treat `km/h/s` as ambiguous and reject it in the standard-symbol grammar. A natural-language phrase may be mapped to `km/(h·s)` only through a separately approved semantic rule.
5. The exact conversion factors remain candidates, not owner-approved aliases.

Document 141 is the current standards-reconciled candidate profile. D04 and D19 remain OPEN. No code or tests changed.

# 141 — D04/D19/D20 Approval-Ready Locale & Kinematics Unit Profile (Batch 138)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 138 — CLDR/BIPM/NIST numeric grammar and unit-alias collision audit  
**Document ID:** MINDLOOM-LOCALE-UNIT-PROFILE-141  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — standards audit and candidate profile; no owner approval  
**Parents:** 60, 72, 82, 83, 138, 140  
**Scope:** independently reconcile Bangla/English numeric grammar, unit symbols/aliases, dimensions, exact conversion factors, locale collisions and first-slice approval choices for D04, D19 and D20.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive findings

This batch resolves several standards-level ambiguities and identifies two material corrections to earlier candidate documentation.

### 0.1 CLDR correction — Bangla default is not the native digit profile

CLDR 49's Bangla (`bn`) summary reports:
- default numbering system: `latn`;
- native numbering system: `beng`;
- decimal symbol: period;
- grouping symbol: comma;
- default/Latin standard decimal pattern: `#,##0.###` (3-3 grouping);
- native Bangla-digit standard decimal pattern: `#,##,##0.###` (primary group 3, secondary group 2).

Therefore the earlier wording “Bangla locale uses 3-2 grouping” is incomplete. The 3-2 pattern belongs to the native `beng` numbering-system profile, while the default `latn` profile uses 3-3. Language alone must not choose the digit/grouping profile.

### 0.2 BIPM correction — repeated slash notation is ambiguous

The current candidate unit table includes `km/h/s` and `mph/s`. The BIPM SI Brochure says a solidus must not be used more than once in a unit expression unless brackets remove ambiguity.

Therefore:
- do not register `km/h/s` or `mph/s` as canonical unit symbols;
- for a dimension of length/time², use explicit forms such as `km/(h·s)` or `km·h⁻¹·s⁻¹`;
- keep `km/h²` distinct from `km/(h·s)`; they differ by a factor of 3,600.

### 0.3 Unit alias categories must be separated

Do not put standard symbols, natural-language names, localized words and colloquial abbreviations into one case-insensitive alias list. Each alias must have:
- alias type;
- case sensitivity;
- locale;
- exact expansion;
- quantity dimension;
- source and approval status.

BIPM does not permit forms such as `sec`, `mps`, or pluralized unit symbols as standard SI symbols. A natural-language shorthand may be accepted only as an explicitly reviewed learner-input alias, never as a canonical symbol.

### 0.4 Exact conversion and displayed precision are separate

Exact rational factors must be stored exactly. Converted learner-facing values must be rounded only at the presentation boundary, using the uncertainty/rounding policy. NIST's conversion guidance explicitly considers the maximum possible rounding error of the original quantity; simply copying the count of input significant figures is not a sufficient universal rule.

### 0.5 Approval state

D04, D19 and D20 remain OPEN. This document proposes a conservative first-slice profile for review; it does not approve the unit list, locale grammar or Bangla semantic lexicon.

---

## 1. Standards evidence and what each source controls

| Authority | What it establishes | What it does not decide for MindLoom |
|---|---|---|
| Unicode CLDR 49 | Locale numbering systems, decimal/group symbols, grouping patterns, exponent symbols and parsing guidance | Whether MindLoom should accept a broader or narrower security grammar |
| BIPM SI Brochure 9th ed., V3.02 | SI symbol case, prefixes, number/unit spacing, product/quotient syntax, decimal marker and measurement uncertainty expression | Bangla colloquial aliases or school-specific abbreviations |
| NIST SP 811 Appendix B | Conversion factors, exact international-foot/mile distinctions and conversion-rounding principles | Whether a learner's ambiguous alias refers to international or U.S. survey units |
| Unicode UAX #15 | Canonical and compatibility normalization behavior, including superscript/subscript/fraction compatibility mappings | Which mathematical/measurement symbols MindLoom should accept |
| MindLoom docs 40/46/59/60/70/72/82/83/87 | Product-specific QuantityEvidence, locale and domain proposals | Owner approval or live implementation |

---

## 2. D19 — Bangla/English locale profile

### 2.1 CLDR 49 source facts

CLDR 49 was published in October 2026. The Bangla locale summary shows:
- `defaultNumberingSystem = latn`;
- `native = beng`;
- `decimal = .`;
- `group = ,`;
- `minimumGroupingDigits = 1`;
- Latin/default decimal pattern `#,##0.###`;
- Bengali-native decimal pattern `#,##,##0.###`;
- exponent symbol `E`;
- superscripting exponent symbol `×`.

The CLDR number specification defines grouping with primary and secondary sizes. For a pattern `#,##,##0`, the primary group is 3 digits and the secondary group is 2 digits; for `#,##0`, both are 3.

**Consequence:** do not label the 3-2 pattern as the sole “Bangla format”. The default `bn` profile is Latin digits with 3-3 grouping; Bengali digits use the native `beng` profile with 3-2 grouping.

### 2.2 Candidate parser profiles

| Profile ID | Digit system | Decimal | Group separator | Grouping |
|---|---|---|---|---|
| `bn-latn-v1` | Latin 0–9 | `.` | `,` | primary 3, secondary 3 |
| `bn-beng-v1` | Bengali ০–৯ | `.` | `,` | primary 3, secondary 2 |
| `en-latn-v1` | Latin 0–9 | `.` | `,` | primary 3, secondary 3 |
| `si-space-v1` | Latin or Bengali digits | `.` | approved grouping space only | groups of 3; optional separate profile |

The base `bn` CLDR chart is the authoritative profile inspected here. It lists `bn_IN` as a sublocale; this audit did not establish a separate `bn_BD` numbering override. Do not invent a Bangladesh-specific CLDR override without inspecting the exact locale inheritance data.

### 2.3 Controlled multi-profile parsing

Recommended first-slice behavior:
1. Preserve the original token.
2. Determine the digit script used in that token.
3. Reject mixed Bengali/Latin digits within one token.
4. Try only the explicitly supported grouping profiles.
5. Accept if exactly one profile yields a valid parse.
6. If more than one profile yields the same exact value (e.g. `1,234`), accept but record grouping-profile ambiguity.
7. If multiple profiles yield different exact values, request clarification.
8. If no profile yields a valid parse, return a stable grammar error.
9. Different numeric tokens in the same Bangla/English mixed-language question may use different digit scripts; each token retains its own profile.
10. Never select a profile only from the LLM's `language` field.

### 2.4 Grouping examples

| Token | 3-3 profile | 3-2 profile | Recommended result |
|---|---|---|---|
| `1,234` | valid → 1234 | valid → 1234 | accept; record profile ambiguity |
| `1,234,567` | valid → 1234567 | invalid | accept as 3-3 |
| `1,23,456` | invalid | valid → 123456 | accept as 3-2 |
| `12,34,567` | invalid | valid → 1234567 | accept as 3-2 |
| `1,23,45,678` | invalid | valid → 12345678 | accept as 3-2 |
| `1,2345` | invalid | invalid | reject |
| `1,20` | invalid | invalid | reject/clarify; do not assume comma decimal |
| `১,২৩,৪৫৬` | script mismatch for Latin profile | valid Bengali-native | accept as 3-2 |
| `১,234` | mixed script | mixed script | reject |

The grouping parser must not “remove all commas” and then parse. It must validate the full grouping pattern before removing separators.

### 2.5 Decimal and sign grammar

Recommended v1:
- decimal marker: period only, matching CLDR Bangla/English data;
- comma: grouping only when a complete grouping profile validates;
- no comma decimal interpretation in v1;
- plus: U+002B;
- minus: U+002D;
- U+2212 mathematical minus: allow only in mathematical context, attached to a numeric token and preserve raw code point;
- en dash U+2013 and em dash U+2014: not numeric signs;
- no NaN, Infinity, Inf or sNaN;
- E/e exponent: support as a single bounded token;
- `×10^n` and superscript exponent notation: later grammar extension, not silently merged into E notation;
- leading decimal `.5`: if accepted as a tolerant input, normalize to `0.5` while retaining raw text; canonical display must include the leading zero;
- trailing decimal `5.`: reject/clarify as incomplete or ambiguous;
- slash fractions: unsupported in v1;
- no broad NFKC over the full question;
- zero-width/bidi formatting controls inside a token: reject.

CLDR lists broader lenient characters for signs and separators. MindLoom should intentionally use a narrower security grammar rather than accepting every lenient character.

### 2.6 Space-grouping profile

BIPM permits digit grouping with spaces (and NIST/CLDR technical examples use narrow no-break space in some contexts). This is not the normal CLDR `bn` comma-grouping profile.

Recommended:
- keep U+202F NARROW NO-BREAK SPACE as a possible explicit `si-space-v1` profile;
- do not treat ordinary ASCII spaces between words as grouping;
- do not mix comma grouping and space grouping in one token;
- require groups of three in this profile;
- reject unapproved NBSP/THIN SPACE variants until a separate Unicode allowlist is reviewed.

This profile is optional and may be deferred from the first kinematics release.

### 2.7 Unicode normalization

Do not apply NFKC to the original question before tokenization. Unicode compatibility normalization can map superscript/subscript digits to ordinary digits and fraction characters to slash forms. That can turn a unit exponent such as `m/s²` into a sequence that looks like an ordinary numeric token.

Use narrow, token-aware mappings:
- Bengali decimal digits → canonical digit values;
- Latin digits → unchanged;
- approved minus sign → canonical sign metadata;
- approved decimal/group separators → parser profile symbols;
- superscripts/subscripts remain available to the unit/math grammar.

Persist canonical codepoint offsets only, as clarified in document 82's Batch 137 addendum; derive UTF-8/UTF-16 offsets at presentation boundaries.

---

## 3. D04 — Candidate unit profile for linear kinematics

This is a deliberately small candidate allowlist. It is not a general-purpose unit parser and is not approved.

### 3.1 Dimensions and semantic roles

| Quantity role | Dimension | Canonical unit |
|---|---|---|
| elapsed time | T | s |
| speed magnitude | L·T⁻¹ | m/s |
| signed velocity component | L·T⁻¹ | m/s |
| acceleration component | L·T⁻² | m/s² |
| displacement | L | m |
| distance | L | m |

Speed and velocity have the same dimension but different semantics. Distance and displacement have the same dimension but different semantics. Unit parsing cannot determine these roles on its own.

### 3.2 Candidate canonical symbols

| Unit ID | Canonical symbol | Dimension | Exact SI factor | Candidate scope |
|---|---|---|---|---|
| `TIME_S` | s | T | 1 | include |
| `TIME_MIN` | min | T | 60 | include |
| `TIME_H` | h | T | 3600 | include |
| `TIME_MS` | ms | T | 1/1000 | optional; distinguish from `m s` |
| `VELOCITY_M_S` | m/s | L·T⁻¹ | 1 | include |
| `VELOCITY_KM_H` | km/h | L·T⁻¹ | 5/18 | include |
| `VELOCITY_CM_S` | cm/s | L·T⁻¹ | 1/100 | optional |
| `VELOCITY_FT_S` | ft/s | L·T⁻¹ | 381/1250 | optional; international foot only |
| `VELOCITY_MI_H` | mi/h | L·T⁻¹ | 1397/3125 | optional; international mile only |
| `ACCELERATION_M_S2` | m/s² | L·T⁻² | 1 | include |
| `ACCELERATION_CM_S2` | cm/s² | L·T⁻² | 1/100 | optional |
| `ACCELERATION_FT_S2` | ft/s² | L·T⁻² | 381/1250 | optional; international foot only |
| `ACCELERATION_KM_H2` | km/h² | L·T⁻² | 1/12960 | optional |
| `ACCELERATION_KM_H_S` | km/(h·s) | L·T⁻² | 5/18 | optional; explicit parentheses required |

### 3.3 Exact factor derivations

- `km/h → m/s`: (1000/3600 = 5/18).
- `mi/h → m/s`: (1609.344/3600 = 0.44704 = 1397/3125), international mile only.
- `ft/s → m/s`: (0.3048 = 381/1250), international foot only.
- `cm/s → m/s`: (1/100).
- `min → s`: 60.
- `h → s`: 3600.
- `ms → s`: (1/1000).
- `km/h² → m/s²`: (1000/3600^2 = 1/12960).
- `km/(h·s) → m/s²`: (1000/(3600·1) = 5/18).

NIST's Appendix B lists the km/h factor as 0.2777778, which is rounded. Do not store that rounded value as the exact factor; derive 5/18 from exact kilometre and hour definitions. NIST lists international mile/hour as 0.44704 m/s and distinguishes U.S. survey units from international units.

### 3.4 Critical acceleration notation collision

These two expressions are not interchangeable:

| Input unit | Meaning | Exact factor to m/s² |
|---|---|---|
| `km/h²` | kilometre per hour squared | 1/12960 |
| `km/(h·s)` | kilometre divided by hour and second | 5/18 |

The second factor is exactly 3,600 times the first.

The candidate `km/h/s` uses repeated solidus notation and is not an approved canonical expression under BIPM's rule. It must not be silently normalized to either row. A natural-language phrase such as “kilometre per hour per second” may be mapped only by a separately reviewed grammar and semantic rule.

Similarly:
- reject `mph/s` as a canonical unit symbol;
- if the learner explicitly says “international miles per hour per second”, a future semantic parser may map it to `mi/(h·s)` only after D04 approval;
- canonical output should use an unambiguous algebraic unit expression.

### 3.5 Candidate alias policy

Keep aliases in separate namespaces:

| Alias class | Example | Policy |
|---|---|---|
| Canonical SI/accepted symbol | `m`, `s`, `m/s`, `m/s²` | exact case-sensitive symbol grammar |
| Non-SI unit symbol | `min`, `h`, `km/h`, `mi/h` | explicit allowlist and provenance |
| English natural-language name | metre, meter, second, hour | locale-aware phrase alias |
| Bangla natural-language name | মিটার, সেকেন্ড, মিনিট, ঘণ্টা/ঘন্টা | reviewer-approved word alias |
| Localized abbreviation | মি, সে | do not enable without textbook/corpus review |
| Colloquial abbreviation | mph, kmph, sec | disabled by default; require explicit owner approval |
| Ambiguous symbol/constant | g, gₙ, m, h | require field/context or reject |

Do not casefold canonical unit symbols. BIPM distinguishes lower/upper case and prefix attachment; `m` is not `M`, `ms` is not `m s`, and prefixes are attached without a separator.

### 3.6 Excluded from first-slice candidate

- `km/h/s` and `mph/s` as canonical symbol expressions;
- `mps`, `sec`, `kmph` as standard unit symbols;
- `g` as a gravity constant or acceleration unit;
- `g_n` standard gravity constant;
- U.S. survey foot/mile unless explicitly identified;
- nautical mile unless explicitly identified and separately sourced;
- arbitrary compound-unit expressions;
- unknown/fuzzy abbreviations;
- arbitrary prefix combinations;
- any unit conversion through rounded float constants.

---

## 4. D20 — Bangla/English Physics semantic lexicon boundary

This section defines the semantic distinction the lexicon must preserve. It is not a validated textbook glossary.

| Semantic concept | English candidates | Bangla candidates | Required semantic guard |
|---|---|---|---|
| speed magnitude | speed, rate | দ্রুতি; context-dependent বেগ | nonnegative scalar magnitude |
| signed velocity | velocity, initial velocity, final velocity | বেগ, প্রাথমিক বেগ, শেষ বেগ | direction/axis required for sign |
| acceleration | acceleration | ত্বরণ | signed rate of velocity change |
| deceleration | deceleration, slowing down | মন্দন, ধীর হওয়া | not automatically negative acceleration |
| distance | distance travelled | অতিক্রান্ত দূরত্ব | scalar path length |
| displacement | displacement, change in position | সরণ | signed/vector change in position |
| elapsed time | elapsed time, duration | অতিবাহিত সময়, সময়ের ব্যবধান | nonnegative interval for this capability |
| direction | positive/negative direction, east/west | ধনাত্মক/ঋণাত্মক দিক, পূর্ব/পশ্চিম | axis convention required |

### 4.1 Critical semantic rules

1. **Speed is not velocity.** They share L·T⁻¹ dimensions, but speed is scalar/nonnegative while a velocity component is signed.
2. **Distance is not displacement.** Both have length dimension, but distance is path length and displacement is change in position.
3. **Deceleration is not simply negative acceleration.** Acceleration opposite the velocity direction reduces speed; when velocity is negative, that acceleration can be positive.
4. **Negative acceleration is not necessarily slowing down.** It can increase speed in the negative direction.
5. **A unit does not identify semantic role.** `m/s` alone cannot decide speed versus signed velocity.
6. **“বেগ” must not be hard-mapped to speed or velocity without context.** The source phrase, axis/direction and task semantics must determine the role.
7. **“মন্দন” must not be translated into `a<0` automatically.** It is relational to velocity direction.
8. **“দূরত্ব” must not be mapped to displacement.** If the capability requires displacement and only distance is supplied, ask or route to a different supported capability.

### 4.2 Required D20 review corpus

Before approving a Bangla semantic lexicon, obtain a reviewed corpus from official NCTB physics textbooks and/or an approved bilingual Physics glossary:
- exact page/edition/source hash;
- Bangla term and surrounding sentence;
- intended physical concept;
- English gloss;
- scalar/vector type;
- dimension;
- sign/direction requirements;
- reviewer and adjudication status.

No word mapping in this draft is represented as an official NCTB definition.

---

## 5. Candidate unit registry record schema

Each registry row should contain:

- `unit_id`;
- `canonical_symbol`;
- `quantity_dimension_vector`;
- `quantity_kind_constraints`;
- `exact_factor_numerator`;
- `exact_factor_denominator`;
- `canonical_si_unit_id`;
- `aliases[]` with alias type, locale, script and case policy;
- `source_reference_ids[]`;
- `source_revision`;
- `reviewer`;
- `approval_state`;
- `registry_version`;
- `valid_from`;
- `deprecated_at`;
- `ambiguity/error policy`.

The registry is static and versioned. User input cannot add new units, prefixes or aliases at runtime. A registry update changes its digest and invalidates stale capability plans/receipts.

---

## 6. Candidate error taxonomy

| Code | Condition | Required action |
|---|---|---|
| `NUMERIC_MIXED_DIGIT_SCRIPTS` | Bengali/Latin digits mixed in one token | reject and ask to restate |
| `NUMERIC_GROUPING_INVALID` | grouping does not match approved profile | reject |
| `NUMERIC_PROFILE_AMBIGUOUS` | multiple profiles produce different values | ask clarification |
| `NUMERIC_DECIMAL_SEPARATOR_UNSUPPORTED` | comma-decimal or unapproved separator | ask clarification |
| `NUMERIC_SIGN_AMBIGUOUS` | dash/word sign not bound safely | ask clarification |
| `NUMERIC_EXPONENT_MALFORMED` | incomplete or malformed E notation | reject |
| `NUMERIC_EXPONENT_OUT_OF_BUDGET` | exponent magnitude exceeds D01 | reject before exact allocation |
| `UNIT_ALIAS_UNKNOWN` | no approved unit alias | ask for unit clarification |
| `UNIT_ALIAS_AMBIGUOUS` | alias resolves to multiple units | ask clarification |
| `UNIT_SYMBOL_CASE_INVALID` | case-sensitive symbol invalid | reject |
| `UNIT_EXPRESSION_AMBIGUOUS` | repeated slash/no parentheses | ask clarification |
| `UNIT_DIMENSION_MISMATCH` | unit dimension does not match target field | reject before handler |
| `QUANTITY_ROLE_AMBIGUOUS` | speed/velocity/distance/displacement ambiguity | ask clarification |
| `QUANTITY_SIGN_UNGROUNDED` | sign lacks axis/source evidence | ask clarification |
| `UNIT_CONVERSION_NOT_APPROVED` | candidate factor not approved | reject or request SI input |

Do not echo unbounded raw token/unit text in errors.

---

## 7. D04/D19/D20 approval choices

### D19 — Locale and numeric grammar

Recommended choice: **controlled dual-profile acceptance**:
- recognize Latin and Bengali digit tokens;
- keep script consistent within each token;
- accept CLDR `bn-latn` 3-3 and `bn-beng` 3-2 grouping;
- accept `en-latn` 3-3;
- accept identical-value parses while preserving profile ambiguity;
- reject conflicting/ambiguous parses;
- decimal marker period only in v1;
- U+2212 only in mathematical token context;
- E notation supported with preflight;
- no broad NFKC;
- space-grouping and ×10 superscript notation are optional later profiles.

Owner decision remains OPEN.

### D04 — Unit allowlist and exact conversion

Recommended choice: **small, reviewed linear-kinematics registry**:
- time: s, min, h; optional ms;
- velocity: m/s, km/h; optional cm/s, ft/s, international mi/h;
- acceleration: m/s²; optional cm/s², ft/s², km/h² and explicit `km/(h·s)`;
- canonical SI values;
- exact rational factors only;
- no fuzzy matching, no arbitrary compound units, no ambiguous repeated slash, no standard-gravity constant in first slice;
- all word aliases reviewed separately from symbols.

Owner decision remains OPEN.

### D20 — Bilingual Physics semantic lexicon

Recommended choice:
- separate speed/velocity and distance/displacement;
- acceleration sign is determined by axis and velocity, not the word “deceleration” alone;
- LLM proposes semantic role by token ID;
- server applies only reviewed semantic rules;
- unresolved Bangla term ambiguity asks for clarification;
- official textbook terminology is admitted only after edition/page evidence and human review.

Owner decision remains OPEN.

---

## 8. Acceptance corpus — standards and collision vectors

No tests were added or run. These are required future cases.

### 8.1 Locale and grouping

- `1234`, `1,234`, `1,234,567` under bn-latn/en-latn.
- `১২৩৪`, `১,২৩৪`, `১,২৩,৪৫৬`, `১২,৩৪,৫৬৭` under bn-beng.
- mixed tokens in one question: `গতিতে 60 km/h এবং সময় ৫ s`.
- mixed digits in one token: `১23` → reject.
- `1,234` valid under both grouping profiles with identical value → accept with ambiguity metadata.
- `1,23,456` → bn-beng only.
- `1,234,567` → 3-3 only.
- `1,20` → reject; do not treat comma as decimal.
- `1.20` and `১.২০` preserve raw precision.
- `.5` → tolerant input only if approved; canonical output `0.5`.
- `5.` → reject/clarify.
- `1e-3` and `১.৫E+৩` as one token.
- `1×10³` → unsupported until later grammar.
- U+2212 attached to number → approved math-sign profile; en/em dash → reject.
- U+202F grouping → separate SI-space profile only.

### 8.2 Unit symbol collisions

- `m` metre vs variable `m`.
- `M` vs `m` case distinction.
- `ms` millisecond vs `m s` product.
- `s` second vs `S` siemens.
- `h` hour vs prefix when attached to another unit.
- `km/h` vs `km/h²`.
- `km/h²` vs `km/(h·s)` (3,600× difference).
- `km/h/s` → UNIT_EXPRESSION_AMBIGUOUS.
- `mph/s` → reject as canonical symbol.
- `mi/h` → international mile only.
- `mi_survey/h` → unsupported unless explicitly added.
- `g` and `g_n` → not an approved kinematics unit alias.
- `sec`, `mps`, `kmph` → colloquial/invalid standard symbol; no silent canonical mapping.
- `m/s²` vs `m/s^2` → same canonical unit only if both exact grammar productions are approved.
- `60km/h` → accept only under explicit tolerant boundary rule; canonical display `60 km/h`.

### 8.3 Exact conversion

- 60 km/h → exactly 50/3 m/s.
- 1 mi/h → exactly 1397/3125 m/s (international mile).
- 1 ft/s → exactly 381/1250 m/s (international foot).
- 1 cm/s² → exactly 1/100 m/s².
- 1 km/h² → exactly 1/12960 m/s².
- 1 km/(h·s) → exactly 5/18 m/s².
- reverse conversion returns exact original rational.
- conversion provenance records exact factor and registry version.
- rounded NIST table factors are not stored as exact rational factors.

### 8.4 Semantic collision

- speed magnitude supplied where signed velocity is required;
- signed velocity supplied without direction/axis;
- “deceleration” while velocity is negative;
- “distance” supplied where displacement is required;
- same dimension but different semantic kind;
- unknown Bangla alias;
- one token mapped to two incompatible fields;
- LLM proposes a numeric literal instead of token ID;
- source token ID from a different request.

---

## 9. Dependencies and implementation cost

The first kinematics profile does not require a large third-party library.

Candidate standard-library stack:
- `unicodedata` for codepoint properties and narrow digit classification;
- a deterministic finite-state scanner;
- `decimal.Decimal` and `fractions.Fraction` only after preflight;
- immutable typed records;
- a small exact rational unit table.

Do not add Babel, Pint, SymPy or a general expression parser for this narrow profile unless a documented requirement cannot be met with the standard library. If Pint is used later, load it only inside the relevant scientific capability; it does not replace the locale lexer or exact source evidence.

---

## 10. Exit state

| Area | Status |
|---|---|
| CLDR 49 bn default/native distinction | VERIFIED |
| CLDR bn-latn vs bn-beng grouping | VERIFIED |
| D19 candidate locale profiles | SPECIFIED; OPEN |
| BIPM unit case/prefix/solidus rules | VERIFIED |
| Repeated slash collision | CONFIRMED; candidate aliases require correction |
| Exact km/h and mi/h factors | VERIFIED by exact definitions; candidate registry only |
| NIST conversion rounding principle | VERIFIED |
| Unicode NFKC superscript/fraction compatibility risk | VERIFIED |
| D04 unit profile | SPECIFIED; OPEN |
| D20 bilingual semantic glossary | BOUNDARIES SPECIFIED; textbook corpus missing |
| Owner approval | NONE |
| Runtime implementation/tests | NONE |
| Production admission | NONE |

**Final status:** IN_RESEARCH / DRAFT. This batch produces standards-grounded candidate profiles and collision tests. It does not approve D04, D19 or D20, and it does not authorize parser/unit implementation.

---

## 11. References

1. CLDR 49 Bangla summary: https://unicode.org/cldr/charts/49/summary/bn.html
2. CLDR 49 Numbers specification: https://www.unicode.org/reports/tr35/tr35-79/tr35-numbers.html
3. CLDR 49 release note: https://cldr.unicode.org/downloads/cldr-49
4. BIPM SI Brochure 9th edition, Version 3.02 (August 2025): https://www.bipm.org/documents/20126/41483022/SI-Brochure-9-EN.pdf
5. NIST SP 811 Appendix B conversion factors and rounding: https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors
6. NIST SP 811 Appendix B.8/B.9: https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8 and https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9
7. Unicode UAX #15: https://unicode.org/standard/reports/tr15/


## CLDR narrow-display alias correction — Batch 142

CLDR 49 exposes localized/narrow display forms including `mph`, `kph`, `sec`, `মি/সেক`, `সেঃ` and `মিঃ`. These are display-name data, not an endorsement that each form is a canonical SI symbol or an unambiguous input alias.

For the D04 parser:
- store them, if needed, as `DISPLAY_ONLY_CANDIDATE`;
- keep them disabled for verified numeric execution until a reviewed alias record specifies exact expansion, locale, case, dimension and collision policy;
- do not silently normalize `kph`/ `mph`/ `sec` to canonical symbols;
- retain BIPM canonical symbols `km/h`, `mi/h`, `s` as separate entries.


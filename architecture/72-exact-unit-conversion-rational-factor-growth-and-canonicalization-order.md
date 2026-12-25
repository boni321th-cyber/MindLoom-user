# 72 — Exact Unit Conversion, Rational Factor Growth & Canonicalization Order

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 69 — unit normalization and arithmetic-budget integration  
**Document ID:** MINDLOOM-UNIT-RATIONAL-GROWTH-072  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — exact factor and growth analysis; D04 approval pending  
**Parent documents:** 00, 30, 46, 57, 58, 60, 61, 62, 63, 69, 70, 71  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Batches 66–68 established separate numeric-token budgets and a symbolic exact-arithmetic DAG. This batch connects unit parsing and exact conversion to those bit budgets.

**Core result:** the unit registry must be a finite, versioned set of canonical unit IDs and reduced rational conversion factors. The unit parser resolves a source unit to a known ID; it does not evaluate arbitrary user-supplied unit algebra in the first slice.

For every quantity:
1. parse and preserve the raw number and unit;
2. validate the semantic field and dimension;
3. resolve an approved unit ID;
4. multiply by its exact rational SI factor using checked cross-cancellation;
5. record the conversion receipt;
6. execute the canonical SI capability.

The exact factors in the current candidate registry are small. Their numerator/denominator bit lengths are negligible compared with unbounded learner-provided coefficient/exponent tokens. However, a factor still contributes to intermediate growth and must be included in the operation DAG.

**Important notation collision:** `km/h/s` and `km/h²` both have acceleration dimension but are not the same unit. Their exact SI factors differ by a factor of 3600:
- 1 km/h/s = 5/18 m/s²;
- 1 km/h² = 1/12960 m/s².

A parser that normalizes these by string similarity or removes slashes carelessly can be wrong by a factor of 3600.

**D04 remains OPEN.** No unit allowlist is approved by this document.

## 1. Evidence base and unit semantics

### 1.1 Quantity values include number and unit

BIPM defines a quantity value as the product of a number and a unit and explicitly illustrates the same speed expressed as 25 m/s or 90 km/h. Unit quotients may be expressed with a slash or negative exponent, e.g. m/s = m s⁻¹.

This supports:
- number and unit must be parsed as linked but distinct tokens;
- the same physical quantity may have different numeric values in different units;
- the parser must preserve both the original quantity and its normalized value;
- a numeric magnitude without a unit is not enough to determine a physical quantity.

Reference: BIPM SI Brochure (2026 update): https://www.bipm.org/en/web/guest/publications/si-brochure

### 1.2 Exact conversion factors versus rounded display factors

NIST SP 811 explains that conversion factors may be exact or rounded and that a displayed decimal factor must not automatically be treated as exact. It recommends carrying exact factors through calculations and rounding the final converted value according to the source quantity's precision.

For MindLoom:
- store rational numerator/denominator for exact conversions;
- never store rounded decimal approximations such as 0.2777778 as canonical exact factors;
- keep display rounding separate;
- retain source-specific approximate conversion methods only in a labelled textbook-reproduction path.

Reference: NIST Guide to the SI, Appendix B: https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors

## 2. Candidate exact conversion factor inventory

These are mathematical candidates, not an approved D04 allowlist.

| Source unit | Canonical unit | Exact factor | Numerator bits | Denominator bits |
|---|---|---:|---:|---:|
| km/h | m/s | 5/18 | 3 | 5 |
| international mi/h | m/s | 1397/3125 | 11 | 12 |
| international ft/s | m/s | 381/1250 | 9 | 11 |
| cm/s | m/s | 1/100 | 1 | 7 |
| min | s | 60 | 6 | 1 |
| h | s | 3600 | 12 | 1 |
| km | m | 1000 | 10 | 1 |
| cm | m | 1/100 | 1 | 7 |
| mm | m | 1/1000 | 1 | 10 |
| cm/s² | m/s² | 1/100 | 1 | 7 |
| international ft/s² | m/s² | 381/1250 | 9 | 11 |
| km/h/s | m/s² | 5/18 | 3 | 5 |
| km/h² | m/s² | 1/12960 | 1 | 14 |
| international mi/h/s | m/s² | 1397/3125 | 11 | 12 |

Bit counts are for the reduced positive integer numerator and denominator. They are mathematical metadata, not measured Python memory costs.

### 2.1 Derivation checks

- 1 km/h = 1000 m / 3600 s = 5/18 m/s.
- 1 international mile = 1609.344 m exactly; dividing by 3600 s gives 0.44704 m/s = 1397/3125 m/s.
- 1 international foot = 0.3048 m exactly = 381/1250 m; per second or per second squared retains that length factor.
- 1 cm = 1/100 m; 1 mm = 1/1000 m.
- 1 min = 60 s; 1 h = 3600 s.
- 1 km/h/s = (1000/3600) m/s² = 5/18 m/s².
- 1 km/h² = 1000/(3600²) m/s² = 1/12960 m/s².

NIST SP 811 Appendix B identifies exact mile/foot/time relationships and provides derived-unit conversion tables. It also explains how to derive compound-unit factors from the underlying factors.

### 2.2 The critical km/h/s versus km/h² distinction

`km/h/s` means:

[
rac{mathrm{km}}{mathrm{h}cdotmathrm{s}}
]

so:

[
1 mathrm{km/h/s} = rac{1000}{3600} mathrm{m/s^2}
= rac{5}{18} mathrm{m/s^2}
]

`km/h²` means:

[
rac{mathrm{km}}{mathrm{h^2}}
]

so:

[
1 mathrm{km/h^2} = rac{1000}{3600^2} mathrm{m/s^2}
= rac{1}{12960} mathrm{m/s^2}
]

Their ratio is 3600. They must have different unit IDs and different parser productions.

## 3. Unit identity and historical ambiguity

### 3.1 International mile versus U.S. survey mile

NIST SP 811 Appendix B.6 distinguishes the historical U.S. survey foot/mile from the international foot/mile. Both may be written with familiar symbols such as ft and mi in source material, but the underlying definitions differ.

The exact international values are:
- international foot = 0.3048 m;
- international mile = 5280 international feet = 1609.344 m.

The historic U.S. survey foot is 1200/3937 m, and a survey mile based on 5280 survey feet is not exactly the international mile.

Consequences:
- do not let `mi` or `ft` resolve without a unit-profile/source convention when historical U.S. survey data is plausible;
- `mph` should only resolve to international mile per hour when the source/profile explicitly establishes that convention;
- preserve the unit-definition ID, not merely the printed alias;
- NCTB's 60-mile/hour example must retain its exact source assumption and the known 1.6 km approximation discrepancy.

Reference: NIST SP 811 Appendix B.6: https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors

### 3.2 Ambiguous aliases

The current candidate registry already flags:
- `g`: gram, standard gravity, or variable;
- `h`: hour or another symbol;
- `m`: metre or variable;
- `sec`: word alias, not the SI symbol;
- `mph`: requires international-mile convention;
- `kmph`: common prose alias, not preferred SI notation.

A unit alias must be resolved using:
- exact token span;
- case;
- field dimension;
- locale/profile;
- neighboring syntax;
- source-specific convention.

If more than one valid interpretation remains, ask for clarification. Do not choose the interpretation with the most common frequency silently.

## 4. Exact conversion and bit-growth analysis

Let the learner's exact source value be:

[
x = n/d
]

and the approved unit factor be:

[
r = p/q
]

The canonical SI value is:

[
x_{SI} = rac{np}{dq}
]

A conservative unreduced bit bound is:

[
B(n_{SI}) le B(n)+B(p)
]

[
B(d_{SI}) le B(d)+B(q)
]

The conversion factor's bit lengths are small and fixed, but must be included in the input bit budget before the exact multiplication.

### 4.1 Cross-cancellation

For multiplication of normalized rationals, CPython Fraction uses GCD cross-cancellation between the first numerator and second denominator, and vice versa, before multiplying.

A budget-aware implementation should:
1. compute the relevant GCDs;
2. reduce numerator/denominator factors;
3. calculate the post-cancellation product bit bounds;
4. reject before the actual products if the result would exceed budget;
5. record the conversion factor and normalized value.

This can substantially reduce intermediate growth. However, worst-case admission must not assume a useful GCD exists.

### 4.2 Conversion order

The canonical semantic pipeline should normalize each input to SI exactly once before calling the engine. This gives the engine a single unit contract and keeps the handler topic-independent.

The checked arithmetic layer may optimize factor application:
- cross-cancel the source value against the conversion factor;
- combine compatible powers of ten;
- avoid repeated conversion chains;
- preserve the exact source-to-SI receipt.

Do not allow each engine to independently reinterpret or reconvert raw units.

### 4.3 Composite factors can simplify after cancellation

Example: velocity in km/h and elapsed time in minutes.

[
(5/18)	imes 60 = 50/3
]

If the exact factors are multiplied with cross-cancellation, the product reduces to 50/3. A naïve unreduced multiplication would temporarily form 300/18.

Example: acceleration in km/h² and time in hours.

[
(1/12960)	imes 3600^2 = 1000
]

The composite factor reduces to an integer. This is a reason to use checked rational cross-cancellation rather than convert each term through binary float.

The optimization must not bypass the canonical conversion receipt: the learner's original unit and the exact conversion path remain auditable even if arithmetic combines factors.

## 5. Unit factors inside the kinematics expression DAG

For source values:
- (u_s) in a source velocity unit;
- (a_s) in a source acceleration unit;
- (T_s) in a source time unit;

with exact factors (r_u), (r_a), (r_T):

[
u = r_u u_s,quad a = r_a a_s,quad T = r_T T_s
]

Then:

[
v = r_u u_s + r_a r_T a_s T_s
]

[
s = r_u r_T u_s T_s + rac12 r_a r_T^2 a_s T_s^2
]

These forms show that unit factors contribute to the same product/sum DAG as the values. They also show where composite factors may cancel.

However, the first-slice implementation contract should still expose canonical SI values to the engine. The source-unit expression is an audit/optimization derivation, not permission for the engine to accept mixed units.

### 5.1 Field-dimension validation before conversion

Expected dimensions:
- initial velocity: (L T^{-1});
- acceleration: (L T^{-2});
- elapsed time: (T).

A valid numeric value with the wrong dimension must be rejected before conversion. For example:
- 60 km/h is velocity;
- 60 km/h² is acceleration;
- 60 km/h/s is also acceleration but has a different exact factor;
- 60 km/h cannot be assigned to elapsed time.

### 5.2 Unit factors are not uncertainty or precision

Exact conversion does not create measurement accuracy:
- a measured 60 mi/h remains uncertain according to its source measurement;
- the exact conversion factor changes units, not the quality of the original measurement;
- rounding a converted value for display must not overwrite the exact normalized value;
- source textbook approximations are a separate reproduction mode.

NIST writing guidance says not to report more significant digits than justified by the original data. Exact internal conversion and limited display precision are compatible.

Reference: https://www.nist.gov/pml/owm/writing-si-metric-system-units

## 6. Candidate canonical UnitDefinition contract

A versioned registry record should include:

| Field | Purpose |
|---|---|
| unit_id | Stable canonical ID, e.g. velocity.km_per_h |
| canonical_unit_id | Target SI unit ID |
| aliases | Locale/source-scoped accepted strings |
| dimension_vector | Exact physical dimension |
| semantic_kind | Signed velocity, scalar speed, acceleration, elapsed time, etc. |
| factor_numerator | Positive reduced integer |
| factor_denominator | Positive reduced integer |
| numerator_bit_length | Static resource metadata |
| denominator_bit_length | Static resource metadata |
| definition_id | International mile, international foot, etc. |
| case_sensitive | Unit-symbol case policy |
| locale_scope | Locale/script rules |
| source_convention | Textbook/edition or historical standard where relevant |
| valid_from / retired_at | Registry lifecycle |
| review_status | Candidate, reviewed, approved, retired |
| evidence_refs | NIST/BIPM/curriculum evidence IDs |
| registry_version | Immutable version |

Do not make aliases themselves the canonical identity. Several aliases may map to one unit definition, while one short alias may be ambiguous across definitions.

## 7. Parser contract corrections

The current candidate unit registry needs these explicit rules:

1. Parse the full unit expression, not just a substring such as `km/h`.
2. Distinguish `km/h/s` from `km/h²`.
3. Distinguish slash notation from negative-exponent notation only where the grammar proves equivalence.
4. Keep SI symbol case.
5. Treat `mi` and `ft` as definition-sensitive aliases where historical survey units may appear.
6. Treat `g` as ambiguous unless `gram`, `g_n` or a named gravity constant is explicit.
7. Do not accept arbitrary prefixes or arbitrary compound unit expressions in v1.
8. Do not let the model generate a canonical unit or conversion factor.
9. Preserve raw unit span and parser version.
10. Return UNSUPPORTED_UNIT or AMBIGUOUS_UNIT rather than guessing.

## 8. Required adversarial acceptance matrix

These are future tests, not executed tests.

### Factor exactness
- 60 km/h = 50/3 m/s exactly;
- 60 international mi/h = 26.8224 m/s exactly;
- 60 min = 3600 s exactly;
- 1 km/h/s = 5/18 m/s²;
- 1 km/h² = 1/12960 m/s²;
- exact factor values match independent rational calculations.

### Unit grammar
- `km/h/s` versus `km/h²`;
- `km h⁻¹ s⁻¹` versus `km h⁻²`;
- `m/s²` versus `m s⁻²`;
- `mph` under international-mile and ambiguous/historical profiles;
- `ft/s` under international-foot and survey-foot profiles;
- `g`, `g_n`, `gram`;
- `ms`, `m s`, `m/s`;
- unit alias with wrong dimension;
- case-changed symbols;
- malformed/multiple slash separators;
- unit with no quantity or quantity with no required unit.

### Bit-growth and conversion
- source value at max token bit budget multiplied by largest candidate unit factor;
- factor cross-cancellation succeeds where expected;
- coprime numerator/denominator avoids cancellation and remains under or exceeds budget as expected;
- unit conversion budget rejects before product allocation;
- composite km/h × min reduces to 50/3;
- composite km/h² × h² reduces to 1000;
- exact source value and SI value remain linked after display rounding;
- same physical quantity expressed in different units produces identical exact SI value.

## 9. Owner decision and review requirements

D04 must decide:
- SI-only versus exact-rational conversion allowlist;
- whether international mph is supported in first slice;
- whether ft/s and acceleration variants are supported;
- whether km/h/s and km/h² are both accepted;
- whether historical U.S. survey mile/foot inputs are in scope;
- whether unit aliases in Bangla and English are both included;
- how ambiguous aliases are clarified;
- whether the first release has a source-reproduction mode.

Reviewers required:
- Physics subject reviewer;
- Bangla language reviewer for Bengali unit aliases;
- metrology/unit-standard reviewer for non-SI and historical definitions;
- numerical-analysis reviewer for conversion/bit-budget integration.

No approval is inferred from the presence of a factor in this document.

## 10. Batch exit gate

This research pass:
- reconciles candidate unit aliases with exact rational factors;
- identifies a factor-of-3600 parser hazard;
- documents historical mile/foot ambiguity;
- derives factor bit-length contributions;
- integrates unit conversion into the exact kinematics DAG;
- specifies a versioned canonical unit-definition contract.

It does **not** approve D04, implement a parser, set numeric budgets, add dependencies or certify production readiness.

## 11. References

1. NIST Guide to the SI, Appendix B: https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors
2. NIST Writing with SI Units: https://www.nist.gov/pml/owm/writing-si-metric-system-units
3. BIPM SI Brochure, 9th edition updated 2026: https://www.bipm.org/en/web/guest/publications/si-brochure
4. CPython 3.12 `Lib/fractions.py`: https://github.com/python/cpython/blob/3.12/Lib/fractions.py
5. MindLoom docs 30, 60, 61, 62, 69, 70 and 71.

---

**Final status:** IN_RESEARCH / DRAFT. D04 remains OPEN. Exact conversion candidates are documented, but no alias or conversion is owner-approved. No application code, tests, dependencies, database, merge or deployment changed.

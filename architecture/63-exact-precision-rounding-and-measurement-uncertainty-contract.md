# 63 — Exact Precision, Rounding & Measurement-Uncertainty Contract

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 60 — exact result, rounding and measurement-uncertainty separation  
**Document ID:** MINDLOOM-PRECISION-UNCERTAINTY-063  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — contract proposal; curriculum rounding profile not approved  
**Parent documents:** 00, 34, 40, 46, 52, 55, 56, 59, 61, 62  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

This batch separates five different concepts that must not be collapsed into one “accuracy” or “precision” value:

1. **Exact mathematical result** — the rational/decimal value implied by the declared inputs and equations.
2. **Numerical computation error** — finite-precision error introduced by binary/decimal arithmetic.
3. **Measurement uncertainty** — uncertainty in the physical inputs, such as ruler resolution.
4. **Model uncertainty/approximation** — limitations such as constant acceleration, constant g, ignored drag or textbook approximations.
5. **Display rounding** — the representation shown to the learner under a curriculum or user-selected rule.

NCTB Class 9–10 Physics teaches absolute error, relative error and worst-case value intervals in its measurement chapter. It does not expose a clearly identified “significant figures” rule in the retrieved text. NIST SP 811, by contrast, gives metrology rules for significant digits and rounding converted values. These are different teaching contexts.

**Recommendation:** MindLoom should compute and verify with unrounded exact/reference values, preserve input uncertainty separately, and apply a versioned display policy only at the presentation boundary. A separate source-reproduction mode may intentionally mimic textbook intermediate rounding. No global rounding mode or significant-figure default is approved in this batch.

## 1. Authoritative evidence

### R1 — NCTB-published Class 9–10 Physics textbook, 2018 school year

- Hosted PDF copy: https://www.sohopathi.com/wp-content/uploads/2018/07/Secondary-2018-Class-910-Physics-Class-9-10-BV-PDF-Web-.pdf
- Section 1.7, “পরিমাপের ত্রুটি ও নির্ভুলতা (Error and Accuracy)”.
- Relevant extracted lines: 585–621 define measurement uncertainty, absolute error and relative error; lines 638–681 show interval propagation for area; lines 683–709 show interval propagation for volume.
- Findings:
  - A ruler with 1 cm divisions gives a length such as 4.0 ± 0.5 cm, interpreted as 3.5–4.5 cm.
  - A 7 mm reading is reported as 7 ± 0.5 mm.
  - Absolute error is the maximum plausible difference from the measured value.
  - Relative error = absolute error / measured value.
  - The textbook propagates input ranges to minimum and maximum output values.
- Limitation: hosted copy is outside the NCTB domain; it is a copy of an NCTB-published textbook and the extracted text may contain OCR issues.

### R2 — NIST Guide to the SI, Appendix B: Conversion Factors

- URL: https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors
- Relevant lines: 141–168 distinguish exact and rounded conversion factors; lines 281–313 give rounding rules and rounding converted values.
- Findings:
  - Bold conversion factors in the guide are exact; other displayed factors are rounded.
  - Rounding converted values should be consistent with the maximum possible rounding error of the original value.
  - Example: 36 ft × 0.3048 m/ft = 10.9728 m, displayed as 11.0 m.
  - The guide explains why 11 m would discard too much information and 10.97 m would imply unwarranted precision.
  - Exact conversion factors should be used through the calculation; the converted result is rounded according to the source quantity's precision/uncertainty.

### R3 — NIST Guide to the SI, Chapter 7

- URL: https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-7-rules-and-style-conventions-expressing-values
- Relevant lines:
  - 139–153 define quantity value as number × unit and require a space before the unit;
  - 215–225 emphasize unambiguous quantity expressions and uncertainty notation;
  - 238–257 discuss significant digits and prefix choice;
  - 247 explains why 1200 m is ambiguous but 1.200 km explicitly indicates four significant digits;
  - 309–316 distinguish quantity equations from numerical-value equations.
- Use: preserve exact input notation, distinguish quantity from numerical value and do not attach unit assumptions to bare numbers.

### R4 — BIPM/JCGM 100:2008, Guide to the Expression of Uncertainty in Measurement (GUM)

- URL: https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf/cb0ef43f-baa5-11cf-3f85-4dcd86f77bd6/
- Relevant: clause 5.1.2 (combined standard uncertainty), equation (10); Annex E discusses covariance and the law of propagation of uncertainty.
- Findings:
  - For uncorrelated input quantities, combined standard uncertainty is calculated from sensitivity coefficients and input standard uncertainties.
  - Correlated inputs require covariance terms.
  - The law of propagation of uncertainty is a first-order linearized method; nonlinearity may require higher-order terms or distribution propagation.

### R5 — BIPM/JCGM 101:2008, propagation of distributions using Monte Carlo

- URL: https://www.bipm.org/en/doi/10.59161/jcgm101-2008
- Findings: Monte Carlo propagation is an alternative when propagating input probability distributions through a mathematical measurement model.
- Use: optional advanced path for strongly nonlinear or non-normal uncertainty problems, not a default for ordinary textbook exercises.

## 2. NCTB measurement model: worst-case interval, not significant-figure rules

The retrieved NCTB textbook explicitly teaches:
- measured value with an absolute uncertainty;
- a range of possible values;
- absolute error;
- relative error;
- minimum and maximum output values after propagating input intervals.

### 2.1 Length measurement

A ruler with 1 cm markings gives:

L = 4.0 ± 0.5 cm

Interpretation:
- lower bound = 3.5 cm;
- upper bound = 4.5 cm.

For a 7 mm reading:

L = 7 ± 0.5 mm

Relative error:
- 0.5/7 ≈ 0.071;
- percentage ≈ 7.1%.

### 2.2 Area example

Measured side length:
- L = 10 cm;
- relative input error = 10%;
- interval = [9 cm, 11 cm].

Nominal area:
- A₀ = 10×10 = 100 cm².

Worst-case interval:
- A_min = 9×9 = 81 cm²;
- A_max = 11×11 = 121 cm².

Maximum absolute deviation from nominal:
- max(100−81, 121−100) = 21 cm².

Relative error:
- 21/100 = 21%.

### 2.3 Volume example

Measured dimensions:
- length = 10 ± 0.5 cm;
- width = 5 ± 0.5 cm;
- height = 4 ± 0.5 cm.

Nominal volume:
- V₀ = 10×5×4 = 200 cm³.

Worst-case interval:
- V_min = 9.5×4.5×3.5 = 149.625 cm³;
- V_max = 10.5×5.5×4.5 = 259.875 cm³.

Maximum absolute deviation:
- max(200−149.625, 259.875−200) = 59.875 cm³.

Relative error:
- 59.875/200 × 100 = 29.9375% ≈ 30%.

These are deterministic worst-case bounds. They are not standard deviations or 95% confidence intervals.

## 3. NIST significant digits and rounding

### 3.1 Significant digits are not decimal places

NIST notes:
- 1200 m is ambiguous because the final zeros may or may not be significant;
- 1.200 km explicitly conveys four significant digits.

Therefore the parser must preserve raw numeric lexemes. A numeric value alone is not enough to recover significant-digit intent.

Examples:
- 0.5: one significant digit;
- 0.50: two;
- 0.500: three;
- 6.0×10¹: two;
- 6×10¹: one;
- 1200: ambiguous without more context;
- 1.200 km: four significant digits.

Bengali numerals have the same precision semantics:
- ০.৫০ should retain its two significant digits;
- ১.২০ should retain its three significant digits.

### 3.2 NIST rounding mode

NIST SP 811 B.7.1 describes:
1. discarded digits beginning below 5: retain the preceding digit;
2. discarded digits beginning above 5, or 5 followed by a nonzero digit: increase the preceding digit;
3. an exact halfway case (5 followed only by zeros): retain the preceding digit if even, otherwise increase it.

This is round-half-to-even for exact ties.

Do not assume this is the rounding rule used in every Bangladesh school textbook or examination. The retrieved NCTB measurement chapter does not explicitly state a universal significant-figure rounding rule. MindLoom needs a curriculum-reviewed display policy rather than silently imposing a metrology convention.

### 3.3 Rounding converted values

NIST's example:
- 36 ft × 0.3048 m/ft = 10.9728 m;
- report 11.0 m.

The reasoning uses the maximum possible rounding error of the original value. It is not a simplistic “always round to the least number of significant figures” rule.

For MindLoom:
- use exact rational conversion factors;
- carry exact/high-precision values through all operations;
- determine the final display precision from an explicit precision policy;
- never round a unit conversion early merely to match a convenient number of decimal places.

## 4. Five separate evidence dimensions

The output contract must preserve these dimensions independently.

### P1 — Exact mathematical value

The value implied by the declared exact inputs and model equations.

Candidate representation:
- Fraction for exact rational inputs and conversion factors;
- Decimal from original decimal lexemes when decimal semantics are required;
- high-precision value for irrational constants such as π.

### P2 — Numerical computation error

Error introduced by the selected arithmetic representation and operation order.

Candidate fields:
- binary/decimal arithmetic mode;
- absolute error bound;
- relative error when exact result is nonzero;
- subnormal/overflow/underflow status;
- cancellation/conditioning status;
- reference result ID.

This is not measurement uncertainty.

### P3 — Measurement uncertainty

Uncertainty in measured inputs, such as:
- instrument resolution;
- repeated-observation variation;
- calibration uncertainty;
- stated interval;
- standard uncertainty and correlation.

Candidate types:
- bounded_interval;
- standard_uncertainty;
- expanded_uncertainty;
- coverage_interval;
- not_provided.

### P4 — Model approximation

Assumptions such as:
- constant acceleration;
- constant g;
- no air resistance;
- no collision impulse;
- ideal rigid body;
- textbook approximation π = 3.14;
- textbook approximation 1 mile = 1.6 km.

A numerical result can be exactly calculated under an approximate model and still be physically approximate. The result must not be described as physically exact.

### P5 — Display rounding

Presentation-only policy:
- rounding mode;
- significant-digit/decimal-place rule;
- source/curriculum profile;
- stage at which rounding occurs;
- original exact result reference;
- display string.

Display rounding must never overwrite the exact or independently verified result.

## 5. Kinematics uncertainty propagation

For the 1D constant-acceleration model:

v = u + aT

s = uT + ½aT²

### 5.1 Sensitivity coefficients

For final velocity:

- ∂v/∂u = 1;
- ∂v/∂a = T;
- ∂v/∂T = a.

For displacement:

- ∂s/∂u = T;
- ∂s/∂a = ½T²;
- ∂s/∂T = u + aT = v_T.

### 5.2 Combined standard uncertainty for independent inputs

If u, a and T are uncorrelated and their standard uncertainties are u_u, u_a and u_T:

u_c(v) = sqrt(u_u² + (T u_a)² + (a u_T)²)

u_c(s) = sqrt((T u_u)² + (½T² u_a)² + (v_T u_T)²)

If inputs are correlated, covariance terms must be included. Do not use the independent-input formula when correlations are known or materially likely.

### 5.3 When linearized propagation is not enough

The GUM law of propagation is based on a first-order linearized model. If:
- uncertainty is large;
- output is strongly nonlinear;
- a turning point or branch boundary lies inside the input interval;
- the output distribution is not well approximated by a normal/t distribution;

then use exact interval bounds, higher-order analysis or distribution propagation such as JCGM 101 Monte Carlo, according to the required output.

### 5.4 Worst-case interval propagation

For NCTB-style bounded intervals, do not simply evaluate only the lower/lower/lower and upper/upper/upper corners.

For displacement:
- s(T) is quadratic in T;
- its derivative with respect to T is v(T) = u+aT;
- an interior extremum can occur at T* = −u/a if T* lies inside the allowed time interval.

Therefore the interval engine must consider:
- interval corners;
- relevant stationary points;
- branch changes/reversals;
- unit and sign constraints.

A future interval implementation must be independently tested against exact rational corner/critical-point enumeration for this low-dimensional model.

## 6. Curriculum source versus exact oracle

The source corpus demonstrates different precision paths.

### 6.1 NCTB vertical throw, 150 km/hour

Exact conversion:
- 150 km/h = 41.666… m/s.

Exact idealized maximum height with g=9.8:
- h ≈ 88.5771 m.

Textbook path:
- first rounds velocity to 41.67 m/s;
- then computes h ≈ 88.59 m.

The textbook result is a source-specific intermediate-rounding result. It must not replace the exact oracle result.

### 6.2 BOU circular-motion example, π = 3.14

Textbook path:
- 45 rotations/minute;
- r = 0.40 m;
- π = 3.14;
- ω = 4.71 rad/s;
- a_c = 8.87 m/s².

Exact π path:
- ω = 1.5π ≈ 4.712389 rad/s;
- a_c ≈ 8.882644 m/s²;
- rounded to three significant digits: 8.88 m/s².

Both results can be shown, but only with labels:
- textbook approximation path;
- high-precision mathematical reference.

### 6.3 Electron-orbit significant digits

BOU example:
- r = 5.2×10⁻¹¹ m (two significant digits);
- v = 2.20×10⁶ m/s (three significant digits);
- reported option = 9.31×10²² m/s² (three significant digits).

The source does not state a significant-figure policy for this exercise. Do not automatically call the answer wrong or force two significant digits without teacher/curriculum review. Record the source display and exact value separately.

## 7. Approximation and uncertainty are not interchangeable

Examples:
- g = 9.8 m/s² is a chosen approximate model constant; it is not automatically a measured value with ±0.05 uncertainty.
- π = 3.14 is a numerical approximation to an irrational constant; its approximation error is calculable.
- 1 mile = 1.6 km is a source approximation; it is not the exact international mile definition.
- 10 cm measured with a ruler marked only in cm may carry ±0.5 cm measurement uncertainty in the NCTB example.
- a binary64 result may have a floating-point error bound even when the word problem's input values are treated as exact.

Keep each source and interpretation separate.

## 8. Proposed PrecisionEvidence contract

Candidate fields:

- raw_lexeme;
- normalized_lexeme;
- exact_value_reference;
- significant_digit_count (nullable);
- precision_basis: explicit | instrument_resolution | source_convention | ambiguous | not_provided;
- input_uncertainty_type;
- input_interval_lower / input_interval_upper;
- standard_uncertainty;
- covariance_reference;
- numeric_error_bound_absolute;
- numeric_error_bound_relative (nullable if exact result is zero);
- model_approximation_ids;
- exact_conversion_factor_ids;
- rounding_policy_id;
- rounding_mode;
- display_precision;
- rounding_stage;
- display_value;
- source_answer_value;
- exact_oracle_value.

Do not overload one field to mean both significant digits and measurement uncertainty.

## 9. Proposed rounding profiles

These are architecture candidates, not approved profiles.

| Profile | Purpose | Rule |
|---|---|---|
| EXACT_ORACLE | correctness reference | no intermediate rounding; exact/rational/high precision |
| CURRICULUM_SOURCE_REPRODUCTION | reproduce a textbook's worked steps | apply its stated constants and intermediate rounding, with source ID |
| NCTB_MEASUREMENT_INTERVAL | basic school measurement | worst-case bounded interval and absolute/relative error |
| GUM_STANDARD_UNCERTAINTY | advanced measurement | sensitivity coefficients, covariance and standard uncertainty |
| GUM_DISTRIBUTION_PROPAGATION | strongly nonlinear measurement | distribution propagation/Monte Carlo when justified |
| LEARNER_DISPLAY | present the answer | explicit course/teacher/user rounding policy |

No global LEARNER_DISPLAY rule is selected. If no display policy is known, preserve the exact value and use a conservative, clearly labeled display rather than inventing a curriculum rule.

## 10. Acceptance matrix

No tests were added or run. These are future gates.

| ID | Scenario | Expected behavior |
|---|---|---|
| PR-01 | Exact rational conversion | Conversion factor remains exact through calculation |
| PR-02 | 36 ft → m | Preserve NIST-style result 10.9728 m and display 11.0 m under that precision policy |
| PR-03 | Exact halfway rounding | Apply selected policy explicitly; do not assume half-up |
| PR-04 | 1200 m | Significant-digit count remains ambiguous |
| PR-05 | 1.200 km | Four significant digits retained |
| PR-06 | ১.২০ | Bengali raw token and three significant digits retained |
| PR-07 | 4.0 ± 0.5 cm | Return bounded interval [3.5,4.5] cm |
| PR-08 | 7 ± 0.5 mm | Relative error ≈7.1% |
| PR-09 | 10 ± 1 cm square | Area interval [81,121] cm² |
| PR-10 | NCTB box dimensions | Worst-case volume interval [149.625,259.875] cm³ |
| PR-11 | 150 km/h vertical throw | Exact reference separate from 41.67 m/s textbook intermediate |
| PR-12 | π=3.14 | Source-reproduction output separate from high-precision π output |
| PR-13 | Exact conversion vs 1.6 km/mile | Approximate source factor never treated as exact |
| PR-14 | Numeric roundoff | Report arithmetic error bound, not measurement uncertainty |
| PR-15 | No uncertainty supplied | Do not invent measurement uncertainty |
| PR-16 | Large input interval with reversal | Consider interior critical point, not only endpoints |
| PR-17 | Correlated measurements | Include covariance or state independence assumption |
| PR-18 | Nonlinear/non-normal uncertainty | Select an appropriate interval/distribution method |
| PR-19 | Model assumption changes | Do not represent model error as floating-point error |
| PR-20 | Display rounding | Never overwrite canonical exact/oracle result |

## 11. Recommendation

1. Compute canonical values without intermediate display rounding.
2. Keep exact mathematical value, numerical error, measurement uncertainty, model approximation and display rounding in separate fields.
3. Use exact rational conversion factors and preserve the raw input lexeme.
4. Implement NCTB-style worst-case interval propagation as a distinct teaching mode.
5. Keep GUM standard uncertainty and Monte Carlo distribution propagation as advanced, optional scientific methods.
6. Do not impose NIST round-half-to-even as the universal Bangladesh school rounding rule.
7. Do not impose a universal “least significant figures” rule without curriculum evidence.
8. Provide a source-reproduction mode only when the source's intermediate rounding is known and verified.
9. Treat unmarked trailing zeros (e.g. 60 or 1200) as ambiguous unless context resolves them.
10. Do not implement until the precision schema is reconciled with QuantityEvidence and the owner approves D03/D09 and learner display policy.

**D01, D03 and D09 remain OPEN.** This batch defines a clean separation between exact arithmetic, uncertainty and presentation; it does not select a universal display precision or rounding mode.

## 12. Next research sequence

1. Define exact interval propagation for the 1D kinematics model, including interior turning points.
2. Specify the curriculum display profiles from verified NCTB/BOU worked examples.
3. Define signed-zero, significant-digit and decimal-token preservation policy.
4. Reconcile PrecisionEvidence with QuantityEvidence and canonical result states.
5. Prepare owner decision brief for D03, D09 and rounding/display policy.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.

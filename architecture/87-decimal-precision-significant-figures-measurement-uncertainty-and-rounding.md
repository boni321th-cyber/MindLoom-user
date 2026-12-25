# 87 — Decimal Precision, Significant Figures, Measurement Uncertainty & Rounding

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 84 — precision and uncertainty semantics  
**Document ID:** MINDLOOM-PRECISION-UNCERTAINTY-087  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — policy proposed; D23 OPEN  
**Parent documents:** 00, 40, 46, 63, 70, 81, 82, 85, 86  
**External references:** OpenStax College Physics; NIST TN 1297; JCGM 100 (GUM)  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

MindLoom must not confuse four different concepts:

1. **Exact nominal value** — the mathematical value represented by the source token.
2. **Lexical precision metadata** — what the written form communicates (decimal places, trailing zeros, significant figures, exponent).
3. **Measurement uncertainty** — a quantified estimate or bound describing uncertainty in a measured quantity.
4. **Numerical/display error** — approximation introduced by calculation or rounding.

These are related but not interchangeable.

Examples:
- 1.2 and 1.20 represent the same exact decimal rational value, but preserve different lexical precision metadata.
- 1.000 × 10³ and 1 × 10³ have the same nominal value but different significant-figure indications.
- A measured value with a stated uncertainty must be propagated through the calculation.
- A textbook idealized value may be treated as exact within the problem model even when written with few digits.
- A decimal token alone does not prove a statistical uncertainty or a probability distribution.

**Recommendation:**
- preserve the exact decimal lexeme and rational nominal value;
- preserve significant-figure/decimal-place metadata separately;
- attach measurement uncertainty only when supplied or justified by a reviewed measurement convention;
- do not infer ±half of the last digit for every decimal;
- carry exact values through calculations and round once at presentation;
- when an uncertainty is reported, align the displayed estimate with the uncertainty's decimal place and state the uncertainty type.

New owner decision D23 is proposed. D03 and D09 are refined.

## 1. Authoritative measurement guidance

### 1.1 OpenStax — significant figures and exact numbers

OpenStax College Physics, §1.6:
https://openstax.org/books/college-physics/pages/1-6-significant-figures

Key points:
- significant figures communicate the precision of measured values;
- exact/defined numbers do not limit significant figures;
- exact unit conversion factors do not reduce significant figures;
- textbook examples may adopt a default significant-figure convention, but that is a teaching convention, not a universal physical law.

MindLoom must not import one textbook's default number of significant figures as a global rule for every subject or curriculum.

### 1.2 NIST TN 1297 — uncertainty is part of a measurement result

NIST TN 1297 §2.1 says a measurement result is complete only when accompanied by a quantitative statement of uncertainty.

NIST classifies uncertainty components by evaluation method:
- Type A: statistical evaluation;
- Type B: evaluation by other means.

NIST TN 1297 Appendix A defines the law of propagation of uncertainty using sensitivity coefficients and covariance terms.

Sources:
- https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-2-classification-components-uncertainty
- https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty
- https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-7-reporting-uncertainty

### 1.3 JCGM 100 (GUM) — reporting precision

GUM §7.2.6 says uncertainty estimates are usually reported to at most two significant digits, except where extra digits are needed to avoid round-off problems. The result estimate is rounded consistently with the uncertainty's decimal place.

Source:
https://www.iso.org/sites/JCGM/GUM/JCGM100/C045315e-html/C045315e_FILES/MAIN_C045315e/07_e.html

This is guidance for measurement uncertainty reporting. It is not a universal rule for every idealized school exercise.

## 2. Four separate numerical layers

| Layer | Meaning | Example |
|---|---|---|
| Exact nominal value | Rational/algebraic value used by the mathematical model | 1.20 = 6/5 |
| Lexical precision | Written form and indicated digits | 1.20 has 3 significant figures |
| Measurement uncertainty | Quantified uncertainty of a measured value | 1.20 ± 0.03 m |
| Numerical/display error | Approximation introduced by computation/rounding | displayed 1.2 from exact 1.234... |

The system must not overwrite one layer with another.

## 3. Exact decimal parsing and lexical precision

The numeric lexer (doc 82) should return both:
- exact nominal rational value;
- source precision metadata.

Examples:

| Source lexeme | Exact nominal value | Precision metadata |
|---|---:|---|
| 1.2 | 6/5 | 1 decimal place; 2 significant figures |
| 1.20 | 6/5 | 2 decimal places; 3 significant figures |
| 0.00450 | 9/2000 | 5 decimal places; 3 significant figures |
| 1e3 | 1000 | 1 significant figure indicated |
| 1.0e3 | 1000 | 2 significant figures indicated |
| 1.000e3 | 1000 | 4 significant figures indicated |
| 1000 | 1000 | trailing-zero significance ambiguous |
| 1000.0 | 1000 | 5 significant figures indicated |
| 1,000 | 1000 | grouping is not precision metadata by itself |

The exact value is not rounded during parsing.

### 3.1 Ambiguous integer trailing zeros

A bare integer such as 1000 does not reliably communicate how many trailing zeros are significant.

Do not guess:
- retain the nominal exact integer;
- set significant-figure metadata to ambiguous;
- use explicit scientific notation or a stated precision when the user needs it.

### 3.2 Exact conversion factors

Exact definitions/conversions (e.g. 1 km = 1000 m; 1 min = 60 s) do not limit significant figures. Keep the exact factor as a rational.

A converted value may have a repeating decimal representation; do not truncate the exact rational internally.

## 4. Measurement status and uncertainty representation

Candidate value provenance:

- EXACT_DEFINED — exact mathematical or defined quantity;
- PROBLEM_IDEALIZED — exact within the declared textbook model;
- MEASURED_WITH_UNCERTAINTY — uncertainty explicitly provided;
- MEASURED_PRECISION_ONLY — measured value has a precision indication but no explicit uncertainty;
- APPROXIMATE_GIVEN — source says approximately/about/roughly;
- MODEL_ASSUMPTION — assumed constant/value, e.g. a chosen g;
- DERIVED_EXACT — exact result from exact rational inputs;
- DERIVED_INTERVAL — result bounded by interval propagation.

Candidate uncertainty kinds:
- absolute tolerance/bound;
- standard uncertainty u;
- combined standard uncertainty u_c;
- expanded uncertainty U with coverage factor k;
- confidence/coverage interval;
- distributional input model.

Do not collapse these into a generic plus/minus field.

## 5. Do not infer uncertainty from decimal digits alone

A decimal form such as 1.20 communicates a written precision convention, but does not uniquely specify:
- whether the quantity was measured or defined;
- the instrument resolution;
- a probability distribution;
- a standard uncertainty;
- a coverage factor;
- correlation with other inputs.

Therefore:
- preserve 3 significant figures for 1.20;
- do not automatically invent ±0.005;
- only derive a rounding interval when the source explicitly says “rounded to nearest 0.01” or a reviewed curriculum profile defines that interpretation;
- if a measurement uncertainty is important but absent, say it was not provided rather than fabricate one.

If a stated rounding bound is ±0.005 and the uncertainty model is rectangular, a standard uncertainty may be derived as half-width divided by √3. That distribution assumption must be explicit; it is not implied by the number 1.20 itself.

## 6. Kinematics uncertainty propagation

For the forward constant-acceleration model:

\[
v=u+at
\]

\[
s=ut+\frac12at^2
\]

If the inputs u, a and t are measured quantities with standard uncertainties and covariance, the first-order NIST law of propagation applies.

### 6.1 Final velocity

Sensitivity coefficients:

\[
\frac{\partial v}{\partial u}=1,\quad
\frac{\partial v}{\partial a}=t,\quad
\frac{\partial v}{\partial t}=a
\]

Combined variance:

\[
u_c^2(v)=u_u^2+t^2u_a^2+a^2u_t^2
+2t\,u(u,a)+2a\,u(u,t)+2at\,u(a,t)
\]

### 6.2 Displacement

Sensitivity coefficients:

\[
\frac{\partial s}{\partial u}=t,\quad
\frac{\partial s}{\partial a}=\frac12t^2,\quad
\frac{\partial s}{\partial t}=u+at=v
\]

Combined variance:

\[
\begin{aligned}
u_c^2(s)= {}&
t^2u_u^2+\frac14t^4u_a^2+v^2u_t^2\\
&+t^3u(u,a)+2tv\,u(u,t)+t^2v\,u(a,t)
\end{aligned}
\]

If inputs are independent, covariance terms are zero. Do not assume independence when the source indicates correlated measurements.

This first-order propagation is appropriate only when the model's local linear approximation is adequate. For strong nonlinearity, discontinuous branch selection or uncertain roots near a turning point, use interval/distribution methods with explicit assumptions.

## 7. Exact nominal calculation versus uncertainty propagation

The engine should support two separate calculation modes:

### 7.1 Exact/idealized mode

- inputs are exact within the problem model;
- compute exact rational/algebraic values;
- no measurement uncertainty is fabricated;
- preserve lexical precision for presentation;
- apply curriculum display policy once at the end.

### 7.2 Measurement mode

- inputs include explicit uncertainty representation;
- compute nominal result exactly or at controlled precision;
- propagate uncertainty with sensitivity coefficients/covariance or an approved interval method;
- report result and uncertainty together;
- retain uncertainty type and assumptions;
- do not use significant figures as a substitute for uncertainty.

The mode must be derived from evidence, not guessed from the number of decimal places.

## 8. Rounding policy

### 8.1 Internal values

- do not round intermediate calculations;
- preserve exact rationals or certified algebraic intervals;
- preserve input lexical precision separately;
- avoid repeated rounding across lesson steps.

### 8.2 Display values without measurement uncertainty

Use a versioned curriculum/product display policy:
- exact fraction when pedagogically useful;
- decimal precision appropriate to the exercise;
- significant figures only when the source/curriculum requires them;
- no false precision from a binary float;
- do not force a universal three-significant-figure default.

### 8.3 Display values with uncertainty

Follow the chosen uncertainty-reporting standard:
- round uncertainty according to the approved reporting policy (GUM usually at most two significant digits);
- round the estimate to the same decimal place as the uncertainty;
- include uncertainty kind and coverage factor where applicable;
- never state a confidence level unless the distribution/model supports it.

### 8.4 Rounding algorithm

Rounding must be exact:
- apply a named policy such as half-even or a curriculum-defined rule;
- use rational/interval endpoints, not float formatting;
- if an interval straddles a rounding boundary, refine it or report insufficient precision;
- preserve the unrounded canonical result for audit.

D03 remains OPEN for decimal-intent/display policy.

## 9. Signed zero (D09 refinement)

Exact rational arithmetic has one mathematical zero. IEEE negative zero is a floating-point representation detail.

Proposed behavior:
- preserve source lexeme and sign metadata for -0, -0.0 and Unicode-minus zero;
- canonical exact value is zero;
- do not infer direction from a zero sign;
- if a negative nonzero result rounds to zero, preserve the underlying sign in evidence but display according to the approved policy;
- do not emit -0 as a physical direction claim unless a specific numerical-analysis context requires signed zero.

D09 remains OPEN.

## 10. New owner decision D23 — Precision and uncertainty semantics

**Question:** how should MindLoom interpret decimal precision and measurement uncertainty?

Options:
- **A. Treat every decimal as exact and ignore precision metadata:** rejected; loses useful source information.
- **B. Preserve exact nominal value plus lexical precision metadata; attach uncertainty only when explicit or justified by a reviewed measurement convention:** recommended.
- **C. Infer ±half of the last digit for every decimal:** rejected; overstates what the source establishes.
- **D. Infer uncertainty from a model/LLM guess:** rejected.

Recommendation: B. Exact value, lexical precision, measurement uncertainty and display rounding remain separate layers.

Owner approval required. D23 is OPEN.

## 11. Required adversarial acceptance matrix

Future tests must include:
- 1.2 versus 1.20;
- 0.00450;
- 1e3 versus 1.0e3 versus 1.000e3;
- ambiguous 1000;
- exact conversion factors;
- recurring conversion factor such as 5/18;
- measured input with explicit standard uncertainty;
- expanded uncertainty with k=2;
- absolute tolerance bound without a probability model;
- rectangular-distribution assumption stated explicitly;
- missing uncertainty on a measured input;
- exact textbook idealized values;
- correlated input uncertainties;
- independent input uncertainties;
- uncertainty propagation for v and s;
- nonlinear/near-turning-point interval behavior;
- rounding interval crossing a tie;
- signed zero lexemes in Bengali and Latin digits;
- negative nonzero value rounded to zero;
- no intermediate rounding;
- display precision policy mismatch;
- lesson text invents an uncertainty or confidence level.

These are test designs, not executed tests.

## 12. Batch exit gate

This research pass:
- separates exact nominal value, lexical precision, measurement uncertainty and display error;
- defines exact decimal precision metadata;
- prevents automatic uncertainty fabrication;
- derives kinematics sensitivity coefficients and covariance propagation;
- defines separate idealized and measurement modes;
- refines D03 and D09;
- introduces D23.

It does not implement uncertainty propagation or approve D23.

## 13. References

1. OpenStax College Physics, §1.6 Significant Figures: https://openstax.org/books/college-physics/pages/1-6-significant-figures
2. NIST TN 1297, §2 Classification of Components of Uncertainty: https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-2-classification-components-uncertainty
3. NIST TN 1297, Appendix A Law of Propagation of Uncertainty: https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty
4. NIST TN 1297, §7 Reporting Uncertainty: https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-7-reporting-uncertainty
5. JCGM 100 (GUM), §7.2.6: https://www.iso.org/sites/JCGM/GUM/JCGM100/C045315e-html/C045315e_FILES/MAIN_C045315e/07_e.html
6. MindLoom docs 46, 63, 70, 81 and 85.

---

**Final status:** IN_RESEARCH / DRAFT. D23 proposed and OPEN; D03/D09 refined. No code, tests, dependencies, database, merge or deployment changed.

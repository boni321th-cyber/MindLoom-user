# 50 — Linear Kinematics Numerical Domain, Magnitude & Precision Policy Research

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 47 — D01 numerical-domain and precision research  
**Document ID:** MINDLOOM-KINEMATICS-NUMERIC-DOMAIN-050  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — evidence synthesis and decision options; no owner/domain limits approved  
**Parent documents:** 00, 28, 33, 34, 38, 40, 41, 42, 46, 48, 49  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

D01 cannot safely be resolved by selecting one universal minimum and maximum for all numeric inputs. The evidence requires at least four independent policy dimensions:

1. **Lexical/resource admission:** bound numeric text and exponent parsing work before expensive conversion or arithmetic.
2. **Representation admission:** preserve the submitted decimal token; detect non-finite conversion, overflow, underflow and loss of nonzero values during conversion.
3. **Physical-domain policy:** decide whether the value belongs to the declared educational profile and physical model.
4. **Result-quality policy:** detect numerical conditioning/rounding risk and report precision consistent with learner measurement evidence.

These dimensions must not be collapsed into one absolute-value check. A large quantity can be computationally representable and physically valid in an advanced context; a finite quantity can still be invalid for a particular model or unit. A value that passes input checks can still produce an unstable derived result.

**No numeric endpoints are approved by this research.** Curriculum scope, accepted grade band, intended problem types, and target-runtime tests are still required. The recommendation is a versioned, capability-specific educational profile with explicit bounds, not hidden constants scattered through router, handler, validator and UI.

## 1. Questions answered

### 1.1 Is IEEE binary64 range an acceptable educational range?

No. Binary64 describes machine representation, not physical domain or learner curriculum. NIST DLMF describes binary32, binary64 and binary128 formats, significand precision, exponent range, machine precision, overflow and underflow. Binary64 has 53 significant binary bits and machine precision of approximately 1.11 × 10^-16. These properties do not establish that every finite binary64 value is a meaningful kinematics input. [R1]

### 1.2 Is a decimal number preserved exactly when parsed as a Python float?

Generally, no. Python's official floating-point tutorial explains that most decimal fractions are approximated by binary fractions. It demonstrates that cancellation can destroy useful digits, and that math.fsum can improve summation in cases where ordinary repeated addition loses precision. [R2]

### 1.3 Does finite-only validation protect the calculation?

No. isfinite rejects NaN and infinities, but does not establish physical validity, unit correctness, suitable magnitude, adequate precision, or numerical conditioning. Python's math documentation provides isfinite, ulp, nextafter, fsum and related tools; these are numerical primitives, not a domain policy. [R3]

### 1.4 Does significant-figure count alone establish output precision?

No. Significant figures communicate measurement precision in educational work, but uncertainty propagation depends on the functional relationship, sensitivity coefficients, input uncertainties and covariance. NIST TN 1297 describes propagation using a first-order Taylor approximation and combined standard uncertainty; it also describes reporting uncertainty with its coverage factor or standard uncertainty. [R4, R5]

### 1.5 Should every calculation use Decimal instead of float?

Not automatically. Python Decimal supports exact representation of decimal input tokens, preservation of trailing zeros, configurable precision, rounding modes and traps for conditions such as Inexact, Rounded, Subnormal, Overflow and Underflow. It is suitable for preserving learner-entered decimal intent and for reference calculations, but using it throughout every physics handler would change numeric semantics, cost, types and output contracts. [R6]

## 2. Authoritative evidence

### R1 — NIST Digital Library of Mathematical Functions, §3.1

- URL: https://dlmf.nist.gov/3.1
- Relevant material: floating-point arithmetic, machine precision, normal-number range, overflow/underflow, interval arithmetic, rational arithmetic, absolute and relative error.
- Findings:
  - Binary floating-point has finite significand and exponent range.
  - Underflow/overflow are arithmetic outcomes, not domain semantics.
  - Interval arithmetic can bound rounding effects when outward rounding is correctly applied.
  - Rational arithmetic can preserve exact rational values but requires multi-length integer operations.
- Use: define representation/rounding safeguards; do not use binary64 representable range as curriculum range.

### R2 — Python official tutorial, Floating-Point Arithmetic

- URL: https://docs.python.org/3/tutorial/floatingpoint.html
- Findings:
  - Most decimal fractions are not exactly representable in binary floating-point.
  - Displaying a short decimal is a formatting choice; it does not make the stored binary value exact.
  - Cancellation can make ordinary summation inaccurate; math.fsum tracks partial sums to reduce loss.
- Use: preserve raw decimal lexemes before float conversion; do not round intermediate values for display; test cancellation cases.

### R3 — Python official math documentation

- URL: https://docs.python.org/3/library/math.html
- Findings:
  - math.isfinite rejects infinities and NaN but accepts zero.
  - math.ulp exposes local representable spacing.
  - math.nextafter can inspect adjacent representable values.
  - math.fsum offers more accurate summation than naïve accumulation in relevant cases.
- Use: representation checks and diagnostics; never treat these functions as physical-domain validators.

### R4 — NIST Technical Note 1297, Appendix A: Law of Propagation of Uncertainty

- URL: https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty
- Findings: for Y = f(X1, ..., XN), first-order propagation uses partial derivatives/sensitivity coefficients, input standard uncertainties and covariance terms.
- Use: if learner supplies measurement uncertainty, propagate it separately from floating-point roundoff. Do not infer uncertainty solely from decimal places unless the input convention explicitly supports that interpretation.

### R5 — NIST Technical Note 1297, Reporting Uncertainty

- URL: https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-7-reporting-uncertainty
- Findings: uncertainty reporting must identify the uncertainty quantity and coverage factor where applicable, and describe how components were evaluated.
- Use: avoid presenting arbitrary decimal places as measurement confidence; keep reported uncertainty and numerical error conceptually distinct.

### R6 — Python official Decimal documentation

- URL: https://docs.python.org/3/library/decimal.html
- Findings:
  - Decimal values preserve decimal digits and trailing zeros.
  - Arithmetic precision and rounding are controlled by a context.
  - Signals include Inexact, Rounded, Subnormal, Overflow, Underflow, DivisionByZero and InvalidOperation.
  - Constructing Decimal from a string preserves the decimal token; constructing from a float preserves the exact binary float value, not the user's original decimal intent.
- Use: construct Decimal from the original numeric lexeme if decimal-intent preservation is approved. Never create Decimal(float_value) and claim it recovered the user's typed decimal.

### R7 — NIST Guide to the SI, Chapter 7

- URL: https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-7-rules-and-style-conventions-expressing-values
- Findings:
  - A quantity value is the product of a numerical value and a unit.
  - Prefix choice can communicate significant digits and improve readability.
  - The frequently recommended 0.1–1000 display interval is a readability convention, not a physical acceptance range and not a mandatory rule.
- Use: keep display normalization separate from input admission; do not reject a value because its preferred SI prefix could make it easier to read.

### R8 — Regional XI–XII Physics curriculum reference (FBISE)

- URL: https://www.fbise.edu.pk/notifications/hssc/Curriculum%20of%20Physics%20XI-XII%20along%20with%20SLOs.pdf
- Relevant section: Measurement learning outcomes, especially the opened document's lines 491–519.
- Findings: students are expected to understand uncertainty, significant figures, precision, accuracy, dimensionality, unit systems and correct scientific notation/units in numerical work.
- Limitation: this is a Pakistan/FBISE XI–XII curriculum reference, not proof of the exact current Bangladesh NCTB syllabus or all MindLoom target grade bands.
- Use: supports measurement-aware teaching, but a Bangladesh curriculum owner must validate the final profile and examples.

## 3. Four independent limit classes

### 3.1 Class A — Lexical/resource limits

Purpose: protect parsing, normalization, serialization and arithmetic from adversarial or accidental huge numeric tokens.

Candidate controls (all thresholds remain unapproved):
- maximum raw numeric token characters;
- maximum coefficient digit count;
- maximum exponent digit count before exponent conversion;
- maximum absolute decimal exponent accepted for a given execution profile;
- maximum number of numeric tokens per request;
- maximum total numeric-token characters per request;
- maximum derived expression/result size.

Rules:
1. Enforce lexical limits before converting the token to float, Decimal or arbitrary-precision rational.
2. Do not parse a giant exponent into an unbounded integer merely to discover it is outside policy.
3. Keep per-token and aggregate request budgets separate.
4. A request that exceeds a resource cap is BLOCKED or asks the learner to simplify/re-enter the value; it is not a claim that the physical quantity is impossible.
5. Never silently truncate digits or exponent text.

Exact thresholds require target-runtime profiling and API payload budgets already tracked in docs 36/47/48.

### 3.2 Class B — Representation limits

Purpose: ensure the original learner value is not silently corrupted during conversion.

Required checks:
- JSON numeric token is syntactically valid under the selected JSON parser.
- Reject bool, null, strings and non-finite numeric values at the typed public boundary.
- Preserve the original token/source span in QuantityEvidence if decimal-intent preservation is approved.
- Parse decimal token using Decimal-from-string or an equivalent lossless decimal parser.
- Convert to handler float once, and record the conversion policy/version.
- Reject a finite nonzero decimal token that converts to 0.0 (silent underflow-to-zero).
- Detect non-finite float conversion and arithmetic outputs.
- Detect subnormal results and route them through an explicit policy; do not silently treat them as ordinary well-conditioned values.
- Preserve signed-zero evidence even if ordinary learner display normalizes it.

Important: Decimal's broad exponent range is not a license to accept arbitrary exponents. Decimal still requires context precision, exponent bounds, traps and resource limits.

### 3.3 Class C — Physical-domain limits

Purpose: decide whether an input is meaningful within the declared model and learner profile.

A domain profile must identify:
- curriculum/grade band and version;
- capability and model assumptions;
- quantity field;
- canonical unit and accepted conversions;
- lower/upper physical or pedagogical bounds;
- whether endpoints are inclusive;
- whether zero and negative values are permitted;
- whether a value outside the profile is physically impossible, merely out of scope, or requires clarification;
- evidence owner and review date.

For linear kinematics, separate policies are needed for initial velocity u, acceleration a, elapsed time t, optional measurement uncertainty, and derived velocity/displacement.

The three inputs must not share one absolute maximum merely because they are all represented as floats. Their dimensions and model semantics differ. Time is nonnegative under the current proposed one-dimensional constant-acceleration contract; velocity and acceleration may be signed when the axis convention is explicit.

**Do not hard-code school-level endpoints until the owner identifies the target curriculum/grade range and a Physics reviewer approves representative edge cases.**

### 3.4 Class D — Numerical result-quality limits

Purpose: prevent a valid input from producing a misleading result.

The policy should track:
- finite intermediate and final values;
- overflow/underflow/subnormal events;
- absolute error and relative error where meaningful;
- operation-specific forward-error bound;
- conditioning of the expression;
- cancellation risk;
- whether the result is near zero, where relative error is uninformative;
- whether rounding changes a sign, ordering, zero/nonzero classification or a learner-visible conclusion.

A single universal relative tolerance is not suitable. NIST DLMF distinguishes absolute error from relative error and defines relative error only for a nonzero reference value. Near zero, an absolute bound or interval is necessary. [R1]

## 4. Linear-kinematics numerical analysis

The proposed equations are:

- final velocity: v = u + at
- displacement: s = ut + 1/2 at²
- average velocity for t > 0: v̄ = s/t = (u + v)/2
- for t = 0: average velocity is undefined under the current contract and must be null, not zero.

### 4.1 Cancellation cases

For final velocity, let x = u and y = at. When x and y have opposite signs and similar magnitudes, their sum may be close to zero. A useful condition indicator is:

κ_v = (|u| + |at|) / |u + at|

This is undefined/infinite when the exact result is zero. A large value indicates that relative error in the result can be amplified; it does not by itself prove the computed result is wrong.

For displacement, the terms ut and (1/2)at² can oppose each other. A corresponding indicator is:

κ_s = (|ut| + |(1/2)at²|) / |ut + (1/2)at²|

The implementation must not divide by zero while computing the indicator. When the denominator is zero or extremely small relative to the terms, use an absolute error envelope and explicit cancellation status.

### 4.2 Intermediate overflow and underflow

A naïve evaluation of 0.5 × a × t × t can overflow or underflow in intermediate multiplication even when a differently ordered or higher-precision computation could produce a representable final result. Conversely, rearranging operations does not guarantee safety for all inputs.

Required policy:
- specify the canonical evaluation order and numeric type;
- check intermediate values, not only final output;
- compare production output against a separate reference calculation;
- preserve exact zero-time semantics;
- add boundary fixtures around exponent transitions, subnormal thresholds, cancellation and result overflow;
- never turn overflow/underflow into a plausible finite lesson result by clamping.

### 4.3 Average-velocity computation

Computing s/t for very small positive t can amplify displacement rounding. Computing (u + v)/2 has a different error profile and can itself overflow in the intermediate sum for extreme same-sign values. A stable implementation should select a documented method based on safe scaling/operation bounds, and the oracle must validate the mathematical result independently.

Do not claim one formula is universally more stable. The selection must be tested over the approved domain and edge-case corpus.

### 4.4 Independent reference arithmetic

The existing research proposal uses:
- Fraction.from_float to represent the exact binary float values actually received by the handler;
- Decimal constructed from original decimal lexemes to represent the learner's decimal-intent fixture;
- a separately implemented reference formula and operation-derived error envelope.

These answer different questions:
- Fraction-from-float asks whether the handler computed correctly from its actual binary inputs.
- Decimal-from-lexeme asks whether the result matches the original decimal tokens under a declared decimal arithmetic policy.

Do not mix these or call either one a universal measurement oracle. The chosen public contract must say which semantic interpretation is authoritative.

## 5. Significant figures, uncertainty and output formatting

### 5.1 Preserve input intent

The tokens 1.20 and 1.2 have the same mathematical value but may communicate different measurement precision in a classroom exercise. Preserve the raw token and its source span when available. Do not reduce both to the same string before evidence capture.

### 5.2 Do not round intermediate calculations for presentation

Keep internal computation separate from display formatting. Rounding each step can introduce cumulative error and change later results. Round only at the explicitly specified reporting stage.

### 5.3 Do not equate significant figures with uncertainty

If the learner supplies an explicit uncertainty, propagate it according to the applicable measurement model. If only decimal places/significant figures are supplied, any inferred uncertainty is a pedagogical convention and must be labelled as such, not represented as a measured standard uncertainty.

### 5.4 Output policy

The output formatter should receive:
- canonical numeric result;
- unit;
- original input tokens and precision metadata;
- explicit uncertainty, if supplied;
- calculation/roundoff diagnostics;
- educational reporting rule and version.

It should return:
- display value;
- scientific-notation decision;
- reported significant digits;
- uncertainty representation, if supported;
- a note when input precision is ambiguous;
- no false claim that additional displayed digits imply additional measurement accuracy.

The NIST SI Guide's 0.1–1000 preference is a readability aid for unit-prefix selection, not a rule for truncating inputs or setting physical bounds. [R7]

## 6. Candidate policy architecture

Proposed versioned object (illustrative contract only; not an approved schema):

| Field | Purpose |
|---|---|
| profile_id | Stable educational domain profile identifier |
| profile_version | Immutable policy version |
| curriculum_scope | Grade band/curriculum and review provenance |
| capability_id | physics.linear_kinematics |
| quantity_rules | Per-field dimensions, unit, sign and domain limits |
| lexical_budget | Token and aggregate numeric-text budgets |
| representation_policy | Decimal parsing, float conversion and underflow/subnormal behavior |
| arithmetic_policy | Evaluation order, intermediate checks and oracle semantics |
| reporting_policy | Significant figures, uncertainty and notation |
| resource_budget | CPU/time/memory/output bounds |
| review_metadata | Domain reviewer, evidence sources, approval and expiry |

This policy should be consumed by the canonical capability contract/runtime. Do not maintain independent copies in QuestionRouter, PhysicsEngine, output validator and frontend.

### 6.1 Decision outcomes

A numeric request should resolve to one of these categories:
- ACCEPTED_IN_PROFILE — representation and domain checks pass.
- OUT_OF_EDUCATIONAL_PROFILE — representable, but outside declared course/problem scope; ask for clarification or offer an explicitly different profile.
- INVALID_QUANTITY — malformed, wrong dimension, prohibited sign or invalid model precondition.
- RESOURCE_LIMIT_EXCEEDED — lexical/aggregate computational budget exceeded.
- NUMERICALLY_UNSAFE — conversion, intermediate arithmetic, overflow, underflow or stability check fails.
- NEEDS_REVIEW — valid enough to inspect but result quality cannot be established under current evidence policy.

These are proposed internal outcomes. They must map to the canonical six learner release states in doc 40 and must not introduce a competing learner-visible release vocabulary.

## 7. Options and trade-offs

### Option A — One global hard range

- Simple to implement.
- Easy to explain.
- Incorrectly conflates different dimensions and educational profiles.
- Rejects legitimate advanced values and may still admit ill-conditioned calculations.
- **Decision:** reject.

### Option B — Finite-only binary64

- Minimal code and low overhead.
- Does not protect against huge lexical input, physically irrelevant values, precision loss or cancellation.
- **Decision:** reject as a complete D01 policy; retain finite checks as one invariant.

### Option C — Versioned educational profile + lexical budget + representation checks + result-quality checks

- Separates resource safety, physical meaning and numerical quality.
- Allows school-level and future advanced profiles without changing engine semantics.
- Requires profile ownership, review and a small policy engine.
- **Decision:** recommended target.

### Option D — Decimal for all calculations

- Preserves decimal semantics and offers configurable precision/traps.
- Changes handler types, performance, rounding and oracle behavior; does not remove need for physical limits or resource caps.
- **Decision:** do not adopt globally without capability-specific benchmark and semantics evidence.

## 8. Proposed acceptance matrix

No tests have been added or run. These are required future acceptance groups.

| Group | Cases | Expected property |
|---|---|---|
| Lexical budget | Very long coefficient; huge exponent digits; many numeric tokens | Reject before expensive conversion; no truncation |
| Decimal preservation | 1.2, 1.20, scientific notation, leading/trailing zeros | Preserve raw token and precision metadata |
| Representation | largest finite, overflow, smallest normal, subnormal, underflow-to-zero | Correct state; no silent corruption |
| Type safety | bool, null, string, NaN, Infinity, malformed JSON number | Reject at typed boundary |
| Physical domain | negative time, zero time, signed u/a, profile endpoints, outside-profile values | Apply field-specific rule and explicit axis semantics |
| Cancellation | u approximately -at; ut approximately -(1/2)at² | Detect ill-conditioning; absolute bound near zero |
| Intermediate range | large t², tiny t², large a*t, final sum near zero | Check intermediates; no clamp |
| Output precision | measured vs exact inputs, explicit uncertainty, ambiguous trailing zeros | Do not imply unsupported accuracy |
| Oracle agreement | binary-float Fraction oracle and decimal-lexeme reference | Keep semantic interpretations distinct |
| Resource | concurrent adversarial numeric requests | Enforce admission budget and bounded runtime |

Zero-false-accept gates remain required for malformed values, wrong dimensions, unapproved unit conversions, negative time, non-finite intermediates and fabricated verified status.

## 9. Owner decisions required to close D01

The owner/domain reviewer must decide:

1. Which curriculum and grade band does the first kinematics profile serve (e.g. Bangladesh secondary/HSC, or broader)?
2. Which exact problem classes are in scope: classroom word problems only, laboratory measurement exercises, or advanced/scientific examples too?
3. Should out-of-profile but physically possible values trigger clarification, or should the learner be allowed to explicitly switch to an advanced profile?
4. Is preservation of the raw decimal token mandatory in the first release?
5. Should explicit measurement uncertainty be supported in the first slice, or deferred while retaining the schema extension point?
6. Which reviewer approves per-field physical endpoints and their evidence?

These are not requests to choose arbitrary values. Numeric endpoints must be justified by the declared curriculum/problem envelope and independently reviewed.

## 10. Remaining evidence gaps

- Exact current Bangladesh NCTB Physics curriculum and grade scope have not been reconciled in this batch.
- The FBISE XI–XII reference is adjacent regional curriculum evidence, not a substitute for Bangladesh curriculum approval.
- No empirical distribution of realistic learner kinematics inputs has been collected.
- No target Python/Render runtime benchmark was executed.
- No numeric lexical/exponent threshold was selected.
- No exact profile endpoints were selected.
- No uncertainty-propagation implementation was tested.
- No independent oracle was run against repository handlers in this batch.
- No code or tests were changed.

## 11. Recommendation

Adopt Option C as the architecture direction:

1. Versioned, capability-specific educational profile.
2. Separate lexical and aggregate resource budgets.
3. Preserve raw numeric token when source evidence is available.
4. Parse decimal intent before one controlled conversion to handler representation.
5. Reject conversion overflow and nonzero-to-zero underflow; explicitly classify subnormal values.
6. Use per-field physical bounds with curriculum provenance, inclusive/exclusive semantics and reviewed endpoints.
7. Track operation-specific numerical stability and intermediate overflow/underflow.
8. Keep floating-point roundoff, measurement uncertainty and significant-figure reporting separate.
9. Keep all limits in one canonical policy consumed by router, runtime, validator and reporting—not duplicated constants.
10. Do not expose ORACLE_VERIFIED_WITHIN_SCOPE until the exact policy/version and independent evidence tuple pass.

**D01 status remains OPEN.** This batch supplies a defensible policy structure and evidence basis; it does not authorize numeric endpoints or implementation.

## 12. Next research sequence

Proceed in this order without implementing:
1. Retrieve and reconcile the current Bangladesh NCTB secondary/HSC Physics curriculum and identify the exact target grade band.
2. Build a sourced physical-example envelope for u, a and t from the selected curriculum/textbook/lab scope.
3. Design the decimal-token parser and resource-budget threat model, including exponent-bomb and JSON parser behavior.
4. Derive operation-specific error/conditioning bounds for the exact kinematics evaluation order.
5. Specify the owner decision record and request explicit approval only after the evidence package is complete.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.

# 69 — Educational Numeric Domain Profiles & Pre-Allocation Admission

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 66 — D01 numerical-domain and resource-bound research  
**Document ID:** MINDLOOM-KINEMATICS-NUMERIC-DOMAIN-069  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — evidence-backed policy proposal; no numeric owner limits approved  
**Parent documents:** 00, 09, 28, 40, 46, 55, 56, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Source inspected:** main/src/engines/physics_engine.py, blob SHA 532ac1668edc4c65babfef0f270a6125536a85d2  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

D01 cannot be safely resolved by selecting one global maximum absolute value or one global decimal exponent. The research establishes four distinct boundaries:

1. **Lexical/resource admission:** how many source characters, coefficient digits and exponent digits may be processed before arbitrary-precision parsing.
2. **Representational admission:** whether the selected execution representation can preserve the source value without silent overflow, underflow or precision loss.
3. **Domain/curriculum scope:** whether a value and its units belong to the capability's declared physical model and the learner's selected curriculum profile.
4. **Derived-result admission:** whether every intermediate and final expression can be evaluated, enclosed and serialized within the capability's numerical and resource budget.

These boundaries must not be collapsed into a single `abs(x) <= LIMIT` check.

**Critical curriculum finding:** the Bangladesh Class 9–10 corpus includes ordinary road-vehicle values and a deliberately idealized impact example with an acceleration magnitude of 11,250,000 m/s². A narrow “school numbers are always small” cap would reject a published exercise. Conversely, the 10 km/s constant-gravity example is explicitly used to demonstrate the model's physical limitation, not to authorize the constant-g model at arbitrary altitude. Numerical magnitude alone cannot determine model validity.

**Recommended direction:** keep D01 OPEN. Adopt a versioned, capability- and curriculum-specific profile; separate hard parser/resource budgets from physical/domain warnings; preserve the raw decimal token; perform exact preflight before Fraction/Decimal construction; and reject or route values whose representation loses nonzero information. Do not publish final numeric endpoints until the owner selects the curriculum scope and target-runtime measurements establish safe lexical/CPU/RSS budgets.

## 1. Research questions

This batch addresses:

- What ranges are actually evidenced by the Bangladesh school/HSC source corpus?
- Why is one global magnitude cap unsafe?
- Which limits are needed before arbitrary-precision parsing?
- What does Python 3.12 guarantee—and what does it not guarantee—about Decimal, Fraction, float and integer conversion?
- How should a request distinguish an unusual but valid idealized exercise from an unsupported physical model?
- What evidence is required before choosing numerical endpoints?

## 2. Source-grounded curriculum envelope

### 2.1 NCTB Class 9–10 Motion examples

The source-tagged corpus in doc 62 includes the following 1D constant-acceleration or idealized constant-deceleration cases:

| Fixture | Source quantity | Canonical SI value | Scope note |
|---|---:|---:|---|
| NCTB-01 | 60 km/h | 50/3 m/s | Road vehicle, from rest |
| NCTB-02 | 60 international mi/h | 26.8224 m/s | Five-minute stopping exercise; source approximation discrepancy |
| NCTB-03 | 1.5 km/s, stopping over 10 cm | 1500 m/s; -11,250,000 m/s² | Idealized impact/deceleration, not a general material model |
| NCTB-04 | 150 km/h upward | 125/3 m/s | Vertical motion; constant-g/no-drag assumptions |
| NCTB-05 | 10 km/s upward | 10,000 m/s | Explicit constant-g model-limit example; not an accepted constant-g operating envelope |
| NCTB-06 | 0–5 s and 0–25 m table | Derived a=2 m/s² | Graph/table-derived model |
| NCTB-07 | 0.05 m/s² for 400 s, then -5/7 m/s² for 28 s | Piecewise | Not one constant-acceleration interval |
| NCTB-08 | 0–10 s and 0–150 m table | Derived a=3 m/s² | Graph/table-derived model |

The examples show why a fixed “school-level” maximum for acceleration cannot be guessed from ordinary vehicle motion. The 11.25 million m/s² result is a consequence of the source's idealized stopping-distance problem. It does not imply that the current handler models impact material deformation, contact forces, shock waves or real stopping profiles.

### 2.2 Bangladesh Open University HSC examples

Doc 62 also records:
- projectile launch speed 40 m/s;
- aircraft horizontal speed 300 m/s at 5 km altitude;
- circular speed 50 km/h and radius 8 m;
- 45 rotations/minute and radius 40 cm;
- electron-orbit example with radius 5.2×10^-11 m and speed 2.20×10^6 m/s.

These examples belong to projectile, circular-motion and scientific-notation capabilities—not the current scalar 1D kinematics handler. They demonstrate that the wider Physics Engine needs multiple model-specific envelopes and cannot inherit a single kinematics range.

### 2.3 Evidence limitations

- The 2018 NCTB textbook copy is hosted outside the NCTB domain; OCR/page-image discrepancies are recorded in doc 62.
- The current Motion transcription is a secondary source, not an official page-image verification.
- The BOU PDF is an official Bangladesh Open University learning resource.
- The corpus is a candidate source corpus, not a gold test set; no fixture in it is promoted to production acceptance solely by appearing in a textbook.

Sources:
- NCTB Class 9–10 Motion, equations of motion: https://nctbboi.talukdaracademy.com.bd/book/class-9/physics-en/section-2/motion/lesson/equations-of-motion
- Bangladesh Open University HSC Physics 1st Paper, Unit 2: https://www.ebookbou.edu.bd/Books/Text/OS/HSC/hsc_1871/Unit-02.pdf
- Source-tagged corpus: architecture/62-bangladesh-source-tagged-kinematics-example-corpus.md

## 3. Why a global physical magnitude cap is unsound

### 3.1 Units change the meaning of a number

A value of 1000 is not interpretable without a dimension and unit. 1000 m/s, 1000 mm/s, 1000 s and 1000 m/s² are different quantities. NIST defines a quantity value as a number multiplied by a unit and emphasizes unambiguous quantity/unit expressions.

Therefore:
- apply bounds after dimension and unit normalization;
- keep the source unit and exact conversion factor;
- do not apply a bare-number cap before determining which field and dimension the number represents;
- do not let a model infer a unit silently.

Reference: NIST Guide to the SI, Chapter 7: https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-7-rules-and-style-conventions-expressing-values

### 3.2 A valid mathematical input may be outside the current physical model

Examples:
- high acceleration from an idealized stopping-distance exercise may be mathematically valid under a constant-a assumption;
- high altitude can invalidate constant-g assumptions;
- high speed can require relativistic treatment in a different model;
- circular motion cannot be represented by a one-dimensional scalar constant-a trajectory merely because its speed is finite.

The model router must classify assumptions and model scope separately from numeric admission.

### 3.3 Plausibility checks must not rewrite values

A domain profile may:
- accept;
- request clarification;
- warn that the value is unusual;
- route to a more suitable model;
- reject a value outside a documented capability scope.

It must never clamp, replace, normalize or silently reinterpret the learner's value to fit a preferred range.

## 4. Python 3.12 representation and parsing findings

### 4.1 Binary64 is not a domain policy

The declared repository runtime is Python 3.12.0. Python's float metadata exposes:
- significand precision;
- maximum finite value;
- minimum positive normal value;
- exponent limits;
- and the fact that the smallest positive subnormal is available separately through `math.ulp(0.0)`.

The normal binary64 model has 53 bits of significand precision. This is a representation property, not a promise that every computed result is accurate to 15–16 decimal digits. Cancellation, ill-conditioning, intermediate underflow and model error remain separate concerns.

References:
- Python 3.12 sys.float_info: https://docs.python.org/3.12/library/sys.html
- Python 3.12 math.ulp: https://docs.python.org/3.12/library/math.html
- NIST DLMF §3.1: https://dlmf.nist.gov/3.1

### 4.2 Decimal construction does not enforce the intended input budget

Python 3.12 Decimal accepts decimal strings, scientific notation and special values such as NaN/Infinity. Construction from a string preserves the supplied digits; context precision does not cap how many digits are stored in the Decimal object. Context exponent limits and precision govern arithmetic operations, not a safe public-input parser.

Consequences:
- do not rely on Decimal context precision as a token-length limit;
- reject NaN/Infinity at the lexical/domain boundary;
- inspect coefficient length and exponent before constructing large Decimal/Fraction values;
- configure arithmetic contexts explicitly and trap the signals relevant to the chosen policy.

Reference: https://docs.python.org/3.12/library/decimal.html

### 4.3 Fraction is exact, not automatically resource-safe

Python 3.12 Fraction accepts decimal/scientific-notation strings and creates exact rational values. This is useful for independent reference arithmetic, but exactness does not impose a resource ceiling.

For a decimal coefficient with d digits and base-10 exponent e:
- if e≥0, an unreduced numerator can have approximately d+e decimal digits;
- if e<0, an unreduced denominator can have approximately |e| decimal digits;
- a conservative binary bit-length preflight is proportional to (d+|e|)×log₂(10), before reduction.

For a fixed low-dimensional kinematics equation, arithmetic growth is structurally bounded after the input bit-length is bounded. Without a coefficient/exponent budget, however, the exact oracle can be forced to allocate enormous integers.

Reference: https://docs.python.org/3.12/library/fractions.html

### 4.4 Integer conversion protections are not a substitute for application limits

CPython 3.12 documents a default 4300-digit limit for certain non-power-of-two integer/string conversions, introduced to mitigate denial-of-service risk. The documentation explains that large decimal integer conversion is not linear-time and gives a 500,000-digit example taking over a second on a fast CPU.

This global interpreter setting:
- is not a domain policy;
- does not define the maximum accepted numeric exponent;
- does not bound Decimal string construction;
- can be configured globally;
- does not protect every parsing or arithmetic path.

MindLoom must use a small explicit per-request budget before parser construction and must not increase the interpreter's global limit to accommodate arbitrary learner input.

Reference: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation

## 5. Proposed four-layer numeric admission pipeline

### Layer A — Transport and source-text budget

Before tokenization:
- enforce route-specific raw request-body byte limits;
- enforce question-text character/byte limits;
- reject malformed Unicode and excessive token count;
- do not assume a character limit is the same as a UTF-8 byte limit;
- preserve the original source text only according to the approved privacy/retention policy.

This layer protects API parsing and request memory. It does not establish physical validity.

### Layer B — Numeric lexeme preflight

Before Decimal, Fraction or big-integer construction:
- scan a bounded token grammar;
- cap raw token bytes/characters;
- count coefficient digits;
- count exponent digits before converting the exponent to an integer;
- cap absolute exponent according to an approved parser budget;
- reject non-finite spellings, malformed grouping and ambiguous tokenization;
- preserve the exact raw lexeme and source span;
- record locale and normalization version.

The exponent's sign and magnitude must be classified before constructing 10^|e| or a large denominator.

### Layer C — Exact value and domain admission

After lexical preflight:
- construct the exact decimal/rational value;
- bind the token to a semantic field;
- resolve and validate the unit/dimension;
- normalize with exact rational conversion factors;
- apply the selected versioned capability/curriculum profile;
- distinguish exact zero, explicit signed zero, nonzero-to-zero conversion, subnormal and out-of-profile values;
- never infer a missing sign, unit or direction.

A value outside a profile may be clarified, warned, routed or rejected according to policy. It must not be clamped.

### Layer D — Derived numerical and resource admission

Before returning a result:
- estimate/check exact integer bit lengths and arithmetic work;
- evaluate the exact reference within its bounded budget;
- evaluate the selected fast path only under certified preconditions;
- detect intermediate overflow, underflow, subnormal and cancellation;
- compute operation-specific absolute error bounds;
- classify sign/reversal from exact or certified intervals, not rounded float sign;
- enforce output-byte and serialization budgets;
- return NEEDS_REVIEW/BLOCKED when a proof or resource budget is exhausted.

## 6. Versioned profile model

A single numeric policy should not be hard-coded in the handler. Candidate profile structure:

| Field | Purpose |
|---|---|
| profile_id | Stable identifier, e.g. KINEMATICS_1D_NCTB_9_10_V1 |
| profile_version | Immutable policy revision |
| capability_id | Namespaced capability, not a topic/chapter engine |
| curriculum/source IDs | Source and edition that justify pedagogical scope |
| allowed_dimensions | Expected dimensions for each semantic field |
| unit_registry_version | Exact unit aliases and conversion factors |
| field_semantics | Meaning and sign/zero rules for each input |
| physical_scope | Model assumptions and known exclusions |
| value_bounds | Optional per-field domain bounds, with source and rationale |
| warning_thresholds | Non-blocking educational plausibility warnings |
| token_budget | Raw bytes, coefficient digits, exponent digits and exponent magnitude |
| exact_arithmetic_budget | Maximum numerator/denominator bit lengths and operation budget |
| float_policy | Allowed representation path and underflow/overflow behavior |
| derived_bounds | Output magnitude/interval and serialization constraints |
| rounding_policy_id | Presentation policy, separate from calculation |
| effective_from / retired_at | Version lifecycle |
| approval_evidence | Owner, teacher/domain reviewer and benchmark references |

No value_bounds or token_budget endpoint is approved by this document.

## 7. Proposed profile separation

### P1 — Exact problem-statement profile

Use when the exercise states values without measurement uncertainty and expects an idealized mathematical calculation.

- Treat values as exact by problem-statement convention, not as measured physical truth.
- Preserve exact decimal lexemes and exact unit conversions.
- Do not invent uncertainty intervals.
- Apply the capability's explicit model assumptions.

### P2 — Curriculum source-reproduction profile

Use only when a learner asks to reproduce a specific textbook worked solution.

- Retain the source edition/page and source constants.
- Reproduce the stated intermediate rounding only as a separately labelled path.
- Preserve the exact reference result beside it.
- Never silently treat a textbook approximation as an exact SI definition.

### P3 — Measurement interval profile

Use when the problem supplies ± bounds or the selected curriculum task is explicitly about measurement error.

- Represent input uncertainty as bounded intervals.
- Propagate conservative outer bounds.
- Label correlation as unmodeled when only marginal intervals are known.
- Do not convert standard uncertainty into a hard interval without an explicit coverage assumption.

### P4 — Advanced scientific profile

Potential future profile for covariance, distributions, variable acceleration, relativistic effects, impact/contact models and ODEs.

- Not enabled by this 1D first slice.
- Requires domain-specific equations, independent verification and isolated resource measurements.
- Must not silently widen the first-slice profile.

## 8. D01 decision options and recommendation

| Option | Description | Assessment |
|---|---|---|
| A | One global absolute numeric maximum for all fields | Reject: unit- and capability-blind |
| B | One broad binary64 finite range | Reject: representability is not domain validity; still misses underflow/cancellation |
| C | One narrow “school values” range | Reject: rejects the NCTB idealized 1.5 km/s / 10 cm example |
| D | Versioned per-field capability/curriculum profile plus separate lexical/resource budgets | Recommended |
| E | No input bounds; rely on finite checks | Reject: confirmed underflow and arbitrary-precision resource risks |

**Recommendation D:** adopt separate limits for transport, lexeme complexity, semantic domain and derived computation. Allow an unusual but source-supported idealization when the selected model explicitly supports it; warn or route when the model assumptions fail. Do not approve actual endpoints until the owner selects the first-slice curriculum and a target-runtime benchmark establishes safe resource limits.

## 9. Numeric parameters that remain UNKNOWN

The following must not be guessed:

- maximum token bytes/characters;
- maximum coefficient digits;
- maximum exponent digits;
- maximum absolute decimal exponent;
- maximum exact numerator/denominator bit length;
- maximum per-field velocity, acceleration and time;
- maximum derived displacement and final velocity;
- minimum positive time;
- fast-path representability envelope;
- maximum oracle CPU time and memory;
- maximum result JSON bytes.

Evidence required:
1. owner-approved first-slice curriculum and source edition;
2. page-image verification of candidate textbook fixtures;
3. reviewed domain policy for each physical field and model assumption;
4. exact parser/reference implementation prototype;
5. adversarial token and arithmetic tests;
6. Python 3.12 target-runtime CPU/RSS measurements;
7. concurrency and cancellation measurements on the actual deployment image;
8. independent Physics reviewer sign-off;
9. explicit owner approval of learner-facing warnings/clarifications.

## 10. Required adversarial acceptance matrix

Future tests must include at least:

- shortest accepted integer and decimal;
- leading decimal, trailing decimal, trailing zeros and scientific notation;
- Bengali and Latin digits with locale-correct grouping;
- maximum coefficient digits at limit−1, limit, limit+1;
- exponent digit count and absolute exponent at limit−1, limit, limit+1;
- exponent with leading zeros and signed exponent;
- NaN, Infinity, signed Infinity and malformed exponent;
- exact zero, explicit -0, nonzero positive/negative token that underflows float;
- maximum finite normal, minimum normal, subnormal and minimum subnormal float;
- exact result outside float range but inside bounded exact arithmetic;
- input values within binary64 range whose intermediate product underflows or overflows;
- cancellation where rounded float sign differs or is indeterminate;
- NCTB-03 high-acceleration idealized example;
- NCTB-05 model-limit example, which must not be accepted as verified by constant-g;
- unsupported units, dimension mismatch and ambiguous sign/direction;
- oversized exact numerator/denominator rejected before allocation;
- result within mathematical range but over output-byte budget;
- same request under different profile versions, with evidence invalidation.

The test suite must assert rejection happens before expensive construction/allocation where the policy requires it. A test that only observes a final ValueError is insufficient.

## 11. Contradictions and corrections to prior design language

1. “School-level values are small” is not a valid bound rationale; doc 62 contains a counterexample.
2. “Finite float” is not equivalent to “safe numeric input”; docs 55 and 68 demonstrate underflow-to-zero and intermediate underflow.
3. Decimal context precision does not limit input coefficient storage; lexical preflight must occur before Decimal construction.
4. Fraction exactness does not imply bounded CPU/memory; coefficient/exponent/bit-length budgets are required.
5. Binary64 max/min values are representation limits, not educational or physical validity limits.
6. A domain warning must not be implemented as silent clamping.
7. A textbook's stated approximation and the canonical SI conversion must remain separate evidence paths.

## 12. Batch exit gate

Batch 66 is complete as a research/documentation pass only when:
- the source corpus and Python 3.12 parser semantics are documented;
- the four-layer admission model is explicit;
- no unsupported numeric endpoint is invented;
- the unresolved owner decisions and benchmark dependencies are traceable.

This document meets that research-documentation gate. It does **not** approve D01, a production numeric profile, an implementation, or a release.

## 13. References

1. Python 3.12 `sys.float_info`: https://docs.python.org/3.12/library/sys.html
2. Python 3.12 `math.ulp`: https://docs.python.org/3.12/library/math.html
3. Python 3.12 `decimal`: https://docs.python.org/3.12/library/decimal.html
4. Python 3.12 `fractions`: https://docs.python.org/3.12/library/fractions.html
5. Python 3.12 integer/string conversion limit: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation
6. NIST DLMF §3.1, arithmetic and error measures: https://dlmf.nist.gov/3.1
7. NIST Guide to the SI, Chapter 7: https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-7-rules-and-style-conventions-expressing-values
8. NCTB Class 9–10 Motion, equations of motion: https://nctbboi.talukdaracademy.com.bd/book/class-9/physics-en/section-2/motion/lesson/equations-of-motion
9. Bangladesh Open University, HSC Physics 1st Paper, Unit 2: https://www.ebookbou.edu.bd/Books/Text/OS/HSC/hsc_1871/Unit-02.pdf
10. MindLoom doc 62, Bangladesh source-tagged kinematics example corpus.

---

**Final status:** IN_RESEARCH / DRAFT. D01 remains OPEN. No numeric limits are owner-approved. No application code, tests, dependencies, database, merge or deployment changed.

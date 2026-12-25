# 70 — Numeric Lexeme Preflight, Exact-Parse Complexity & Allocation Guards

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 67 — pre-allocation parser and arbitrary-precision resource safety  
**Document ID:** MINDLOOM-NUMERIC-PREFLIGHT-070  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — parser algorithm and complexity contract; limits not benchmark-approved  
**Parent documents:** 00, 40, 46, 55, 56, 58, 59, 60, 63, 68, 69  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Source inspected:** CPython 3.12 Lib/fractions.py, blob SHA e3a8bbcfb3ea5e016b218a69487983b97250433d; CPython 3.12 Doc/library/decimal.rst, blob SHA 654451f7f277340b6dabf11f1f1cd65783f23dbb  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Batch 66 established that arbitrary-precision input needs a resource budget before exact parsing. This batch follows the actual CPython 3.12 implementation path and defines a preflight algorithm.

**Confirmed implementation hazard:** CPython 3.12 `Fraction(string)` parses a decimal/scientific token and, for an exponent, executes an integer conversion followed by a power-of-ten construction:
- parse coefficient with `int(...)`;
- parse exponent with `int(...)`;
- multiply the numerator by `10**exp` for positive exponents;
- multiply the denominator by `10**(-exp)` for negative exponents;
- normalize the resulting rational.

Therefore a token such as `1e1000000000` is not safe merely because its text is short. It can request an enormous integer allocation after parsing. A token with an extremely long coefficient can also consume CPU during integer conversion.

**Confirmed security context:** CPython's integer/string conversion limit exists because non-power-of-two decimal conversions can have superlinear/quadratic cost. The documented CVE-2020-10735 examples report 50 ms for 100,000 digits and 5 seconds for 1,000,000 digits on a fast CPU. That protection is global and incomplete as a product-specific admission policy.

**Recommended direction:** never call `Fraction(untrusted_numeric_string)` directly. Run a bounded, linear lexical scanner first; compare exponent digits against a configured ceiling without converting an unbounded exponent to int; estimate numerator/denominator bit lengths before constructing powers of ten; then build exact integers only after the request passes all budgets. Keep output formatting under a separate bound.

No numeric budget values are approved here. They require measured target-runtime evidence.

## 1. CPython 3.12 source audit

### 1.1 Fraction string parser

Inspected:
- Repository: https://github.com/python/cpython
- Ref: `3.12`
- File: `Lib/fractions.py`
- Blob SHA: `e3a8bbcfb3ea5e016b218a69487983b97250433d`

The source defines a regular expression that accepts:
- optional sign;
- integer coefficient;
- optional rational slash denominator;
- or decimal fraction;
- optional E/e exponent;
- optional surrounding whitespace and underscores.

The string constructor then:
1. matches the complete string;
2. converts the numerator coefficient using `int()`;
3. converts an optional denominator using `int()`;
4. creates `10**len(decimal_digits)` for fractional scaling;
5. parses the exponent using `int()`;
6. constructs `10**exp` or `10**(-exp)`;
7. multiplies numerator or denominator;
8. normalizes the rational.

This is a concrete source-level reason to preflight before using Fraction's string constructor.

### 1.2 Why the exponent is the critical allocation trigger

The exponent token itself can be short while its numeric value is enormous:
- `1e1000000` has a small source string but asks for a million decimal zero places in the numerator representation;
- `1e-1000000` asks for a denominator containing a million decimal zero places before reduction;
- a 1000-digit exponent is not a 1000-digit value; its magnitude can be vastly larger.

A limit on the number of exponent characters is necessary but not sufficient. The exponent's magnitude must be compared with a configured maximum before evaluating `10**abs(exp)`.

### 1.3 Decimal constructor has a different allocation profile

CPython 3.12 documentation/source establishes:
- Decimal stores sign, coefficient digits and exponent;
- construction from a string preserves input digits;
- context precision does not limit the number of digits stored in the constructed Decimal;
- the C implementation has internal representational limits and may raise InvalidOperation for extreme exponent input;
- the Decimal context governs arithmetic precision, exponent range and signals, not a complete public-input byte/digit budget.

Decimal may avoid Fraction's immediate expansion into a huge power-of-ten integer, but it is not an admission policy. It still accepts a large coefficient into memory, and later arithmetic/formatting can consume substantial resources.

Sources:
- CPython 3.12 `Lib/fractions.py`: https://github.com/python/cpython/blob/3.12/Lib/fractions.py
- CPython 3.12 Decimal documentation: https://docs.python.org/3.12/library/decimal.html
- CPython 3.12 Decimal implementation wrapper: https://github.com/python/cpython/blob/3.12/Lib/decimal.py

## 2. Integer conversion denial-of-service evidence

### 2.1 CVE-2020-10735

The CVE record documents a Python availability flaw caused by high-complexity decimal integer/string conversion. It reports:
- about 50 ms for 100,000 decimal digits;
- about 5 seconds for 1,000,000 decimal digits;
- binary-base conversions and float/Decimal parsing are not affected by that specific conversion issue.

The Python documentation explains that CPython uses a global digit limit for non-power-of-two conversions and that the default is 4300 digits (with a configurable minimum of 640, or 0 to disable the limit).

Important distinction:
- the CVE concerns integer/string conversion;
- it does not prove Decimal parsing has the same quadratic complexity;
- it does prove that unbounded numeric-token size is a real availability risk;
- the built-in global limit does not cap exponent magnitude or Fraction's subsequent power-of-ten allocation.

References:
- CVE record: https://www.cve.org/CVERecord?id=CVE-2020-10735
- Python 3.12 documentation: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation
- CPython FAQ: https://github.com/python/cpython/issues/96834

### 2.2 Why MindLoom must not rely on the global setting

The interpreter setting:
- is process-wide rather than a capability-specific contract;
- can be disabled or changed by runtime configuration;
- does not impose a maximum exponent magnitude;
- does not cap Decimal coefficient storage;
- does not bound exact Fraction arithmetic after integer conversion;
- does not control output serialization or formatting.

MindLoom must use explicit per-request and per-capability budgets, while leaving the interpreter's security default intact.

Do not set `PYTHONINTMAXSTRDIGITS=0` or call `sys.set_int_max_str_digits(0)` to make large educational values parse.

## 3. Safe lexical preflight algorithm

The scanner must be linear in the already-bounded token length and must not allocate big integers while examining the exponent.

### 3.1 Input stages

1. Validate UTF-8 decoding and raw token byte count.
2. Apply locale-specific digit and separator recognition.
3. Normalize only approved digit glyphs/signs/decimal separators into a canonical ASCII token while preserving the original lexeme.
4. Scan with a deterministic finite-state machine.
5. Count coefficient digits, fractional digits, exponent digits and total token bytes.
6. Compare exponent magnitude using saturating bounded accumulation.
7. Estimate exact numerator/denominator bit lengths.
8. Compare estimates with the selected capability's exact-arithmetic budget.
9. Only then construct coefficient integers and powers of ten.

A general-purpose regex may be used after the token is already length-bounded, but a hand-written finite-state scanner is preferred for predictable behavior and precise error locations. Do not use a backtracking expression over unbounded learner text.

### 3.2 Candidate grammar after locale normalization

```text
number := sign? significand exponent?
sign := "+" | "-"
significand := digits ("." digits?)? | "." digits
exponent := ("e" | "E") sign? digits
digits := digit+
```

Grouping separators are handled before this grammar and only when they satisfy the active locale's grouping rules. A grouping comma must not be accepted as a decimal separator merely because a comma appears in the input.

Special values (NaN, sNaN, Infinity, Inf), complex values, fractions with slash syntax, and programming-language literals are not accepted in the first-slice physical quantity grammar unless a separate capability contract explicitly enables them.

### 3.3 Saturating exponent comparison

Do not call `int(exponent_text)` before checking its length and magnitude.

For configured maximum exponent magnitude E_max:
- parse the optional exponent sign;
- process digits one at a time;
- maintain accumulator q only while q ≤ E_max;
- before q = 10q + digit, check whether q > floor((E_max - digit)/10);
- if the check would exceed E_max, mark EXPONENT_OUT_OF_BUDGET and stop numeric conversion;
- leading zeros do not increase magnitude but still count toward exponent-digit and token-length limits;
- preserve the original exponent lexeme for diagnostics.

This avoids constructing an unbounded Python integer just to discover that the exponent is too large.

### 3.4 Coefficient and decimal scale

After scanning:
- coefficient C is the integer formed from all significand digits;
- f is the number of digits after the decimal separator;
- e is the signed exponent, already proven within E_max;
- effective decimal scale is k = e − f;
- exact value is sign × C × 10^k.

If C=0, the exact value is zero, but the token must still pass byte/digit/exponent lexical budgets. A zero token with a huge exponent must not bypass parser resource limits.

## 4. Pre-allocation bit-length estimates

Let d be the number of coefficient digits and k=e−f.

Use the conservative rational bound:

[
log_2(10) < 3.322
]

A conservative upper estimate for a d-digit nonnegative coefficient is:

[
B_C le lceil 3.322d ceil
]

For k≥0:
- numerator = C×10^k;
- denominator = 1;
- estimated numerator bit length ≤ lceil 3.322(d+k) ceil + 1.

For k<0:
- numerator = C;
- denominator = 10^{-k};
- estimated numerator bit length ≤ lceil 3.322d ceil;
- estimated denominator bit length ≤ lceil 3.322(-k) ceil + 1.

These are conservative admission estimates, not exact post-reduction sizes. GCD normalization may shrink the fraction but must not be assumed to do so when calculating the pre-allocation budget.

The implementation should use integer-only conservative arithmetic for the estimate, e.g. a rational upper approximation to log₂(10), rather than a floating-point logarithm at a security boundary.

## 5. Arithmetic DAG budget after parsing

Bounding each input token is necessary but not sufficient. The capability must also bound derived numerator/denominator growth.

For exact rational operands x=n₁/d₁ and y=n₂/d₂:
- multiplication forms n₁n₂ and d₁d₂ before reduction;
- addition forms n₁d₂+n₂d₁ over d₁d₂ before reduction;
- division forms n₁d₂ over d₁n₂ and must reject a zero divisor.

Before each multiplication, addition or division:
- estimate product bit length from operand bit lengths;
- estimate addition growth as at most one bit above the larger aligned operand;
- reject before allocation if the operation would exceed the configured budget;
- keep denominators positive and normalize only after the operation has passed the budget check;
- count arithmetic operations and total intermediate bytes across the entire expression DAG.

For the current three-input kinematics kernel, the formulas have fixed low-degree structure:
- v = u + aT;
- s = uT + ½aT²;
- average velocity = s/T for T>0.

This makes a static operation-DAG budget possible. It does not mean arbitrary Fraction inputs are safe. Each operand's maximum bit length and every intermediate product/sum must be bounded.

For interval/path-distance extensions, include:
- endpoint candidates;
- stationary-point numerator/denominator operations;
- squared membership comparisons;
- integer-square-root input sizes;
- rational enclosure precision;
- number of candidates evaluated.

Do not reuse the nominal kinematics budget for the more complex interval/path-distance algorithms without a separate operation inventory.

## 6. Output formatting and serialization are separate attack surfaces

A bounded exact calculation can still produce an unsafe response if the system formats a huge integer or fraction as decimal text.

Required controls:
- cap result significant digits and display characters independently from exact internal precision;
- never call unbounded `str(big_integer)`, `repr(Fraction)` or equivalent on untrusted-size values;
- apply the approved rounding/display policy only after exact verification;
- preserve the exact result as bounded structured evidence or a content-addressed artifact if it exceeds inline response size;
- enforce JSON response bytes before persistence and before sending to the learner;
- ensure error messages do not echo arbitrarily long raw tokens.

The Python integer-string conversion limit can also affect logging, debugging, exception formatting and telemetry. Do not put raw huge integers or tokens into logs.

## 7. Error taxonomy

Candidate stable error codes:

| Code | Meaning | Required handling |
|---|---|---|
| NUMERIC_TOKEN_TOO_LONG | Raw token exceeds byte/character budget | Reject before scanner allocation |
| NUMERIC_COEFFICIENT_TOO_LONG | Coefficient digit count exceeds budget | Reject before int/Decimal/Fraction construction |
| NUMERIC_EXPONENT_TOO_LONG | Exponent digit count exceeds budget | Reject before exponent conversion |
| NUMERIC_EXPONENT_OUT_OF_BUDGET | Exponent magnitude exceeds policy | Clarify or reject; never evaluate 10**exp |
| NUMERIC_SYNTAX_INVALID | Token grammar invalid | Ask learner to restate |
| NUMERIC_NONFINITE_NOT_ALLOWED | NaN/Infinity token | Reject |
| NUMERIC_EXACT_BITS_OUT_OF_BUDGET | Estimated numerator/denominator too large | Reject before exact allocation |
| NUMERIC_OPERATION_BUDGET_EXCEEDED | Intermediate arithmetic estimate too large | BLOCKED / bounded fallback |
| NUMERIC_FLOAT_OVERFLOW | Exact result cannot be represented by selected float path | Exact output path or NEEDS_REVIEW |
| NUMERIC_FLOAT_UNDERFLOW | Nonzero exact input/result rounds to zero | Never treat as exact zero |
| NUMERIC_SUBNORMAL_RESULT | Nonzero subnormal result | Preserve state and use absolute error bound |
| NUMERIC_OUTPUT_TOO_LARGE | Display/JSON bytes exceed budget | Bounded display or artifact |
| NUMERIC_PROFILE_OUT_OF_SCOPE | Value outside selected curriculum/domain profile | Warn, clarify, route or reject by profile |

Error codes must not expose implementation details or raw sensitive input.

## 8. Required pre-allocation test matrix

These are future tests, not executed tests.

### Token grammar and locale
- integer, decimal, leading decimal, trailing decimal;
- trailing zeros preserved;
- positive/negative signs and Unicode minus;
- Bengali and Latin digits;
- valid Bangladesh 3+2 grouping and invalid group placement;
- decimal separator and grouping separator ambiguity;
- scientific notation with positive/negative exponent;
- exponent with leading zeros;
- malformed exponent, repeated decimal points and unsupported symbols;
- NaN, sNaN, Infinity and Inf rejected.

### Budget boundaries
For every configurable budget, test limit−1, limit, limit+1:
- raw UTF-8 bytes;
- coefficient digits;
- exponent digits;
- exponent magnitude;
- numerator bits;
- denominator bits;
- total intermediate bits;
- operation count;
- output bytes.

### Allocation-order assertions
- `1e1000000000` rejected before constructing a power of ten;
- `1e-1000000000` rejected before constructing a denominator;
- a huge coefficient rejected before `int()`;
- a huge exponent with few digits rejected by magnitude comparison;
- a huge exponent with many leading zeros rejected by token/exponent digit budget;
- exact zero with huge exponent still rejected by lexical budget;
- values within the parser budget but beyond the float range are classified without silent conversion;
- no raw token is interpolated into an unbounded exception/log message.

Tests must verify the stage at which rejection occurs. Merely asserting that a MemoryError/ValueError eventually appears is not acceptable.

## 9. Resource model and concurrency

Per-request limits do not automatically establish process safety.

The capacity model must account for:
- maximum concurrent exact-parse requests;
- maximum live numerator/denominator bytes per request;
- temporary copies during normalization and conversion;
- GCD and multiplication workspace;
- output serialization copies;
- queued work and cancellation;
- process RSS headroom for the rest of the API.

A first-order upper bound is:

[
M_{process} ge M_{baseline} + C 	imes M_{request,max} + M_{shared} + M_{safety}
]

where C is the maximum concurrent parser/exact-arithmetic jobs, not the total number of HTTP connections. This is a planning equation, not a measured memory guarantee.

The exact-arithmetic path should have a small admission concurrency limit independent of ordinary cheap float calculations. If the queue is full, return bounded backpressure rather than allowing unbounded waiting requests.

No concurrency or memory numbers are approved until measured on the actual Python 3.12 deployment image.

## 10. Recommended implementation contract (not authorized for implementation)

1. Preserve the original source lexeme and span.
2. Apply locale normalization with a versioned deterministic scanner.
3. Enforce raw byte, token count and token length before scanning.
4. Count coefficient/exponent digits without big-integer conversion.
5. Compare exponent magnitude using bounded accumulation.
6. Estimate exact numerator/denominator bit lengths with integer-only conservative arithmetic.
7. Bind token IDs to semantic fields and validated units.
8. Build exact rationals only after the profile and arithmetic budget admit them.
9. Bound every operation in the capability expression DAG before allocation.
10. Convert to float only through a classified exact-to-float boundary that detects overflow, subnormal and nonzero-to-zero underflow.
11. Keep exact evidence separate from rounded learner display.
12. Bound formatting, logging, JSON serialization and persistence.
13. Measure concurrency/RSS/CPU on the actual target runtime before approving numeric budget values.

## 11. Batch exit gate

This research pass establishes:
- the concrete CPython 3.12 Fraction allocation path;
- why exponent magnitude matters independently of token length;
- why Decimal context precision is not an input digit cap;
- a bounded preflight algorithm;
- conservative bit-length estimates;
- arithmetic-DAG and output-formatting controls;
- a test matrix that checks rejection before allocation.

It does **not** establish final numerical budget values, production parser readiness, a benchmark result, or owner approval.

## 12. References

1. CPython 3.12 `Lib/fractions.py`: https://github.com/python/cpython/blob/3.12/Lib/fractions.py
2. CPython 3.12 `decimal` docs: https://docs.python.org/3.12/library/decimal.html
3. CPython 3.12 integer/string conversion limit: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation
4. CVE-2020-10735: https://www.cve.org/CVERecord?id=CVE-2020-10735
5. CPython CVE FAQ: https://github.com/python/cpython/issues/96834
6. NIST DLMF §3.1: https://dlmf.nist.gov/3.1
7. Python 3.12 `Fraction` docs: https://docs.python.org/3.12/library/fractions.html

---

**Final status:** IN_RESEARCH / DRAFT. No parser limits are approved. No implementation, tests, dependencies, database, merge or deployment changed.

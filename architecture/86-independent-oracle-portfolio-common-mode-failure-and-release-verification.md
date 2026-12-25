# 86 — Independent Oracle Portfolio, Common-Mode Failure & Release Verification

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 83 — independent verification architecture for scientific calculations  
**Document ID:** MINDLOOM-INDEPENDENT-ORACLE-PORTFOLIO-086  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — oracle policy proposed; D22 OPEN  
**Parent documents:** 00, 40, 46, 55, 58, 73, 75, 81, 85  
**Repository:** boni321th-cyber/MindLoom-user  
**Inspected branch:** main  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The current Physics output validator is an internal consistency check, not an independent oracle:
- it receives the same model-created payload as the handler;
- converts the same values to float;
- repeats the same formulas;
- compares with math.isclose;
- returns ready_with_checks and display_allowed=true;
- explicitly records independent_truth_verification=false.

This cannot detect:
- a source number assigned to the wrong field;
- a wrong unit interpreted as SI;
- a shared formula/sign error;
- a shared float conversion error;
- an incorrect model assumption;
- a wrong lesson claim that is not linked to the verified result.

**Recommendation:** define independent verification as a portfolio of separate evidence dimensions, not one boolean check.

For the narrow rational forward-kinematics capability:
- primary calculation uses exact rational values;
- independent verifier uses separately implemented algebraic invariants and cross-multiplication;
- a second test oracle uses SymPy exact symbolic/rational arithmetic where available;
- directed Decimal intervals provide a distinct arithmetic implementation for display/rounding cross-checks;
- source binding and unit conversion are verified separately from arithmetic;
- lesson claims must reference canonical computation IDs.

The production path can remain standard-library-only. Optional symbolic libraries are for offline tests/research only unless a measured production requirement justifies them.

New owner decision D22 is proposed.

## 1. Current common-mode verification gap

Main source:
- PhysicsEngine SHA: 532ac1668edc4c65babfef0f270a6125536a85d2;
- OutputValidator SHA: 8801dbb55406bb51b5f92f52933346db778960a6.

Current path:
1. QuestionRouter creates engine_payload.
2. PhysicsEngine converts payload fields to float and computes:
   - v = u + a*t;
   - s = u*t + 0.5*a*t*t.
3. OutputValidator converts the same payload fields to float.
4. OutputValidator repeats the same formulas.
5. math.isclose uses rel_tol=1e-9 and abs_tol=1e-9.
6. result can be ready_with_checks with display_allowed=true.
7. independent_truth_verification is false.

A validator that repeats the exact same expression and consumes the same potentially misbound input does not provide independent truth evidence.

The current check is useful for detecting some output corruption, but its assurance must be named accurately: INTERNAL_CROSS_CHECK, not ORACLE_VERIFIED.

## 2. Verification dimensions

A verified calculation requires distinct evidence for:

| Dimension | Question answered | Independent evidence |
|---|---|---|
| Source binding | Did this value come from the correct original text span and semantic field? | QuantityEvidence + reviewed binding rule |
| Unit conversion | Was the exact source quantity converted to the correct canonical unit? | Versioned rational conversion receipt + independent round-trip/dimension check |
| Structural schema | Are all fields typed and within allowed shapes? | CapabilityContract schema validator |
| Semantic type | Are scalar/vector, sign, axis and frame meanings compatible? | Domain type checker |
| Model validity | Does the problem satisfy the declared constant-acceleration assumptions? | Explicit assumptions and unsupported-case checks |
| Arithmetic | Are the derived values mathematically correct? | Separate exact oracle/invariants |
| Output consistency | Do all result fields and equations agree? | Independent algebraic consistency checks |
| Lesson claim linkage | Does every numerical teaching claim reference the canonical result? | Claim-evidence audit |
| Resource validity | Did the calculation stay within measured CPU/RSS/bit/output budgets? | Runtime budget evidence |
| Freshness | Do schema, parser, unit registry and oracle versions match? | Version/hash checks |

No single dimension can substitute for another.

## 3. Forward kinematics exact primary result

For exact rational inputs u, a, t:

[
v=u+at
]

[
s=ut+rac12at^2
]

For t>0:

[
ar v=s/t
]

The primary engine should operate on exact rational Quantity values, not binary64 floats, for this narrow capability.

The exact result is constructed from source decimal lexemes and exact unit factors. Display formatting happens later through the approved rounding/interval contract.

## 4. Independent algebraic oracle

The verifier must not import or call the primary handler's calculation function.

### 4.1 Independent displacement identity

Given exact u, a, t and primary final velocity v:

[
s_1=rac{(u+v)t}{2}
]

This is the trapezoidal integral of the linear velocity function. It is a different computational expression from the primary (ut+rac12at^2).

### 4.2 Velocity-displacement invariant

For constant acceleration:

[
v^2-u^2=2as
]

For a≠0, an independent expected displacement can be obtained as:

[
s_2=rac{v^2-u^2}{2a}
]

This is a separate algebraic identity. For a=0, use the exact limit (s=ut); do not divide by zero.

### 4.3 Average-velocity invariant

For t>0:

[
rac{s}{t}=rac{u+v}{2}
]

At t=0:
- s must be zero;
- v must equal u;
- average velocity is undefined, not zero.

### 4.4 Exact integer cross-multiplication

All rational equalities can be checked without float tolerance.

For example, if (s=n_s/d_s), verify:

[
2d_s s = 2n_s
]

More usefully, construct the residual as an exact rational and require numerator zero after reduction. A separate low-level verifier can cross-multiply bounded integer numerators/denominators to avoid calling the primary Fraction helper.

The exact formulas and residuals must be stored in the verification evidence.

## 5. Avoiding common-mode failures

Separate implementations are not automatically independent if they share:
- the same input parser;
- the same unit factor table;
- the same field mapping;
- the same helper function;
- the same formula expression;
- the same rounding code.

Mitigations:
1. Source binding is verified from original token spans, not model payload values.
2. Unit conversion has a separate dimension/factor receipt and inverse round-trip check.
3. Primary and oracle implementations live in separate modules and do not import each other's calculation helpers.
4. Oracle formulas use a different algebraic path.
5. Tests include an optional independent symbolic oracle.
6. Exact rational residuals replace arbitrary float tolerances.
7. A mutation test deliberately changes one formula/sign and proves the oracle detects it.
8. A payload mutation test swaps u/a/t while preserving all numeric tokens and proves source-binding validation rejects it.
9. A unit mutation test changes km/h to m/s and proves dimension/value validation detects it.
10. Lesson-claim validation consumes canonical computation IDs, not prose-only numbers.

No software-only oracle can prove that the learner's intended meaning was understood if source semantics are ambiguous. That requires deterministic source evidence or clarification.

## 6. Test-only external/reference oracle options

### 6.1 SymPy exact rational/symbolic oracle

Use only in the offline test/evaluation environment if available:
- construct exact Rational inputs;
- symbolically derive the forward result;
- verify the independent invariants;
- test algebraic roots for future any-three solver cases.

Do not add a production import solely for the forward kinematics capability. SymPy can be heavy and is not required for this degree-2 standard-library design.

### 6.2 Decimal directed-interval oracle

A separate Decimal implementation can:
- parse original decimal lexemes;
- use explicit precision and rounding modes;
- calculate lower/upper enclosures;
- cross-check the exact rational result's display interval.

Decimal is not exact for every rational unit factor (e.g. recurring 1/18), so it must return an interval, not claim an exact rational.

### 6.3 Metamorphic/property invariants

Useful independent properties:
- t=0 ⇒ v=u and s=0;
- a=0 ⇒ v=u and s=ut;
- reversing the positive axis negates u, a, v and s consistently;
- doubling t under constant a changes v linearly and s quadratically;
- splitting one constant-a interval into two adjacent intervals preserves final x/v exactly;
- unit conversion round-trip returns the original rational value;
- path distance is never less than absolute displacement;
- average speed is never less than absolute average velocity.

Metamorphic properties complement, but do not replace, oracle calculations.

## 7. Source-binding and unit oracles

Arithmetic correctness cannot detect wrong source semantics.

### 7.1 Source-binding oracle

Verify:
- source question digest;
- exact token substring and offsets;
- approved numeric grammar;
- field cue span and lexicon rule;
- unit span;
- semantic kind;
- axis/sign evidence;
- no token reused in incompatible fields;
- no LLM-created number or token ID.

### 7.2 Unit oracle

Verify:
- canonical unit ID;
- dimension vector;
- exact rational conversion factor;
- factor registry version;
- exact source-to-SI multiplication;
- reciprocal round-trip where applicable;
- no unsupported alias;
- no unit-dimension mismatch.

### 7.3 Model assumption oracle

Verify:
- constant acceleration is explicitly stated or safely established;
- motion is one-dimensional;
- no piecewise acceleration or collision is hidden;
- time is elapsed duration;
- distance/displacement semantics are correct;
- the selected axis is declared.

If any assumption is unresolved, the engine result must be BLOCKED or NEEDS_REVIEW.

## 8. Verification result envelope

Candidate dimension statuses:
- passed;
- failed;
- not_run;
- unavailable;
- stale;
- not_applicable.

The release state is derived by server policy:
- ORACLE_VERIFIED_WITHIN_SCOPE only if every required dimension passes and versions are current;
- INTERNAL_CROSS_CHECK_PASSED if only internal consistency checks pass;
- NEEDS_REVIEW if an oracle is unavailable or ambiguity remains;
- BLOCKED if source binding, unit, schema, model or arithmetic checks fail;
- NO_ENGINE_RESULT if no computation is produced;
- GENERAL_MODEL_UNVERIFIED for non-engine model content.

No model prompt or frontend state may upgrade a release state.

## 9. Lesson claim linkage

The lesson generator receives:
- canonical verified result;
- exact input quantity references;
- formula/evidence IDs;
- assumptions;
- rounding policy;
- release state.

Every numerical claim in the lesson must reference:
- computation ID;
- result field ID;
- unit ID;
- evidence status.

A claim auditor must reject:
- a number not present in the canonical result or explicitly derived from it;
- a unit mismatch;
- a different rounded value;
- a claim that changes sign;
- an unsupported equation;
- a claim marked verified while the result is only internal-cross-check.

The LLM may explain a result; it cannot certify it.

## 10. Resource and failure behavior

Oracle execution is part of the request budget:
- bounded exact input tokens;
- bounded Fraction numerator/denominator bits;
- bounded oracle operation count;
- bounded Decimal precision;
- bounded algebraic root isolation;
- bounded evidence serialization;
- bounded concurrent verifier count.

If the primary result succeeds but the required oracle fails:
- do not return an unverified result as verified;
- return NEEDS_REVIEW or BLOCKED according to failure type;
- keep a safe explanation of why verification was unavailable;
- do not silently fall back to LLM arithmetic.

## 11. New owner decision D22 — Independent oracle threshold

**Question:** what evidence is sufficient to mark a scientific result independently verified?

Options:
- **A. Same-formula recomputation with tolerance:** rejected as independent truth verification.
- **B. Separate exact implementation plus algebraically independent invariants, source/unit validation, and offline external oracle fixtures:** recommended.
- **C. External paid API for every request:** rejected as a default due cost, availability and data-governance risks.
- **D. LLM self-check or second LLM check:** rejected as proof.

Recommendation: B. Production can remain standard-library-only for the narrow forward kernel; optional SymPy/Decimal oracles can strengthen offline evaluation. All required verification dimensions must pass before the verified release state.

Owner approval required. D22 is OPEN.

## 12. Required adversarial acceptance matrix

Future tests must include:
- handler formula mutated while oracle remains correct;
- validator accidentally imports primary helper;
- u/a/t field swap with all values still present in prompt;
- unit alias mapped to wrong dimension;
- km/h treated as m/s;
- Unicode minus dropped;
- Decimal JSON lexeme rounded through float parsing;
- cancellation case with near-zero displacement;
- t=0 average velocity;
- a=0 limit;
- negative acceleration with negative velocity;
- exact rational recurring unit conversion;
- oracle timeout/unavailable;
- stale unit registry version;
- stale lexicon version;
- stale capability schema hash;
- lesson claim uses an unverified number;
- lesson claim changes sign or unit;
- one metamorphic property fails;
- a quadratic root interval cannot be refined within budget;
- evidence serialization exceeds output budget.

These are test designs, not executed tests.

## 13. Batch exit gate

This research pass:
- identifies current validator common-mode limitations;
- defines verification as multiple independent dimensions;
- specifies independent algebraic identities for the forward kernel;
- separates source, unit, model, arithmetic and lesson-claim verification;
- proposes standard-library production verification with optional offline symbolic/decimal oracles;
- introduces D22.

It does not implement an oracle, run tests or approve D22.

## 14. References

1. MindLoom PhysicsEngine, main SHA 532ac1668edc4c65babfef0f270a6125536a85d2.
2. MindLoom OutputValidator, main SHA 8801dbb55406bb51b5f92f52933346db778960a6.
3. MindLoom docs 40, 46, 81 and 85.
4. Python Fraction: https://docs.python.org/3.12/library/fractions.html
5. Python Decimal: https://docs.python.org/3.12/library/decimal.html

---

**Final status:** IN_RESEARCH / DRAFT. Independent oracle portfolio proposed; D22 OPEN. No code, tests, dependencies, database, merge or deployment changed.

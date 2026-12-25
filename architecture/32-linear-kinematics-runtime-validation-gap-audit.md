# 32 — Linear Kinematics Runtime Validation Gap & Evidence Reconciliation

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Runtime Validation Evidence Reconciliation  
**Document ID:** MINDLOOM-KINEMATICS-RUNTIME-AUDIT-032  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source audit only; no code/tests run or changed  
**Parent documents:** 00–31, especially 27–28  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

This batch reconciles the numerical oracle proposal in document 28 with the actual handler, validator, orchestrator and current tests.

The most important result is a **runtime evidence mismatch**:

- Document 28 correctly proposes Fraction/Decimal oracles and an operation-aware tolerance model.
- The current implementation does not use either oracle.
- The production validator recomputes the same formulas with float arithmetic and a fixed 1e-9 relative/absolute tolerance.
- The check label and test name imply more independence than exists.
- When the kinematics numeric branch passes, the validator returns before applying its generic bounded-structure check.
- Average velocity, echoed inputs, equations, assumption and extra output fields are not validated.
- The existing tests cover a small ordinary example and one wrong final velocity; they do not establish the numerical envelope or full output contract.

**Current evidence classification:** handler execution exists; same-formula recomputation exists; independent mathematical oracle is proposed but not implemented; full output schema is not enforced; production correctness eligibility remains unproven.

This is a high-priority correction before any Runtime Admission or learner-facing release claim is approved.

---

## 1. Source inventory and exact revision evidence

| File | Blob SHA | Role |
|---|---|---|
| src/engines/physics_engine.py | 532ac1668edc4c65babfef0f270a6125536a85d2 | Production _kinematics handler |
| src/engines/output_validator.py | 8801dbb55406bb51b5f92f52933346db778960a6 | Output checks and release decision |
| src/engines/execution_orchestrator.py | 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124 | Subject dispatch and validator integration |
| tests/test_subject_engine_capability_matrix.py | cb4f2c9dfeade61b1159cb5dc80d9a144aadb279 | 55-case execution matrix |
| tests/test_output_validator.py | 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44 | Validator and orchestrator tests |

These are file blob identifiers from the inspected architecture branch. No test was run during this audit. Before implementation, repeat the source search against the exact target branch HEAD and confirm these file SHAs have not changed.

---

## 2. Handler behavior: what is actually enforced

The handler reads the three required fields and converts each with float(). It rejects booleans, non-finite values and negative time. It computes final velocity, displacement and average velocity; it rejects non-finite derived values. It returns normalized input echoes, equations and an assumption.

### 2.1 Validated now

- Required keys are present through the engine's required_fields presence check.
- Boolean inputs are rejected by _kinematics.
- Values convertible to float are accepted.
- Converted inputs must be finite.
- time_s must be nonnegative.
- final velocity, displacement and average velocity must be finite if numeric.
- OverflowError/ValueError/TypeError/KeyError are converted to a generic invalid-input result.

### 2.2 Not validated now

- JSON numeric type is not enforced: numeric strings can be coerced.
- Extra keys are ignored.
- No explicit magnitude, significant-digit or exponent bound exists.
- No explicit subnormal/underflow policy exists.
- No exact decimal-intent preservation exists.
- No signed-zero normalization policy exists.
- No output model validates every returned field.
- No maximum equation/assumption string length exists at the capability contract layer.

A later Pydantic input model can reject string coercion and extra keys at the public boundary, but it does not automatically change direct handler callers or prove that every execution path uses that model. Admission must be wired into the real GlobalCore/ExecutionOrchestrator route.

---

## 3. Validator behavior: evidence is overstated

The validator duplicates:
- final velocity = u + a*t;
- displacement = u*t + 0.5*a*t*t.

It compares only those two fields using rel_tol=1e-9 and abs_tol=1e-9. It does not independently calculate average velocity or validate equations, assumptions or echoed inputs.

### 3.1 The word "independent" is inaccurate

The production validator and handler both:
- use the same input values;
- use binary floating-point conversion;
- use the same mathematical expressions;
- depend on the same runtime arithmetic implementation.

The validator is useful as a second-path consistency check, but not an independent oracle. Rename the check to same_formula_recomputation_passed until an exact rational/decimal oracle has been implemented and version-bound.

### 3.2 Critical early-return bypass

After the kinematics numeric checks succeed, domain_checked is true. The validator then returns ready_with_checks/display_allowed=true before entering the generic safe_structure(payload) branch.

Consequences:
- arbitrary extra keys can pass;
- malformed equation/assumption fields can pass;
- oversized nested content can pass;
- non-finite values in unexamined fields can pass;
- output schema requirements are not enforced by this branch.

This must be fixed at the contract-design level: full output schema validation must always happen before domain-specific correctness checks. A successful numeric check must never bypass structural validation.

### 3.3 Fixed tolerance concern

The fixed absolute tolerance has physical units and can dominate near-zero results. The relative term can permit larger absolute deviations at large magnitudes. Neither is tied to the operation graph or term magnitudes.

Document 28's candidate gamma_n analysis is the correct direction, but its bounds are still candidates. They must be mathematically reviewed and tested for normal values, cancellation, subnormals, overflow and underflow before implementation.

---

## 4. Output field coverage matrix

| Returned field | Handler emits | Current validator checks | Required contract |
|---|---:|---:|---|
| ok | Yes | Yes, literal True | Literal true |
| initial_velocity_m_s | Yes | No | Exact normalized input echo |
| acceleration_m_s2 | Yes | No | Exact normalized input echo |
| time_s | Yes | No | Exact normalized input echo |
| final_velocity_m_s | Yes | Yes | Oracle comparison |
| displacement_m | Yes | Yes | Oracle comparison |
| average_velocity_m_s | Yes | No | Null iff t=0; otherwise oracle/identity comparison |
| equations | Yes | No | Approved identifiers/content and bounded length |
| assumption | Yes | No | Approved assumption identifier/text |
| unknown extra fields | Not expected | No on successful numeric path | Reject unless schema version explicitly permits |

The output model must be applied to the entire object before any result is marked displayable.

---

## 5. Existing test evidence: execution is not correctness

### 5.1 Subject engine matrix

The matrix has 55 deterministic execution cases and one linear-kinematics payload: u=2, a=3, t=4. The helper asserts the response is successful and returns a result object. It does not assert the expected velocity, displacement, average velocity, equations or assumption for this case.

Thus the matrix demonstrates dispatch/handler execution for one ordinary input, not numerical correctness.

### 5.2 Output validator tests

The relevant tests:
- a subject output without original input is marked needs_review;
- a NaN final velocity is blocked;
- u=4, a=3, t=5 with v=19 and s=57.5 passes the current recomputation;
- a wrong final velocity is blocked;
- the orchestrator attaches validation and returns ready_with_checks.

Missing:
- t=0 nullable average semantics;
- average velocity correctness;
- echoed input mismatch;
- wrong equations and wrong assumption;
- extra keys;
- deeply nested oversized output;
- NaN/Infinity in non-numeric fields/containers;
- near-zero/cancellation tolerance;
- large integer precision;
- subnormal and underflow;
- Decimal/Fraction oracle execution;
- metamorphic properties;
- target Python/Pydantic compatibility.

No test was run during this audit. Presence of a test function is not a passing test result.

---

## 6. Required validation pipeline order

The following order avoids structural validation being bypassed:

1. **Admission input validation:** validate strict typed input model, unknown keys, finite numbers, approved magnitude/exponent limits and units.
2. **Handler execution:** invoke the capability only after authorization, dependency and resource admission.
3. **Output schema validation:** validate the complete result object, every field, nullable rules, exact key policy and output size/depth.
4. **Input/output consistency:** ensure echoed fields match normalized inputs.
5. **Deterministic mathematical checks:** validate final velocity, displacement and average velocity against the approved reference method.
6. **Assumption/claim checks:** validate formula IDs and the constant-acceleration assumption.
7. **Release-state calculation:** produce separate schema, execution, internal-check and oracle evidence states.
8. **Teaching delivery:** render only approved fields and a truthful status explanation.

A failure at steps 1, 3, 4, 5 or 6 must prevent the result from being represented as verified. The UI may still explain the error or ask for clarification.

---

## 7. Corrected evidence state model

Do not collapse the following into one "ready" flag:

| Evidence dimension | Meaning | Current status |
|---|---|---|
| Declaration | Capability is registered | Source-confirmed |
| Handler availability | Lazy loader returns handler | Source path exists; no test run in this audit |
| Input presence | Required keys exist | Implemented as presence-only |
| Typed input schema | Types/units/ranges/extras enforced | Not implemented for this capability |
| Handler execution | Handler returns success for a valid input | Existing test reference; not rerun |
| Output schema | Every output field validated | Not implemented |
| Internal recomputation | Separate code path repeats two formulas | Implemented; not independent |
| Independent oracle | Fraction/Decimal reference corpus | Proposed in doc 28; not implemented |
| Metamorphic corpus | Invariant-based test suite | Proposed; not implemented |
| Resource profile | Target CPU/RSS/latency measured | Unknown |
| Production eligibility | All release gates satisfied | Not established |

No row should inherit the status of another row. A successful handler does not prove schema, oracle, resource or production readiness.

---

## 8. Remediation sequence (design only)

### R1 — Clarify existing check semantics
- Rename check label and test names to "same formula recomputation".
- Keep independent_truth_verification=false.
- Do not change display/release policy until full output schema is enforced.

### R2 — Enforce complete output model
- Implement the Pydantic output model proposed in doc 27.
- Validate the whole output before numerical checks.
- Reject unknown fields and bounded-content violations.
- Verify average velocity, input echoes, equations and assumption.

### R3 — Implement independent oracle
- Use the exact Fraction/Decimal plan in doc 28.
- Store hand-reviewed vectors and metamorphic properties.
- Bind oracle corpus/version to handler and schema digest.
- Keep oracle code separate from production handler.

### R4 — Replace arbitrary tolerance
- Review the operation-count/term-magnitude error envelope.
- Add ULP diagnostics and cancellation/subnormal vectors.
- Do not hard-code a candidate bound until its assumptions and domain are approved.

### R5 — Input scope and precision
- Owner approves magnitude, exponent, significant-digit and minimum positive time limits.
- Decide decimal-intent preservation and signed-zero policy.
- Confirm all public execution paths invoke the same input contract.

### R6 — Re-evaluate release status
- Re-run the full targeted suite on the exact CI environment.
- Measure target runtime behavior.
- Only then consider ORACLE_VERIFIED_WITHIN_SCOPE for the exact handler/schema/corpus versions.

No remediation was implemented in this batch.

---

## 9. Cross-document reconciliation

- Doc 27 defines the Pydantic input/output model direction.
- Doc 28 defines the independent Fraction/Decimal oracle and tolerance proposal.
- Docs 29–31 define quantity grounding, deterministic normalization and labelled evaluation corpus.
- This document adds the source-confirmed runtime gap: those proposed contracts are not yet enforced by the current handler/validator path.

The first vertical slice therefore has four distinct unfinished gates:
1. question-to-quantity grounding;
2. typed normalized input admission;
3. complete output schema validation;
4. independent numerical oracle and tolerance proof.

These gates are sequentially connected. A mathematically correct handler can still calculate from the wrong field/unit; correct inputs can still produce malformed outputs; a structurally valid output can still be mathematically wrong.

---

## 10. Audit limitations

- No application code or tests were modified.
- No tests were executed.
- No target Render image was inspected or benchmarked in this batch.
- No Pydantic model was added.
- No oracle was implemented.
- No magnitude or tolerance policy was approved.
- No production-readiness claim is made.

Source SHA values are audit anchors; repeat the audit if any source blob changes.

**Next batch:** trace the final learner-visible lesson assembly and frontend rendering for this capability. Determine which output fields are actually displayed, how ready_with_checks/needs_review/blocked states are surfaced, whether the UI hides warnings, and whether the final generated teaching explanation can contradict the deterministic result. Then define a versioned learner-facing release envelope. No implementation until the end-to-end release path is proven.

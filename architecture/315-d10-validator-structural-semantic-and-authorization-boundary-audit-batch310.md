# D-10 Validator Policy Source Audit: Structural Validation, Semantic Checks and Pre-Execution Authorization Boundary — Batch 310

**Document ID:** MINDLOOM-ARCH-315  
**Research batch:** 310  
**Status:** IN_RESEARCH / DRAFT — validator source/test audit; no validator or policy changes  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 207, 208, 238, 266, 307–309

---

## 1. Executive result

EngineOutputValidator is a conservative post-execution output gate, not a complete capability contract validator, correctness oracle or pre-execution authorization system.

Current source:
- has 19 allowlist entries: domain_query plus 18 of the 58 subject-specific capabilities;
- uses seven separately coded formula recomputations for selected capabilities;
- uses the same SafeMathExecutor implementation for safe_arithmetic validation as the execution handler;
- treats symbolic_math's non-empty verification string as evidence that a substitution-check record exists, but does not independently recompute the solution;
- uses bounded generic structure checks for other allowlisted capabilities;
- marks generic outputs needs_review but still sets display_allowed=true;
- returns independent_truth_verification=false in both ready_with_checks and needs_review outcomes;
- validates after a handler has already executed.

The test suite has 18 test methods in the inspected file, but only five of the seven subject recomputation branches have direct recomputation tests. work_and_energy and price_elasticity lack direct validator recomputation tests.

**D-10 conclusion:** the validator is useful as a post-execution safety/shape layer, but its name and allowlist must not be treated as canonical route authorization. Structural validation, deterministic recomputation, independent oracle verification, disposition authorization and display policy must remain separate. D-10 remains PENDING.

## 2. Source snapshot

Main branch verified at:
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

Inspected:
- src/engines/output_validator.py — blob SHA 8801dbb55406bb51b5f92f52933346db778960a6;
- src/engines/execution_orchestrator.py — blob SHA 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124;
- src/engines/engine_registry.py — blob SHA 92ffa773d1ffc447bb87d98f334a791b5337991c;
- tests/test_output_validator.py — blob SHA 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44;
- Document 207 — 58-row route/assurance register.

No tests or handlers were executed during this audit.

## 3. Current validator allowlist

The _SUBJECT_ENGINE_CAPABILITIES set has 19 values:
- domain_query;
- dna_sequence_analysis;
- great_circle_distance;
- spherical_polygon_area;
- molecule_analysis;
- reaction_balance;
- chemical_equilibrium;
- projectile_motion;
- linear_kinematics;
- work_and_energy;
- linear_equation;
- base_conversion;
- truth_table;
- boolean_expression_truth_table;
- descriptive_statistics;
- frequency_table;
- pearson_correlation;
- market_equilibrium;
- price_elasticity.

Of the 58 subject-specific rows in Document 207:
- 18 distinct capability IDs appear in the validator allowlist;
- 40 rows are not represented by an explicit allowlist entry;
- the additional 19th entry is domain_query, which is outside the 58-row register;
- knowledge_search is not allowlisted (Batch 303).

This does not mean the 40 missing handlers do not exist. It means the validator has no explicit capability branch/allowlist entry for them and will reject a successful output as having no validation contract if it reaches this validator path.

## 4. Validation branch classification

### 4.1 Deterministic formula recomputation branches

The validator contains seven separately coded formula checks:

| Capability | Recomputed fields | Independent oracle? |
|---|---|---|
| linear_kinematics | final_velocity_m_s, displacement_m | no; second code path in same repository |
| projectile_motion | velocity components, flight time, range, max height | no; second code path in same repository |
| work_and_energy | work_j, kinetic_energy_j | no; second code path in same repository |
| market_equilibrium | equilibrium_price, equilibrium_quantity | no; second code path in same repository |
| price_elasticity | arc_price_elasticity | no; second code path in same repository |
| great_circle_distance | great_circle_distance_m | no; second code path in same repository |
| base_conversion | decimal, result | no; second code path in same repository |

These checks compare the handler result against a separately written formula/algorithm. They can catch some implementation or output mismatches, but they are not independent A1 oracle receipts: they share the same project, assumptions and potentially correlated formula errors.

The validator correctly reports independent_truth_verification=false. Keep that distinction in every UI/report.

### 4.2 safe_arithmetic

EngineRegistry's safe_arithmetic handler calls SafeMathExecutor().evaluate(expression). EngineOutputValidator's safe_arithmetic branch imports and calls SafeMathExecutor().evaluate(expression) again.

This is the same implementation, not an independent recomputation. It can detect result-field tampering or inconsistent output, but it cannot independently detect a defect in SafeMathExecutor itself.

### 4.3 symbolic_math

The symbolic branch checks:
- status == solved;
- solutions is a list;
- equation is a string;
- each solution has exact and decimal strings;
- decimal values parse as finite floats;
- verification is a non-empty string.

It does not parse the equation, substitute each solution, recompute residuals or independently validate the claimed substitution result. The check name solver_substitution_check_record_present describes presence of a record, not a verified substitution.

The branch nevertheless returns ready_with_checks. The warning and independent_truth_verification=false fields reduce overclaiming, but the release status name may still be interpreted as stronger than the actual check.

### 4.4 graph_engine

The graph branch validates lesson-step structure:
- non-empty list of steps;
- each step has non-empty say text;
- optional text is string;
- optional graph is a dict;
- xs/ys are lists of equal length;
- plotted values are finite.

It does not independently recompute the graph expression, verify plotted samples against a function or prove pedagogical correctness.

### 4.5 Generic subject capability branch

For the other allowlisted subject capabilities, the validator applies safe_structure:
- maximum nesting depth 8;
- each dict up to 256 entries;
- string keys up to 128 characters;
- string values up to 2,000,000 characters;
- lists/tuples up to 10,000 elements;
- float values must be finite;
- primitive JSON-like values only.

This is a generic output-shape/resource guard. It does not enforce per-capability required output fields, units, exact key sets, domain constraints or correctness.

There is no aggregate total-node or serialized-byte limit. Per-container limits do not by themselves prove a tight bound on total output size. The validator also accepts tuples, which are not a JSON primitive/container type even if downstream serialization may convert them.

## 5. Validation status and display behavior

The validator returns:
- ready_with_checks when a branch marks domain_checked;
- needs_review when generic structure passes without a deterministic check;
- blocked_invalid_output when top-level or structural checks fail.

Both ready_with_checks and needs_review set:
- ok = true;
- display_allowed = true;
- independent_truth_verification = false.

ExecutionOrchestrator only changes the execution result to blocked_invalid_output when display_allowed is false. Therefore needs_review outputs count as successful executions and remain display-allowed. The release_status field carries the warning state, but it is not a hard block.

This may be an intentional educational policy, but D-10 must explicitly distinguish:
- output structurally safe to display;
- output reviewed by a domain expert;
- output independently verified;
- output approved for a particular learner-facing use.

"needs_review" should not be silently treated as "verified", and display_allowed must be a separate policy decision from correctness assurance.

## 6. Post-execution timing

ExecutionOrchestrator executes the selected shared or subject capability first. If the handler returns ok=true, it calls EngineOutputValidator.validate. Only then does it inspect display_allowed.

Consequences:
- the validator cannot prevent a BLOCKED capability from starting;
- it cannot enforce dependency readiness or runtime admission;
- it cannot prevent CPU/memory cost already incurred;
- a missing validator entry may reject output only after the handler has executed;
- output validation is not a substitute for pre-execution authorization.

D-09 route disposition and D-11 runtime admission must run before dispatch. D-10 should own post-execution output validation only.

## 7. Input/output contract gaps

The validator accepts:
- capability name string;
- output payload dict;
- optional input_payload dict.

It does not receive:
- a canonical CapabilityRef with scope;
- a versioned input/output schema reference;
- route disposition;
- schema/policy digest;
- assurance profile;
- resource profile;
- handler source identity;
- trusted oracle receipt.

For most generic capabilities it checks only a bounded structure, not exact per-capability output keys. It also does not validate input_payload against a typed capability schema.

For the seven formula branches:
- input values are converted to float/int in the validator;
- some domain assumptions (unit correctness, physical validity, coordinate range, positive parameters) are not revalidated here;
- the validator compares only selected output fields and may ignore unexpected extra fields;
- tolerance is fixed at rel_tol=1e-9 and abs_tol=1e-9 for floating comparisons;
- tolerance policy is not capability/version-specific.

## 8. Test coverage audit

tests/test_output_validator.py contains 18 test methods in total:
- 15 direct EngineOutputValidator tests;
- 3 ExecutionOrchestrator validation integration tests.

Direct deterministic recomputation tests exist for:
- linear_kinematics;
- projectile_motion;
- market_equilibrium;
- great_circle_distance;
- base_conversion.

No direct recomputation test was found for:
- work_and_energy;
- price_elasticity.

Other gaps:
- safe_arithmetic test reuses the same SafeMathExecutor, so it is not an independent oracle test;
- symbolic_math test asserts the shape/presence of a verification string, not actual substitution;
- no tests assert output schema exact keys/types/units for all 18 allowlisted subject capabilities;
- no tests verify every one of the 40 unallowlisted declarations is intentionally blocked before handler execution;
- no tests assert a BLOCKED disposition is rejected before dispatch;
- no tests verify needs_review display policy with a learner-facing consumer;
- no tests for aggregate output byte/node budgets;
- no tests for unexpected extra fields in formula-recomputed outputs.

No tests were run in this batch.

## 9. Recommended validator architecture

Separate four independent controls:

### A. Pre-execution authorization
- canonical capability identity and scope;
- route disposition;
- caller/learner authorization;
- schema validation;
- dependency readiness;
- runtime admission and resource budget;
- blocked/disabled kill switch.

This must run before handler invocation.

### B. Post-execution structural validation
- output schema version;
- required/optional/forbidden keys;
- exact types and null semantics;
- finite numbers and numeric magnitude;
- string/array/object/total byte/node/depth limits;
- units and output envelope.

### C. Deterministic recomputation
- independent code path with documented assumptions;
- separate from handler implementation;
- exact tolerance and edge-case policy;
- result labeled recomputed, not independently oracle-verified.

### D. Independent assurance
- separate computational oracle or authoritative source;
- version/configuration receipt;
- input/output digest;
- tolerance and environment;
- human review where A2/A3 requires it.

The validator should return distinct structured fields for structural_status, recomputation_status, assurance_status, display_policy and release_decision. Do not compress all dimensions into one boolean ok.

## 10. Findings

- VAL001 — allowlist contains 19 IDs, only 18 of the 58 subject-specific disposition rows.
- VAL002 — 40 declared subject-specific rows have no explicit validator allowlist entry.
- VAL003 — knowledge_search is absent from the validator allowlist.
- VAL004 — seven formula recomputation branches are not independent oracle verification.
- VAL005 — safe_arithmetic reuses the exact SafeMathExecutor implementation used by the handler.
- VAL006 — symbolic_math checks a non-empty verification string but does not recompute substitution.
- VAL007 — generic allowlisted outputs receive only bounded structure checks, not per-capability schemas.
- VAL008 — needs_review remains display_allowed=true and counts as successful in ExecutionOrchestrator.
- VAL009 — validation occurs after handler execution and cannot enforce pre-execution disposition/admission.
- VAL010 — work_and_energy and price_elasticity recomputation branches lack direct tests in the inspected validator test file.
- VAL011 — safe_structure has per-container caps but no aggregate node/serialized-byte budget.
- VAL012 — fixed floating tolerance is not tied to capability/schema version or domain convention.

## 11. Current status

- D-10: PENDING — current validator is a useful structural/post-execution layer but not a canonical policy source or correctness oracle.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No validator, policy, schema, test, planner, source, API, merge or deployment changes.

## 12. Next batch

**Batch 311 — D-11 Runtime Admission and Resource Budget Audit: Dependency Readiness, Concurrency, Timeouts and Cancellation.**

- Compare catalog's unmeasured/not-enforced labels with actual handler loading, executor and runtime behavior.
- Inspect dependency readiness, timeouts, concurrency, queueing, cancellation and retry paths.
- Separate route authorization from runtime admission and actual resource isolation.
- Documentation-only; no execution runtime, dependency, queue, timeout, code or test changes.

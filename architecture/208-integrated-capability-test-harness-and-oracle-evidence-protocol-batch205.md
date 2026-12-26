# Integrated Capability Contract Test Harness & Oracle Evidence Protocol

**Document ID:** MINDLOOM-ARCH-TEST-208  
**Research batch:** 205  
**Status:** IN_RESEARCH / DRAFT — test architecture proposal only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; source tree unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Purpose

Create one repeatable evidence pipeline that can prove, separately:
1. a capability is declared;
2. its input is valid;
3. its handler executes;
4. its output matches its contract;
5. an independent oracle/property supports correctness;
6. the capability is reachable through the intended learner/API route;
7. the result is safe to display at the stated assurance level.

The current 55-case matrix proves only direct execution for sample inputs. The target harness must expose the differences between declaration, execution, orchestration, verification and release.

## 2. No-dummy test rule

A test vector is not dummy merely because it is small or deterministic. It is acceptable only if:
- its values are mathematically/technically coherent;
- expected results are independently derived or cited to an authoritative standard/reference;
- it tests a real declared behavior;
- it has a specific invariant or bug class it can detect;
- it is not represented as real learner/customer data;
- it is not counted as human evaluation or production evidence.

Prohibited:
- placeholder handlers and tests that only assert result.ok;
- expected values copied from the implementation under test;
- random unseeded examples with no reproducibility;
- fabricated citations, source receipts, oracle receipts or human-review records;
- counting a mocked provider call as model quality or a passing shape test as correctness.

## 3. Existing dependency reuse

Current base requirements already include Pydantic 2.9 or newer. Pydantic v2 can generate JSON Schema Draft 2020-12 and OpenAPI 3.1-compatible schemas using BaseModel.model_json_schema and TypeAdapter.json_schema. Therefore the first design should reuse Pydantic rather than add another runtime schema library.

Recommended:
- Pydantic models/TypeAdapter are the runtime validation source;
- generated JSON Schema is a versioned external contract artifact;
- explicitly pin the $schema dialect on standalone schema roots;
- test generated schemas against the JSON Schema Test Suite for the supported dialect;
- do not confuse schema generation with semantic/oracle verification.

The JSON Schema Test Suite is a language-agnostic conformance suite for validator implementations. It is not a substitute for MindLoom-specific capability tests.

Hypothesis is a Python property-based testing library; it can generate boundary cases and shrink failures to simpler examples. It is not currently in the base requirements shown by the audited source. Add it only as an approved test/development dependency if the existing test environment does not already provide it. Schemathesis is useful for HTTP API contract testing from OpenAPI, but it is not required to test the internal GlobalCore capability path and must run against local/staging, not production.

## 4. Test architecture

```mermaid
flowchart TD
  C["CapabilityContract + Pydantic input/output model"]
  S["Schema generation and dialect validation"]
  G["Golden vectors + source/oracle references"]
  P["Property/metamorphic tests"]
  D["Direct engine execution"]
  R["QuestionRouter deterministic candidate adapter"]
  T["TaskPlanner plan and digest"]
  O["ExecutionOrchestrator admission and execution"]
  V["Structural validator + independent oracle"]
  L["Release/assurance decision"]
  A["Coverage and evidence artifact"]
  C --> S
  C --> R
  C --> T
  C --> O
  S --> D
  G --> D
  P --> D
  D --> R
  R --> T --> O --> V --> L --> A
```

The router test adapter is deterministic and local. It supplies a candidate response exactly as an AI router would, but does not call a live provider. This makes route/grounding/plan tests reproducible and free. Real provider behavior is tested separately with a small rate-limited smoke suite.

## 5. Test layers and their proof limits

| Layer | What it proves | What it does not prove |
|---|---|---|
| Schema conformance | Inputs/outputs match declared types and bounds | Domain correctness |
| Golden vector | Known reference case matches | Whole input domain |
| Direct engine test | Handler executes and returns expected shape | Learner routeability |
| Property/metamorphic | Declared relations hold across generated inputs | Absolute truth if relation is wrong |
| Independent oracle | Agreement with separate reference implementation | Shared assumptions or reference defects |
| Router grounding | Candidate fields are grounded in user-provided text | AI semantic quality generally |
| Planner binding | Plan matches manifest/policy digests | Handler correctness |
| Orchestrator integration | Intended route executes exactly once and validates | Learning gain |
| Release policy | Correct status/badge/channel decision | Human teaching quality |
| Browser E2E | User-facing workflow functions | Scientific correctness |
| Human educator review | Pedagogical clarity/accuracy in reviewed sample | Universal correctness |
| Delayed learner study | Retention/transfer in study population | All populations/contexts |

## 6. Golden vector record format

Each vector should have:
- vector_id;
- capability_id and contract_digest;
- vector_version;
- input payload;
- expected output fields or invariants;
- oracle/reference name, version and locator;
- independently derived expected result;
- tolerance/rounding/units;
- assumptions and exclusions;
- source license/usage status if external;
- created_by/reviewer where required;
- deterministic seed if generation is used;
- test layer and last verified commit.

Never store credentials, private learner content or real personal data in golden vectors. Do not claim a public reference supports an expected value unless the exact reference and locator have been checked.

## 7. Oracle independence policy

An oracle is independent only if it does not simply reuse the same handler or same implementation function.

Preferred hierarchy:
1. analytically derived result with a separate implementation;
2. established independent library/reference implementation;
3. second implementation in a different language or library;
4. metamorphic/property checks where exact expected outputs are hard to obtain;
5. authoritative domain reference and qualified review for non-computational facts.

Record oracle independence level:
- O0: same code path — not an oracle;
- O1: separate function, same algorithm/assumptions — weak cross-check;
- O2: independent implementation/library;
- O3: independently derived result or authoritative external reference;
- O4: qualified human review with provenance.

A capability should not be marked A1 if its only "oracle" is the same function called twice.

## 8. Required property/metamorphic relations by domain

Examples to formalize per capability:
- ICT base conversion: convert base b→c→b returns the original normalized integer.
- Geography great-circle distance: symmetry; same point yields zero; longitude wrap by 360 degrees preserves distance.
- Physics linear kinematics: t=0 preserves initial velocity and gives zero displacement under the declared model.
- Economics market equilibrium: returned demand and supply quantities agree at computed price; valid positive slopes preserve the algebraic crossing assumptions.
- Statistics descriptive summaries: permutation of observations does not change order-independent summaries.
- Pearson correlation: swapping x/y preserves r; negating one vector flips sign; constant vector is rejected/undefined.
- Gini coefficient: multiplying all nonnegative values by a positive constant preserves Gini.
- D'Hondt: total allocated seats equals requested seats; deterministic tie-break is stable.
- Hamilton largest remainder: total seats equal requested seats and allocation is integer/nonnegative.
- HSL harmony: hue rotation wraps at 360 degrees without changing saturation/lightness beyond conversion tolerance.
- Straight-line depreciation: annual × useful life equals depreciable amount under exact arithmetic assumptions.
- Color contrast: swapping foreground/background preserves ratio.
- Proposition validity: adding a logically redundant premise does not turn a valid argument invalid.
- Chronology audit: input permutation changes only stable tie order, not date sorting.
- DNA analysis: reverse-complement transformation follows the declared output semantics.

These are examples, not a license to add tests before the capability's semantics are frozen. Every relation needs a written rationale and a check that it is valid under the capability's assumptions.

## 9. Integrated routeability harness

For every capability intended to be learner-selectable:
1. use a deterministic router adapter to return a candidate ID and payload;
2. verify the capability exists in the subject's canonical manifest;
3. validate the payload against the capability input schema;
4. verify each extracted field is present in the original question or comes from an explicitly user-supplied structured field;
5. reject missing, ambiguous, inferred or contradictory values;
6. create a plan bound to manifest, schema, router, validator and admission digests;
7. execute once through ExecutionOrchestrator;
8. validate output structure and capability-specific semantics;
9. issue a verification receipt only if the independent evidence requirement is met;
10. assert release state and user-visible warning/badge behavior.

For STRUCTURED_INPUT_ONLY capabilities, test that a natural-language route cannot invent nested arrays/maps/code and that the structured-input endpoint/form is the only admitted path.

## 10. Required machine-readable CI artifacts

Each run should produce:
- capability_inventory.json;
- capability_schema_validation.json;
- routeability_matrix.json;
- direct_execution_matrix.json;
- oracle_results.json;
- property_test_summary.json;
- resource_profile.json;
- release_policy_matrix.json;
- compatibility_diff.json;
- summary.json.

Each artifact must record:
- source commit SHA;
- contract manifest hash;
- schema dialect/version;
- test suite version;
- Python/runtime/dependency versions;
- oracle versions;
- timestamp;
- pass/fail/blocked/not_run state.

Do not turn missing tests into pass. Use explicit states: PASS, FAIL, BLOCKED, NOT_RUN, NOT_APPLICABLE.

## 11. Coverage model

Track per capability, not only aggregate percentages:
- declaration_present;
- schema_complete;
- direct_test;
- direct_oracle;
- property_test;
- router_test;
- planner_test;
- orchestrator_test;
- validator_policy;
- release_policy;
- resource_test;
- security_test;
- educator_review;
- learner_evaluation.

A capability can be declared and direct-tested but remain blocked for routeability or release. Aggregate counts must show denominators and missing states.

## 12. CI sequence and budget controls

Recommended CI stages:
1. static inventory and schema digest check;
2. JSON Schema dialect/conformance;
3. fast unit + golden vectors;
4. property tests with fixed CI profile and reproducible seed reporting;
5. direct 58-capability execution matrix;
6. integrated router/planner/orchestrator matrix;
7. oracle suite;
8. security/resource tests;
9. browser E2E;
10. optional live-provider smoke (manual or tightly budgeted).

No 215-case real-provider benchmark on every commit. It consumes quota and currently obscures engine coverage. The provider smoke should be small, deterministic in scope, rate-limited and separate from capability correctness CI.

## 13. Shadow routing and compatibility comparison

During migration:
- run old route selection once;
- run new contract policy in shadow mode using the same question and parsed candidate, without a second LLM call;
- compare selected capability, field values, normalization, rejection reason, plan digest and expected execution status;
- do not execute both old and new handlers;
- store a bounded, privacy-safe mismatch report;
- classify differences as intentional, defect, unsupported or unresolved;
- block canary if an unexplained high-risk mismatch exists.

Shadow mode must not persist raw user prompts by default. Use ephemeral in-process comparison or privacy-safe digests and redacted reason codes.

## 14. Release thresholds

Before any capability is enabled through the learner route:
- schema complete;
- direct tests pass;
- integrated route test passes;
- validator policy exists;
- independent oracle or explicit non-computational evidence policy exists;
- resource bounds are enforced;
- all required warnings are visible;
- no unresolved high-severity security issue.

Before removing legacy hardcoded lists:
- all approved active IDs have generated policy;
- routeability parity has zero unexplained mismatch;
- compatibility suite passes for existing IDs and payload shapes;
- rollback snapshot exists;
- release owner explicitly approves removal.

## 15. External standards and research

- Pydantic v2 generates JSON Schema Draft 2020-12 and OpenAPI 3.1-compatible schemas from models; reuse existing Pydantic rather than adding a second runtime schema dependency without evidence. https://pydantic.dev/docs/validation/latest/concepts/json_schema/
- The JSON Schema Test Suite checks validator conformance across released drafts including 2020-12. https://github.com/json-schema-org/JSON-Schema-Test-Suite
- Hypothesis provides property-based generation and shrinking of failing examples; it should be a test-only dependency if needed. https://hypothesis.readthedocs.io/
- Schemathesis generates valid/invalid cases from OpenAPI and can test response-schema conformance and stateful API behavior; run it against local/staging with traffic limits, not production. https://schemathesis.io/
- Metamorphic testing is useful where a complete test oracle is difficult; it checks relations between transformed inputs and outputs rather than claiming one output is authoritative. Segura et al., A Survey on Metamorphic Testing, IEEE TSE 42(9), 2016. https://idus.us.es/items/a8835a99-987a-4841-8f14-a4a824507ebd

## 16. Status

**IN_RESEARCH / DRAFT — no approval and no implementation.** The harness is a design. No new testing library or runtime dependency is recommended for installation until the actual test/development environment is audited and the user approves the implementation batch.

No source code, tests, dependencies, database, migration, API, branch merge or deployment changed.

**Next:** Batch 206 — independent oracle selection and golden-vector source inventory for the 58 capabilities, prioritizing Mathematics, Statistics, Physics, Chemistry and the 11 shared-registration subjects.

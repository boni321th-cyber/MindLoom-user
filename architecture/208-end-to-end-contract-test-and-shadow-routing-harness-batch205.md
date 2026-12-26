# End-to-End Capability Contract Test & Shadow-Routing Harness

**Document ID:** MINDLOOM-ARCH-TEST-HARNESS-208  
**Research batch:** 205  
**Status:** IN_RESEARCH / DRAFT — test architecture only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Depends on:** 205 (contract/router audit), 206 (58-ID inventory), 207 (proposed dispositions).

## 1. Executive decision

MindLoom needs a layered evidence harness, not one large test count. The existing 55-case matrix proves direct GlobalCore.route execution for sample inputs; it does not prove routing, planning, orchestration, validation, independent correctness or teaching output.

The recommended test architecture has six independently reported layers:
1. Manifest/contract integrity.
2. Input schema and admission.
3. Router grounding and planner selection.
4. Orchestrator execution and output validation.
5. Independent semantic correctness.
6. Runtime/resource and rollout safety.

A green lower layer cannot substitute for a higher layer. Do not publish one combined "capability coverage %" without showing the denominator and layer.

## 2. Current test baseline (static source audit)

Existing tests inspected:
- tests/test_subject_engine_capability_matrix.py — 55 direct cases, calls GlobalCore.route.
- tests/test_capability_catalog.py — real declarations, aliases, shared capabilities, unknown subjects, deterministic manifest hash, declaration-only status.
- tests/test_question_router.py — numeric expression grounding, verbatim expression routing, subject payload grounding and AI failure handling.
- tests/test_task_planner.py — candidate planning, undeclared capability rejection, legacy route behavior and response-generation plan.
- tests/test_output_validator.py — arithmetic recomputation, non-finite blocking, symbolic/graph structure, selected subject recomputations, review state and unknown capability blocking.

No full end-to-end orchestrator test module was found in the tests tree during this static audit. The orchestrator has a public execute(route, plan=None) entry point and validates plan bindings before executing. This is a coverage gap to close.

No tests were run during this research batch. This section is source inspection, not a fresh CI result.

## 3. Test evidence model

Every result must carry:
- test_id, test_layer, capability_id and canonical subject;
- contract/schema digest and code revision;
- fixture ID and fixture version;
- input digest and output digest (never raw learner text in shared reports);
- test generator/version and seed or reproducible example;
- expected property/oracle identity/version;
- tolerance and units where applicable;
- status: pass, fail, blocked, skipped, not_applicable;
- failure category and minimal reproducer reference;
- environment/runtime/dependency-lock digest;
- timestamp and run ID.

Test states are not interchangeable:
- pass = assertion succeeded for this fixture/property;
- blocked = test could not run due missing dependency/policy;
- skipped = deliberately not included in this run;
- not_applicable = justified by a documented capability profile;
- fail = observed mismatch/violation.

Never count blocked/skipped/not_applicable as pass. Reports must show numerator and denominator per layer.

## 4. Canonical fixture layout

Proposed repository layout after approval:
- tests/contracts/manifests/ — one deterministic manifest snapshot per subject;
- tests/contracts/schemas/ — positive and negative input/output examples by contract version;
- tests/contracts/golden/ — stable output-shape fixtures with numeric tolerances;
- tests/contracts/adversarial/ — malformed, oversized, non-finite, hostile and ambiguous inputs;
- tests/contracts/grounding/ — original question + accepted/rejected router candidate pairs;
- tests/contracts/oracles/ — independent oracle cases and provenance;
- tests/contracts/resources/ — benchmark workloads and environment metadata;
- tests/contracts/compatibility/ — legacy aliases and response-shape snapshots;
- tests/contracts/reports/ — machine-readable run summaries, never raw learner data.

Do not generate synthetic "real-world" examples that masquerade as actual data. Fixtures must be labelled synthetic, public-reference, or owner-provided. No dummy fixtures are allowed to imply capability evidence.

## 5. Layer A — manifest and contract integrity

For all 25 subjects:
- instantiate manifest-only engine object;
- assert no runtime engine cache entry or optional heavy dependency import is created;
- assert stable canonical JSON and digest across repeated calls;
- assert subject IDs and capability IDs unique in scope;
- assert aliases map to one canonical ID and never shadow IDs;
- assert required fields are unique and schema references resolve;
- assert every declared capability has an explicit lifecycle/readiness/assurance disposition;
- assert manifest listing has no handler execution or side effects.

For the 58 declarations:
- export exact IDs and declaration metadata;
- compare against the approved inventory baseline;
- fail on silent add/remove/rename/version change;
- require an explicit compatibility record for any changed public ID.

## 6. Layer B — schema and admission tests

For every active schema:
- positive examples validate;
- each required field missing one-at-a-time is rejected;
- unknown fields are rejected unless explicitly allowed;
- null/absent/empty/zero/false are tested separately;
- numeric boundaries test min, max, just-outside, huge integer, precision and non-finite conversion;
- arrays test 0, min, max, max+1, ragged dimensions and duplicate values where relevant;
- strings test empty, max length, max+1, Unicode, NUL, malformed grammar and encoding;
- nested data tests depth, object count and byte caps;
- schema dialect/meta-schema validation runs before contract activation;
- format assertions are tested only if explicitly configured.

Admission tests must prove rejection occurs before expensive handler/dependency load where possible. Test that timeouts and cancellation are enforced by the runtime, not merely described in metadata.

## 7. Layer C — router grounding and planner parity

For each capability classified LLM_SELECTABLE:
- maintain positive prompt fixtures with every required value explicitly present;
- maintain negative fixtures where a required value is absent;
- maintain adversarial fixtures where numbers are split across unrelated clauses, negated, quoted, examples or units conflict;
- ensure extracted values are traceable to source spans or an equivalent grounding receipt;
- ensure model cannot add fields or capability IDs absent from the server contract;
- ensure malformed JSON/unknown ID/alias collision causes safe rejection or clarification;
- assert no missing value is invented, defaulted or silently guessed;
- assert planner candidate set is a subset of router-approved IDs and catalog declarations.

For STRUCTURED_INPUT_ONLY capabilities:
- assert free-text router does not select the tool directly;
- assert missing structured data produces a clarification/form state, not synthetic values;
- test field-level units and validation before planning.

The test oracle for grounding is not another LLM. Use deterministic source-span/value matching and explicit fixture expectations. LLM variability may be tested as a robustness distribution, but it must not become the sole truth source.

## 8. Layer D — full orchestrator integration

For every approved selectable capability, execute the complete chain:
QuestionRouter → canonical contract resolution → TaskPlanner → plan binding → ExecutionOrchestrator → handler → EngineOutputValidator → display/release decision.

Required assertions:
- selected subject/capability matches the approved contract;
- plan binds contract, schema, router, planner, validator and admission policy digests;
- input digest and question/request identity match;
- plan expiry, replay and idempotency rules work;
- unauthorized, stale, malformed or mismatched plan is rejected before handler;
- handler invoked exactly once for one accepted execution;
- validator runs for every output;
- validator failure blocks release;
- needs_review is preserved through the final response and UI;
- no result is labelled independently verified without an oracle receipt;
- unknown capability never falls back to an unrelated handler;
- execution failure does not produce a fabricated lesson/calculation result.

Add explicit end-to-end tests for each current 55 direct matrix case only where its routing disposition permits direct natural-language routing. For structured-only cases, construct a schema-valid structured route and separately prove the free-text router refuses to invent the payload. The target is not necessarily 58 LLM-routable capabilities; the target is 58 explicit safe dispositions.

## 9. Layer E — independent correctness

Classify each capability's semantic evidence:
- exact independent oracle;
- independent numerical library;
- property/metamorphic invariants;
- authoritative reference;
- qualified human review;
- no independent oracle available.

Rules:
- never call the same handler twice and label the second result independent;
- prefer a different algorithm/library and document shared assumptions;
- record versions and tolerance;
- compare intermediate values where useful, not only final rounded output;
- use metamorphic tests for transformations that should preserve known invariants;
- include dimensional analysis for physical quantities;
- keep factual evidence provenance separate from numeric calculation correctness.

Examples:
- Mathematics: SymPy/Z3 or independently derived exact solutions; test singular/degenerate equations.
- Statistics: SciPy for test statistics/distributions and independently calculated descriptive measures; test constant arrays, ties, missingness and sample conventions.
- Physics/Engineering: Pint for units plus independently derived equations; dimensional invariants and limiting cases.
- Chemistry: RDKit/ChemPy/Cantera may act as independent libraries only when algorithmic overlap and mechanism assumptions are documented; chemical reference datasets needed for validation.
- Geography: independent geodesic implementation/reference for distance and polygon edge cases.
- Software analysis: known vulnerable/safe code corpus and AST-level expected findings; no code execution.
- Legal/health/social claims: authoritative sources and expert review; structural calculators alone cannot verify truth or appropriateness.

A successful execution test is not an independent correctness test.

## 10. Layer F — resource, security and operational tests

Per resource profile:
- payload byte limit;
- decoded object/array/AST limits;
- CPU/wall-clock timeout;
- peak RSS;
- concurrency admission;
- cancellation propagation;
- dependency cold-start;
- worker failure/retry semantics;
- queue saturation behavior;
- maximum output size;
- deterministic cleanup and no temporary-file leakage.

Adversarial cases:
- huge integers and extreme decimals;
- NaN/Infinity and overflow;
- deeply nested objects and recursive expressions;
- malformed SMILES/formulas;
- huge AST/token sequences;
- pathological regex or expression strings;
- ragged arrays and high-cardinality categories;
- invalid Unicode/NUL;
- duplicate/replayed plan;
- stale contract digest;
- alias collision;
- validator unavailable;
- dependency import failure;
- worker killed mid-execution.

No arbitrary production benchmark threshold should be invented. First measure on the exact target runtime, then define SLO and hard rejection thresholds with a safety margin.

## 11. Shadow-routing design

Shadow mode compares the proposed canonical contract path against the legacy route without executing two handlers:
1. Run legacy router/planner decision.
2. Run new contract-backed selection using the same captured request and deterministic fixture.
3. Compare canonical subject, capability ID, extracted values, clarification decision and rejection reason.
4. Do not call either handler in shadow mode.
5. Record only privacy-safe digests and bounded diagnostic codes.
6. Categorize mismatch: legacy-only, new-only, different capability, different payload, different clarification, schema gap, alias issue.
7. Keep legacy path authoritative until all mismatches are explained and owner-approved.

For expensive or stateful operations, never dual-execute. Shadow compares plans only.

## 12. Canary and rollback

Google SRE describes canary as a partial, time-limited exposure with control population and evaluation; it recommends representative traffic and multiple service indicators, not success rate alone. It also warns that synthetic load does not cover all real-world state/traffic. Source: https://sre.google/workbook/canarying-releases/.

Recommended staged rollout after approval:
- Stage 0: offline fixtures and CI only.
- Stage 1: shadow plan comparison, zero new handler execution.
- Stage 2: internal-only canary on a small allowlisted cohort.
- Stage 3: low-risk R0 capability canary, one capability at a time.
- Stage 4: expand only after representative volume/time and no unexplained mismatch.
- Stage 5: wider rollout with automatic kill switch.

Canary metrics:
- route mismatch rate;
- schema rejection and invalid-output rate;
- 5xx/timeout/cancellation rate;
- p50/p95/p99 latency;
- peak RSS/CPU and queue wait;
- dependency failure/cold start;
- validator blocked/needs_review distribution;
- learner-visible correction/report rate;
- privacy/security incident signals.

Rollback triggers must be capability-specific and explicit. On rollback, disable the new capability route and restore the previous contract snapshot; do not delete historical evidence. Avoid multiple simultaneous canaries because signal attribution becomes difficult.

## 13. Tool evaluation — avoid unnecessary dependencies

- Hypothesis: useful for property-based generation and shrinking counterexamples. Adopt only if the current test stack does not already provide equivalent property tests; do not add it merely for a larger test count. https://hypothesis.readthedocs.io/en/latest/
- Schemathesis: useful when MindLoom exposes stable OpenAPI 3.1 API operations and request/response schemas; it can generate positive/negative cases and test workflows. It does not replace internal engine tests, independent numerical oracles or pedagogical evaluation. Do not add before API schema is canonical and current endpoint coverage is known. https://schemathesis.readthedocs.io/en/stable/ and https://schemathesis.readthedocs.io/en/stable/reference/checks/
- pytest/unittest: preserve existing test conventions unless an evidence-based migration case is demonstrated.
- No new dependency is approved in this research batch.

## 14. Acceptance gates and reporting

Phase 1 gate:
- 25/25 deterministic manifests;
- 58/58 declarations inventoried;
- 58/58 explicit disposition;
- 58/58 either typed contract or intentionally declaration-only/blocked;
- router set equals approved LLM-selectable set;
- validator has explicit structural/semantic policy for every executable capability;
- direct matrix 55/55 unchanged, plus three missing declarations either receive real tests or are explicitly blocked/deferred;
- every active selectable capability has at least one end-to-end route test;
- every structured-only capability has a test proving free-text does not fabricate missing data;
- no unexplained shadow mismatch;
- all tests have reproducible fixtures and provenance;
- oracle/resource/assurance coverage reported separately.

Do not state "100% capability coverage" unless the denominator is explicit and all required layers pass. Report a vector such as manifest=25/25, declaration_inventory=58/58, direct_execution=55/58, router_selectable=x/y, E2E=x/y, independent_oracle=x/y, resource_benchmarked=x/y.

## 15. Next batch

Batch 206 — inspect current API/OpenAPI/lesson response boundary and design the canonical contract-to-HTTP/Frontend compatibility mapping, including how review/verification status survives into the learner board. No source changes before approval.

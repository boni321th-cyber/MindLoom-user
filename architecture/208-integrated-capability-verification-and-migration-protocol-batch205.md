# Integrated Capability Verification Harness and Migration Protocol

Document ID: MINDLOOM-ARCH-TEST-HARNESS-208
Research batch: 205
Status: IN_RESEARCH / DRAFT — design only; no tests or source modified.
Baseline: main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.
Related: 205 capability parity audit, 206 exact inventory, 207 disposition register.

## 1. Current evidence boundary

The current tests/test_subject_engine_capability_matrix.py has 55 explicit direct execution cases and calls GlobalCore.route. Its helper asserts top-level success, subject, executed status and result.ok. This is a useful direct handler smoke/contract matrix. It does not call QuestionRouter, TaskPlanner, ExecutionOrchestrator or EngineOutputValidator as one integrated learner request. It also does not prove independent correctness for all 55 outputs.

The existing matrix includes 25 subjects. It has test fixtures, not curriculum or production learner data. Do not turn these fixtures into product seed data.

## 2. Test layers — keep separate

L0 Manifest invariants:
- all 25 subject IDs unique and stable;
- each manifest deterministic and sorted;
- manifest-only inspection does not load optional handler/dependency;
- no duplicate capability ID within a subject;
- aliases do not shadow canonical IDs;
- capability count derived from source manifests, never copied as a constant.

L1 Direct execution:
- preserve the 55 current cases;
- add direct coverage for Chemistry molecule_analysis, Chemistry chemical_equilibrium and Statistics one_sample_t_test only after inspecting handler assumptions and required data;
- test each capability's required-field behavior, malformed type, missing field and explicit disabled/build-required states;
- test that repeated calls are deterministic where the contract says deterministic.

L2 Schema contract:
- validate every input and output against its pinned schema dialect;
- reject unknown keys unless explicitly allowed;
- distinguish omitted, null, false, zero and empty collection;
- enforce units, bounds, finite numbers, array length, nesting, byte size and parser grammar;
- prove schema digest and contract digest determinism.

L3 Router grounding:
- LLM output can select only a registry ID;
- reject invented IDs and unsupported subject aliases;
- extracted values must be present in original text or separately confirmed fields;
- missing required values trigger clarification or domain_query, not guessed defaults;
- test prompt injection inside student question and untrusted structured text;
- test ambiguity and conflicting values;
- use deterministic mocked AI outputs for tests; do not make paid/live provider calls in unit CI.

L4 Planner and plan integrity:
- plan binds capability contract digests, input digest, question digest, router/planner/validator/admission policy digests, request ID and expiry;
- stale manifest/policy, changed payload, changed question, expired plan and subject mismatch are rejected;
- no handler reference is accepted from model-generated content.

L5 Orchestrator integration:
- route → plan → admission → lazy load → execute → output validation;
- prove every approved LLM-selectable capability reaches execution;
- prove every SIO capability requires structured payload and does not silently route from partial natural language;
- blocked capabilities never reach handler load;
- validate cancellation, timeout, concurrency and dependency failure;
- test repeated/idempotent and non-idempotent behavior separately;
- ensure failures do not leak stack traces, secrets or learner content.

L6 Validator and release:
- every active capability has a structural policy;
- each capability has explicit semantic assurance level;
- independent oracle receipts are required for verified numerical/scientific claims;
- needs_review remains visibly distinct from verified;
- validator unavailable fails closed for capabilities requiring it;
- a handler cannot self-assert its verification result.

L7 Browser/API contract:
- stable response shape and compatibility;
- release state, warnings and evidence are preserved through API serialization;
- frontend cannot infer verified status from HTTP 200 or display_allowed;
- accessibility, localization and lesson rendering are tested separately from numerical correctness.

L8 Resource/security:
- hard wall-clock timeout and CPU/memory/size limits enforced at an isolation boundary;
- cancellation and worker termination are tested;
- adversarial parser inputs, deep nesting, giant arrays, pathological ASTs and solver blowups are bounded;
- dependency cold-start/import and concurrency measured on target deployment;
- no learner Python code executes in the API process.

## 3. Coverage report dimensions

Do not produce a single misleading percentage. Each capability row should report:
- declaration: present/absent;
- schema: input/output complete or incomplete;
- direct execution: covered/not covered;
- boundary/property tests: covered/not covered;
- router: selectable/clarification/SIO/internal/blocked;
- planner: plan created/rejected as expected;
- orchestrator: integrated pass/fail/not run;
- validator: structural policy present/absent;
- assurance: A0/A1/A2/A3 and receipt evidence;
- resource: measured/unmeasured and enforcement status;
- rights/privacy: reviewed/unreviewed;
- release: blocked/needs_review/verified under approved policy.

A capability is not "production-ready" because all unit tests pass. It requires schema, integration, assurance, security, resource and release evidence.

## 4. Independent oracle protocol

For each A1 capability:
1. Freeze a written mathematical/domain definition and conventions before writing expected values.
2. Select an oracle implemented independently from the production handler.
3. Pin oracle package/version and configuration.
4. Create hand-calculated reference fixtures for simple/boundary cases.
5. Add randomized/property tests with reproducible seeds and saved failing examples.
6. Compare with justified absolute/relative tolerances and unit conversions.
7. Include edge cases: zero, negative where legal, boundary values, singularity, empty/missing, overflow and malformed values.
8. Record input digest, handler version, oracle version, output digest, tolerance, environment and result.
9. If oracle unavailable or conventions disagree, do not mark verified; return needs_review or block.
10. Avoid correlated implementations: two libraries sharing the same underlying routine or same formula copy do not automatically provide independent evidence.

For factual A2/A3 capabilities, a computational oracle is not enough. Store source provenance, version/date, jurisdiction/population, claim scope, conflicts and review decision.

## 5. Deterministic CI strategy

- Unit CI: no live internet, no paid model/provider call, no database writes.
- Provider/router tests use deterministic stubs that model valid, malformed, refusal, timeout and injection outputs.
- Oracle dependencies are optional test extras only when they are genuinely needed; do not install a large scientific stack for every API test.
- Use small pure-Python reference implementations only as test oracles when they are genuinely independent and reviewed; avoid copying production formulas verbatim.
- Separate slow/property/resource tests into scheduled or gated jobs, with fixed seeds and bounded runtime.
- Record test environment and dependency versions.
- No fake passing tests, mocked output as proof of real engine capability, or test-only production branches.

## 6. Shadow migration protocol

Stage A — freeze baseline:
- record main SHA, exact manifests, current router and validator policy digests, response fixtures and all 55 direct cases;
- do not mutate main.

Stage B — additive contract shadow:
- create versioned schema/contract artifacts on a separate implementation branch after approval;
- continue old runtime as source of truth;
- generate shadow catalogue and compare exact ID, required fields, adapter binding and schema readiness.

Stage C — router shadow:
- evaluate the new deterministic registry-based policy against the existing router selection without executing twice;
- compare selected ID, subject, payload, missing fields, grounding result and rejection reason;
- any unexplained mismatch blocks canary.

Stage D — validator shadow:
- run new structural schema validation alongside current validator;
- run independent oracle only in test/staging, not by duplicating expensive production executions;
- compare release states; never silently downgrade needs_review to verified.

Stage E — narrow canary:
- only approved low-risk A0/A1 capabilities with measured budgets;
- per-capability kill switch and previous policy snapshot;
- no dual execution for non-idempotent, costly or externally side-effecting operations;
- monitor error, latency, memory, timeout and mismatch rates.

Stage F — expand and retire:
- add SIO capabilities via explicit form/payload support;
- expand LLM-selectable IDs only after grounding and schema tests;
- remove old hardcoded lists only after generated policy parity is proven and rollback window expires.

## 7. Rollback and recovery

Rollback target is the previous immutable contract/policy snapshot, not an ad hoc code edit. Each release records contract set version, manifest digest, router/validator/admission policy digests and compatible handler versions.

On mismatch, schema failure, elevated error rate, timeouts or resource pressure:
- stop new admission for affected capability;
- preserve completed safe results with their original assurance label;
- cancel or terminate in-flight work according to idempotency policy;
- route to conceptual explanation/clarification if safe;
- restore prior policy snapshot;
- do not retry side-effecting operations without idempotency confirmation;
- retain a privacy-safe audit record.

Database changes, if any are later needed, require separately reviewed versioned migrations and staging validation. This phase has no database migration requirement established by evidence; do not invent one.

## 8. Acceptance gates for the next implementation phase

1. 25/25 manifest snapshots deterministic and lazy.
2. 58/58 declarations have disposition and owner; incomplete schema is explicit.
3. 55 existing direct cases remain green; 3 missing declarations get reviewed direct cases or documented blocked disposition.
4. 100% of active IDs have typed input/output schema or are declaration_only/blocked.
5. Router policy equals approved LLM-selectable set; SIO is not silently exposed.
6. Validator covers every active ID with structural and semantic assurance policy.
7. Integrated route/planner/orchestrator/validator tests cover all approved selectable IDs.
8. A1 capabilities have independent oracle receipts for their declared test domains.
9. A2/A3 capabilities have source/review and scope controls.
10. Runtime limits are measured and enforced before production admission.
11. Rollback, kill switch and policy digest mismatch are exercised.
12. No unexplained shadow mismatch remains.

## 9. External standards

- JSON Schema 2020-12 is the current published JSON Schema specification; Core and Validation are separate: https://json-schema.org/specification
- OpenAPI 3.1.2 Schema Object uses the JSON Schema 2020-12 base plus OAS vocabulary; format behavior may be annotation-only and is not a substitute for semantic validation: https://spec.openapis.org/oas/v3.1.2.html
- OpenAPI 3.2.1 is published; choose a version compatible with the framework and tooling rather than upgrading automatically: https://spec.openapis.org/oas/v3.2.1.html

## 10. Status and next batch

IN_RESEARCH / DRAFT. This is a test and migration design only. No tests were run in this batch and no code, test, dependency, database, migration, PR, merge or deployment changed.

Next Batch 206: perform a source-level audit of each of the 58 handlers for actual field validation, output shape, numerical edge cases, dependency imports and resource hazards. Prioritize the three uncovered declarations and all A3/blocked capabilities. This is still read-only research until approval.

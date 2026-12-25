# 127 — Deterministic Lesson API Route Tests & Explicit Subject Selection Policy (Batch 124)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 124 — Lesson route integration and subject-selection semantics  
**Document ID:** MINDLOOM-LESSON-ROUTE-SUBJECT-POLICY-127  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded behavior specification and test design  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 116–126  
**Scope:** define deterministic end-to-end tests for `POST /api/lesson` and a safe policy for explicit subject selection when QuestionRouter proposes a direct subject capability.  
**Change type:** Documentation only. No application code, tests, workflows, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive result

The API path can be tested end-to-end without a live AI provider:
- TestClient sends the same public payload as the browser (question + subject);
- a deterministic FakeAI returns a controlled QuestionRouter JSON proposal;
- a deterministic lesson generator returns a valid three-step lesson;
- the real TaskPlanner, ExecutionOrchestrator, GlobalCore, subject handler and output validator run;
- guest mode avoids Supabase persistence;
- rate limiting can be isolated with a test-only stub.

The existing API currently has a behavior bug for direct capabilities: any explicitly selected dedicated subject replaces the model-proposed direct capability with `domain_query`. This prevents normal UI selection from reaching direct subject calculators.

A safe correction must not blindly preserve every model-proposed capability. It must resolve the capability against the selected subject's CCM entry and validate the payload. The explicit subject is authoritative; the capability's actual registered owner is authoritative; the LLM's subject/capability proposal is not trusted by itself.

---

## 1. Current API route behavior

Source: `api/index.py`, main blob `c288ab37654eb93cd88c575644b135dcce62fdee`.

### 1.1 Current request

`POST /api/lesson` accepts LessonRequest:
- question;
- subject (default general);
- optional level.

The browser sends only question and subject.

### 1.2 Current route path

1. guest/auth decision;
2. rate limit;
3. `_create_lesson`;
4. QuestionRouter analyzes the question;
5. explicit subject selection may overwrite route subject/capability;
6. TaskPlanner builds a declaration-bound plan;
7. ExecutionOrchestrator validates the plan and executes shared/subject tools;
8. AIEngine generates the lesson using execution context;
9. guest result returns without Supabase session persistence.

### 1.3 Current override defect

Current logic:
- if selected_subject != general, route.subject is overwritten;
- if selected_subject is one of 25 dedicated subjects, engine_capability is unconditionally changed to domain_query and payload to original query;
- otherwise capability/payload are cleared.

This means the direct capability proposal is discarded even when it belongs to the same selected subject and contains all grounded inputs.

Examples:
- learner chooses Physics and asks for linear kinematics → proposed `linear_kinematics` is replaced with `domain_query`;
- learner chooses ICT and asks for base conversion → proposed `base_conversion` is replaced with `domain_query`;
- learner chooses Mathematics and asks a polynomial equation → direct `linear_equation` is replaced; TaskPlanner may instead plan the shared `symbolic_math` path from the retained equation field.

The issue is not that subject selection should be ignored. The issue is that subject selection currently destroys a valid same-subject capability instead of validating its ownership and schema.

---

## 2. Proposed explicit subject-selection resolver

Introduce a pure, deterministic policy in the architecture before changing route code. It must use CCM lookup, not a hard-coded subject/capability mapping.

### 2.1 Inputs

- explicit_subject: user-selected UI subject (or general);
- proposed_subject: QuestionRouter subject;
- proposed_capability_id: exact proposed direct capability or empty;
- proposed_payload: proposed payload object;
- original_question reference (not raw value in logs);
- route intent;
- CCM resolver result;
- schema/grounding validation result;
- shared-tool candidates extracted separately (expression/equation/graph).

### 2.2 Output

A server-owned RouteResolution object:
- canonical_subject;
- route_mode: auto / explicit_subject / clarification / conceptual;
- capability_id (namespaced);
- normalized_payload;
- schema_ref;
- manifest_digest;
- route_decision_code;
- clarification_required;
- reason_code.

The LLM cannot set route_decision_code, schema validity, manifest digest or admission state.

### 2.3 Policy rules

**Rule A — explicit_subject = general**
- preserve automatic subject detection;
- resolve any direct capability only against the proposed canonical subject's CCM;
- preserve independent shared tools when intent/grounding permits;
- invalid direct capability fails closed.

**Rule B — explicit dedicated subject selected**
- selected subject is authoritative;
- look up the proposed capability in the selected subject's CCM;
- if it is owned by the selected subject and payload passes strict schema + source-grounding checks, preserve it;
- proposed_subject may differ, but the capability must belong to the explicitly selected subject and the payload must be grounded in the question;
- if proposed capability belongs to another subject, do not execute it;
- if capability is absent, schema invalid, or required inputs are missing, use a clarification/conceptual fallback based on intent; do not guess missing values;
- preserve independent shared tools (safe arithmetic/symbolic/graph) only through their own global CCM entries and intent policies.

**Rule C — explicit global-AI subject (general/science)**
- do not execute a dedicated subject capability;
- allow shared global tools only when their own contract and grounding pass;
- otherwise use the selected global-AI subject for conceptual lesson generation.

**Rule D — subject alias**
- canonicalize aliases through the same CCM resolver;
- never compare raw aliases with canonical subject IDs;
- log canonical subject and alias resolution code, not user text.

**Rule E — unsupported/ambiguous selection**
- fail closed;
- ask a concise clarification or return safe route error;
- never silently switch to a different subject's capability.

### 2.4 Why not always fall back to domain_query?

For a conceptual question, domain_query is correct. For a numeric calculation with missing/invalid inputs, sending the same question to a general AI may produce a plausible but unverified numerical result. Therefore:
- conceptual route → domain_query;
- incomplete calculation → clarification;
- invalid/unavailable calculation capability → clarification or explanation-only response with explicit "calculation not executed" state;
- no invented values or silent approximation.

---

## 3. Route decision matrix

| Explicit UI subject | Router proposal | CCM ownership/schema | Expected resolution |
|---|---|---|---|
| general | physics:linear_kinematics | valid | auto subject Physics; preserve direct capability |
| physics | physics:linear_kinematics | valid | explicit Physics; preserve direct capability |
| ict | ict:base_conversion | valid | explicit ICT; preserve direct capability |
| physics | ict:base_conversion | valid for ICT only | reject direct capability; clarify or Physics domain query depending on intent |
| ict | physics:linear_kinematics | valid for Physics only | reject direct capability; clarify or ICT domain query depending on intent |
| physics | physics:linear_kinematics | missing time_s | clarification; no handler execution |
| physics | imaginary_capability | no CCM entry | fail closed; no handler execution |
| physics | empty capability, conceptual intent | none needed | Physics domain_query |
| physics | empty capability, calculate intent with missing required values | none | clarification; do not fabricate |
| mathematics | mathematics:linear_equation | valid | preserve direct capability; do not silently switch to shared symbolic solver |
| mathematics | expression only | shared safe_arithmetic contract valid | preserve shared arithmetic as separate global tool |
| science | physics:linear_kinematics | dedicated engine capability | do not execute dedicated Physics capability; use science/global AI or clarify |
| general | safe arithmetic expression | shared contract valid | execute shared safe_arithmetic |
| biology | global safe arithmetic expression | shared contract valid | shared arithmetic may execute; Biology remains lesson subject |
| selected alias "geo" | geography:great_circle_distance | valid | canonical Geography; preserve capability |

The route matrix is a policy proposal, not current behavior.

---

## 4. Deterministic API integration test harness

### 4.1 Test doubles

Use:
- FakeAI client whose completion returns a fixed JSON proposal;
- FakeAI.generate_lesson returns a deterministic valid lesson with at least three steps;
- real TaskPlanner;
- real ExecutionOrchestrator;
- real GlobalCore;
- real output validator;
- test-only rate-limit bypass or isolated limiter state;
- no authorization header, so the route exercises guest mode;
- no external API keys or network calls.

Do not mock the orchestrator in the principal end-to-end test; otherwise the test cannot prove capability execution.

### 4.2 Test arrangement

A deterministic test fixture should:
1. import the FastAPI app;
2. patch the AI factory to return FakeAI;
3. patch rate-limit enforcement to a test-safe no-op or isolated counter;
4. send `POST /api/lesson` using the browser's actual request shape;
5. assert response status and lesson structure;
6. inspect route, plan and engine_execution;
7. assert exact capability ID and output validation state;
8. assert no database write occurred in guest mode.

Use test cleanup to restore monkeypatches and avoid leaking the cached GlobalCore/AI object between cases.

### 4.3 No hidden external side effects

The test must not:
- call Groq/Gemini;
- use real Supabase;
- call Render/Vercel;
- persist learner sessions;
- invoke voice generation;
- download models;
- write persistent benchmark artifacts.

---

## 5. Required API integration tests

### 5.1 Current behavior characterization tests

Before changing code, capture current behavior:
- explicit Physics selection overwrites direct kinematics capability to domain_query;
- explicit ICT selection overwrites base_conversion to domain_query;
- general selection preserves model-proposed direct capability;
- unknown direct capability is discarded by QuestionRouter or rejected by planner;
- missing direct input is not executed;
- guest request does not persist session.

These are characterization tests for the current source, not desired long-term behavior.

### 5.2 Post-policy acceptance tests

After owner approval and implementation:
1. explicit Physics + valid kinematics → linear_kinematics executes once;
2. explicit ICT + valid base conversion → base_conversion executes once;
3. explicit Physics + ICT capability → no ICT handler execution;
4. explicit ICT + Physics capability → no Physics handler execution;
5. explicit Physics + missing time → clarification/no calculator execution;
6. explicit Physics + unknown capability → fail closed;
7. explicit Mathematics + valid linear equation → direct subject capability retained;
8. explicit Mathematics + expression-only arithmetic → shared safe_arithmetic route remains available;
9. explicit Biology + safe arithmetic expression → shared tool may execute while lesson subject remains Biology;
10. explicit Science + dedicated Physics capability → dedicated Physics handler does not execute;
11. general + Physics proposal → automatic Physics route preserved;
12. subject alias → canonical resolver and manifest digest match.

### 5.3 No duplicate execution

For every case:
- count handler invocations;
- assert exactly one invocation for valid capability;
- assert zero invocation for invalid/mismatched payload;
- ensure shadow validation never causes a second handler invocation;
- ensure retries are explicit and bounded, not implicit duplicate calls.

---

## 6. API response contract for routing

The response should distinguish:
- `route_decision`: direct_capability / conceptual / clarification / no_capability;
- `requested_subject`;
- `resolved_subject`;
- `capability_id` (namespaced or null);
- `execution_status`: not_attempted / admitted / executed / failed / blocked;
- `schema_validation_status`;
- `output_validation_status`;
- `release_decision`.

Do not expose internal stack traces or dependency paths. Keep existing `route`, `plan` and `engine_execution` fields compatible during migration, adding versioned fields first if needed.

The learner-facing message must be pedagogical:
- if a required quantity is missing, ask for that quantity;
- if a calculator is unavailable, explain that the calculation was not executed;
- never present the LLM's guessed numeric result as an engine-verified result.

---

## 7. Migration and rollback

1. Add pure subject-selection policy specification and unit tests.
2. Add characterization tests for current behavior.
3. Add post-policy tests in a separate change.
4. Run shadow policy without changing current route output.
5. Compare decisions for explicit-subject users.
6. Review any capability ownership mismatches.
7. Owner approves behavior change.
8. Enable new resolver.
9. Monitor route decision/error counts.
10. Roll back resolver flag if wrong-subject execution, false clarification or lost valid calculation is detected.

No production feature flag or behavior change is created in this document.

---

## 8. Open decisions

- CCM-D55: when explicit subject conflicts with model-proposed subject but the capability belongs to the explicit subject, should capability ownership + grounded payload be sufficient to preserve it? Proposed yes.
- CCM-D56: for incomplete calculation, clarification vs conceptual explanation-only fallback. Proposed clarification by default.
- CCM-D57: whether same-subject direct capability should take precedence over shared symbolic solver when both could solve the task. Proposed direct subject capability when its schema/verification policy is admitted; otherwise shared tool only if its contract explicitly applies.
- CCM-D58: which response fields can be added without breaking current frontend consumers.
- CCM-D59: test-only rate-limit isolation strategy for deterministic API tests.
- CCM-D60: explicit owner approval gate for subject-selection behavior change.

---

## 9. Exit state

| Evidence | Status |
|---|---|
| Current API route behavior | SOURCE_CONFIRMED |
| Explicit-subject direct-capability override | SOURCE_CONFIRMED |
| Resolver policy | PROPOSED |
| Route decision matrix | PROPOSED |
| FakeAI/TestClient harness | DESIGN ONLY |
| Successful full API lesson route test | NOT PRESENT IN CURRENT TEST FILE |
| Cross-subject capability rejection at API boundary | NOT ESTABLISHED |
| Guest no-persistence route test | NOT ESTABLISHED |
| Handler invocation count test | NOT ESTABLISHED |
| Tests run | NO |
| Application code changed | NO |
| Production behavior changed | NO |

**Final status:** IN_RESEARCH / DRAFT. The API test harness and subject-selection semantics are documented; implementation remains unapproved.

---

## References

1. MindLoom `api/index.py`, `app/page.tsx`, `question_router.py`, `task_planner.py`, `execution_orchestrator.py`, main commit `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`.
2. Existing `tests/test_vercel_api.py`, `tests/test_question_router.py`, `tests/test_task_planner.py`, `tests/test_execution_plan_binding.py`, `tests/test_output_validator.py`.
3. FastAPI TestClient: https://fastapi.tiangolo.com/tutorial/testing/
4. Pydantic validation model configuration: https://docs.pydantic.dev/latest/concepts/config/

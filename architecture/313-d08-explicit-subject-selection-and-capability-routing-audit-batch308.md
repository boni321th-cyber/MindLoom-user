# D-08 Explicit Subject Selection and Capability Routing Audit: Subject Ownership, Grounding and Retrieval Fallback — Batch 308

**Document ID:** MINDLOOM-ARCH-313  
**Research batch:** 308  
**Status:** IN_RESEARCH / DRAFT — routing source/test audit; no routing changes  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 238, 266, 304, 305, 308, 309 and 312

---

## 1. Executive result

The current routing design has strong safeguards against ungrounded model-supplied capability values and cross-subject capability execution, but the explicit-subject API override is more restrictive than the recorded D-08 default.

Current behavior:
- QuestionRouter only accepts a subject capability if it appears in the manually maintained contract for the model-selected subject and every required/optional payload field is present and grounded in the student's question.
- TaskPlanner checks that each requested capability exists in the selected subject's live catalog.
- ExecutionOrchestrator rechecks plan subject, question, manifest hash, action/capability consistency and exact route candidates before execution.
- A cross-subject capability not declared in the selected subject's catalog is rejected before tool execution.
- However, when the learner explicitly selects a dedicated subject in LessonRequest, _create_lesson always overwrites any model-selected capability with domain_query and the complete question. It does not preserve a valid same-subject grounded calculation capability.

This is safe against cross-subject execution but can discard a valid same-subject calculation. It is inconsistent with the recorded D-08 default: preserve a valid same-subject grounded capability; reject cross-subject ownership; otherwise use subject-scoped retrieval or clarification.

**D-08 conclusion:** ownership/plan safeguards exist, but the explicit subject-selection branch needs a more precise policy and integration tests. D-08 remains PENDING.

## 2. Canonical D-08 owner decision

Document 238 records:
- selected subject constrains capability owner;
- preserve a valid same-subject grounded capability;
- reject cross-subject tool ownership;
- fallback to subject-scoped retrieval/clarification.

The alternative "always force retrieval for explicit subject" is listed as the less-preferred option. Current API behavior effectively implements that alternative for dedicated explicit subjects.

## 3. Source snapshot and inspected files

Main branch verified at:
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

| File | Blob SHA | Role |
|---|---|---|
| api/index.py | c288ab37654eb93cd88c575644b135dcce62fdee | explicit subject override and API request |
| src/engines/question_router.py | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | LLM classification, contracts and grounding |
| src/engines/task_planner.py | c0eaedb5f42f33ab292735fbf6defce3f5169e42 | manifest-bound capability plan |
| src/engines/execution_orchestrator.py | fetched from main during this audit | plan validation and execution dispatch |
| src/engines/capability_catalog.py | fec7fbb5365bc224d9609f020cc9f830e32f90c7 | subject capability membership |
| src/engines/global_core.py | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | subject factory/alias resolution |
| tests/test_question_router.py | 758bf37f610225b7748d20e751b7f22721d224d1 | grounding tests |
| tests/test_task_planner.py | 0a4b299d9dfa61bbd13aa635b7385c9a1f866eb1 | plan membership tests |
| tests/test_execution_plan_binding.py | 819248f95906ab3df9ad45ef254e1936bda227ca | execution plan integrity tests |
| tests/test_vercel_api.py | b998a84850a28334ef4d3602b19860d061382d97 | API entrypoint test |

No request was sent and no code/tests were executed.

## 4. QuestionRouter safeguards

Source: src/engines/question_router.py.

### 4.1 Subject/capability contract

The router prompts the model to:
- choose a supported subject;
- use an exact engine capability ID from _ENGINE_CONTRACTS;
- include every required field and no undeclared fields;
- use only values explicitly present in the student's question;
- never infer missing values;
- use domain_query with the complete original question when no supported calculation applies;
- treat shared tools as global tools, not subject engines.

The contract map has 25 subject entries. This is a manually maintained router contract, separate from CapabilitySpec and the catalog.

### 4.2 Payload grounding

After model output, the router:
- checks the subject against _ALLOWED_SUBJECTS;
- normalizes math to mathematics;
- looks up the capability only within that subject's contract;
- checks required keys are present and keys are a subset of required+optional;
- extracts numeric literals from the original question (including Bengali digit translation);
- tracks repeated numeric occurrences with a Counter;
- checks numeric payload values against literal occurrences;
- checks string payload values against normalized question text;
- recursively checks lists and dictionaries;
- clears engine_capability and engine_payload when validation fails.

This is a useful anti-invention control. It is not a typed schema or proof that each numeric value is assigned to the semantically correct field. For example, it proves a number appears in the question, not that the model mapped the correct number to the correct physical variable or unit. Handler validation and independent correctness checks remain necessary.

### 4.3 Subject normalization caveat

As Batch 304 found:
- math is allowed and normalized to mathematics;
- geo is rejected by the allowlist before the later geo normalization branch;
- other GlobalCore aliases are not accepted by the router.

D-04 registry resolution is a prerequisite for fully consistent subject selection.

## 5. Explicit API subject override

Source: api/index.py, _create_lesson.

The flow is:
1. QuestionRouter.understand(payload.question) classifies the question and may return a grounded engine_capability.
2. selected_subject = payload.subject.strip().lower().
3. If selected_subject != general, route.subject is overwritten with selected_subject.
4. If selected_subject is a dedicated engine ID, the API unconditionally sets:
   - engine_capability = domain_query;
   - engine_payload = {"query": payload.question}.
5. Otherwise (for general/science), it clears the subject engine capability and payload.
6. TaskPlanner and ExecutionOrchestrator receive this modified route.

The code does not compare the model-inferred subject with the selected subject before clearing the capability. It does not preserve a capability even when:
- model subject equals selected subject;
- capability is registered for that subject;
- all required inputs were grounded;
- payload passed the router's checks.

Example:
- learner explicitly selects physics;
- question asks for a fully specified linear-kinematics calculation;
- QuestionRouter returns subject=physics, engine_capability=linear_kinematics and a grounded payload;
- API replaces that valid candidate with domain_query.

This behavior intentionally favors retrieval/lesson generation over direct subject execution. It is not the D-08 default recorded in Document 238.

## 6. Cross-subject ownership controls

### 6.1 Planner membership

TaskPlanner obtains capability_catalog(requested_subject), then derives declared capability IDs from that subject's catalog. add_candidate rejects a capability absent from the selected subject catalog.

Therefore a route with subject=biology and engine_capability=linear_kinematics should be rejected if linear_kinematics is not declared by the biology catalog.

### 6.2 Orchestrator plan binding

ExecutionOrchestrator._validate_plan:
- resolves the requested subject through capability_catalog;
- requires plan.subject to equal the catalog's canonical subject;
- requires plan.manifest_hash to match the current catalog;
- requires plan.question to match the route question;
- checks action and capability lists are valid and identical;
- requires response_generation;
- derives the exact executable candidate set from the route;
- requires planned executable actions to be a subset of the selected subject catalog;
- requires planned actions to equal the route-derived expected candidates.

This prevents a plan from adding, removing or changing the subject's executable candidate set after planning.

### 6.3 GlobalCore dispatch

For subject engine capabilities, ExecutionOrchestrator dispatches GlobalCore.route(subject, capability, payload). GlobalCore resolves the subject and calls that subject engine's execute method.

Shared tools are dispatched through EngineRegistry, not GlobalCore. The router prompt explicitly tells the model not to classify global tools as subject-engine capabilities.

### 6.4 Ownership conclusion

The combined router → planner → orchestrator → subject engine path is designed to block a capability that is not declared for the selected subject. This is stronger than relying on the LLM's subject label alone.

It does not eliminate all risks:
- router contracts are manually maintained and can drift;
- catalogue declarations do not prove handler correctness;
- capability IDs may collide across subjects unless D-03 identity is resolved;
- shared and subject capability scope must remain explicit;
- explicit API selection currently discards valid same-subject capabilities instead of preserving them.

## 7. General and science selection

LessonRequest defaults subject to general. _create_lesson treats general as automatic detection and leaves the router's subject/capability untouched.

If selected_subject is science:
- the API overwrites route.subject with science;
- science is not a dedicated engine factory key;
- the API clears engine_capability and engine_payload;
- TaskPlanner receives the global AI subject and plans response generation without a subject-engine capability.

This is a coherent global-AI fallback, provided the UI and API distinguish "automatic/general" from explicit dedicated subject selection.

## 8. Test evidence

### QuestionRouter tests
tests/test_question_router.py includes:
- math calculation and expression grounding;
- verbatim equation/graph expression extraction;
- physics linear_kinematics with explicit numeric values;
- rejection of an invented numeric value in a physics payload;
- non-core subject routing without a dedicated engine capability.

### TaskPlanner tests
tests/test_task_planner.py includes:
- a subject capability added to the plan;
- rejection of an imaginary capability not declared for biology;
- shared arithmetic tool planning under a biology subject;
- legacy math subject normalization.

### Execution plan binding tests
tests/test_execution_plan_binding.py includes:
- execute only planned shared capability;
- stale manifest rejection;
- mismatched plan question rejection;
- plan cannot omit route candidate;
- action/capability list parity;
- subject equation solver not duplicated as shared symbolic tool.

### API integration gap
The inspected tests do not call _create_lesson with:
- explicit physics + same-subject linear_kinematics route candidate;
- explicit physics + model-inferred chemistry capability;
- explicit subject plus a valid grounded capability that should be preserved;
- general/science versus dedicated subject selection across the full API path.

The test_vercel_api.py file does not establish this behavioral matrix.

No tests were run in this audit.

## 9. Recommended D-08 behavior contract

If D-08 is approved, use the following decision flow:

1. Resolve explicit user subject to one canonical registry identity (D-04).
2. Retain the original user-selected subject and the router-inferred subject separately.
3. If selection is general/automatic, use the router-inferred canonical subject.
4. If a dedicated subject was explicitly selected:
   - if router-inferred subject equals selected subject, and capability is declared for that subject, and payload is grounded/valid, preserve the candidate;
   - if inferred subject differs, do not execute the inferred subject capability;
   - if the question is still answerable as a conceptual subject question, use selected-subject retrieval with the full original question;
   - if the question explicitly requests a calculation whose subject/inputs conflict with selection, ask one concise clarification rather than silently switching subjects;
   - never run a capability owned by another subject.
5. If selected subject is general/science, route to the global AI path unless a separate approved rule exists.
6. TaskPlanner and ExecutionOrchestrator must independently verify canonical subject, capability scope, schema version and policy disposition.
7. Persist canonical subject and actual executed capability identity, not the model's unverified raw label.

This is a target contract only; no implementation is authorized.

## 10. Required tests before any behavior change

- explicit physics + grounded linear_kinematics preserves the same-subject capability;
- explicit physics + missing required value falls back to physics domain_query or clarification;
- explicit physics + inferred chemistry capability is not executed;
- explicit chemistry + inferred physics capability is not executed;
- capability absent from selected subject catalog is rejected before handler call;
- a shared tool is routed through EngineRegistry, never GlobalCore;
- tampered plan subject/question/manifest/action set is rejected before any execution;
- general and science remain global AI subjects;
- guest request with no Authorization retains public lesson behavior;
- invalid supplied Authorization does not fall back to guest;
- saved lesson subject matches the canonical selected subject;
- router/capability catalog parity is checked from one contract source after D-01/D-04 approval.

## 11. Findings

- SUBROUTE001 — QuestionRouter grounds candidate payload values against the original question and validates required/optional keys.
- SUBROUTE002 — TaskPlanner rejects capabilities absent from the selected subject catalog.
- SUBROUTE003 — ExecutionOrchestrator binds plan subject, question, manifest hash and exact route candidates before execution.
- SUBROUTE004 — explicit dedicated-subject API selection unconditionally overwrites a valid same-subject capability with domain_query.
- SUBROUTE005 — cross-subject model capability is discarded when a dedicated subject is explicitly selected; no cross-subject execution path was found in this flow.
- SUBROUTE006 — current API behavior matches the "always force retrieval" alternative rather than the D-08 recommended default.
- SUBROUTE007 — the inspected tests cover router grounding and plan integrity but not the explicit-subject API override matrix.
- SUBROUTE008 — numeric grounding proves literal occurrence, not semantic field assignment, units or scientific correctness.
- SUBROUTE009 — D-03 identity and D-04 registry inconsistencies remain upstream dependencies.

## 12. Current status

- D-08: PENDING — planner/orchestrator ownership gates exist; API override differs from recommended behavior.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No route, planner, orchestrator, API, test, persistence, source, merge or deployment changes.

## 13. Next batch

**Batch 309 — D-09 Capability Routing Disposition Audit: LLM-Selectable, Structured-Input-Only, Internal and Blocked States.**

- Reconcile all 58 capability dispositions with actual router contracts, catalog declarations, planner admission and validator behavior.
- Identify capabilities that are declared but not model-selectable, and any selectable capabilities without matching validator policy.
- Separate declaration, route eligibility, runtime admission and correctness assurance.
- Documentation-only; no allowlist, policy, schema, code or test changes.

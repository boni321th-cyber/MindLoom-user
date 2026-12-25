# 122 — Main-Branch Route/Client Compatibility & Two-Capability Schema Pilot Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 119 — Main-source route/schema compatibility  
**Document ID:** MINDLOOM-ROUTE-SCHEMA-COMPATIBILITY-122  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — read-only main-branch source/test audit  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 116, 117, 118, 119, 120, 121  
**Scope:** verify where lesson inputs enter, how model-generated capability payloads reach execution, how subject selection changes routing, where schemas could be applied without breaking clients, and which two capabilities are suitable for a shadow-schema pilot.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive result

The main-branch audit confirms that the public learner API does **not** accept a capability ID or engine payload. The frontend sends only:
- `question`;
- `subject`.

The server then:
1. validates the LessonRequest;
2. asks QuestionRouter/LLM to propose a subject, capability and engine payload;
3. validates the proposed capability name, required/optional key set and rough value grounding;
4. lets TaskPlanner verify the capability is declared in the subject catalogue;
5. lets ExecutionOrchestrator validate the plan and call GlobalCore;
6. lets the subject engine check required key presence and invoke the handler;
7. lets EngineOutputValidator perform a limited set of recomputations or bounded-structure review;
8. generates the teaching lesson.

**The right first schema insertion point is after QuestionRouter has returned and before TaskPlanner plans/execution begins.** A second mandatory validation boundary must exist at the engine execution boundary (GlobalCore/subject engine) so internal callers cannot bypass it. A third output-schema boundary must run before output-validator release.

There is a critical UI interaction: when the learner explicitly selects a non-general subject, `api/index.py` replaces any model-selected direct capability with `domain_query`. Therefore current UI subject selection cannot reach a direct calculator through this route, even when the question includes all required values. Schema work must not hide or preserve this routing bug.

---

## 1. Exact main-branch evidence

### 1.1 Main revision

GitHub main branch resolved to:

`56bb17cee4f6416a10aa33e1bd8664a921ac86aa`

Audited file blob SHAs:
- `api/index.py`: `c288ab37654eb93cd88c575644b135dcce62fdee`
- `app/page.tsx`: `f7d68ad56c91dab01ecaef646b1252cc7ca33fc1`
- `src/engines/question_router.py`: `73ffaa5a51ca28481b00d205ad241b0b1187cf4b`
- `src/engines/task_planner.py`: `c0eaedb5f42f33ab292735fbf6defce3f5169e42`
- `src/engines/execution_orchestrator.py`: `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124`
- `src/engines/output_validator.py`: `8801dbb55406bb51b5f92f52933346db778960a6`
- `src/engines/capability_catalog.py`: `fec7fbb5365bc224d9609f020cc9f830e32f90c7`

### 1.2 Public request contract

Source: `api/index.py`, lines 61–64 and 353–375.

`LessonRequest` has:
- `question: str`, min length 1, max length 6000;
- `subject: str`, default general, regex allowlist;
- `level: str | None`, beginner/intermediate/advanced.

There is no public `capability_id` or `engine_payload` field. That is a useful boundary: the client cannot directly select arbitrary handlers through this endpoint.

However:
- the model has no explicit `ConfigDict(strict=True, extra="forbid")`;
- no `max_body_size` argument or RequestBodyLimitMiddleware was found in `api/index.py`;
- Pydantic's question max length is checked after the HTTP body has been read/decoded into an object;
- unrecognized top-level JSON fields are not explicitly rejected by this model.

The 6,000-character field limit is not a raw request-body byte limit. Add a transport-level body cap before JSON parsing; keep larger document/audio upload limits on separate routes.

### 1.3 Actual frontend request

Source: `app/page.tsx`, lines 345–348.

The browser sends:
`{ question: question.trim(), subject: selectedSubject }`

It does not send:
- level;
- capability ID;
- capability payload;
- schema version;
- manifest digest.

This means the model-generated payload is server-side data, not client-provided capability input. The schema gate must validate the model output before it becomes executable.

### 1.4 Explicit subject selection override

Source: `api/index.py`, lines 253–262.

If `selected_subject != "general"`, the API:
- overwrites `route.subject`;
- if it is a dedicated engine subject, unconditionally sets `engine_capability = "domain_query"`;
- sets `engine_payload = {"query": original_question}`;
- for global-AI-only subjects, clears the capability.

This overrides a valid direct capability selected by QuestionRouter. Consequently:
- learner chooses Physics and asks a fully specified kinematics calculation → direct `linear_kinematics` route is replaced by `domain_query`;
- learner chooses ICT and asks a base conversion → direct `base_conversion` route is replaced by `domain_query`;
- direct calculation routing is preserved only when subject selection remains general/automatic.

**This is a routing compatibility blocker, not a schema defect.** The eventual correction must preserve the explicit subject while retaining a direct capability only when it belongs to that subject and passes schema/grounding/admission checks. If it does not, use a deliberate clarification/conceptual fallback.

---

## 2. Route and validation pipeline

### 2.1 QuestionRouter

Source: `src/engines/question_router.py`.

The router owns a separate hard-coded `_ENGINE_CONTRACTS` mapping. It defines required and optional key sets for a subset of direct capabilities.

Confirmed route coverage:
- 22 of 27 direct capability IDs appear in the router contracts;
- the 31 shared helpers are not routed by this subject-capability mapping;
- three direct IDs are absent from both router and output validator;
- the exact crosswalk remains in document 117.

Router validation currently:
- checks required keys are present;
- checks keys are a subset of required ∪ optional;
- checks values are approximately grounded in the original question;
- consumes matching numeric tokens using a regex that recognizes simple signed integers/decimals after Bengali digit translation;
- recursively checks list/dict values by their values, but does not apply a capability-specific typed schema.

Consequences:
- no field-level numeric ranges or enum types are enforced centrally;
- numeric token extraction does not represent the complete Bangla/English scientific/grouped-number grammar;
- model-proposed list/object structures can pass key/grounding checks without satisfying nested handler shape;
- the router contract duplicates the manifest and can drift.

### 2.2 TaskPlanner

Source: `src/engines/task_planner.py`.

TaskPlanner:
- obtains the subject's capability catalogue;
- verifies that requested capability names are declared;
- builds planned actions;
- carries the engine payload forward.

It does not validate payload field types, nullability, numeric bounds, nested item structure or output contract. Catalogue declaration is not input validation.

### 2.3 ExecutionOrchestrator and GlobalCore

Source: `src/engines/execution_orchestrator.py` and existing subject engine code.

ExecutionOrchestrator:
- validates plan identity, subject, question and action list;
- derives the allowed action set from route/intent;
- calls GlobalCore for subject capability execution;
- passes the returned result to EngineOutputValidator.

The subject engine's `execute` checks only that required keys exist before loading/calling the handler. Unknown keys are accepted. Handler-local checks remain the final input defense, but are not a central typed contract.

**Required dual-boundary design:**
1. validate the router's candidate payload before planning (clear model error/clarification);
2. validate again immediately before handler invocation (defense against internal callers, stale plans or bypasses).

Do not rely on QuestionRouter as a security boundary.

### 2.4 EngineOutputValidator

Source: `src/engines/output_validator.py`.

Current behavior:
- requires result object with `ok is True`;
- independently recomputes selected deterministic capabilities: linear kinematics, projectile motion, work/energy, market equilibrium, price elasticity, great-circle distance and base conversion;
- performs structural/finite-value checks for a larger set of subject capabilities;
- structural-only results are marked `needs_review`, not independently verified;
- output schema is not generated from the capability catalogue;
- declared EngineCapability.output_fields are not enforced as a full typed schema.

The independent checks are useful but remain hand-maintained, partial and separate from input schema metadata. They must be mapped into `validation_profile_id`, not silently copied into a second manifest.

---

## 3. Route/validator coverage and what it means

From the source crosswalk in document 117:

| Capability group | Count | Meaning |
|---|---:|---|
| Direct capabilities in both router and validator | 16 | Best initial end-to-end candidates, subject to UI override and schema gaps |
| Router only | 6 | May execute but output validator has no dedicated policy |
| Validator only | 2 | Validator knows names but router does not propose them |
| Missing from both | 3 | Not available through the ordinary direct route |
| Shared helper capabilities | 31 | Registered shared implementations but not in direct router/validator allowlists |

These are name-presence counts, not route execution or correctness counts.

Existing tests:
- `tests/test_question_router.py`: fake-LLM tests for route payload grounding and invalid-value discard;
- `tests/test_task_planner.py`: plan construction and declaration checks;
- `tests/test_output_validator.py`: selected independent recomputations and structural review;
- `tests/test_subject_engine_capability_matrix.py`: direct engine execution matrix;
- `tests/test_demand_driven_subject_engine.py`: lazy loading and required-key behavior;
- `tests/test_vercel_api.py`: health, empty question and question-length boundary.

No test in `tests/test_vercel_api.py` performs a successful `POST /api/lesson` through real route → planner → orchestrator → engine → output validator → lesson generation. The unit tests prove individual seams, not the complete learner request path.

---

## 4. Schema insertion points and data ownership

| Stage | Data owner | Contract to apply | Failure behavior |
|---|---|---|---|
| HTTP request | API | LessonRequest + raw body bytes/content type | 413/422 before LLM |
| LLM route result | QuestionRouter boundary | RouteProposal schema (subject, intent, capability candidate, payload object) | reject malformed proposal or ask clarification |
| Capability resolution | CCM resolver | Namespaced capability belongs to selected subject; enabled route policy | fail closed; no handler load |
| Payload | CCM input schema | Strict types, null/default, nested shapes, aggregate and cross-field rules | field-path validation result |
| Semantic normalization | domain normalizer | units, locale, source-grounded values, semantic role | clarify/unsupported; do not guess |
| Plan | TaskPlanner | exact manifest digest + schema versions + validated payload digest | stale plan rejected |
| Pre-handler | Runtime Admission | repeat schema validation, authorization, dependency and resource reservation | reject before handler load/invocation |
| Handler output | output boundary | capability-specific output schema and byte cap | block release/persistence |
| Correctness | validation profile | independent oracle or structural-only state | release state derived from evidence |
| Learner release | release policy | verified/needs-review/blocked with visible limitation | no false correctness claim |

The CCM owns immutable contract definitions. Runtime receipts own per-request evidence. Router output is only a proposal. The LLM must never set schema validity, oracle status, resource budget, execution class or production admission.

---

## 5. Two-capability shadow-schema pilot recommendation

The first pilot should test two different input shapes while keeping the existing public API request unchanged.

### Pilot A — physics:linear_kinematics

Why:
- 3 scalar numeric inputs;
- clear field types and unit dimensions;
- one nonnegative time constraint;
- t=0 has a nullable average_velocity output;
- existing router contract;
- existing independent recomputation in EngineOutputValidator;
- current handler rejects bool and non-finite inputs and checks derived finite outputs.

Candidate input contract:
- `initial_velocity_m_s`: finite JSON number; signed; unit m/s;
- `acceleration_m_s2`: finite JSON number; signed; unit m/s²;
- `time_s`: finite JSON number; minimum 0; unit s;
- no upper magnitudes until D01 resource/numeric evidence is approved;
- unknown keys rejected;
- booleans rejected as numbers.

Candidate output contract:
- success literal true;
- echoed inputs finite;
- final_velocity_m_s finite;
- displacement_m finite;
- average_velocity_m_s finite or null only when time_s=0;
- fixed equation/assumption identifiers or a versioned presentation mapping;
- output byte cap.

Existing limitation: the UI explicit Physics subject currently overrides this capability to domain_query. Pilot shadow evaluation must use the internal route/orchestrator harness or wait until subject-override correction is separately approved.

### Pilot B — ict:base_conversion

Why:
- mixed scalar/string inputs: digit string plus source/target base enums;
- deterministic input grammar and bounded output;
- existing router contract;
- existing independent recomputation in EngineOutputValidator;
- no optional native dependency;
- useful contrast with physical-unit semantics.

Candidate input contract:
- `value`: non-empty ASCII digit string, max 4,096 characters;
- `source_base`: integer enum {2,8,10,16};
- `target_base`: integer enum {2,8,10,16};
- sign/whitespace policy explicit (current handler strips surrounding whitespace and rejects negative sign);
- unknown keys rejected;
- input integer bit-length and decimal/output digit budget bounded separately from string length.

Candidate output contract:
- `ok` literal true;
- `decimal`: nonnegative integer;
- `result`: canonical uppercase target-base digit string;
- `source_base`, `target_base`: enum;
- output byte/digit cap;
- conversion algorithm/version provenance.

Existing limitation: the UI explicit ICT subject currently overrides this capability to domain_query. Same internal shadow-only restriction applies.

### Why not Chemistry or crosstab first?

RDKit/Cantera are native/heavy and need worker/resource evidence; reaction_balance has solver-path input-bound inconsistency. categorical_crosstab has dense output amplification. These are not safe schema pilots until their known admission blockers are addressed.

---

## 6. Shadow-mode behavior

Shadow mode must not alter learner-visible behavior.

For each request:
1. existing route executes unchanged;
2. schema resolver validates a copy of the proposed payload;
3. shadow result is recorded as a bounded code/field path only;
4. existing execution/output is unchanged;
5. no raw question, access token or full sensitive payload is copied into telemetry;
6. mismatches are counted by schema version and capability;
7. no capability is newly enabled.

Shadow mode must be deterministic for a fixed manifest and payload. It must not call the handler twice. It must not invoke optional packages merely to check schema.

A schema failure in shadow mode is an audit event, not a second execution.

---

## 7. Minimum acceptance suite for the two pilots

### 7.1 Shared contract tests

- valid minimal payload;
- missing required field;
- unknown field;
- wrong JSON type;
- bool supplied where numeric/integer expected;
- null vs omitted optional;
- NaN/Infinity token rejection at JSON boundary;
- duplicate JSON object key rejection;
- numeric exponent/large integer boundary;
- raw body over byte limit;
- nested payload/array count boundary;
- output schema rejects missing and extra fields;
- stale manifest/schema digest rejected;
- route capability subject mismatch rejected;
- handler is not loaded on invalid input;
- shadow validation does not invoke handler twice.

### 7.2 Linear kinematics cases

- negative and positive velocity;
- positive/negative/zero acceleration;
- t=0 → displacement 0 and average velocity null;
- t>0 average velocity;
- boolean/string/null inputs rejected;
- non-finite values rejected;
- extreme finite inputs do not produce a successful non-finite output;
- source unit mismatch blocked before normalized payload.

### 7.3 Base conversion cases

- binary/octal/decimal/hex combinations;
- invalid digit for source base;
- empty/whitespace-only;
- negative sign;
- mixed-case hex input and canonical uppercase output;
- 4,096 digit boundary and 4,097 rejection;
- output-digit/bit-length cap;
- source/target base outside enum;
- bool supplied as base;
- exact independent integer oracle.

These tests are specifications only; none were added or run.

---

## 8. Compatibility and rollout gates

Before enabling generated schema enforcement:
1. inventory every caller of `GlobalCore.route`, `DemandDrivenSubjectEngine.execute` and `EngineRegistry.execute`;
2. inventory all frontend and external API clients;
3. capture real current request shapes from synthetic fixtures, not production learner text;
4. resolve the source mismatches in document 121;
5. decide how old field aliases are handled (reject, temporary mapping, or versioned migration);
6. keep existing LessonRequest wire format stable;
7. run shadow schema for both pilots;
8. measure shadow failure distribution and false rejects;
9. add complete API route integration tests;
10. enable only after explicit owner approval and rollback plan.

Do not change the public API to accept arbitrary `capability_id` or `engine_payload` merely to simplify schema testing. Keep capability selection server-side and manifest-constrained.

---

## 9. New source findings and unresolved questions

1. The public LessonRequest field limit is not a transport body-byte limit.
2. API subject selection overwrites direct capability selection for non-general subject choices.
3. Router hard-coded contracts do not include every direct capability.
4. Router's numeric grounding scanner is a simplified regex and cannot be treated as the canonical Bangla/English number parser.
5. TaskPlanner checks declaration and plan membership, not typed payload validity.
6. GlobalCore/subject execution must validate independently of the LLM router.
7. EngineOutputValidator has selected recomputation but not a generated output schema.
8. Existing API tests do not prove successful full lesson execution through the route.
9. Current direct engine tests are mostly direct engine invocation, not client-to-lesson path proof.
10. No schema shadow telemetry exists in this source snapshot.

Open decisions:
- CCM-D29: preserve direct calculation capability when learner explicitly selects the matching subject, subject to resolver validation.
- CCM-D30: API raw body byte limit and route-specific upload policy.
- CCM-D31: schema failure behavior for LLM proposals (one constrained retry vs clarification vs conceptual fallback).
- CCM-D32: privacy-minimized schema shadow telemetry retention.
- CCM-D33: compatibility policy for any future public direct-calculation API (recommend no such endpoint in the first migration).

---

## 10. Next research sequence

1. Audit every direct `GlobalCore.route` and shared `EngineRegistry.execute` call site, including tests/admin/internal tasks.
2. Confirm the route/client compatibility map for all 58 IDs, not only direct IDs.
3. Design exact JSON Schema/Pydantic contract for the two pilot capabilities without implementing it.
4. Define raw-body/JSON parser policy at the actual FastAPI/Starlette boundary.
5. Define manifest digest/version propagation through router → planner → orchestrator → engine → validator.
6. Specify subject-override correction separately from schema rollout.
7. Only after owner approval, implement report-only CCM generation and shadow validation.

**Final status:** IN_RESEARCH / DRAFT. Main branch source revision is identified and route compatibility findings are source-confirmed. No code, tests, dependencies, database, merge or deployment changed.

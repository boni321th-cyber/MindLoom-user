# Production Learner API Route-Chain and Capability Reachability Audit

**Document ID:** MINDLOOM-ARCH-API-211  
**Research batch:** 208  
**Status:** IN_RESEARCH / DRAFT — static source tracing; no API or browser tests executed  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

## 1. Executive summary

The production lesson endpoint does call the intended major orchestration components:
QuestionRouter → TaskPlanner → ExecutionOrchestrator → EngineOutputValidator → AIEngine lesson generation.

This is positive: the route is not simply bypassing orchestration altogether. However the static trace exposes material gaps:
1. the validator rejects knowledge_search even though it is declared in every engine and exposed by the router for 22 subjects;
2. six of the 22 router-exposed domain-specific capability IDs have no validator allowlist entry and are blocked by the orchestrator after execution;
3. 36 of 58 domain-specific capabilities are not selectable in QuestionRouter; all 31 capabilities in the eleven shared-registration engines are absent from router contracts;
4. 11 of 25 engines are absent from the learner-facing subject picker, although the API model accepts all 25 canonical subject IDs;
5. execution/planning failure does not prevent AI lesson generation; the lesson can continue with empty engine context;
6. a domain_query result with no approved evidence can still pass the structural validator as needs_review/display_allowed and be passed into lesson generation;
7. the canonical qualified capability ID is reduced to a bare name before validation, losing subject scope;
8. the UI only posts question and subject; it does not submit direct structured capability payloads, so structured-input-only tools have no learner API form/adapter yet.

This means the orchestration pipeline is present, but complete production capability reachability and evidence-gated lesson generation are not proven.

## 2. API endpoint and request schema

### 2.1 Endpoint inventory
Current FastAPI decorators in api/index.py:
- GET /api/health/libraries
- GET /api/health
- POST /api/lesson
- POST /api/lesson/voice
- POST /api/lesson/voice/jobs
- GET /api/lesson/voice/jobs/{job_id}
- GET /api/progress
- PATCH /api/sessions/{session_id}/complete
- POST /api/assessment/generate
- POST /api/assessment/submit
- GET /api/admin/overview

There is no separate public endpoint for direct capability execution or structured capability submission in this API file. The lesson endpoint is the learner's main path to subject capabilities.

### 2.2 LessonRequest
Pydantic request fields:
- question: string, length 1..6,000;
- subject: defaults to general; regex allowlist contains all 25 canonical subject IDs plus general and science;
- level: optional beginner/intermediate/advanced.

The API request schema does not accept GlobalCore aliases. That is acceptable if canonical IDs are the only public request values; it should be documented and validated centrally.

## 3. Actual production call path

### 3.1 Frontend
app/page.tsx posts to POST /api/lesson:
- question.trim();
- selectedSubject;
- Authorization header only when a signed-in session exists.

The browser does not send engine_capability, engine_payload, structured arrays, or per-capability form data. The AI router is responsible for extracting any tool payload from the question.

### 3.2 API
_create_lesson:
1. constructs QuestionRouter(_ai()) and calls understand(question);
2. if a non-general subject was explicitly selected, overwrites route.subject;
3. for canonical selected subjects, forces engine_capability=domain_query and engine_payload={query: original question};
4. sets level;
5. calls TaskPlanner.plan(route);
6. calls ExecutionOrchestrator.execute(route, plan=plan);
7. converts only no_matching_capability into handled_by_global_ai_engine;
8. calls AIEngine.generate_lesson regardless of other execution statuses;
9. passes format_engine_context(execution) into lesson generation.

The API therefore uses the intended orchestration components, but the failure policy is permissive: invalid_plan, execution_failed or other non-success statuses do not stop lesson generation. format_engine_context filters out failed or non-displayable results, so the model may receive an empty engine context and still produce a lesson.

### 3.3 Orchestrator
ExecutionOrchestrator:
- validates the plan against the current catalogue manifest hash, route subject and question;
- verifies planned capability names are a subset of catalogue names;
- checks planned executable set exactly matches route-derived candidates;
- executes shared registry capabilities and subject capabilities only when present in the plan;
- calls EngineOutputValidator after successful handler execution;
- sets result ok=false only if validator says display_allowed is false.

The plan binds manifest_hash, but not separate router, validator or runtime-admission policy digests. It also operates on bare capability names after stripping catalogue scope prefixes.

### 3.4 Context passed to lesson generator
format_engine_context accepts only successful execution items with a validation object and display_allowed=true. It preserves capability name, subject, release status, checks, warning and result, and caps the serialized context at 6,000 characters.

It does not accept failed executions. This prevents a failed tool result from being passed as a verified result, but it does not stop AI lesson generation when a required tool failed.

## 4. Critical production reachability gaps

### 4.1 knowledge_search is router-exposed but validator-blocked
SourceGroundedSubjectEngine registers both domain_query and knowledge_search on every subject. QuestionRouter exposes knowledge_search for 22 subjects (all except mathematics, physics and chemistry). EngineOutputValidator's allowlist contains domain_query but not knowledge_search.

The orchestrator calls validator.validate("knowledge_search", ...). Since the capability is absent from _SUBJECT_ENGINE_CAPABILITIES and has no special verifier branch, validation returns blocked_invalid_output. Therefore successful knowledge_search execution cannot be released through the current orchestrator path for those 22 subjects.

### 4.2 Six custom router capabilities are blocked by validator
The router has 22 subject-specific capability entries. The validator contains 18 subject-specific names; their overlap is 16. The six router entries absent from the validator allowlist are:
- electronics: ohms_law;
- astronomy: kepler_orbital_period;
- english: text_profile;
- bangla: text_profile;
- music: midi_pitch_frequency;
- statistics: one_sample_t_test.

These can be selected and executed by the router, but successful results are then blocked by the validator's unknown-capability policy. They are not end-to-end usable through the current lesson route.

### 4.3 Thirty-six custom capabilities are not selectable
The router does not list:
- computer_science: python_static_analysis;
- statistics: frequency_table, pearson_correlation, probability_distribution, hypothesis_test;
- all 31 capabilities registered for accounting_finance, arts_design, business_management, engineering, health_sports_science, history, law, philosophy_ethics, political_science, psychology and sociology_anthropology.

The API has no direct structured-capability endpoint or form payload. Thus these 36 custom capabilities are not reachable from the learner's natural-language route. For the 31 shared-registration capabilities, this is a particularly important limitation: the handlers exist but no public path exposes them.

### 4.4 Eleven subject engines are missing from the UI picker
The API's LessonRequest regex permits all 25 canonical subject IDs. The current app/page.tsx subject picker shows 14 dedicated subjects:
mathematics, physics, chemistry, biology, english, bangla, geography, ict, electronics, astronomy, statistics, economics, history and music.

The following 11 engines are absent from the picker:
computer_science, business_management, accounting_finance, psychology, sociology_anthropology, political_science, philosophy_ethics, law, engineering, health_sports_science, arts_design.

Automatic router classification may still select these subjects because QuestionRouter's canonical subject allowlist includes them, but learners cannot deliberately select them in the current UI. This is a UI exposure gap, not proof that the engine code is absent.

## 5. Evidence gating and no-source behavior

SourceGroundedSubjectEngine._search_knowledge:
- only retrieves in-memory passages with explicit approved review status;
- also queries shared RAGKnowledgeBase for the same subject;
- returns matches and citations with source/page/document digest and reviewer metadata;
- if no approved evidence matches, returns ok=true, status=no_approved_evidence, empty matches and a warning telling the system not to invent subject facts and to request a source.

EngineOutputValidator:
- allows domain_query by bare name;
- if only bounded structure passes, returns needs_review with display_allowed=true;
- explicitly sets independent_truth_verification=false.

format_engine_context accepts display_allowed=true, including needs_review, and forwards the warning. AIEngine.generate_lesson is still called. There is no hard API-level gate that requires evidence or an explicit abstention when the subject is source-dependent and no approved evidence exists.

Recommended policy:
- distinguish calculator capabilities from source-dependent conceptual explanation;
- for evidence-required routes, no_approved_evidence must yield a controlled clarification/source request or an explicitly labeled non-source-grounded general explanation;
- never imply that a source-grounded lesson was verified when the evidence set is empty;
- preserve needs_review status and warning in the learner UI;
- require an owner-approved policy for whether general textbook knowledge may be used without a reviewed source.

## 6. Failure policy gap

Current _create_lesson only rewrites execution.status=no_matching_capability into handled_by_global_ai_engine. For invalid_plan, execution_failed or partially_executed it still calls generate_lesson.

This is not necessarily an unconditional security bypass because failed outputs are filtered from engine_context. But it is a correctness and observability gap:
- a calculation question can be answered by the LLM after the deterministic capability failed;
- the learner may not know the calculation tool failed;
- no explicit policy distinguishes safe conceptual fallback from a required-tool failure;
- a required independent check can fail while the lesson continues.

Recommended behavior:
- classify whether a capability is required, optional or advisory for the lesson;
- required capability failure → do not present a numeric result as solved; ask for clarification or return a safe error;
- optional capability failure → allow a conceptual lesson only if explicitly labeled as not tool-verified;
- partial execution → expose which calculations succeeded/failed and do not suppress failure warnings;
- no_matching_capability → global AI fallback is permitted only under a separately defined subject/evidence policy.

## 7. Subject selection and alias handling

The UI uses canonical subject IDs; API request regex also uses canonical subject IDs. This avoids most alias issues for explicit selection.

However:
- QuestionRouter's _ALLOWED_SUBJECTS includes math but not the other 18 GlobalCore aliases;
- its geo normalization occurs after allowlist validation, making geo unreachable;
- direct callers of TaskPlanner/GlobalCore may use aliases, but the router's model path cannot consistently do so;
- API persistence maps unknown/alias subject values to general if the string is not in its canonical allowlist.

Recommended: canonical SubjectRegistry resolution at the API boundary and in QuestionRouter, with only canonical IDs stored/persisted.

## 8. Required integration tests

Before any route migration:
1. POST /api/lesson with each of 25 canonical subjects and prove route.subject is canonical.
2. For all 25 subjects, domain_query executes and returns a typed evidence status.
3. knowledge_search must either receive a validator policy or be removed from router selection; add one integrated test for each of 22 exposed subjects.
4. Test all 22 router custom capabilities; prove the 6 currently blocked are blocked intentionally or gain approved validator policies.
5. Test the 36 missing custom capabilities after structured adapter/routing policy is approved.
6. Test all 25 subject picker values; UI must expose every approved subject.
7. Force TaskPlanner failure, stale manifest, unknown capability, dependency missing, handler exception and validator failure; assert the API does not silently claim a verified solved lesson.
8. Test no approved evidence, partial evidence, approved evidence and stale/rejected source; assert the final lesson's provenance/assurance label.
9. Test selected subject override vs model-detected subject; explicit UI selection must win and be canonical.
10. Test guest and authenticated paths; guest remains non-persistent and authenticated persistence stores canonical subject.
11. Verify all output warnings and validation levels survive format_engine_context, lesson generation and final UI.
12. Confirm no direct handler is callable from client payload without router/planner/orchestrator policy.

No live API or browser tests were executed in this research batch; these are required test cases, not completed tests.

## 9. Recommended remediation order

1. Fix capability identity first: preserve canonical ID through planner, orchestrator and validator.
2. Resolve knowledge_search validator policy; do not simply add to allowlist without defining output/evidence schema.
3. Decide failure/abstention policy for no evidence and failed required tools.
4. Add validator contracts for six router-exposed capabilities or explicitly remove them from router until ready.
5. Build structured input adapters and routing disposition for the 36 unexposed capabilities.
6. Add the 11 missing subjects to the picker only after approved taxonomy/subject-browser design.
7. Add API integration tests and shadow parity; only then can the end-to-end route be called complete.

## 10. Status and next work

This is static source tracing of api/index.py, app/page.tsx, QuestionRouter, TaskPlanner, ExecutionOrchestrator, EngineOutputValidator, SourceGroundedSubjectEngine and AIEngine. It is not a test run and does not establish deployed Render/Vercel revision behavior.

**Status remains IN_RESEARCH / DRAFT.** No source code, tests, dependencies, API, database, migrations, merge or deployment changed.

**Next:** Batch 209 — perform a security and trust-boundary audit of the lesson route: model-produced subject/capability payload validation, user-controlled subject selection, prompt injection, source/evidence trust, no-source fallback, guest/auth boundaries, error/log redaction and request resource budgets.


## Correction — UI assurance visibility and authenticated subject persistence

A follow-up cross-layer check found two additional consequences that must be included in this route-chain audit:

1. The API response includes route, plan and engine_execution metadata, but app/page.tsx primarily consumes and renders result.lesson. It does not expose the actual canonical capability ID, validator status, release status or assurance level to the learner. This makes global-AI fallback and a successfully executed deterministic capability visually indistinguishable. The UI must not infer capability success from lesson generation success.
2. The API LessonRequest allowlist accepts all 25 subject IDs, but the inspected learning_sessions and assessment/mastery SQL constraints still permit only 13 subject IDs plus general. The 12 absent IDs are accounting_finance, arts_design, business_management, computer_science, engineering, health_sports_science, history, law, philosophy_ethics, political_science, psychology and sociology_anthropology. For an authenticated learner, the lesson may be generated before the session insert fails the database CHECK constraint; guest lessons are ephemeral and do not exercise this save path. Assessment/mastery persistence has the same subject-scope mismatch.

Required acceptance:
- frontend renders the canonical capability and assurance state from server response;
- a successful global AI lesson is not presented as a successful subject capability execution;
- all 25 subject IDs pass authenticated lesson/session and assessment persistence tests;
- SQL subject constraints are generated from the same canonical SubjectRegistry as the API, not maintained as a separate list.

These are source-level findings; no authenticated 25-subject integration test was run.

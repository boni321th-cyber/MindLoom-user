# D-01 G1 Complete Graph Call-Site Inventory, API Route Enumeration and Scope Closure — Batch 450

**Document ID:** MINDLOOM-ARCH-455  
**Research batch:** 450  
**Status:** IN_RESEARCH / DRAFT — pinned source call-site and public-route inventory; no implementation or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 443–454  
**Decision:** G1 implementation PENDING explicit owner approval

---

## 1. Executive result

The pinned source audit closes the public API route question for the current repository baseline:

- `api/index.py` declares 11 FastAPI routes.
- Only `POST /api/lesson` invokes TaskPlanner and ExecutionOrchestrator and can therefore schedule the EngineRegistry graph handler.
- The route chain is QuestionRouter → TaskPlanner → ExecutionOrchestrator → EngineRegistry.
- The graph capability is visible in the capability catalogue because it is registered in EngineRegistry; the catalogue is not an execution call.
- `OutputValidator` has a graph_engine result-validation branch, but it runs after execution and is not an authorization gate.
- `GlobalCore.health()` reports graph_engine in `shared_global_capabilities`; this is health metadata, not a call to the separate EngineRegistry graph handler.
- The public voice routes accept text, not graph routes. Progress, session completion, assessment submission and admin overview do not execute graph handlers.
- `POST /api/assessment/generate` is a secondary consumer of persisted `lesson_content`: it serializes the entire stored lesson object into an assessment-model prompt. If G1 persists `lesson.visual_status`, this metadata will also reach the assessment model unless the prompt input is projected to content fields only.

**Scope closure:** G1's public graph-execution bypass is confined to the /api/lesson route in the audited API module. The internal `ExecutionOrchestrator` and `EngineRegistry` remain callable by Python code and direct tests; G1 must not claim a global internal execution lockout.

## 2. Audit method and source scope

Pinned source commit:
`9fc8cbb210a758fcd88481487e007f64ad81f6ac`.

Reviewed:
- the complete recursive Git tree (227 entries; response not truncated);
- all 63 non-package-marker Python source modules under `src/`;
- the only API source file, `api/index.py`;
- targeted tests that call the planner, orchestrator, registry, AIEngine, lesson API and assessment API;
- graph validator/handler modules and the capability catalogue.

Pattern audit covered:
- `AIEngine.generate_lesson`;
- `AIEngine._normalize`;
- `graph_expression`;
- `graph_engine`;
- `ExecutionOrchestrator`;
- `EngineRegistry`;
- `build_default_registry`;
- generic `.execute(...)` calls;
- FastAPI route decorators and route registrations.

This is a pinned source-code search and direct-file audit. It does not inspect runtime monkeypatching, external services, deployment code outside the repository or third-party packages.

## 3. Graph capability call chain

### 3.1 Request extraction

**Source:** `src/engines/question_router.py`

- Router prompt schema includes `graph_expression`.
- Router normalizes it as a string.
- It applies a bounded expression-length and character-pattern check.
- It returns the field in the route object.
- The route field is a requested operation, not authorization.

### 3.2 Catalogue exposure

**Source:** `src/engines/capability_catalog.py`

- Imports `build_default_registry`.
- Reads `build_default_registry().list_capabilities()`.
- This makes graph_engine visible to the planner as a declared capability.
- It does not execute graph_engine or produce graph output.

### 3.3 Planning

**Source:** `src/engines/task_planner.py`

- Adds graph_engine when `route.get("graph_expression")` is truthy.
- The API must remove graph_expression before calling the planner for a graph-requested route.
- G1 does not change TaskPlanner's general contract.

### 3.4 Plan validation and execution

**Source:** `src/engines/execution_orchestrator.py`

- `_validate_plan` independently derives graph_engine from route.graph_expression.
- `execute` appends graph_engine to the execution candidates only if the validated plan contains it.
- It calls `self.registry.execute(name, payload, subject=subject)`.
- Therefore removing graph_engine only from the plan is insufficient; the route itself must be sanitized before both planner and orchestrator.

### 3.5 Registry and handler

**Source:** `src/engines/engine_registry.py`

- `build_default_registry` registers a graph EngineCapability.
- The graph handler imports `graph_lesson_steps` lazily when the handler is called.
- It normalizes superscript characters and invokes the graph lesson function.
- The handler remains registered for internal/direct tests in G1.

### 3.6 Validation after execution

**Source:** `src/engines/output_validator.py`

- Contains a graph_engine-specific output validation branch.
- This is post-execution result validation.
- It does not authorize the graph route and cannot replace the G1 pre-execution gate.

### 3.7 GlobalCore namespace distinction

**Source:** `src/engines/global_core.py`

- `health().shared_global_capabilities` includes the string graph_engine.
- This is health/capability metadata.
- GlobalCore's subject-engine dispatch is separate from the EngineRegistry/ExecutionOrchestrator shared-tool graph handler.
- Do not infer that the health metadata list proves an additional public graph-execution endpoint.

## 4. AI lesson-generation call-site inventory

Observed source definitions/calls:
- `src/ai_engine.py` defines `AIEngine._normalize`.
- `AIEngine.generate_lesson` calls `self._normalize(parsed)`.
- `api/index.py` contains the production lesson-generation call `ai.generate_lesson(...)`.
- No other `src/` module in the pinned 63-module source scan calls `.generate_lesson(...)`.
- `src/engines/lesson_pipeline.py` and `src/engines/lesson_player.py` contain no AIEngine.generate_lesson, graph_expression or graph_engine execution call.
- Direct test calls to AIEngine/generate_lesson/normalize are test-only and are not public request entrypoints.

Implementation requirement:
- API passes graph authorization false explicitly.
- generate_lesson and _normalize defaults remain false.
- no environment or request value can set true.
- if any new production callsite is introduced, it must be added to this inventory and independently reviewed.

## 5. FastAPI route enumeration

The pinned `api/index.py` contains 11 route declarations:

| # | Route | Method | Graph execution reachability | Reason |
|---:|---|---|---|---|
| 1 | `/api/health/libraries` | GET | none | library readiness/health |
| 2 | `/api/health` | GET | none | service health |
| 3 | `/api/lesson` | POST | **direct** | QuestionRouter → planner → orchestrator → registry |
| 4 | `/api/lesson/voice` | POST | none | accepts text/language and invokes voice engine |
| 5 | `/api/lesson/voice/jobs` | POST | none | queues text-to-speech job |
| 6 | `/api/lesson/voice/jobs/{job_id}` | GET | none | retrieves owned voice job result |
| 7 | `/api/progress` | GET | none | reads profile/session summaries/mastery |
| 8 | `/api/sessions/{session_id}/complete` | PATCH | none | updates session completion state |
| 9 | `/api/assessment/generate` | POST | none | reads stored lesson_content and calls assessment model; no graph engine |
| 10 | `/api/assessment/submit` | POST | none | records answer/mastery result |
| 11 | `/api/admin/overview` | GET | none | reads administrative summaries |

No second FastAPI route directly constructs or calls EngineRegistry or ExecutionOrchestrator.

### 5.1 Voice routes

The synchronous and queued voice routes accept `LessonVoiceRequest.text` and language. They do not accept a lesson route, graph_expression or graph authorization. They operate on text narration.

### 5.2 Progress and session routes

- `/api/progress` selects session metadata but does not select lesson_content.
- `/api/sessions/{session_id}/complete` updates status/completed_at.
- Neither path invokes planner, orchestrator or graph handler.

### 5.3 Assessment routes

`/api/assessment/generate`:
- fetches the student's lesson_content from learning_sessions;
- validates that lesson is a dict with steps;
- serializes the entire lesson object with `json.dumps(lesson)`;
- inserts that JSON into the assessment-model prompt.

This is a persisted-lesson consumer, not a graph execution route. However, after G1 adds `lesson.visual_status`, the operational metadata will be included in the assessment prompt unless filtered.

**Required compatibility mitigation:** project the assessment source to learner content fields (at minimum title and steps) before serializing it. Do not send operational status metadata, graph_capability diagnostics, persistence flags or execution metadata to the assessment model as lesson facts. This small projection belongs within the already-approved-for-review `api/index.py` source boundary but requires explicit G1 implementation approval and a focused assessment prompt test.

`/api/assessment/submit` does not read lesson_content or call the graph engine.

## 6. Public API graph-execution conclusion

For the pinned API module:
- `POST /api/lesson` is the only public route that reaches the graph execution chain.
- G1 route sanitization blocks that path before planning.
- AIEngine default-deny normalization blocks model-generated graph draws after generation.
- Voice, progress, completion, assessment and admin routes do not execute graph_engine.

Therefore G1's public-route scope is closed for the current repository source baseline.

Limitations:
- Python callers can instantiate ExecutionOrchestrator or EngineRegistry directly.
- Tests intentionally call the graph handler.
- This batch does not add a process-wide kill switch or remove the registry entry.
- New endpoints or background workers added later must be re-audited.

## 7. Updated response/persistence implications

The Batch 445 recommendation remains:
- `engine_execution.graph_capability` is the API diagnostic;
- `lesson.visual_status` is attached after lesson normalization;
- the existing lesson_content JSONB column stores the lesson object;
- no migration is required.

New finding:
- assessment generation currently sends the whole lesson_content object to its model.
- If visual_status is persisted, assessment generation must construct a content-only projection before prompt serialization.
- Do not delete visual_status from the saved lesson just to avoid the prompt issue; that would lose the intended persisted presentation state.
- Do not add visual_status to activity_events metadata or a new relational column.

Required new test:
- persisted lesson includes visual_status;
- assessment endpoint loads the lesson;
- assessment prompt contains title/steps;
- assessment prompt excludes visual_status and graph_capability/operational metadata;
- existing five-question generation and rate-limit behavior remains unchanged.

## 8. Test/call-site classification

| Component/file | Classification | G1 action |
|---|---|---|
| QuestionRouter | request extraction | preserve; route is untrusted request signal |
| capability_catalog | declaration exposure | preserve |
| TaskPlanner | planner | preserve; API supplies sanitized route |
| ExecutionOrchestrator | privileged execution | preserve strict validation; same sanitized route |
| EngineRegistry graph handler | internal execution | remain registered; public API must not call |
| OutputValidator graph branch | post-execution validation | preserve; not authorization |
| AIEngine.generate_lesson | model generation | default-deny normalization |
| AIEngine._normalize | output gate | require callable validator + explicit authorization |
| POST /api/lesson | public execution route | G1 gate |
| voice endpoints | text processing | no graph changes |
| progress/session endpoints | persistence/read | no graph changes |
| assessment generate | stored lesson consumer | filter operational metadata from prompt |
| assessment submit/admin | data operations | no graph changes |

## 9. G1 scope updates required before implementation

Batch 443's intended production source scope remains:
- `src/ai_engine.py`;
- `api/index.py`.

Focused test scope remains:
- `tests/test_lesson_graph_normalization_safety.py`;
- `tests/test_api_graph_fail_closed.py` (new if approved).

Batch 450 adds a required assessment metadata projection test. It can live in an existing assessment test module or the focused API G1 module, but implementation must not silently omit it.

No change is required to:
- TaskPlanner;
- ExecutionOrchestrator;
- EngineRegistry;
- GlobalCore;
- graph_spec/graph_lesson;
- frontend;
- Supabase schema/migrations;
- Render/Vercel configuration;
- dependencies;
- CI workflows.

## 10. Acceptance checklist

- [ ] All 63 non-package-marker Python source modules under src are searched at the pinned baseline.
- [ ] API/index.py route list is exactly enumerated.
- [ ] Only /api/lesson reaches planner/orchestrator in the public API.
- [ ] The full graph call chain and all declaration/validation-only references are distinguished.
- [ ] AIEngine.generate_lesson production callsite is recorded.
- [ ] Direct internal/test graph handler paths are explicitly out of G1 public-route guarantee.
- [ ] Voice/progress/session/assessment/admin routes are classified.
- [ ] Assessment prompt projects title/steps and excludes operational metadata when visual_status is persisted.
- [ ] No public API request or environment variable can authorize graph.
- [ ] No source, tests, frontend, migration, dependencies, CI, worker, PR, merge or deployment changes made by this batch.

## 11. Approval boundary and next batch

This source inventory closes the current public-route question but does not authorize implementation.

**Next Batch 451 — D-01 G1 Implementation Readiness Gate, Exact Diff Checklist and Owner Approval Record.**

- Consolidate all approved source/test changes into a minimal ordered implementation checklist.
- Identify unresolved design choices and contradictions across Batches 443–450.
- Define pre-implementation baseline tests and post-change acceptance evidence.
- Make the explicit distinction between research authorization and implementation authorization.
- Documentation-only; no source, tests, frontend, migration, CI or deployment changes.

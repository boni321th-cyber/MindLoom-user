# 45 — Linear Kinematics Release Contract Traceability & Test Impact Matrix

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Release Contract Traceability and Test Impact  
**Document ID:** MINDLOOM-KINEMATICS-TRACEABILITY-045  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source/test/persistence mapping; no code or tests changed/run  
**Parent documents:** 00–35, especially 23, 28–35  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

This matrix maps the ten-gate release contract in document 35 to exact existing implementation files, test functions, missing evidence and rollback scope.

The existing file-impact review in document 23 remains a useful base. This batch updates it with:
- the current source-backed subject-selection override;
- the actual test function names and fixture limitations;
- the current frontend E2E mock boundary;
- the existing 262,144-byte lesson_content constraint and RLS ownership policies;
- the distinction between code-level test coverage and tests actually executed.

The vertical slice touches shared files with broad blast radius. Implementation should therefore be split into narrow, independently reversible changes. Do not modify all shared components in one large refactor.

---

## 1. Gate-to-source traceability

| Gate | Existing source location | Current state | Required change | Shared blast radius |
|---|---|---|---|---|
| 1. Subject/capability route | api/index.py _create_lesson; src/engines/question_router.py understand | Router proposes capability; API explicit-subject override forces domain_query | Preserve compatible capability; reject mismatch/clarify; route decision evidence | High: all lesson creation |
| 2. Quantity grounding | src/engines/question_router.py _ENGINE_CONTRACTS and understand | Required/optional field names only; no complete unit/field source evidence | QuantityEvidence, source spans, field mapping, dimension/sign rules | High: all subject calculations |
| 3. Unit normalization | No implemented QuantityEvidence normalizer located in audited source | Design only in docs 30–32 | Exact rational approved conversions and provenance | Medium/high: physics input boundary |
| 4. Typed input schema | src/engines/demand_driven_subject_engine.py execute; physics_engine.py _kinematics | Required-key presence and float coercion; no Pydantic contract at handler boundary | Pydantic input model before handler; all direct paths covered | High if CapabilitySpec base class changed |
| 5. Runtime Admission | src/engines/execution_orchestrator.py execute; src/engines/global_core.py route | Plan/catalogue checks exist; complete resource/typed admission not wired | Add one narrow admission boundary before GlobalCore handler execution | Very high: all orchestrated capabilities |
| 6. Handler | src/engines/physics_engine.py _kinematics | Implemented; finite/boolean/time checks; no magnitude bounds | Reuse; do not rewrite formula absent evidence | Low if isolated |
| 7. Complete output validation | src/engines/output_validator.py validate | Only final velocity/displacement checked for kinematics; success bypasses generic safe_structure | Pydantic output model, all field checks, exact key/size policy before numerical check | Very high: all validator consumers |
| 8. Independent oracle | Not implemented in production/tests; proposal in doc 28 | Same-formula recomputation only | Fraction/Decimal reference, fixtures, metamorphic suite, digest binding | Low/medium if isolated module |
| 9. Lesson generation validation | src/ai_engine.py format_engine_context, _build_prompt, _normalize, generate_lesson | Prompt-only needs_review instruction; no post-generation numerical/disclosure gate | Status-neutral prompt, structured computation refs, post-generation release check | Very high: all generated lessons |
| 10. API/UI/persistence | api/index.py _create_lesson; app/page.tsx ask/render; learning_sessions.lesson_content | API returns engine_execution; UI ignores it; lesson persistence lacks evidence envelope | Typed release envelope, render status, minimal evidence persistence | High: all lesson requests, UI and session records |

---

## 2. Existing tests mapped to requirements

### 2.1 Routing and grounding

**Existing**
- tests/test_question_router.py — test_extracts_only_question_grounded_subject_engine_inputs
- tests/test_question_router.py — test_discards_subject_engine_payload_with_invented_value

**Proves**
- one valid SI example can be extracted;
- one invented time value is discarded.

**Does not prove**
- explicit UI subject preserves the router's deterministic capability;
- source spans for every quantity;
- wrong-field assignment rejection;
- Bangla units/aliases;
- km/h or cm/s conversion;
- from-rest zero semantics;
- deceleration sign interpretation;
- ambiguity detection or clarification.

**Required additions**
- selected Physics subject + valid linear_kinematics route remains linear_kinematics;
- selected Chemistry subject + physics capability does not execute;
- exact source span for each required quantity;
- missing/ambiguous unit triggers clarification;
- wrong-field and wrong-sign hard negatives;
- unsupported unit never silently converts.

### 2.2 Planning and admission

**Existing**
- tests/test_task_planner.py — test_subject_engine_capability_is_added_to_execution_plan (Biology/DNA);
- tests/test_task_planner.py — test_planner_rejects_capability_not_declared_for_subject.

**Proves**
- a declared subject capability can be added to a plan;
- an undeclared capability is rejected.

**Does not prove**
- Physics/linear_kinematics plan;
- schema version and manifest hash binding;
- Runtime Admission happens before handler invocation;
- authorization/resource/dependency failures prevent handler calls.

**Required additions**
- Physics plan with exact schema version;
- stale schema/manifest hash rejected;
- spy handler is never called if admission fails;
- output byte limit and cancellation/deadline checks are applied.

### 2.3 Handler and oracle

**Existing**
- tests/test_subject_engine_capability_matrix.py — test_all_deterministic_subject_capabilities_execute (one ordinary kinematics case);
- tests/test_output_validator.py — test_kinematics_is_independently_recomputed;
- tests/test_output_validator.py — test_wrong_kinematics_output_is_blocked.

**Proves**
- handler dispatch succeeds for one ordinary case;
- same-formula recomputation passes one expected case;
- wrong final velocity is blocked.

**Does not prove**
- independent oracle;
- exact Decimal intent;
- t=0 average velocity null;
- negative direction and deceleration;
- cancellation/underflow/overflow boundaries;
- average velocity correctness;
- input echo/equation/assumption correctness;
- complete output structure.

**Required additions**
- tests/test_linear_kinematics_oracle.py with Fraction and Decimal reference;
- hand-reviewed exact vectors and deterministic metamorphic cases;
- tampered average velocity, echo, equations and assumption all blocked;
- extra/malformed/oversized output rejected before any numeric success state.

### 2.4 Lesson release

**Existing**
- tests/test_engine_lesson_context.py — test_review_status_and_warning_are_preserved_for_transparent_teaching;
- test_prompt_warns_when_domain_result_needs_review;
- test_api_passes_validated_engine_context_into_live_lesson_generation.

**Proves**
- warning/context propagation into prompt;
- API passes computation context to mocked AIEngine.

**Does not prove**
- ready_with_checks + oracle not run triggers disclosure;
- final model output contains the required disclosure;
- lesson numeric claims match output fields;
- model cannot upgrade server release state.

**Required additions**
- tests/test_lesson_release_contract.py;
- bounded retry then safe fallback if disclosure is absent;
- mismatch between generated numeric claim and engine output blocks calculation-based lesson.

### 2.5 Frontend and persistence

**Existing**
- app/tests/e2e/lesson-playback.spec.ts mocks /api/lesson and voice jobs; it tests board/voice synchronization.
- api/index.py writes lesson_content to learning_sessions.
- Supabase migration limits lesson_content JSONB to 262,144 bytes.
- RLS migration restricts learning_sessions insert/update to the owning student.

**Proves**
- playback behavior with mocked lesson response;
- lesson content persistence path exists;
- ownership policies exist.

**Does not prove**
- real engine release envelope is rendered;
- provisional vs verified vs AI-only states are visually distinct;
- keyboard/screen-reader announcement;
- evidence reference is persisted;
- 262,144-byte cap is respected after adding evidence;
- existing RLS/column grants remain least-privilege after any schema change.

**Required additions**
- app/tests/e2e/lesson-evidence-status.spec.ts;
- provisional, verified, AI-only and blocked UI states;
- status remains visible through playback/seek;
- API integration verifies evidence envelope and no accidental _model leakage;
- persistence round-trip verifies evidence digest and owner access.

---

## 3. Persistence and migration impact

Existing lesson_content migration:
- adds lesson_content JSONB NOT NULL DEFAULT {};
- enforces object type;
- enforces pg_column_size(lesson_content) <= 262144;
- grants authenticated insert on lesson_content.

Existing RLS migration:
- restricts learning_sessions insert to auth.uid() = student_id;
- restricts updates to the same owner;
- grants service_role broad table access.

### Recommendation for first slice

Prefer a compact, allowlisted release/evidence object embedded within lesson_content for the first vertical slice, provided the serialized lesson plus evidence remains under 256 KiB with margin.

Do not add a new table/column merely to hold a small status summary. If append-only evidence history or independent retention is later required, make a separate migration decision with RLS/grant review.

Required persistence tests:
- JSON object and size constraints still pass;
- evidence object round-trips exactly;
- old sessions without evidence still load;
- learner cannot read/write another learner's evidence;
- service-role writes are scoped to the correct student/session;
- failed persistence never returns saved=true.

---

## 4. Proposed implementation slices and rollback boundaries

### Slice A — Canonical route preservation

Files:
- api/index.py
- tests/test_api_lesson_linear_kinematics.py
- tests/test_question_router.py

Change:
- selected subject validates compatibility; does not blindly replace a deterministic capability.

Rollback:
- feature flag restores current subject override behavior; no DB migration.

### Slice B — Input evidence and normalization

Files:
- new QuantityEvidence/normalization module;
- src/engines/question_router.py;
- tests/test_question_router.py;
- new quantity parser/normalization tests.

Change:
- field/source/unit/sign evidence, deterministic conversions.

Rollback:
- feature flag disables conversions and requests canonical SI inputs; no handler rewrite.

### Slice C — Typed input/output contract and oracle

Files:
- src/engines/demand_driven_subject_engine.py (only if backward-compatible extension is approved);
- src/engines/physics_engine.py;
- src/engines/capability_catalog.py;
- src/engines/output_validator.py;
- new oracle module and tests.

Change:
- only Physics linear_kinematics receives typed metadata first;
- complete output validation before correctness checks;
- exact oracle evidence.

Rollback:
- keep legacy handler route available behind capability flag; do not change other 24 engines' contracts.

### Slice D — Lesson/API/UI release envelope

Files:
- src/ai_engine.py;
- api/index.py;
- app/page.tsx;
- tests/test_engine_lesson_context.py;
- new lesson-release/API/E2E tests.

Change:
- neutral prompt context;
- post-generation claim/disclosure check;
- typed release envelope;
- learner-visible status.

Rollback:
- server can return the old response shape while withholding unverified engine claims; UI must not infer VERIFIED.

### Slice E — Persistence evidence

Files:
- api/index.py;
- optional Supabase migration only if embedding in lesson_content is rejected;
- persistence tests.

Change:
- small evidence summary and immutable digest reference.

Rollback:
- evidence object optional; old lesson records remain readable; migration rollback only after data compatibility review.

---

## 5. Shared-code blast-radius ranking

| Rank | File/component | Risk | Why |
|---:|---|---|---|
| 1 | demand_driven_subject_engine.py | Critical | Base class used by all 25 engines |
| 2 | output_validator.py | Critical | Validation policy affects many capabilities |
| 3 | execution_orchestrator.py | Critical | All planned execution paths |
| 4 | ai_engine.py | Critical | Every generated lesson |
| 5 | api/index.py | Critical | All lesson requests, auth, persistence |
| 6 | question_router.py | High | All natural-language routing |
| 7 | capability_catalog.py | High | Planner/manifest/hash consumers |
| 8 | app/page.tsx | High | All learner lesson rendering |
| 9 | physics_engine.py | Low if isolated | One engine, but shared physics module |
| 10 | oracle module | Low if pure/isolated | New reference implementation |
| 11 | evidence persistence | Medium | Session record compatibility and RLS |

The first implementation should avoid broad refactors in ranks 1–8. Prefer an additive, capability-scoped adapter and feature flags.

---

## 6. Acceptance evidence matrix

| Requirement | Required evidence artifact | Current status |
|---|---|---|
| Route preservation | API/router integration test | Missing |
| Correct quantity grounding | Labelled corpus and evaluation report | Spec only |
| Deterministic unit conversion | Exact rational unit tests | Rule catalogue draft |
| Typed input schema | Pydantic model and schema fixture | Design only |
| Admission before handler | Orchestrator spy/failure tests | Missing |
| Handler numerical correctness | Fraction/Decimal oracle report | Proposal only |
| Complete output schema | Tampering/extra/size tests | Missing |
| Learner disclosure | Post-generation tests | Missing |
| UI state | Playwright E2E evidence | Existing E2E has no release envelope |
| Persistence evidence | Round-trip/RLS/size tests | Missing |
| Target runtime | CI/Render parity and benchmark evidence | Unknown |
| Rollback | feature flag and rollback rehearsal | Not performed |

No test is marked passed because this batch did not run tests.

---

## 7. Recommended execution order

1. Approve domain semantics: magnitude bounds, units, sign, decimal precision and signed zero.
2. Implement and evaluate the quantity grounding corpus before changing the route prompt.
3. Fix subject override with a focused API test.
4. Add Pydantic input/output models for this capability only.
5. Add the independent oracle and full output validation.
6. Wire the admission boundary and prove handler is not called on rejection.
7. Add post-generation numeric/disclosure checks.
8. Add API/UI release envelope and E2E tests.
9. Persist compact evidence summary and verify size/RLS.
10. Run targeted CI and target-runtime checks.
11. Independent review and owner approval for production eligibility.
12. Only then consider deployment; merge/deploy require separate explicit authorization.

---

## 8. Limitations and next batch

This traceability matrix is based on inspected source/test/migration files and earlier file-impact work. It did not modify or run them. Line numbers and SHAs must be refreshed immediately before implementation.

**Next batch:** convert the open domain semantics into a formal decision register with exact options and consequences: accepted unit table, acceleration sign convention, decimal input semantics, numeric magnitude/exponent bounds, zero-time/average velocity, signed zero, provisional display policy and guest evidence retention. Identify which decisions require owner approval versus can be fixed by code-level invariants. No implementation until the decisions are approved.

**Conclusion:** the implementation surface is known and can be divided into narrow reversible slices. However, the test suite currently proves only routing/execution and prompt propagation at selected points. It does not prove the complete end-to-end release contract.

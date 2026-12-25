# 23 — Linear Kinematics Vertical Slice: File Impact, Test & Rollback Review

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Vertical Slice File-Level Impact Review  
**Document ID:** MINDLOOM-VERTICAL-SLICE-IMPACT-023  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — file-level review only; implementation not authorized  
**Parent documents:** 00–22 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** exact source functions, test files, persistence migration, shared-code blast radius, proposed additions, dependency changes and rollback boundaries for the first linear_kinematics vertical slice.  
**Change type:** Documentation only. No application code, tests, schema, dependency, database, merge or deployment changed.

---

## 0. Executive recommendation

The first vertical slice should reuse the existing PhysicsEngine and existing API/orchestration components. It must not create a new Physics Engine, new calculator, new registry or new worker service.

The change is cross-cutting despite having one capability:
- one capability definition and schema;
- one route contract;
- one planner/execution path;
- one output validation policy;
- one final lesson release summary;
- one UI evidence display;
- one persistence evidence record;
- end-to-end tests.

The highest-risk files are shared by every Subject Engine or every lesson, so changes must be additive, versioned and feature-gated. Do not alter the global route/validator behavior for all 58 capabilities as part of this first slice.

---

## 1. Exact source impact map

Source digests below identify the inspected branch version. Line numbers are approximate source locations and must be refreshed immediately before an approved implementation.

| File | Source digest (SHA) | Current relevant symbol/lines | Proposed responsibility | Blast radius |
|---|---|---|---|---|
| src/engines/physics_engine.py | 532ac1668edc4c65babfef0f270a6125536a85d2 | _kinematics L27; CapabilitySpec registration L79 | Keep existing handler; add typed input/output metadata and explicit scope/version only | Physics capability |
| src/engines/demand_driven_subject_engine.py | To refresh before implementation | CapabilitySpec dataclass; declare_capability; capability_manifest; execute | Add backward-compatible optional schema/route/verification metadata to the canonical spec, if owner approves | All 25 Subject Engines; highest shared-code risk |
| src/engines/capability_catalog.py | ade0ad4976e0719bdecc443a36ebc47c4e3078ac | _subject_declarations L23; field_types not_declared L48; resource_profile unmeasured L54; capability_catalog L104 | Expose the Physics spec's typed contract and version without a duplicate hand-maintained schema | All catalogue consumers |
| src/engines/question_router.py | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | _ENGINE_CONTRACTS L5–10; understand L71; contract validation L194 | Add/derive linear kinematics route schema; preserve question-grounded extraction | All subject routing |
| src/engines/task_planner.py | c0eaedb5f42f33ab292735fbf6defce3f5169e42 | plan L14; engine capability planning L85–110 | Bind plan to typed schema version and ensure only complete payload becomes an action | All planned capabilities |
| src/engines/execution_orchestrator.py | 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124 | manifest validation L29; execute L88 | Add the approved Runtime Admission boundary before handler call; preserve current plan-hash checks | All orchestrated capabilities |
| src/engines/output_validator.py | 8801dbb55406bb51b5f92f52933346db778960a6 | validate L45; kinematics recompute L61–66; result status L202–212 | Validate all output fields, including average_velocity; return evidence status that distinguishes internal cross-check from independent oracle | All validator consumers |
| src/ai_engine.py | 3a77db24a5e464266b0c238ceb90d012ef24f27c | format_engine_context L178; _build_prompt L346; _normalize L512; generate_lesson L696; _model L786 | Neutralize “VALIDATED” label, preserve release state and add post-generation disclosure contract | Every generated lesson |
| api/index.py | 808cb69f474dcd10e5d2ab587dcc5e01ec721833 | _create_lesson L244; selected-subject override L255–257; response L318–319; persistence L337; /api/lesson L364–375 | Preserve matching explicit Physics route, attach evidence summary, remove/private-store model diagnostics, persist evidence with lesson | All lesson API traffic and session writes |
| app/page.tsx | 983c3dc4b1a59227925fd49d77f3f2311cf7d7ba | Lesson type L11; selectedSubject L90; API request L330; state update L340 | Extend typed response with evidence summary and render a concise Bengali/English release notice | Every learner lesson UI |
| supabase/migrations/20261216043500_mindloom_persist_lesson_content.sql | dba42dc535c5634fda7f8316b573882dfc491f65 | lesson_content JSONB; 262,144-byte cap | Decide whether evidence summary fits inside lesson_content or needs a separate constrained column/table | Persisted lesson schema |
| supabase/migrations/20261216041131_mindloom_rls_access_hardening.sql | 3346d5031a24e6805d978d49251cdba4384595a5 | learning_sessions grants and own-row policies | Preserve RLS and least-privilege ownership if schema changes | Student data access |

### 1.1 Shared-code caution

The highest blast-radius files are:
- demand_driven_subject_engine.py;
- capability_catalog.py;
- question_router.py;
- task_planner.py;
- execution_orchestrator.py;
- output_validator.py;
- ai_engine.py;
- api/index.py;
- app/page.tsx.

Do not make an unversioned global behavior change to these files for one Physics capability. The first slice should use backward-compatible optional metadata, explicit capability versioning and a feature gate.

---

## 2. Handler contract details that must be corrected

The existing _kinematics handler:
- accepts initial_velocity_m_s, acceleration_m_s2 and time_s;
- rejects bool, non-finite values and negative time;
- converts values to float;
- calculates final_velocity_m_s and displacement_m;
- calculates average_velocity_m_s = displacement/time for time > 0, else None;
- returns equations and a constant-acceleration assumption;
- rejects non-finite derived outputs;
- has no explicit magnitude cap.

The current EngineOutputValidator recomputes only:
- final_velocity_m_s;
- displacement_m.

It does not verify:
- average_velocity_m_s;
- echoed input values;
- equations list;
- assumption text;
- exact output key set.

The independent Decimal oracle must compare every numerical output, including the t=0 not-defined average-velocity behavior. The output schema must distinguish null from a numeric zero.

### 2.1 Release-status correction

For a matching linear-kinematics result, EngineOutputValidator returns:
- status=ready_with_checks;
- release_decision=ready_with_checks;
- display_allowed=true;
- independent_truth_verification=false;
- warning that checks validate bounded computation/output structure only and do not prove general factual truth.

AIEngine's explicit “say it has not been independently verified” instruction currently triggers only when release_status == needs_review. Therefore a ready_with_checks kinematics result does not trigger that explicit disclosure instruction, even though independent_truth_verification=false.

Required slice behavior:
- map ready_with_checks to INTERNAL_CROSS_CHECK_PASSED, not ORACLE_VERIFIED;
- keep the learner-visible status as “internal check passed; independent oracle not yet run” until the Decimal oracle corpus has passed;
- do not call the result independently verified solely because the internal validator recomputed two fields.

---

## 3. Existing tests to extend

| Existing file | Existing exact tests | Extension required |
|---|---|---|
| tests/test_question_router.py | test_extracts_only_question_grounded_subject_engine_inputs | Add all three field checks, missing-field behavior, explicit Physics subject preservation and wrong-subject rejection |
| tests/test_task_planner.py | test_subject_engine_capability_is_added_to_execution_plan (currently exercises Biology/DNA) | Add Physics/linear_kinematics action, exact schema version and manifest-hash binding |
| tests/test_output_validator.py | test_subject_engine_output_is_bounded_and_marked_for_review; test_kinematics_is_independently_recomputed; test_wrong_kinematics_output_is_blocked; test_successful_execution_has_validation; test_subject_engine_receives_independent_input_verification; test_invalid_engine_output_is_not_released | Check average velocity, t=0 semantics, echoed input, equations, assumptions and independent_truth_verification=false |
| tests/test_engine_lesson_context.py | test_review_status_and_warning_are_preserved_for_transparent_teaching; test_prompt_receives_computation_as_non_citation_context; test_prompt_warns_when_domain_result_needs_review; test_api_passes_validated_engine_context_into_live_lesson_generation | Add ready_with_checks + independent_truth_verification=false disclosure, neutral context header and post-generation disclosure check |
| tests/test_subject_engine_capability_matrix.py | test_all_deterministic_subject_capabilities_execute | Keep as low-level smoke test; do not treat it as API integration evidence |
| app/tests/e2e/lesson-playback.spec.ts | existing lesson/audio playback E2E with mocked /api/lesson and FakeAudio | Add evidence-status rendering and no-engine-result UI tests; keep mocked backend clearly labelled |

### 3.1 New test files proposed

1. tests/test_linear_kinematics_oracle.py
   - independent Decimal oracle;
   - reference vectors F01–F07;
   - exact tolerance policy;
   - zero-time, negative velocity, negative acceleration and invalid input boundaries.

2. tests/test_execution_orchestrator_vertical_slice.py
   - actual Physics capability route;
   - plan manifest/schema binding;
   - admission before handler;
   - output validator and release metadata;
   - no untrusted direct GlobalCore bypass.

3. tests/test_api_lesson_linear_kinematics.py
   - actual _create_lesson/API route with deterministic mocked model response;
   - explicit Physics subject selection preserves a valid kinematics route;
   - missing input does not invent values;
   - response carries evidence summary.

4. tests/test_lesson_release_contract.py
   - internal cross-check vs independent oracle status;
   - final lesson disclosure;
   - numeric output preservation;
   - no_engine_result and blocked states.

5. app/tests/e2e/lesson-evidence-status.spec.ts
   - evidence status appears in the lesson UI;
   - Bengali and English labels;
   - no-engine fallback is distinguishable;
   - keyboard/screen-reader announcement;
   - warning remains visible during playback/seek.

No test file should be created until implementation is explicitly authorized.

---

## 4. Persistence options

Existing migration:
- lesson_content is JSONB;
- default is an empty object;
- maximum pg_column_size is 262,144 bytes;
- authenticated users can insert lesson_content under the existing policy;
- service_role has broader table privileges;
- RLS restricts a learner to their own learning_sessions row.

Options:

**A. Add a small evidence object inside lesson_content**
- No migration required.
- Keeps lesson and its evidence summary together.
- Must respect the 256 KiB total JSONB cap and existing frontend shape.
- Avoid storing full route/plan/handler output or provider diagnostics.

**B. Add a separate evidence_summary JSONB column**
- Cleaner separation of lesson content and execution evidence.
- Requires migration, RLS/grant review, API read/write updates and rollback.
- Can have its own size constraint.

**C. Add a separate lesson_execution_evidence table**
- Best for append-only multiple attempts and immutable evidence history.
- More joins, policies and operational complexity than one vertical slice may need.

**Recommendation:** A for the first bounded slice if the lesson size budget is verified and the evidence object remains small. If the product needs multiple execution attempts, full provenance or audit retention, choose B/C through a separate schema review. Do not store the entire execution object.

---

## 5. Dependency and infrastructure impact

- No new Python package is required for the handler or Decimal oracle.
- No new frontend package is required for a status component.
- No new Redis, Celery, vector database, OCR package or worker service is required for this pure arithmetic slice.
- Runtime Admission semantics can be exercised with a bounded in-process policy only after measured constant-time behavior and explicit cancellation behavior are proven; no worker fleet should be introduced solely for linear kinematics.
- The current API runs _create_lesson in run_in_threadpool. A threadpool is not a hard-kill boundary; the slice must not claim cancellation termination unless the actual execution boundary supports it.

---

## 6. Rollback surface

Feature controls:
- capability route enabled/disabled;
- explicit Physics calculation route enabled/disabled;
- learner-visible evidence summary enabled/disabled independently;
- persistence evidence field enabled/disabled independently.

Rollback procedure:
1. disable the new direct route flag;
2. route to the existing domain_query/general explanation behavior;
3. retain the existing PhysicsEngine handler and old API response compatibility;
4. keep the evidence object optional so old sessions continue to load;
5. roll back only the schema migration if one was added and only after data compatibility is checked;
6. retain test/oracle/benchmark artifacts for diagnosis.

Do not delete or rewrite existing lesson content during rollback.

---

## 7. Acceptance gates before implementation

- Owner approval for D01, D11 and D12.
- Confirm the educational input magnitude scope.
- Confirm whether evidence summary is embedded or separately persisted.
- Approve the exact learner-facing Bengali/English status language.
- Approve explicit Physics subject-selection behavior.
- Approve source/schema versioning strategy.
- Approve implementation and test changes separately from deployment.

---

## 8. Final impact assessment

This vertical slice is small in capability count but broad in shared files. It is safe only if:
- existing PhysicsEngine logic is reused;
- capability metadata becomes the canonical contract rather than duplicating fields in router, planner and validator;
- the route change is scoped to Physics/linear_kinematics;
- output validation covers every output field;
- internal recomputation is not mislabeled as independent oracle verification;
- the final lesson and persisted record retain evidence state;
- all shared behavior is regression-tested.

**Current status:** no implementation authorized. The proposed file-level sequence is ready for owner review, but the architecture decisions and evidence gates remain unapproved.

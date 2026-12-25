# 22 — First Safe Vertical Slice Plan: Linear Kinematics

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Vertical Slice Research Plan  
**Document ID:** MINDLOOM-VERTICAL-SLICE-022  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — proposed slice only; implementation not authorized  
**Parent documents:** 00–21 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** one low-resource, deterministic capability carried through routing, planning, execution, verification, lesson generation, learner-visible status and persistence.  
**Candidate:** physics:linear_kinematics  
**Change type:** Documentation only. No application code, prompt, test, schema, dependency, database, merge or deployment changed.

> This is a proposed proof of the architecture path, not approval to implement it. It intentionally starts with one capability and does not enable all 58.

---

## 0. Why linear_kinematics is the first candidate

Compared with other candidates, linear_kinematics has the lowest integration risk while exercising the important boundaries:

- already declared in the Physics Subject Engine;
- already present in QuestionRouter's direct capability contract;
- already included in EngineOutputValidator's allowlist;
- already has an internal formula recomputation path;
- pure deterministic arithmetic with no optional scientific/native dependency;
- constant-time calculation and small output;
- existing source tests and a common-matrix smoke reference;
- suitable for exact Decimal-based independent test fixtures;
- relevant to a clear educational task where the teacher must explain every transformation.

It is not production-ready today. It has no explicit magnitude cap, no independently versioned oracle corpus, no full ExecutionOrchestrator integration test, no enforced final lesson disclosure and no persisted evidence summary.

Do not choose a shared helper such as color_contrast as the first slice: all 31 shared helpers are currently absent from QuestionRouter and EngineOutputValidator, so that would require resolving the full shared-helper route policy at the same time.

---

## 1. Current source path

Current declared inputs:
- initial_velocity_m_s
- acceleration_m_s2
- time_s

Source behavior:
- finite numeric values required;
- booleans rejected;
- time must be nonnegative;
- no explicit magnitude caps;
- final velocity and displacement are calculated;
- non-finite derived values are rejected.

Formula contract:
[
v = u + at
]
[
s = ut + rac{1}{2}at^2
]
[
ar v = rac{s}{t}quad(t>0)
]

The source includes the constant-acceleration assumption. The output validator recomputes final velocity and displacement from the original inputs in a separate code path. It does not validate average_velocity_m_s, the equations list or assumption text. It reports status=ready_with_checks and independent_truth_verification=false, with a warning that the checks do not prove general factual truth. This internal recomputation is not the same as an external oracle.

Current learner-facing route:
1. QuestionRouter can select physics:linear_kinematics.
2. TaskPlanner confirms the capability is declared and binds the plan to the catalogue hash.
3. ExecutionOrchestrator calls GlobalCore.route.
4. EngineOutputValidator performs its internal formula cross-check.
5. format_engine_context passes accepted result/checks/warning to AIEngine.
6. AIEngine generates the lesson.
7. API returns engine_execution, but the frontend does not render its release metadata.
8. Authenticated persistence stores lesson_content without the matching engine evidence record.

Important current behavior: if the learner explicitly selects Physics in the UI, api/index.py overwrites engine_capability with domain_query. The vertical slice must resolve this before it can prove the user-selected Physics route.

---

## 2. Slice boundary

Included:
- one capability: physics:linear_kinematics;
- one route contract;
- one typed input schema;
- one output schema;
- one independent Decimal oracle in tests;
- one runtime admission policy;
- one ExecutionOrchestrator integration path;
- one final lesson evidence/release summary;
- one learner-visible status component;
- one persisted evidence reference for authenticated lessons;
- one end-to-end browser test;
- one bounded resource benchmark profile.

Excluded:
- enabling the other 57 domain capabilities;
- adding topic-specific engines;
- creating a new physics engine;
- adding NumPy/SciPy/SymPy or any new dependency;
- adding a vector database, OCR worker or general document pipeline;
- building a general multi-service worker fleet;
- claiming all 25 Subject Engines are production-ready.

The lesson topic and question remain inputs to the Physics Subject Engine; they do not become new engine identities.

---

## 3. Proposed versioned input/output contract

### 3.1 Input schema

| Field | Type | Required | Current rule | Proposed admission requirement |
|---|---|---:|---|---|
| initial_velocity_m_s | finite number | Yes | Signed numeric; bool rejected | Explicit JSON number schema, finite, signed; magnitude bound derived from the approved learning scope |
| acceleration_m_s2 | finite number | Yes | Signed numeric; bool rejected | Explicit JSON number schema, finite, signed; magnitude bound derived from the approved learning scope |
| time_s | finite number | Yes | Nonnegative; bool rejected | Explicit JSON number schema, finite and >=0; magnitude bound derived from approved lesson scope |

Cross-field/output checks:
- derived final velocity and displacement must be finite;
- average velocity is undefined for zero time unless the result contract defines the t=0 case explicitly;
- units must be fixed in the field names and output schema;
- request byte limit and output byte limit must be enforced before expensive downstream serialization.

Do not invent an arbitrary “real-world vehicle” range. The owner must approve the educational domain (school-level constant-acceleration examples vs broader engineering values), and the schema bounds must follow that scope.

### 3.2 Output schema

Required successful result:
- ok: true;
- final_velocity_m_s;
- displacement_m;
- average_velocity_m_s or an explicit not_defined status for t=0;
- equations;
- assumption;
- method/version.

The output must preserve the original exact numeric values and units. The canonical engine result is kept separately from model-generated prose so the model cannot silently replace the computation.

### 3.3 Release/evidence status

The vertical slice should expose a server-computed status:
- INTERNAL_CROSS_CHECK_PASSED — handler and internal validator agree on the checked fields only;
- ORACLE_VERIFIED_WITHIN_SCOPE — independent Decimal oracle and fixture suite pass;
- NEEDS_REVIEW — no independent oracle run or an unresolved assumption remains;
- BLOCKED — schema, validator or admission failed.

Only ORACLE_VERIFIED_WITHIN_SCOPE may be described as independently verified. An internal duplicate formula check alone is not enough. The current ready_with_checks status must map to INTERNAL_CROSS_CHECK_PASSED and still carry a visible “external independent oracle not yet run” disclosure.

---

## 4. Independent Decimal oracle design

The oracle must be separate from the production handler and output validator. It must not import either implementation to calculate expected values.

Use Python Decimal with a fixed high-precision local context and parse each fixture value through Decimal(str(value)). Compare the handler's float outputs against the Decimal result using a documented absolute/relative tolerance derived from the output scale.

Core fixtures:

| Fixture | u (m/s) | a (m/s²) | t (s) | Expected v (m/s) | Expected s (m) | Purpose |
|---|---:|---:|---:|---:|---:|---|
| F01 | 0 | 2 | 5 | 10 | 25 | Basic acceleration from rest |
| F02 | 10 | -2 | 3 | 4 | 21 | Negative acceleration |
| F03 | -4 | 2 | 2 | 0 | -4 | Signed initial velocity |
| F04 | 7 | 0 | 0 | 7 | 0 | Zero time and zero acceleration |
| F05 | 3.5 | -0.25 | 4 | 2.5 | 12 | Decimal inputs |
| F06 | 12 | 0 | 4 | 12 | 48 | Constant velocity |
| F07 | -6 | -1.5 | 2 | -9 | -15 | Negative velocity and acceleration |

Additional checks:
- v must equal u + at;
- s must equal ut + 0.5at²;
- for t>0, s/t must equal average velocity under constant acceleration;
- scaling all velocities by k and keeping time fixed scales displacement by k;
- scaling time by k with fixed u/a follows the polynomial relation, not a naive linear rule;
- zero time yields unchanged velocity and zero displacement;
- negative time is rejected;
- bool, string, null, missing, NaN and infinity inputs are rejected;
- over-limit magnitude is rejected before handler execution.

These are proposed fixtures; they are not yet committed or run.

---

## 5. Route and planner contract

The route must:
- select Physics as the subject;
- select linear_kinematics only when the user request clearly asks for constant-acceleration kinematics;
- extract only values present in the question;
- never invent a missing initial velocity, acceleration or time;
- ask for clarification or fall back to explanation when a required value is absent;
- preserve explicit Physics subject selection rather than overwriting a valid route with domain_query.

The selected-subject rule should become:
- if the explicit subject matches the routed subject and the routed capability is declared/allowed for that subject, preserve the capability;
- if the capability is absent or payload is incomplete, use domain_query or clarification according to intent;
- never preserve a capability from a different subject;
- record whether the route was explicit or auto-detected.

This rule must be generated from the canonical route contract, not a new topic-specific mapping.

---

## 6. Runtime Admission for the slice

Before GlobalCore.route executes the handler, the slice must enforce:
1. authenticated/guest principal policy and a capability-scoped authorization receipt;
2. exact input schema and cross-field validation;
3. input bytes and numeric magnitude bounds;
4. dependency readiness (standard-library-only for this capability);
5. measured resource reservation and concurrency policy;
6. cancellation/deadline token;
7. output schema and serialized-byte cap;
8. structured result/evidence record.

Because the handler is constant-time pure arithmetic, a process worker may not be required after the benchmark proves its bounds. However, the full admission semantics should still be present so this capability exercises the same contract as heavier handlers.

Do not create a new Runtime Admission implementation only for this one handler. Build a narrow adapter that follows the approved document 04 contract and can later be reused.

---

## 7. Final lesson and learner-visible status

The model should receive:
- exact canonical result;
- units and assumptions;
- release status;
- verification checks;
- warning text;
- instruction not to alter numeric values.

The server must then validate the final lesson against the release status.

Minimum learner-visible behavior:
- show the canonical result and units in the lesson board/summary;
- show “independently verified within this calculation scope” only after the independent oracle passes;
- otherwise show a concise Bengali/English “not independently verified” notice;
- if no engine result ran, say so rather than silently implying a calculation occurred;
- do not expose stack traces, private provider metadata or internal registry details.

The model-generated disclaimer alone is insufficient. The UI status must be computed and rendered by the server/client contract.

---

## 8. Persistence and audit record

For an authenticated lesson, persist a minimal evidence record linked to the learning session:
- lesson_generation_id;
- canonical capability ID/version;
- input/output digest (avoid unnecessary raw student data);
- handler/source digest;
- input/output schema versions;
- validation/release status;
- oracle run ID and fixture digest;
- dependency/environment identity;
- timestamp;
- warning/check summary.

Do not store the entire internal execution object blindly. Review privacy, retention, RLS and database schema before choosing a column/table. Guest lessons may return the status without persistent student identity.

---

## 9. Test and benchmark acceptance

Required tests:
- QuestionRouter selects linear_kinematics only from question-grounded values;
- explicit Physics subject selection preserves the capability;
- missing values request clarification rather than fabricate;
- TaskPlanner binds the correct subject/capability/hash;
- ExecutionOrchestrator calls the declared handler;
- Runtime Admission rejects wrong type/range before handler;
- handler matches independent Decimal oracle;
- output validator rejects tampered final velocity, displacement and average velocity;
- needs_review status is rendered independently of model prose;
- final lesson cannot silently replace canonical numeric result;
- no_engine_result is visible on fallback;
- evidence summary is persisted with authenticated lesson;
- guest response does not leak private model/provider metadata;
- full API/browser E2E uses the real route with mocked model/provider only where explicitly labelled.

Benchmark profile:
- cold and warm API route;
- representative and maximum accepted numeric values;
- invalid near-boundary values;
- concurrency sweep;
- CPU/wall/RSS/output bytes;
- no new dependency imports;
- exact target runtime image.

No performance budget is assigned until these measurements exist.

---

## 10. Implementation sequence after explicit approval

1. Owner approves D01, D11 and D12 decisions affecting route contracts and release status.
2. Freeze the linear_kinematics typed schema and numeric educational scope.
3. Add the independent Decimal oracle and tests.
4. Add the generated route/output contract for this capability.
5. Add Runtime Admission adapter before handler execution.
6. Add orchestrator end-to-end tests.
7. Add server-computed evidence/release summary.
8. Add post-generation validation and UI status.
9. Add privacy-reviewed evidence persistence.
10. Run CI, target-image probe, benchmark and shadow test.
11. Promote only this capability after evidence review.

Rollback:
- disable the direct calculation route through a capability flag;
- retain domain_query/explanation fallback;
- preserve previous lesson generation path;
- do not delete the existing handler;
- retain audit artifacts for the failed release.

---

## 11. Why this slice is sufficient — and what it does not prove

If successful, this vertical slice proves:
- one capability can be selected from a real question;
- its payload is grounded in the question;
- planner and execution remain bound to the manifest;
- runtime admission enforces the contract;
- an independent oracle checks the result;
- final lesson generation preserves the computation and uncertainty;
- the learner sees the correct verification state;
- the audit record persists with the session.

It does not prove:
- all 58 capabilities are reachable;
- all 25 Subject Engines are production-ready;
- Chemistry/native workloads are safe;
- voice/OCR workers are ready;
- the product improves learning outcomes;
- the system can handle a particular concurrent-user count.

---

## 12. Audit limitations and next batch

This document proposes a vertical slice only. It did not:
- modify the QuestionRouter/API subject-selection behavior;
- add schema or Runtime Admission code;
- implement the Decimal oracle;
- add tests or run benchmarks;
- alter the lesson prompt or UI;
- change persistence or database structure.

**Next batch:** conduct a final dependency and file-level impact review for this vertical slice, including exact functions, existing tests to extend, tests to add, rollback surface and any shared code that could affect other capabilities. Then present the complete implementation batch plan for explicit approval. No code changes until the owner authorizes them.

**Current conclusion:** linear_kinematics is a suitable first vertical slice because it is already routeable, allowlisted, deterministic and low-dependency. It is not production-ready until route selection, typed admission, independent oracle, final learner-visible release status and persistence are all proven.


### Supplemental source correction — output completeness

The existing PhysicsEngine returns average_velocity_m_s, equations and assumption. The current output validator compares only final_velocity_m_s and displacement_m. The first vertical slice must not call the full result verified while those other contract fields remain unchecked. The test suite must include a tampered average-velocity result and t=0 behavior before any release promotion.

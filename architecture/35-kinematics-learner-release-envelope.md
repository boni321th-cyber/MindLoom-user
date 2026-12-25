# 35 — Linear Kinematics Learner-Visible Release Envelope & Numeric Claim Binding

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Learner-Visible Release Envelope Design  
**Document ID:** MINDLOOM-LESSON-RELEASE-035  
**Version:** 0.1  
**Status:** SUPERSEDED DRAFT — retained as historical research; use canonical release state machine and document 40 contract baseline for new work.  
**Parent documents:** 00–34, especially 21, 22, 27–29 and 33  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** final linear-kinematics evidence state from validated engine output through AI lesson generation, final response, board rendering and authenticated persistence.  
**Change type:** Documentation only. No API, AI prompt, frontend, persistence, test or database change made.

---

## 0. Executive findings

The Batch 30 runtime audit establishes that the current linear-kinematics validator:
- recomputes only final velocity and displacement using the same float formulas;
- uses a fixed 1e-9 relative/absolute tolerance;
- returns before generic output-structure validation on the successful kinematics path;
- does not validate average velocity, echoed inputs, equations, assumption or extra keys.

This batch traces that state to the learner:

1. format_engine_context includes the complete accepted result and labels it “VALIDATED SUBJECT-ENGINE COMPUTATION”.
2. The prompt tells the model to preserve numeric values and units, but its explicit “not independently verified” disclosure applies only when release_status is needs_review.
3. The kinematics path returns ready_with_checks with independent_truth_verification=false, so the explicit needs_review disclosure instruction does not run.
4. AIEngine._normalize validates lesson structure and board sequence consistency, not numerical agreement with the engine result.
5. The API returns engine_execution, route and plan, but the Next.js Lesson type does not declare an evidence/release object and the page does not render engine_execution or release_status.
6. The chalkboard displays generated lesson steps only; no canonical calculation result or verification notice is shown.
7. Authenticated persistence stores lesson_content=lesson and does not store the corresponding execution evidence.
8. When the route returns no_matching_capability, the API still generates a Global AI lesson with an empty execution list; the UI does not distinguish this from an engine-backed calculation.

Therefore a model-generated explanation can omit, alter or contradict the deterministic calculation without a post-generation release gate or a learner-visible canonical result.

---

## 1. Current data path

### 1.1 Engine context

format_engine_context:
- includes accepted result objects with display_allowed=true;
- includes release_status, checks and warning;
- includes the complete result dictionary;
- serializes up to three accepted items;
- returns an empty context if serialized size exceeds its bound.

The current kinematics result may contain:
- initial_velocity_m_s;
- acceleration_m_s2;
- time_s;
- final_velocity_m_s;
- displacement_m;
- average_velocity_m_s;
- equations;
- assumption.

The validator currently verifies only two numeric fields before returning ready_with_checks. The remaining fields are still included in the AI prompt.

The “VALIDATED” header is too strong for an object whose full schema and every numeric field have not passed validation.

### 1.2 Prompt and lesson normalization

The prompt tells the model:
- use a computation only when relevant;
- preserve numeric values and units exactly;
- explain inputs, formula, units and result;
- explicitly disclose lack of independent verification if release_status is needs_review;
- do not treat computation as source citation.

The linear-kinematics release_status is ready_with_checks, not needs_review. The prompt does not explicitly require a learner-facing disclosure that no independent oracle has run.

AIEngine._normalize checks:
- non-empty say text;
- allowed draw type/content;
- write/pronounce/explain sequence shape;
- board sequence reconstruction;
- minimum/maximum step count.

It does not compare numeric claims in say, draw or sequence against the engine result. A structurally valid lesson can therefore contradict the computation.

### 1.3 API response and frontend

api/index.py returns:
- lesson;
- engine_execution;
- route;
- plan;
- engine_architecture.

app/page.tsx:
- types lesson/steps and route;
- does not type an evidence/release object;
- stores the API response object;
- renders lesson title/steps and chalkboard content;
- does not read engine_execution, release_status, checks or warning.

The chalkboard therefore has no machine-enforced calculation status.

### 1.4 Persistence

Authenticated persistence writes:
- student_id;
- subject/topic/level/status;
- lesson_content=lesson.

It does not write engine_execution, manifest hash, release status, oracle evidence reference or a separate lesson evidence digest.

The lesson object can include private internal metadata such as _model because api/index.py removes _generation_attempts but does not remove _model. This conflicts with the nearby comment that provider/model details are not returned or persisted.

---

## 2. Proposed LearnerReleaseEnvelope

The release envelope is computed by the server. It must not be inferred from model prose.

Proposed JSON shape:

```json
{
  "release_schema_version": "1.0.0",
  "lesson_generation_id": "<opaque-id>",
  "release_state": "INTERNAL_CROSS_CHECK_PASSED",
  "subject": "physics",
  "capability_id": "physics:linear_kinematics",
  "capability_version": "0.2.0",
  "input_schema_version": "1.0.0",
  "output_schema_version": "1.0.0",
  "manifest_hash": "<digest>",
  "verification": {
    "schema_valid": true,
    "handler_succeeded": true,
    "internal_cross_check": true,
    "independent_oracle": "NOT_RUN",
    "independent_truth_verification": false
  },
  "canonical_result": {
    "final_velocity_m_s": 10.0,
    "displacement_m": 25.0,
    "average_velocity_m_s": 5.0
  },
  "learner_notice": {
    "code": "INTERNAL_CHECK_ONLY",
    "bn": "হিসাবটি অভ্যন্তরীণভাবে মিলিয়ে দেখা হয়েছে; স্বাধীন oracle যাচাই এখনো সম্পন্ন হয়নি।",
    "en": "The calculation passed an internal consistency check; an independent oracle has not yet been run."
  },
  "evidence_digest": "<digest>"
}
```

The values above are illustrative only, not a live result.

### 2.1 Release states

| State | Meaning | Learner-facing status |
|---|---|---|
| ORACLE_VERIFIED_WITHIN_SCOPE | Exact capability/schema/handler version passed approved independent oracle and all release gates | Independently checked within the stated calculation scope |
| INTERNAL_CROSS_CHECK_PASSED | Internal recomputation passed, but independent oracle evidence is absent | Internal check only; independent oracle not yet run |
| NEEDS_REVIEW | Output is structurally acceptable but one or more independent/domain checks remain unresolved | Not independently verified |
| BLOCKED | Admission, schema or output validation failed; result not used | Calculation blocked; no result was released |
| NO_ENGINE_RESULT | No capability was executed or no matching route exists | No calculation engine ran; general explanation only |
| GENERAL_MODEL_UNVERIFIED | Lesson uses general model knowledge without an approved source/oracle | General explanation; not source-verified |

Do not use a generic “verified” label for schema-valid or internally recomputed output.

---

## 3. Canonical calculation object

The canonical calculation result must be created by the server from the fully validated output model. It is separate from the model-generated lesson.

For linear_kinematics, the canonical result includes:
- final velocity and unit;
- displacement and unit;
- average velocity and unit or explicit null/not-defined at t=0;
- original normalized inputs;
- equations/assumption IDs;
- release state.

Only fields that passed the complete output schema and mathematical validation can enter canonical_result.

The frontend should render this result independently of model prose. The lesson can teach around it, but cannot overwrite it.

---

## 4. Numeric claim binding

### 4.1 Problem

The current model is instructed to preserve values, but no code proves that it did. A post-generation numeric-token check alone is insufficient because the same number can be assigned to the wrong physical quantity.

### 4.2 Proposed first-slice contract

Use structured calculation references for the canonical calculation:
- input.initial_velocity_m_s;
- input.acceleration_m_s2;
- input.time_s;
- result.final_velocity_m_s;
- result.displacement_m;
- result.average_velocity_m_s.

The model may reference these IDs in a structured calculation step. The server resolves each reference to the exact canonical value/unit.

For the first slice:
- deterministic board calculation steps should be generated from the canonical result;
- model-generated prose explains the reasoning around those steps;
- any model-provided numeric literals in calculation-specific steps must be checked against allowed input/result references;
- a conflicting or unbound numeric claim blocks release or triggers a controlled regeneration;
- no new numeric value may be silently substituted.

A future segmented speech contract may represent exact result references as typed speech segments so the spoken number is also server-resolved. Do not rewrite the entire voice/player architecture for this first slice; first prove the board/result path and test voice alignment.

### 4.3 No arbitrary examples in the calculation path

If the model wants to add a separate illustrative example with different numbers, it must label that step as a separate example and use a separately validated example payload. Otherwise the numeric-claim checker cannot distinguish an unrelated example from a wrong answer.

---

## 5. Prompt corrections

Replace the header “VALIDATED SUBJECT-ENGINE COMPUTATION” with neutral wording such as “SUBJECT-ENGINE RESULT AND VERIFICATION STATUS”.

The prompt must:
- receive release_state and independent_truth_verification;
- disclose any state where independent_truth_verification=false, not only needs_review;
- preserve canonical values/units;
- use structured result references for calculation-specific board steps;
- never call a same-formula recomputation an independent oracle;
- distinguish no_engine_result from engine-backed calculation;
- not claim OCR/document/diagram tools exist unless registered and admitted.

Prompt instructions remain advisory. The post-generation validator and UI must enforce the state.

---

## 6. API response contract

Proposed response:
- ok;
- lesson;
- release (LearnerReleaseEnvelope);
- session (when saved).

Keep raw plan/route/engine_execution in server-side logs or a privacy-reviewed diagnostic endpoint, not in the ordinary learner response unless a product requirement justifies it.

For backwards compatibility, the API may temporarily keep the existing fields while the frontend migrates, but the release envelope is the only learner-facing source of verification status.

The response must explicitly carry:
- NO_ENGINE_RESULT when no capability ran;
- BLOCKED when validation/admission failed;
- INTERNAL_CROSS_CHECK_PASSED when only internal checks ran;
- ORACLE_VERIFIED_WITHIN_SCOPE only when exact oracle evidence matches handler/schema/manifest versions.

---

## 7. Frontend rendering

The existing board design should remain a single clean chalkboard, not a new stack of cards.

Render one compact inline notice above the board:
- Bengali by default for Bengali lessons;
- English for English lessons;
- status color/semantics appropriate to warning vs verified state;
- keyboard/screen-reader announcement via role=status or aria-live;
- remains visible during play/pause/seek;
- does not alter board step count or voice timeline.

The canonical result should appear as deterministic board content or a small inline result summary, not as an unrelated dashboard card.

The frontend Lesson type must include the release envelope and validate its shape before rendering. Unknown/missing release state must fail closed to GENERAL_MODEL_UNVERIFIED or NO_ENGINE_RESULT, not default to verified.

---

## 8. Persistence contract

For authenticated sessions:
- persist lesson content;
- persist a compact release/evidence summary;
- include capability/schema/manifest versions;
- include release state and oracle evidence reference;
- include evidence digest;
- avoid raw model/provider details;
- avoid full raw engine_execution object.

The current lesson_content JSONB column has a 256 KiB size cap. An embedded release object may be acceptable if total size is checked. A separate evidence_summary column/table requires a migration and RLS/grant review.

Guest lessons should receive the same learner-visible release envelope but should not create student-linked persistence.

---

## 9. Required post-generation release checks

1. Lesson schema is valid.
2. Every calculation-specific result reference exists.
3. Every result reference resolves to a field in canonical_result.
4. All displayed units match the canonical result.
5. Numeric claims in calculation steps are either source inputs, canonical outputs or separately validated examples.
6. No unsupported calculation value is introduced.
7. Release notice is present in the envelope even if model prose omits it.
8. If no engine result exists, no engine-backed calculation reference may appear.
9. If output was blocked, no blocked result may enter lesson context.
10. The canonical result object is unchanged by lesson generation.

Do not claim semantic verification of all prose solely from numeric-token checking. High-risk natural-language claims require separate claim/evidence verification.

---

## 10. Tests required

- ready_with_checks maps to INTERNAL_CROSS_CHECK_PASSED, never ORACLE_VERIFIED.
- needs_review maps to NEEDS_REVIEW and visible notice.
- blocked maps to BLOCKED and no canonical result.
- no_matching_capability maps to NO_ENGINE_RESULT.
- general AI lesson without source maps to GENERAL_MODEL_UNVERIFIED.
- model omits disclaimer: UI still displays server notice.
- model changes final velocity: post-generation release fails.
- model changes average velocity: release fails.
- model uses wrong unit: release fails.
- model references unknown result ID: release fails.
- deterministic board result matches canonical_result exactly.
- Bengali and English notice renders correctly.
- notice remains visible during audio playback and seeking.
- authenticated persistence stores evidence digest/status and respects JSONB size cap.
- guest response carries status but no student persistence.
- provider/model diagnostics do not leak into learner payload or lesson_content.
- older saved lessons without release envelope load as legacy/unverified, never verified.

---

## 11. Audit limitations and next batch

This document is a release-envelope design. It did not:
- modify AIEngine prompt/normalization;
- create a response schema;
- change the API response;
- render a UI notice;
- add persistence;
- run browser E2E tests;
- prove actual model contradiction frequency.

**Next batch:** review the current API request/response size and body limits, frontend/API serialization, and the 256 KiB lesson_content constraint. Define exact payload budgets and evidence retention for the release envelope. No implementation until owner approval.

**Current conclusion:** the current lesson path has no enforced learner-visible link between a calculation result and the final board. A server-computed LearnerReleaseEnvelope, canonical result object and numeric reference binding are required before any kinematics result can be represented as independently verified.


### Supersession notice

This document's release-state names and response shape are not canonical. Use the end-to-end state machine in document 35 and the canonical display_state, persistence_state and evidence contracts in document 40. This file remains only as a record of the earlier UI/API analysis.

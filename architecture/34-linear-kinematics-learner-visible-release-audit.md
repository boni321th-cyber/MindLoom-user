# 34 — Linear Kinematics Learner-Visible Release Path & API/UI Reconciliation

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Learner-Visible Release and Evidence Delivery Audit  
**Document ID:** MINDLOOM-LEARNER-RELEASE-034  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — current source audit; no code/tests changed or run  
**Parent documents:** 00–33, especially 21, 27, 28 and 33  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, prompt, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The existing learner-visible release audit (document 21) remains substantially accurate when checked against the current source blobs. This batch re-verified the API, AIEngine, frontend and test paths, and found an additional route-selection hazard.

For linear_kinematics:
- the server-side engine execution and validation record is present in the API response;
- format_engine_context sends successful display-allowed outputs to the lesson model;
- the model is explicitly told to disclose lack of independent verification only when release_status is needs_review;
- current linear_kinematics is marked ready_with_checks while independent_truth_verification=false;
- the lesson prompt labels the data "VALIDATED SUBJECT-ENGINE COMPUTATION";
- the frontend Lesson type and rendering path do not expose engine_execution, release_status, warning or oracle status;
- authenticated persistence stores lesson_content, not the associated engine validation/evidence record;
- AIEngine adds _model to lesson, while API removes only _generation_attempts before returning/persisting the lesson;
- selecting a non-general subject in the UI overwrites the router's chosen capability with domain_query, potentially replacing a deterministic calculation route.

**Conclusion:** there is no enforced, learner-visible release envelope from deterministic capability execution through generated teaching content and persistence. A correct internal calculation may be lost through routing, misrepresented by the model, hidden by the UI or disconnected from its audit evidence.

---

## 1. Exact source revision evidence

| File | Blob SHA | Relevant behavior |
|---|---|---|
| api/index.py | 808cb69f474dcd10e5d2ab587dcc5e01ec721833 | subject override, orchestrator call, prompt context, API response and persistence |
| src/ai_engine.py | 3a77db24a5e464266b0c238ceb90d012ef24f27c | engine context, prompt wording, lesson normalization and _model metadata |
| app/page.tsx | 983c3dc4b1a59227925fd49d77f3f2311cf7d7ba | response typing, request, state update and learner board rendering |
| tests/test_engine_lesson_context.py | 0435c309c9e894ab6a4b69d667394570959a4059 | context/prompt/API propagation tests |

The SHAs are audit anchors for the inspected branch. Repeat the audit against the exact implementation branch and deployment commit before a code change. No tests were run in this batch.

---

## 2. API route and capability selection

### 2.1 Subject override can erase the deterministic capability

In api/index.py, _create_lesson first calls QuestionRouter(ai).understand(question). It then applies this rule:

- if the selected UI subject is not general, replace route.subject with that selection;
- if the subject is a Subject Engine, force engine_capability = domain_query and engine_payload = {"query": original question};
- otherwise clear engine_capability and engine_payload.

This unconditionally replaces any capability selected by QuestionRouter.

**Risk:** when the learner explicitly selects Physics and asks a structured numerical kinematics question, the router may have selected linear_kinematics, but the API override replaces it with domain_query. The deterministic capability may never run. This is not merely a display issue: it changes the execution semantics based on the UI subject selection.

**Required policy:** selected subject should constrain the subject identity, not silently erase a compatible capability. After applying subject selection, revalidate that the selected capability belongs to that subject. If it does, preserve it; if not, ask for clarification or choose a documented safe fallback. Do not silently downgrade a deterministic calculation to a generic query.

### 2.2 No-matching-capability fallback

If ExecutionOrchestrator returns no_matching_capability, the API replaces that execution with handled_by_global_ai_engine and an empty executions list. It then generates a normal lesson.

The learner receives a successful lesson response without a structured visible indication that no subject capability executed. This fallback may be appropriate for conceptual explanations, but it must not be presented as a computed/verified numerical answer.

---

## 3. Engine evidence sent to the lesson model

### 3.1 Context filter

format_engine_context:
- requires successful execution;
- requires validation.display_allowed is true;
- includes capability, subject, release_status, checks, warning and result;
- serializes up to three accepted outputs;
- rejects non-finite JSON values;
- returns empty context if serialized output exceeds max_chars.

This is a useful filtering boundary, but it does not enforce final learner-visible disclosure.

### 3.2 Misleading prompt label

The prompt header is "VALIDATED SUBJECT-ENGINE COMPUTATION" for every accepted engine context, including ready_with_checks with independent_truth_verification=false.

The word "validated" can be interpreted as correctness assurance. It should be replaced with a neutral label such as "SUBJECT-ENGINE RESULT — STATUS AND LIMITATIONS FOLLOW".

### 3.3 Disclosure conditional is too narrow

The prompt instructs the model to say that the result has not been independently verified only if release_status == needs_review.

The current kinematics validator returns ready_with_checks after same-formula recomputation, while explicitly leaving independent_truth_verification=false. Thus the most relevant capability path does not trigger the mandatory disclaimer, even though no independent Fraction/Decimal oracle has run.

**Required policy:** disclosure must depend on the independent_truth_verification evidence field, not only a legacy status string. If false, the generated lesson must state that the calculation passed the listed internal checks but has not passed an independent oracle. This must be a post-generation server-side invariant, not a prompt-only instruction.

---

## 4. AIEngine post-generation validation gap

AIEngine._normalize validates:
- lesson is a dictionary with a steps array;
- say/draw structure;
- allowed draw kinds and graph constraints;
- sequence write/pronounce/explain fields and bounded text lengths;
- sequence text reproduces the board content;
- minimum/maximum step count.

It does not validate:
- that the lesson preserves engine release_status;
- that the required oracle disclaimer appears when independent_truth_verification=false;
- that numeric values in the lesson match the validated engine result;
- that equation and assumption claims match the capability output;
- that a blocked/needs-review state is represented truthfully;
- that every numeric claim in spoken and written steps is tied to the validated computation or an approved source.

AIEngine._verify_grounded applies only when local reference material is present. It is not a computation-output checker and does not enforce engine release disclosure.

The model may therefore produce structurally valid teaching steps that omit or contradict the deterministic result's validation limitations.

---

## 5. Frontend visibility and contract mismatch

### 5.1 Response type

app/page.tsx defines a Lesson response type containing:
- ok/error/detail;
- lesson;
- route;
- session;
- saved.

It does not define engine_execution or an evidence/release summary. The response object is spread into React state, so the extra field may remain in memory, but the component has no typed contract or rendering logic for it.

### 5.2 Render path

The board renders lesson title, steps, draw content, voice caption, playback controls and optional quiz. The inspected rendering path does not render:
- engine capability name;
- release decision;
- independent_truth_verification;
- validation checks;
- validation warning;
- oracle version/corpus digest;
- no-engine-executed fallback state.

The frontend checks only that response.ok is true and lesson.steps is non-empty before accepting the lesson.

**Result:** the learner can see a polished lesson without knowing whether a deterministic engine ran, whether it passed an internal check only, or whether an independent oracle is absent.

### 5.3 UI must not infer release state

The frontend should render a server-provided, typed evidence summary. It must not infer verification from lesson prose, successful API status, presence of a number or a successful audio/board render.

---

## 6. Persistence and auditability

For authenticated learners, api/index.py persists lesson_content in learning_sessions. The persisted payload is the lesson object; the separate engine_execution record, route/plan identity, manifest hash, validation result, oracle status and evidence digest are not stored alongside it.

Consequences:
- later audits cannot reliably reconstruct which capability result supported a lesson;
- a changed engine/schema may make old lesson evidence ambiguous;
- learner-facing status cannot be revalidated against the original release record;
- correction/withdrawal workflows lack a canonical evidence link.

The API comment says provider/model details are not returned or persisted, but AIEngine.generate_lesson adds lesson["_model"] and the API removes only "_generation_attempts". The _model field therefore remains in the returned lesson and authenticated lesson_content. This is a source-confirmed comment/behavior mismatch and a potential privacy/operational metadata leak.

Do not solve this by persisting all internal context. Define a minimal allowlisted evidence envelope:
- capability ID/version;
- subject engine version;
- manifest hash;
- normalized input digest (avoid storing raw sensitive question unless needed);
- output digest;
- schema version;
- validation evidence dimensions;
- oracle corpus/version/digest and status;
- release decision and disclosure code;
- lesson ID/content digest;
- timestamp and retention class.

Do not persist API keys, raw provider diagnostics, internal prompts or unrestricted model context.

Guest lessons are not persisted as learning_sessions in this path. If a privacy-preserving quality audit is required for guest sessions, that needs a separate explicit retention and consent decision.

---

## 7. Current tests and what they do not prove

tests/test_engine_lesson_context.py verifies:
- only successful display_allowed outputs are formatted;
- needs_review and warning are preserved into prompt context;
- prompt contains a needs_review disclaimer instruction;
- API calls AIEngine with the formatted engine context.

It does not verify:
- selected-subject override preserves a deterministic capability;
- ready_with_checks + independent_truth_verification=false triggers disclaimer;
- final generated lesson actually contains the required disclosure;
- numeric claims in final lesson agree with engine output;
- frontend renders the release state;
- no-engine-executed fallback is visible;
- persistence stores an evidence envelope;
- _model is removed from public/persisted lesson content.

The current tests are prompt-propagation tests, not end-to-end release tests.

---

## 8. Required learner-facing release envelope

The API should return a compact, typed summary separate from the lesson prose. Proposed fields:

| Field | Purpose |
|---|---|
| execution_state | executed / no_engine_executed / failed |
| capability_id | Exact capability, if one executed |
| capability_version | Handler version |
| input_schema_version | Typed input contract |
| output_schema_version | Typed output contract |
| validation_state | schema_valid / internal_check_passed / blocked |
| independent_oracle | not_run / passed / failed / stale |
| display_state | normal / provisional / blocked |
| disclosure_code | stable localization key for the learner message |
| evidence_ref | immutable evidence record ID or digest |

Example policy:
- schema valid + handler executed + internal check passed + oracle not run → PROVISIONAL, not VERIFIED;
- independent oracle passed for exact handler/schema/corpus tuple → VERIFIED_WITHIN_SCOPE;
- oracle stale or digest mismatch → PROVISIONAL/NEEDS_REVIEW;
- malformed output or failed check → BLOCKED;
- no capability executed → AI_EXPLANATION_ONLY.

The UI should display the state using a short, calm Bangla/English explanation, not a frightening warning or a green success badge that implies proof.

Suggested learner copy for the current state:
"এই হিসাবটি নির্ধারিত সূত্রে গণনা করে অভ্যন্তরীণভাবে মিলিয়ে দেখা হয়েছে। তবে স্বাধীন পরীক্ষার মাধ্যমে এখনো যাচাই করা হয়নি।"

The copy must be server-selected from disclosure_code and localized deterministically; the model should not be trusted to invent or omit it.

---

## 9. Remediation order

1. Fix subject-selection semantics so an explicit subject does not erase a valid capability route.
2. Replace "VALIDATED SUBJECT-ENGINE COMPUTATION" with neutral status-aware wording.
3. Base mandatory disclosure on independent_oracle status/independent_truth_verification, not needs_review alone.
4. Add post-generation numeric/result consistency and disclosure validation.
5. Add a typed API release envelope and render it in the lesson UI.
6. Persist a minimal immutable evidence reference with authenticated lesson records.
7. Remove _model from public/persisted lesson objects or explicitly approve a privacy-safe metadata policy.
8. Add integration tests for each route/status/UI/persistence path.
9. Only after all this, consider production release for the exact capability digest.

No remediation was implemented in this batch.

---

## 10. Audit limitations

- No application code, prompt, UI, database or tests were changed.
- No tests were executed.
- No live model generation or browser session was run.
- No persistence schema was changed.
- No merge or deployment occurred.
- The source audit is anchored to the file SHAs in section 1 and must be repeated against the release candidate.

**Next batch:** produce a single end-to-end state-transition contract and failure matrix for linear_kinematics: route selection → quantity evidence → normalized input → admission → execution → complete output validation → independent oracle → lesson generation → post-generation check → API/UI/persistence. Explicitly define what each failure does and which learner-visible state is allowed. Keep the design documentation-only until the owner authorizes implementation.

**Conclusion:** MindLoom currently passes engine warnings into a model prompt but does not enforce or render a complete learner-facing release state. A successful lesson response is not evidence that the deterministic computation was used, independently verified or truthfully disclosed.

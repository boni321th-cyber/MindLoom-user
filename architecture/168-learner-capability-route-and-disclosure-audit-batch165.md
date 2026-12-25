# 168 — Learner-Facing Capability Route, Validation State & Disclosure Audit (Batch 165)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 165 — end-to-end learner route and release disclosure audit  
**Document ID:** MINDLOOM-LEARNER-CAPABILITY-DISCLOSURE-168  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — current source call-path audit  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No code, test, prompt, UI, route, validator, merge or deployment changed.

---

## 0. Executive decision

The repository contains a complete enough set of components to describe the learner route, but the user-facing behavior is not equivalent to the 58-declaration inventory.

Key facts:
1. The frontend defaults selectedSubject to general and always sends subject in the lesson request.
2. If a learner deliberately selects any non-general subject, api/index.py overwrites the router's capability choice with domain_query for that subject.
3. In general mode, QuestionRouter may select one of its 22 direct subject-capability pairs; it does not know the 31 cross-discipline helpers.
4. The planner binds its plan to a per-subject catalogue hash and the orchestrator revalidates that plan.
5. The validator has 18 unique direct IDs. Seven have a deterministic recomputation branch; eleven receive structure-only needs_review; all 31 helper IDs and eight direct ID names are absent from its allowlist.
6. A capability absent from the validator allowlist returns blocked_invalid_output with display_allowed=false.
7. A needs_review result has display_allowed=true and a warning. AIEngine.format_engine_context forwards release_status and warning into the prompt, which instructs the model to disclose the lack of independent verification.
8. The API response includes engine_execution, but the frontend Lesson type does not model or display it. There is no explicit learner-facing release status panel or deterministic warning component.

Therefore:
- direct GlobalCore execution tests do not prove learner route availability;
- a successful calculation with ready_with_checks is not independent truth verification;
- needs_review is currently prompt-mediated disclosure, not a hard UI release barrier;
- blocked computation can be omitted from AI context while the model still generates a general lesson.

---

## 1. Exact frontend-to-API path

### 1.1 Frontend

Source: app/page.tsx

- selectedSubject is initialized to "general".
- The ask() function always sends {question, subject: selectedSubject} to POST /api/lesson.
- In general mode, the backend can use the AI router's inferred subject/capability.
- If a learner chooses a specific subject, the backend receives a non-general subject value.

The UI's deliberate subject selection is therefore a routing instruction, not just a display filter.

### 1.2 API subject override

Source: api/index.py, _create_lesson()

Current behavior:
1. QuestionRouter(ai).understand(question) proposes a route.
2. If selected_subject != "general", the API overwrites route.subject.
3. If the selected subject is registered, it sets engine_capability = "domain_query" and engine_payload = {"query": question}.
4. Otherwise it clears engine_capability and engine_payload.
5. TaskPlanner plans the route.
6. ExecutionOrchestrator executes with plan=plan.
7. AIEngine.generate_lesson receives format_engine_context(execution).

This means explicit subject selection overrides a more specific deterministic capability proposed by QuestionRouter. The direct deterministic engine is not automatically selected for a user who explicitly chooses Mathematics, Physics, ICT or another registered subject.

This should be resolved as a routing design decision, not patched by blindly selecting a capability based only on subject.

---

## 2. Router, planner and orchestrator behavior

### 2.1 QuestionRouter

- Has 22 direct subject-capability route pairs across 21 unique ID strings.
- Five direct pairs are absent: Statistics frequency_table, pearson_correlation, probability_distribution, hypothesis_test, and Computer Science python_static_analysis.
- None of the 31 cross-discipline helper IDs appears in _ENGINE_CONTRACTS.
- The router is a proposer, not an authoritative schema validator.

### 2.2 TaskPlanner

- Reads capability_catalog(subject).
- Filters the planned action against declared executable candidates.
- Includes schema version and manifest hash in the plan.

### 2.3 ExecutionOrchestrator

- Recomputes the subject catalogue.
- Rejects stale manifest hashes.
- Checks subject/question/action/candidate consistency.
- Passes engine output and original input payload to EngineOutputValidator.

The planner/orchestrator binding is useful, but it does not repair the router's missing capability contracts or validator allowlist.

---

## 3. Exact validator state behavior

Source: src/engines/output_validator.py

### 3.1 Seven capabilities with recomputation branches

The validator has explicit recomputation branches for:
- linear_kinematics;
- projectile_motion;
- work_and_energy;
- market_equilibrium;
- price_elasticity;
- great_circle_distance;
- base_conversion.

When the input payload is available and the check passes, the validator returns:
- status = ready_with_checks;
- release_decision = ready_with_checks;
- display_allowed = true;
- independent_truth_verification = false.

These checks are bounded formula/algorithm recomputations. They are not independent external oracles and do not prove general factual truth.

The base_conversion recomputation uses Python int() and repeated divmod(), sharing core primitives with the production handler.

### 3.2 Eleven allowlisted direct IDs with structure-only review

The other allowlisted direct IDs receive bounded output-structure validation and return:
- status = needs_review;
- release_decision = needs_review;
- display_allowed = true;
- independent_truth_verification = false;
- a warning that domain correctness has not been independently verified.

The validator's structure checks cap nesting depth, dictionary/list sizes and string length, but they do not prove domain correctness.

### 3.3 Capabilities absent from the validator

If a capability is not in _SUBJECT_ENGINE_CAPABILITIES, validation returns:
- status = blocked_invalid_output;
- display_allowed = false.

This includes:
- all 31 cross-discipline helper declarations;
- direct IDs absent from the static allowlist, including one_sample_t_test, ohms_law, kepler_orbital_period, text_profile, midi_pitch_frequency, python_static_analysis, probability_distribution and hypothesis_test.

Some of these are also absent from QuestionRouter; others can be proposed by the router but then blocked at validation.

---

## 4. What the AI prompt does with validation state

Source: src/ai_engine.py, format_engine_context() and lesson-generation prompt.

format_engine_context():
- includes only executions where item.ok is true;
- requires validation.display_allowed == true;
- forwards capability, subject, release_status, checks, warning and result;
- bounds the serialized context.

The lesson prompt instructs the model:
- if release_status is needs_review, explicitly say the domain result has not been independently verified;
- do not describe it as proven or teacher-verified;
- treat computation as structured data, not a source citation;
- do not invent sources.

This is a useful prompt-level safeguard. It is not a deterministic release guarantee: the model generates the final lesson and there is no post-generation validator that proves the required disclosure was included.

Blocked outputs have display_allowed=false and are omitted from format_engine_context. The API can still generate a general AI lesson without the blocked computation. The response does include engine_execution metadata, but the frontend does not render a clear blocked/omitted-computation explanation.

---

## 5. Frontend disclosure gap

The API result includes:
- route;
- plan;
- engine_execution;
- lesson;
- engine_architecture.

The frontend Lesson Type in app/page.tsx models route/session/saved and lesson content, but not engine_execution, validation status or release warning. The UI renders the lesson rather than a separate evidence/release state.

Consequences:
- the learner does not receive a reliable, structured distinction between ready_with_checks and needs_review;
- a prompt-instructed warning may appear in generated prose, but the UI does not enforce or display it;
- blocked engine output may silently fall back to a general AI lesson from the learner's perspective;
- the frontend cannot explain whether a deterministic tool ran, was blocked, or was not selected.

Do not add a badge-only cosmetic fix. The server response needs a stable typed release envelope and the UI must render it consistently.

---

## 6. Required learner-visible release contract

A future response should carry an explicit structured state, separate from lesson prose:

- capability_status: not_selected | executed | blocked | unavailable;
- verification_status: not_assessed | structure_checked | recomputed | independent_oracle_verified | human_reviewed;
- release_decision: ready | ready_with_warning | blocked;
- display_allowed;
- warning_code and localized safe warning;
- evidence references where permitted;
- manifest/schema version;
- execution receipt ID.

Rules:
1. A prompt cannot upgrade release_decision.
2. ready_with_checks must not be labelled independently verified.
3. needs_review must have a deterministic visible warning.
4. blocked capability must not be silently represented as if it executed.
5. If fallback AI teaches the topic, label it as a general explanation without the blocked calculation.
6. No source claim may be called cited/verified unless the curriculum evidence registry approves the source/claim relationship.
7. The UI must not expose internal stack traces, reviewer identities or private source content.

---

## 7. Safe routing design direction

Do not let explicit subject selection force domain_query unconditionally.

A safer target:
1. Treat selected subject as a hard subject constraint.
2. Let a deterministic capability resolver inspect the question within that subject.
3. Validate the proposed capability ID against the canonical manifest.
4. Validate typed inputs and units before handler load.
5. If no deterministic capability matches, use domain_query or Global AI fallback.
6. Preserve why a deterministic capability was not selected.
7. Do not silently route to a different subject.
8. Return the capability selection/release state to the UI.

This design must be implemented only after the PR-0 canonical capability approval gate is resolved.

---

## 8. Acceptance tests required

1. General mode selects a supported deterministic capability when appropriate.
2. Explicit subject selection preserves the subject constraint while still allowing a matching deterministic capability.
3. Explicit subject with no matching capability falls back transparently to domain_query.
4. A capability absent from router is not selected by prompt injection.
5. A capability absent from validator is blocked before lesson context.
6. needs_review always produces a deterministic structured warning.
7. The generated lesson cannot suppress the structured warning.
8. The frontend renders ready_with_checks, needs_review, blocked and fallback states distinctly.
9. A blocked engine calculation is not described as executed.
10. A general fallback lesson remains useful and does not claim independent verification.
11. API response and frontend schema remain backward-compatible during rollout.
12. End-to-end tests cover question → route → plan → execute → validate → AI lesson → UI.

---

## 9. Evidence status

| Layer | Current status |
|---|---|
| Frontend subject default | general |
| Frontend request | always sends selectedSubject |
| Explicit non-general subject | forces domain_query |
| Router direct pairs | 22 |
| Router helper pairs | 0 |
| Planner manifest binding | present |
| Orchestrator plan revalidation | present |
| Validator allowlist | 18 unique direct IDs plus domain_query |
| Validator recomputation branches | 7 |
| Validator structure-only direct IDs | 11 |
| Validator helper allowlist | 0 |
| Validator absent capability behavior | blocked_invalid_output |
| needs_review display_allowed | true |
| independent_truth_verification | false for all validator outcomes |
| AI prompt warning | present for needs_review |
| Deterministic post-generation disclosure enforcement | not found |
| Frontend release-state rendering | not found |
| Explicit-subject deterministic resolver | not found |

**Final status: IN_RESEARCH / DRAFT.** The code has useful plan binding and validation safeguards, but learner-facing capability selection and release disclosure are not yet an authoritative, typed, deterministic contract. No route, validator, prompt or UI changes were made.

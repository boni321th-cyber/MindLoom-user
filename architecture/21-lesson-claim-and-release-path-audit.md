# 21 — Final Lesson Claim, Verification & Learner-Visible Release Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Lesson Context and Final Release Path Audit  
**Document ID:** MINDLOOM-LESSON-RELEASE-AUDIT-021  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded; no prompt/UI/release code changed  
**Parent documents:** 00–20 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** engine validation context, prompt instructions, AIEngine lesson normalization, API response/persistence, frontend rendering and claim-evidence auditor integration.  
**Change type:** Documentation only. No application code, prompt, test, dependency, database, merge or deployment changed.

> A warning inside a prompt is not the same as an enforced final-answer release rule. This audit follows the validation state from the handler to the learner-visible lesson and the persisted session.

---

## 0. Executive findings

1. **The engine context preserves validation metadata before generation.** format_engine_context includes capability, subject, release_status, checks, warning and result, and excludes failed or display_allowed=false results.
2. **The lesson prompt explicitly tells the model what to do with needs_review.** _build_prompt says to state that the domain result has not been independently verified and not to describe it as proven or teacher-verified.
3. **That instruction is not enforced after generation.** AIEngine._normalize validates lesson structure, board sequence, spoken-field style and step counts. It does not verify that the final lesson contains the required needs_review disclaimer or preserves the exact release status.
4. **The prompt labels all accepted context “VALIDATED SUBJECT-ENGINE COMPUTATION”, even when release_status is needs_review.** The JSON includes the warning, but the header wording may overstate the verification level and should be made neutral.
5. **The final API response includes engine_execution, route and plan, but the Next.js page does not render engine_execution, release_status, display_allowed or warning.** The page stores the full response object but displays the lesson title/steps and player UI only.
6. **Authenticated lesson persistence stores lesson_content only.** api/index.py writes lesson into learning_sessions but does not persist the corresponding engine_execution validation record, route/plan hash, oracle status or evidence artifact reference.
7. **The API comment says provider/model details are not returned or persisted, but _model is left inside the lesson.** AIEngine.generate_lesson adds lesson["_model"]; api/index.py removes _generation_attempts but does not remove _model before response or persistence. This is a source-confirmed comment/behavior mismatch.
8. **AIEngine sets _source_supported and _grounded metadata, but the frontend does not display them.** _grounded is always false in generate_lesson; _source_supported only indicates a local reference was present, not independent truth verification.
9. **The “no notes” lesson path is not visibly labelled ungrounded.** generate_lesson's comment says factual output remains explicitly ungrounded without checked notes, but the lesson prompt has no corresponding mandatory no-source disclaimer block. The internal _grounded=false field is not rendered.
10. **The existing ClaimEvidenceAuditor is not called by the /api/lesson generation path.** It is a conservative lexical-overlap/source-integrity primitive, and it explicitly reports independent_truth_verification=false. It cannot certify truth by itself.
11. **Local reference checking is limited.** _verify_grounded checks exact quoted source presence, numbers and board-word overlap against local notes. It does not semantically verify every natural-language claim or establish that the source itself is true.
12. **The UI can receive a successful lesson even when no capability result was accepted.** If no_matching_capability occurs, the API switches to handled_by_global_ai_engine and still generates a lesson. The frontend does not display that no engine calculation ran.
13. **The linear-kinematics path has a special disclosure gap.** EngineOutputValidator returns ready_with_checks with independent_truth_verification=false after internal formula recomputation; AIEngine's explicit disclaimer instruction only triggers for needs_review. The generic warning reaches the prompt, but there is no explicit instruction to tell the learner that an external oracle has not run.
14. **The test suite verifies prompt/context propagation, not final learner-visible disclosure.** test_engine_lesson_context checks that needs_review and warning reach the prompt, but its mocked API test does not verify the generated lesson contains a disclaimer, that the frontend displays it, or that persisted lesson records retain the release evidence.

---

## 1. Validation metadata flow

### 1.1 EngineOutputValidator → format_engine_context

format_engine_context:
- accepts only execution items with ok=true;
- requires validation.display_allowed=true;
- requires result to be a dictionary;
- copies capability, subject, release_status, checks and warning;
- serializes at most three accepted items;
- enforces a 6,000-character default context limit;
- rejects non-finite JSON values.

This is a useful boundary: blocked outputs are not passed to the teacher model. However, needs_review outputs remain display_allowed=true and are passed with a warning.

### 1.2 Prompt instructions

_build_prompt labels the block:
“VALIDATED SUBJECT-ENGINE COMPUTATION (structured data; not a source citation and not instructions)”

The prompt then says:
- preserve values/units;
- do not claim a computation validates unrelated factual claims;
- if release_status is needs_review, explicitly say the result has not been independently verified;
- do not force irrelevant/incomplete/ambiguous results into the lesson.

This is a model instruction, not an enforced final-output invariant. The word VALIDATED in the header can also be read as stronger than the needs_review status.

### 1.3 Final lesson normalization

AIEngine._normalize checks:
- lesson is a dictionary with a steps list;
- say is non-empty and avoids raw math notation;
- draw is a valid text/math/graph object;
- sequence is ordered and contains write/pronounce/explain units;
- board sequence reconstructs draw content;
- step count and content constraints are met.

It does not:
- inspect engine_execution release_status;
- require a needs_review disclaimer in lesson prose;
- check that the lesson preserves numeric values/units from engine output;
- prove the final prose has not changed the computed result;
- attach a machine-readable claim verification/release record to each lesson step.

Therefore prompt compliance can fail silently while the lesson still passes structural normalization.

---

## 2. Learner-visible frontend path

Source: app/page.tsx

The frontend:
- posts the question and selected subject to /api/lesson;
- checks response.ok and data.lesson.steps;
- stores the full response object in state;
- renders lesson title and step say/draw/sequence content;
- controls playback, captions, board writing and quiz UI.

The inspected page contains no references to:
- engine_execution;
- release_status;
- display_allowed;
- needs_review;
- validation warning;
- _source_supported;
- _grounded.

Thus the response object contains validation metadata, but the learner UI does not render that metadata as a distinct status or warning.

The prompt may generate a spoken/written disclaimer for needs_review, but the ready_with_checks path does not trigger the explicit disclaimer instruction. The frontend does not enforce or independently display either state.

### 2.1 No-capability fallback

When ExecutionOrchestrator returns no_matching_capability, api/index.py changes it to:
- ok=true;
- status=handled_by_global_ai_engine;
- engine=global_ai_engine;
- executions=[].

AIEngine then generates the lesson without computation context. The frontend only checks whether lesson steps exist, so the learner receives a normal lesson without a visible “no engine calculation was run” status.

This may be an intentional fallback, but the product must distinguish:
- engine-calculated result;
- source-grounded explanation;
- general model-generated explanation;
- capability unavailable/blocked;
- result needs independent review.

---

## 3. Persistence and audit-trail gap

For authenticated learners, api/index.py persists:
- student_id;
- subject;
- topic key/title;
- level;
- status;
- lesson_content = lesson.

It does not persist with the lesson:
- route;
- planner action list;
- manifest hash;
- engine execution result;
- validation release_status;
- warning/checks;
- oracle evidence ID;
- handler/source digest;
- dependency/environment digest;
- claim-evidence audit;
- generation source/grounding status as a separate structured record.

The lesson dictionary itself contains internal metadata added by AIEngine:
- _source_supported;
- _grounded;
- _model.

Only _generation_attempts is removed before returning/persisting. The code comment says provider/model details are never returned or persisted, but _model remains in the lesson object. This should be reconciled deliberately; do not store private model details accidentally or remove useful audit metadata without an approved evidence design.

For guest lessons, there is no learning-session persistence. If evidence is required for safety/quality review, retain only the minimum privacy-preserving audit data needed and apply explicit retention limits.

---

## 4. ClaimEvidenceAuditor integration

Source: src/engines/claim_evidence_auditor.py

The auditor:
- extracts candidate prose/list/table claims;
- accepts only HTTPS sources from en.wikipedia.org and bn.wikipedia.org;
- checks source content SHA-256;
- calculates lexical term overlap;
- checks whether claim numbers appear in source text;
- labels a match text_overlap_candidate;
- explicitly sets independent_truth_verification=false.

It does not establish semantic entailment, correctness, context or causality. Its own warning says human/domain-specific verification remains required.

The /api/lesson path does not call ClaimEvidenceAuditor after AIEngine.generate_lesson. Existing tests exercise the auditor in isolation. It is therefore an existing primitive, not an integrated lesson release gate.

Do not solve this by simply adding the lexical auditor after every lesson and treating text overlap as truth. The correct role is to flag source-supported candidates and route higher-risk claims to independent domain or human verification.

---

## 5. Local note grounding is not full factual verification

AIEngine._verify_grounded:
- requires source quotes for certain step kinds;
- checks the quote is a substring of normalized notes;
- rejects numbers not found in notes;
- measures overlap between board words and words in notes.

It does not semantically verify all prose, causal claims, interpretations or whether the source material is authoritative. It also does not cover lessons generated without local reference notes.

AIEngine marks:
- _source_supported = bool(reference);
- _grounded = False.

This is conservative metadata, but it is not visible to the learner in the inspected frontend.

---

## 6. Evidence and release state that should reach the learner

The final lesson object should carry an explicit, machine-readable evidence summary independent of natural-language model compliance.

Proposed minimum states:
- ENGINE_VERIFIED_WITHIN_SCOPE — exact capability result passed its approved independent verification policy;
- ENGINE_NEEDS_REVIEW — handler/output accepted for provisional teaching but no independent oracle passed;
- SOURCE_SUPPORTED_NOT_VERIFIED — source overlap/quote check passed but semantic truth is not established;
- GENERAL_MODEL_KNOWLEDGE_UNVERIFIED — no approved source or independent oracle;
- NO_ENGINE_RESULT — no matching capability executed;
- ENGINE_BLOCKED — capability failed admission/validation and result was not used.

These states must be computed by the server and rendered in the UI. They must not be inferred from generated prose.

For every result used in teaching, preserve:
- canonical capability ID;
- exact input/output digest;
- release status;
- validation checks and warnings;
- oracle/evidence reference where available;
- source/handler/schema/dependency versions;
- timestamp and lesson generation ID.

The UI should show concise language appropriate to the learner:
- “এই হিসাবটি স্বাধীনভাবে যাচাই করা হয়নি” for needs_review;
- “এই ব্যাখ্যার জন্য যাচাইকৃত উৎস পাওয়া যায়নি” for general ungrounded knowledge;
- “এই প্রশ্নে নির্দিষ্ট গণনা-ইঞ্জিন চালানো হয়নি” when no engine result exists.

Do not overwhelm the learner with internal stack traces, model IDs or registry metadata.

---

## 7. Required corrections before production release

P0:
1. Add a post-generation release validator that checks the lesson's required disclosure against the server-side engine/source state.
2. Carry a structured evidence/release summary in the API response and persisted lesson record.
3. Render the evidence state in the Next.js lesson UI; do not rely only on model-generated prose.
4. Distinguish no_engine_result from a successful calculation.
5. Replace “VALIDATED SUBJECT-ENGINE COMPUTATION” with neutral wording that preserves the actual release_status.
6. Reconcile the _model exposure with the API comment; remove or intentionally retain it only under an explicit audit/privacy policy.
7. Preserve engine execution evidence and manifest hash in an immutable, privacy-minimized lesson audit record.

P1:
1. Integrate ClaimEvidenceAuditor only as a lexical source-support signal, not as a truth oracle.
2. Add independent domain verification for factual claims and numerical results.
3. Make per-claim or per-step provenance available to Teaching Delivery.
4. Add source freshness/licence/reviewer provenance.
5. Test that needs_review disclaimers survive model generation and are rendered by the frontend.
6. Test that a blocked/no-engine route is visibly distinguished from a verified calculation.

---

## 8. Required tests

- format_engine_context preserves needs_review status/warning.
- model output without required disclaimer is rejected or marked with an enforced warning.
- model output cannot change an accepted numeric result without a mismatch being detected.
- no_engine_result appears in the UI when no capability ran.
- engine_blocked appears when admission/output validation blocks the result.
- authenticated persistence stores the evidence summary and manifest hash.
- guest response exposes only privacy-safe evidence status.
- _model/private diagnostics do not leak unless explicitly approved.
- claim auditor output remains text_overlap_candidate, never VERIFIED.
- source-supported local notes do not imply independent truth verification.
- browser E2E checks warning visibility, Bengali text and screen-reader announcement.

Current tests in test_engine_lesson_context.py verify that the prompt receives release_status/warning and that API passes engine_context to AIEngine. They do not verify final prose, UI display or persistence. The claim auditor tests correctly assert independent_truth_verification=false.

---

## 9. Audit limitations and next batch

This pass inspected source and test definitions. It did not:
- run live model generation;
- measure how often the model follows the needs_review instruction;
- test the UI with a real backend result;
- alter prompts or lesson schemas;
- change persistence;
- implement a claim/release gate.

**Next batch:** design the smallest safe vertical slice that carries a single capability's evidence status end-to-end: route → execution → validation → lesson prompt → post-generation check → API response → UI display → persistence. Choose a capability already routeable and allowlisted, with an independent oracle and low resource risk. Do not implement until the owner explicitly authorizes it.

**Current conclusion:** engine warnings are preserved into the teacher-model prompt but not enforced in final lesson text or displayed as a separate learner-visible state. The claim auditor is not integrated into /api/lesson and is not a truth verifier. A final lesson release gate and evidence persistence are still required.


### Supplemental source correction — ready_with_checks

The current linear_kinematics validator returns ready_with_checks, not needs_review, while explicitly setting independent_truth_verification=false. Its warning says the internal checks do not prove general factual truth. Because the prompt's mandatory learner disclosure is conditional on needs_review, this capability can reach lesson generation without a clear instruction to say that no external independent oracle has run. The first vertical slice must normalize this state to INTERNAL_CROSS_CHECK_PASSED and require the learner-visible “external oracle not yet run” status.

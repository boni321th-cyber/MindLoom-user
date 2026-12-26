# Lesson Output Provenance and Assurance: End-to-End Audit

**Document ID:** MINDLOOM-ARCH-PROVENANCE-214  
**Research batch:** 211  
**Status:** IN_RESEARCH / DRAFT — static source trace; no browser/API/database tests executed  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

## 1. Executive finding

The lesson pipeline contains useful provenance/assurance signals internally, but they are not carried as a stable, typed learner-facing contract.

Verified:
- EngineOutputValidator returns release_decision, display_allowed, checks, warning and independent_truth_verification.
- ExecutionOrchestrator attaches validation and release_status to successful tool execution items.
- format_engine_context includes capability, subject, release status, checks, warning and result when display_allowed=true.
- AIEngine lesson output may preserve optional step kind/source fields and internal _source_supported/_grounded/_model metadata.
- API response includes route, plan and engine_execution in addition to lesson.

Gaps:
1. Frontend Lesson type does not model engine_execution, validation, evidence, citations or assurance.
2. Frontend does not render release_status, warning, checks, citations or source-supported state.
3. Board rendering uses say/draw/sequence; step kind/source are ignored.
4. Voice endpoint receives narration text/language only; assurance/provenance is not carried to voice output.
5. Authenticated persistence stores lesson_content only, not route, plan, engine_execution, validation receipts or source evidence manifest.
6. AIEngine treats engine_context as computation data, not source citation. It does not require source quotes for facts derived from RAG engine_context.
7. _verify_grounded runs only against the separate reference parameter from load_reference; RAG engine_context is not passed through this checker.
8. AIEngine sets _grounded=false even when a reference is present; _source_supported reflects only bool(reference), not engine-context evidence.
9. The frontend does not display internal _source_supported/_grounded flags.
10. The model may paraphrase source evidence without returning exact citations because engine_context is explicitly not a citation and the lesson schema does not require citation IDs.

A result can therefore be internally marked needs_review, contain a warning and citations, then be passed to the lesson generator, while the final board/voice UI does not reliably preserve or display that assurance/provenance.

## 2. Verified flow

### 2.1 Subject engine
SourceGroundedSubjectEngine._search_knowledge returns approved matches, source records, reviewer/reviewed_at, retrieval metadata, citation records (passage ID, title, filename, locator, document hash, reviewer and review time), evidence_found/no_approved_evidence status and a warning when no evidence matches.

### 2.2 Validator and orchestrator
EngineOutputValidator can return release_decision, display_allowed, checks, independent_truth_verification=false and warning. ExecutionOrchestrator attaches validation and copies release_decision into release_status.

For domain_query, generic structural validation may return needs_review with display_allowed=true. knowledge_search is currently validator-blocked (Document 211).

### 2.3 Context formatter
format_engine_context accepts successful executions only, requires validation.display_allowed=true, serializes capability, subject, release_status, checks, warning and result, takes up to three execution items and caps the serialized context at 6,000 characters. It returns an empty string if serialization fails or exceeds the cap.

This preserves some assurance into the prompt, but not as a durable typed output contract.

### 2.4 Lesson generator
AIEngine._build_prompt labels engine_context as validated subject-engine computation, structured data, not a source citation and not instructions. It tells the model to preserve numeric values/units and state when release_status=needs_review. It also says computations are not citations or external evidence.

AIEngine._verify_grounded checks lesson step source quotes and numbers only when the separate reference parameter is supplied. That reference comes from load_reference(subject, topic), not from engine_context. RAG citations inside engine_context are not passed as the reference argument to _verify_grounded.

AIEngine._normalize preserves optional kind and source fields from model output, but does not require source fields for facts derived from engine_context. generate_lesson then sets _source_supported=bool(reference), _grounded=False and _model=model_name. The _grounded flag is always false in this path; it is not a positive verification receipt.

### 2.5 API response and persistence
API response includes route, plan, engine_execution, lesson and engine_architecture.

Authenticated persistence writes the lesson object into learning_sessions.lesson_content and stores subject/topic/level/status. It does not persist route, plan manifest hash, engine_execution, validator result, evidence/citation manifest, input/output digests, oracle receipts or assurance version.

Guest lessons are not persisted to a student account, consistent with the guest policy.

### 2.6 Frontend and voice
Frontend Lesson type includes lesson title/steps, route subject/level/language, session and saved. It does not declare engine_execution or assurance/evidence metadata.

The UI reads say/draw/sequence for the board and synchronized writing. It ignores step kind/source and does not display engine_execution.release_status, validation.warning, source citations, _source_supported or _grounded. Voice generation uses narration text and language; provenance metadata is not sent to TTS.

Thus internal warnings are not guaranteed to appear to the learner. The learner may see the generated lesson without knowing whether a tool was independently checked or source evidence was missing.

## 3. Required learner-facing assurance model

Do not reduce provenance to a single boolean. Recommended API object:

~~~json
{
  "assurance": {
    "content_status": "generated | source_supported | computed | mixed | ungrounded",
    "verification_status": "not_assessed | structural_only | independent_check | authoritative_review",
    "release_status": "ready_with_checks | needs_review | blocked",
    "evidence_status": "approved_evidence_found | no_approved_evidence | not_required | unavailable",
    "warnings": [],
    "citations": [],
    "verification_receipts": []
  }
}
~~~

Semantics:
- source_supported means factual statements are linked to approved evidence, not merely that a local reference exists;
- computed means a named capability produced the value, with assumptions/units and verifier status;
- structural_only never means independently correct;
- needs_review must be visible and must not look verified;
- no_approved_evidence must be visible and trigger the approved fallback policy;
- citation IDs must refer to actual retrieved source records; never synthesize citations from model output;
- verification receipts include capability ID/version, oracle/version, input/output digest, tolerance, timestamp and result;
- missing receipt means unverified.

## 4. Board and voice presentation

Keep the teaching board clean; assurance metadata should not clutter writing lines. Use a compact status area outside the board writing surface:
- evidence/source indicator with citation detail;
- calculation status distinguishing independently checked vs needs_review;
- visible warning when no approved evidence exists;
- details for assumptions, units and verification method.

Voice should not read technical metadata aloud by default. If the board presents an unverified result, narration must state the limitation naturally before presenting it as an answer. Captions and board status must remain consistent with spoken warnings.

## 5. Persistence and replay contract

For authenticated lessons, persist a versioned lesson artifact containing:
- canonical subject ID;
- original question digest and lesson ID;
- capability refs and contract/schema versions;
- plan/manifest digest;
- execution statuses;
- source evidence manifest (passage IDs, document hashes, source locators, review state);
- verification receipts and assurance object;
- lesson content version and model version;
- created_at and policy version.

Do not persist secrets, raw tokens or unnecessary raw source content. Guest lessons remain non-persistent. If a guest lesson is explicitly exported, the export should carry the same assurance metadata so it does not become misleading when detached from the live session.

## 6. Test requirements

1. needs_review displays a warning; narration never claims verified.
2. no_approved_evidence displays source/ungrounded status.
3. approved RAG evidence yields citations that remain resolvable from API to UI.
4. citation IDs cannot be fabricated by the lesson model.
5. step kind/source is preserved or explicitly rejected; never silently dropped.
6. voice preserves spoken limitation when result is unverified.
7. persistence stores assurance/evidence manifest and supports trust-state replay.
8. guest mode does not persist student data but still shows trust status live.
9. absent source evidence cannot produce source_supported=true.
10. missing independent oracle receipt cannot produce verified status.
11. failed required tool cannot display solved numeric result as verified.
12. API, frontend state, board, voice and persisted lesson agree on canonical subject and assurance.

No API/browser/database test was run in this batch.

## 7. Recommended implementation order

1. Define and version the assurance/evidence schema.
2. Make orchestrator return stable execution receipts keyed by canonical capability ID.
3. Pass RAG citations and tool results to AIEngine as separate typed blocks; pass RAG source manifest into grounding verification.
4. Require source references for factual claims derived from retrieved evidence; do not treat tool calculations as citations.
5. Return assurance/evidence metadata beside lesson content.
6. Add frontend status/citation detail view outside the teaching board.
7. Pass narration text to TTS while preserving warning sentences; carry metadata separately for UI.
8. Persist assurance/evidence manifest for authenticated lessons; keep guest behavior non-persistent.
9. Add end-to-end tests from API to board, voice and persisted record.

## 8. Status and next work

Static source trace only. No implementation, test, database, migration, merge or deployment changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 212 — reconcile evidence/assurance with response generation and normalization; define a minimal backward-compatible API response version and migration plan, then inspect existing database migrations for safe provenance storage.

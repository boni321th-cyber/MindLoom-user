# API, Lesson Response and Frontend Verification-State Boundary Audit

**Document ID:** MINDLOOM-ARCH-API-209  
**Research batch:** 206  
**Status:** IN_RESEARCH / DRAFT — source boundary audit only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** api/index.py, src/ai_engine.py, src/engines/execution_orchestrator.py, src/engines/output_validator.py, app/page.tsx and lesson voice alignment.

## 1. Executive finding

The backend already carries meaningful execution and validation metadata:
- /api/lesson response includes route, plan, engine_execution and lesson;
- ExecutionOrchestrator attaches validation and release_status to each successful execution;
- format_engine_context passes only successful outputs with display_allowed=true to lesson generation, and includes release_status, checks and warning;
- AI lesson-generation instructions explicitly require a needs_review computation to be described as not independently verified;
- the validator distinguishes ready_with_checks, needs_review and blocked_invalid_output.

However, the frontend consumes and renders the lesson steps, not the structured engine_execution validation records. The current user-visible verification boundary therefore depends on the AI-generated lesson text faithfully preserving the warning. The UI does not independently display a structured, machine-checked assurance state. This is a significant trust-boundary gap.

## 2. Verified API request and response contract

### 2.1 Lesson request
api/index.py LessonRequest defines:
- question: string, length 1–6000;
- subject: one of general plus 25 subject IDs;
- level: optional beginner/intermediate/advanced.

This is a compact request contract, but it does not include a typed capability ID or typed capability payload. The current API expects QuestionRouter to interpret the question.

### 2.2 Lesson success response
The backend constructs a success object with:
- ok;
- route;
- plan;
- engine_execution;
- lesson;
- engine_architecture;
- optionally session for authenticated users.

It does not attach a separate top-level assurance summary that the frontend must enforce before display. The engine_execution array contains per-tool validation details.

### 2.3 Frontend consumption
app/page.tsx Lesson type declares lesson, route and session but does not declare engine_execution or plan. The fetch handler reads the response and stores the lesson; it does not map engine_execution into UI state. This means validation metadata is effectively discarded by the current client state model, even though it remains present in the raw response.

This is not a TypeScript runtime rejection—extra JSON fields are allowed—but the application does not use those fields to display a trust state.

## 3. Current validator-to-lesson path

The source flow is:

1. QuestionRouter.understand(question).
2. Optional UI-selected subject override.
3. TaskPlanner.plan(route).
4. ExecutionOrchestrator.execute(route, plan).
5. Per-result EngineOutputValidator.validate(...).
6. Validator result attached as validation and release_status.
7. format_engine_context(execution) accepts only item.ok=true and validation.display_allowed=true.
8. It serializes capability, subject, release_status, checks, warning and bounded result into AI lesson context.
9. AIEngine prompt says needs_review must be described as not independently verified.
10. /api/lesson returns engine_execution and lesson.
11. Frontend renders lesson steps and does not separately render structured assurance metadata.

This is better than passing raw unvalidated tool output directly to the lesson model. However, the model-generated explanation is not a reliable replacement for a frontend-enforced trust state.

## 4. Important distinction: display_allowed vs verified

EngineOutputValidator returns:
- ready_with_checks for selected recomputed paths;
- needs_review for subject engine outputs that pass bounded structural checks but have no independent truth verification;
- blocked_invalid_output with display_allowed=false for invalid/unknown output.

For needs_review, display_allowed=true and independent_truth_verification=false. This is a deliberate ability to show a useful but unverified result. The frontend must not convert this to a verified badge, green check, proven result or source-backed claim.

The safe UX should display a neutral state such as "গণনাটি কাঠামোগতভাবে যাচাই হয়েছে; স্বাধীনভাবে সঠিকতা যাচাই করা হয়নি" with capability-specific detail. For A0/A1/A2, UI labels must come from a trusted server policy, not the AI-generated prose.

## 5. API subject override behavior

When a learner deliberately selects a subject other than general, _create_lesson overrides the router's subject:
- if the selected subject exists in GlobalCore subjects, it sets engine_capability=domain_query and engine_payload={query: original question};
- otherwise it clears engine_capability and engine_payload.

This preserves the selected subject for domain-level lesson generation, but it does not select the subject's deterministic capability. That behavior should remain explicit in the contract: a subject selection is not equivalent to selecting a deterministic tool. The future canonical API should distinguish:
- subject preference;
- intent;
- capability selection;
- typed capability payload;
- clarification requirement.

Do not silently reinterpret a subject dropdown as authorization to execute a particular deterministic capability.

## 6. Voice alignment boundary

The voice API returns:
- audio_base64/audio_mime;
- word_boundaries with text/start/end/source_start/source_end;
- alignment_complete;
- voice provider/model/locale.

The frontend builds a teaching timeline and merges word boundaries with timeline segments. If alignment is incomplete, the frontend can estimate timing from the lesson timeline and audio duration. This fallback supports playback but is approximate, not exact word-level synchronization.

The current Lesson type does not carry engine verification metadata, and voice alignment status is a separate axis. Do not conflate:
- content correctness assurance;
- audio generation success;
- word-level alignment completeness;
- learner progress/mastery.

A lesson can be unverified but perfectly aligned, or verified calculation content with approximate voice timing.

## 7. Proposed canonical response envelope

Do not break the existing response shape in one step. Add a versioned, additive envelope first:

LessonResponseV2 {
  response_schema_version,
  request_id,
  ok,
  lesson,
  route_summary,
  execution_summary,
  assurance_summary,
  warnings,
  session
}

Per execution:
ExecutionReceipt {
  subject_id,
  capability_id,
  contract_digest,
  execution_status,
  validation_status,
  assurance_level,
  display_policy,
  independent_verification,
  verification_receipt_ref,
  warnings,
  result
}

Constraints:
- result only appears if display policy allows it;
- blocked outputs are never placed in lesson-generation context;
- needs_review is displayable only with an explicit warning;
- independent_verification is derived from an authenticated oracle receipt, never a model claim;
- the UI must use stable enums, not parse warning prose;
- assurance summary is computed server-side from all included executions;
- response version is additive and old clients retain legacy fields during a migration window;
- never expose internal stack traces, provider secrets, raw hidden prompts or unrestricted source payloads.

## 8. Frontend trust-state design

The client should eventually parse and render structured assurance state separately from lesson prose.

Required UX states:
- **No deterministic capability used:** no computation assurance indicator; lesson is AI-generated.
- **Validated structure / needs review:** neutral warning; do not imply truth.
- **Independent oracle verified:** show exact scope and oracle method/version; never imply the entire lesson is verified.
- **Blocked output:** do not display the invalid computation; lesson may continue only if it can be generated safely without that result.
- **Partial execution:** show which capability succeeded/failed; do not hide failure behind a successful lesson.
- **No matching capability:** clearly distinguish ordinary AI teaching from tool-backed computation.

The assurance indicator must be attached to the exact claim/result it qualifies. A single lesson-level "verified" label would overstate evidence.

## 9. Failure-path audit requirements

Test:
- validator returns needs_review and frontend displays neutral warning;
- validator blocks output and the invalid result is absent from lesson context and UI;
- validator/oracle missing does not create verified status;
- engine execution failed but lesson generation still succeeds: ensure the UI does not imply tool-backed correctness;
- partial execution retains per-capability status;
- response has unknown future fields and old client safely ignores them;
- missing assurance object degrades to unverified, not verified;
- voice alignment_complete=false does not affect correctness status;
- guest response has no persisted session and does not leak account-bound assurance records;
- API error responses do not expose sensitive internal diagnostics.

## 10. Additional important concern

The API can generate a lesson even when execution status is execution_failed or partially_executed; only no_matching_capability is explicitly normalized to global AI handling. This may be acceptable if the lesson is clearly AI-only and does not use failed tool output, but the response needs an explicit execution summary so the UI does not conflate lesson generation success with computation success.

format_engine_context currently filters out execution items that are not ok or whose validation does not allow display. That is a useful safety property. However, the response/lesson UI still needs to preserve which tool did not run and why, without revealing internal exceptions.

## 11. Migration plan

Stage 0 — response snapshot:
- capture current guest and authenticated /api/lesson success/error response shapes;
- snapshot execution success, needs_review, blocked, partial and no-matching states;
- snapshot frontend's current behavior for unknown fields.

Stage 1 — additive server envelope:
- add response_schema_version and bounded assurance_summary;
- preserve all legacy fields;
- do not change execution routing.

Stage 2 — typed client model:
- define exact TypeScript unions matching server enums;
- parse unknown JSON at runtime instead of unsafe casting to Lesson;
- missing/unknown assurance values default to unverified;
- preserve warnings and per-execution references.

Stage 3 — claim-level UI:
- show neutral state next to computation/claim;
- keep lesson-level AI-generated status separate;
- never show verified based only on structure validation.

Stage 4 — deprecate legacy fields only after telemetry and client compatibility evidence.

No frontend or API code changes are authorized by this research document.

## 12. Acceptance criteria

- Backend response schema is versioned and validated.
- Frontend runtime parser rejects malformed envelopes and safely ignores additive fields.
- Every displayed deterministic result has a corresponding execution receipt.
- needs_review remains visible and neutral.
- blocked output never reaches learner-facing board or lesson context.
- no-matching/failed/partial execution is distinguishable from successful tool-backed computation.
- oracle verification is tied to a specific capability output digest.
- voice alignment and content assurance are separate.
- guest/authenticated privacy behavior remains unchanged.
- old client compatibility is measured before any breaking response change.

## 13. Research references

- JSON Schema 2020-12 defines structural validation vocabularies; it does not establish semantic truth: https://json-schema.org/specification.
- OpenAPI 3.1 is the appropriate API schema family for a JSON Schema-aligned response contract: https://spec.openapis.org/oas/v3.1.2.html.
- Google SRE canary guidance recommends partial, time-limited exposure, representative traffic and multiple service indicators; canary is not a substitute for offline correctness tests: https://sre.google/workbook/canarying-releases/.

## 14. Next batch

Batch 207 — perform a complete response and persistence boundary audit for guest vs authenticated lesson, session storage, assessment generation/submission, diagnostic reasoning, and learner-facing assurance. Focus on whether tool correctness metadata can be persisted safely without leaking into mastery or assessment claims. No source changes before approval.

**No source, API, frontend, database, test, dependency, merge or deployment changes were made.**

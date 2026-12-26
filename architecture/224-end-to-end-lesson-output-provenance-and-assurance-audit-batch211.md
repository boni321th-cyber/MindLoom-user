# End-to-End Lesson Output Provenance & Assurance Audit

**Document ID:** MINDLOOM-ARCH-PROVENANCE-224  
**Research batch:** 211  
**Status:** IN_RESEARCH / DRAFT — source tracing and target release contract only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.

## 1. Executive finding

The current system preserves some execution metadata internally, but it does not preserve a complete, learner-visible provenance chain from a capability/source to the final lesson, board, voice, assessment and saved record.

Current behavior:
- GlobalCore/ExecutionOrchestrator returns execution results with validation/release metadata.
- format_engine_context passes only successful, display-allowed results to AIEngine and preserves some warnings/checks.
- AIEngine receives source/reference and engine context, generates lesson steps, then _normalize keeps only say/draw/sequence and optional kind/source.
- _verify_grounded performs exact-quote presence, number presence and lexical overlap checks; it does not prove semantic entailment or authority.
- _source_supported indicates a reference object was supplied; _grounded remains false. Neither is a claim-level verification receipt.
- API response includes route, plan, engine_execution and lesson.
- The frontend primarily renders lesson; it does not expose canonical capability identity, validation/assurance status or source provenance to the learner.
- Authenticated persistence writes lesson_content into learning_sessions but does not persist the execution, source, claim, verification or release receipt graph.
- Voice synthesis receives concatenated raw narration text and language; it is not bound to lesson revision ID, content digest or claim IDs.
- Assessment generation uses a lesson JSON excerpt and does not bind questions/answer keys to immutable lesson claims or verification receipts.
- There is no final claim/evidence audit after AI lesson generation and before return/display/save/voice.

The result is a lesson that can be structurally valid while its factual/claim provenance is incomplete or invisible.

## 2. Current end-to-end path and loss points

```mermaid
flowchart TD
  Q["Learner question + subject"]
  R["QuestionRouter"]
  P["TaskPlanner + manifest hash"]
  X["ExecutionOrchestrator / GlobalCore"]
  V["EngineOutputValidator"]
  C["format_engine_context"]
  A["AIEngine generates steps/say/draw/sequence"]
  N["_normalize + lexical/number checks"]
  J["API JSON: route + plan + execution + lesson"]
  UI["Frontend renders lesson"]
  DB["learning_sessions.lesson_content"]
  TTS["Voice request: raw text + language"]
  AS["Assessment: lesson excerpt → MCQ"]
  Q --> R --> P --> X --> V --> C --> A --> N --> J
  J --> UI
  J --> DB
  UI --> TTS
  DB --> AS
```

Loss points:
1. Capability identity may already have been reduced from subject:capability to a bare name before validator.
2. Execution warnings may be included in model context but are not rendered as user-facing assurance metadata.
3. The LLM can paraphrase or add claims after the engine result; no claim-level final audit checks the finished lesson.
4. _normalize removes most unknown pedagogical/provenance fields.
5. API JSON includes engine_execution, but frontend ignores it.
6. Saved lesson JSON is separated from its execution/source context.
7. Voice and assessment requests do not carry revision/digest/claim references.

## 3. Current trust-label semantics

Do not conflate:
- ok=true: handler/normalizer completed without a reported error;
- display_allowed=true: structural policy permits the result to be shown under its current warning state;
- needs_review: output requires review or has limited evidence;
- source_supported=true: a reference object was supplied;
- _grounded=false: the lesson has not been independently grounded at claim level;
- verified_for_scope: a future claim-level status backed by independent evidence and rights receipts.

A structural validator must not be rendered as factual verification. The presence of a source or exact quote does not establish that it entails the claim.

## 4. Required trace chain

Every request should be traceable through:
request_id → route_id → plan_id/manifest_hash → execution_id/canonical capability ID + version → validation_receipt_id → claim_id → evidence_item_id/oracle_receipt_id → rights_decision_receipt_id → release_receipt_id → lesson_revision_id/content_digest → step_id/beat_id → voice_job_id/voice_render_id/alignment → assessment_item_id → learning_evidence_event_id.

Each trace edge must bind digests and versions. Do not use raw user prompts or lesson text as metric labels.

## 5. Target API response contract

Keep current fields for compatibility, but add:
- lesson_revision_id;
- content_sha256;
- lesson_schema_version;
- taxonomy_version;
- capability_manifest_hash;
- canonical_capability_refs[];
- execution_status;
- validation_status;
- assurance_class;
- provenance_status (complete, incomplete_legacy, unverified, disputed);
- claim_status_summary;
- source_summary[] with safe title/locator/authority/freshness;
- channel_release_receipts[].

Do not expose raw internal prompts, hidden source text, private reviewer notes or secrets. The API must not let the LLM author any of these IDs/statuses.

## 6. Final lesson claim audit

Run after AIEngine generation and normalization:
1. parse the finished lesson into candidate factual/derived claims;
2. map each candidate claim to server-known capability output, source span, oracle receipt or mark it unverified;
3. verify exact number, unit, date, entity and formula consistency;
4. detect unsupported additions and contradictions;
5. check source authority/freshness and rights;
6. assign per-claim status and permitted channels;
7. block or downgrade claims that do not pass;
8. bind the final claim pack to content digest.

LLM claim extraction and NLI may triage candidate claims; they cannot issue verified status. Server assigns claim IDs and resolves evidence IDs.

## 7. Frontend/board display contract

The learner UI should show:
- which capability or global AI route produced the result;
- whether a deterministic computation executed;
- whether independent verification passed;
- source title and exact locator for source-derived claims;
- a clear "general explanation — not independently verified" state where appropriate;
- disputed/stale/revoked warnings;
- no badge for structural validation alone.

Board beats reference stable claim IDs. A step with multiple claims may show mixed statuses. Do not label the whole lesson verified if only some claims pass.

The UI should remain concise: show a small source/assurance affordance with detail on demand rather than adding noisy cards to the teaching board.

## 8. Voice and assessment binding

### Voice
- voice request references lesson_revision_id + content_sha256 + beat IDs;
- server loads narration from immutable lesson revision;
- checks AUDIO_TTS rights and active voice release receipt;
- voice render stores provider, voice, model, audio digest, alignment status and revision reference;
- revocation prevents completion/replay even if audio generation already finished.

### Assessment
- assessment item references lesson_revision_id + content digest + claim IDs;
- only active claims allowed for assessment may be used;
- answer key/rubric must have its own validation receipt;
- invalidated/revoked claims invalidate dependent questions;
- learner evidence event references item version and claim/KC IDs.

## 9. Persistence requirements

Current learning_sessions.lesson_content is not a provenance store. Persist:
- immutable LessonRevision;
- claim/evidence/verification/rights/release sidecars;
- voice render/alignment metadata;
- assessment item/key receipt;
- learner evidence event;
- revocation/deletion receipts.

Keep lesson content and progress separate. Guest lessons remain ephemeral unless an explicit authenticated save operation is approved.

## 10. Required acceptance tests

1. Successful capability execution retains canonical ID/version/digest through API response.
2. Failed/blocked execution cannot create a verified calculation claim.
3. No-source general explanation is explicitly unverified.
4. Source quote that does not entail claim is rejected/downgraded.
5. New unsupported claim inserted by LLM is detected by final lesson audit.
6. Frontend displays engine and assurance status from API metadata.
7. Saved revision contains content digest and claim/evidence sidecars.
8. Voice request with mismatched revision/digest is rejected.
9. Voice TTS rights denied prevents provider call.
10. Assessment item binds to revision and validated claim IDs.
11. Source revocation blocks board read, voice replay and assessment use.
12. Guest lesson does not persist without explicit authenticated save.
13. Legacy lessons remain provenance_incomplete; no historical verified receipt is fabricated.

## 11. Supporting research

- Document 211 — production API route-chain and capability reachability audit.
- Document 212 — lesson route security, trust-boundary and resource-budget audit.
- Document 213 — Phase 1 consolidated blocker register.
- Appendix A — independent oracle and golden-vector source inventory.
- Appendix B — resource/complexity/admission-budget audit.
- Appendix C — retry/circuit-breaker/concurrency/cancellation audit.
- Appendix D — persistence/idempotency/retention/privacy threat model.
- Appendix E — 25-subject privacy/authorization/data-flow matrix.
- Appendix F — untrusted-source/prompt-injection/evidence trust boundary.

## 12. Status

**IN_RESEARCH / DRAFT.** This is a source-level provenance audit and target contract. No final claim auditor, API response field, UI assurance display, provenance table or revision migration was implemented.

No source code, tests, database, migration, API, frontend, provider, worker, merge or deployment changed.

**Next:** Batch 212 — immutable lesson revision, claim release and revocation state machine (Document 215).


## 13. Additional source-trace clarification — RAG evidence vs local reference

The source-level follow-up confirms an important distinction:
- AIEngine.generate_lesson calls _verify_grounded only when its separate reference argument is truthy.
- That reference is obtained through load_reference(subject, topic); the RAG result embedded in engine_context is not passed as the reference argument.
- Consequently, _verify_grounded does not validate that lesson claims derived from RAG engine_context are entailed by those retrieved passages.
- format_engine_context preserves citation metadata and warnings in the prompt, but the lesson output contract does not require exact citation IDs for RAG-derived claims.
- AIEngine._normalize preserves optional step kind/source only when the model emits them; it does not make them mandatory for RAG-backed factual claims.

The final claim/evidence audit must consume a server-owned evidence manifest from the RAG result, independently of the local-note reference checker. Do not treat _source_supported=true as evidence that RAG citations were checked or that each lesson claim is supported.

The authenticated persistence path has a separate schema concern: committed migrations cap lesson_content at 262,144 bytes and do not persist execution/claim/verification receipts. See the Batch 213 migration addendum in Document 216 for the 25-subject database constraint mismatch and read-only schema inspection protocol.

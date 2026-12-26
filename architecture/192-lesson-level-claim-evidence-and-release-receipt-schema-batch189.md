# Lesson-Level Claim, Evidence & Release Receipt Schema

**Document ID:** MINDLOOM-ARCH-VERIFY-192  
**Research batch:** 189  
**Status:** IN_RESEARCH / DRAFT — provenance schema and API boundary design; no database or API changes  
**Current baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 00-architecture-plan, 166–191  
**Scope:** Connect capability outputs and evidence to the final lesson, board steps, voice segments, saved lesson sessions and export rights through immutable claim-level provenance.

## 1. Executive decision

Current lesson generation does not carry claim-level provenance end to end:
- AIEngine.format_engine_context serializes execution capability/result information into text, not typed evidence/claim references.
- Lesson generation returns structured lesson content (title/objective/steps and teaching fields) without server-issued claim IDs, evidence links or verification receipts.
- LessonPlayer renders step text and voice but does not receive claim-to-step provenance mappings.
- The voice API receives text/language/voice parameters, not source/claim/release IDs.
- Saved learning_sessions persist lesson_content JSONB; no normalized lesson-claim/evidence/release sidecar is present in the inspected migrations.
- lesson_content has a 262,144-character guard; provenance must not be appended as unbounded source text to this JSON payload.

**Decision:** treat a lesson as an immutable revision plus a separate provenance sidecar. The sidecar maps every factual or computational claim to its evidence, oracle receipt, rights decision and permitted output channels. The board and voice consume the same released lesson revision and claim map.

Do not let the LLM invent claim IDs, evidence IDs, source locators, oracle results or verified states.

## 2. Current pipeline and gaps

Current path:
1. API receives the learner's question and subject.
2. QuestionRouter and TaskPlanner produce a capability plan.
3. ExecutionOrchestrator runs shared tools and/or GlobalCore subject capabilities.
4. EngineOutputValidator checks output shape and selected numerical invariants.
5. format_engine_context turns execution results into context text.
6. AIEngine.generate_lesson creates lesson JSON.
7. API returns lesson plus engine execution metadata and may save lesson_content.
8. LessonPlayer renders say/write/diagram/sequence fields and requests voice audio separately.

Gaps:
- No stable claim IDs exist before lesson generation.
- Tool output and source evidence are not separated into typed claim/evidence records.
- A capability's execution result is not automatically a source citation.
- A structure-only needs_review result can still have display_allowed=true.
- Final lesson text can introduce claims not present in the execution result.
- No deterministic check maps every factual clause in the final lesson to evidence/oracle coverage.
- Voice synthesis is not bound to the exact released lesson revision or rights decision.
- Board text and voice segments cannot show which claim/source supports a word or sentence.
- Saved lesson_content does not preserve a normalized immutable provenance graph.

## 3. Core data model

### 3.1 LessonRevision

Immutable metadata for one generated lesson version:
- lesson_revision_id;
- optional learning_session_id (guest lessons may be ephemeral);
- learner/user scope or guest scope;
- subject_id and learner level;
- normalized question digest;
- route plan ID and manifest hash;
- capability execution IDs and capability versions;
- AI provider/model/version and prompt/template version;
- lesson schema version;
- content digest and content size;
- generation timestamp;
- provenance status;
- release status;
- supersedes_revision_id when regenerated.

Lesson content remains in the existing lesson_content payload or an approved content store. The revision record points to its digest; it does not duplicate the whole lesson or source corpus.

### 3.2 LessonClaim

One atomic, reviewable claim or teaching assertion:
- claim_id (server-generated);
- lesson_revision_id;
- claim_text and normalized claim digest;
- claim_type;
- scope/domain and relevant units;
- assumptions/conditions;
- risk class;
- verification_state;
- release_state;
- source/evidence coverage status;
- claim extractor/version and extraction confidence;
- optional parent/derived-from claim IDs.

Claim IDs are assigned by the server after candidate extraction. LLM-provided IDs are ignored.

### 3.3 EvidenceItem and ClaimEvidenceLink

EvidenceItem contains:
- evidence_item_id;
- source_id and source_version;
- exact source locator (URL/document ID/page/section/paragraph/table/record ID);
- source publisher/authority;
- content digest;
- permitted excerpt digest and excerpt only when rights allow;
- source date and retrieval timestamp;
- license/rights policy ID;
- source status (active, stale, revoked, disputed);
- language and jurisdiction where relevant.

ClaimEvidenceLink contains:
- claim_id;
- evidence_item_id;
- relation: supports, contradicts, qualifies, defines, illustrates or contextualizes;
- exact source span locator;
- support strength and limitations;
- rights decision ID;
- reviewer/verification event.

A source title or URL alone is not proof of support. The link must identify the exact evidence span or structured record used.

### 3.4 VerificationReceipt

An immutable result from a deterministic oracle, independent software, authoritative reference or qualified reviewer:
- verification_receipt_id;
- claim_id or capability_execution_id;
- verifier/oracle ID and version;
- independence rationale;
- implementation and dependency digests;
- input digest and normalized units;
- expected/actual result digest;
- exact-match or tolerance policy;
- reference data/source version;
- result: pass, fail, partial, blocked or not_evaluated;
- limitations and checked domain;
- execution resource measurements;
- reviewer/approval event;
- timestamp.

The capability handler cannot create a trusted VerificationReceipt for itself. The verification service creates it after independent comparison.

### 3.5 RightsDecisionReceipt

One decision for one operation and one data scope:
- rights_decision_id;
- source/evidence IDs and versions;
- operation: INTERNAL_RETRIEVAL, EXTERNAL_MODEL_PROMPT, EMBEDDING, LEARNER_DISPLAY, AUDIO_TTS, EXPORT, CACHE or RETENTION;
- subject/tenant and purpose;
- provider/model where relevant;
- allow/deny/conditional;
- policy version and reason;
- decision timestamp and expiry/revocation reference.

Rights are operation-specific. Permission to retrieve internally does not imply permission to send text to an external model, synthesize it as audio or export it.

### 3.6 LessonReleaseReceipt

Release decision for a specific lesson revision/claim/output channel:
- release_receipt_id;
- lesson_revision_id and content digest;
- claim IDs included;
- verification and rights receipt IDs;
- output channel: board_display, voice, caption, save, export or share;
- permitted/blocked status;
- warnings and unresolved claims;
- policy version and decision timestamp.

The same lesson can be permitted for board display but not external TTS or export if rights differ.

## 4. Claim types and required evidence

| Claim type | Minimum verification/evidence | Default release behavior |
|---|---|---|
| calculation_result | capability execution + independent oracle receipt + units/tolerance | Release only when verified_for_scope |
| source_derived_fact | exact source span + source authority + rights decision | Release with citation if source is active and permitted |
| standard_or_definition | authoritative standard/reference version | Release with source/version and scope |
| statistical_result | independent statistical oracle + assumptions + sample definition | Release with method and limitations |
| historical_or_current_fact | primary/authoritative source and date/version | Release with citation and freshness |
| legal_or_policy_claim | jurisdiction-specific authoritative source + qualified review | Block as advice; release only within approved educational scope |
| health_or_training_claim | authoritative source and qualified review where high-risk | Block individualized diagnosis/treatment claims |
| engineering_result | independent calculation, units, assumptions and qualified review where safety-relevant | Release as educational calculation, not design approval |
| structural_or_argument_check | explicit rubric/schema and reviewer if normative | Label as structural feedback, not truth/validity unless formally proven |
| illustrative_example | generated example, clearly marked hypothetical | Release as illustrative, never as an external fact |
| analogy_or_metaphor | pedagogy review and no hidden factual assertion | Release as analogy; distinguish from literal claim |
| quotation | exact source span, attribution and operation-specific rights | Block if quotation rights/attribution are unresolved |
| exercise_answer | independent answer oracle or proof/checkable derivation | Release with worked reasoning and verification status |
| general_explanation | no external evidence required if not source-grounded; model provenance retained | Label unverified general explanation; do not display a verified badge |

## 5. Lesson step and board mapping

Every generated step receives a server-issued step_id. The provenance sidecar maps:
- lesson_revision_id;
- step_id;
- field path (say, write, draw, sequence, summary, practice);
- claim_id list;
- exact text digest;
- text span offsets;
- release_receipt_id.

Text offsets must specify a stable coordinate convention:
- Unicode code point offsets for server-side text spans;
- UTF-16 offsets only when required by a browser/editor API;
- both are stored explicitly if conversion is needed;
- offsets are validated against the exact text digest.

If a lesson step is edited, the digest changes and the old claim map cannot be reused without revalidation.

The board can show a compact citation/source marker attached to the relevant step or phrase. Hiding captions or changing writing speed must not remove the underlying provenance.

## 6. Voice segment and word alignment mapping

Voice is a derivative of the released lesson text, not a separate source of truth.

VoiceSegmentClaimMap:
- lesson_revision_id;
- voice_render_id;
- segment_id;
- text digest;
- claim IDs;
- start/end timestamps;
- word/phrase offsets when available;
- TTS provider/model/voice version;
- audio digest;
- rights decision ID for AUDIO_TTS;
- release receipt ID.

Rules:
- TTS receives only text permitted for AUDIO_TTS.
- Voice output must reference the same lesson_revision_id and text digest as the board.
- If voice text differs from board text, create a new revision or a separately validated narration variant.
- Word-level alignment is a timing map, not proof of pronunciation accuracy or factual correctness.
- A pronunciation lexicon/reference version is separate from the TTS model version.
- Revocation invalidates future audio generation and any cached audio where policy requires it.

## 7. Claim-to-release pipeline

1. **Capability execution:** produce typed result, capability version, assumptions, units, evidence references and execution digest.
2. **Verification:** run independent oracle/reference checks and create VerificationReceipt; do not trust handler self-attestation.
3. **Evidence pack:** assemble permitted evidence items and operation-specific rights decisions.
4. **Claim candidate extraction:** LLM may propose claim text and candidate relations, but cannot create IDs or mark claims verified.
5. **Server identity:** assign claim IDs, normalize text and compute digests.
6. **Claim validation:** compare claims with tool outputs/evidence; detect unsupported, contradicted, overgeneralized or out-of-scope claims.
7. **Release gate:** create release decisions per claim and output channel.
8. **Lesson generation:** AIEngine receives only released claim/evidence summaries and explicit unverified-general-explanation allowances.
9. **Final lesson audit:** extract/compare claims from the final generated lesson; any new unsupported factual claim is removed, rewritten, marked unverified or blocked.
10. **Step mapping:** assign step IDs and map text spans to claim IDs.
11. **Voice rendering:** create voice only from the released text digest and AUDIO_TTS rights decision.
12. **Persistence/response:** save lesson content and normalized provenance sidecar; return the same revision/receipt identifiers to the client.

Claim extraction is a candidate-generation aid. It is not the oracle and cannot prove that all claims were found. Use deterministic schema checks, independent references and targeted human review for high-risk content.

## 8. API response contract — additive only

Proposed optional response object:
- provenance.schema_version;
- provenance.lesson_revision_id;
- provenance.content_digest;
- provenance.provenance_status;
- provenance.release_status;
- provenance.claims[] with claim_id, step_id, field_path, text_digest, verification_state, release_state;
- provenance.evidence[] with evidence_item_id, source title/publisher, source version, locator and permitted citation URL;
- provenance.verification_receipts[] with receipt ID, oracle/version, result and tolerance summary;
- provenance.rights_receipts[] with receipt ID, operation and allow/deny;
- provenance.warnings[];
- provenance.coverage_summary (supported, verified, unverified, blocked claim counts).

Existing API fields (ok, route, plan, engine_execution, lesson, engine_architecture, session/saved) remain unchanged. Older clients ignore the optional provenance object.

Never return raw source documents, secrets, private notes or unlicensed excerpts in this object.

## 9. Supabase persistence boundary

Keep lesson_content as the compact learner-facing content payload. Store provenance as normalized sidecar records:
- lesson_revisions;
- lesson_claims;
- evidence_items (or references to the canonical evidence registry);
- claim_evidence_links;
- verification_receipts;
- rights_decision_receipts;
- lesson_release_receipts;
- lesson_step_claims;
- voice_render_records;
- voice_segment_claims.

The existing learning_sessions row can reference lesson_revision_id. Guest lessons may use ephemeral in-memory IDs and return receipts without persistent storage.

Database rules:
- RLS scopes all learner/session/lesson records to the correct user or approved guest scope;
- service-role writes are server-only;
- claim/evidence/receipt rows are immutable after release; corrections create a new revision;
- source revocation changes canonical rights state and blocks future reads immediately;
- deletion/retention propagates to sidecars and cached audio according to policy;
- do not store raw evidence excerpts unless the rights policy allows it;
- use source hashes and locators to avoid duplicating full documents;
- measure row count, indexes and query cost against Supabase Free database limits.

No new table or migration is created in this batch.

## 10. Failure and release policy

- Missing evidence for a source-derived claim: mark unverified or block; never fabricate a citation.
- Conflicting sources: preserve contradiction links and require review; do not silently choose the model's preferred source.
- Oracle disagreement: verification_state=partial/failed; block verified status.
- Stale/revoked source: deny source-dependent release and invalidate affected caches.
- Rights denied for external model: do not send the source text; use an allowed alternative or explain limitation.
- Rights denied for TTS: do not synthesize that text; board permissions are evaluated separately.
- New unsupported claim in final lesson: regenerate/rewrite or mark unverified; no silent release as fact.
- Provenance map mismatch after edit: invalidate receipt and re-run validation.
- Missing validator/receipt: block high-risk claims; do not default to display allowed.
- Database unavailable: do not claim a saved provenance record; return an explicit ephemeral/unsaved status.
- Guest mode: no user-private persistent provenance; ephemeral receipts still bind content digest and release status.

## 11. Migration stages

1. Add provenance schema to architecture and generate read-only response fixtures.
2. Define claim types and release states; do not change generation yet.
3. Add typed execution/evidence references to engine_context while preserving existing string context.
4. Add server-side claim IDs and final-lesson claim audit in shadow mode.
5. Add provenance sidecar persistence for authenticated sessions.
6. Return additive provenance object to the frontend.
7. Map board steps and citations to claim IDs.
8. Map voice segments/word timestamps to the same lesson revision and claim IDs.
9. Enforce rights/verification gates for high-risk and external operations.
10. Run rollback and deletion/revocation tests before release.

## 12. Final status

**IN_RESEARCH / DRAFT.** Current lesson generation, board rendering, voice synthesis and lesson persistence do not share an immutable claim-level provenance model. The proposed sidecar keeps lesson_content compact and creates a single traceable chain from capability result/source evidence through claim verification to board, voice, save and export.

No code, API response, database table, migration, RLS policy, account, worker, service, merge or deployment changed.

**Next:** Batch 190 — claim extraction and final-lesson validation strategy, including how to detect unsupported claims without treating an LLM extractor as a correctness oracle.

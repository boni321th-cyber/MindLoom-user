# End-to-End Evidence Rights Enforcement Decision-Point Map

**Document ID:** MINDLOOM-ARCH-VERIFY-184  
**Research batch:** 181  
**Status:** IN_RESEARCH / DRAFT — end-to-end policy enforcement map; no enforcement code or legal approval  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 147–152, 166–183  
**Scope:** Map rights/privacy policy decision points and enforcement points from source discovery through parser, RAG, lesson generation, board, voice, export and deletion. Identify current integration gaps and fail-closed behavior.

## 1. Executive decision

Rights must be enforced at the operation boundary, not only when a document is first approved.

A single document approval cannot authorize every downstream operation. The same source may be allowed for internal review, denied for external model prompting, allowed for a short attributed learner quote, and prohibited for TTS/export.

**Architecture pattern:**
- one deterministic Rights Policy Decision Point (PDP) reads canonical RightsRecord/RightsOperations, source version, actor/tenant, operation, vendor, audience and current policy;
- every component has a Policy Enforcement Point (PEP) that blocks the operation unless the PDP returns a valid allow decision;
- a decision is bound to exact source/version/operation/actor/tenant/vendor/policy version and expires;
- rights are rechecked before durable writes and learner release;
- revocation is propagated through the existing ReviewEvent/ProjectionOutbox model.

LLMs, UI flags and provider adapters may propose or request operations; they cannot grant permission.

## 2. Current integration baseline

| Component | Current observed state | Rights enforcement gap |
|---|---|---|
| TrustedSourceRetriever | Wikipedia-only; fixed license string; no source operation matrix | Does not check whether full extract may be stored, prompted, embedded, quoted, spoken or exported |
| ClaimEvidenceAuditor / EvidenceVerifier | URL allowlist, hash, age/lexical overlap diagnostics | No operation-specific rights decision; no API call sites found |
| SourceGroundedSubjectEngine | Stores pending passages; reviewer authorizer defaults to None | Passage metadata lacks full rights operations and source-use scope |
| RAGKnowledgeBase | Byte ingestion to local SQLite; pending-review documents/chunks | No demonstrated rights-operation record, tenant-safe durable source rights or revocation link |
| API lesson route | Executes subject engine and generates lesson; does not pass typed RAG evidence as reference | No policy check for external model prompt, paraphrase, quote or release |
| Lesson persistence | Stores lesson_content only | No source/rights snapshot or downstream dependency record |
| Frontend board | Renders say/draw/sequence | No citation rights/attribution display contract |
| Voice API | Receives narration text and returns audio boundaries | No separate source TTS/vendor processing gate |
| Learner export | No demonstrated source-aware export policy | No export rights enforcement |
| Deletion/revocation | Registry/outbox architecture proposed in docs 147–152 | No end-to-end evidence that source rights revoke all current RAG/lesson/voice caches |

This is a source-level gap map. It does not assert that every future feature is already enabled.

## 3. Policy Decision Point (PDP)

### 3.1 Decision input

Every requested operation must provide:
- source_id and exact immutable source/edition/blob/provider revision;
- locator/evidence item IDs where relevant;
- operation enum;
- authenticated actor/service identity;
- tenant/access scope;
- intended audience (reviewer, learner, public, internal evaluation);
- destination vendor/subprocessor and processing region;
- requested retention duration;
- current rights_record_id/version and privacy policy reference;
- current claim/lesson release context where applicable.

The PDP must reject missing, stale or mismatched identity/version fields.

### 3.2 Decision output

A policy decision includes:
- allow / deny / allow_with_conditions;
- source/version/locator identity;
- operation and audience;
- actor/tenant/vendor;
- conditions (attribution, excerpt limit, retention, region, share-alike, no export, etc.);
- rights-policy version and rights-record version;
- decision reason codes;
- issued_at and expires_at;
- immutable decision/audit event ID.

Do not expose the full rights record or confidential legal advice to the learner.

### 3.3 Policy decision lifecycle

- Unknown, expired, disputed, revoked or missing rights → deny.
- Rights record changed after decision → invalidate decision.
- Source snapshot changed → decision no longer applies to the new snapshot.
- Tenant/audience/vendor/operation changed → new decision required.
- A long-running operation must recheck before committing output or release.
- No stale allow decision may survive a source or rights revocation.

## 4. Policy Enforcement Point map

| Stage | Requested operation | PEP must check | Fail-closed behavior |
|---|---|---|---|
| 1. Discovery | STORE_METADATA / SEARCH | Provider terms, allowed metadata scope, query limits | Do not persist restricted metadata |
| 2. Fetch | ACQUIRE | Provider profile, destination, rights for acquisition, rate/egress budget | Do not fetch if unknown/denied |
| 3. Raw storage | STORE_SOURCE_BYTES / CACHE | Exact source/version retention permission, bucket/tenant scope, expiry | Keep transient only or discard bytes |
| 4. Parser | EXTRACT_TEXT / RENDER_PAGE_IMAGE / OCR | Rights for extraction/render/OCR and approved parser runtime | Do not parse or persist extracted text |
| 5. Source review | INTERNAL_REVIEW | Reviewer identity/role, source confidentiality, review operation | Deny unauthorized reviewer access |
| 6. Evidence spans | STORE_METADATA / STORE_EXCERPT | Short-span/excerpt permission, locator and content hash | Store locator only if allowed; no text excerpt otherwise |
| 7. Chunking/index | CHUNK_AND_INDEX / EMBEDDING / INTERNAL_RETRIEVAL | Index/embedding rights, retention, tenant and deletion semantics | Do not create or serve index |
| 8. Claim annotation | INTERNAL_RETRIEVAL / EXTERNAL_MODEL_PROMPT | Whether source content may be sent to the annotator/model vendor | Use metadata-only or no source context if denied |
| 9. Oracle verification | EVALUATION / EXTERNAL_MODEL_PROMPT | Oracle input data permission, vendor, source version and privacy | Do not submit restricted data |
| 10. Lesson generation | LEARNER_PARAPHRASE / EXTERNAL_MODEL_PROMPT | Adaptation permission and external model processing | Generate only from permitted evidence or mark ungrounded |
| 11. Citation rendering | PUBLIC_DISPLAY / LEARNER_QUOTE / STORE_METADATA | Exact display/quote/attribution permission and excerpt bounds | Hide restricted text; citation only if metadata display allowed |
| 12. Board writing | PUBLIC_DISPLAY / LEARNER_PARAPHRASE | Board text is a derivative representation; check claim/source scope | Remove restricted source-derived text or block release |
| 13. Voice/TTS | AUDIO_TTS / EXTERNAL_MODEL_PROMPT | TTS rights, provider processing, audio retention/export | Do not send restricted text to TTS |
| 14. Lesson save | STORE_METADATA / CACHE / BACKUP_RETENTION | Rights for generated derivative and referenced evidence retention | Save only allowed content and provenance; no silent truncation |
| 15. Assessment/evaluation | EVALUATION | Rights to reuse lesson/source labels and assessment content | Exclude restricted source content |
| 16. Learner export | LEARNER_EXPORT / PUBLIC_DISPLAY | Redistribution, license notice, attribution and derivative obligations | Deny export or export only permitted lesson portion |
| 17. Deletion/revocation | DELETE / REVOKE / BACKUP_RETENTION | Legal retention exceptions and source-specific deletion scope | Block future use immediately; propagate deletion/quarantine |

The PEP is not necessarily a separate microservice. It can be a shared server-side policy module at each operation boundary, provided no caller can bypass it.

## 5. Critical separation: internal retrieval vs external prompt

The most important distinction is:
- INTERNAL_RETRIEVAL means MindLoom searches/reads content within its own authorized environment.
- EXTERNAL_MODEL_PROMPT means source content is transmitted to a model vendor/subprocessor.
- EMBEDDING means content is sent to an embedding provider or transformed into a persistent vector.
- AUDIO_TTS means content is sent to a speech provider or processed by an audio model.

Permission for one does not imply permission for another.

If only internal retrieval is allowed:
- retrieve locally under tenant/source scope;
- pass only independently derived permitted facts/metadata to the generator if legal review allows;
- otherwise generate without source text and mark the lesson as ungrounded;
- never silently send the source excerpt to a vendor because the model API is convenient.

## 6. Board, voice and learner interaction

### 6.1 Board display

- Board text is a learner-facing display/derivative, not a private internal note.
- Each claim span maps to its evidence and allowed display operation.
- Citation UI renders attribution and permitted source locator.
- A source quote must respect excerpt length/format conditions.
- A board formula or paraphrase may be derivative source content; it must not bypass rights checks because it is formatted as teaching notation.

### 6.2 Voice

- Voice text is derived from say/pronounce/explain and may include source-derived paraphrase or quotation.
- TTS vendor receives the exact narration text; evaluate EXTERNAL_MODEL_PROMPT and AUDIO_TTS separately.
- Do not read restricted source passages verbatim.
- If voice provider retention/training terms are unknown, do not send source-derived text.
- Audio files, word boundaries and cached playback assets inherit the applicable retention/export policy.

### 6.3 “I didn't understand this part”

A learner's anchored follow-up may include the current step text and claim ID. It must not automatically include restricted source excerpts or full reviewer notes. The API must resolve the claim's current rights and release status before providing any source context to the model.

## 7. Revocation and long-running operation race

Scenario: source rights are revoked while lesson generation is in progress.

Required behavior:
1. revocation transaction marks the rights record revoked and emits a REVOKE event;
2. new fetch/retrieval/prompt/TTS/export operations are denied immediately;
3. active generation is canceled where possible or marked tainted;
4. before lesson persistence/release, the API rechecks every source/version/operation decision;
5. if a source is no longer permitted, remove its dependent output or regenerate from eligible evidence;
6. do not release the stale lesson with a valid-looking citation;
7. enqueue RAG/cache/audio derivative invalidation;
8. preserve audit evidence without retaining content that must be deleted;
9. verify downstream deletion and close the revocation event.

A source already transmitted to an external provider cannot be recalled by MindLoom alone. Therefore external prompt permission requires vendor retention, training, deletion and processing-region terms to be reviewed before sending.

## 8. Atomicity and consistency

- Rights check and operation record must bind to the same source/version and policy version.
- For DB writes, use transactionally consistent authorization and audit events.
- For long-running network/model operations, issue a short-lived operation decision and recheck before committing the result.
- Store decision IDs with AcquisitionEvent, ExtractionRun, claim_verification_run, lesson revision and audio generation record.
- RAG projection consumer rechecks source rights on read and rejects stale rights versions.
- ProjectionOutbox revocation events must be idempotent and version-ordered.
- A cache hit is still an operation and must recheck current rights.
- Backups and external vendor retention must be included in the deletion/retention model.

## 9. Failure behavior

| Failure | Required behavior |
|---|---|
| PDP unavailable | Deny new content operations; do not default-allow |
| Rights record missing | Deny content use; metadata-only path only if separately permitted |
| Rights decision expired | Re-evaluate before operation |
| Source version changed | Require new source/revision/rights check |
| Tenant mismatch | Deny and audit |
| External model permission denied | Do not send source content; fallback to permitted ungrounded explanation |
| TTS permission denied | No external TTS; no silent fallback to another vendor |
| Attribution unavailable | Block affected display/export until attribution is resolved |
| Source revoked mid-generation | Recheck before save/release; discard or regenerate affected content |
| RAG revocation lag | Block retrieval from stale projection |
| Backup deletion pending | Mark retention state and block new use; follow approved legal retention process |
| User requests export of restricted source | Deny export and explain permitted citation path |

## 10. Required end-to-end acceptance tests

1. A source allowed for internal review but denied for external model prompt is never sent to the lesson model.
2. A source allowed for embedding but denied for learner quote can support internal retrieval without exposing its text.
3. A source allowed for paraphrase but not verbatim quote produces no copied excerpt.
4. A source denied for TTS is not sent to voice provider even if board display is allowed.
5. A source with attribution conditions renders the exact attribution in board and export.
6. A CC BY-SA/ODbL source triggers the approved share-alike workflow before derivative distribution.
7. Unknown or expired rights deny fetch/storage/index/voice/export.
8. Rights change between retrieval and lesson save blocks or regenerates the lesson.
9. Rights revocation during voice generation blocks audio release and invalidates cache.
10. Source revocation removes RAG chunks and blocks stale retrieval before outbox catches up.
11. Private tenant evidence cannot be included in another tenant's model prompt, vector result, voice or export.
12. PDP outage fails closed.
13. External provider terms and deletion controls are recorded before any source-derived text is sent.
14. All source-derived claim IDs in the learner output have a current release receipt.
15. All 25 subjects have at least one policy-path test; high-risk source types have operation-specific negative tests.

## 11. Current gap closure sequence

1. Add canonical rights-operation schema/decision function only after owner/legal review.
2. Add policy checks to acquisition and source storage.
3. Add parser/embedding/RAG enforcement.
4. Add typed evidence manifest and external prompt gate.
5. Add claim release and citation display policy.
6. Add TTS/voice and learner export policy.
7. Add revocation propagation and derivative deletion.
8. Add full multi-tenant and race-condition tests.
9. Run shadow audit on real outputs before learner-facing enablement.

No phase should bypass the preceding phase.

## 12. Final status

**IN_RESEARCH / DRAFT.** Batch 181 maps rights enforcement from acquisition through board, voice, persistence, export and deletion. Current code does not demonstrate this end-to-end path. The critical gate is external model/TTS transmission: internal retrieval permission is not sufficient.

No code, tests, dependencies, policy engine, SQL, database, account, storage, merge or deployment changed.

**Next:** Batch 182 — end-to-end rights and provenance failure-injection test architecture, including source revocation races, external vendor retention, tenant isolation, citation preservation and voice/board cache invalidation.

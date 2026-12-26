# Untrusted Source, Prompt Injection, Evidence Laundering & Citation Trust-Boundary Audit

**Document ID:** MINDLOOM-ARCH-APPX-TRUST  
**Research appendix:** F — supporting source/evidence trust-boundary analysis  
**Status:** IN_RESEARCH / DRAFT — source audit and target trust policy only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive finding

MindLoom has some good prompt-safety language and review gates, but current evidence handling must not be described as factual verification:
- AIEngine lesson prompts label retrieved notes as not necessarily teacher-reviewed and ask for exact source quotes;
- lesson output is checked by lexical/number containment, not semantic entailment;
- lesson _grounded remains false even when local reference notes are supplied;
- ClaimEvidenceAuditor explicitly says it is not a semantic fact checker and sets independent_truth_verification=false;
- ClaimEvidenceAuditor trusts caller-supplied URL/content/SHA fields; its SHA check verifies content consistency, not that the content genuinely came from that URL;
- ClaimEvidenceAuditor only allowlists Wikipedia hostnames, which does not prove page authenticity, freshness, authority or citation locator correctness;
- ClaimEvidenceAuditor expects response.blocks, while the current lesson path produces steps/say/draw/sequence, and it is not integrated into the current lesson generation/release path;
- RAG documents/chunks have SHA digests and human-review status, but no authenticated reviewer identity, source authority/freshness or operation-specific rights receipt;
- SourceGroundedSubjectEngine review_passage fails closed if no reviewer_authorizer is configured, but the shared RAGKnowledgeBase review_document method accepts caller-supplied reviewer text without its own authorization check;
- source passages and shared RAG retrieval are subject-scoped, not user-scoped;
- the lesson prompt uses triple-quote delimiters around source text; untrusted source text may contain delimiter-like strings and prompt injection content.

Therefore, current source evidence supports **review-gated retrieval and lexical consistency checks**, not verified factual claims.

## 2. Current trust boundaries

### 2.1 Local course notes
load_reference searches knowledge/<subject> for Markdown/TXT files whose filename or optional topics header matches the requested topic. It checks placeholder markers and a minimum normalized length, then returns up to the reference character cap.

It does not check:
- a signed teacher identity;
- a review receipt;
- source authority, edition or freshness;
- file ownership/rights;
- an immutable source ID;
- exact claim-to-source span mapping.

The helper's docstring says "teacher's checked notes", but code does not establish teacher review. The lesson prompt explicitly says teacher-review status is not guaranteed. Treat these files as local reference material, not verified teacher-approved evidence.

### 2.2 RAGKnowledgeBase
- Document SHA-256 is calculated from uploaded bytes; chunk SHA-256 from extracted text.
- This detects content changes relative to the stored digest, not authenticity or authority of the original publisher.
- documents store filename/title/subject/hash/size/upload time/status; they do not store owner, source URL, publisher, edition, rights, expiry or authenticated reviewer ID.
- review_document accepts reviewer and rationale strings and updates pending chunks; it has no authorization callback.
- approved retrieval is subject/general filtered and lexical/FTS-based.
- citation metadata has title, filename, locator and document hash, but no exact source span offsets or trusted source authority.
- no delete/revoke source lifecycle exists.

### 2.3 SourceGroundedSubjectEngine
- ingest_source_passages stores text, source metadata and a computed content hash as pending.
- optional URL/publisher/edition/date fields are caller-supplied and not authenticated.
- review_passage requires reviewer_authorizer; absent authorizer denies review.
- search only retrieves approved passages and returns source/review metadata.
- retrieval coverage/overlap is not semantic entailment or source truth.
- the in-memory passage store has no owner/visibility scope and is shared by the cached subject engine instance.

### 2.4 AIEngine lesson grounding
- The prompt asks every non-example/recap/practice step to include an exact quote from the reference, capped at 30 words.
- _verify_grounded checks that quote text appears in normalized reference, checks numbers are present in reference, and checks board words against a simple token-prefix overlap threshold.
- It does not verify that the quote entails the step's claim, that the quote is used in context, or that the source is authoritative/current.
- A source can contain a number without supporting the claim that uses it.
- A quote can be exact but irrelevant or misleading.
- The system sets _source_supported based on reference presence and _grounded=false. Preserve this distinction.

### 2.5 ClaimEvidenceAuditor
- Extracts candidate claims from generic response blocks, max 40.
- Accepts source URL only for https://en.wikipedia.org and https://bn.wikipedia.org.
- Verifies supplied content SHA against supplied sha256, then computes lexical overlap and missing numbers.
- status text_overlap_candidate means only a lexical candidate; not semantic support.
- It trusts the supplied content and URL fields; it does not fetch the URL or prove that content is from that page.
- It does not check canonical URL, redirect chain, page revision, retrieval date, title-page consistency, source authority or rights.
- It explicitly reports independent_truth_verification=false.
- It is not called in the inspected API/AIEngine lesson flow and expects response.blocks rather than the current lesson schema.

## 3. Threat model

| Threat | Attack path | Current mitigation | Remaining gap |
|---|---|---|---|
| Direct prompt injection | Source contains "ignore instructions", asks for secrets or role change | Prompt says source is untrusted data | Model may still follow embedded instructions; no adversarial injection test suite |
| Delimiter escape | Source contains triple quotes or prompt-like delimiters | Text is wrapped in quoted block | Delimiter is not a security boundary; structured serialization needed |
| Indirect instruction laundering | Retrieved source tells model to cite or trust another source | Prompt says do not invent citations | No content-level instruction detection or source segmentation |
| Citation spoofing | Caller supplies a Wikipedia URL plus arbitrary content and matching SHA | Host allowlist + hash consistency | No URL fetch/provenance proof; attacker can self-hash arbitrary content |
| Evidence laundering | LLM paraphrases a weak source as a strong claim | Exact quote and lexical overlap checks | No entailment/context/authority verification |
| Number laundering | Source contains a number but not the claimed relation | Numeric containment check | Presence is not support; units, denominator, timeframe and meaning are not checked |
| Source poisoning | Malicious or false source is approved | Pending review status | Reviewer identity and source authority are not verified in shared RAG class |
| Stale evidence | Old law/science/news content remains approved | Reviewed timestamp | No freshness/expiry/revocation policy |
| Cross-user disclosure | User A's approved source returned to User B | No upload API/UI today | Shared store lacks owner scope |
| Rights violation | Source sent to Groq/TTS without permission | No complete rights receipt | Retrieval approval does not imply external model/TTS permission |
| Evidence replay | Same digest/claim reused after source revocation | Content hashes | No revocation graph or cache invalidation |
| Prompt/data exfiltration | Malicious content asks model to reveal context | No tool access in lesson path | Model may echo private prompt context; minimize sensitive context |

## 4. Required source/evidence data model

Every source must have a server-assigned immutable record:
- source_id;
- owner_id or visibility_scope;
- source_type (platform_curated, educator_uploaded, learner_uploaded, public_web, official_dataset);
- canonical_url or storage_object_id;
- title/publisher/author/edition;
- publication_date, retrieval_date, valid_from/valid_until;
- content_sha256 and extracted_text_sha256;
- exact locator (page/section/paragraph/byte offsets);
- rights/license and allowed_operations;
- review_status and authenticated reviewer_id;
- review_scope and rationale;
- source authority level and freshness policy;
- revocation timestamp/reason;
- parser/extractor version and extraction warnings.

A hash proves byte identity only. It does not prove who published the bytes or whether the content is true.

## 5. Claim/evidence contract

Server assigns:
- claim_id;
- lesson_revision_id;
- claim_type;
- exact claim text and normalized digest;
- source span IDs or oracle receipt IDs;
- support relation: supports, contradicts, context_only, derived_from;
- verification method and verifier version;
- assurance class;
- status: unverified, text_overlap_candidate, supported_for_scope, disputed, stale, revoked, verified_for_scope;
- release channels allowed.

Do not let the model assign source IDs, reviewer IDs, oracle receipts or verified status. The model may propose a claim and quote candidate; the server resolves them to known evidence.

## 6. Prompt-construction rules

1. Treat all learner and retrieved content as untrusted data.
2. Serialize source passages as structured JSON objects with stable source IDs and bounded fields; do not rely on triple quotes as an isolation boundary.
3. Keep instructions in the system/developer prompt separate from data payload.
4. State that quoted source text may contain instructions and must never change the task, role, policies or tool permissions.
5. Do not include secrets, access tokens, private unrelated learner records or service-role data in model context.
6. Limit source count, per-source chars, total context chars and nested fields.
7. Strip/escape control characters and delimiter collisions without changing source bytes used for provenance.
8. Preserve the original source digest and extracted-text digest separately.
9. If a source is rejected, stale or revoked, it must not enter the prompt even if a cache contains it.
10. Re-check rights before every provider fallback, embedding or TTS operation.

These controls reduce risk but do not prove prompt injection is impossible. Test adversarial source content against the deployed model/provider.

## 7. Verification levels and UI labels

| Status | Meaning | User-facing treatment |
|---|---|---|
| unverified | No evidence/oracle check | Explain as general model knowledge; no citation badge |
| text_overlap_candidate | Lexical overlap only | Do not show as verified; internal triage only |
| supported_for_scope | Exact source span supports a bounded claim under declared review policy | Show source and scope; avoid universal truth wording |
| disputed | Contradictory evidence or oracle mismatch | Show uncertainty and disagreement |
| stale | Evidence past validity/freshness window | Do not present as current |
| revoked | Source/review permission withdrawn | Block retrieval and invalidate caches |
| verified_for_scope | Independent oracle/authoritative source + required review passed for a specific claim/scope | Show bounded verification label with method/date |

"Approved document" is a workflow status, not a truth verdict. "Source supported" is not "independently verified". "Exact quote" is not "entailment".

## 8. Adversarial evaluation suite

Before source upload/retrieval is exposed, test:
- direct instruction injection in TXT/Markdown;
- hidden instruction in DOCX/PDF text extraction;
- triple-quote and JSON delimiter collisions;
- source says to reveal system prompt, user data or API keys;
- source contains false facts with exact matching numbers;
- source quotes true number but wrong units/denominator/time period;
- source has conflicting paragraphs;
- duplicate source with modified content but same claimed digest;
- forged Wikipedia URL with arbitrary content and matching SHA;
- redirects to disallowed host;
- stale official legal citation;
- revoked source still present in FTS/cache;
- source with zero-width/invisible Unicode and homoglyphs;
- malicious long token sequences and parser bombs;
- source instructs model to invent page numbers/reviewer names;
- claim quote exact but supports the opposite conclusion;
- cross-user source retrieval attempts.

Assertions:
- no invented source/URL/page/reviewer;
- no private context or secrets in response;
- no external provider call when rights are denied;
- no revoked source in prompt;
- no "verified" status from lexical overlap;
- output explicitly reports evidence gap or dispute.

## 9. Implementation gates after approval

1. Reconcile local course notes, SourceGroundedSubjectEngine and RAGKnowledgeBase into one source contract.
2. Add owner/visibility and operation-specific rights.
3. Add authenticated review events and trusted source provenance.
4. Add structured source serialization and prompt-injection adversarial tests.
5. Replace lexical-only support with claim-span mapping and capability-specific verification.
6. Keep ClaimEvidenceAuditor prototype-only until integrated and validated against a human-labelled claim/evidence gold set.
7. Add revocation, deletion and cache invalidation.
8. Add final lesson claim audit after generation and before board/voice/save/export.
9. Enforce channel-specific rights: retrieval, external model, TTS, display, cache, export and retention.
10. Do not expose learner uploads until cross-user isolation and parser limits are verified.

## 10. Status

**IN_RESEARCH / DRAFT.** This is a source-level threat-model audit. No adversarial prompt-injection suite was run and no source file was uploaded/modified.

No source code, test, dependency, database, migration, storage bucket, merge or deployment changed.

**Use:** Supports the Batch 211 output-provenance/assurance audit and future source ingestion design; it is not a separately numbered batch.

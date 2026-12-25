# 162 — Curriculum Evidence, Source Rights & Learner-Release Integration Gap (Batch 159)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 159 — curriculum evidence and claim-release source-to-runtime audit  
**Document ID:** MINDLOOM-CURRICULUM-EVIDENCE-RELEASE-GAP-162  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — read-only code/migration/doc audit  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Architecture sources:** documents 140–153 and 159–161  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No ingestion, source acquisition, rights review, SQL, RLS, Storage, API, test, merge or deployment changed.

---

## 0. Executive decision

MindLoom has useful components for document extraction, local knowledge ingestion, SQLite-backed retrieval and lexical evidence checks. It does **not** yet have a complete curriculum evidence registry or a learner-facing factual-claim release gate.

The current pieces are separate:
- PDFKnowledgeIngestion extracts page-addressable text and can accept an optional OCR callback.
- UniversalKnowledgeIngestion indexes local Markdown/UTF-8 files and records metadata from front matter.
- RAGKnowledgeBase stores uploaded chunks in SQLite and keeps them pending until a reviewer action.
- ClaimEvidenceAuditor and EvidenceVerifier perform source-integrity and lexical-overlap checks.
- SourceGroundedSubjectEngine calls RAGKnowledgeBase retrieval for its shared subject query path.

Critical gaps:
1. No curriculum evidence registry migrations exist in the current Supabase migration directory.
2. No curriculum registry or claim-evidence API route exists in api/index.py.
3. ClaimEvidenceAuditor and EvidenceVerifier are not called by the lesson API path.
4. The evidence utilities allow only Wikipedia hosts, so official NCTB sources are not accepted by their current host policy.
5. Lexical overlap is not factual verification; the auditor explicitly refuses to label claims true.
6. RAG review accepts reviewer as a caller-supplied string; it does not derive a trusted reviewer identity from authentication.
7. UniversalKnowledgeIngestion reads teacher_verified/reviewed_by/reviewed_on from source front matter; metadata presence is not proof of a trusted teacher review.
8. RAG SQLite persistence is not durable on the repository's current Render Free blueprint without a durable path.
9. NCTB rights/licensing status remains unresolved in the architecture research; official publication/source status does not automatically grant AI ingestion, redistribution or training rights.

**Decision:** do not treat extracted text, OCR, source URL, SHA-256, lexical overlap or front-matter review fields as approved curriculum evidence. The registry must bind source rights, edition, page provenance, reviewer identity, claim support and learner release as separate states.

---

## 1. Current code inventory

### 1.1 PDFKnowledgeIngestion

Source: src/engines/pdf_knowledge_ingestion.py

Current behavior:
- accepts PDF only;
- maximum file size 25 MiB;
- maximum 500 pages;
- page-by-page extraction with one-based page references;
- encrypted, malformed, unsupported and dependency-missing states are explicit;
- scanned pages are marked OCR-required unless an OCR callback is supplied;
- OCR exceptions are isolated per page;
- output is labelled ingested_not_verified.

The implementation does not include an OCR provider, OCR language pack, textbook-edition verification, curriculum mapping, source rights approval or reviewer identity. The callback is a seam, not an integrated OCR service.

### 1.2 UniversalKnowledgeIngestion

Source: src/engines/universal_knowledge_ingestion.py

Current behavior:
- indexes local .md and .txt files only;
- maximum file size 2 MB;
- chunks text with deterministic overlap;
- extracts simple front matter;
- computes source SHA-256;
- returns provenance metadata including title/publisher/edition/source URL/page fields;
- labels output ingested_not_verified;
- local lexical search returns candidate chunks.

Its _review_state() returns teacher_reviewed_metadata_present when front matter contains teacher_verified=true plus reviewer/date fields. These are user-editable source metadata, not an authenticated reviewer identity. The status name is appropriately cautious; it must not be promoted to an approved registry state.

This module is separate from RAGKnowledgeBase. The two indexes are not automatically synchronized.

### 1.3 RAGKnowledgeBase

Source: src/engines/rag_knowledge_base.py

Current behavior:
- SQLite database at MINDLOOM_RAG_DB or default data/knowledge/mindloom_rag.sqlite3;
- FTS5 if available, lexical fallback otherwise;
- document and chunk records retain source metadata and SHA-256;
- ingested chunks begin pending_review;
- retrieval returns approved chunks only;
- review_document(document_id, approved, reviewer, rationale) requires non-empty reviewer and rationale;
- review state is stored in SQLite.

Important boundary:
- reviewer is a plain string argument supplied to the method;
- the method itself does not authenticate the reviewer or check an authorization role;
- no API route currently exposes review_document;
- if later exposed, the reviewer must come from a verified auth principal and role/policy, never a request-body string.

### 1.4 ClaimEvidenceAuditor

Source: src/engines/claim_evidence_auditor.py

The module's docstring explicitly says it never labels a natural-language claim true. It:
- extracts sentence-sized candidate claims from lesson blocks;
- checks source host, content and SHA-256;
- computes lexical term overlap;
- detects numeric values missing from the retrieved source text;
- returns supported/unsupported-by-retrieved-text style states.

Current hard-coded allowed hosts are en.wikipedia.org and bn.wikipedia.org. Official NCTB hosts are not accepted by this utility.

A lexical match does not establish:
- that the source is authoritative for the curriculum;
- that the edition is correct;
- that the claim is semantically entailed;
- that units/formula assumptions are correct;
- that a cited source has redistribution/AI processing rights;
- that the claim is safe to release.

### 1.5 EvidenceVerifier

Source: src/engines/evidence_verifier.py

It checks:
- HTTPS and an allowed host;
- content SHA-256;
- a caller-provided age_days value;
- lexical overlap between supplied claims and source content.

It explicitly warns that lexical overlap and source integrity do not establish factual truth. It also uses the Wikipedia-only host allowlist. A supplied age_days value is not independently verified publication metadata.

### 1.6 API integration

Current api/index.py contains no references to:
- ClaimEvidenceAuditor;
- EvidenceVerifier;
- PDFKnowledgeIngestion;
- UniversalKnowledgeIngestion;
- RAGKnowledgeBase;
- review_document;
- /api/knowledge;
- /api/curriculum.

The subject engine can call shared RAG retrieval through SourceGroundedSubjectEngine, but the lesson API does not run the claim auditor/evidence verifier as a mandatory release gate.

### 1.7 Supabase migrations

The current main migration directory contains ten application migrations covering RLS hardening, session/lesson/assessment tables, rate limits and voice jobs. No curriculum evidence registry tables, source rights tables, claim-evidence tables, reviewer-event tables, registry transition functions or registry-specific pgTAP suites are present.

The architecture documents 147–153 are therefore design/research work, not proof of a live schema.

---

## 2. Curriculum source rights and provenance

Documents 140–146 researched NCTB source acquisition, statutory rights, source tier, OCR/page provenance and Bangla Physics terminology.

Important architecture conclusion:
- an official public source is not automatically licensed for unrestricted AI ingestion, transformation, redistribution, embedding or model training;
- statutory educational-use exceptions and platform-specific AI/data-processing permission are different questions;
- source URL and page metadata do not resolve copyright ownership or edition status;
- a textbook's existence on an official website does not prove the platform may store and redistribute the full text;
- rights state must be attached to each source/edition/asset, not inferred from the publisher domain.

The current evidence in the inspected architecture documents does not establish a blanket NCTB AI-processing licence. Therefore NCTB content must remain rights_unresolved until a source-specific permission/rights decision is recorded. This is an engineering gate, not legal advice.

Required source rights fields:
- source owner/publisher;
- canonical source URL;
- source/edition identifier;
- publication date/version;
- acquisition date and method;
- content hash;
- copyright/rights statement URL and captured evidence;
- permitted actions: metadata_only, quote, extract, store, embed, transform, redistribute, train;
- jurisdiction and expiry/withdrawal;
- rights reviewer identity and rationale;
- decision status and evidence reference.

A source may be usable for metadata or limited quotation while full-text storage, embeddings or redistribution remain prohibited. The action-level permission must be explicit.

---

## 3. Required evidence state machine

Do not use one boolean verified field. Use independent dimensions.

### 3.1 Source lifecycle

- discovered
- metadata_captured
- rights_unresolved
- rights_review_pending
- rights_approved_limited
- rights_approved_full
- rights_rejected
- acquired
- hash_verified
- extraction_pending
- extracted
- ocr_required
- ocr_completed
- edition_unverified
- curriculum_mapping_pending
- curriculum_mapped
- reviewer_pending
- reviewer_approved
- reviewer_rejected
- withdrawn
- expired

Not every source follows every state. Transitions must be explicit and append-only.

### 3.2 Claim lifecycle

- generated_candidate
- source_candidates_found
- source_integrity_checked
- lexical_overlap_checked
- semantic_support_pending
- independent_oracle_pending
- reviewer_pending
- supported_for_limited_release
- unsupported
- contradicted
- stale
- withdrawn

A lexical overlap state must never jump directly to supported_for_limited_release.

### 3.3 Learner release

The final lesson release envelope should carry:
- release_state;
- source evidence references;
- source edition/page anchors;
- rights eligibility;
- claim audit state;
- oracle/reference state where applicable;
- human review state where required;
- safe warning/fallback text.

The UI should distinguish:
- verified calculation;
- source-supported explanation;
- partially supported explanation;
- unverified general explanation;
- unavailable evidence.

Do not expose private source content or reviewer identity in the learner response.

---

## 4. Threat model

### T1 — Reviewer identity spoofing

A client or untrusted caller supplies reviewer="teacher" to review_document(). The SQLite method accepts a string and stores it. If this method becomes an API route without an auth boundary, an attacker can self-approve source material.

Mitigation:
- derive reviewer subject from verified Supabase JWT;
- check a reviewer role/permission in server-side policy;
- require rationale and evidence;
- append immutable review events;
- do not accept reviewer ID in request body.

### T2 — Front-matter self-approval

A file contains:
teacher_verified: true
reviewed_by: "NCTB teacher"
reviewed_on: "2026-12-25"

UniversalKnowledgeIngestion may label this teacher_reviewed_metadata_present. This is metadata, not proof.

Mitigation:
- preserve status as metadata_present only;
- never translate front matter into approved state;
- only registry transition function can record trusted reviewer approval.

### T3 — Source host spoofing and redirect

A URL on an allowed host redirects to an untrusted host, or source metadata claims an official NCTB URL while content is fetched from another location.

Mitigation:
- validate every redirect target;
- bind final URL, source ID, acquisition timestamp and content digest;
- use a source-tier allowlist with explicit acquisition method;
- avoid arbitrary server-side URL fetches without SSRF protections.

### T4 — Rights laundering

An official source URL is treated as permission to ingest, embed and redistribute full content.

Mitigation:
- action-specific rights states;
- rights evidence artifact and reviewer decision;
- default deny for full-text storage/embedding/redistribution when unresolved.

### T5 — OCR corruption

OCR can alter Bangla numerals, symbols, superscripts, minus signs, units and equations. SHA-256 proves the captured OCR text did not change after hashing; it does not prove OCR fidelity.

Mitigation:
- retain original page image/PDF hash;
- store OCR engine/model/version and language settings;
- retain bounding boxes/page coordinates;
- use confidence and human review for formula/number claims;
- preserve raw OCR and normalized text separately;
- compare high-risk numeric/formula claims to page image.

### T6 — Stale edition or syllabus mismatch

A textbook is authoritative but from an old edition or curriculum.

Mitigation:
- edition-specific records;
- syllabus version mapping;
- effective date and supersession chain;
- explicit current/archived state.

### T7 — Lexical support mistaken for truth

A source shares words/numbers with a claim but does not entail it.

Mitigation:
- retain lexical status as retrieval evidence only;
- use domain-specific oracle and semantic entailment review;
- require human review for high-stakes/ambiguous curriculum claims.

### T8 — Cross-tenant source leakage

A shared SQLite store can return another user's uploaded content if tenant boundaries are not represented.

Mitigation:
- decide explicitly whether content is public-curriculum shared or private-user uploaded;
- separate namespaces and ACLs;
- tenant-scoped retrieval;
- test cross-user and cross-class isolation.

### T9 — Registry transition tampering

A user with table write access changes rights or review status directly.

Mitigation:
- revoke direct table writes;
- expose narrow transition functions;
- security-definer functions use fixed search_path and least privilege;
- append-only transition/event table;
- immutable reviewer identity from JWT/session;
- test default privileges and function EXECUTE ACL.

### T10 — Retrieval/release mismatch

A lesson uses a source that was later withdrawn or rights-revoked.

Mitigation:
- release-time check against current source/rights state;
- source withdrawal propagation;
- short-lived evidence references;
- re-evaluation policy for persisted lessons.

---

## 5. Architecture implications

### 5.1 Do not merge the two ingestion systems by accident

UniversalKnowledgeIngestion is a local Markdown/text indexer. RAGKnowledgeBase is a SQLite-backed review-gated store. PDFKnowledgeIngestion is a page-aware extractor. They have different file types, persistence, review and provenance models.

The canonical curriculum registry should orchestrate these adapters without treating their local storage formats as the registry itself.

### 5.2 Do not use claim auditor as the registry

ClaimEvidenceAuditor is a lexical support diagnostic with Wikipedia-only host policy. It can remain a candidate audit tool, but it is not a source registry, rights engine, semantic verifier or release gate.

### 5.3 Do not use RAG approval as curriculum approval

RAGKnowledgeBase.review_document() currently records a local reviewer string and rationale. A future curriculum registry requires authenticated reviewer identity, role, scope, rights decision and immutable transition events.

### 5.4 Keep knowledge upload optional

A learner should still be able to request a general explanation without uploading a textbook. Source upload is optional; source-based claims must be transparent when no approved source is available.

---

## 6. Required implementation gates

Before any registry migration:
1. inspect live Supabase project identity, Postgres version and current schema read-only;
2. inspect grants, RLS, default privileges, function ACLs and Storage policies;
3. approve source-tier and rights-action taxonomy;
4. approve reviewer roles and identity binding;
5. define append-only transition event schema;
6. define idempotent acquisition and OCR artifact model;
7. define tenant boundary for public curriculum vs private user documents;
8. define claim-level evidence and lesson release envelope;
9. add pgTAP tests against a disposable database;
10. run adversarial cross-user, reviewer-spoof, rights-revocation and OCR-corruption tests;
11. verify rollback and backup/restore;
12. only then propose a migration PR.

No live Supabase connection was available in this research. Do not infer the live database matches migrations.

---

## 7. Acceptance criteria

- source and edition identity are stable and content-hash-bound;
- rights are action-specific and default-deny when unresolved;
- OCR extraction is never labelled verified by default;
- reviewer identity is server-derived and role-checked;
- front-matter review metadata cannot approve a source;
- claim lexical overlap never equals factual verification;
- registry transitions are append-only and permissioned;
- source withdrawal affects future lesson release;
- private user uploads cannot leak across tenants;
- every released claim has an explicit evidence state;
- no knowledge upload is required for general learning;
- full-text redistribution/AI processing occurs only when permitted by recorded rights evidence.

---

## 8. Current evidence status

| Area | Status |
|---|---|
| PDF page extraction | IMPLEMENTED, ingested_not_verified |
| OCR provider | NOT IMPLEMENTED; callback seam only |
| Local Markdown/text ingestion | IMPLEMENTED, ingested_not_verified |
| Shared SQLite RAG retrieval | IMPLEMENTED; approved chunks only |
| Durable RAG deployment storage | NOT VERIFIED |
| Reviewer identity in RAG method | Caller-supplied string; not trusted authentication |
| Front-matter teacher review | Metadata presence only |
| ClaimEvidenceAuditor | IMPLEMENTED lexical/source-integrity diagnostic; not truth verifier |
| EvidenceVerifier | IMPLEMENTED lexical/source-integrity diagnostic; not truth verifier |
| NCTB source host support in evidence utilities | NOT ALLOWED by current Wikipedia-only allowlist |
| Lesson API claim-audit integration | NOT FOUND |
| Curriculum evidence registry migrations | NONE FOUND in current main migration directory |
| Registry API endpoints | NONE FOUND |
| Live Supabase RLS/grants/ACL | UNKNOWN |
| NCTB AI processing/redistribution rights | UNRESOLVED in reviewed architecture evidence |
| Learner release gate | NOT IMPLEMENTED as mandatory source/rights claim gate |

**Final status: IN_RESEARCH / DRAFT.** Current ingestion and retrieval components are useful primitives, but the curriculum evidence registry, rights boundary, trusted review identity and learner-facing claim-release contract remain unimplemented.

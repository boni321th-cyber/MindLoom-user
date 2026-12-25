# 147 — Curriculum Source Evidence Registry Schema & Non-Promotable Claim-State Machine (Batch 144)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 144 — canonical evidence registry and status-transition contract  
**Document ID:** MINDLOOM-CURRICULUM-EVIDENCE-REGISTRY-147  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — schema/state-machine design only  
**Parents:** 40, 59, 82, 83, 91–100, 138–146  
**Scope:** define one canonical evidence registry for source files, editions, pages, terms, units, rights and human reviews; define orthogonal verification dimensions and guarded transitions so OCR, LLM and third-party data cannot be promoted to official NCTB evidence.  
**Change type:** Documentation only. No source code, JSON Schema, database migration, tests, dependencies, merge or deployment changed.

---

## 0. Executive decision

MindLoom must not use a single `verified: bool` for source, page, transcription, semantics and rights. These are different facts and require different evidence and reviewers.

The proposed registry uses:
- immutable source identity and file hash;
- separate edition/publication identity;
- page locator tied to the exact file hash;
- claim/term records with source class and provenance;
- unit/alias records with exact rational factors and collision state;
- rights records with operation-specific permissions;
- append-only human review events;
- a guarded state machine with no OCR/LLM promotion path.

A term can be semantically correct but not NCTB-verified. A source can be official but not rights-cleared for AI ingestion. A unit factor can be standard-verified without being an NCTB textbook term. These statuses must remain separate.

---

## 1. Canonical registry entities

### 1.1 Entity graph

```text
SourceAsset
  └─ EditionRecord
      ├─ PageLocator
      │   └─ EvidenceSpan
      │       └─ ClaimEvidence
      │           └─ TermEntry / CurriculumClaim
      └─ RightsRecord

UnitDefinition
  └─ UnitAlias
      └─ ClaimEvidence (standards/textbook/locale source)

Every status change
  └─ ReviewEvent (append-only)
```

### 1.2 SourceAsset — immutable source identity

Required fields:

| Field | Type/meaning |
|---|---|
| `source_id` | stable opaque ID |
| `source_class` | `PRIMARY_NCTB`, `OFFICIAL_NON_NCTB`, `STANDARD`, `THIRD_PARTY_COPY`, `THIRD_PARTY_METADATA`, `OCR_DERIVED`, `MODEL_GENERATED` |
| `canonical_url` | authoritative URL if known |
| `discovery_url` | URL that led to the source |
| `final_url` | final URL after redirects |
| `host_domain` | verified host |
| `retrieved_at_utc` | retrieval time |
| `acquisition_method` | direct official download, portal, API, third-party copy, etc. |
| `content_type` | observed MIME type |
| `file_size_bytes` | exact size |
| `sha256` | hash of acquired bytes |
| `hash_verified_by` | source custodian |
| `page_count` | if PDF |
| `text_layer_present` | true/false/unknown |
| `parser_version` | parser used to inspect PDF |
| `source_status` | independent source acquisition state |
| `supersedes_source_id` | prior source version, if any |

Rules:
- SourceAsset records are immutable after creation.
- If the bytes change, create a new source_id/revision and new SHA-256.
- Never replace a PDF under the same source_id.
- A URL is not an identity; exact bytes and hash are.
- Third-party file hash assertions remain `UNVERIFIED_ASSERTION` until MindLoom acquires the bytes and recomputes the hash.

### 1.3 EditionRecord — exact publication status

Required fields:
- `edition_id`;
- `source_id`;
- `publisher_as_printed`;
- `publisher_entity_id`;
- `edition_year`;
- `academic_year`;
- `class_level`;
- `subject`;
- `language`;
- `ISBN` (optional);
- `title_page_locator`;
- `imprint_page_locator`;
- `rights_notice_locator`;
- `publication_status`;
- `official_listing_record_id`;
- `board_approval_record_id`;
- `edition_status`.

Publication status is an enum, not a boolean:

- `BOARD_PUBLISHED`;
- `BOARD_APPROVED_THIRD_PARTY_PUBLISHED`;
- `THIRD_PARTY_PUBLISHED`;
- `UNKNOWN`.

NCTB Act 2018 section 16(2) applies directly to books published by the Board; approval-only status must not be promoted to Board-published status.

### 1.4 PageLocator — exact page reference

Required fields:
- `page_locator_id`;
- `source_id` and SHA-256;
- `edition_id`;
- `printed_page_label`;
- `pdf_page_index` (zero-based);
- `pdf_page_number` (one-based, derived);
- `page_image_sha256` if lawfully generated/stored;
- `render_tool_version`;
- `page_review_status`;
- `review_event_ids[]`.

Canonical offsets in extracted text:
- codepoint start/end, end-exclusive;
- UTF-8/UTF-16 offsets derived at presentation boundaries;
- offsets are always tied to the exact unnormalized source string and source hash.

Never use a printed page number without source_id and edition_id.

### 1.5 EvidenceSpan — minimum source locator

Fields:
- `span_id`;
- `page_locator_id`;
- `start_codepoint`;
- `end_codepoint`;
- `raw_short_span` (minimal text only, rights-reviewed);
- `transcription_hash`;
- `human_verified_transcription`;
- `span_type` (heading, term, symbol, formula, caption);
- `review_state`.

Do not store full textbook pages or long definitions in the public registry.

### 1.6 ClaimEvidence — provenance of a factual claim

Fields:
- `claim_id`;
- `claim_type` (terminology, definition, curriculum_requirement, unit_symbol, conversion_factor, pedagogy);
- `claim_text` (MindLoom-authored paraphrase);
- `source_id`;
- `page_locator_id`;
- `evidence_span_id`;
- `source_class`;
- `claim_state`;
- `review_event_ids[]`;
- `rights_record_id`;
- `known_limitations[]).

The paraphrase must be authored by MindLoom; it must not be copied from a textbook definition.

### 1.7 TermEntry — bilingual semantic record

Fields:
- `term_id`;
- `language` and `script`;
- `term_raw`;
- `term_normalized`;
- `english_gloss_candidate`;
- `semantic_concept_id`;
- `quantity_kind` (scalar, vector, tensor, dimensionless, non-physical);
- `dimension_vector` (if physical);
- `sign_direction_policy`;
- `source_claim_ids[]`;
- `alias_class`;
- `term_state`;
- `review_event_ids[]`.

A term may have multiple source records:
- BOU corroboration;
- Teachers Portal corroboration;
- NCTB page verification;
- standard definition.

Do not merge these into a single source field.

### 1.8 UnitDefinition and UnitAlias

UnitDefinition:
- `unit_id`;
- `canonical_symbol`;
- `dimension_vector`;
- `quantity_kind_constraints[]`;
- `exact_factor_numerator`;
- `exact_factor_denominator`;
- `canonical_si_unit_id`;
- `unit_standard_claim_ids[]`;
- `registry_version`.

UnitAlias:
- `alias_id`;
- `unit_id`;
- `alias_text`;
- `alias_class` (SI_SYMBOL, ACCEPTED_NON_SI_SYMBOL, ENGLISH_NAME, BANGLA_NAME, LOCALIZED_ABBREVIATION, COLLOQUIAL, DISPLAY_ONLY);
- `locale`;
- `script`;
- `case_sensitive`;
- `normalization_profile`;
- `dimension`;
- `source_claim_ids[]`;
- `collision_set_id`;
- `alias_state`.

No float conversion factor is stored. All exact factors use rational numerator/denominator.

### 1.9 RightsRecord — separate rights and permission state

Fields:
- `rights_record_id`;
- `source_id` and `edition_id`;
- `publisher_status`;
- `rightsholder_entity_id`;
- `legal_basis_ids[]`;
- `section16_2_applicability`;
- `third_party_component_status`;
- `license_id`;
- `license_document_sha256`;
- `authorised_signatory`;
- `territory`;
- `term_start`, `term_end`;
- `commercial_use_allowed`;
- `operations_allowed[]`;
- `vendor_processing_allowed[]`;
- `model_training_allowed`;
- `embedding_allowed`;
- `public_display_allowed`;
- `translation_allowed`;
- `audio_allowed`;
- `retention_policy`;
- `revocation_state`;
- `legal_review_event_id`.

A general “educational use” string is not sufficient. Every operation must be explicit.

### 1.10 ReviewEvent — append-only human decision

Fields:
- `review_event_id`;
- `entity_type`;
- `entity_id`;
- `prior_state`;
- `new_state`;
- `reviewer_id`;
- `reviewer_role`;
- `reviewed_source_sha256`;
- `reviewed_page_image_sha256`;
- `reviewed_at_utc`;
- `decision`;
- `reason`;
- `evidence_refs[]`;
- `second_reviewer_event_id`;
- `supersedes_event_id`.

Review events are append-only. Corrections add a new event; they do not rewrite history.

---

## 2. Orthogonal status dimensions

Never collapse these into one `verified` field.

| Dimension | Example states | What it answers |
|---|---|---|
| Source acquisition | POINTER_ONLY, ACQUIRED, HASH_VERIFIED, OFFICIAL_SOURCE_VERIFIED | Did MindLoom acquire the exact bytes from an authoritative source? |
| Edition identity | UNKNOWN, IMPRINT_VERIFIED, BOARD_PUBLISHED, BOARD_APPROVED_ONLY | What exact publication is this? |
| Page verification | OCR_POINTER_ONLY, PAGE_IMAGE_ACQUIRED, HUMAN_REVIEWED | Was the actual page image inspected? |
| Transcription | OCR_DRAFT, AGENT_CHECKED, HUMAN_TRANSCRIBED, TRANSCRIPTION_VERIFIED | Is the exact short term correctly transcribed? |
| Semantic review | UNREVIEWED, SME_REVIEWED, BILINGUAL_ADJUDICATED | Is the meaning correct in context? |
| Standard verification | CANDIDATE, STANDARD_VERIFIED, SUPERSEDED | Is a unit/locale fact supported by a normative standard? |
| Rights | UNKNOWN, OWNER_CONDITIONAL, RIGHTS_REVIEWED, LICENSED, EXPIRED, REVOKED | May MindLoom perform the specified operations? |
| Claim state | HYPOTHESIS, CORROBORATED_NON_NCTB, NCTB_PAGE_REVIEWED, NCTB_VERIFIED | What exactly may the product claim? |

Example: a BOU term can be `SEMANTIC_REVIEWED` and `CORROBORATED_NON_NCTB`, but its `NCTB_PAGE_VERIFICATION` remains NOT_APPLICABLE/NOT_VERIFIED.

---

## 3. Guarded state-transition rules

### 3.1 Source acquisition state machine

```text
DISCOVERY_POINTER
  → OFFICIAL_URL_CONFIRMED
  → SOURCE_BYTES_ACQUIRED
  → HASH_RECOMPUTED
  → OFFICIAL_SOURCE_VERIFIED
  → EDITION_IMPRINT_VERIFIED
```

Allowed transition conditions:
- OFFICIAL_URL_CONFIRMED requires a link from the official publisher/authority domain.
- SOURCE_BYTES_ACQUIRED requires exact bytes and retrieval record.
- HASH_RECOMPUTED requires local SHA-256 over acquired bytes.
- OFFICIAL_SOURCE_VERIFIED requires URL/redirect chain and official listing relationship.
- EDITION_IMPRINT_VERIFIED requires title/imprint/rights page human review.

OCR or third-party metadata cannot set any of these states.

### 3.2 Page/transcription state machine

```text
OCR_POINTER_ONLY
  → OFFICIAL_PAGE_IMAGE_ACQUIRED
  → PAGE_IMAGE_HUMAN_REVIEWED
  → TRANSCRIPTION_VERIFIED
  → SEMANTIC_ADJUDICATED
```

- OCR may create `OCR_POINTER_ONLY`.
- An agent may set `AGENT_CHECKED` as a separate annotation, but cannot promote to human-reviewed.
- Human transcription requires a reviewer identity and exact source hash.
- Semantic adjudication requires Physics SME and Bangla reviewer agreement.
- Disputed terms require a second adjudicator.
- Page changes or source hash changes invalidate dependent page reviews.

### 3.3 NCTB claim state machine

```text
HYPOTHESIS
  ├─ third-party source → THIRD_PARTY_TRANSCRIPTION
  ├─ official non-NCTB source → CORROBORATED_NON_NCTB
  └─ official NCTB source → NCTB_SOURCE_ACQUIRED
        → NCTB_PAGE_REVIEWED
        → NCTB_TRANSCRIPTION_VERIFIED
        → NCTB_SEMANTIC_ADJUDICATED
        → NCTB_RIGHTS_BASIS_VERIFIED
        → NCTB_VERIFIED
```

No transition path exists from:
- OCR_POINTER_ONLY directly to NCTB_VERIFIED;
- AGENT_CHECKED directly to human review;
- CORROBORATED_NON_NCTB to NCTB_VERIFIED;
- THIRD_PARTY_TRANSCRIPTION to NCTB_VERIFIED;
- MODEL_GENERATED to any verified state.

### 3.4 Rights state machine

```text
UNKNOWN
  → PUBLICATION_STATUS_VERIFIED
  → STATUTORY_OWNER_CONDITIONALLY_ESTABLISHED
  → THIRD_PARTY_COMPONENTS_REVIEWED
  → LICENSE_REQUESTED
  → LICENSE_EXECUTED
  → LICENSE_VALIDATED
  → ACTIVE
  → EXPIRED / REVOKED
```

For NCTB Act 2018 section 16(2):
- `STATUTORY_OWNER_CONDITIONALLY_ESTABLISHED` is allowed only if `publication_status=BOARD_PUBLISHED`.
- `BOARD_APPROVED_THIRD_PARTY_PUBLISHED` cannot take this transition without separate legal evidence.
- License validation checks signatory authority, exact edition, territory, term, operations, commercial scope, vendors and third-party components.
- License expiry/revocation invalidates all downstream permission flags.

### 3.5 Unit alias state machine

```text
CANDIDATE_ALIAS
  → SOURCE_CLASSIFIED
  → COLLISION_TESTED
  → DIMENSION_VERIFIED
  → EXACT_FACTOR_VERIFIED
  → REVIEWED
  → APPROVED_ALIAS
```

- CLDR display-only aliases cannot transition directly to APPROVED_ALIAS.
- Colloquial aliases require explicit D04 approval.
- Any collision with another unit ID in the same parser profile leaves the alias DISABLED.
- Canonical symbols are case-sensitive.
- Registry changes create a new digest and invalidate stale evidence receipts.

---

## 4. Promotion guards and invariants

1. **No OCR promotion:** `agent_checked=true` never means human verified.
2. **No LLM promotion:** model confidence, self-citation or repeated model output cannot set verified.
3. **No source-tier laundering:** BOU/Teachers Portal corroboration never becomes NCTB evidence.
4. **No hash laundering:** a third-party asserted SHA-256 is not a MindLoom-recomputed hash.
5. **No page-number-only claim:** every page pointer binds source_id, edition_id, printed page and PDF page.
6. **No stale-edition carryover:** a 2018/2025 page review cannot verify a 2026 edition.
7. **No rights inheritance by URL:** public download does not imply reuse permission.
8. **No permission from ownership alone:** statutory owner identity is separate from MindLoom's licence.
9. **No component-rights assumption:** book-level ownership does not clear third-party embedded content automatically.
10. **No single Boolean:** source, page, text, semantics, standard and rights states remain independent.
11. **No raw full text by default:** store short terms, locators and original paraphrases only.
12. **No arbitrary alias:** a user-provided alias cannot mutate the registry.
13. **No float factor:** exact unit conversions use rational numerator/denominator.
14. **No hidden state rewrite:** every state change creates an append-only ReviewEvent.
15. **No silent fallback:** if evidence is missing, status remains UNKNOWN/PENDING and learner output must be qualified.

---

## 5. Machine-readable examples

### 5.1 Example term claim (illustrative only)

```json
{
  "term_id": "TERM-SPEED-BN-CANDIDATE",
  "term_raw": "দ্রুতি",
  "language": "bn",
  "english_gloss_candidate": "speed",
  "semantic_concept_id": "PHYSICS.SPEED",
  "source_evidence": [
    {
      "source_class": "THIRD_PARTY_METADATA",
      "source_id": "NCTB-2026-METADATA-BN",
      "claim_state": "OCR_POINTER_ONLY",
      "verified": false
    },
    {
      "source_class": "OFFICIAL_NON_NCTB",
      "source_id": "BOU-HSC-PHYSICS-UNIT-2",
      "claim_state": "CORROBORATED_NON_NCTB"
    }
  ],
  "nctb_verified": false,
  "rights_state": "UNKNOWN"
}
```

### 5.2 Example unit alias (illustrative only)

```json
{
  "alias_id": "ALIAS-KPH-CLDR",
  "alias_text": "kph",
  "alias_class": "DISPLAY_ONLY",
  "unit_id": "VELOCITY_KILOMETRE_PER_HOUR",
  "source_id": "CLDR-49-BN",
  "alias_state": "DISABLED",
  "case_sensitive": true,
  "requires_owner_decision": "D04"
}
```

### 5.3 Example NCTB rights state (illustrative only)

```json
{
  "edition_id": "NCTB-PHYSICS-9-10-BN-2026",
  "publication_status": "UNKNOWN",
  "section16_2_applicability": "CONDITIONAL",
  "rightsholder": "NCTB",
  "third_party_component_status": "UNKNOWN",
  "mindloom_license_state": "NOT_OBTAINED",
  "operations_allowed": []
}
```

These are schema examples, not actual verified source records.

---

## 6. Data privacy and copyright constraints

- Do not persist full learner questions in the curriculum evidence registry.
- Synthetic acceptance fixtures may include raw numeric questions, with a corpus hash and no real learner identity.
- Do not store the full NCTB PDF or page images in the public repository.
- Store page images only if a lawful internal review basis/licence permits it.
- Store minimal short-term spans, page locators and reviewer-authored paraphrases.
- Do not use NCTB source text for external model prompts, embeddings or training without explicit rights.
- Rights records are access-controlled and must not expose private contract terms publicly.
- A license revocation event invalidates dependent retrieval/embedding assets and triggers deletion/takedown workflow.

---

## 7. Canonical ownership and component boundaries

Avoid duplicate registries:
- SourceAsset owns source identity/hash.
- EditionRecord owns publisher/edition identity.
- PageLocator owns page offsets.
- ClaimEvidence owns factual claim provenance.
- TermEntry owns bilingual semantic mapping.
- UnitDefinition owns canonical unit/dimension/factor.
- UnitAlias owns locale and parser/display alias.
- RightsRecord owns legal permission.
- ReviewEvent owns human state transitions.
- CapabilityCatalog stores only references/digests to these records, not copied source data.
- QuantityEvidence references source mention/claim IDs; it does not duplicate the full source registry.

---

## 8. Acceptance criteria before implementation

1. All entity schemas have stable IDs and explicit version numbers.
2. No field named simply `verified` represents multiple independent dimensions.
3. State-transition guards are encoded in one authoritative service.
4. Review roles are explicit and cannot be self-assigned by the model.
5. Source hash change invalidates page/transcription/claim evidence.
6. Board-published vs Board-approved distinction is enforced.
7. Third-party/OCR/LLM states cannot reach NCTB_VERIFIED.
8. Rights license must list each permitted operation.
9. Unit aliases are collision-tested and exact factors are rational.
10. Bangla/English page pointers are separate edition-bound records.
11. Every state transition has an append-only event.
12. Existing 91–146 docs map to this schema without duplicate fields.
13. Independent reviewers approve the schema and status semantics.
14. A migration/rollback plan exists before any production registry is written.

No database or runtime schema should be implemented until these acceptance criteria are approved.

---

## 9. Exit state

| Area | Status |
|---|---|
| Canonical source/evidence entities | SPECIFIED |
| Orthogonal status dimensions | SPECIFIED |
| NCTB no-promotion state machine | SPECIFIED |
| Rights state machine | SPECIFIED |
| Unit alias state machine | SPECIFIED |
| Review roles/events | SPECIFIED |
| Data minimization and copyright guards | SPECIFIED |
| JSON examples | ILLUSTRATIVE ONLY |
| Machine schema implementation | NOT DONE |
| Database migration | NOT DONE |
| Tests | NOT RUN |
| Owner approval | NONE |
| Implementation approval | NOT GRANTED |
| Production admission | NONE |

**Final status:** IN_RESEARCH / DRAFT. This document defines the canonical evidence-registry and claim-state design. It prevents unverified OCR, LLM or third-party metadata from being promoted to official NCTB evidence by construction, but no implementation or approval has occurred.

---

## 10. References

- [40 — Canonical QuantityEvidence contract](40-linear-kinematics-canonical-contract-baseline.md)
- [97 — Corrected NCTB copyright chain-of-title audit](97-nctb-textbook-copyright-chain-of-title-1983-2018-2023-audit.md)
- [143 — NCTB page verification and rights gate](143-nctb-official-page-verification-statutory-rights-correction-and-ai-licence-gate-batch140.md)
- [145 — NCTB metadata provenance audit](145-nctb-2026-metadata-provenance-ocr-and-bilingual-page-pointer-audit-batch142.md)
- [146 — NCTB source-tier and claim-state audit](146-nctb-source-tier-rights-state-and-bangla-physics-lexicon-claim-audit-batch143.md)
- NCTB Act 2018: https://bdlaws.minlaw.gov.bd/act-print-1275.html
- Copyright Act 2023: https://bdlaws.minlaw.gov.bd/act-1452/act-chapter-print-2424.html

# Typed SourceLocator/Evidence Model & PageLocator Migration Compatibility Proof

**Document ID:** MINDLOOM-ARCH-VERIFY-182  
**Research batch:** 179  
**Status:** IN_RESEARCH / DRAFT — relational contract and migration proof plan; no SQL or migration implemented  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 147–152, 177–181  
**Scope:** Define the typed SourceLocator supertype, PageLocator subtype, structured evidence values, extraction compatibility, legacy backfill and migration gates for the canonical evidence registry.

## 1. Executive decision

A generic source locator is required, but a free-form locator string or untyped target_type/target_id pair is not acceptable.

**Recommended model:**
- SourceLocator is a common parent identity for a location inside one immutable SourceAsset snapshot.
- Existing PageLocator becomes a typed child of SourceLocator; all existing page semantics remain intact.
- APIRecordLocator, DatasetObservationLocator, DatasetCellLocator, WebSectionLocator, LegalProvisionLocator, AstronomyQueryLocator, CodeReferenceLocator, MediaTimeLocator, ScoreMeasureLocator and ArchiveItemLocator are separate typed children.
- EvidenceSpan remains for exact text spans with code-point offsets and text hashes.
- Structured API/dataset values use EvidenceValue rather than pretending every numeric value is a sentence span.
- Claim-evidence links point to a typed EvidenceItem parent or use an exactly-one typed FK constraint. Do not use an unvalidated polymorphic string ID.
- ExtractionRun is generalized to a source locator and explicit extraction/normalization kind; it remains an immutable run record.

This is a proposed extension of documents 147–152, not deployable SQL.

## 2. Canonical relational shape

Logical model:

ProviderProfile
  └─ ProviderResource (stable logical provider identity)
       └─ AcquisitionEvent (every fetch attempt)
       └─ SourceAsset (immutable acquired payload snapshot)
            ├─ BlobObject (optional, only when storage is permitted)
            ├─ EditionRecord (optional, for genuine publication editions)
            └─ SourceLocator (one or more exact typed locations)
                 ├─ PageLocator
                 ├─ WebSectionLocator
                 ├─ APIRecordLocator
                 ├─ DatasetObservationLocator
                 ├─ DatasetCellLocator
                 ├─ LegalProvisionLocator
                 ├─ AstronomyQueryLocator
                 ├─ CodeReferenceLocator
                 ├─ MediaTimeLocator
                 ├─ ScoreMeasureLocator
                 └─ ArchiveItemLocator

SourceLocator
  └─ EvidenceItem
       ├─ EvidenceSpan (text)
       └─ EvidenceValue (structured value)

EvidenceItem
  └─ ClaimEvidenceLink (supports / contradicts / qualifies / defines / contextualizes)

Existing RightsRecord / RightsOperations, ReviewEvent and ProjectionOutbox remain the canonical governance path.

## 3. SourceLocator supertype

### 3.1 Proposed fields

- source_locator_id UUID primary key;
- source_id FK to immutable SourceAsset;
- provider_resource_id nullable FK for provider-native resources;
- locator_type constrained enum;
- locator_key stable within the exact source snapshot;
- locator_digest for canonical locator metadata;
- locator_content_sha256 when a content fragment is available;
- locale/script/jurisdiction/time context where relevant;
- rights_record_id or operation-specific rights decision reference;
- created_at, version and immutable state/event reference.

Constraints:
- each locator belongs to exactly one immutable SourceAsset snapshot;
- locator_type determines exactly one typed subtype row;
- no subtype row exists without a parent SourceLocator;
- a locator key is unique only within the correct source/version/locator type scope;
- locator edits create a new locator version or source snapshot; never silently retarget existing evidence;
- source identity and locator identity are not derived from user text or LLM output.

### 3.2 Typed child tables

| Child | Required fields | Validation |
|---|---|---|
| PageLocator | PDF page index, one-based page number, printed label, page image hash, render version | page index ≥ 0; one-based number = index + 1; exact source/edition FK |
| WebSectionLocator | canonical URL, page revision, fragment/heading ID, section text hash | immutable page revision; fragment resolved against stored revision |
| APIRecordLocator | provider resource ID, native record ID, record version, field path, response snapshot ID | native ID and schema version required |
| DatasetObservationLocator | dataset/source vintage, entity/geography key, series/indicator code, period, unit, observation key | period, unit and source vintage cannot be omitted when material |
| DatasetCellLocator | dataset/table ID, release, row key, column key, cell value digest, unit | row/column keys and value hash required |
| LegalProvisionLocator | jurisdiction, act/regulation/case ID, section/subsection/paragraph, effective date, amendment/version | jurisdiction and effective status required |
| AstronomyQueryLocator | target/object ID, ephemeris version, observer/center, epoch, time scale, frame, quantities, query digest | all material Horizons query parameters preserved |
| CodeReferenceLocator | repository ID, commit SHA, path, line/symbol range, blob digest | commit SHA and file blob hash required; branch alone invalid |
| MediaTimeLocator | media asset/version, start/end time, transcript segment hash | start < end; exact media revision |
| ScoreMeasureLocator | composition/score ID, edition, movement, measure/bar, staff/voice | composition and score edition identity required |
| ArchiveItemLocator | archive/institution ID, collection, call number, item/folio/page, edition | archive provenance and exact catalog identity |

No generic locator_json field may be the only authoritative location. Optional provider-specific metadata may be retained as bounded JSONB alongside typed fields, with a versioned schema and no authority over the typed identity.

## 4. EvidenceItem, EvidenceSpan and EvidenceValue

### 4.1 EvidenceItem parent

A claim can be supported by text, a structured observation, a standard clause or a formal artifact. Introduce an EvidenceItem identity that represents a typed, immutable piece of evidence and links to exactly one SourceLocator.

Possible child types:
- EvidenceSpan: exact text fragment;
- EvidenceValue: structured value/measurement;
- EvidenceFormula: typed formula/proof artifact if required by Mathematics/Physics;
- EvidenceArtifact: signed proof/test result or formal artifact, if later approved.

The parent/child design must preserve real FKs. If the project chooses not to add an EvidenceItem parent, use separate link tables such as ClaimEvidenceSpanLinks and ClaimEvidenceValueLinks with exact typed FKs and a shared policy view. Do not use target_type + target_id without referential integrity.

### 4.2 EvidenceSpan

Preserve existing semantics:
- span_id / evidence_item_id;
- source_locator_id FK;
- extraction_run_id FK;
- start_codepoint and end_codepoint, end-exclusive;
- exact extracted-text SHA-256;
- optional rights-permitted short text;
- span_type and transcription state;
- annotation/review version.

Rules:
- offsets refer to exact unnormalized extracted text;
- code-point offsets are canonical;
- UTF-8 byte and UTF-16 code-unit offsets are derived at API/UI boundaries;
- extraction model/version changes create a new ExtractionRun and new span version;
- no span can silently move to another SourceAsset or locator.

### 4.3 EvidenceValue

For API/dataset values:
- evidence_value_id / evidence_item_id;
- source_locator_id;
- extraction/normalization run ID;
- typed value (numeric, text, boolean, date, category or structured value);
- unit and quantity kind;
- period/observation time;
- schema/field path;
- exact value digest and raw response digest;
- missing/suppressed/estimated/footnoted status;
- precision/uncertainty and methodology references.

Do not cast all values to float. Preserve exact decimal/rational representations where applicable, null/missing semantics, units, footnotes and data-vintage metadata.

## 5. ExtractionRun generalization

Current registry design ties ExtractionRun to a page locator and parser/OCR metadata. A provider-compatible run must identify its exact input locator and processing kind.

Proposed additions:
- source_locator_id;
- extraction_kind: pdf_text, OCR, HTML_normalization, API_response_normalization, dataset_parse, transcript, structured_record_map;
- input_snapshot_sha256 and output_digest;
- parser/normalizer name, version, worker image digest and configuration digest;
- input/output schema versions;
- language/script and normalization profile;
- resource measurements and bounded failure code.

Page-based ExtractionRun remains a valid subtype/path. API normalization must not pretend to be OCR. A provider response schema validation failure is not an extraction success.

## 6. Rights and metadata-only sources

Not every provider permits full content storage. The model must support three distinct cases:

1. **Stored payload permitted:** SourceAsset + BlobObject + typed SourceLocator + EvidenceItem.
2. **Transient processing permitted, retention prohibited:** AcquisitionEvent and permitted metadata/digest are recorded; content is processed transiently only within the rights scope; no durable raw BlobObject or text excerpt is retained.
3. **Only metadata/link permitted:** ProviderResource and minimal permitted metadata are stored; no EvidenceSpan/EvidenceValue is created unless the terms allow that evidence use.

A content digest does not reproduce the content. If retention is prohibited, a later reviewer may need to refetch under the current provider terms. The system must mark the limitation and not pretend it has a permanent snapshot.

## 7. PageLocator backfill and compatibility plan

No existing page row may be dropped or rewritten in place.

### M0 — Baseline inventory
- export table counts, FK graph, nullability, indexes, RLS, grants, views, RPCs and dependent application code;
- capture current SourceAsset/PageLocator/EvidenceSpan/ExtractionRun IDs and hashes;
- record live schema and migration head.

### M1 — Add parent tables
- create ProviderResource and SourceLocator;
- do not change current PageLocator/EvidenceSpan reads;
- establish subtype constraints and RLS/grants.

### M2 — PageLocator backfill
- create exactly one SourceLocator parent for every existing PageLocator;
- preserve page_locator_id and every page index/label/image hash/review event;
- map source_id/edition_id and page content hash without normalization;
- verify parent count equals legacy page count;
- ensure no orphan child or missing parent.

### M3 — Dual-read compatibility
- add source_locator_id to PageLocator and EvidenceSpan;
- backfill EvidenceSpan.source_locator_id from page_locator_id;
- preserve the legacy page_locator_id API field during the compatibility window;
- compare both references for every read and fail if they disagree.

### M4 — New typed locators
- add APIRecordLocator, DatasetObservationLocator, DatasetCellLocator and remaining subtype tables;
- validate exact provider resource/version and rights references;
- do not add provider adapters until tests pass.

### M5 — EvidenceItem extension
- introduce EvidenceItem or typed link-table approach;
- keep all current EvidenceSpan links resolvable;
- add EvidenceValue only for structured data with complete units/period/schema context.

### M6 — ExtractionRun extension
- add source_locator_id and extraction_kind;
- retain existing page locator compatibility;
- new structured normalizers record input/output digests and versioned schemas.

### M7 — Consumer migration
- API, claim evidence links, lesson provenance and RAG projection use source_locator_id/EvidenceItem;
- legacy page_locator_id remains readable until all consumers are proven migrated;
- projection_outbox carries aggregate version and source snapshot digest.

### M8 — Legacy deprecation
- only after zero legacy-only reads and successful backfill verification may the old page_locator_id reference be deprecated;
- never delete audit or source history;
- rollback restores legacy readers without deleting new parent rows.

## 8. Data integrity and migration proof tests

### 8.1 Backfill invariants
- count(PageLocator) = count(backfilled SourceLocator rows with locator_type=page);
- every PageLocator has exactly one parent;
- every EvidenceSpan has one exact SourceLocator and matching legacy PageLocator during dual-read;
- all source_id/edition_id/page index/page label/image hash values match;
- all code-point offsets resolve to the exact original text hash;
- no duplicate locator key within a source/version/type scope.

### 8.2 Typed locator tests
- PubChem CID + property field resolves to exact record/field;
- NCBI accession/version resolves to exact database record;
- World Bank country + indicator + period + unit + vintage resolves to one observation;
- JPL query identity includes target, center, epoch, time scale, frame and quantities;
- legal provision includes jurisdiction/effective date/amendment;
- code reference includes commit SHA and blob digest;
- media time range resolves within exact media revision;
- score measure resolves within exact composition/score edition.

### 8.3 Security/rights tests
- locator cannot expose a source whose operation rights are denied/expired/revoked;
- metadata-only sources cannot produce persistent EvidenceSpan or EvidenceValue;
- cross-tenant private source locators are not visible;
- RLS and grants apply to parent and every subtype table;
- service_role cannot bypass rights/claim-release policy;
- revocation invalidates every dependent EvidenceItem and projection.

### 8.4 Concurrency and rollback
- two simultaneous locator revisions cannot claim the same aggregate version;
- outbox duplicate/out-of-order delivery cannot restore an old locator;
- migration failure leaves old PageLocator/EvidenceSpan reads intact;
- backfill can be rerun idempotently using deterministic migration keys;
- rollback never deletes the new parent or immutable audit records.

## 9. Schema decision and unresolved points

| Decision | Current recommendation | Status |
|---|---|---|
| ProviderResource | Add stable logical provider identity; SourceAsset remains immutable payload | PROPOSED |
| SourceAsset | Preserve current byte/hash identity and supersession semantics | KEEP |
| EditionRecord | Keep publication/book edition semantics; no API overloading | KEEP |
| SourceLocator | Add typed supertype; PageLocator becomes subtype | PROPOSED |
| EvidenceItem | Prefer typed parent for text and structured evidence; alternative is separate typed link tables | OPEN |
| EvidenceValue | Add for structured API/dataset values; no float-only storage | PROPOSED |
| ExtractionRun | Generalize to SourceLocator + extraction_kind | PROPOSED |
| Metadata-only evidence | Store only permitted metadata; no durable content span if retention prohibited | REQUIRED POLICY |
| Legacy migration | Dual-read, exact backfill, staged consumer migration | REQUIRED |

## 10. Final status

**IN_RESEARCH / DRAFT.** Batch 179 defines the typed locator/evidence model and a staged compatibility path for existing PageLocator/EvidenceSpan data. It preserves SourceAsset's immutable byte identity, avoids overloading EditionRecord and separates text spans from structured API values.

No code, SQL, migration, tests, dependencies, provider adapters, database, account, storage, policy, merge or deployment changed.

**Next:** Batch 180 — source locator rights and evidence-item release policy matrix, including when text, structured values, figures, audio, code and dataset cells may be retained, cited, embedded, spoken or exported.

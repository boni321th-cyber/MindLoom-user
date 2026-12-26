# Source-Version Schema Collision Audit & 25-Subject Provider Locator Compatibility Matrix

**Document ID:** MINDLOOM-ARCH-VERIFY-181  
**Research batch:** 178  
**Status:** IN_RESEARCH / DRAFT — schema collision audit and locator design; no migration or provider adapter implemented  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 147–152, 177–180  
**Scope:** Resolve the mismatch between the existing immutable SourceAsset / book EditionRecord / PDF PageLocator model and multi-provider APIs, datasets, legal records and scientific references. Map locator needs across all 25 subjects.

## 1. Executive correction and decision

A precise schema reading of documents 147 and 150 reveals a correction needed to Batch 177:

- **SourceAsset is already an immutable acquired-source identity**, tied to exact bytes, SHA-256, acquisition metadata and a supersession relation. If bytes change, create a new source_id/revision. It is not merely a logical provider resource.
- **EditionRecord is currently publication/book-oriented**, with publisher-as-printed, edition year, academic year, class/subject/language, ISBN, title/imprint/rights locators and board publication/approval status.
- **PageLocator is PDF/page-oriented**, and EvidenceSpan currently references page_locator_id with code-point offsets into exact extracted text.
- **AcquisitionEvent** records each attempt, including requested/final URL, redirect hops, response status/MIME, bytes, digest, worker version, timestamps and rejection code.
- **RightsRecord / RightsOperations** already target exact source/edition/blob revisions and enumerate operations.

Do not redefine SourceAsset as a mutable logical provider resource or force API records into book editions and PDF page fields.

**Recommended additive model:**
1. Add a stable logical **ProviderResource** identity for provider-native resource/dataset/record identity.
2. Keep **SourceAsset** as an immutable captured payload/snapshot; link it to ProviderResource where applicable. Each new payload/revision creates a new SourceAsset and SHA-256.
3. Keep **EditionRecord** for real publication editions; use it only when the provider exposes a genuine publication/standard edition.
4. Introduce a typed **SourceLocator** supertype for exact evidence locations. Existing PageLocator becomes one subtype; API record, dataset row/cell, HTML section, legal provision, score measure, timestamp and domain-specific locators become other typed subtypes.
5. Repoint/generalize ExtractionRun and EvidenceSpan to the typed SourceLocator while preserving current PageLocator fields and migration compatibility.
6. Reuse AcquisitionEvent, RightsRecord, RightsOperations, ReviewEvent and ProjectionOutbox. No parallel registry or second event system.

This is the smallest conceptual extension that preserves current source integrity and makes API/dataset evidence referentially valid. Exact physical table names and migration shape remain open until live schema review.

## 2. Existing schema collision analysis

| Existing registry entity | Current semantics from docs 147–152 | Collision with provider sources | Decision |
|---|---|---|---|
| SourceAsset | Immutable acquired bytes, hash, canonical/discovery/final URL, source class/status, supersedes prior source | Does not represent stable logical API resource independently of each response snapshot | Keep immutable; add ProviderResource FK |
| EditionRecord | Book/publication imprint and Board status | Dataset/API version is not a school-book edition; Board status fields do not fit | Keep publication-specific; do not overload |
| PageLocator | PDF page index/number/printed label and page image hash | API record, table row, HTML section or time range is not a page | Add SourceLocator supertype and typed subtypes |
| ExtractionRun | Parser/OCR execution for page input and exact output text hash | API normalization/structured response may have no PDF page | Generalize target to SourceLocator; distinguish parser vs provider normalization |
| EvidenceSpan | Text span tied to extraction run and page locator, code-point offsets | Structured records may be fields/cells, not prose spans | Keep text spans for text; add typed structured evidence locations |
| AcquisitionEvent | One network/file acquisition attempt | Needs stable ProviderResource reference and native revision metadata | Reuse and extend |
| RightsRecord / RightsOperations | Rights tied to exact source/edition/blob and operation | Provider API terms may apply to endpoint/dataset/record and each operation | Reuse; add provider profile/terms reference |
| ReviewEvent | Append-only review for exact entity/revision/evidence snapshot | Needs source-locator and provider-resource review targets | Extend typed target only after FK design |
| ProjectionOutbox | Transactional evidence projection/revocation | No schema collision | Reuse |

### 2.1 Why SourceAsset cannot be the logical provider resource

If a World Bank indicator or PubChem record changes, the provider resource identity remains the same while the acquired payload and source version may change. The existing SourceAsset rule requires a new source_id when bytes change. A stable ProviderResource therefore needs its own ID; SourceAsset remains the immutable payload snapshot.

If two providers return identical bytes, they may share a BlobObject when rights allow, but they must keep separate ProviderResource/SourceAsset provenance, authority and rights records.

### 2.2 Why EditionRecord cannot be a generic API version table

The existing EditionRecord contains fields for publication status, board approval and educational edition identity. Treating a live API response or dataset vintage as a Board-style edition would create false semantics and unsafe status transitions. API versions and data vintages belong on ProviderResource/source snapshot metadata or a separately approved generic version record.

## 3. Proposed ProviderResource and SourceAsset relation

### 3.1 ProviderResource — logical external identity

Proposed fields:
- provider_resource_id (server-generated UUID);
- provider_profile_id and immutable profile version;
- provider_native_resource_id (for example, CID, accession, indicator code, RFC number or object ID);
- resource_kind (dataset, record, document, standard, web_page, archive_item, object, series);
- canonical provider URI;
- publisher/organization identity;
- subject/capability applicability;
- provider schema/API version;
- language/locale and jurisdiction where relevant;
- identity-resolution method and timestamp;
- resource status and supersession/replacement relation.

ProviderResource is a logical identity, not a content digest and not proof of authority.

### 3.2 SourceAsset — immutable acquired payload

Preserve the existing document 147/150 fields and add only reviewed optional references:
- provider_resource_id;
- provider_revision_id / dataset_vintage / record_version;
- request-parameter digest when response depends on query parameters;
- provider response schema digest;
- content-storage permission reference;
- source snapshot kind (raw file, API response, permitted excerpt, metadata-only).

Rules:
- every stored payload has its own immutable source_id and SHA-256;
- changed bytes create a new SourceAsset and supersedes relation;
- no rights to retain bytes means no raw BlobObject; retain only metadata explicitly permitted by provider terms;
- do not treat an ETag, URL or title as source identity;
- same bytes from different providers do not collapse source provenance.

### 3.3 EditionRecord relationship

EditionRecord remains optional and publication-specific:
- a book/standard/document with a real edition gets an EditionRecord;
- an API dataset vintage may be stored as provider revision metadata on SourceAsset unless it is formally published as a distinct edition;
- legal consolidation/version and standard revision need explicit effective dates and publication authority, not book-only fields;
- no Board publication status is assigned to an API record.

## 4. Typed SourceLocator model

### 4.1 Supertype

Proposed SourceLocator:
- source_locator_id UUID;
- source_id (exact immutable SourceAsset);
- provider_resource_id where applicable;
- locator_type enum;
- canonical_locator_key;
- locator_content_hash or exact referenced field digest;
- locale/units/jurisdiction/time context where relevant;
- locator_version and creation event;
- rights decision for the locator/content.

Typed subtypes must have real foreign keys to SourceLocator. Avoid a generic target_type + target_id pair with no database referential integrity.

### 4.2 Required typed locator families

| Locator subtype | Exact identity |
|---|---|
| PageLocator | source/edition, PDF page index, printed page label, page image hash |
| WebSectionLocator | canonical URL, immutable page revision, heading/fragment, section text hash |
| APIRecordLocator | provider native record ID, record version, response snapshot, field path |
| DatasetObservationLocator | dataset release/vintage, geography/entity, series/indicator, period, unit, observation key |
| DatasetCellLocator | table/dataset ID, release, row key, column key, cell value digest and units |
| StandardClauseLocator | standards body, standard number/version, clause/subclause, effective date |
| LegalProvisionLocator | jurisdiction, statute/regulation/case ID, section/paragraph, amendment/effective date |
| ArchiveItemLocator | archive/institution, collection, call number, item/folio/page, edition |
| ScoreMeasureLocator | composition/score edition, movement, measure/bar, staff/voice |
| MediaTimeLocator | media asset/revision, timestamp/time range, transcript/segment hash |
| AstronomyQueryLocator | target/object ID, ephemeris version, observer/center, epoch/time scale, frame, quantities and query digest |
| CodeReferenceLocator | repository, commit SHA, file path, line/symbol range and blob digest |
| InstrumentResultLocator | instrument/protocol version, item/scale, population, result/table and calibration context |

The subtype is selected by source type and claim type. A claim can link to multiple locator types.

### 4.3 ExtractionRun and EvidenceSpan compatibility

- ExtractionRun must reference a SourceLocator or its exact input snapshot, not assume every source is a PDF page.
- Distinguish extraction kinds: PDF text extraction, OCR, HTML normalization, API response normalization, dataset parsing, transcription and structured record mapping.
- Preserve input digest, output digest, parser/normalizer build, configuration, language/script and resource measurements.
- EvidenceSpan remains an exact text span with code-point offsets, end-exclusive, tied to immutable text hash.
- Structured numeric/API evidence may require a typed EvidenceValue/EvidenceCell record instead of fabricating a sentence span.
- Existing PageLocator rows migrate as SourceLocator subtype rows with their page-specific fields unchanged.

## 5. Representative real provider identity patterns

### 5.1 PubChem / Chemistry

PubChem PUG REST requests identify a domain and namespace/resource identifier, then an operation and output format. Examples include compound CID, substance SID and assay AID. A provider adapter must preserve:
- CID/SID/AID or other native identifier;
- compound/substance/assay domain;
- property/record operation;
- response format/schema;
- returned record version/revision metadata where available;
- exact property field and record locator.

Official docs: [PubChem PUG REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest), [Programmatic Access](https://pubchem.ncbi.nlm.nih.gov/docs/programmatic-access). PUG REST is intended for specific record/data queries; full records and complex outputs have different response and time behavior. PUG View documents a 5 requests/second usage limit for its shared service pool; do not assume every PubChem endpoint has the same quota.

### 5.2 NCBI / Biology and Health

NCBI E-utilities access Entrez databases including PubMed, PMC, Gene, Nuccore and Protein. A locator must preserve:
- database name;
- UID/accession and accession version where present;
- record type;
- query/history ID only as transient query state, not permanent source identity;
- field/sequence/annotation locator;
- database release or record update timestamp.

Official docs: [NCBI APIs](https://ncbi.nlm.nih.gov/home/develop/api/), [NCBI data policies](https://www.ncbi.nlm.nih.gov/home/about/policies/). Rights and third-party content must still be checked separately.

### 5.3 World Bank / Economics, Statistics and Geography

Indicators API identity requires more than a URL:
- API version;
- source/database ID;
- country/region code;
- indicator/series code;
- date/period and frequency;
- unit, footnote and metadata;
- page/per_page or result cursor;
- dataset source vintage/update metadata.

Official docs: [Indicators API v2](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392), [Basic Call Structures](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581), [Metadata API](https://datahelpdesk.worldbank.org/knowledgebase/articles/1886695-metadata-api-queries). A series observation without period, country, unit and source metadata is not a reproducible evidence locator.

### 5.4 NASA/JPL Horizons / Astronomy and Physics

Horizons output depends on target COMMAND, ephemeris type, center/observer, start/stop time, step size, reference plane, coordinate type and requested quantities. Store the complete normalized query digest and all material parameters as the locator. A URL without the query parameters is insufficient.

Official docs: [Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html), [Horizons System Manual](https://ssd.jpl.nasa.gov/horizons/manual.html).

### 5.5 RFC/W3C / ICT and Computer Science

- RFC locator: RFC number, publication/status, section/subsection, errata and superseding RFC relationship.
- W3C locator: specification shortname, dated or versioned publication URL, fragment/section ID, status (Recommendation/Working Draft/etc.), publication date and superseding version.
- Code locator: repository commit SHA, file path and line/symbol range; branch names alone are mutable.

## 6. 25-subject provider locator compatibility matrix

| # | Subject | Primary locator identity | Required version/context |
|---:|---|---|---|
| 1 | Mathematics | theorem/proof ID, paper DOI/section, formula/equation number | edition, proof artifact commit, assumptions and notation |
| 2 | Physics | experiment/run ID, dataset record, table/figure or constant entry | units, uncertainty, instrument, frame, conditions and constants release |
| 3 | Chemistry | PubChem CID/SID/AID, NIST record, spectrum ID, IUPAC clause | compound identity, stereochemistry, conditions, database revision |
| 4 | Biology | NCBI accession/version, Gene ID, Taxonomy ID, UniProt accession | organism/strain, genome build, database release, sample/population |
| 5 | Statistics | dataset release, series/variable ID, method section, table/cell | estimator, sampling frame, period, units, software/method version |
| 6 | Geography & Environment | feature/layer ID, geometry ID, observation station, dataset row | CRS/datum, spatial resolution, vintage, region and measurement period |
| 7 | History | archive collection/call number, document/item/folio/page | archive, date, edition, translation, provenance and authenticity state |
| 8 | Economics | country/region + indicator/series + period + source ID | API version, unit, price basis, seasonal adjustment, vintage |
| 9 | ICT | RFC number/section, W3C spec/version/fragment, vendor document section | standard status, version, errata and advisory date |
| 10 | English | dictionary headword/sense/IPA, corpus concordance/document ID | dictionary edition, dialect/register, corpus release and license |
| 11 | Bangla | lexicon headword/sense, NCTB book/page, corpus sentence ID | language/script profile, edition, spelling convention, Unicode form |
| 12 | Astronomy | object ID + Horizons query locator | ephemeris, epoch, time scale, observer, coordinate frame and quantities |
| 13 | Electronics | component part number/datasheet revision/table/figure, standard clause | operating conditions, package/revision, voltage/current/temp units |
| 14 | Music | composition/score edition, measure/bar, staff/voice, recording time | composer/arrangement/recording rights, tuning and performance context |
| 15 | Computer Science | language spec/version/section, RFC, repository commit/file/line | compiler/runtime/platform, commit SHA, test-vector version |
| 16 | Business Management | filing accession, annual-report page/section, metric/period | company/entity, fiscal year, audited vs management estimate, currency |
| 17 | Accounting & Finance | standard paragraph/version, filing accession, statement row | jurisdiction, effective date, reporting period, restatement status |
| 18 | Psychology | study DOI, instrument version/item, norms table, sample ID | population, language norms, validation version, consent/access status |
| 19 | Sociology & Anthropology | survey ID/wave/variable, codebook page, consented fieldnote ID | sample design, geography, date, positionality and privacy limits |
| 20 | Political Science | election result table/precinct, gazette/record ID, treaty article | election/jurisdiction/date, official revision, result vs interpretation |
| 21 | Philosophy & Ethics | primary text edition/book/chapter/section, translation ID | author/work, translation, critical edition and interpretive attribution |
| 22 | Law | jurisdiction + act/case/regulation ID + section/paragraph | effective date, amendment/repeal, court status and consolidation version |
| 23 | Engineering | standard clause/version, datasheet revision, drawing/test-report ID | design conditions, material/part, safety factor and sign-off scope |
| 24 | Health & Sports Science | guideline section/version, trial DOI/outcome, instrument result | population, intervention, outcome definition, date and professional scope |
| 25 | Arts & Design | collection accession/artwork edition, asset ID, WCAG criterion/version | artist/provenance, image/font/software rights, color profile and accessibility version |

## 7. Locator invariants

1. Every evidence locator resolves to one immutable SourceAsset snapshot or explicitly permitted metadata-only provider resource.
2. Every locator includes enough context to reproduce the source position without relying on a mutable page number or current URL.
3. Every locator's version and content hash are checked against the exact snapshot.
4. Text spans use end-exclusive code-point offsets into the exact immutable extracted text.
5. Structured numeric values preserve field name, unit, period, geography, schema and record version.
6. Astronomy/physics/math locators preserve query parameters and coordinate/unit conventions.
7. Legal locators preserve jurisdiction, effective date, amendment and case status.
8. Music/art/media locators preserve distinct composition/asset/recording rights.
9. Source identity and rights remain separate even when content blobs are deduplicated.
10. A citation must never silently resolve to a newer version than the one used for verification.

## 8. Migration decision gates

Before SQL:
- inspect the live migration schema and confirm whether ProviderResource or equivalent exists;
- map every existing PageLocator and EvidenceSpan FK to the proposed SourceLocator supertype;
- decide how to preserve old source_id/edition_id/page_locator_id APIs during migration;
- prove foreign keys and subtype constraints for every locator type;
- decide how metadata-only sources work when no blob storage is permitted;
- define typed structured evidence for API values that are not prose spans;
- test revalidation and revocation across SourceAsset supersession;
- confirm rights operation semantics for provider API responses and derived data;
- obtain owner/legal/security approval.

No migration is authorized by this audit.

## 9. Final status

**IN_RESEARCH / DRAFT.** Batch 178 resolves the core modeling conflict: SourceAsset remains an immutable byte snapshot; a separate ProviderResource represents logical provider identity; EditionRecord remains publication-specific; PageLocator becomes one subtype of a typed SourceLocator model. This prevents API/dataset records from being forced into book/PDF fields and preserves exact provenance across all 25 subjects.

No code, tests, dependencies, provider adapters, SQL, database, source catalog, account, storage, policy, merge or deployment changed.

**Next:** Batch 179 — typed SourceLocator/EvidenceSpan schema design and migration compatibility proof, including metadata-only sources, structured values, page-locator backfill and reverse invalidation.

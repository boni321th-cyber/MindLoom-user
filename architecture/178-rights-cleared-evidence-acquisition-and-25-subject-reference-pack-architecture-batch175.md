# Rights-Cleared Evidence Acquisition & 25-Subject Reference Pack Architecture

**Document ID:** MINDLOOM-ARCH-VERIFY-178  
**Research batch:** 175  
**Status:** IN_RESEARCH / DRAFT — source acquisition and licensing policy design; no source catalog approved and no ingestion enabled  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent documents:** 147–152, 166–177  
**Scope:** Audit current trusted-source code and define a rights-aware evidence acquisition/reference-pack model for all 25 subjects. Distinguish source authority, evidence applicability, technical integrity and permission to use content.

## 1. Executive decision

MindLoom must not use a global domain allowlist or “publicly accessible” label as a substitute for source authority and reuse rights.

The architecture must keep five separate decisions:
1. **Authority:** Is this source suitable for this claim type and subject?
2. **Applicability:** Does it cover the right edition, time, jurisdiction, population, units, method and conditions?
3. **Integrity:** Is this the exact source/version/content that was retrieved?
4. **Rights:** Which operations may MindLoom perform with this exact content?
5. **Evidence relation:** Does the exact passage support, contradict or qualify the exact claim?

A source may be authoritative but not reusable; reusable but not authoritative; authentic but outdated; or relevant but not directly supportive.

**Decision:** use the existing curriculum evidence registry (documents 147–152) as the only canonical source/rights authority. RAG and search indexes remain derived projections. Do not create a parallel “trusted sources” database.

## 2. Current repository audit

### 2.1 TrustedSourceRetriever

Current source: src/engines/trusted_source_retriever.py.

Observed behavior:
- only en.wikipedia.org and bn.wikipedia.org are allowed;
- retrieves up to three search results and introductory extracts;
- maximum query length 240 characters, extract 7,000 characters, HTTP timeout 8 seconds;
- returns title, URL, domain, publisher, license text, retrieval timestamp, revision timestamp, age, freshness, content and SHA-256;
- source language is selected from query language or an explicit en/bn setting;
- future revision dates become freshness unknown.

This is a bounded Wikipedia-summary retriever, not a 25-subject source acquisition system. The license string is fixed to “CC BY-SA; attribution required” and does not record the exact page revision's license version, third-party content exclusions, or operation-specific rights.

### 2.2 ClaimEvidenceAuditor and EvidenceVerifier

Both currently restrict sources to the same two Wikipedia hosts. Their checks include URL/host policy, content hash, caller-supplied age or source revision metadata and lexical term overlap.

The auditor explicitly labels overlap as text_overlap_candidate and says it does not prove truth. The verifier's age_days field is supplied by the caller; it is not independently derived from a trusted retrieval timestamp inside the verifier. Neither component performs general semantic entailment, source-authority assessment, jurisdiction matching or independent factual verification.

### 2.3 Integration finding

A read-only source scan of api/index.py, src/ai_engine.py, src/engines/global_core.py, knowledge_retriever.py, engine_registry.py, execution_orchestrator.py and task_planner.py found no call sites for TrustedSourceRetriever, ClaimEvidenceAuditor or EvidenceVerifier.

The shared SourceGroundedSubjectEngine accepts source passages and extracted PDF page results, but its source metadata currently focuses on title/locator and optional URL/edition/publisher/date/digest/filename. It does not carry a complete rights-operation matrix. Its reviewer authorizer defaults to None (default-deny), which is safer than implicit approval but still requires a trusted server authorization boundary.

The local RAGKnowledgeBase supports programmatic ingestion of PDF/DOCX/TXT/Markdown bytes and pending-review retrieval, but it is not the canonical source-rights registry and its local SQLite persistence is not a substitute for durable rights/evidence governance.

**Conclusion:** source retrieval, source auditing and RAG ingestion are separate partial capabilities. No complete, API-connected, rights-aware source-to-claim-to-lesson evidence path is demonstrated.

## 3. Source authority model

Authority is claim-specific, not a universal ranking by domain. Use the following source classes as evidence categories:

| Class | Description | Typical use |
|---|---|---|
| P — Primary record/data | Original law, official measurement, original archive, official dataset, instrument record or original research | Claims directly about the record/data within its scope |
| S — Standards/reference authority | Standards body, official technical reference, nomenclature authority, validated reference database | Definitions, standards, constants, protocols and accepted conventions |
| R — Research synthesis | Systematic review, meta-analysis, consensus report or carefully reviewed scholarly synthesis | State of evidence, contested research and synthesis claims |
| A — Academic/technical source | Peer-reviewed article, scholarly monograph, university textbook or specialist technical publication | Explanation, method and specialist context |
| T — Teaching/secondary source | Educational encyclopedia, institutional explainer or reputable teaching resource | Discovery and low-risk explanation; corroboration still required for consequential claims |
| C — Community/tertiary source | Community-maintained encyclopedia, forum, wiki or user-generated content | Discovery, terminology leads and cross-check prompts; not a final authority for R3 claims |

These classes are not a numeric trust score. A primary document can be biased or incomplete; a systematic review can be outdated; an official agency may only be authoritative for its own published record. Store the authority rationale and limitations for each claim/source relationship.

## 4. Operation-specific rights model

### 4.1 Permission is per source, content component and operation

For every source asset and edition, store an operation matrix:

- search and metadata preview;
- fetch/access;
- retain raw file or response;
- extract text/tables/images;
- store full text or bounded excerpts;
- chunk and index;
- create/store embeddings;
- retrieve within a learner/tenant scope;
- summarize or transform;
- quote in generated lessons;
- display source title/locator/snippet;
- convert content to speech;
- export/download to the learner;
- cache and retain, including retention duration;
- redistribute or make publicly available;
- use for commercial service;
- use in model training/fine-tuning (separate from inference-time retrieval).

Each operation has one explicit status: allowed, allowed_with_conditions, permission_required, prohibited or unknown. Unknown is deny-by-default. Rights for search or metadata retrieval do not automatically authorize storing full text, embedding, TTS, export or redistribution.

### 4.2 Rights evidence fields

At minimum:
- rights_record_id and exact source/edition/content identity;
- rights holder, author/publisher and third-party component owner where known;
- license name, canonical URL, version and exact license text/hash;
- license scope (dataset, article, chapter, image, figure, table, API response or metadata);
- permitted and prohibited operations;
- attribution text, placement and link requirements;
- share-alike, non-commercial, no-derivatives, database-right or field-of-use obligations;
- territory/jurisdiction, effective date, expiry/termination and revocation process;
- API terms, rate limits, caching/retention rules and required registration;
- evidence of permission/contract and reviewer decision;
- rights reviewer, review date and next review date.

A license assigned to the main page does not necessarily cover images, embedded figures, third-party quotations or datasets linked from that page.

### 4.3 External licensing examples

- OpenStreetMap data is under ODbL, requires attribution, and may impose share-alike obligations for derivative databases; attribution format depends on the produced work. Sources: [OSMF attribution guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines), [OSM copyright/licence](https://www.openstreetmap.org/copyright).
- World Bank datasets have differing terms: CC BY 4.0 is the default for datasets produced by the Bank and distributed as open data, but other datasets may carry different licenses; microdata often has separate research/privacy restrictions. Source: [World Bank Data Access and Licensing](https://datacatalog.worldbank.org/public-licenses).
- NCBI notes that US-government-created content on its site may be public domain, but third-party content and some resources (including portions of PubChem/PMC/Bookshelf) may carry separate rights; molecular database submitters may also retain rights. Source: [NCBI Policies](https://www.ncbi.nlm.nih.gov/home/about/policies/).
- WIPO's Open Access Policy applies CC licenses to many WIPO publications, but third-party components and service-specific terms are excluded from blanket assumptions. Source: [WIPO Terms of Use](https://www.wipo.int/en/web/terms-of-use).

These examples show why “free to read” or “government site” cannot be translated into “all operations allowed.” Rights interpretation for MindLoom's exact operations and jurisdictions requires qualified legal review.

## 5. Reference-pack schema and acquisition lifecycle

### 5.1 Subject reference pack

A pack is a versioned collection of source-provider profiles, not a hard-coded list of facts or lesson topics.

Required pack metadata:
- pack_id, subject_id, pack_version, status, owner and reviewer;
- claim types/capabilities it is intended to support;
- source provider profile IDs and source classes;
- preferred source language(s) and jurisdiction;
- allowed acquisition methods and API versions;
- known common upstream datasets/dependencies;
- rights policy version and permitted operation matrix;
- freshness/revalidation policy;
- coverage gaps, exclusions and known limitations;
- created/reviewed/retired timestamps.

### 5.2 Source provider profile

- provider_id, publisher/organization and canonical domains;
- official API/documentation endpoint and API version;
- authentication requirements and secret handling;
- query semantics and stable identifiers;
- rate limits, quotas, cache rules and terms;
- supported content types and metadata fields;
- redirects/egress restrictions and response budgets;
- citation/attribution format;
- license/rights policy references;
- source reliability/known limitations and upstream dependencies.

### 5.3 Acquisition pipeline

1. **Discover:** query source providers using claim context; search output is candidate evidence only.
2. **Resolve identity:** canonicalize provider, source ID, URL, edition, revision, jurisdiction and language.
3. **Check authority/applicability:** confirm source class, scope, date, method, population, units and conditions.
4. **Check rights:** authorize the exact planned operations before fetching/storing/extracting/embedding.
5. **Acquire safely:** restricted egress, TLS, redirect revalidation, private-network denial, bounded response size/time, rate limits and safe content-type handling.
6. **Snapshot:** retain an immutable source/edition identity and digest; store raw bytes only when rights permit.
7. **Extract:** isolated parser with version, resource limits and exact locators; parser success is not source approval.
8. **Review:** source integrity, rights and subject applicability are separate review decisions.
9. **Link claims:** create exact evidence spans and supports/contradicts/qualifies relations.
10. **Project:** publish only eligible records to derived retrieval indexes via the existing transactional outbox.
11. **Revalidate/revoke:** track source revision, effective date, rights expiry and provider changes; propagate revocation to all projections and dependent claim release receipts.

### 5.4 Rights-first order

Do not download or persist full content and then ask whether it was allowed. If rights are unknown, restrict to the minimum metadata necessary to assess permission, subject to provider terms. Do not use a crawler or API in a way that violates terms or rate limits.

## 6. Minimum 25-subject source reference profiles

The following is a source-class blueprint, not an approved domain allowlist. Exact providers, terms, versions and rights must be reviewed before ingestion.

| # | Subject | Preferred primary/authoritative evidence classes | Secondary/corroborating sources | Special controls |
|---:|---|---|---|---|
| 1 | Mathematics | Formal proof artifacts, recognized mathematical standards/conventions, original papers and validated exact reference results | Open textbooks and university materials | Distinguish theorem proof, convention, conjecture and numerical approximation |
| 2 | Physics | NIST/CODATA constants, national metrology/lab datasets, original experiments and standards | Peer-reviewed research, specialist textbooks | Record units, uncertainty, frame, conditions and constants edition |
| 3 | Chemistry | IUPAC nomenclature, NIST Chemistry WebBook, PubChem records, primary experimental data | Peer-reviewed papers, open textbooks | Preserve compound identity, stereochemistry, conditions, provenance and third-party database terms |
| 4 | Biology | NCBI/GenBank, UniProt, Ensembl, official taxonomy/health agencies and primary datasets | Peer-reviewed systematic reviews and textbooks | Record organism/strain, accession/version, genome build and sample/population |
| 5 | Statistics | NIST/SEMATECH references, official statistical agencies, reproducible datasets and methods papers | Peer-reviewed methods texts | Record estimator, assumptions, sampling frame, uncertainty and software version |
| 6 | Geography & Environment | National mapping/statistical agencies, NASA/NOAA, IPCC and official environmental datasets | UN/World Bank datasets, peer-reviewed studies, OSM | Record CRS/datum, dataset vintage, spatial resolution and ODbL attribution/share-alike |
| 7 | History | National archives, original treaties/laws/letters/newspapers, museum/library collections and archaeological records | Peer-reviewed historiography and critical editions | Preserve provenance, archive call number, edition, translation and historiographical dispute |
| 8 | Economics | National statistics bureaus, central banks, IMF, World Bank, OECD and official series metadata | Peer-reviewed economics research and textbooks | Record series ID, revision vintage, price basis, currency, base year and methodology |
| 9 | ICT | RFC Editor, W3C, IETF, NIST and official protocol/specification documents | Versioned vendor documentation and university texts | Record standard version, errata, implementation scope and security advisory date |
| 10 | English | Recognized dictionaries, official corpus metadata, academic phonetics/grammar research and style/orthography references | University teaching resources and scholarly books | Dictionary/corpus licensing, dialect/register, pronunciation variety and edition |
| 11 | Bangla | Bangla Academy, NCTB, Unicode Consortium, recognized dictionaries/corpora and peer-reviewed linguistics | University publications and public institutional materials | Script/Unicode policy, dialect/register, spelling edition and transliteration limitations |
| 12 | Astronomy | NASA/JPL Horizons, IAU, SIMBAD, ESA and NASA ADS data/papers | Peer-reviewed astronomy research and university texts | Record epoch, time scale, observer, coordinate frame, ephemeris and query parameters |
| 13 | Electronics | IEC/IEEE/IPC standards, official regulator material and manufacturer datasheets/application notes | Peer-reviewed circuit papers and open textbooks | Standards are often copyrighted; record part number/revision, operating conditions and safety limits |
| 14 | Music | Public-domain/rights-cleared score editions, composer/archival primary sources and music theory references | Scholarly editions, institutional collections and licensed recordings | Separate composition, arrangement, recording and performance rights |
| 15 | Computer Science | Official language/runtime specifications, RFCs, W3C, NIST, standards and reproducible source repositories | Peer-reviewed CS papers and versioned vendor documentation | Record compiler/runtime version, platform, security advisories and license of code examples |
| 16 | Business Management | Company filings, audited annual reports, regulator disclosures and original management research | Peer-reviewed case studies and recognized textbooks | Distinguish audited fact, management claim, forecast, marketing and opinion |
| 17 | Accounting & Finance | IFRS Foundation, FASB, SEC, Bangladesh Bank, BSEC and audited financial statements | Accounting research and specialist texts | Jurisdiction, standard version, effective date, reporting period and restatement status |
| 18 | Psychology | WHO/ICD, APA guidance, validated instrument manuals and peer-reviewed studies | Systematic reviews and professional guidelines | Instrument copyright, population/language norms, clinical boundaries and qualified review |
| 19 | Sociology & Anthropology | Census/statistical agencies, official surveys, UN datasets, consented ethnographic records | Peer-reviewed field research and critical monographs | Consent, privacy, sampling frame, positionality, cultural context and dataset terms |
| 20 | Political Science | Election commissions, parliament/gazette, official government records, court records and treaty repositories | Peer-reviewed political science research and datasets | Separate official result from causal interpretation; record jurisdiction, date and data lineage |
| 21 | Philosophy & Ethics | Primary texts, critical editions, original works and formal argument artifacts | Peer-reviewed journals and scholarly commentaries | Attribute interpretation; do not label contested value positions as verified facts |
| 22 | Law | Official gazettes, legislation, court judgments, regulator circulars and treaty texts | Qualified commentary and legal scholarship | Jurisdiction, effective date, amendments, repeal, court status and legal review |
| 23 | Engineering | Applicable standards, regulator codes, manufacturer datasheets and validated measurement records | Peer-reviewed engineering papers and open textbooks | Safety-critical review, standard edition, design assumptions and sign-off boundary |
| 24 | Health & Sports Science | WHO/CDC, Cochrane, PubMed-indexed research, official clinical/sport guidelines and validated instruments | Systematic reviews and professional bodies | Population, evidence date, contraindications, instrument validity and professional boundaries |
| 25 | Arts & Design | Original artwork/artist records, museum/archive catalogs, W3C/WCAG and applicable technical standards | Peer-reviewed design research and specialist texts | Separate artwork/image/font/software rights; qualitative critique is not an objective truth claim |

## 7. Authority and rights coverage gates

A subject pack is not “ready” because it contains one URL. It must include:
- source classes for its major claim types;
- primary/reference source profiles where applicable;
- independent corroboration where the claim type requires it;
- exact language and jurisdiction coverage;
- explicit license and operation permissions;
- version and freshness policy;
- attribution rendering requirements;
- known common-source dependencies;
- source revocation and revalidation path;
- subject owner and rights reviewer.

A high-impact claim must not rely only on community/tertiary sources. A legal claim must not rely only on general encyclopedia text. A scientific measurement must not omit units/uncertainty. A language claim must identify language variety/register. A philosophical interpretation must preserve attribution and disagreement.

## 8. Security and acquisition controls

The acquisition service must enforce:
- domain/provider allowlist with exact path/API constraints;
- DNS/IP validation and block of loopback, private, link-local, metadata and internal network destinations;
- redirect revalidation at every hop;
- TLS validation and no credential forwarding across origins;
- bounded request count, timeout, response bytes, decompression ratio and concurrency;
- content-type/signature validation;
- no arbitrary URL fetches from user documents or model-generated links;
- provider rate limits and backoff;
- audit of query, provider, response digest, source ID and retrieval time;
- parser isolation per documents 166–168 and no arbitrary parsing on the Render Free API runtime;
- safe storage and no public raw-object URLs for private source content.

A domain allowlist is not enough if redirects, DNS resolution, API credentials or parser behavior can cross trust boundaries.

## 9. Integration and migration gates

1. Inspect current registry migrations and live schema/ACL/RLS before adding source fields.
2. Extend existing source_assets/edition_records/rights_records/rights_operations rather than create a second catalog.
3. Store provider profiles and subject reference packs as versioned policy records.
4. Integrate TrustedSourceRetriever only after its source authority and rights model is generalized; do not simply add hundreds of domains to _ALLOWED.
5. Keep ClaimEvidenceAuditor and EvidenceVerifier as diagnostic signals until claim-level semantic/evidence adjudication is connected; do not let lexical overlap promote claims.
6. Pass a typed evidence manifest into lesson generation separately from engine computation context.
7. Persist source/citation metadata by normalized relational references; never embed full source text in lesson_content.
8. Reuse projection_outbox for RAG/index updates and revocations.
9. Add provider-specific rights/attribution, security and freshness tests before production enablement.
10. Require explicit owner, legal and security approval before crawling, persistent storage, embedding, TTS, export or redistribution.

## 10. Open decisions

| Decision | Status | Evidence needed |
|---|---|---|
| Approved providers per subject | OPEN | Named subject owners, provider terms and authority review |
| License operation matrix | OPEN | Exact use cases, jurisdiction and qualified legal review |
| Full text vs excerpt-only retention | OPEN | Rights, privacy, storage cost and learner citation needs |
| API vs HTML acquisition | OPEN | Provider terms, stability, rate limits and versioning |
| Public-domain and government data exceptions | OPEN | Source-specific third-party and database-right review |
| Reference pack ownership | OPEN | Subject maintainer, rights reviewer and update SLA |
| RAG projection retention | OPEN | Rights expiry, source deletion and revocation propagation |
| Cross-tenant evidence reuse | OPEN | License, privacy, source scope and tenancy policy |
| Model training use | NOT INCLUDED | Separate explicit rights review and user policy; retrieval permission does not authorize training |

## 11. References

- [OpenStreetMap attribution guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines) and [copyright/licence](https://www.openstreetmap.org/copyright).
- [World Bank Data Access and Licensing](https://datacatalog.worldbank.org/public-licenses).
- [NCBI Policies — copyright and molecular data use](https://www.ncbi.nlm.nih.gov/home/about/policies/).
- [WIPO Terms of Use and Open Access Policy](https://www.wipo.int/en/web/terms-of-use).
- [PostgreSQL / Supabase registry design](https://supabase.com/docs/guides/database/postgres/row-level-security) and existing architecture documents 147–152.

## 12. Final status

**IN_RESEARCH / DRAFT.** The current repository has only a bounded Wikipedia summary retriever and lexical overlap auditors, with no API call sites found. A 25-subject source reference pack must be authority-aware, versioned, rights-first and operation-specific. Public availability, a domain allowlist, a hash or a CC label does not by itself authorize every storage, embedding, TTS, display, export or redistribution operation.

No code, tests, source catalog, dependency, SQL, database, account, bucket, policy, merge or deployment changed.

**Next:** Batch 176 — source acquisition provider policy and secure-fetch threat model for a multi-provider reference pack, including redirect/DNS/SSRF controls, rate limits, snapshot identity and rights-aware caching. Keep it research-only until legal/security owners approve the operations.

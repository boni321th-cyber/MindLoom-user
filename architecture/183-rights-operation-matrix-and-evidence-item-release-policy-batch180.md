# Rights Operation Matrix & Evidence-Item Release Policy

**Document ID:** MINDLOOM-ARCH-VERIFY-183  
**Research batch:** 180  
**Status:** IN_RESEARCH / DRAFT — rights policy and evidence release contract; no legal approval or implementation  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 147–152, 175–182  
**Scope:** Define when exact source content and typed evidence may be acquired, retained, extracted, indexed, prompted to external models, summarized, quoted, displayed, translated, spoken, exported and deleted.

## 1. Executive decision

A source citation does not grant permission to use the source content in every product operation.

MindLoom must evaluate rights against the exact:
- source/edition/blob or provider response;
- content component (text, table, figure, image, audio, code, dataset, third-party excerpt);
- operation;
- vendor/subprocessor;
- audience/tenant;
- territory and time period;
- retention and redistribution path.

**Default:** every operation is denied unless the rights record explicitly permits it or an independently documented legal basis has been approved for that exact operation. “Free to access,” “educational,” “open in browser,” “has a URL,” “public domain website” and “CC licensed page” are not sufficient global permissions.

Rights, privacy, source authority, factual verification and learner release are separate gates. A license does not override personal-data obligations; a source can be authoritative but not reusable; a citation can be displayed while full-text storage or TTS remains prohibited.

This is an architecture policy, not legal advice. Qualified legal review is required for the applicable jurisdictions and exact product operations.

## 2. Operation vocabulary

The canonical rights registry from documents 147–152 already supports one RightsOperations row per operation. Use constrained operation IDs and do not collapse them into a broad “educational use” flag.

| Operation | What it means | Why it is separate |
|---|---|---|
| ACQUIRE | Fetch bytes or provider response | Access may be permitted while retention is not |
| STORE_SOURCE_BYTES | Persist original bytes in private object storage | Reproduction and retention rights |
| STORE_METADATA | Persist title, source ID, date, URL, license and minimal metadata | Metadata rights may differ from content rights |
| EXTRACT_TEXT | Extract text/tables/structure from a source | May create copies or derived representations |
| RENDER_PAGE_IMAGE | Render PDF/image pages for review | Image/page rendering can have separate rights |
| OCR | Create machine-readable transcription | Transformation/reproduction and provider terms |
| INTERNAL_REVIEW | Show content to authorized reviewers | Access control and reviewer/vendor scope |
| INTERNAL_RETRIEVAL | Search and retrieve content within MindLoom | Indexing and retrieval scope |
| CHUNK_AND_INDEX | Store chunks in FTS/vector/RAG indexes | Derived database/embedding use |
| EMBEDDING | Create and retain vector representations | Not assumed permitted by text-storage permission |
| EXTERNAL_MODEL_PROMPT | Send source text/metadata to an external model provider | Vendor processing, retention and cross-border transfer |
| LEARNER_PARAPHRASE | Generate a transformed explanation from the content | Adaptation and attribution conditions |
| LEARNER_QUOTE | Reproduce an excerpt in lesson/UI | Quote limits, attribution and context |
| PUBLIC_DISPLAY | Make source text/data publicly accessible | Distribution/publication |
| TRANSLATION | Translate source content | Adaptation and language rights |
| AUDIO_TTS | Convert source content or a derived lesson into speech | Audio/performing/derivative use |
| LEARNER_EXPORT | Let a learner download or redistribute source content | Redistribution and downstream reuse |
| CACHE | Retain a copy for performance | Duration, invalidation and scope |
| BACKUP_RETENTION | Retain in backups/snapshots | Deletion and retention obligations |
| EVALUATION | Use content/labels in internal benchmarks | Dataset/research and confidentiality rights |
| MODEL_TRAINING | Use content to train/fine-tune models | Separate explicit permission; never inferred from retrieval |

Every operation decision is one of:
- allowed;
- allowed_with_conditions;
- permission_required;
- prohibited;
- unknown.

Unknown, expired, ambiguous or conflicting rights block the operation. A conditional permission requires all conditions to be checked before the operation starts.

## 3. Rights decision record

Each RightsRecord must bind to exact SourceAsset/EditionRecord/BlobObject or provider resource/version and carry:

- rights_record_id, source_id, edition_id, blob_id/provider_resource_id as applicable;
- exact content component/scope (text, page, table, figure, image, audio, code, dataset, metadata);
- rightsholder/publisher/author and third-party contributor status;
- license name, canonical URI, version, legal text/document hash and source of the license assertion;
- permission/contract/exception/legal-basis reference and review event;
- territory/jurisdiction and applicable law;
- term_start, term_end, effective date and revocation state;
- permitted operation rows with conditions, vendor/subprocessor and retention limit;
- attribution text, link, placement, change/translation notice and share-alike obligations;
- non-commercial, no-derivatives, database-right and field-of-use restrictions;
- privacy classification, personal-data presence, consent/legal basis and retention policy;
- legal reviewer, decision rationale, review date and next review date;
- status: pending, approved_for_operations, conditional, denied, expired, revoked, disputed.

Do not store one broad license string and infer all operations from it.

## 4. License interpretation guardrails

### 4.1 Open license is not a universal permission bit

- CC BY generally requires attribution and disclosure of changes under its terms.
- CC BY-SA adds share-alike obligations for adaptations under the applicable license.
- CC BY-NC restricts commercial use; whether a service, vendor processing or institutional deployment qualifies must be reviewed.
- CC BY-ND restricts distribution of adaptations; translation and transformed lesson content require specific legal analysis.
- CC0/public-domain dedication may remove certain rights but does not automatically clear privacy, trademark, patent, third-party or database rights.
- ODbL has database-specific obligations, including attribution and potential share-alike requirements for derivative databases.
- Custom API terms may restrict caching, bulk extraction, redistribution, commercial use or downstream indexing even when the endpoint is publicly accessible.
- No license/permission evidence means do not assume open reuse; default to unknown/deny until reviewed.

### 4.2 Third-party components

A page-level license does not automatically cover:
- embedded photos, charts, diagrams, maps and figures;
- quoted articles or book extracts;
- third-party datasets and images;
- fonts, music recordings, score editions and artwork;
- code snippets and software dependencies;
- user-generated comments or forum content.

Record rights at the smallest separable component needed for the intended operation. If the component cannot be cleared, exclude it or retain only permitted metadata.

### 4.3 Examples from official policies

- OpenStreetMap data uses ODbL and requires attribution; the form of attribution depends on the produced work and the legal license controls if guidance differs. Sources: [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines), [OSM Copyright and License](https://www.openstreetmap.org/copyright).
- World Bank datasets vary by dataset; CC BY 4.0 is the default for datasets produced by the Bank and distributed as open data, while other datasets can have different licenses and microdata may have separate research/privacy terms. Source: [World Bank Data Access and Licensing](https://datacatalog.worldbank.org/public-licenses).
- NCBI states that government-created content may be public domain but third-party content and certain resources have separate rights; original submitters may retain rights in submitted molecular data. Source: [NCBI Policies](https://www.ncbi.nlm.nih.gov/home/about/policies/).
- WIPO applies CC licenses to many WIPO publications under its Open Access Policy, but excludes third-party components and has service-specific terms. Source: [WIPO Terms of Use](https://www.wipo.int/en/web/terms-of-use).

These are examples, not blanket permissions for all content on those domains.

## 5. Evidence operation matrix by content type

| Content type | Acquire / metadata | Store raw | Extract / index / embed | External model prompt | Learner quote / display | TTS / translation / export |
|---|---|---|---|---|---|---|
| Public-domain official text | Usually metadata/acquisition possible; verify source and jurisdiction | Only if exact content is public domain and third-party exclusions checked | Only if source/database rights and policy allow | Separate vendor/privacy check | Attribution and jurisdiction-specific rules still apply | Separate derivative/export check |
| CC BY text/data | Follow license scope and exact version | Usually subject to attribution/license conditions | Check license and database rights; preserve provenance | Requires vendor processing permission/terms compatibility | Attribution and change notices required | Translation/TTS/exports need correct attribution and adaptation analysis |
| CC BY-SA content/database | Attribution and share-alike obligations | Only with compatible retention and use | Assess derivative database/embedding implications | Separate processor/vendor review | Preserve license/attribution and share-alike obligations where applicable | Adaptation/redistribution obligations must be met |
| CC BY-NC | Non-commercial restriction | Only for a qualifying use | Commercial service, vendor processing and downstream use require legal review | Not assumed permitted | Commercial deployment may be restricted | Not assumed permitted |
| CC BY-ND | No-derivatives restriction | Exact unmodified content only where permitted | Transformation/embedding requires legal review | Not assumed permitted | Unmodified excerpt may be possible under conditions | Translation/derived TTS may be an adaptation; block pending review |
| ODbL dataset | Verify database scope and terms | Follow database license | Derived database/indexing requires ODbL analysis | Separate vendor processing review | Attribution and share-alike duties | Derived database/export conditions apply |
| Copyrighted standard/book/article | Metadata/citation may be possible | No full-text storage without permission/legal basis | No full-text indexing/embedding by default | No external prompt by default | Short quote only under approved permission/exception | No TTS/translation/export without explicit basis |
| API response with custom terms | Follow endpoint and data terms | Respect cache/retention rules | Respect extraction/bulk/index restrictions | Separate API/vendor terms | Attribution and redistribution rules | Separate rights/terms |
| Music/audio/score/artwork | Asset-specific access only | Separate composition/recording/score/image rights | No broad media embedding by default | Vendor/processor clearance | Public performance/display rights may differ | TTS/audio/export/derivative adaptation separately reviewed |
| Personal/sensitive dataset | Privacy basis and source terms first | Minimize and restrict | Pseudonymize/aggregate; no raw learner exposure | Explicit processor/DPA/region review | No identifiable display without lawful basis | No export/TTS/translation of personal data by default |
| User-uploaded file | User must have authority; platform terms do not prove ownership | Store only within declared purpose/retention | Ingest only after file safety and rights gates | External processing must be disclosed/authorized | Do not redistribute or expose to other tenants | No public export or derivative sharing without rights |

The table is a conservative policy baseline. Every source operation must be decided from the exact license/terms and applicable legal review.

## 6. Evidence-item release policy

### 6.1 Before retrieval

A claim may request only evidence whose current rights allow the required operations:
- internal retrieval;
- excerpt display;
- external model prompt, if content is sent to a vendor;
- embedding/indexing, if retrieval uses derived indexes;
- learner quote/paraphrase;
- TTS/translation if those operations use source text.

If a claim can be explained from independently verified facts without reproducing restricted source text, the system may use a permitted minimal fact/metadata representation only when the legal basis and database rights allow it. Do not use this as a loophole to reconstruct restricted content.

### 6.2 Before lesson generation

The lesson generator receives a typed evidence manifest containing:
- evidence item ID and exact locator;
- claim relation and scope;
- source title/publisher/date/version;
- attribution text and link;
- allowed use class and restrictions;
- source content only when EXTERNAL_MODEL_PROMPT is explicitly allowed;
- untrusted-content delimiter and prompt-injection warning.

If external prompt use is prohibited or unknown, the model must not receive the protected text. A source citation can still be displayed only if metadata/display rights permit it.

### 6.3 Before learner display

- claim release decision must be current;
- source/edition/version and locator must still resolve;
- rights must permit the exact display/quote/translation/audio operation;
- attribution/change notice must be rendered correctly;
- source limitations and qualifications must remain visible;
- no raw private object key, signed URL, internal reviewer detail or restricted full-text excerpt is exposed.

### 6.4 Before voice/TTS

TTS is not automatically covered by the right to display text. Check:
- whether source text itself is sent to an external TTS vendor;
- whether generated lesson paraphrase is allowed under the source license;
- whether audio distribution/public performance rights apply;
- voice provider terms, data retention and model-training policy;
- learner access/export and retention.

If source text is restricted from TTS, generate teacher narration from a separately cleared/independently verified explanation and cite the source without reading the protected passage verbatim.

## 7. Privacy and vendor processing are separate gates

Rights permission does not establish a privacy/legal basis to process personal data.

For psychology, health, sociology, anthropology, learner uploads and survey data:
- identify personal/sensitive data and data subject;
- determine purpose and lawful basis;
- minimize, redact or aggregate before ingestion;
- define retention/deletion and access control;
- record consent/permission where required;
- review cross-border transfer and processor/subprocessor terms;
- prevent private data from entering shared embeddings or cross-tenant caches;
- exclude personal/sensitive data from external model prompts unless separately authorized;
- log access without copying sensitive source content into audit metadata.

No public dataset is automatically privacy-safe at every granularity; microdata and small cohorts can re-identify people.

## 8. Revocation, expiry and deletion propagation

When a rights record expires, is revoked or is corrected:
1. append a rights event with source/version/operation scope and reason;
2. block new operations immediately;
3. invalidate claim release receipts that depend on the affected operation;
4. write REVOKE/DELETE events to the existing ProjectionOutbox in the same transaction;
5. remove or quarantine derived chunks/embeddings/caches according to the license and retention rule;
6. mark old citations as unavailable/restricted without rewriting history;
7. handle backups and provider copies according to the approved retention/deletion schedule;
8. preserve the minimum audit record needed to prove the decision without retaining prohibited content;
9. verify downstream deletion and record the completion event;
10. re-evaluate claims using alternative permitted sources where available.

A delayed index update must not continue to serve revoked content. Outbox consumers compare aggregate version and rights version so old UPSERT events cannot resurrect a revoked source.

## 9. Rights enforcement architecture

- Rights decisions are stored in canonical RightsRecord/RightsOperations.
- Every operation request includes source/edition/blob/provider version, operation enum, actor/tenant, vendor, audience and current rights-policy version.
- A deterministic server-side policy function evaluates the operation before it occurs.
- Unknown, expired, revoked or ambiguous permission denies the operation.
- No LLM, UI checkbox or user-entered license string can grant rights.
- Source acquisition workers cannot grant their own rights.
- Rights reviewers cannot approve source factual accuracy unless they separately hold that subject-review role.
- Service-role paths must enforce the same rights checks; RLS bypass does not bypass business authorization.
- RAG indexes are derived data and cannot bypass rights policy.

## 10. Required acceptance tests

1. Unknown license blocks STORE_SOURCE_BYTES, EXTRACT_TEXT, EMBEDDING, EXTERNAL_MODEL_PROMPT, TTS and export.
2. A CC BY record requires attribution and change notice in learner display.
3. CC BY-SA source triggers share-alike/legal review for derived database or transformed use.
4. CC BY-NC source cannot be silently used in a commercial deployment.
5. CC BY-ND source cannot be translated or transformed without an approved legal basis.
6. ODbL dataset attribution is visible and database obligations are enforced.
7. Third-party image/figure inside an otherwise open document remains separately restricted.
8. NCBI source metadata does not imply all PubChem/PMC/Bookshelf components are public domain.
9. API cache rules, rate limits and terms are enforced by provider profile.
10. External model prompt is blocked when EXTERNAL_MODEL_PROMPT is denied even if INTERNAL_RETRIEVAL is allowed.
11. TTS and learner export are blocked when their separate rights are denied.
12. Rights expiry/revocation invalidates evidence and claim release receipts.
13. Deletion propagates to FTS/vector indexes, caches and permitted backups.
14. Tenant-private evidence cannot be embedded in a shared index.
15. Personal/sensitive data cannot be sent to external providers without privacy/processor authorization.
16. Attribution survives lesson edits, voice segmentation, board rendering and export.
17. No user or model can set a rights flag directly.
18. All 25 subject reference packs include a rights reviewer and explicit unknown/denied state.

## 11. Open decisions

| Decision | Status | Required review |
|---|---|---|
| Exact operation taxonomy and license interpretation | OPEN | Legal/product/security review |
| External model/TTS vendor permission and retention | OPEN | Provider contracts, DPA and privacy review |
| CC BY-SA/ODbL implications for embeddings/indexes | OPEN | Qualified IP/database-right legal review |
| Fair use/fair dealing/educational exceptions | OPEN | Jurisdiction-specific legal opinion; no blanket assumption |
| Backup deletion and audit retention | OPEN | Rights, privacy, security and compliance |
| User-uploaded content declaration | OPEN | Terms, ownership representation and abuse handling |
| Source-specific attribution rendering | OPEN | Product/UI and accessibility review |
| Cross-tenant reuse of public licensed content | OPEN | License and tenancy review |

## 12. Final status

**IN_RESEARCH / DRAFT.** Batch 180 establishes operation-specific rights and release gates across storage, extraction, retrieval, embeddings, external model prompts, quote/display, translation, TTS, export, cache, backup and training. Rights and privacy remain separate from authority and factual verification.

No code, tests, dependencies, source catalog, SQL, database, account, storage, policy, merge or deployment changed.

**Next:** Batch 181 — end-to-end evidence rights enforcement and policy decision point map across acquisition, parser, RAG, lesson generation, board, voice, export and deletion, including fail-closed behavior.

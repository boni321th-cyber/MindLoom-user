# Provider Adapter Contract & Source Version Lifecycle State Machine

**Document ID:** MINDLOOM-ARCH-VERIFY-180  
**Research batch:** 177  
**Status:** IN_RESEARCH / DRAFT — provider contract and lifecycle design; no adapters or schema changes implemented  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 147–152, 175–179  
**Scope:** Define provider adapter responsibilities, provider-native request/response contracts, source-version identity, duplicate detection, revalidation, outage handling and revocation using the existing evidence registry.

## 1. Executive decision

Use a small, versioned provider-adapter interface and reuse the canonical evidence registry.

- **SourceAsset** remains the logical identity of a provider resource.
- **EditionRecord** remains the immutable published edition/revision identity where the source exposes one.
- **AcquisitionEvent** records every acquisition attempt and outcome.
- **BlobObject** stores immutable bytes only when rights allow.
- **ExtractionRun / EvidenceSpan** record parser output and exact source locations.
- **RightsRecord / RightsOperations** determine which operations are permitted.
- **ReviewEvent** records human decisions.
- **ProjectionOutbox** propagates eligible evidence and revocations to RAG/indexes.

Do not create a second source catalog or overwrite an old edition when a provider updates content.

**Open schema issue:** API datasets, individual API records and live web revisions do not always have a book-style edition or PDF page. The existing registry needs a reviewed generalized source-version and typed-locator mapping. Do not force API row IDs into printed-page fields or invent edition numbers. Decide whether to generalize EditionRecord or add a typed SourceVersion/SourceLocator supertype before any migration.

## 2. Provider profile contract

Each provider is registered as a versioned profile, not just a hostname allowlist.

Required profile fields:
- provider_profile_id and immutable profile_version;
- publisher/organization and canonical provider identity;
- approved hostnames and exact API path families;
- API/specification version and adapter implementation version;
- authentication method and minimum credential scope;
- supported resource types and provider-native stable identifiers;
- query schema and response schema digests;
- pagination/cursor rules and maximum result budget;
- supported languages/locales and jurisdiction;
- request timeout, response byte limit and concurrency budget;
- provider quota, Retry-After behavior and cache policy;
- redirect policy and allowed redirect hosts;
- supported content types and parser route;
- source authority class and known upstream dependencies;
- rights/terms reference and operation-specific permissions;
- attribution format and display requirements;
- owner, security reviewer, rights reviewer, review date and status.

A provider profile can be candidate, approved, suspended or retired. Suspended/retired profiles cannot initiate new acquisitions.

## 3. Adapter interface

The adapter is a deterministic integration boundary. It does not decide whether a claim is true.

### 3.1 Required methods

1. validate_query(request): validate provider-native fields and budgets.
2. resolve_resource(request): resolve a stable provider-native resource identity.
3. build_request(resolved_resource, operation): construct a fixed HTTPS request from the approved profile.
4. validate_destination(request): enforce host/path/DNS/egress/redirect rules.
5. fetch(request): perform bounded network acquisition through the secure fetch boundary.
6. parse_response(response): validate HTTP status, content type, response schema and provider-specific metadata.
7. normalize_identity(response): return stable source asset and source-version identity.
8. extract_version_metadata(response): publication date, revision, dataset vintage, effective dates and provider record version.
9. create_acquisition_event(response): record outcome, response status/MIME/bytes/digest/worker version/timestamps/rejection code without secrets.
10. map_locators(response): return typed exact locators such as record ID, section anchor, table/cell, dataset row, page or time range.
11. classify_failure(error): return a bounded error code, retryability and user-safe status.
12. build_attribution(snapshot, operation): return required citation/attribution text and links.

No adapter method may mark a source as approved, grant rights, approve a claim or release a lesson.

### 3.2 Provider-native request schema

The request includes:
- provider_profile_id + profile_version;
- provider_resource_id or validated query object;
- operation enum;
- subject_id and capability_id;
- authenticated actor/tenant scope;
- rights-policy version and maximum result/byte/time budget;
- optional cursor returned by the same provider adapter.

It does not accept arbitrary host, port, URL, redirect, headers, cookies, credentials or user-defined HTTP methods.

### 3.3 Adapter result schema

The result contains:
- source_asset_id;
- source_version/edition identity;
- acquisition_event_id;
- optional blob_object_id if storage is permitted;
- content digest and byte count;
- typed locator references;
- source metadata and provider revision fields;
- rights record reference and permitted operation status;
- retrieved_at and publisher timestamp fields;
- bounded outcome code and retryability.

It must not include provider secrets, raw Authorization headers, signed URLs or unbounded upstream error bodies.

## 4. Source identity and version mapping

### 4.1 Identity levels

| Identity | Meaning | Example |
|---|---|---|
| Provider | Publisher/API authority | National statistics agency |
| SourceAsset | Logical resource identity | One named dataset or standard |
| SourceVersion / EditionRecord | Immutable published revision/vintage | Dataset release 2026-Q4, standard revision, article revision |
| AcquisitionEvent | One fetch attempt | Request at a specific time and outcome |
| BlobObject | Exact byte payload, when permitted | PDF/JSON/CSV bytes with digest |
| ExtractionRun | One parser/extractor execution | Parser build + config + input hash |
| EvidenceSpan/Locator | Exact usable location | Page/section/record/row/cell/time range |

A URL alone is not SourceAsset identity. ETag and Last-Modified are validators, not publication authority or immutable revision identity.

### 4.2 Stable version key

Preferred identity inputs, in order:
1. provider-issued immutable resource/version ID;
2. official edition/revision/dataset release ID;
3. stable record ID + provider dataset vintage;
4. canonical URL + provider revision timestamp + content digest where no native ID exists;
5. content digest as a blob identity only, never as a replacement for source identity.

Record the original locator and the normalized canonical locator. Never discard the provider's native ID.

### 4.3 Typed locator gap

The current PageLocator model is appropriate for PDF page locations but not for all provider records. Future design must preserve typed locator semantics:
- PDF page and printed page label;
- HTML section/heading anchor;
- API resource/record ID;
- dataset release, row key, column and unit;
- table ID, row/column/cell;
- audio/video time range;
- astronomical observation/ephemeris query parameters;
- legal provision/section/case paragraph.

Do not put all locator semantics in one unvalidated free-text string. A reviewed typed locator model is required before API-provider evidence can be considered complete.

## 5. Duplicate detection and source mutation

Duplicate detection must not collapse distinct authorities.

| Condition | Action |
|---|---|
| Same provider + same resource ID + same revision ID + same digest | Duplicate acquisition event; reuse exact source version |
| Same provider + same resource ID + same revision ID + different digest | Integrity/conflict alert; quarantine and investigate |
| Same provider + same resource ID + new revision ID | New immutable source version; old version remains historical |
| Same URL + changed content digest + no provider revision ID | New candidate version; require identity review |
| Same blob digest from two different providers | May deduplicate byte storage if rights permit, but keep separate SourceAsset, rights and authority records |
| Same title but different publisher/edition | Never deduplicate on title alone |
| 304 Not Modified with existing exact snapshot | Reuse existing bytes; append revalidation event and update checked_at |
| 404 Not Found | Mark current fetch unavailable; do not infer permanent revocation without provider semantics |
| 410 Gone or provider withdrawal notice | Mark source version withdrawn/revoked after provider-specific validation and propagate invalidation |

A digest match proves byte equality only. It does not prove source identity, publication status, license, authority or truth.

## 6. Source lifecycle state machine

Use orthogonal dimensions; do not collapse everything into one verified flag.

### 6.1 Acquisition attempt state

- planned;
- queued;
- fetching;
- succeeded;
- failed_retryable;
- failed_terminal;
- rejected_policy;
- canceled.

### 6.2 Source-version lifecycle

- candidate;
- current;
- superseded;
- withdrawn;
- revoked;
- quarantined;
- archived.

### 6.3 Independent status dimensions

| Dimension | States | Meaning |
|---|---|---|
| Identity | unknown, resolved, ambiguous, conflict | Stable provider/resource/version identity |
| Rights | unknown, allowed, conditional, permission_required, prohibited, expired, revoked | Operation permission |
| Integrity | unchecked, passed, failed | Exact payload and digest checks |
| Applicability | unknown, applicable, partial, not_applicable, stale | Scope/time/jurisdiction/population/method |
| Extraction | not_started, succeeded, partial, failed, quarantined | Parser outcome only |
| Source review | pending, approved_for_scope, rejected, needs_update | Human/source-policy decision |
| Evidence eligibility | blocked, eligible_for_claim_link, eligible_for_projection | Derived from all required states |
| Projection | not_projected, pending, current, stale, revoke_pending, revoked | RAG/index status |

A source can have integrity passed and still be rights prohibited, stale or not applicable. An approved source is not a verified claim.

### 6.4 Transition guards

- candidate → identity_resolved: provider-native ID and version metadata are valid.
- identity_resolved → rights_checked: exact source/edition/content scope and planned operation are known.
- rights_checked → acquisition_authorized: operation allowed and terms/quotas permit the request.
- acquisition_authorized → acquired: bounded secure fetch succeeds.
- acquired → integrity_passed: bytes/digest/MIME/provider schema checks pass.
- integrity_passed → extracted: parser/extractor completes within its isolated budget and records version.
- extracted → source_review_pending: exact locators and source metadata are preserved.
- source_review_pending → approved_for_scope: authorized reviewer validates authority/applicability and rights are still active.
- approved_for_scope → eligible_for_projection: operation rights include retrieval/indexing and tenant policy permits.
- any state → quarantined: identity conflict, suspicious content, parser anomaly or policy violation.
- current → superseded: a new valid version is published; old version remains historical.
- any state → revoked/withdrawn: rights/source/provider revocation or formal correction; append event and outbox invalidation.

## 7. Revalidation and freshness

A revalidation schedule is specific to source type and claim risk.

- Standards/laws: check effective date, amendments, repeal and official consolidation.
- Datasets: check new release/vintage, methodology revision and correction notices.
- Scientific reference databases: check record accession/version and database release.
- Web pages: check provider revision ID and content digest; URL unchanged does not mean content unchanged.
- Vendor documentation: check product version, release notes and end-of-life status.
- Historical archives: preserve stable edition and correction metadata; freshness is not the same as historical authenticity.

Revalidation events:
1. provider check begins under current profile;
2. response metadata and source identity are checked;
3. same version/digest → revalidated event;
4. new version/digest → new source version, old version superseded or stale;
5. withdrawal/rights change → revoke eligibility and queue downstream invalidation;
6. outage/ambiguous response → status unknown/unavailable; never assume unchanged.

## 8. Provider outage and fallback behavior

| Provider response | Internal state | User/lesson behavior |
|---|---|---|
| 200 valid schema | acquired candidate | Continue rights/integrity/review gates |
| 304 with existing snapshot | revalidated | Reuse exact snapshot if rights still allow |
| 401/403 | access_denied | Do not scrape around provider access controls |
| 404 | not_found_or_unavailable | Do not infer withdrawal unless provider semantics say so |
| 410 / signed withdrawal | withdrawn_candidate | Verify notice, then revoke and propagate |
| 429 + Retry-After | rate_limited | Bounded wait/retry within policy budget |
| 5xx / timeout | provider_unavailable | Circuit-break; use only already approved, applicable snapshots |
| malformed schema/content | invalid_provider_response | Quarantine; no fallback parser guessing |
| changed schema/API version | adapter_incompatible | Suspend provider profile until adapter review |
| rights unknown/expired | operation_denied | Do not fetch/store/embed beyond permitted metadata |

Fallback to another provider is a new source acquisition with a distinct source identity and rights record. Never silently represent an alternate provider as the original source.

## 9. Event and projection behavior

Reuse the existing AcquisitionEvent, ReviewEvent and ProjectionOutbox model:
- each fetch attempt appends an AcquisitionEvent;
- source/revision/review/rights changes append their own events;
- source version changes create new immutable edition/version rows;
- revocation inserts a REVOKE event in the same canonical database transaction;
- RAG consumers compare source version and aggregate version to prevent stale UPSERT from resurrecting revoked content;
- failed projection revocation blocks future release from stale index content;
- old lesson citations remain historical but cannot be presented as currently approved.

## 10. Test requirements

- provider adapter schema validation and unknown field rejection;
- exact stable ID and revision mapping;
- duplicate acquisition and source mutation conflict;
- same digest from different providers preserves distinct rights/authority;
- 304 reuse only when snapshot and rights are still current;
- 404 vs 410 distinction;
- provider API version incompatibility suspends adapter;
- rate-limit/backoff budget and circuit-breaker behavior;
- changed source creates new version and re-evaluation;
- old source citation never silently points to a new edition;
- rights expiry/revocation blocks cache and retrieval;
- source revocation races with projection UPSERT;
- API/dataset row locators map to exact record/field/row version;
- no API keys or signed URLs in events/logs;
- all 25 subject packs declare supported claim types, source profiles and coverage gaps.

## 11. Open decisions

| Decision | Status | Evidence required |
|---|---|---|
| Generalize EditionRecord vs introduce SourceVersion supertype | OPEN | Reconcile all source types with docs 147–152 and actual migration schema |
| Typed API/dataset locators | OPEN | Representative real provider schemas for all 25 subjects |
| Provider profile persistence | OPEN | Existing registry table/ownership review |
| Provider adapter packaging | OPEN | Runtime/dependency isolation and $0 feasibility |
| Revalidation cadence | OPEN | Claim risk, source update behavior and quota budgets |
| Snapshot retention/deletion | OPEN | Rights, privacy, storage and audit obligations |
| Cross-provider content dedupe | OPEN | Blob storage rights and source identity separation |

## 12. Final status

**IN_RESEARCH / DRAFT.** Batch 177 defines the adapter contract, stable identity model, lifecycle dimensions, revalidation and outage behavior while reusing existing registry entities. A generalized source-version and typed-locator design remains open; no migration should be written until that compatibility review is complete.

No code, tests, adapters, dependencies, source catalog, SQL, database, account, storage, policy, merge or deployment changed.

**Next:** Batch 178 — source-version schema collision audit and provider locator compatibility matrix using representative real APIs/datasets, with explicit decision on EditionRecord generalization and typed locators.

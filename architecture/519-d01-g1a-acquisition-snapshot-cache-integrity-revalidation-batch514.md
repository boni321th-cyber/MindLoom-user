# D-01 G1-A Acquisition Snapshot Reproducibility, Cache Integrity and Revalidation Protocol — Batch 514

**Document ID:** MINDLOOM-ARCH-519  
**Research batch:** 514  
**Status:** IN_RESEARCH / DRAFT — cache/reproducibility specification; no cache or adapter implemented  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–518  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Acquisition caching can reduce provider requests and improve reproducibility, but a cache is itself an evidence source and must not silently substitute stale or cross-scope content.

This batch defines:
- content-addressed cache identity;
- separation of immutable object bytes from mutable provider state;
- ETag/304 cache reuse requirements;
- credential and repository scope binding;
- invalidation and revalidation rules;
- clean reacquisition comparison;
- reproducibility receipts.

Core rule: **never use a branch name, URL alone, timestamp or ETag alone as the identity of an evidence artifact.** Immutable Git object identities can support durable byte reuse; mutable refs and CI run states require freshness checks.

## 2. Cache object classes

| Class | Examples | Cache behavior |
|---|---|---|
| IMMUTABLE_GIT_OBJECT | commit/tree/blob by SHA | content-addressed; bytes immutable once verified |
| MUTABLE_REF | branch/tag ref | short-lived observation; re-read for currentness |
| MUTABLE_CI_STATUS | workflow run status/conclusion | conditional revalidation required |
| WORKFLOW_DEFINITION | workflow file/metadata at pinned commit | immutable if bound to exact blob/commit |
| PAGINATED_COLLECTION | runs/jobs/checks list | session-scoped; never mix page sessions |
| PROVIDER_METADATA | repository metadata, permissions, rate limits | freshness policy per field |
| EXTERNAL_ARTIFACT | CI artifact bytes | immutable only after provider identity and digest verification |

A cached immutable object may be reused for historical evidence if its identity and digest are verified. It does not establish that a branch still points to it or that the object remains the current approved baseline.

## 3. Content-addressed cache key

A cache key must bind all inputs that can change the meaning or authorization of the response.

Required key dimensions:
- provider identity and API origin;
- resource class and endpoint template ID;
- repository numeric/provider ID;
- exact immutable object ID where available;
- canonical path and mode for file blobs;
- API version;
- canonical query parameter digest;
- pagination session ID for collections;
- response media type/schema version;
- credential class and effective permission-scope digest;
- acquisition adapter version;
- expected response identity.

Do not include raw credentials or tokens in cache keys. Do not store them in cache metadata.

For mutable resources, include a freshness/revalidation class and the ETag/Last-Modified validator as metadata, not as the sole key.

## 4. Cache entry contract

Each cache entry contains:
- cache_entry_id;
- cache_key;
- resource identity tuple;
- raw response body bytes or content-addressed body reference;
- body byte length;
- body digest;
- response status;
- ETag and Last-Modified when present;
- provider request ID;
- API version;
- credential scope class/digest;
- acquired_at;
- last_revalidated_at;
- freshness class;
- verification status;
- source snapshot/session ID;
- invalidation reason/status.

A cache entry is usable only if:
- key recomputes exactly;
- body is present and byte length/digest match;
- resource identity matches the current request;
- permission scope is compatible;
- schema version is supported;
- entry has not been invalidated;
- mutable-resource freshness policy is satisfied.

## 5. ETag and 304 rules

- A 304 response contains no new representation body; it validates a previously stored representation relative to the request validator.
- Reuse the old body only when the exact cache key, ETag, body bytes and body digest all match.
- A 304 without an existing verified body is INCOMPLETE.
- If the cached body was evicted or corrupted, perform a full GET only if request remains valid and rate budget permits.
- If credential scope changed, do not assume the old ETag/body is accessible under the new permission context; revalidate resource visibility.
- A 304 does not prove that a branch ref is still the approved baseline unless the exact ref request and ETag are revalidated during the current snapshot window.
- Never send conditional headers on unsafe methods; this adapter permits GET only.

## 6. Cache freshness and invalidation

### 6.1 Immutable Git objects

- Key by commit/tree/blob identity.
- Once raw bytes and Git object hash are verified, content can be reused for the same immutable object identity.
- Keep provider acquisition provenance separate from byte identity.
- If provider later denies access, cached bytes remain historical evidence only if retention policy permits; permission revocation may affect future acquisition, not alter prior bytes.
- If object identity or raw bytes do not match, quarantine cache entry.

### 6.2 Mutable refs

- Do not cache as current without revalidation.
- Every new current-baseline snapshot resolves the exact ref again.
- A cached ref observation is historical after the acquisition session closes.
- If ref moves, invalidate the session's current-baseline claim; immutable blobs already captured remain valid for their old commit.

### 6.3 Workflow run status

- Run metadata is mutable while queued/in progress.
- Revalidate status and conclusion before stage acceptance.
- Bind to exact run ID and attempt.
- A run status cache cannot override a newer provider response.
- If run attempt changes, create a new receipt identity.

### 6.4 Pagination

- Cache individual pages only under exact query and session identity.
- If any page changes, the whole collection may need revalidation.
- Never merge pages from different sessions, ETags, query parameters or sorting rules.
- A partially cached collection is not COMPLETE.

### 6.5 Credential changes

- Cache keys bind effective permission-scope digest and credential class, not token bytes.
- A token rotation with identical verified permission scope may permit reuse of immutable bytes but requires revalidation of access for mutable/private resources.
- A permission reduction invalidates access-dependent assumptions.
- A permission expansion does not automatically make a previously incomplete snapshot complete; reacquire missing resources in a new session.
- A credential with unknown scope cannot populate trusted cache.

## 7. Reproducible acquisition receipt

A reproducibility receipt includes:
- acquisition request digest;
- session ID;
- repository ID;
- pinned commit/tree SHA;
- exact requested resource set;
- ordered resource identities;
- page/link chain;
- response body digests;
- ETag/cache hit/miss/revalidation outcomes;
- API version and adapter version;
- credential permission-scope digest;
- rate-limit/retry history;
- completeness state;
- start/end timestamps and clock source;
- snapshot manifest digest.

The receipt must be sufficient to explain why a given body was reused rather than fetched again.

## 8. Clean reacquisition comparison

A periodic or release-triggered clean acquisition:
1. bypasses cached response bodies;
2. resolves current repository/ref identity;
3. fetches all required immutable objects from pinned commit/tree;
4. fetches mutable CI status and refs fresh;
5. recomputes all body and manifest digests;
6. compares semantic resource identities and package projection to the cached acquisition;
7. reports every difference.

Expected:
- immutable object bytes for same object ID have identical digests;
- mutable ref/status may legitimately differ and must be classified as drift, not cache corruption;
- a mismatch in immutable object bytes is an integrity failure;
- different page membership under supposedly identical snapshot identity is a collection consistency failure;
- cache-derived and clean semantic projections must match for the same pinned snapshot.

## 9. Cache findings

- CAC001 — cache key omits a meaning-changing request dimension.
- CAC002 — cache entry bound to wrong repository/resource identity.
- CAC003 — body missing or digest mismatch.
- CAC004 — ETag reused without verified cached body.
- CAC005 — mutable ref used from cache without revalidation.
- CAC006 — mutable CI status used without fresh check.
- CAC007 — cross-session pagination page reuse.
- CAC008 — credential permission scope mismatch.
- CAC009 — stale entry used after invalidation.
- CAC010 — cache hit bypassed source/baseline check.
- CAC011 — clean reacquisition differs for same immutable identity.
- CAC012 — cache metadata contains secret/token.
- CAC013 — cache key uses URL or branch name as sole identity.
- CAC014 — cache freshness policy missing.
- CAC015 — immutable object bytes differ for same Git object ID.
- CAC016 — cache reuse cannot be reproduced from receipt.

## 10. Future cache verification tests

- [ ] Same immutable blob SHA produces same cache identity across sessions.
- [ ] Different repository IDs cannot collide.
- [ ] Different API versions/query parameters cannot reuse wrong cache entries.
- [ ] ETag 304 reuses only verified body bytes.
- [ ] 304 with missing/corrupt body returns INCOMPLETE.
- [ ] Mutable refs are re-read for every current-baseline snapshot.
- [ ] Workflow run status is revalidated before acceptance.
- [ ] Pages from different sessions cannot be combined.
- [ ] Credential scope change triggers correct invalidation/revalidation.
- [ ] Cache eviction does not fabricate evidence.
- [ ] Clean reacquisition matches immutable content and detects mutable drift.
- [ ] Cache receipts reproduce every reuse decision.

## 11. Current state

- Documentation-only cache/reproducibility design.
- No cache, adapter, provider request, benchmark or test was created/executed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 12. Next batch

**Batch 515 — D-01 G1-A Acquisition Snapshot Manifest, Provenance Graph and Evidence-to-Approval Binding.**

- Define how the acquisition snapshot becomes an evidence package graph.
- Specify exact edges from repository objects and CI runs to approval, action and review artifacts.
- Define provenance completeness and orphan detection.
- Ensure a snapshot cannot be attached to the wrong approval or stage.
- Documentation-only; no manifest, cache or adapter is implemented.

# 157 — R2 Presigned Upload Threat & Free-Quota Admission Review (Batch 154)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 154 — direct-to-object-store upload threat model  
**Document ID:** MINDLOOM-R2-UPLOAD-THREAT-157  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official public-doc research only; no R2 account inspection or upload test  
**Parent documents:** 147–156  
**Scope:** R2 free quota, single/multipart upload limits, presigned PUT semantics, reusable bearer URLs, browser CORS, immutable object finalization, and safe file-size admission.  
**Change type:** Documentation only. No Cloudflare account, bucket, token, API, object, test, dependency, database, merge or deployment changed.

---

## 0. Executive finding

Batch 151 considered Cloudflare R2 Standard as a candidate for original source binaries. This batch stress-tests that idea against the actual presigned-upload semantics.

**Important risk:** a Cloudflare R2 presigned PUT URL can be reused until it expires. It authorizes a specific operation on a specific object key, but it is a bearer credential; a holder can use it again while valid. A normal PUT without conditional headers overwrites the existing key. The documented browser-upload guidance explicitly describes signing Content-Type and configuring CORS, but does not document a presigned-URL byte-range policy equivalent to an HTML form `content-length-range`. R2 does not currently support presigned `POST` uploads.

Therefore, do not assume that a declared file size in the MindLoom upload-intent row is enforced by R2. Do not issue a long-lived presigned PUT URL directly to a final immutable source key.

**Provisional safe pattern:** authenticated upload intent → short-lived presigned PUT to a unique private staging key → server-side object HEAD and content/hash/size verification → server-controlled copy/finalization into a new immutable final key → registry transition and outbox event → asynchronous parser. Client credentials never receive write access to final objects.

This is still a design candidate. Exact size-header signing and conditional-copy behavior must be tested against the actual R2 API/account before production use.

## 1. Current official R2 constraints

### 1.1 Free allowance

Cloudflare currently publishes the following monthly Standard-storage free allowance:

| Meter | Free monthly allowance |
|---|---:|
| Storage | 10 GB-month |
| Class A operations | 1,000,000 requests |
| Class B operations | 10,000,000 requests |
| Internet egress | Free |

The free allowance applies to Standard storage, not Infrequent Access. Usage beyond the allowance is billable. R2 Standard storage pricing is scheduled to change for paid overage in 2027; the published free allowance is separate.

Source: https://developers.cloudflare.com/r2/pricing/

### 1.2 Provider upload limits are not product admission limits

Current R2 limits documentation lists:
- maximum object size: 5 TiB;
- maximum single-part upload: 5 GiB;
- maximum multipart upload: 4.995 TiB;
- maximum multipart parts: 10,000;
- maximum object key length: 1,024 bytes;
- maximum custom object metadata: 8,192 bytes;
- one concurrent write per second to the same object key before rate limiting.

A 5 GiB single-part upload is approximately 5.37 decimal GB—more than half of the 10 GB-month Free storage allowance if it remains stored for a full month. R2's technical upload ceiling is therefore far too high to use as MindLoom's application file-size limit.

Source: https://developers.cloudflare.com/r2/platform/limits/

## 2. Presigned PUT semantics

Cloudflare's presigned URL documentation establishes:

1. A presigned URL grants one specified operation on one object key.
2. Supported operations include GET, HEAD, PUT and DELETE.
3. The maximum URL expiry is seven days.
4. Anyone holding the URL can use it until expiry.
5. The same presigned URL can be reused multiple times until it expires.
6. A PUT without conditional headers overwrites the object at that key.
7. R2 presigned `POST` (HTML multipart form upload) is not supported.
8. For browser use, CORS must allow the origin, method and request headers.
9. The documented presigned PUT size-abuse guidance explicitly demonstrates signed Content-Type and CORS, not a size-range policy.

Sources:
- https://developers.cloudflare.com/r2/api/s3/presigned-urls/
- https://developers.cloudflare.com/r2/buckets/cors/
- https://developers.cloudflare.com/r2/api/s3/conditional-operations/

### 2.1 Content-Type is not content validation

Signing a `Content-Type` header makes a PUT with a different header fail signature validation. It does not prove that the uploaded bytes are actually a PDF, DOCX or image. The server must still inspect magic bytes, parser behavior and detected media type after upload.

CORS is a browser-origin control, not an authentication system. A non-browser client can call a leaked presigned URL directly. Never treat CORS as the authorization boundary.

### 2.2 Size enforcement remains an explicit unknown

The R2 S3 API supports a `Content-Length` header for object upload, but the public presigned-URL guide does not establish a complete browser-safe, presigned byte-range policy. R2's lack of presigned POST removes the familiar HTML form `content-length-range` policy path.

Before choosing direct browser-to-R2 upload, test whether:
- a signed `Content-Length` header is reliably enforced by R2;
- the browser can send the exact signed request without stripping/rewriting the header;
- chunked/unknown-length uploads are rejected;
- a caller cannot upload more bytes than the upload-intent reservation;
- retries and URL reuse cannot overwrite the accepted final object.

Until this is proven, a declared size in Postgres is only an application claim, not an object-store enforcement control.

## 3. Threat model

| Threat | Mechanism | Consequence | Required mitigation |
|---|---|---|---|
| Oversized upload | Client sends more bytes than declared in upload intent | Free quota exhaustion, billable overage, parser amplification | Verified request-size enforcement or bounded proxy/Worker; hard application cap; post-upload HEAD |
| Presigned URL replay | Same PUT URL reused before expiry | Staging object overwritten after first upload | Unique staging key, very short expiry, one finalization transition, server-side copy to immutable final key |
| Final object overwrite | PUT to same key without conditional headers | Source bytes change while registry still points to old hash | Never expose client PUT to final key; server-only finalization; conditional create where supported |
| URL leakage | URL copied into logs, analytics, browser history or chat | Bearer access to object until expiry | No URL logging; short TTL; redact query string; never expose URLs beyond intended client |
| MIME spoofing | Client declares `application/pdf` but uploads other bytes | Parser confusion or exploit | Signed content type plus magic-byte detection and sandboxed parser |
| CORS misconfiguration | Wildcard or untrusted origin | Browser can use leaked authorization more easily | Exact origin allowlist, only required methods/headers |
| Replay after approval | Old staging URL overwrites staged bytes after verification | Hash/approval no longer describes current staging object | Promote/copy to final immutable key before approval; do not parse mutable staging key |
| Quota overspend | Repeated upload intents or huge objects | Free allowance exceeded | Reserve bytes and operation budget; per-user/global quota; stop before free ceiling |
| Object orphan | Upload succeeds, registry write fails | Unreferenced billed bytes | Intent expiry, staging TTL cleanup, periodic object-to-registry reconciliation |
| Delete mismatch | DB row deleted but object remains | Orphaned/private data and continued storage cost | Tombstone workflow, API deletion confirmation and reconciliation |

## 4. Candidate upload/finalization protocol

This sequence avoids giving the browser write permission to the final source object.

### Stage A — admission

1. Authenticate the user and derive tenant/owner from the verified principal; never accept owner IDs from request body as authority.
2. Validate declared file size, type allowlist, upload purpose, per-user quota and global quota.
3. Reserve the expected byte budget and one upload intent transactionally in Postgres.
4. Generate a random opaque staging key that cannot be chosen by the client.
5. Mint a short-lived presigned PUT URL for that exact staging key and exact Content-Type.
6. Do not return R2 credentials or a bucket-wide token.

### Stage B — staging upload

1. Client PUTs to the private staging key.
2. CORS allows only the exact MindLoom web origin and required PUT/headers.
3. The staging key is never retrievable by ordinary lesson/retrieval paths.
4. The upload URL is treated as a reusable bearer token until expiry; it is not assumed single-use.
5. The system records upload-intent state, URL expiry and expected bytes; it does not trust client success alone.

### Stage C — verification and immutable promotion

1. Wait until the presigned URL has expired, or otherwise prove that further staging writes cannot alter the bytes being accepted.
2. Server performs HEAD on the staging object and checks actual byte count, Content-Type, ETag/checksum metadata and object existence.
3. Server fetches/streams the object through a bounded verifier to calculate the canonical SHA-256; do not assume ETag is always SHA-256, especially for multipart uploads.
4. Reject and delete staging object if size, magic bytes, declared type or checksum do not match policy.
5. Copy/promote the verified bytes to a new server-generated final key that the browser never had permission to write.
6. Use a conditional create/no-overwrite operation for the final key where the supported R2 operation allows it.
7. Re-HEAD the final object and verify byte count and checksum binding.
8. Commit the final object reference and verified state to Postgres; publish an outbox event in the same Postgres transaction.
9. If any step fails, leave an explicit failed/quarantined state and let reconciliation clean staging; never mark the source approved.

### Stage D — review and retrieval

1. The object is not searchable while quarantined or unreviewed.
2. Reviewer identity comes from a trusted authenticated principal and an authorized reviewer grant.
3. Approval is a registry transition with immutable review event, source version/hash and rationale.
4. Retrieval projections are built only from approved registry versions.
5. Download URL is issued only after owner/tenant and policy checks; short expiry; no public bucket.
6. Delete/revoke uses registry tombstone, object deletion confirmation and projection invalidation.

## 5. Browser upload architecture choices

| Approach | Size enforcement | Cost/runtime implications | Current conclusion |
|---|---|---|---|
| Browser → presigned R2 PUT | Content-Type is documented; hard byte cap via signed Content-Length not established by public guide | Avoids API bandwidth but requires staging/replay handling and exact request tests | NOT APPROVED until size enforcement is proven |
| Browser → MindLoom API streaming proxy → R2 | API can count bytes and abort at a hard cap | Consumes API bandwidth/CPU and may exceed Render Free request/runtime limits; must stream, never buffer full file | Candidate only after exact Render request/runtime limits and measurements |
| Browser → bounded Cloudflare Worker → R2 | Worker can inspect request body stream and enforce a byte cap before forwarding | Adds another runtime, account config and limits; must verify Worker Free CPU/request quotas and request body behavior | Candidate if account already available and measurements justify it |
| Supabase Storage upload | Provider has global/per-bucket file-size limit; Free plan maximum is 50 MB | Simpler Supabase Auth/RLS integration, but only 1 GB published Free Storage quota and object backup remains separate | Simpler initial pilot candidate if live quota headroom is sufficient |

The upload proxy/Worker alternatives are not automatically superior. Their request-size, streaming and CPU limits must be verified from current provider docs and exact runtime. Do not choose them based on architectural elegance alone.

## 6. Free-quota budget controls

Before any upload authorization:
- reserve the declared bytes against per-user and global remaining allowance;
- enforce a conservative application cap far below provider limits;
- count failed/retried/replayed requests and staging bytes;
- record Class A and Class B operation usage;
- alert before 70%, 85% and 95% of the free allowance (thresholds are proposed operational guardrails, not provider defaults);
- hard-disable new uploads before the free tier is exhausted unless the owner explicitly approves paid usage;
- account for storage GB-month, not only current object count;
- include object versions, staging objects, failed uploads and orphaned objects in usage reconciliation;
- do not assume delete instantly erases all billing usage for the entire billing period.

No exact MindLoom upload cap or daily quota is selected in this batch. It must be derived from real user needs, parser limits, actual free quota headroom and abuse model.

## 7. Required security and correctness tests before implementation

These are acceptance requirements, not tests that were created or run:

1. Presigned PUT rejects an incorrect signed Content-Type.
2. Browser request succeeds only from the approved CORS origin.
3. A leaked URL can be reused before expiry; system still prevents staging overwrite from changing an already finalized object.
4. A PUT to final key is impossible with client-issued credentials.
5. A client cannot exceed the enforced byte cap, including chunked/unknown-length bodies.
6. A file with valid MIME header but invalid magic bytes is rejected.
7. A large DOCX/PDF cannot exceed parser process RSS/CPU/time budgets after upload.
8. Duplicate upload intents are idempotent.
9. Upload retry cannot create multiple accepted final objects.
10. Orphan staging object is found and cleaned by reconciliation.
11. Registry transaction failure after object upload does not create a false approved source.
12. Final object hash and registry hash always match.
13. Presigned URL never appears in logs, error messages or analytics.
14. A deleted/revoked source cannot be retrieved through the search projection or a newly issued download URL.
15. Free quota hard-stop blocks new upload authorization without affecting ordinary lessons/calculation engines.

## 8. Decision

**R2 is not yet approved as the direct browser upload target.**

The 10 GB-month free allowance is attractive, but the presigned PUT behavior creates a replay/overwrite and size-enforcement question that must be resolved. The safest current design direction is private staging plus server-controlled immutable promotion, with hard application byte limits and an explicit quota reservation. If a direct upload path cannot enforce a strict byte cap, use a bounded proxy/Worker or prefer Supabase Storage's explicit Free-plan file-size setting for the initial limited pilot.

Do not implement until:
- R2 account/plan and usage are inspected;
- the exact upload-size enforcement path is demonstrated;
- URL replay and final-key immutability tests pass;
- object backup/recovery and quota hard-stop are specified;
- owner approves provider choice.

## 9. Sources

- R2 pricing and free allowance: https://developers.cloudflare.com/r2/pricing/
- R2 limits: https://developers.cloudflare.com/r2/platform/limits/
- R2 presigned URLs: https://developers.cloudflare.com/r2/api/s3/presigned-urls/
- R2 upload objects: https://developers.cloudflare.com/r2/objects/upload-objects/
- R2 CORS: https://developers.cloudflare.com/r2/buckets/cors/
- R2 conditional operations: https://developers.cloudflare.com/r2/api/s3/conditional-operations/
- R2 consistency: https://developers.cloudflare.com/r2/reference/consistency/
- Supabase Storage file-size limits: https://supabase.com/docs/guides/storage/uploads/file-limits
- Supabase Storage access control: https://supabase.com/docs/guides/storage/security/access-control

**Final status:** IN_RESEARCH / DRAFT. Public R2 upload semantics and quota risks are documented. No actual R2 account, bucket, presigned URL or upload was tested. No implementation or account mutation occurred.

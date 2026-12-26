# 160 — Cloudflare Worker Streaming Ingress & R2 Binding Feasibility (Batch 157)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 157 — bounded object-ingress gateway feasibility  
**Document ID:** MINDLOOM-WORKER-R2-INGRESS-160  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official public-doc research only; no Worker, R2 account, domain or bucket inspection  
**Parent documents:** 151–159  
**Scope:** Cloudflare Workers Free limits, request-body limits, streaming semantics, R2 bucket bindings, request fail mode, CPU/memory, conditional writes and comparison with presigned uploads.  
**Change type:** Documentation only. No Worker, route, bucket, binding, token, account, code, dependency, test, database, merge or deployment changed.

---

## 0. Executive decision

Batches 154–156 identified risks in direct browser-to-R2 presigned uploads: reusable bearer URLs, no documented presigned POST size-range policy, S3 token scope complexity and R2 activation prerequisites.

A stronger candidate now exists:

**Browser → Cloudflare Worker upload gateway → R2 bucket binding**

The Worker:
- receives the authenticated upload request;
- checks the upload-intent record, owner/tenant, declared Content-Length and quota;
- rejects unknown-length/chunked bodies or oversized requests;
- streams `request.body` directly into the R2 binding;
- uses server-generated staging keys and a conditional write;
- returns only the accepted object ID and status;
- never gives the browser R2 credentials or a reusable R2 presigned URL.

Cloudflare's R2 binding accepts a `ReadableStream` and writes it to R2 without requiring an S3 API key in the browser. This eliminates the direct presigned URL replay path and avoids shipping R2 tokens to clients.

**However, this is not yet approved.** Workers Free has only 10 ms CPU per request, 128 MB memory, 100,000 requests/day and 50 subrequests per invocation. The incoming request body limit for a Free Cloudflare domain is 100 MB. The exact Worker route/domain, authentication, streaming CPU cost, quota behavior and upload cancellation must be validated.

## 1. Official Workers Free limits

Current official Cloudflare documentation lists:

| Limit | Workers Free |
|---|---:|
| Incoming request body on a Free Cloudflare domain | 100 MB |
| CPU time per HTTP request | 10 ms |
| Memory per isolate | 128 MB |
| Requests | 100,000/day per account |
| Subrequests per invocation | 50 |
| Simultaneous outgoing connections per request | 6 |
| Worker script size | 64 MiB |
| Worker startup time | 1 second |
| Cron triggers | 5 per account |

Important distinctions:
- Request body size is determined by the Cloudflare domain/zone plan, not the Workers plan.
- A Free zone has a 100 MB maximum request body; requests above it return HTTP 413.
- Waiting on network operations does not count toward CPU time.
- HTTP Worker duration has no hard limit while the client remains connected, but client disconnects or runtime interruptions can cancel in-flight work.
- The daily request quota is account-level. When exhausted, Workers returns Error 1027.
- A route can be configured fail-open (bypass Worker) or fail-closed (return 1027). For a security-critical upload route, fail-open is unacceptable because it can bypass authorization and byte-limit enforcement.

Sources:
- https://developers.cloudflare.com/workers/platform/limits/
- https://developers.cloudflare.com/workers/platform/pricing/

## 2. Streaming into an R2 binding

Cloudflare's R2 Workers API allows a Worker to bind a bucket in its configuration and use the runtime-provided binding object.

The documented API includes:

```ts
await env.MY_BUCKET.put(key, request.body);
```

The R2 binding `put()` accepts:
- `ReadableStream`;
- `ArrayBuffer` / `ArrayBufferView`;
- string;
- Blob;
- null.

For a ReadableStream, the stream length must be known. A request body with a Content-Length header is supported; a chunked/unknown-length request body causes `put()` to throw a TypeError. The API can also accept conditional-write options and SHA-256 checksum metadata.

Sources:
- https://developers.cloudflare.com/r2/api/workers/workers-api-reference/
- https://developers.cloudflare.com/workers/runtime-apis/streams/

### 2.1 Why this matters

Compared with buffering:
- the Worker does not need to call `request.arrayBuffer()` or hold the full upload in memory;
- it can stream the incoming request body to R2;
- the R2 binding uses Cloudflare's internal binding path rather than exposing S3 credentials to the client;
- the application can reject missing/unknown Content-Length before writing;
- the Worker can enforce a stricter MindLoom cap below the Cloudflare 100 MB request limit.

### 2.2 Known-length requirement

R2 binding `put()` requires a known stream length. Therefore:
- require a valid positive Content-Length;
- reject missing or invalid Content-Length;
- reject declared lengths above the application cap before reading the body;
- verify the final `R2Object.size` matches the declared length;
- test mismatched Content-Length and chunked transfer behavior;
- do not buffer the whole file to discover its size.

The exact behavior of malicious framing/mismatched lengths must be tested at the deployed Worker edge. Do not assume an HTTP header alone is a complete security boundary.

## 3. Candidate request lifecycle

### 3.1 Admission

1. Browser obtains a short-lived authenticated session through the existing MindLoom/Supabase Auth flow.
2. Browser requests an upload intent from the Worker.
3. Worker verifies the JWT/principal, then derives owner and tenant from the verified claims; it does not trust a client-supplied owner ID.
4. Worker validates file purpose, declared size, allowlisted content type, per-user quota, global quota and idempotency key.
5. Worker creates or confirms a pending upload intent in the canonical Postgres registry.
6. Worker creates an opaque server-generated staging object key. The client never chooses the final object key.

### 3.2 Streamed upload

1. Browser sends one authenticated PUT request to the Worker.
2. Worker requires Content-Length and enforces the MindLoom application maximum, which must be chosen from parser and quota evidence.
3. Worker checks the upload intent is pending, not expired, not already finalized and belongs to the verified principal.
4. Worker passes the request body stream to the R2 bucket binding.
5. Worker uses the R2 binding's conditional-write option to prevent overwriting an existing staging key; exact condition syntax must be tested.
6. Worker verifies returned object size and checksum metadata.
7. Worker transitions the upload intent to `uploaded_quarantined` in Postgres.
8. Worker returns a small JSON status; it does not return a public object URL.

### 3.3 Finalization

1. An isolated parser/verification worker reads the staging object through an authorized server-side binding.
2. It verifies magic bytes, detected MIME, checksum, decompressed size, page count, text size and parser resource budget.
3. The server promotes/copies the verified object to a new immutable final key. The browser never has access to this key's write operation.
4. Postgres records the final object key, size, SHA-256, source-version identity, owner, rights state and outbox event.
5. Retrieval projection is built only after review/release policy permits it.
6. Staging object is deleted after finalization/retention policy, with explicit confirmation and reconciliation.

The Worker is an upload gateway, not a PDF/OCR parser or source reviewer.

## 4. Authentication and database boundary

The Worker must not trust:
- a client-supplied user ID;
- a client-supplied tenant ID;
- a client-supplied role;
- a client-supplied review state;
- a client-supplied object key;
- a client-supplied SHA-256 as proof of content correctness.

Authentication options require further design:
- verify Supabase JWT using a trusted, cached signing-key/JWKS flow; or
- call Supabase Auth server-side and validate the returned user identity.

Do not put the Supabase service-role key in the browser. If a server-side service-role credential is used by the Worker, the Worker must verify the caller first and enforce owner/tenant policy before any privileged DB operation. Prefer database policies/RPC contracts that minimize broad service-role bypass.

No live Supabase JWT configuration or project keys were inspected in this batch.

## 5. Worker Free feasibility and limits

| Concern | Evidence | Risk / control |
|---|---|---|
| 100 MB request body cap | Free domain plan limit | Set application cap below this; domain must be proxied/eligible |
| 10 ms CPU | Free Worker request limit | Only auth, quota check, length validation and stream forwarding; no parsing/OCR |
| 128 MB memory | Per isolate | Stream only; no arrayBuffer/blob/text conversion |
| 100k requests/day | Account-wide | Quota hard stop; fail-closed route |
| 50 subrequests/invocation | Free | Keep auth, registry and R2 calls bounded; avoid loops |
| Client disconnect | Request can be canceled | Upload intent remains recoverable; partial object/failed write reconciled |
| Worker CPU exhaustion | 10 ms | Benchmark auth + stream path; move heavy checks out of Worker |
| Worker route quota exhausted | Error 1027 | Fail closed; lesson/calculation API remains independent |

Cloudflare reports that waiting on network calls does not count toward CPU time, and that most Workers use very little CPU, but heavier authentication/server-rendering work can exceed 10 ms. No MindLoom-specific CPU measurement exists. Do not assume a 50 MB streamed upload will fit until benchmarked.

## 6. Security comparison

| Property | Presigned R2 PUT | Temporary R2 credentials | Worker + R2 binding |
|---|---|---|---|
| Client receives R2 bearer credential | Yes, URL | Yes, three-part temporary credentials | No |
| Replay scope | Same URL can be reused until expiry | Allowed actions/path until expiry | Application upload intent and route controls |
| Exact object scope | Yes | Yes | Server chooses key |
| Size enforcement | Not established by public presigned guide | Not established by temporary credential scope | Worker can check known Content-Length and enforce app cap |
| CORS required for browser direct upload | Yes | Yes | Only if browser/Worker request requires cross-origin; normal API CORS still applies |
| R2 API token in client | No parent token, but bearer URL | Temporary S3 credentials | None |
| Worker Free CPU constraint | None on client direct path | None on client direct path | 10 ms/request |
| Worker daily request quota | None | None | 100k/day/account |
| Final object overwrite prevention | Requires staging/conditional writes | Requires action/path/conditional writes | Worker can own finalization and conditional writes |
| Implementation complexity | Low | High | Medium |
| Current status | Not approved | Not approved | Candidate for bounded pilot after measurement |

## 7. Additional R2 binding properties

Cloudflare documents that:
- R2 binding `put()` returns object metadata including size, ETag, uploaded timestamp and a unique `version` string;
- `R2PutOptions` supports `onlyIf` conditional writes and optional SHA-256 checksum;
- a conditional write that fails returns null and does not store the object;
- R2 writes and deletes are strongly consistent.

The `R2Object.version` property is a unique identifier associated with a particular upload. It does not imply S3 bucket versioning or a supported API to retrieve arbitrary historical versions. Keep the source-version ledger in Postgres and use immutable keys.

Source: https://developers.cloudflare.com/r2/api/workers/workers-api-reference/

## 8. Critical routing rule: fail closed

Cloudflare Workers Free can return Error 1027 after the daily request quota is exceeded. Cloudflare documents two route behaviors:
- fail-open bypasses the Worker and behaves as if no Worker is configured;
- fail-closed returns a Cloudflare 1027 error.

For a security-sensitive upload route, configure fail-closed. A fail-open upload route could bypass the Worker that enforces authentication, owner/tenant scope, size limits and object-key generation. If the Worker is unavailable, uploads must fail safely while normal lessons/calculations remain available through their separate API.

Source: https://developers.cloudflare.com/workers/platform/limits/

## 9. Benchmark and test requirements

No implementation or benchmark was performed. Before approval, test in a non-production Worker and bucket:

### Request/body
- no Content-Length;
- zero/negative/non-numeric Content-Length;
- Content-Length below/at/above the application cap;
- missing body;
- mismatched length/framing;
- chunked transfer;
- aborted client upload;
- slow upload;
- simultaneous uploads.

### Resource
- small, median, max-valid and invalid-oversized files;
- CPU time for JWT validation, quota query, object key generation and streaming;
- peak isolate memory;
- wall-clock upload duration;
- request count and subrequest count;
- worker cold/warm behavior;
- R2 put latency and errors;
- client disconnect and retry behavior.

### Security
- invalid/expired JWT;
- tenant/user ID spoofing;
- object-key traversal or key injection;
- duplicate upload intent;
- replayed intent;
- second write to the same staging key;
- attempt to access another user's object;
- worker quota exhaustion in fail-closed mode;
- no parent R2 token or Supabase service key in client output/logs.

### Data integrity
- returned object size matches Content-Length;
- SHA-256 is bound to the registry source version;
- conditional write blocks duplicate/overwrite;
- final object is immutable to client;
- DB transaction failure leaves a recoverable staging object, not a false approved record;
- reconciliation finds orphaned/partial objects.

## 10. Current recommendation

For a controlled $0 pilot, the preferred architecture candidate is now:

**Cloudflare Worker (bounded upload gateway) + R2 binding + Supabase Postgres registry**

rather than direct browser-to-R2 presigned PUT, provided:
- R2 is already enabled or can be activated within the user's accepted $0 conditions;
- the user's Cloudflare Free domain/route can accept the required body size;
- Worker CPU stays below 10 ms under realistic auth/quota/stream workloads;
- R2 binding streaming accepts the intended request shape;
- fail-closed behavior is configured;
- Supabase registry writes are authorized and idempotent;
- source object backups and retention are independently solved.

This remains a candidate, not a selected architecture. Supabase Storage remains the simpler alternative if the actual 1 GB Storage quota and 50 MB file limit are sufficient and its RLS/backup requirements are met.

## 11. Open account-specific questions

| Question | Status |
|---|---|
| Is the MindLoom domain on Cloudflare Free and proxied? | UNKNOWN |
| Can the required Worker route be deployed on that domain? | UNKNOWN |
| Is R2 enabled/purchased in the account? | UNKNOWN |
| Does the account have free R2 allowance headroom? | UNKNOWN |
| Can a Worker connect securely to the confirmed Supabase project? | UNKNOWN |
| Can the Worker route be configured fail-closed? | UNKNOWN |
| Does the expected upload size fit the 100 MB domain cap? | UNKNOWN |
| Will the complete Worker logic remain within 10 ms CPU? | Must benchmark |
| Does the Worker Free request quota fit the expected daily upload volume? | UNKNOWN |

## 12. Sources

- Workers Free limits: https://developers.cloudflare.com/workers/platform/limits/
- Workers pricing: https://developers.cloudflare.com/workers/platform/pricing/
- Worker streaming: https://developers.cloudflare.com/workers/runtime-apis/streams/
- R2 Workers API binding: https://developers.cloudflare.com/r2/api/workers/workers-api-reference/
- R2 conditional operations: https://developers.cloudflare.com/r2/api/s3/conditional-operations/
- R2 pricing: https://developers.cloudflare.com/r2/pricing/
- Supabase Storage limits: https://supabase.com/docs/guides/storage/uploads/file-limits

**Final status:** IN_RESEARCH / DRAFT. Worker+R2 binding is a more controllable candidate for bounded uploads than direct presigned URLs, but account eligibility, exact domain/body behavior, CPU budget, auth integration and recovery remain unverified. No account or repository application implementation changed.

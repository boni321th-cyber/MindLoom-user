# 158 — Private Voice Audio Asset Lifecycle, Delivery & Cleanup Contract (Batch 155)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 155 — voice audio object-storage and delivery contract research  
**Document ID:** MINDLOOM-VOICE-AUDIO-ASSET-CONTRACT-158  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — security, lifecycle and delivery design; no Storage changes  
**Parents:** 154–157; Supabase migration/security documents 147–153  
**Application baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No bucket, policy, SQL, code, test, Render resource, merge or deployment changed.

---

## 0. Executive decision

The current API should stop storing audio bytes in the voice job JSONB result. The preferred target is a **private Supabase Storage object plus small job metadata**, with a short-lived download URL generated only after server-side job ownership verification.

Two delivery variants are acceptable for a prototype:

1. **Private signed URL:** server verifies owner, creates a short-lived signed URL, returns the URL and alignment metadata. The browser's audio element can stream from the URL without base64 JSON. Treat the URL as a bearer credential.
2. **Authenticated private-bucket download:** browser downloads with the learner's Supabase JWT and Storage RLS. This avoids a signed URL bearer token, but a normal SDK download creates a Blob in browser memory; direct audio-element streaming requires a URL-based access mechanism.

The signed-URL path is the simplest first experiment, provided the URL is short-lived, never logged, not stored in the job row, and only issued after the authenticated API checks the job owner.

**Do not create a bucket or policy until the live Supabase project's existing Storage buckets, grants, policies, CORS, plan and quota are read-only inspected.** No Storage bucket or Storage policy migration exists in the inspected repository tree.

---

## 1. Why audio must leave JSONB

Current flow:
1. VoiceEngine writes audio to a local cache file.
2. API reads the complete file into bytes.
3. API checks the 10 MiB cap after reading.
4. API base64-encodes the bytes.
5. Async worker serializes the result dictionary to JSON and PATCHes it into voice_generation_jobs.result JSONB.
6. Polling reads result JSONB and returns the base64 string again.
7. Browser receives JSON, decodes base64 and constructs an audio source.

For 10 MiB raw audio, base64 alone is 13,981,016 bytes. The same content is copied/serialized across worker memory, PostgREST request body, database JSONB, status response and browser decode. This creates avoidable memory and database pressure.

The job row should hold **job state and media metadata**, not the binary media.

---

## 2. Target storage model

### 2.1 Private bucket

Candidate bucket ID: mindloom-voice-audio

Required configuration:
- private bucket;
- allowed content types restricted to audio/mpeg and audio/wav only if both formats remain supported;
- per-object size cap no higher than the API's validated output cap;
- no public URL access;
- no anonymous upload/download;
- explicit owner policy if browser JWT access is selected;
- no bucket-wide permissive read policy.

The actual bucket ID and policy names are design choices, not current live objects.

### 2.2 Object path

The server derives the path from authenticated owner and job attempt:

voice/<owner_uuid>/<job_uuid>/<attempt_uuid>.mp3

Requirements:
- all path segments generated/validated by the server;
- no client-provided path, filename or bucket;
- one attempt gets one immutable object key;
- retry gets a new attempt key;
- no overwrite by default;
- path never contains learner email, lesson title, prompt text or other personal content;
- object metadata includes content type, byte length, digest, created time and expiry.

A stable object key per attempt makes retries observable and prevents a stale worker from overwriting a newer attempt's audio.

### 2.3 Job result metadata

The job JSONB result should contain only:

~~~json
{
  "audio": {
    "bucket": "mindloom-voice-audio",
    "object_path": "voice/<owner>/<job>/<attempt>.mp3",
    "content_type": "audio/mpeg",
    "size_bytes": 123456,
    "sha256": "hex-digest",
    "expires_at": "timestamp"
  },
  "provider": {
    "id": "provider-id",
    "model_revision": "immutable-revision",
    "locale": "bn-BD"
  },
  "alignment": {
    "status": "partial",
    "normalizer_version": "v1",
    "timebase": "seconds",
    "words": []
  }
}
~~~

This is illustrative, not an approved public schema. Never persist a signed URL in result JSONB; generate it on demand.

---

## 3. Upload and completion transaction

Object storage and Postgres are separate systems; the upload and job completion cannot be assumed to be one atomic transaction.

Proposed sequence:

1. Worker holds the current job lease and attempt token.
2. Worker writes bounded audio to a temporary local file.
3. Worker verifies final size, media format and SHA-256.
4. Worker uploads to a private object path unique to this attempt, with overwrite disabled.
5. Worker verifies upload success and, where supported, checks object metadata/size.
6. Worker updates the job row to completed only if the lease token and attempt still match.
7. If the conditional DB update fails because the worker is stale, the worker must not publish the result; the object becomes an orphan candidate for cleanup.
8. Only after DB completion is committed can the API issue a URL.

### 3.1 Failure matrix

| Failure point | Required recovery |
|---|---|
| Worker crashes before upload | Lease expires; next attempt regenerates |
| Upload fails midway | Temporary/object state is discarded or verified before retry |
| Upload succeeds, DB completion fails | Keep object as orphan candidate; retry completion only if lease remains current; otherwise cleanup |
| DB completion succeeds, URL signing fails | Keep job completed; learner can retry status request to get a fresh URL |
| URL issued, browser never plays | Object remains until normal expiry cleanup |
| Signed URL leaks | It remains usable until expiry or object deletion; never log it |
| Job expires before object cleanup | Cleanup state remains discoverable; do not silently lose object path |
| Object deletion succeeds, DB cleanup fails | Retry deletion idempotently; then mark cleanup complete |
| DB row deleted before object deletion | Avoid this order; it loses the canonical object path |

### 3.2 Cleanup state

A job must not be hard-deleted before its media object is removed or the cleanup responsibility is transferred to a durable cleanup record.

Candidate lifecycle:
- completed + object_path + expires_at;
- expired_pending_cleanup;
- cleanup_in_progress;
- cleaned.

The cleanup operation must be idempotent. If object deletion returns “not found,” treat it as already deleted only after verifying the object path is within the server-controlled bucket/prefix.

Do not delete a job with a valid processing lease. Do not delete an object referenced by the current attempt.

### 3.3 Reconciliation

A periodic or request-triggered reconciler should find:
- expired completed jobs whose objects still exist;
- object paths with no corresponding job/attempt;
- completed jobs whose object is missing;
- objects with a digest/size mismatch;
- stale cleanup attempts.

Because the live project is not connected for inspection, no existing Storage cleanup mechanism is assumed. The implementation must select one only after Cron/plan/security checks. A bounded opportunistic cleanup on job creation/poll can be a first best-effort mechanism, but it cannot guarantee cleanup when no requests arrive.

---

## 4. Download authorization choices

### 4.1 Option A — signed URL after API ownership check

Flow:
1. learner calls GET job status with Supabase access token;
2. API authenticates user;
3. API queries job with id + user_id + expires_at;
4. API confirms status=completed and verifies result object path;
5. API creates a short-lived signed URL from the private bucket;
6. API returns signed URL plus alignment metadata;
7. browser uses the URL as the audio source.

Security:
- signed URL is a bearer credential;
- do not put it in logs, analytics, error reports, persistent local storage or lesson history;
- use short expiry;
- URL should be created only after owner check;
- a signed URL cannot be individually revoked; deleting/moving the object or rotating the signing key invalidates it;
- API response must use private/no-store cache headers.

This is the simplest audio-element playback path and avoids embedding base64 in JSON.

### 4.2 Option B — authenticated download with user JWT and Storage RLS

Flow:
1. API returns object path only after job owner check;
2. browser uses its own Supabase session to call private-bucket download;
3. Storage RLS allows read only when the first path segment equals auth.uid() and bucket ID matches.

Advantages:
- no signed URL bearer token in the response;
- Storage checks the user's JWT and RLS on each download;
- private object is not publicly accessible.

Limitations:
- SDK download commonly returns a Blob and buffers the object in browser memory;
- native audio element cannot generally attach a custom Authorization header to its source;
- direct streaming may require signed URLs or an authenticated proxy.

### 4.3 Option C — API proxy/stream

The API verifies the user and streams the private object. This avoids exposing a signed URL but:
- increases Render egress and connection time;
- holds an API request open;
- needs correct streaming cancellation and range handling;
- can consume the constrained free instance for the full playback download.

Do not choose this unless signed URL exposure is unacceptable and measured API capacity supports it.

### 4.4 Recommendation

Prototype Option A first with:
- private bucket;
- short signed URL lifetime;
- owner verification on every URL issuance;
- no URL persistence/logging;
- no-store API response;
- object expiry and cleanup tests.

If security review rejects bearer URLs, evaluate Option B with RLS and browser SDK download. Avoid Option C as the default on a constrained free API.

---

## 5. Storage quotas and transfer limits

Current official Supabase pricing/docs indicate:
- Free Storage quota: 1 GB;
- Free global file-size maximum: 50 MB;
- standard upload is recommended up to 6 MB; larger uploads should use resumable uploads;
- Free bandwidth is 5 GB cached + 5 GB uncached across database, Storage and Functions.

The current API audio cap is 10 MiB, so a valid file may exceed the 6 MB standard-upload recommendation but remains below the Free 50 MB global maximum. A robust implementation should use resumable upload for outputs above 6 MB or lower the accepted output cap only after actual audio-duration measurements.

Storage is not unlimited just because it is cheaper than JSONB. If every 10 MiB audio file is downloaded once, 500 such downloads consume about 5 GB of uncached egress. Replays and multiple learners/devices add more. Measure actual audio size and playback count.

Do not promise free-tier voice at unlimited usage. The product needs a daily/global generation budget and an audio egress budget.

---

## 6. Storage RLS and service-role boundaries

Supabase Storage policies apply to operations on storage.objects. A private bucket requires policies for authenticated download or signed URL creation. Requests made with a secret/service key bypass RLS.

If the API uploads using service_role:
- path must be derived from authenticated user and server-generated job/attempt IDs;
- API must enforce owner association before upload;
- user cannot choose the object path or overwrite another attempt;
- only server can write/delete job audio;
- browser can read only its own object if using JWT download;
- if signed URL is used, API must check owner before signing.

Do not add a policy such as “authenticated users can select every object in the voice bucket.” The folder owner predicate must be exact and tested.

The current repository tree has no Storage bucket/policy migration. Live Storage policies and default privileges remain UNKNOWN. A future migration must be reviewed against live project state to avoid duplicate or conflicting policies.

---

## 7. Frontend playback contract

The current frontend expects audio_base64 and constructs a data URI/Blob. Replacing this with object storage requires a deliberate client contract:

- completed job response contains audio_url (ephemeral signed URL) or a private object reference;
- word boundaries remain separate JSON metadata;
- client validates MIME type and expiry before creating Audio;
- if URL expires before playback, request a fresh URL from the owner-checked API;
- if playback fails, keep the board and captions available and expose a safe retry;
- do not persist signed URL in lesson history or browser localStorage;
- revoke object URLs created by Blob downloads on pause/cleanup/unmount;
- cancel audio fetch when the user leaves the lesson;
- preserve current speed/caption controls.

Do not combine audio bytes and word boundaries in a single huge JSON response.

---

## 8. Required tests

### 8.1 Security
- User A cannot sign/download User B's object.
- User A cannot choose or overwrite User B's path.
- Anonymous user cannot list/download private audio.
- Signed URL is not issued for queued/processing/failed/expired jobs.
- Signed URL is not stored in DB or logs.
- Expired URL fails after its expiry.
- Deleted/moved object invalidates its URL.
- Service-role path construction is server-only.

### 8.2 Lifecycle
- upload success + DB failure creates a detectable orphan;
- stale worker cannot publish object path;
- DB completion + signed URL failure remains recoverable;
- cleanup is idempotent;
- expired object is deleted even if job cleanup is retried;
- active lease prevents cleanup;
- missing object causes stable job error, not a silent successful playback state.

### 8.3 Performance
- 100 concurrent uploads/downloads with measured p95/p99;
- 1, 5 and 10 MiB output;
- browser memory during download/playback;
- Storage egress per lesson/replay;
- object cleanup latency;
- upload retry and checksum verification;
- resumable upload interruption/restart.

No tests are claimed as run.

---

## 9. Required live read-only inspection before any Storage mutation

The live Supabase project must be inspected for:
- exact project reference and environment;
- plan and current database/storage usage;
- Postgres version;
- existing bucket IDs, visibility and file-size settings;
- storage.objects grants and RLS policies;
- function EXECUTE grants and default privileges;
- Storage CORS configuration;
- current egress and object counts;
- whether a voice/audio bucket already exists under another name;
- any lifecycle/cleanup mechanism;
- any existing signed URL policy or key rotation practice.

No live Supabase connection was available in this research. Therefore no live object, bucket or policy state is claimed.

---

## 10. External references

1. Supabase Storage bucket privacy and access model: https://supabase.com/docs/guides/storage/buckets/fundamentals
2. Supabase Storage RLS/access control and service-key bypass: https://supabase.com/docs/guides/storage/security/access-control
3. Supabase private bucket downloads and signed URLs: https://supabase.com/docs/guides/storage/serving/downloads
4. Supabase signed URL revocation: https://supabase.com/docs/guides/storage/security/signing-keys
5. Supabase file upload size limits: https://supabase.com/docs/guides/storage/uploads/file-limits
6. Supabase standard vs resumable uploads: https://supabase.com/docs/guides/storage/uploads/standard-uploads
7. Supabase Storage pricing/quota: https://supabase.com/docs/guides/storage/pricing
8. Supabase bandwidth/egress: https://supabase.com/docs/guides/storage/serving/bandwidth
9. Supabase Free plan: https://supabase.com/pricing

All quota values and feature behavior must be rechecked against the actual live project before implementation.

---

## 11. Evidence status

| Item | Status |
|---|---|
| No Storage migration/bucket file in repository tree | CONFIRMED by recursive tree inspection |
| Audio currently base64 in JSONB result | CONFIRMED in API + migration |
| Private bucket/signed URL capability | CONFIRMED by official docs |
| Supabase Free 1 GB Storage / 5+5 GB bandwidth | CONFIRMED by current official docs |
| 10 MiB current API cap fits Free 50 MB file-size ceiling | MATHEMATICALLY CONFIRMED; actual project limit UNKNOWN |
| Standard upload recommendation up to 6 MB | CONFIRMED by official docs |
| Actual project buckets, policies, CORS, usage | UNKNOWN |
| Signed URL Option A | PROPOSED |
| Authenticated RLS download Option B | PROPOSED |
| API streaming Option C | PROPOSED |
| Storage migration/tests | NONE |
| Production audio path change | NONE |

**Final status: IN_RESEARCH / DRAFT.** This document proposes a private audio-asset lifecycle and does not authorize creating or changing Storage resources.

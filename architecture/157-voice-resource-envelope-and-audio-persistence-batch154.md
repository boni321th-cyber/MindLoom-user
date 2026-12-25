# 157 — Voice Worker Resource Envelope, Audio Persistence & Concurrency Safety (Batch 154)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 154 — voice execution resource containment and audio result storage  
**Document ID:** MINDLOOM-VOICE-RESOURCE-ENVELOPE-157  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded resource and storage audit; no implementation  
**Parents:** 154–156; 07 Capability Runtime Architecture; 12 Subsystem Runtime Audit; 37 Lesson Persistence Failure & Idempotency  
**Application baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No code, SQL, bucket, Storage policy, Render resource, dependency, test, merge or deployment changed.

---

## 0. Executive decision

The current voice path has four independent resource risks that must be corrected before a durable job claim is meaningful:

1. **Audio size is checked after allocation.** The API reads the complete file into memory, then checks the 10 MiB cap, then base64-encodes it. The limit does not prevent the read allocation or the later copies.
2. **The full base64 audio is stored inside Postgres JSONB.** A 10 MiB audio file expands to approximately 13.33 MiB of base64 before JSON and database overhead. The completed job row stores that payload in result JSONB; polling fetches it back and the API serializes it again. This is poor use of a 500 MB Free database and increases API memory, database storage and egress.
3. **There is no explicit global voice concurrency admission.** The per-user request rate limit allows requests over time; it does not cap simultaneous jobs across users. Each request can schedule another synthesis task. Piper has a process-wide lock, but waiting threads can accumulate; Edge-TTS and other providers can run concurrently.
4. **Voice cache and model memory are not bounded by a lifecycle policy.** Per-text locks are retained in a dictionary, audio/cache artifacts are not subject to a total-byte/TTL cleanup in the inspected VoiceEngine, and Piper can hold chunks/encoded output in memory before writing the final file.

**Decision:** Before expanding voice throughput, implement a measured resource envelope: admission control, bounded synthesis concurrency, bounded memory/output, cache quotas, safe process timeout, and a separate audio-storage contract. Do not raise quotas or add more parallelism before this work.

---

## 1. Source evidence — exact current resource path

### 1.1 Request and job limits

The API request model accepts voice text up to 12,000 characters. The API constant _MAX_VOICE_AUDIO_BYTES is 10 * 1024 * 1024.

The async create route:
1. authenticates and rate-limits the user;
2. prunes expired job rows;
3. inserts a queued row;
4. schedules _run_voice_job through BackgroundTasks.

There is no application-level per-user active-job limit or global active-job semaphore/slot in the inspected route.

### 1.2 Post-generation allocation sequence

_voice_result_payload():
1. calls audio_path.read_bytes() to allocate the entire output file in memory;
2. checks whether the byte array is empty or larger than 10 MiB;
3. builds word-boundary metadata;
4. calls base64.b64encode(audio_bytes).decode("ascii").

For async jobs, _run_voice_job() then passes this result dictionary to _update_voice_job(). _sb_request() serializes the entire JSON payload again and sends it to Supabase PostgREST. The database stores the result in a JSONB column. Later, _get_voice_job() selects result for the authenticated owner; the API returns the entire result in a JSONResponse.

The current result is not just a short metadata object. It embeds the audio bytes as base64.

### 1.3 Payload amplification arithmetic

Base64 output length is:

4 × ceil(raw_bytes / 3)

For the current 10 MiB cap:
- raw audio: 10,485,760 bytes;
- base64: 13,981,016 ASCII characters/bytes, before JSON field names and other metadata;
- additional copies can exist during Python serialization, HTTP transport, JSONB storage, response parsing and browser decode.

This is a lower-bound payload calculation, not a measured Python peak-memory profile. The exact peak depends on object lifetimes and runtime implementation.

At the 500 MB Supabase Free database quota, roughly 37 maximum-sized base64 results would equal 500 MiB before JSONB overhead, other tables, indexes, TOAST storage, WAL and existing project data, if compression is ignored. Base64 audio is already encoded and is not expected to compress like plain text. This is a worst-case capacity illustration, not a prediction of normal average lesson size.

### 1.4 Why post-allocation checks are not a resource boundary

The current 10 MiB test rejects an oversized artifact only after:
- synthesis has already allocated its working memory;
- the output file has already been written;
- read_bytes() has allocated the full file.

A hostile/buggy provider or unusually long narration can consume resources before the cap is enforced. A safe design must constrain output generation and storage as early as possible, then verify actual size before loading the whole file.

---

## 2. Audio persistence decision

### 2.1 Current design: audio inside JSONB

Advantages:
- one job row contains status and result;
- no separate object-storage lifecycle;
- simple authenticated job query.

Disadvantages:
- large JSONB rows;
- base64 expansion;
- repeated JSON serialization and parsing;
- database size/TOAST/WAL pressure;
- every completed-job poll retrieves audio bytes;
- poor separation between job metadata and binary media;
- large memory spikes in API and worker.

This design should not be retained as the long-term production audio store.

### 2.2 Candidate: private Supabase Storage bucket

Supabase Free currently includes 1 GB Storage and a 50 MB global file-size ceiling. The existing 10 MiB audio cap fits the file-size ceiling, but standard uploads are recommended for files up to 6 MB; larger files should use resumable uploads for reliability.

A private bucket can store audio separately while the job JSONB stores only:
- object path;
- content type;
- byte length;
- audio digest;
- provider/model metadata;
- alignment metadata;
- expiry timestamp.

The API can return a short-lived signed URL after it has authenticated the learner and verified the job owner. Private bucket access is governed by Storage RLS; signed URLs are bearer-like and remain usable until expiry. Individual signed URLs cannot be revoked; deleting or moving the underlying object invalidates the URL.

### 2.3 Storage security requirements

If Storage is selected:
- bucket must be private, never public;
- object path must be server-derived, e.g. voice/<user_id>/<job_id>/<attempt_id>.mp3;
- never accept an arbitrary bucket/path from the client;
- never expose service-role keys;
- server must verify owner and current job state before signing a URL;
- Storage policies must restrict user reads to their own object prefix;
- service-role upload bypasses RLS, so the server must enforce ownership itself;
- signed URL lifetime should be short and aligned to lesson playback/retry needs;
- signed URL must not be written to logs or persistent job result;
- audio digest and content length must be checked before marking the job complete.

A private signed URL is not a replacement for owner verification. It is a temporary bearer credential.

### 2.4 Cleanup is part of the design

Moving audio to Storage creates a second lifecycle. Deleting the job row does not automatically delete the object.

The system needs:
- explicit expires_at on the job and object metadata;
- cleanup that removes expired audio objects and then the corresponding job row;
- safe retry if object deletion succeeds but DB deletion fails, or vice versa;
- protection against deleting an object for a currently leased job;
- bounded batch cleanup;
- an observable count/age of orphan objects and expired rows.

Do not assume an object lifecycle policy exists or is enabled in the live project. Verify actual bucket configuration and policy read-only before choosing this path.

### 2.5 Alternative: keep audio in the API process and stream it

A streaming endpoint could avoid JSON/base64 expansion, but it still requires:
- a durable source file/object;
- an API process alive for the duration of the transfer;
- correct owner checks;
- Range support or explicit no-range behavior;
- safe cache headers;
- no dependence on ephemeral Render disk across restarts.

Streaming from the current ephemeral cache is not durable. Streaming from private Supabase Storage can be considered after the storage contract is verified.

---

## 3. Global concurrency and admission control

### 3.1 Request quota is not concurrency

A 30/minute per-user generation quota does not stop:
- 30 jobs being created rapidly;
- multiple users creating jobs at the same time;
- many jobs waiting for Piper's single lock;
- many Edge-TTS threads running in parallel;
- memory spikes from simultaneous audio serialization.

The current API has no explicit global active voice job ceiling in the inspected route.

### 3.2 Required resource budgets

Define independent budgets:

| Budget | What it protects | Enforcement location |
|---|---|---|
| Per-user active jobs | One learner monopolizing synthesis | Atomic DB admission/lease |
| Global active synthesis slots | Render memory/CPU/thread capacity | Shared DB slot lease plus local semaphore |
| Provider concurrency | Remote provider throttling | Provider adapter |
| Maximum input text | Synthesis work and output length | Pydantic request model |
| Maximum output duration | Audio size and user wait | Provider/decoder and post-check |
| Maximum output bytes | Disk, memory, storage, response | Streaming writer + final verification |
| Cache total bytes | Ephemeral disk | Cache manager |
| Cache entry count | File/metadata growth | Cache manager |
| Per-user daily generation | Cost/abuse | Existing rate-limit store |
| Global request admission | Shared service/database overload | Shared rate-limit/admission store |

A process-local asyncio/threading semaphore alone is insufficient across multiple API instances. It is useful as a local safety ceiling but must be paired with shared lease/slot accounting if the deployment can scale beyond one process.

### 3.3 Slot lease model

Candidate slot table or equivalent atomic RPC:
- fixed number of global slots, chosen only after benchmark;
- slot ID;
- job ID;
- attempt/lease token;
- owner process identity;
- lease expiry;
- heartbeat timestamp.

A worker must claim a slot and job lease atomically. If it cannot claim both, it does not start synthesis. On completion/failure, it releases the slot conditionally using the same lease token. A stale worker cannot release a slot now owned by another attempt.

For a single-instance Render Free deployment, a local semaphore may reduce overhead, but shared database admission remains the correctness boundary if a second instance is ever introduced.

### 3.4 Queue fairness

A single FIFO global queue can let one user occupy every slot. The claim policy should enforce:
- max active jobs per user;
- bounded global active jobs;
- fair ordering across users;
- no starvation of older queued jobs;
- retry backoff for repeated failures;
- no immediate infinite retry for a permanent provider error.

Do not invent a sophisticated scheduler before measuring. A simple per-user cap plus oldest-eligible-job order is an acceptable first prototype.

---

## 4. VoiceEngine memory, disk and thread findings

### 4.1 Piper short-text path

For short Bengali text, generate_voice_with_alignment() directly calls _generate_piper_with_alignment(). This branch does not use the thread.join timeout used by the Edge-TTS path.

The Piper path:
- loads the model if needed;
- downloads model and config from mutable Hugging Face main URLs when absent;
- materializes chunks = list(voice.synthesize(...));
- accumulates encoded MP3 parts in a list;
- joins all encoded parts into a new bytes object;
- writes the completed artifact to the cache directory.

This can hold multiple representations of the same audio in memory. There is no enforced wall-clock timeout around model loading/inference in this branch.

### 4.2 Piper long-text path

The chunked Piper path bounds input chunk length but still accumulates final encoded audio in a bytearray before writing it. Chunking reduces per-inference working set; it does not make final output memory constant.

### 4.3 Edge-TTS path

The Edge-TTS path runs a daemon thread and joins with a configured timeout. When it times out, the caller returns but the daemon thread may continue. The timeout event only helps temporary-file cleanup after the worker eventually exits. It does not stop network/provider work.

A retry can overlap the old thread unless there is an explicit active-attempt guard or hard process/provider cancellation.

### 4.4 Cache and lock retention

- _key_locks retains one lock per unique cache key; no eviction is present in the inspected class.
- Audio and metadata files are written into cache_dir.
- No total-byte, entry-count, TTL or LRU cleanup policy is present in the inspected VoiceEngine.
- Render Free filesystem is ephemeral, but ephemeral does not mean bounded: it can still fill during the life of a process.

Required:
- cache index with byte count and last access;
- max total bytes and max entries;
- TTL and bounded cleanup;
- safe lock lifecycle;
- in-progress file suffix and atomic rename;
- no cache hit until file and metadata digest validate;
- model files counted separately from generated audio;
- temp directory cleanup on all normal and error paths;
- bounded per-process synthesis concurrency.

### 4.5 Timeout hierarchy

Use different timeouts for:
1. model download;
2. model load;
3. provider request;
4. each chunk;
5. full job;
6. DB/storage commit;
7. client polling deadline.

A job lease expiry is not a hard timeout. A Python thread join timeout is not cancellation. For non-cooperative CPU/native work, use a killable process boundary with memory/time limits or explicitly disable that provider path on the constrained host.

---

## 5. Proposed resource-safe result contract

The completed job result should contain metadata, not base64 audio:

~~~json
{
  "status": "completed",
  "audio": {
    "storage": "supabase_private",
    "object_path": "voice/<owner>/<job>/<attempt>.mp3",
    "content_type": "audio/mpeg",
    "size_bytes": 123456,
    "sha256": "hex-digest",
    "expires_at": "timestamp"
  },
  "alignment": {
    "status": "partial",
    "provider": "provider-id",
    "model_revision": "immutable-revision",
    "normalizer_version": "v1",
    "words": []
  }
}
~~~

This is an illustrative target shape, not an approved public API schema. The signed URL should be generated on demand after owner verification, not stored in the JSONB result.

The audio response must:
- have an explicit content type;
- use private/no-store semantics for signed API responses;
- validate object size and digest;
- avoid logging the signed URL;
- expire consistently with job retention;
- fall back to text-only lesson if storage upload or retrieval fails.

---

## 6. Required benchmark before choosing limits

Use representative Bangla and English lessons:
- short: 100–300 characters;
- medium: 1,000–3,000 characters;
- maximum request: 12,000 characters;
- mixed language and symbol-heavy text;
- repeated identical text (cache hit);
- unique text (cache miss).

Measure for each provider:
- model cold-start time;
- warm synthesis time;
- CPU seconds;
- peak RSS;
- peak temporary disk bytes;
- final audio bytes;
- boundary count and alignment completeness;
- cache hit ratio;
- per-job threads/processes;
- provider errors and timeout rate.

Run at concurrency 1, 2, 3, 5 and 10 in a local environment approximating the actual Render Free 0.1 CPU / 512 MB memory profile. A faster developer laptop result is not production evidence.

Acceptance:
- no OOM at the selected concurrency;
- no unbounded cache/lock growth;
- maximum output enforced before large memory allocation;
- Piper model load and inference bounded or disabled;
- stale workers cannot publish;
- database stores only metadata, not audio base64;
- Storage object cleanup is tested;
- egress and storage remain within explicit Free quotas.

Do not choose concurrency 5 because it “sounds reasonable.” Choose it only if the 95th/99th percentile resource profile and safety margin support it.

---

## 7. Ordered implementation dependencies

Research batches 151–155 are documents only. The unified implementation sequence is defined in document 154 and is repeated here for the resource-related portion:

### Batch 158 — Bounded audio output and private persistence
- measure current audio output distribution;
- move size enforcement into bounded file writing;
- remove base64 from JSONB result;
- design private audio object path + owner-checked download contract;
- add object cleanup and owner-policy tests after live Storage inspection.

### Batch 159 — Worker resource and concurrency containment
- per-user active-job cap and global slot lease;
- local semaphore as secondary guard;
- hard provider/model timeout;
- killable process for non-cooperative Piper if required;
- bounded cache bytes/entries/TTL and key-lock lifecycle;
- atomic cache write and digest validation.

### Batch 160 — Model and normalization integrity
- immutable model/config revisions and SHA-256;
- locale-aware normalization;
- separate spoken text from board source.

### Batch 161 — Teaching-event alignment
- semantic board events;
- Bangla grapheme-safe reveal;
- provider alignment quality states and gold corpus.

### Batch 162 — Capability route and release proof
- full API-to-UI execution path and independent oracle.

### Batch 163 — Learner model evaluation
- BKT/FSRS calibration, consent and retention.

Do not start a later batch until its prerequisites and exit criteria in document 154 pass. These are proposed implementation batches, not completed work.
---

## 8. Explicit non-decisions

- No decision to create a Storage bucket or change Storage policies.
- No decision to store audio in a public bucket.
- No decision to increase the 10 MiB cap.
- No decision to raise generation rate limits.
- No decision to set a global concurrency number.
- No decision to enable a Render worker or paid resource.
- No decision to add Redis, Celery, pgmq, Cron or pg_net.
- No decision to enable a Supabase Storage lifecycle policy.
- No live database or Storage inspection is claimed.
- No application code, tests, migrations or deployment changed.

---

## 9. External technical references

1. Render Free plan: 0.1 CPU / 512 MB, ephemeral filesystem, 750 instance hours, restarts and no persistent disk: https://render.com/docs/free
2. Render compute plans: https://render.com/docs/compute-plans
3. Supabase Free plan: 500 MB database, 1 GB Storage, 5 GB egress and no automatic backups: https://supabase.com/pricing
4. Supabase Storage file-size limit: Free global maximum 50 MB: https://supabase.com/docs/guides/storage/uploads/file-limits
5. Supabase Storage standard vs resumable uploads: standard recommended up to 6 MB: https://supabase.com/docs/guides/storage/uploads/standard-uploads
6. Supabase private buckets and signed URLs: https://supabase.com/docs/guides/storage/serving/downloads
7. Supabase Storage RLS and service-key bypass: https://supabase.com/docs/guides/storage/security/access-control
8. Supabase Storage signed URL revocation: https://supabase.com/docs/guides/storage/security/signing-keys
9. Supabase Storage bandwidth/egress: https://supabase.com/docs/guides/storage/serving/bandwidth

The actual project plan, bucket settings, RLS policies, storage usage and egress must be verified in the connected Supabase project before selecting the storage design.

---

## 10. Evidence status

| Finding | Status |
|---|---|
| Voice request max 12,000 chars | CONFIRMED in API model |
| Audio cap 10 MiB | CONFIRMED in API |
| Size checked after read_bytes() | CONFIRMED in API |
| Base64 stored in JSONB result | CONFIRMED in API + migration |
| Base64 size amplification | MATHEMATICALLY CONFIRMED |
| No explicit global active-job cap | NOT FOUND in inspected API path |
| No explicit per-user active-job cap | NOT FOUND in inspected API path |
| Piper short-text path bypasses thread timeout | CONFIRMED in source |
| Piper list/bytes accumulation | CONFIRMED in source |
| Edge-TTS thread can outlive join timeout | CONFIRMED in source |
| Per-key lock dictionary has no eviction | CONFIRMED in source |
| Cache has no total-byte/TTL policy in VoiceEngine | NOT FOUND in inspected class |
| Supabase Storage private signed URL capability | CONFIRMED by official docs |
| Supabase Storage live bucket/policy state | UNKNOWN |
| Render Free resource limits | CONFIRMED by official docs |
| Actual peak RSS/CPU/audio size | NOT MEASURED |
| Worker concurrency safe value | UNKNOWN |
| Implementation/tests/migrations | NONE |

**Final status: IN_RESEARCH / DRAFT.** The current voice pipeline must not increase parallelism until resource limits and audio persistence are corrected and measured.

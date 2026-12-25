# 107 — Piper Model Supply-Chain, Cache Integrity & Voice Resource Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 104  
**Document ID:** MINDLOOM-PIPER-SUPPLY-CHAIN-107  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-level model/cache audit; no downloads or runtime benchmarks performed  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** Piper model/config download integrity, mutable revision, URL policy, cache invalidation, cache/lock growth, synthesis memory copies and model lifecycle under the free-tier memory envelope.  
**Change type:** Documentation only. No code, model download, dependency, test, database, merge or deployment changed.

---

## 0. Executive finding

The current Piper adapter has useful safeguards:
- downloads are lazy;
- model and config are written in 1 MiB chunks;
- each asset is capped at 200 MiB;
- downloads use a temporary .part file and atomic os.replace;
- one in-process lock serializes Piper model initialization;
- Piper model is cached in the VoiceEngine instance.

But the model supply-chain and cache contract is not reproducible yet:
1. default Hugging Face URLs use the mutable main branch;
2. model/config URLs can be overridden by environment variables;
3. there is no pinned commit revision or SHA-256 verification;
4. an existing file is accepted if it is merely larger than 1 KiB;
5. model cache identity uses a fixed string label rather than actual model/config digests;
6. model and config are independently downloaded and may not be a verified matching pair;
7. each asset can be up to 200 MiB, without one combined model bundle limit;
8. /tmp/mindloom-audio is ephemeral on Render and is lost after process/container restart;
9. generated audio cache files and the lock-key map have no TTL/size/count eviction;
10. Piper synthesis materializes all audio chunks and joined MP3 output in memory before API-level size validation.

This is a supply-chain integrity, cache correctness and resource-control issue. No model was downloaded or inspected in this audit.

---

## 1. Exact source behavior

### 1.1 Model source and URL

Source: src/engines/voice_engine.py, _load_piper_voice.

Default assets:
- model: Hugging Face rhasspy/piper-voices, path bn/bn_BD/google/medium/bn_BD-google-medium.onnx;
- config: matching .onnx.json file;
- URL revision is resolve/main.

Environment overrides:
- PIPER_MODEL_URL;
- PIPER_CONFIG_URL.

The source uses urllib.request.urlopen with a 60-second timeout and User-Agent MindLoom/1.0.

### 1.2 Download limits and file handling

- Each asset is downloaded in 1 MiB chunks.
- Per-file maximum is 200 MiB.
- Less than 1 KiB is rejected as empty.
- Temporary path uses destination suffix + .part.
- Atomic os.replace publishes the downloaded file.
- Existing asset is reused when file exists and size >1 KiB.

Positive: no full-response bytes object is created during model download; it streams to disk.

Gaps:
- no expected SHA-256;
- no pinned immutable model repository commit;
- no expected Content-Length/ETag record;
- no URL scheme/host/redirect allowlist;
- no model/config bundle digest;
- no validation of an existing cache file beyond size;
- no aggregate size cap across both assets;
- no signed manifest or provenance record.

### 1.3 Model cache identity

Piper audio cache key includes:
- normalized source text;
- fixed label piper-bn_BD-google-medium-v1;
- speaker ID;
- length_scale.

It does not include:
- actual model file digest;
- config file digest;
- Piper package version;
- phoneme/alignment engine version;
- LAME encoder version;
- audio format/bitrate configuration version.

If the environment URL changes to a different model while the fixed label remains unchanged, old audio cache entries may be reused under a new model configuration. This is a cache correctness defect.

### 1.4 Cache and lock lifecycle

- API constructs VoiceEngine with cache_dir default /tmp/mindloom-audio.
- The lock-key map is unbounded.
- generated MP3/WAV and JSON metadata files have no TTL/size/count eviction.
- model cache is not persistent across Render restarts.
- there is no startup cache index/cleanup policy.
- there is no disk quota or maximum cache directory size.

A high variety of unique lesson narrations can create unbounded file and lock-key growth until the ephemeral filesystem is exhausted. Restart clears ephemeral files but causes model re-download and cold start.

---

## 2. Synthesis memory amplification

### 2.1 Piper path

The Piper adapter:
1. calls list(voice.synthesize(...)) to materialize all sentence audio chunks;
2. converts each PCM chunk to MP3 encoder output;
3. appends encoded parts to mp3_parts;
4. joins all parts into one audio bytes object;
5. writes the final bytes to a temporary file;
6. atomically replaces the cache target.

Peak memory may contain:
- all PCM chunks;
- a list of MP3 encoded fragments;
- the joined MP3 bytes;
- Python object/list overhead;
- native Piper model and inference buffers.

This can multiply memory usage relative to the final audio size.

### 2.2 API response path

The API checks raw audio size after provider generation. If raw audio is <=10 MiB, it is base64-encoded into JSON. Base64 alone adds approximately one-third to the binary size, before Python strings, JSON serialization and framework/network copies.

The current check is a final response gate, not a pre-generation budget.

### 2.3 Required resource policy

- bound narration characters and chunk count before synthesis;
- define maximum expected audio duration and byte budget;
- encode/stream incrementally to a bounded temporary artifact;
- stop synthesis when the byte/duration budget is exceeded where provider allows;
- avoid list+join of all PCM/MP3 fragments;
- store an artifact reference rather than base64 JSON;
- benchmark native model resident memory plus inference peak on the exact target image;
- cap simultaneous Piper jobs to measured worker capacity.

No numeric memory budget is assigned here.

---

## 3. Supply-chain integrity requirements

### 3.1 Immutable revision

Hugging Face's official download documentation supports pinning a repository to a specific full commit hash using the revision parameter. Its default behavior downloads the latest main revision when no revision is specified.

Reference:
- https://huggingface.co/docs/huggingface_hub/guides/download
- https://huggingface.co/docs/huggingface_hub/package_reference/file_download

Recommendation:
- resolve and approve one immutable full commit hash for the model repository;
- pin model and config to the same revision;
- store the resolved revision in a reviewed model manifest;
- never use a mutable branch name in production defaults.

### 3.2 Integrity manifest

A reviewed model manifest should contain:
- model_id;
- repository_id;
- immutable revision;
- model filename;
- config filename;
- expected model SHA-256;
- expected config SHA-256;
- expected maximum size for each;
- combined bundle size;
- model architecture/phonemizer metadata;
- supported language/locale;
- model license and source provenance;
- approval date and reviewer;
- Piper runtime version compatibility.

Verify SHA-256 after download and before model load. If a cached file's digest does not match, quarantine/delete it and fail closed.

### 3.3 URL policy

The application should not accept arbitrary remote model URLs from user input. Environment overrides are operator-controlled, but production should still:
- allow only HTTPS;
- allow only the approved Hugging Face repository/CDN redirect hosts;
- validate final URL after redirects;
- reject localhost, private IPs and non-HTTP schemes;
- log the model manifest ID, not sensitive URL credentials;
- require an explicit model-manifest update to change assets.

Avoid turning a configuration variable into an unrestricted server-side fetch surface.

### 3.4 Model/config pairing

Do not independently accept a model and config merely because both files exist. They must share the same approved manifest revision and digest set. A mismatched phoneme dictionary/config can cause incorrect pronunciation or runtime failures.

---

## 4. Cache architecture

### 4.1 Separate caches

Distinguish:
- model cache: immutable, content-addressed, shared by model digest;
- generated audio cache: keyed by model digest + provider/version + voice + text normalization + synthesis settings;
- transient job artifacts: job-scoped, bounded, expires after retention;
- alignment metadata: keyed to the exact audio digest and source-text digest.

### 4.2 Cache key

Recommended audio cache key inputs:
- normalized narration text digest;
- provider and provider model/version;
- immutable model/config digest;
- speaker/voice ID;
- rate, pitch, volume, length scale;
- phonemizer and pronunciation-map version;
- chunking/normalization policy version;
- encoder version and codec/bitrate;
- alignment algorithm/version.

The cache key must change whenever the actual audio-producing configuration changes.

### 4.3 Eviction and quota

Required:
- max cache bytes;
- max cache files;
- TTL or LRU policy;
- lock-map eviction after no waiters/holders remain;
- startup cleanup of incomplete .part files;
- periodic cleanup of expired artifacts;
- metrics for hit/miss, bytes, evictions, download time and model-load time.

Use atomic manifest/cache metadata writes. A cache file without a valid sidecar/digest must be treated as a miss.

---

## 5. Concurrency and initialization

The current _piper_lock serializes model initialization within one VoiceEngine instance. It does not coordinate multiple processes or Render instances.

Requirements:
- one process-level model load per worker;
- bounded synthesis semaphore;
- no duplicate downloads across concurrent processes sharing a persistent volume unless protected by an inter-process lock;
- atomic file publication;
- child-process memory budget for inference;
- process termination on timeout/cancel;
- no unbounded keyed lock dictionary.

A separate worker service would isolate API resources, but Render Background Worker is paid. A $0 transitional worker inside the web service must remain low-concurrency and be benchmarked against the 512 MiB / 0.1 CPU free web-service envelope.

---

## 6. License and provenance gate

Before pinning the model:
- verify the exact model repository license and terms;
- confirm voice use/redistribution/commercial use permissions;
- record the upstream model card and revision;
- retain attribution/notice obligations;
- do not infer license permissions from the fact that a file is publicly downloadable.

The model manifest must include the reviewed license evidence and a human approval state.

---

## 7. Required tests

### Download integrity
1. Correct pinned model/config hashes accepted.
2. Wrong model hash rejected before PiperVoice.load.
3. Wrong config hash rejected.
4. Mutable main URL rejected by production manifest validation.
5. Redirect to unapproved host rejected.
6. Non-HTTPS URL rejected.
7. Truncated file rejected.
8. Existing cache file with wrong hash is quarantined.
9. Combined asset size above bundle cap rejected.
10. Concurrent initialization does not create partial or mixed model/config state.

### Cache correctness
1. Model digest change invalidates generated audio cache.
2. Piper version change invalidates cache.
3. Pronunciation map change invalidates cache.
4. Encoder/bitrate change invalidates cache.
5. Same configuration produces stable cache key.
6. Expired audio is evicted.
7. Lock map does not grow indefinitely after many unique texts.
8. Incomplete .part files are cleaned after restart.

### Resource/cancellation
1. Max valid narration is measured for peak RSS.
2. Output byte cap stops before oversized final response.
3. Process timeout kills the inference child and confirms exit.
4. Concurrent jobs stay within approved memory/CPU budget.
5. Worker restart recovers queued jobs without corrupting model cache.

---

## 8. Immediate remediation order

1. Pin one approved model/config immutable revision and record exact SHA-256 digests.
2. Remove unrestricted model URL overrides or constrain them to the reviewed manifest.
3. Validate both cached and freshly downloaded files before loading.
4. Include model/config digest and runtime/encoder versions in audio cache identity.
5. Add disk cache quota/TTL and lock-map lifecycle.
6. Bound synthesis chunk count and stream encoded output to disk.
7. Benchmark model resident memory + peak synthesis memory on Render Python 3.12/Linux target.
8. Isolate native inference in a supervised process.
9. Add model license/provenance review.
10. Keep provider fallback and voice job durability as separate contracts.

---

## 9. Readiness state

| Area | State |
|---|---|
| Lazy model download | IMPLEMENTED |
| Chunked disk download | IMPLEMENTED |
| Per-file 200 MiB cap | IMPLEMENTED |
| Atomic file replace | IMPLEMENTED |
| Immutable model revision | NOT IMPLEMENTED |
| SHA-256 model/config verification | NOT IMPLEMENTED |
| URL/redirect allowlist | NOT IMPLEMENTED |
| Model/config paired manifest | NOT IMPLEMENTED |
| Content-addressed audio cache | NOT IMPLEMENTED |
| Cache TTL/size quota | NOT IMPLEMENTED |
| Lock-map eviction | NOT IMPLEMENTED |
| Bounded streaming synthesis | NOT IMPLEMENTED |
| Exact target memory benchmark | UNKNOWN |
| Model license review record | UNKNOWN |

**Final status:** IN_RESEARCH / DRAFT. Existing chunked download and atomic write are useful safeguards, but mutable model URLs, missing digests, cache-key mismatch and unbounded cache lifecycle prevent a reproducible production voice model contract.

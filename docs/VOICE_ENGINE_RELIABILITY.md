# Voice Engine Reliability and Teaching Alignment

**Document type:** Commit-bound implementation snapshot  
**Audited branch:** main  
**Audited commit:** 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Audit date:** 2026-12-25  
**Status:** PARTIAL IMPLEMENTATION — synthesis and source-word alignment exist; durable jobs, resource safety and semantic word-to-board alignment are not proven.

> This snapshot replaces the older Edge-TTS-only and guest/user rate-limit description. It records source behavior, not live provider availability or perceptual voice quality.

## 1. Current provider selection

The VoiceEngine source contains three provider paths:

| Provider path | Selection condition | Output/timing behavior | Important limits |
|---|---|---|---|
| Google Gemini TTS | MINDLOOM_VOICE_PROVIDER=gemini | WAV output; no provider word timestamps are returned by this path | Requires Google Cloud project and enterprise client configuration; may have usage/cost requirements; not assumed free |
| Piper | Bengali language and text length within PIPER_MAX_TEXT_CHARS (default 900), unless Gemini is explicitly selected first | Local Piper model; derives word timing from phoneme alignments when mapping succeeds | Model/config are downloaded from mutable Hugging Face main URLs if absent; no immutable SHA verification; short-text branch has no equivalent hard execution timeout |
| Edge-TTS | Fallback/default path, and long narration where selected | MP3 stream with WordBoundary events | Community client for a consumer endpoint; no contractual SLA, guaranteed free quota or permanent availability |

Long Bengali narration may use chunked Piper for audio while preserving provider-derived alignment where mapping succeeds. Exact selection is controlled by environment and language/length conditions in src/engines/voice_engine.py. Do not infer the selected provider from the lesson language alone; the API records provider/model metadata in the generated result path.

## 2. Authentication and rate limiting

The current API voice routes use _authenticated_voice_user() in api/index.py.

- Synchronous voice generation, async job creation and async status polling all require an authenticated Supabase user in the inspected route.
- No guest voice route was found in this main snapshot.
- All three operations currently use the same user_bucket("voice", user_id) and voice_limits(True).
- Default voice limits are 30 requests per 60 seconds and 300 per day.
- The frontend polls voice-job status every 800 ms, so status polling can consume the same bucket as generation. See architecture/155 for the exact fixed-window analysis and proposed separation.
- Voice quota is not an active-job concurrency limit. The inspected API path has no explicit global active-synthesis cap.

Do not describe the current system as having separate guest/user or create/poll budgets.

## 3. Audio cache and alignment

The engine:
- derives content-addressed keys for provider/model/voice/text settings in several paths;
- caches audio and alignment metadata under the configured cache directory;
- uses temporary files and atomic replacement for selected output paths;
- maps provider word boundaries to original source spans;
- converts Python code-point offsets to browser UTF-16 code-unit offsets at the API boundary;
- marks incomplete mapping rather than fabricating unmatched source spans.

Important gaps:
- _key_locks retains per-key locks without a bounded eviction policy;
- no total cache-byte, entry-count or TTL cleanup policy is present in the inspected VoiceEngine;
- the Piper model/config URLs resolve from mutable main and no expected SHA-256 is verified;
- Gemini TTS has no word timestamps in the current adapter;
- prepare_text() globally expands symbols into Bangla speech words without a segment-specific locale rule set;
- the same narration source may be transformed before synthesis, so source-to-speech mapping must remain explicit.

The API's audio-size limit is checked after read_bytes(), and async job results currently store audio_base64 in JSONB. This creates avoidable memory/database amplification. See architecture/157–158.

## 4. Timeout and job reliability

The API creates a voice_generation_jobs row and schedules _run_voice_job through FastAPI/Starlette BackgroundTasks.

- The job row persists status/result/error and owner/expiry metadata.
- BackgroundTasks is in-process execution, not a durable independent worker.
- The Edge-TTS aligned path uses a daemon thread and join timeout; timing out the caller does not terminate the underlying thread.
- The short Bengali Piper path directly invokes local synthesis and does not use the same thread-join timeout.
- No lease claim, heartbeat, attempt counter, stale-worker fencing or crash-recovery consumer is present in the inspected job path.
- No explicit global active-job limit is present.

A persisted job row is useful state, but it does not guarantee that synthesis continues after an API process exits. See architecture/154 and architecture/156.

## 5. Teaching timeline and board alignment

The current frontend has:
- a structured lesson sequence with write/pronounce/explain fields;
- a timeline builder;
- provider/source word-boundary indexing;
- synthetic Node tests for unit-level reveal start, partial alignment and captions;
- a browser E2E test with mocked lesson API/audio.

The current behavior does not prove exact word-to-grapheme synchronization:
- pronunciation and explanation are combined into a segment for a sequence unit;
- the board unit begins at the first matched word boundary;
- character reveal is then proportional over the segment's overall timing range;
- there is no verified mapping from each spoken word to a specific Bangla grapheme, formula token or semantic board operation.

Tests prove the implemented synthetic unit-level behavior, not natural-provider timing accuracy or human-rated teaching quality. See architecture/154 for the full distinction and proposed teaching-event contract.

## 6. Reliability contract

- Lesson text must remain usable if audio generation fails.
- Do not show a false “word synchronized” state when alignment is partial or unavailable.
- Do not retry a provider request in a tight loop.
- Respect provider and API retry delays.
- Keep provider secrets and raw exception details server-side.
- Do not assume community Edge-TTS is a contractual production service.
- Do not claim a job is durable solely because it has a database row.
- Do not raise voice quotas before active-job and resource limits exist.
- Preserve a text-only fallback and user-controlled replay.

## 7. Required next tests

1. Separate generation and polling rate-limit buckets; prove a pending job can be polled for its full deadline.
2. Add bounded exponential backoff, jitter, Retry-After handling and abort cleanup.
3. Test job crash/reclaim/fencing after API restart.
4. Test provider timeout with a provider that never returns; prove work is actually bounded or terminated.
5. Test unique-text cache/lock growth and total disk usage.
6. Verify immutable model revision and SHA-256 before loading Piper assets.
7. Test language-aware symbol normalization for English, Bangla and mixed-language units.
8. Test Bangla grapheme-safe reveal and per-word-to-board-event mapping with human-labelled reference audio.
9. Measure cold/warm CPU, RSS, output size and latency on the actual deployment class.
10. Verify private audio storage/ownership/cleanup before removing base64 from the API.

## 8. Source references

- api/index.py
- src/api_rate_limit.py
- src/engines/voice_engine.py
- app/page.tsx
- app/lesson-audio.mjs
- app/tests/lesson-audio.test.mjs
- app/tests/e2e/lesson-playback.spec.ts
- tests/test_voice_alignment.py
- tests/test_voice_engine_reliability.py
- tests/test_voice_job_api.py
- architecture/154–158

**Final status:** multiple synthesis providers and source-word alignment are implemented. Production voice reliability, free quota, durable job execution, bounded resource use and exact word-to-board synchronization remain unverified or incomplete.


## 6. Word alignment and Bangla board-safety audit (2026-12-25)

The current implementation already has Edge TTS word-boundary events, Piper phoneme/sample alignment, source-span mapping, Python-to-browser UTF-16 offset conversion, exact/estimated boundary merging and word-timed captions. This is real word-level audio alignment; it should not be described as absent.

Remaining source-confirmed gaps:
- VoiceEngine._normalise_word removes characters outside Python \w after NFKC. This strips Bengali combining marks/virama and can collapse distinct words such as কি, কে, কা and কী to the same normalized key.
- app/lesson-audio.mjs revealedBoardByStep uses JavaScript String.length and String.slice for progressive board reveal. These count UTF-16 code units, not grapheme clusters, and can expose incomplete Bangla conjuncts/marks.
- buildTeachingTimeline joins each unit's pronounce and explain into one audio segment. The board write string is revealed proportionally across the combined segment, not mapped to individual spoken words or semantic write fragments.
- VoiceEngine.prepare_text expands symbols into Bengali words without a language parameter. English Edge/Gemini narration can therefore contain Bengali symbol names.
- Short Bengali Piper synthesis receives original source text while Edge/Gemini paths receive normalized text; symbol pronunciation can vary by provider/length.
- The UI chooses one voice language for the whole narration based on whether any Bangla character occurs; mixed-language lessons do not switch voice per segment.
- If voice is unavailable, the current board fallback displays all write units immediately rather than preserving progressive text-only pacing.

Provider word boundaries and source spans remain useful and should be preserved. Do not rewrite the player. The next work is grapheme-safe reveal, mark-preserving normalization, language-aware symbol expansion, and explicit write-fragment-to-spoken-token mapping.

The provider tests use mocked Edge/Piper behavior and the browser E2E uses synthetic timestamps/audio. No live-provider/browser acceptance run was found. See architecture/169 for the detailed source/test audit.

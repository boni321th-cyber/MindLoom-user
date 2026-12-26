# Provenance-Aware Lesson, Board & Voice Rendering Contract

**Document ID:** MINDLOOM-ARCH-VERIFY-194  
**Research batch:** 191  
**Status:** IN_RESEARCH / DRAFT — rendering/alignment contract and source audit; no UI/API changes  
**Current baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 00-architecture-plan, 189–193  
**Scope:** Extend the existing teaching timeline and real provider word-boundary system with immutable lesson revision, claim/evidence IDs, exact write/speech alignment, voice rights receipts and safe fallback behavior.

## 1. Executive decision

MindLoom already has a substantial voice-and-writing synchronization foundation. Do not replace it with a new player.

Verified current capabilities:
- VoiceEngine supports Edge-TTS WordBoundary metadata and Piper phoneme/sample-derived word timings.
- API maps Python code-point offsets to browser UTF-16 code-unit offsets.
- VoiceEngine maps provider word events back to source-text spans and leaves unmatched events without fabricated source spans.
- app/lesson-audio.mjs builds a teaching timeline from lesson steps and sequence units.
- The browser derives writing/caption progress from audio.currentTime, supports pause/resume/seek and playback rates 0.75, 1, 1.25 and 1.5.
- Captions can be toggled.
- Tests cover Bangla word-span mapping, UTF-16 offsets, unmatched provider words, cache metadata and deterministic timeline behavior.
- Voice job rows are stored in Supabase, authenticated and owner-filtered.

However, the existing timeline is **not yet claim-aware and not always exact word-to-writing alignment**:
- lesson steps have stepIndex/unitIndex, but no stable step_id, beat_id or claim IDs;
- the voice API receives only text and language; no lesson revision, content digest, claim map, release receipt or TTS rights decision;
- the current write string is revealed proportionally across the spoken segment duration, not by an explicit spoken-word-to-written-word map;
- when alignment is incomplete, mergeTeachingBoundaries estimates missing word timings by proportional text length; the UI message describes a sentence-level fallback, but the implementation produces estimated word boundaries;
- VoiceEngine.prepare_text expands symbols such as = and + into spoken Bangla words, then attempts to map provider words back to the original text by token equality. Those expanded words cannot match the original symbol tokens, so exact source spans may be missing;
- Gemini TTS returns audio without word boundaries; the browser then uses estimated timing;
- voice_generation_jobs stores audio_base64 in JSONB (up to 10 MiB raw audio) and is processed by FastAPI BackgroundTasks in the same API process, not a durable external worker;
- audio/cache files are stored under /tmp by default and are ephemeral;
- voice synthesis currently requires an authenticated session; guest lessons have no voice in the current UI path.

**Decision:** retain the audio-clock/timestamp architecture, add a structured TeachingBeat and claim/voice provenance map, and make approximate timing visibly distinct from exact alignment. Never describe estimated interpolation as exact word synchronization.

## 2. Existing rendering/voice implementation audit

### 2.1 Existing timeline

app/lesson-audio.mjs:
- buildTeachingTimeline creates narration text from step.say and optional step.sequence;
- each sequence unit contains write, pronounce and explain;
- spoken segment text combines pronounce + explanation;
- segments store start/end offsets, stepIndex, unitIndex, write, startTime and boundaries;
- indexTeachingBoundaries matches provider source spans to segment offsets;
- revealSegmentText reveals spoken text from audio timestamps;
- revealedBoardByStep maps the whole segment's timing progress proportionally onto the write string;
- activeStepAtTime/activeSegmentAtTime use audio.currentTime;
- formatBoardNotation changes board notation without changing speech text.

The existing timeline is phrase/segment aware. It does not explicitly map each written token to its corresponding spoken token or claim ID.

### 2.2 Existing voice providers and timing

VoiceEngine currently supports:
- Edge-TTS WordBoundary events;
- Piper phoneme/sample alignment for Bangla;
- optional Gemini TTS, which returns no word boundaries;
- fallback between providers in some failure/long-text paths.

The provider event offsets are converted from 100-nanosecond ticks to seconds. Source offsets are converted from Python Unicode code points to browser UTF-16 units.

The exactness state must be preserved:
- exact: provider word event maps to an exact source span;
- partial: some words map, others do not;
- coarse: only segment/phrase timing is available;
- none: audio has no usable alignment.

Provider timestamps prove only where the provider placed audio events; they do not prove pronunciation quality or claim truth.

### 2.3 Approximate timing fallback

When alignment_complete is false, app/page.tsx calls mergeTeachingBoundaries after audio metadata loads. That function starts from estimateTeachingBoundaries, which distributes duration in proportion to text length and word offsets, then replaces matching spans with exact provider events.

This is a useful visual fallback, but it is approximate. It must be labelled approximate and must not be used as a source span or correctness receipt.

Recommended fallback:
- exact alignment: reveal by provider word boundaries;
- partial alignment: exact for mapped words, phrase-level reveal for unmatched spans;
- coarse/no alignment: reveal a whole teaching beat/phrase at a clear audio boundary;
- never fabricate word-level timestamps and present them as provider timings.

### 2.4 Symbol expansion mismatch

VoiceEngine.prepare_text expands symbols:
- equals sign to spoken “সমান”;
- plus sign to spoken “যোগ”;
- multiplication/division/minus/square symbols to spoken words;
- pronunciation substitutions may normalize Bangla spelling.

The provider sees prepared text, but source mapping later compares provider words with the original text. A spoken word like “সমান” cannot match an original token “=”.

Required fix:
- prepare_text must return both prepared text and a transformation map;
- every generated spoken token must retain the original source span or symbol span that produced it;
- provider boundaries map to prepared-text spans first, then through the transformation map to original lesson spans;
- if mapping is ambiguous, mark partial/coarse rather than inventing a span;
- preserve the original displayed formula and a separate normalized spoken representation.

## 3. TeachingBeat contract

Replace implicit sequence timing with an explicit beat contract, while preserving existing step.say and step.sequence fields as legacy projections.

TeachingBeat fields:
- lesson_revision_id;
- step_id (server-issued, stable within the revision);
- beat_id (server-issued);
- beat_order;
- write_text and write_text_digest;
- say_text and say_text_digest;
- optional display_text;
- claim_ids;
- equation_ids/structured_expression_refs;
- write-to-speech alignment pairs;
- reveal_mode: exact_word, mapped_phrase, phrase, segment;
- voice_segment_id;
- alignment_method and alignment_status;
- optional lead_ms, calibrated by evaluation;
- limitations and fallback mode.

Write-to-speech alignment pair:
- write_span_start/end;
- speech_span_start/end;
- relation: exact_lexical, pronunciation_equivalent, symbolic_expansion, explanatory_reference;
- claim_ids;
- alignment confidence/method.

Examples:
- write_text “x”; say_text “এক্স”; relation pronunciation_equivalent.
- write_text “+ 2”; say_text “যোগ দুই”; relation symbolic_expansion.
- write_text “= 5”; say_text “সমান পাঁচ”; relation symbolic_expansion.
- write_text “x = 5 − 2”; say_text “এক্স সমান পাঁচ বিয়োগ দুই”; multiple explicit span pairs.

A beat may contain multiple claims, but each claim ID must resolve to the lesson revision's immutable claim registry.

## 4. Exact word-to-writing synchronization

### 4.1 Timing source

Use audio.currentTime as the single playback clock. Do not run an independent wall-clock timer for writing.

For each voice word boundary:
- retain provider start/end time;
- retain source text offsets;
- map source offsets to claim spans;
- map speech spans to write spans using TeachingBeat alignment pairs;
- reveal the mapped written token before or at the associated spoken word.

The writing lead time must be calibrated through listening/visual usability tests. Do not hardcode an arbitrary lead that is not tested.

### 4.2 Reveal modes

- exact_word: each write token is tied to an exact provider word span;
- mapped_phrase: a written symbol/formula segment is tied to a spoken phrase (e.g. “=” → “সমান”);
- phrase: reveal the complete written unit at the start/end of its spoken phrase;
- segment: reveal the entire beat at one timing point.

If an exact token mapping is unavailable, downgrade to mapped_phrase/phrase/segment. Do not interpolate individual letters across an entire sentence and call it word-level sync.

### 4.3 Playback behavior

- Play: first audio playback remains initiated by a direct user action.
- Pause/resume: derive the revealed text from currentTime on resume.
- Seek: recompute active step, beat, word and board state from the new currentTime.
- Speed: audio.playbackRate remains the timing source; boundaries remain in audio-time coordinates.
- Step navigation: seek to the first boundary of the selected step/beat; reset or restore the corresponding board state.
- End: render the final complete board state and stop animation frames.
- Tab/background interruption: pause or continue according to explicit product policy; never let a timer drift from the audio clock.
- Captions off: hide spoken-caption overlay only; do not remove board text, claim provenance or accessible transcript data.
- Reduced motion: reveal phrase/beat instantly or with minimal motion while retaining audio timing and captions.

## 5. Claim/evidence mapping

Each TeachingBeat references claim IDs from the LessonRevision sidecar:
- a claim may map to multiple beats;
- a beat may map to multiple claims;
- a voice word may map to one or more claim IDs;
- a written equation can map to the same claim as its spoken explanation;
- a citation/source marker is attached to the claim, not duplicated on every word.

VoiceSegmentClaimMap:
- lesson_revision_id;
- content_digest;
- voice_render_id;
- step_id and beat_id;
- segment_id;
- word_id/token_index;
- source_start/source_end;
- claim_ids;
- provider start/end;
- provider/model/voice version;
- alignment method/status;
- audio digest;
- TTS rights decision ID;
- release receipt ID.

If the narration text changes, all affected word boundaries, claim spans and audio digests are invalidated.

## 6. Voice request and job contract

Current LessonVoiceRequest accepts text (up to 12,000 characters) and language. Add optional provenance metadata while preserving the legacy request:
- lesson_revision_id;
- lesson_content_digest;
- narration_digest;
- step_id/beat_id or a structured segments array;
- claim_map_digest;
- release_receipt_id;
- rights_decision_id for AUDIO_TTS;
- voice_profile_id/version;
- requested_alignment_mode.

For structured segments, each item includes segment_id, step_id, beat_id, exact text, text digest, claim IDs and permitted output state. The server assembles the canonical narration and returns offsets relative to that exact assembled text.

Voice job record should store:
- job_id and immutable user_id;
- lesson_revision_id/content_digest/narration_digest;
- claim_map_digest;
- release_receipt_id and TTS rights decision;
- voice profile/provider/model;
- status, created_at, expires_at;
- audio object reference and metadata;
- alignment status and boundary metadata digest;
- error code.

Do not store large audio_base64 blobs in JSONB as the long-term design. Prefer a private short-lived audio object with a small job row containing its object reference, digest and expiry. If object storage is not available on the $0 tier, use a bounded ephemeral response and state that audio is not durably stored.

## 7. Voice job durability and resource limitations

Current voice jobs are persisted in Supabase with queued/processing/completed/failed status, user_id and a 10-minute expiry. However:
- the job is executed with FastAPI BackgroundTasks in the same API process;
- there is no separate durable worker in the current Render Free topology;
- if the web process restarts/spins down after the job row is created, the row may remain queued/processing until expiry;
- expired rows are pruned when a new voice job is created; there is no guaranteed periodic cleanup in the inspected API flow;
- result JSONB stores audio_base64; API permits up to 10 MiB raw audio, before base64 expansion;
- local audio/model cache is under /tmp/mindloom-audio and is ephemeral;
- VoiceEngine uses a daemon thread and join timeout; the timeout does not forcibly terminate a running thread/provider call.

Required policy:
- do not call this a durable worker queue;
- mark interrupted jobs stale/failed on expiry and provide retry;
- bound text/audio size, job count, per-user concurrency and provider retries;
- do not allow timed-out background synthesis to accumulate without a concurrency permit;
- move audio bytes out of JSONB if persistent caching is required;
- keep TTS provider and model/voice version in every result;
- no external TTS request without an AUDIO_TTS rights decision.

## 8. Provider capability profile

Each provider/model/voice profile declares:
- provider and model/voice version;
- locale/language/dialect;
- max text/chunk size;
- supports_word_boundaries;
- alignment method: provider_boundary, phoneme_alignment, none;
- whether source spans are exact/partial;
- supported symbols/math normalization;
- pronunciation lexicon version;
- external network and rights requirements;
- cold start, synthesis latency, audio size and failure rates;
- provider availability/SLA status;
- licensing and allowed usage.

Current notes:
- Edge-TTS is a community client to a consumer speech endpoint; no contractual SLA or guaranteed free quota is claimed.
- Piper provides local Bangla phoneme/sample alignment but requires model files and native runtime packages.
- Gemini TTS path currently returns no word-boundary metadata; it must use coarse/none alignment unless a separate aligner is used.
- Browser SpeechSynthesis boundary events are not a reliable cross-browser fallback.
- Native speaker evaluation is still required for Bangla pronunciation/prosody and teacher tone.

## 9. Guest, privacy and rights behavior

Current UI requires an authenticated session before requesting lesson voice. Keep that explicit until a guest voice policy is approved.

If guest voice is later enabled:
- use per-IP/session rate limits and bounded text;
- no user-private saved audio or long-lived job row;
- no account-only voice cache leakage;
- keep provenance and rights checks identical;
- avoid storing learner text/audio beyond the defined short TTL.

For all modes:
- board display, TTS, caption, cache, save, export and share are distinct rights operations;
- no source text is sent to a TTS provider unless AUDIO_TTS is allowed;
- audio cache key includes lesson content digest, narration digest, provider/model/voice and normalization version;
- revocation invalidates future rendering and affected cached audio.

## 10. Evaluation and test gates

### 10.1 Alignment correctness
- exact provider source-span coverage;
- word-boundary timing error vs manual reference;
- write-to-speech mapping accuracy;
- phrase/segment fallback rate;
- percentage of formula/symbol expansions with valid transformation maps;
- zero text/audio digest mismatches;
- zero stale claim maps after edit.

### 10.2 Language and content coverage
- Bangla native words, কার/ফলা, combining marks, punctuation and code-mixing;
- English contractions, names and abbreviations;
- numbers, equations, units, operators and superscripts;
- tables, lists and multi-line board formulas;
- long narration split across provider chunks;
- repeated words and homographs;
- punctuation and pause handling.

### 10.3 Browser/device behavior
- Chrome/Edge, Firefox and Safari where supported;
- Android low-memory devices and desktop;
- play/pause/seek/speed/captions/step navigation;
- autoplay restrictions, audio interruption, background tab and device sleep;
- provider failure and job expiry;
- screen-reader transcript and reduced-motion mode.

### 10.4 Human quality
- native Bangladeshi Bengali listeners assess pronunciation, prosody, pacing, stress and clarity;
- teacher reviewers assess whether the written board appears before/with the spoken explanation at the right pedagogical moment;
- do not equate provider alignment metadata with natural teacher quality.

Existing tests:
- tests/test_voice_alignment.py checks provider word-span mapping and UTF-16 conversion;
- app/tests/lesson-audio.test.mjs checks timeline and deterministic boundary behavior;
- tests/test_writing_voice_integration.py checks structured writing/voice failure isolation;
- tests/test_voice_job_api.py checks owner isolation and job status.

These are valuable regression tests. Fake provider/audio fixtures validate code paths, not real pronunciation or real-provider timing quality.

## 11. Final status

**IN_RESEARCH / DRAFT.** MindLoom already has real word-boundary metadata and an audio-clock-driven writing timeline. The missing layer is claim/evidence provenance and explicit write-token-to-spoken-token mapping. The current approximate fallback and symbol-expansion mapping must be clearly distinguished from exact alignment. Voice jobs are DB-recorded but still process-local, and their large base64 result is not a durable audio-storage design.

No code, UI, API, database, migration, RLS, provider, voice model, worker, service, merge or deployment changed.

**Next:** Batch 192 — end-to-end lesson release state machine and transactional persistence/revocation behavior across claims, board, voice, guest and saved sessions.

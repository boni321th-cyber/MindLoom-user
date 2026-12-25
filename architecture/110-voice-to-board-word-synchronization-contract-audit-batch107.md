# 110 — Voice-to-Board Word Synchronization Contract Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 107  
**Document ID:** MINDLOOM-VOICE-BOARD-SYNC-110  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — frontend source/test audit; no browser audio or live provider run  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** whether the current frontend actually reveals each board word/fragment at its corresponding spoken-word boundary, how exact and estimated timings are merged, and what tests prove.  
**Change type:** Documentation only. No frontend code, tests, audio, dependency, database, merge or deployment changed.

---

## 0. Executive conclusion

The current frontend correctly uses provider/phoneme word timestamps to reveal caption text progressively. It also preserves exact boundary times for matching source spans and estimates timing for unmatched words.

However, the board-writing animation does **not** currently implement a true word-to-board-fragment mapping.

In app/lesson-audio.mjs:
- revealedBoardByStep reads the earliest and latest word-boundary timestamps for a teaching segment;
- computes one overall segment progress ratio;
- reveals a proportional number of characters from the entire write string;
- it does not map a particular spoken word boundary to the corresponding mathematical symbol/board fragment.

Therefore, for a unit such as:
- write: x = 5 - 2
- pronounce: "এক্স সমান পাঁচ বিয়োগ দুই"

the board string is revealed progressively by overall segment duration and character count. It is not proven that x appears at "এক্স", = appears at "সমান", 5 appears at "পাঁচ", and so on.

This differs from the requested teaching behavior: a board fragment should appear immediately before/when its corresponding word is spoken, with writing animation synchronized to that word.

A second issue: mergeTeachingBoundaries merges exact and estimated word times but does not tag each boundary with timing provenance. The UI cannot distinguish exact provider timing from estimated timing on a per-word basis.

**Current result:** caption synchronization is partially implemented; exact word-to-board-fragment synchronization is not established.

---

## 1. Actual frontend pipeline

Sources:
- [lesson-audio.mjs](https://github.com/boni321th-cyber/MindLoom-user/blob/main/app/lesson-audio.mjs)
- [page.tsx](https://github.com/boni321th-cyber/MindLoom-user/blob/main/app/page.tsx)
- [lesson-audio tests](https://github.com/boni321th-cyber/MindLoom-user/blob/main/app/tests/lesson-audio.test.mjs)
- [playback E2E](https://github.com/boni321th-cyber/MindLoom-user/blob/main/app/tests/e2e/lesson-playback.spec.ts)

### 1.1 Timeline construction

buildTeachingTimeline creates one narration string from:
- optional step introduction;
- each sequence unit's pronounce text;
- each unit's explain text.

Each segment records:
- kind;
- text;
- global source start/end;
- step index;
- unit index;
- write string;
- startTime;
- boundaries.

The write string is attached to the whole pronounce/explain segment. There is no per-word write-fragment map.

### 1.2 Provider boundary indexing

indexTeachingBoundaries assigns a provider boundary to a segment if:
- source_start is an integer;
- source_start is within the segment's [start,end) range;
- start/end are finite;
- source_end is an integer.

It does not validate:
- source_end <= segment.end;
- source_end > source_start;
- source span matches boundary text;
- boundary start/end are within audio duration;
- monotonicity or overlap;
- per-segment coverage completeness.

### 1.3 Caption reveal

revealSegmentText reveals text up to the maximum source_end of boundaries whose start time has occurred. This can provide progressive captions if boundaries are correctly ordered and mapped.

It relies on source offsets and assumes earlier source text should be visible whenever a later source span is spoken. Out-of-order or incorrectly mapped boundaries can reveal unsaid text.

### 1.4 Estimated timing

estimateTeachingBoundaries:
- weights each segment by character length;
- distributes total audio duration across segments by those weights;
- distributes each segment's time linearly by character position;
- creates one boundary per whitespace-delimited token.

This is a deterministic approximation, not phoneme or measured word alignment.

### 1.5 Exact/estimated merge

mergeTeachingBoundaries:
- creates estimated boundaries for every segment;
- indexes exact boundaries by source span;
- replaces estimated boundaries when exact spans match;
- keeps estimates for unmatched spans.

Positive: exact timestamps are preserved where spans match.

Gap: the merged result has no timing_source field, no confidence, no exact/estimated marker and no alignment status per word. The only top-level signal is alignment_complete, which is global.

---

## 2. Board writing behavior is segment-progress based

Source: lesson-audio.mjs, revealedBoardByStep (around line 152).

Current algorithm:
1. Iterate pronounce segments with a write string.
2. Collect all finite word-boundary times for the segment.
3. Find firstStart = minimum word start.
4. Find lastEnd = maximum word end.
5. Compute duration = max(0.12, lastEnd - firstStart).
6. Compute progress = elapsed segment audio time / duration.
7. Compute charCount = ceil(write.length × progress).
8. Reveal write.slice(0,charCount).

It does not use each individual word boundary to decide which write fragment should appear.

Consequences:
- short and long spoken words are not mapped to specific symbols;
- a long mathematical expression is revealed by character count, not semantic token association;
- punctuation/spaces contribute to write.length even though they are not spoken tokens;
- one spoken phrase may map to multiple symbols but no explicit mapping exists;
- one symbol may require several spoken words but no explicit grouping exists;
- the board may show partial syntax that is not yet pedagogically meaningful.

This is acceptable as a typewriter-style approximation for a segment. It is not proof of word-by-word teacher writing.

---

## 3. Alignment provenance is lost in the merge

Backend providers have different timing evidence:
- Edge-TTS: provider WordBoundary;
- Piper: phoneme-derived word boundaries;
- Gemini: no word boundaries in current adapter;
- frontend fallback: character-weighted estimated boundaries.

The frontend merges exact and estimated boundaries but returns objects without:
- timing_source;
- alignment_method;
- confidence;
- provider/model version;
- exactness state.

The global alignment_complete boolean cannot express:
- 80% exact + 20% estimated;
- phoneme-derived versus provider-supplied;
- low-confidence boundary;
- one segment exact and another estimated.

Required per-boundary provenance:
- timing_source: PROVIDER_WORD, PHONEME_DERIVED, FORCED_ALIGNER, ESTIMATED;
- alignment_state;
- source_text_digest;
- audio_digest;
- source_start/source_end;
- start/end;
- confidence or validation state;
- provider/aligner version.

Never relabel an estimated boundary as exact after merge.

---

## 4. Proposed word-to-board-fragment contract

The lesson sequence needs explicit mapping from spoken token spans to board fragments.

Conceptual example:

- write expression: x = 5 - 2
- spoken phrase: এক্স সমান পাঁচ বিয়োগ দুই

Proposed reveal events:
1. spoken span for এক্স → board fragment x;
2. spoken span for সমান → board fragment =;
3. spoken span for পাঁচ → board fragment 5;
4. spoken span for বিয়োগ → board fragment -;
5. spoken span for দুই → board fragment 2.

A fragment can map to:
- one spoken word;
- a group of spoken words;
- a spoken phrase;
- a formula token group.

A spoken phrase can map to multiple board fragments. This must be explicit rather than inferred from character count.

### 4.1 Suggested schema

Each teaching sequence unit should optionally include:
- write_fragments: ordered list of fragment IDs and text;
- spoken_alignment_text: exact normalized text used for TTS;
- reveal_events: fragment_id + spoken token source_start/source_end + reveal trigger;
- draw_mode: immediate/typewriter/stroke animation;
- dependency/order constraints;
- source/normalization version.

Each reveal event must reference an existing spoken token span and an existing write fragment. Unknown spans or duplicate conflicting mappings must fail validation.

This is a design proposal, not an approved schema.

### 4.2 Mapping responsibility

The LLM may propose fragment mapping, but:
- numeric tokens must originate from canonical QuantityEvidence;
- symbols must match the exact board expression;
- each fragment must be covered exactly once unless explicitly grouped;
- no hidden algebraic transformation may be introduced;
- deterministic validation must ensure source spans and fragment IDs exist;
- ambiguous mappings require a teacher/engine-level explanation, not a guessed reveal order.

---

## 5. Timing trigger and drawing semantics

For each reveal event:
- trigger at the corresponding spoken word's start boundary, optionally with a small visual lead;
- start drawing the associated fragment;
- use word duration or an approved animation policy to determine drawing speed;
- do not let later fragments appear before earlier dependencies;
- do not force every character to use uniform timing if the fragment is a mathematical expression;
- pause/resume and playback speed must preserve the audio timeline mapping.

The visual lead and drawing duration need human UX evaluation. No fixed milliseconds are approved here.

If timing_source=ESTIMATED:
- do not claim exact synchronization;
- either use a clearly approximate typewriter mode or fall back to sentence/segment progression;
- keep the user-visible notice accurate.

---

## 6. Current test coverage versus actual requirement

### 6.1 Existing tests

lesson-audio.test.mjs covers:
- timeline construction;
- active step/segment from synthetic timestamps;
- a board unit appearing at a segment's first boundary;
- caption text reveal;
- legacy step behavior;
- cumulative board writing;
- duration-based estimate;
- duplicate board source suppression;
- exact/estimated boundary merge;
- superscript formatting.

The E2E test uses:
- fake Audio class;
- synthetic 30-second duration;
- synthetic word boundaries;
- mocked lesson API;
- mocked voice job API;
- no real audio decode or provider timing.

### 6.2 Missing tests

No test currently proves:
1. the first board symbol appears at the exact spoken word boundary that names it;
2. the next symbol appears only at its own corresponding spoken word;
3. a single spoken phrase mapping to several symbols;
4. multiple spoken words mapping to one board fragment;
5. a repeated word cannot map to the wrong symbol;
6. exact/estimated provenance is preserved per word;
7. invalid source spans are rejected;
8. boundary order/overlap is detected;
9. a complete flag with missing/invalid spans falls back safely;
10. real Piper/Edge audio timing matches human-annotated references;
11. Bangla Unicode grapheme highlighting remains intact;
12. pause/resume/speed changes preserve the reveal schedule.

Existing tests validate the timeline's synthetic mechanics, not real provider synchronization quality.

---

## 7. Immediate correctness and UX risks

| Risk | Evidence | Required response |
|---|---|---|
| Board fragment not linked to spoken token | revealedBoardByStep uses overall segment progress and write.length | add explicit reveal_events |
| Estimated/exact provenance lost | mergeTeachingBoundaries returns merged boundaries without source tag | add per-boundary timing_source |
| Global alignment_complete trusted blindly | page.tsx chooses exact-only indexing when true | validate boundary coverage/shape on client and server |
| Invalid source_end can cross segment | indexTeachingBoundaries only checks source_start in segment | enforce span containment and text equality |
| Out-of-order boundaries not rejected | indexing preserves input order | validate monotonicity/overlap before timeline use |
| Character-weighted estimate presented as sync | estimateTeachingBoundaries | label ESTIMATED; do not claim exact |
| Synthetic E2E overstates provider readiness | fake audio and generated timestamps | add real provider artifact benchmark separately |

---

## 8. Recommended staged correction

### Stage A — provenance and validation
- add timing_source to each boundary;
- validate span containment, positive duration, audio duration and monotonicity;
- derive effective alignment coverage from actual boundaries rather than trusting one boolean;
- retain exact boundaries and estimate only missing words;
- make UI notice match the real method.

### Stage B — explicit reveal mapping
- extend sequence unit with write_fragments/reveal_events;
- add deterministic schema validation;
- map each spoken source span to board fragment;
- preserve existing sequence schema as a backward-compatible segment-level mode.

### Stage C — per-word board rendering
- reveal a fragment at its mapped word boundary;
- animate strokes/typewriter within that fragment;
- preserve board order and no duplicate full expression;
- handle one-to-many and many-to-one mappings.

### Stage D — real alignment evaluation
- human-labelled Bengali/English word timing corpus;
- compare Piper phoneme-derived, Edge provider and forced alignment;
- test actual browser audio and board frame timing;
- measure visual/audio lag and wrong-fragment rate.

Do not rewrite the entire lesson player. Add the explicit mapping and provenance as a reversible layer over the current sequence contract.

---

## 9. Release gates

Do not claim "each word appears as it is spoken" until:
- every board fragment has a validated spoken span;
- each reveal event fires at the corresponding word boundary;
- exact/estimated source is visible in telemetry and tests;
- wrong-fragment and out-of-order rates are measured;
- real provider audio passes the human-annotated corpus;
- browser E2E uses at least one real generated audio artifact in a controlled test environment;
- accessibility mode announces meaningful step-level updates without reading every animated character.

**Final status:** IN_RESEARCH / DRAFT. Captions can use word boundaries, but board writing is still segment-duration/character-progress based. True word-to-symbol synchronization needs an explicit reveal mapping and real alignment validation.

# 169 — Word-Level Voice Alignment, Bangla Grapheme Safety & Board Synchronization Audit (Batch 166)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 166 — voice-word-to-board operation synchronization audit  
**Document ID:** MINDLOOM-VOICE-BOARD-SYNC-169  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source/test audit, no real-provider benchmark  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No voice engine, UI, lesson schema, test, provider, cache, dependency or deployment changed.

---

## 0. Executive decision

The current implementation already has a meaningful word-alignment pipeline. The earlier description that word-level alignment was absent was too broad and is corrected here.

Implemented:
- Edge TTS WordBoundary event collection;
- Piper phoneme/sample alignment mapped to word spans;
- Python source code-point offsets converted to browser UTF-16 offsets;
- provider word boundaries mapped to source spans;
- unmatched provider words are not assigned fabricated source spans;
- exact provider timings are retained while missing timings are estimated;
- captions reveal source text by word boundary;
- board writing is associated with a sequence unit;
- playback speed and caption controls exist;
- UI displays an alignment notice when timing is estimated.

Still incomplete:
1. A board sequence unit combines pronounce and explain into one audio segment.
2. The entire write fragment is revealed proportionally across that combined segment; it is not mapped to specific spoken words or semantic write fragments.
3. Board reveal uses JavaScript String.length and String.slice, which operate on UTF-16 code units and can split Bangla grapheme clusters/conjunct sequences.
4. VoiceEngine._normalise_word removes all non-word characters, including Bengali combining marks; distinct Bangla words can normalize to the same key.
5. prepare_text replaces mathematical symbols with Bengali words regardless of language, so English narration can contain Bengali words.
6. Short Bengali Piper synthesis receives the original source while Edge/Gemini paths receive normalized text, causing provider/length-dependent symbol pronunciation.
7. The UI chooses one language for the entire narration based on whether any Bangla character exists; mixed Bangla-English lessons use one voice for the whole file.
8. If voice is unavailable, board sequence writes are displayed all at once rather than using a non-audio progressive timeline.
9. Tests use mocked providers/synthetic boundaries; no live-provider plus browser plus Bangla-grapheme acceptance run was found.

The correct status is **word-boundary alignment implemented, semantic word-to-board-fragment synchronization partial**.

---

## 1. Existing alignment architecture

### 1.1 Voice provider layer

Source: src/engines/voice_engine.py

Current provider options:
- Edge TTS: emits WordBoundary events with offsets/durations;
- Piper: local Bengali synthesis with phoneme/sample alignments;
- Gemini TTS: style-configurable speech, but no provider word timestamps; returns an empty boundary list and alignment_complete=false.

The current code:
- collects Edge word-boundary events;
- maps Piper phoneme sample ranges to source word spans;
- caches audio and boundary metadata together for Edge;
- preserves provider timestamps;
- maps unmatched provider words to null source spans instead of inventing offsets.

### 1.2 Unicode offset bridge

Python indexes strings by Unicode code points. Browser JavaScript indexes strings by UTF-16 code units.

api/index.py provides _utf16_code_unit_offset() to convert Python source offsets to browser offsets. Tests cover a supplementary-plane emoji followed by Bangla text.

This is a necessary and correct boundary conversion. It does not solve grapheme-safe reveal inside a Bangla word.

### 1.3 Source word mapping

VoiceEngine._map_word_boundaries():
- tokenizes source text on whitespace;
- normalizes provider/source words;
- finds sequential matching source tokens;
- returns exact source_start/source_end;
- leaves unmatched words without source spans.

The sequential matching design avoids fabricating spans, but the current normalization policy is unsafe for Bangla combining marks; see section 4.

### 1.4 Frontend timeline

app/lesson-audio.mjs:
- buildTeachingTimeline() creates an introduction segment for step.say;
- each sequence unit creates one pronounce segment whose text is pronounce + punctuation + explain;
- the segment retains one write string;
- indexTeachingBoundaries() attaches exact provider boundaries by source span;
- mergeTeachingBoundaries() preserves exact matches and estimates missing words;
- revealSegmentText() reveals captions by word source_end;
- revealedBoardByStep() reveals the write string by proportional character progress across the segment's first-to-last boundary times.

This is word-timed captioning plus unit-level board reveal. It is not a per-word mapping between speech and board fragments.

---

## 2. Exact board synchronization gap

A sequence unit currently has:
- write: one complete board string;
- pronounce: one spoken pronunciation phrase;
- explain: one spoken explanation sentence.

buildTeachingTimeline() concatenates pronounce and explain into one segment.

revealedBoardByStep() then:
1. finds the earliest and latest word-boundary time in that segment;
2. computes progress from the current audio time across the entire segment;
3. multiplies progress by write.length;
4. slices the write string to that character count.

Consequences:
- board writing continues while the teacher is explaining, not only while pronouncing the corresponding board fragment;
- a long explanation makes the write string reveal more slowly;
- there is no explicit mapping such as spoken word 1 → board token 1, spoken word 2 → board token 2;
- a mathematical expression may appear as partial syntax rather than meaningful chunks;
- the first character may appear at the first boundary, but there is no explicit pre-speech reveal lead;
- a whole unit is the smallest semantic mapping unit.

The UI does have separate sequence.write, sequence.pronounce and sequence.explain fields. The timeline currently combines the latter two for speech timing.

### Required target contract

A future sequence should distinguish:
- board operation;
- speech act;
- spoken word/token alignment;
- reveal group;
- explanation segment;
- optional pause/teacher emphasis.

For example, a unit can have ordered reveal groups, each mapping a board fragment to one or more spoken tokens. The explanation should follow after the relevant board fragment is complete, unless the pedagogical plan explicitly interleaves them.

Do not split all speech into isolated TTS clips; this can damage natural prosody. Prefer continuous sentence audio with provider/forced-alignment word timings and a separate board-fragment map.

---

## 3. Bangla grapheme safety

### 3.1 Current implementation risk

revealedBoardByStep() uses:
- segment.write.length;
- segment.write.slice(0, charCount).

JavaScript length/slice count UTF-16 code units, not Unicode grapheme clusters.

Bangla orthographic units can contain:
- base consonants;
- dependent vowel signs;
- virama/hasanta;
- conjunct consonant sequences;
- combining marks;
- ZWJ/ZWNJ in some text;
- punctuation and Bengali numerals.

A partial slice can expose a bare base letter, dangling virama, or incomplete combining sequence. This is a visible rendering defect even when the final string is correct.

The current lesson-audio tests use mostly Latin board strings (x, + 2, = 5). No grapheme-safe Bangla progressive-write test was found.

### 3.2 Required solution

- segment board strings into grapheme clusters, not code units;
- use Intl.Segmenter with granularity grapheme where supported;
- provide a tested fallback grapheme segmenter if target browsers do not support it;
- never reveal a partial grapheme cluster;
- keep provider source offsets in UTF-16 only at the browser boundary;
- distinguish word spans, grapheme spans and semantic board-operation spans.

Acceptance examples must include:
- ক, কি, কী, কে, কা;
- প্র, ক্ষ, ত্র, জ্ঞ;
- কার, কারণটি, প্রথমে, বুঝি;
- Bengali numerals and mixed Bangla/Latin formulas;
- combining marks, ZWJ/ZWNJ and emoji;
- normalized NFC/NFD-equivalent inputs.

---

## 4. Bangla provider-word normalization collision

Current VoiceEngine._normalise_word():
- applies Unicode NFKC;
- casefolds;
- removes every character not matched by Python \w.

Python \w does not preserve all Unicode combining marks. A source-level Python reproduction showed:
- কি → ক
- কে → ক
- কা → ক
- কী → ক

It also strips virama/vowel marks from words such as প্রথমে, কারণটি and বুঝি।

This means distinct Bangla words can normalize to the same key. Sequential matching reduces some risk but does not eliminate wrong source-span matches when provider tokenization, punctuation or word boundaries differ.

### Required normalization

- preserve Unicode category M (Mn/Mc/Me) marks;
- remove punctuation separately from combining marks;
- preserve virama and join-control semantics;
- use NFC/NFKC only under an explicit policy;
- test words that differ only by dependent vowel signs;
- test repeated words and provider split/merge behavior;
- if a provider word cannot be mapped unambiguously, keep source_start/source_end null and mark alignment incomplete.

Do not map a provider word to a source span solely because its consonant skeleton matches.

---

## 5. Language-aware mathematical pronunciation

Current VoiceEngine.prepare_text() replaces symbols globally:
- = → সমান
- + → যোগ
- × → গুণ
- ÷ → ভাগ
- − → বিয়োগ
- ² → বর্গ

It does not receive the language parameter.

generate_voice_with_alignment() calls prepare_text(source) before:
- Gemini TTS;
- Edge TTS;
- long Bengali Edge/Piper chunking.

For English narration, the selected voice is English but normalized text can contain Bengali words such as সমান, যোগ and বর্গ.

Short Bengali passages use _generate_piper_with_alignment(source) with the original source, while Edge/Gemini paths receive normalized text. Thus mathematical symbol pronunciation can differ by:
- language;
- provider;
- narration length.

### Required policy

Use a language-aware pronunciation normalizer:
- Bengali: Bengali spoken forms;
- English: English spoken forms;
- mixed-language lesson: per-segment language or an explicit bilingual voice plan;
- preserve a source-to-normalized-text offset map so provider word boundaries can be related to original narration;
- do not silently insert Bengali words into English narration.

Tests must exercise the real VoiceEngine, not only a FakeVoiceEngine, with English and Bengali formulas.

---

## 6. Mixed-language narration

app/page.tsx chooses one language for the entire narration:
- if any Bangla Unicode character appears, language = bengali;
- otherwise language = english.

A mixed Bangla-English lesson therefore uses one Bengali voice for the entire combined narration. The backend voice route accepts one language value for the job.

This may be acceptable for a Bengali-led lesson with English technical terms, but it is not equivalent to per-segment bilingual pronunciation. The intended product behavior should be explicit.

Target options:
- one primary lesson voice with controlled pronunciation dictionary for embedded terms;
- per-segment voice switching with continuity/pacing rules;
- bilingual TTS provider that handles both scripts reliably.

Do not change provider mid-sentence without listening evaluation.

---

## 7. Fallback behavior

The UI has an alignment notice when some words are estimated. This is good transparency.

However, when voiceUnavailable is true, boardMarkup() sets boardUnits to all sequence.write values immediately. The progressive board timeline is therefore lost when audio fails.

Target:
- maintain a text-only progressive writing timeline independent of voice;
- use a deterministic classroom pace or user-controlled step timing;
- never require audio success for board animation;
- clearly mark that speech is unavailable without dumping the entire board at once.

Gemini TTS currently returns no word boundaries. Its audio therefore uses estimated teaching boundaries. The UI should retain the estimated status and not imply provider-level word timing.

---

## 8. Existing tests — what they prove and do not prove

### 8.1 Tests present

- tests/test_voice_alignment.py:
  - Edge TTS word-boundary mode via a mocked provider;
  - Bengali source-span mapping;
  - unmatched provider word has no fabricated span;
  - Python code-point to browser UTF-16 conversion;
  - audio and boundary metadata cached together.
- app/tests/lesson-audio.test.mjs:
  - timeline segment construction;
  - active step/segment follows supplied timestamps;
  - board unit appears at the first corresponding spoken boundary;
  - captions reveal by word boundary;
  - exact/estimated boundary merge;
  - cumulative board writes;
  - duplicate draw-source suppression;
  - superscript board formatting.
- app/tests/e2e/lesson-playback.spec.ts:
  - mocked API/audio and synthetic word boundaries;
  - browser UI reveals captions and board writes.
- tests/test_writing_voice_integration.py:
  - structured lesson writing;
  - language selection through a fake voice engine;
  - voice failure keeps written lesson;
  - separate explanation audio behavior.

### 8.2 Gaps in test evidence

- no real Edge TTS provider/browser E2E with actual generated audio;
- no real Piper model/provider/browser E2E;
- no live Gemini alignment test; it is estimated by design;
- no Bangla grapheme-safe partial board reveal;
- no Bangla normalization-collision test (কি/কে/কা/কী);
- no exact write-fragment-to-spoken-word map test;
- no test proving board writing finishes before the explanation segment;
- no real English VoiceEngine test for symbols such as =, +, ×, ²;
- no mixed-language segment voice-switch test;
- no voice-unavailable progressive board test;
- no listening-based teacher prosody evaluation or human-rated corpus.

The existing tests are meaningful unit/integration tests, but most provider paths are mocked. They do not establish production voice quality or complete semantic board synchronization.

---

## 9. Existing controls

The UI already includes:
- caption toggle (currently enabled by default);
- playback speeds 0.75×, 1×, 1.25× and 1.5×;
- previous/next step controls;
- play/pause/stop;
- anchored “এই অংশ বুঝিনি” follow-up;
- voice-unavailable notice;
- estimated-alignment notice.

PlaybackRate is updated when speed changes. These controls should be preserved while improving the synchronization model.

---

## 10. Correct next implementation sequence

1. Add a source-level audit/test for Bangla combining-mark normalization collisions.
2. Design a versioned sequence schema separating pronounce, explain, board fragments and reveal groups.
3. Add grapheme-cluster-safe board reveal with browser compatibility tests.
4. Add language-aware symbol pronunciation and source-offset mapping.
5. Make progressive writing independent of audio availability.
6. Add provider-specific tests for Edge, Piper and estimated Gemini alignment.
7. Add real browser E2E with a recorded/approved synthetic audio fixture and deterministic word timings.
8. Conduct native Bangla speaker listening evaluation and teacher-pedagogy review.
9. Only then tune pacing, lead time and natural prosody.

Do not rewrite the whole player. Preserve the existing working provider word-boundary and caption pipeline.

---

## 11. Evidence status

| Capability | Status |
|---|---|
| Edge provider word timestamps | IMPLEMENTED |
| Piper phoneme/sample word timestamps | IMPLEMENTED |
| Python→browser UTF-16 offset conversion | IMPLEMENTED |
| Exact source span mapping | IMPLEMENTED, normalization risk remains |
| Unmatched provider word handling | IMPLEMENTED, no fabricated span |
| Exact/estimated boundary merge | IMPLEMENTED |
| Word-timed captions | IMPLEMENTED |
| Unit-level board timing | IMPLEMENTED |
| Semantic word-to-board-fragment mapping | NOT IMPLEMENTED |
| Bangla grapheme-safe board reveal | NOT IMPLEMENTED |
| Combining-mark-safe normalization | NOT IMPLEMENTED |
| Language-aware symbol normalization | NOT IMPLEMENTED |
| Per-segment bilingual voice policy | NOT IMPLEMENTED |
| Progressive board fallback without voice | NOT IMPLEMENTED |
| Real provider/browser end-to-end timing proof | NOT FOUND |
| Human-rated teacher voice/pedagogy quality | NOT FOUND |

**Final status: IN_RESEARCH / DRAFT.** MindLoom already has genuine word-level audio alignment and captions. The remaining work is to make the board reveal semantically aligned, grapheme-safe and language-aware without breaking the existing timestamp pipeline.

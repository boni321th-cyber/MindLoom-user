# TeachingBeat, Pedagogy, Board Reveal & Voice Synchronization Audit

**Document ID:** MINDLOOM-ARCH-PEDAGOGY-220  
**Research batch:** 217  
**Status:** IN_RESEARCH / DRAFT — source audit and target lesson contract only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive finding

The current lesson prompt is unusually detailed and already asks for:
- teacher-style speech;
- one small idea at a time;
- an explicit reason for each transformation;
- concise board writing;
- an ordered write/pronounce/explain sequence;
- natural Bengali/English pronunciation rather than raw formula reading;
- a worked example, common mistake, recap and practice question.

The normalizer enforces several important structural rules: 3–14 steps, non-empty say/draw/sequence, valid draw types, board reconstruction from sequence.write, and no raw math notation in spoken fields.

However the current system is not yet a formal pedagogical event model:
- no stable step_id or beat_id;
- no concept/objective/KC/claim IDs;
- no explicit machine-readable why, example, misconception, or check-for-understanding fields;
- the prompt asks for a seven-part lesson arc, but normalizer does not verify those parts exist;
- prompt says sequence has 1–8 units, but normalizer accepts up to 12;
- prompt's say-length guidance conflicts (20–45 vs 25–45 words) and is not validated;
- pronunciation/explanation semantics are not checked against written units;
- app timeline merges each unit's pronounce and explain into one audio segment;
- board writing is proportionally revealed across that combined segment, so even complete provider word timestamps do not establish exact write-to-pronunciation synchronization;
- missing provider timings use proportional estimates;
- board reveal uses JavaScript string length/slice, not grapheme-cluster boundaries, which can split Bengali user-perceived characters;
- current app plays the full narration timeline continuously by default; it does not enforce learner-paced pauses at every beat;
- no lesson revision/digest is returned and voice is requested using concatenated raw text, not a revision/beat reference.

Therefore current behavior is best described as **audio-clock-driven approximate board reveal with exact provider speech spans where available**, not exact word-to-writing synchronization.

## 2. Current lesson contract

### 2.1 AI prompt
AIEngine requests a lesson arc:
1. why it matters/prerequisite knowledge;
2. everyday example;
3. plain-language idea/rule;
4. layered method with why for each layer;
5. common mistake and correction;
6. one-line recap;
7. practice question.

Every step must contain say, draw and sequence. Each sequence item contains write, pronounce and explain. Joined write values must reproduce draw.content.

### 2.2 Normalizer
AIEngine._normalize:
- requires a list of steps;
- normalizes say/draw and supports text/math/graph;
- allows up to 2 graph steps;
- accepts sequence length 1–12;
- caps write at 120 chars, pronounce at 240, explain at 360;
- rejects raw mathematical notation in pronounce/explain;
- requires joined sequence.write to reproduce draw.content after whitespace normalization;
- preserves only say/draw/sequence and optional kind/source;
- discards other pedagogical fields;
- requires at least 3 steps and truncates excess steps to 14.

It does not enforce:
- the seven lesson-arc parts;
- say sentence/word count;
- one idea per step;
- explain word count or causal completeness;
- pronunciation faithfulness to the written token;
- common-mistake coverage;
- example quality;
- learner check or optional practice semantics;
- concept/objective/claim mapping;
- stable IDs.

### 2.3 Frontend contract
The current Next.js page consumes lesson.steps with say, draw and sequence. It builds one concatenated narration string and requests one voice job. The board uses the same step indices and audio timeline. The UI has:
- captions on/off (default on);
- playback speed;
- previous/next step controls;
- "বুঝিনি" follow-up anchored to active write/speech text;
- voice-unavailable fallback that shows all sequence.write units statically.

The board CSS uses Noto Sans Bengali/Hind Siliguri with roughly 18–21px body writing. A separate older LessonPlayer template uses 26px lines and a different control model; current active call-site usage of that legacy template was not established in this audit.

## 3. Critical synchronization finding

### 3.1 Current timeline
buildTeachingTimeline currently:
- creates one segment for step-level say;
- for each sequence unit, concatenates pronounce + punctuation + explain into a single segment;
- attaches the written unit string to that combined segment.

revealedBoardByStep then:
- reads word boundaries for the combined pronounce+explain text;
- computes progress across the full combined segment duration;
- reveals a proportional number of JavaScript string code units from write.

This means:
- board writing can continue during the explanation portion, not only while the unit is pronounced;
- the written token is not mapped to its spoken syllables/words;
- provider word boundaries are exact spans in narration text, not exact boundaries in the different written string;
- proportional mapping remains an estimate even when all provider boundaries are present.

### 3.2 Alignment state must distinguish two mappings
1. **Speech alignment:** provider word → exact source text span/time.
2. **Write-to-speech alignment:** written grapheme/token → pronunciation span/time.

Current code implements parts of the first. It does not implement the second.

### 3.3 Bengali grapheme risk
The board reveal calculates write.length and uses write.slice(0, charCount). JavaScript string length/slice operate on UTF-16 code units, not user-perceived grapheme clusters. Bengali conjuncts and combining marks can comprise multiple code points; splitting between them can render a broken glyph. Unicode UAX #29 defines grapheme-cluster boundaries as the appropriate user-perceived character segmentation unit.

Required:
- segment written text into grapheme clusters;
- reveal only at cluster boundaries;
- retain source offsets in UTF-16 only where required by browser APIs;
- never use raw code-unit proportion as a substitute for a writing event map.

## 4. Target TeachingBeat v1

A beat is a small pedagogical event, not merely a display step.

Required fields:
- lesson_revision_id and content_digest;
- step_id and beat_id (stable IDs);
- order;
- concept_ids and KC/objective IDs;
- claim_ids and release/verification status;
- teaching_intent (orient, explain, derive, example, misconception, recap, practice);
- prerequisite_context;
- say_intro;
- board_units[];
- optional diagram/graph event;
- optional learner interaction;
- timing/alignment metadata;
- accessibility and language metadata.

Each board unit:
- unit_id;
- write_text;
- grapheme_clusters;
- notation_type;
- pronunciation_text;
- explanation_text;
- why_text or explicit rationale relation;
- written_token_map;
- pronunciation_source_span;
- explanation_source_span;
- expected_order;
- alignment_status.

Do not force every beat to have all pedagogical fields. An example/recap/practice beat has different requirements. Use a typed beat_kind schema.

## 5. Explicit teacher event sequence

For a standard worked transformation:
1. teacher gives a short contextual introduction and explains why this move is needed;
2. board writes one small unit;
3. teacher pronounces that exact unit naturally;
4. teacher explains its meaning and why the move is valid;
5. next unit begins;
6. learner may pause, replay, slow down or ask about the active unit.

This order matches the stated product requirement more closely than the current single combined pronounce+explain segment.

A user may select an alternative mode such as write-while-speaking, but it must be a deliberate mode with its own event mapping. Do not silently call proportional animation exact.

## 6. Target synchronization event model

For each unit, store explicit source and timing spans:
- write_start / write_end;
- pronounce_start / pronounce_end;
- explain_start / explain_end;
- source text start/end;
- write grapheme index range;
- pronunciation token mapping;
- provider timestamp confidence/status.

Alignment states:
- exact_word: provider boundary maps to exact spoken token and explicit write-token map;
- mapped_phrase: exact phrase boundary mapped to one or more written graphemes/tokens;
- phrase: phrase-level alignment only;
- segment: whole beat/segment timing only;
- estimated: proportional timing, explicitly approximate;
- none: no usable timing.

Do not set exact_word solely because the TTS provider returned exact word boundaries. The write-to-speech mapping must also be exact.

## 7. Pedagogical completeness checks

The lesson validator should check:
- requested intent is fulfilled (explain/solve/calculate/prove/compare/analyze/translate/create);
- lesson objective is explicit or inferable from the request;
- prerequisite terms are introduced when needed;
- each beat has one dominant learning purpose;
- derivations contain all logical/algebraic bridges;
- every calculation includes units and a check where relevant;
- example data is labelled illustrative unless sourced;
- common misconception appears where one is material;
- recap captures a transferable rule;
- practice is optional and does not reveal its answer prematurely;
- no forced quiz before the learner may continue;
- optional help anchors to beat/unit/claim IDs.

Do not enforce a rigid seven-part sequence for every intent. A translation or direct calculation may not need the full explain arc.

## 8. Multimedia learning research implications

Research on multimedia learning supports:
- learner-paced segments for complex material (segmenting);
- spoken explanation paired temporally with corresponding visual action (temporal contiguity);
- relevant cues that signal important content (signaling);
- removal of irrelevant decoration (coherence);
- careful control of redundant on-screen text while narration is present (redundancy);
- short pre-training for unfamiliar terms when useful.

These are design principles with boundary conditions, not universal guarantees. Keep captions optional and accessible; the board should remain concise while voice carries fuller reasoning. Avoid displaying the entire spoken paragraph as duplicate board text by default.

## 9. Test gaps

Existing tests:
- teaching sequence contract verifies ordered write/pronounce/explain units and board reconstruction;
- voice alignment tests UTF-16 offsets, provider word boundaries, unmatched provider words and cache behavior;
- browser animation tests audio-driven loop start/stop;
- writing/voice integration tests per-step audio preparation;
- browser E2E tests playback workflow.

Missing:
- exact write-token to pronounce-token mapping;
- separation of pronunciation and explanation timing;
- Bengali grapheme-safe reveal;
- Unicode normalization edge cases and combining marks;
- formula/symbol spoken transformation maps;
- seek/pause/speed consistency at every beat;
- caption on/off accessibility;
- missing/partial/exact provider alignment behavior across Bangla and English;
- board reveal tests when all provider timestamps exist but write mapping is incomplete;
- stable beat ID behavior after lesson revision;
- educator review of pedagogical coherence;
- Bangladeshi native-speaker review of prosody/pronunciation;
- delayed retention/transfer evaluation.

Fake audio/provider fixtures are acceptable for deterministic unit tests but are not voice-quality or pronunciation evidence.

## 10. Recommended migration sequence

1. Freeze lesson schema version and typed TeachingBeat contract.
2. Add stable step_id/beat_id and objective/concept/claim references.
3. Keep legacy say/draw/sequence fields during additive migration.
4. Split narration into explicit introduction, pronunciation and explanation segments.
5. Add write-token/grapheme-to-speech-span maps.
6. Add exact/mapped_phrase/phrase/segment/estimated/none status.
7. Use grapheme-safe reveal for Bengali and other combining scripts.
8. Keep current UI fallback but label it approximate; do not claim exact.
9. Add learner-paced beat pause/replay without forced progression.
10. Preserve captions, speed, seek, reduced motion and keyboard accessibility.
11. Add native-speaker and educator evaluation before changing default voice/teaching prompts.

## 11. Acceptance criteria

- Every beat has stable ID and explicit pedagogical kind.
- Board content and write units match exactly.
- Pronunciation is a natural spoken rendering of the exact written unit.
- Explanation has its own timing span.
- Exact word-to-writing status is issued only when both speech and write mapping are exact.
- Bengali grapheme clusters are never split during reveal.
- User can pause/replay/slow/seek and ask about the active beat.
- Optional practice does not block continuation.
- Lesson revisions preserve old beat IDs/content; edits create new revision.
- Bangla/English native-speaker review and educator review are recorded separately.
- No test fixture is presented as real voice or learning-quality proof.

## 12. External research

- Mayer & Fiorella, Segmenting, Pre-training and Modality Principles, Cambridge Handbook of Multimedia Learning (2021): https://doi.org/10.1017/9781108894333.025
- Mayer, Segmenting Principle, Multimedia Learning: learner-paced segments are preferable to continuous fast-paced narration for complex material, with boundary conditions: https://www.cambridge.org/core/books/multimedia-learning/7A62F072A71289E1E262980CB026A3F9/listing
- Noetel et al., Using multimedia for e-learning, Journal of Computer Assisted Learning (2017): review of coherence, signaling, redundancy, spatial/temporal contiguity, segmenting, modality and personalization: https://doi.org/10.1111/jcal.12197
- Unicode Standard Annex #29, Unicode 18.0 (2026): grapheme clusters approximate user-perceived characters and should be atomic for text segmentation: https://www.unicode.org/reports/tr29/

## 13. Status

**IN_RESEARCH / DRAFT.** Current code has strong prompt guidance and basic structural checks, but no formal TeachingBeat model or exact write-to-speech mapping. No source code, tests, prompt, CSS, voice model or deployment was changed.

**Next:** Batch 218 — language/voice quality evaluation architecture for Bangla and English, including prosody, pronunciation, notation normalization, speaker selection and native-speaker review.

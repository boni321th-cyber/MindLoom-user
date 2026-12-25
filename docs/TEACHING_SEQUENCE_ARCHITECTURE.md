# Teaching Sequence Architecture

## Design goal

A lesson is not a paragraph plus a formula shown at the same time. Each step needs an ordered, inspectable teaching timeline so the learner can see a meaningful board unit, hear its pronunciation, and then hear why it matters.

## Validated sequence contract

The model-produced lesson should carry a typed sequence for each step. The sequence is authoritative; the UI must not invent missing teaching content from say or draw.

A sequence item must represent real content from the generated step and carry:
- a board/write unit that can be rendered safely as text or KaTeX;
- the spoken pronunciation of that exact board unit;
- a short explanation of its meaning or the reason for writing it;
- a stable order within the step.

Validation must reject malformed or contradictory sequences, unsupported board units, missing pronunciation, and missing explanations. Do not silently synthesize a sequence from a topic template. If an older lesson lacks the sequence, keep the original lesson readable but do not claim word-level teacher synchronization for its formula.

## Runtime

1. Validate lesson and sequence before audio synthesis.
2. Construct narration from sequence pronunciation and explanation fields, retaining exact source spans for each segment.
3. Request one narration track per step (or a measured bounded chunk strategy); return provider word-boundary events plus source-span mapping.
4. Render the board from the validated sequence, not from an unrelated whole-step draw field.
5. Current implementation: start a write unit at the first matched provider word boundary, then reveal its text proportionally across the segment interval. Target contract: map each spoken word/phrase to semantic board events and reveal only the corresponding grapheme/token/operation. Do not claim exact word-level synchronization until this mapping is implemented and measured.
6. Derive playback, seeking, pause/resume, speed and active-step state from the audio element timeline.
7. If mapping is incomplete, use an honest step-level fallback and show no false word-sync indicator.
8. Keep learner follow-up anchored to the exact sequence item/step and preserve the student's question.

## Quality and safety gates

- No generated text or formula is executed as code. KaTeX remains trust-disabled; graph computation continues through the existing validated graph path.
- The model must not create new mathematical facts solely to make the animation smoother. The sequence may only reorganize content already present in the step.
- A deterministic validator checks sequence ordering, required fields, length limits, and consistency with the step's existing board content.
- Native Bengali educators review textbook terminology, pronunciation, prosody, and teaching order. Code-mixed English, numerals, operators, units and abbreviations are separate evaluation strata.
- Timing quality is measured against human-labelled reference audio: word coverage, median/95th-percentile onset error, and segment-to-board onset error.
- UI evaluation includes reduced motion, keyboard controls, screen-reader semantics, mobile low-memory devices, interruption, network failure and audio cache limits.

## Why this architecture is more professional

It separates pedagogical intent from rendering and audio mechanics. The model authors the lesson; a strict contract validates it; the voice provider supplies timing evidence; the player schedules visual changes against the audio timeline. This prevents the UI from guessing what a formula means, and lets the same lesson sequence power captions, board writing, replay, accessibility and learner questions.

## Research references

- Microsoft Speech synthesis WordBoundary events provide audio offsets and input character positions; the service notes that synthesis events can arrive before playback and must be synchronized by the caller: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-speech-synthesis
- Web Audio currentTime is an audio timeline intended for scheduling and visualization, not a wall-clock timer: https://developer.mozilla.org/en-US/docs/Web/API/BaseAudioContext/currentTime
- W3C WebVTT defines timed cues and time-aligned metadata, a useful interoperable model for captions and segment metadata: https://www.w3.org/TR/webvtt/
- MDN documents track as a way to associate timed text tracks with audio/video: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/track

## Current status

Implemented in the audited main snapshot (56bb17cee4f6416a10aa33e1bd8664a921ac86aa): AI lesson prompts request ordered write/pronounce/explain units; the normalizer rejects missing, malformed or board-inconsistent sequences; the browser timeline narrates each unit's pronunciation and explanation; provider word boundaries are mapped to source-text spans; the board unit begins at the first matched word boundary and then reveals proportionally across the segment; captions follow the active segment. Node tests cover synthetic timeline/unit-start behavior and partial-alignment fallback; Playwright covers a mocked audio/API path. These tests do not prove natural-provider timing accuracy or per-word-to-grapheme/board-operation alignment. Legacy persisted lessons remain readable through their existing say/draw fields, without synthetic sequence generation. Remaining gates: native-speaker teaching review, human-labelled real-provider timing evaluation, Bangla grapheme-safe reveal, exact word-to-board-event mapping, browser/device testing and graph/diagram-specific progressive rendering.


## Teacher pacing and visual density

New lesson prompts explicitly prohibit chat-style paragraph dumps. They require short board lines, small ordered write units, pronunciation of the exact unit, and one brief explanation of why that unit is being written before proceeding. The player does not show the complete `say` fallback before playback for sequence-based lessons; it reveals only the active narration segment. The final board display retains the existing KaTeX rendering for complete math expressions. The board uses a smaller Bengali type scale and tighter line spacing. Legacy lessons without a sequence remain readable, but do not claim progressive word-level teaching.

Voice IDs are not guessed: the current Bangladesh Bengali voice IDs are verified against Microsoft's published voice catalogue. A voice-generation failure now returns a safe diagnostic category (dependency missing, timeout, unavailable voice ID, provider unreachable, missing alignment, empty audio, or generic provider error) without exposing raw provider exception text or credentials. The actual runtime cause still needs to be checked against the returned diagnostic and deployment logs.


## 8. Voice-to-board synchronization — current implementation boundary

The runtime now supports provider word timestamps and word-timed captions. Edge TTS boundaries and Piper phoneme/sample alignments are mapped to source spans; the API converts Python code-point offsets to browser UTF-16 offsets. Exact boundaries are retained and missing boundaries are estimated with an alignment notice.

The board is not yet synchronized at semantic word/fragment granularity. Each sequence unit combines pronounce and explain into one spoken segment, and the write string is revealed by proportional character progress across that entire segment. It can therefore continue writing while the explanation is spoken.

Bangla safety gaps:
- the board reveal uses UTF-16 String.slice rather than grapheme clusters;
- provider word normalization strips combining marks and may collapse distinct Bangla words;
- math-symbol normalization is not language-aware;
- mixed Bangla-English narration uses one voice for the whole lesson;
- voice failure causes all board write units to appear immediately.

Preserve the existing provider word-boundary and caption pipeline. The next design should add a versioned mapping from spoken tokens to board reveal groups, use grapheme-safe segmentation, separate pronunciation from explanation timing, and keep progressive writing available when audio fails. See architecture/169.

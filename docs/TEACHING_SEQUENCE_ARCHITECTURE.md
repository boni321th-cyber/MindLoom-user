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
5. Reveal each write unit only at its corresponding spoken boundary; explanation text follows its own actual word boundaries.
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

Implemented in the current branch: AI lesson prompts now request ordered write/pronounce/explain units; the normalizer rejects missing, malformed, or board-inconsistent sequences; the browser timeline narrates each unit's pronunciation and explanation; board units reveal at the matching provider word boundary; captions follow the active segment. Legacy persisted lessons remain readable through their existing say/draw fields, without synthetic sequence generation. Remaining gates: native-speaker teaching review, actual provider timing error measurement, browser/device testing, and graph/diagram-specific progressive rendering.


## Teacher pacing and visual density

New lesson prompts explicitly prohibit chat-style paragraph dumps. They require short board lines, small ordered write units, pronunciation of the exact unit, and one brief explanation of why that unit is being written before proceeding. Multi-token board lines must be split into 2-4 progressive fragments, each containing at most three tokens; a whole sentence or formula cannot be hidden in one write unit. A single board token spoken as one word has a deterministic one-to-one mapping and needs no explicit map. If either the board fragment or pronunciation contains multiple words, the lesson must include an exact semantic reveal map. The backend also enforces exactly 8 beginner, 6 intermediate or 5 advanced steps before accepting a generated lesson. The player does not show the complete `say` fallback before playback for sequence-based lessons; it reveals only the active narration segment. The final board display retains the existing KaTeX rendering for complete math expressions. The board uses a smaller Bengali type scale and tighter line spacing. Legacy lessons without a sequence remain readable, but do not claim progressive word-level teaching.

Voice IDs are not guessed: the current Bangladesh Bengali voice IDs are verified against Microsoft's published voice catalogue. A voice-generation failure now returns a safe diagnostic category (dependency missing, timeout, unavailable voice ID, provider unreachable, missing alignment, empty audio, or generic provider error) without exposing raw provider exception text or credentials. The actual runtime cause still needs to be checked against the returned diagnostic and deployment logs.

## Grapheme-safe progressive board fallback

The browser uses `Intl.Segmenter` with grapheme granularity for progressive board reveal. If that API is unavailable or throws, `splitGraphemesFallback()` conservatively keeps Unicode combining marks, Bengali virama conjuncts, ZWJ/ZWNJ sequences, emoji skin-tone modifiers, variation selectors and regional-indicator pairs together. The fallback prefers keeping a larger intact cluster over revealing a broken partial character.

Regression coverage includes Bengali vowel signs and conjuncts (`কি`, `প্র`, `ক্ষ`, `ক্‌ষ`), emoji modifier/joiner sequences and flag pairs. This fallback is intentionally conservative; the platform `Intl.Segmenter` remains the primary implementation. These deterministic tests do not replace real-browser/device acceptance or native-speaker review.

## Semantic spoken-word to board-fragment mapping

A sequence unit may now carry an optional ordered `reveal` map. Each entry contains a board fragment (`write`) and the exact spoken word(s) (`spoken`) that explain that fragment. The lesson normalizer accepts the map only when its ordered board fragments reconstruct the unit's `write` tokens and its spoken fragments cover the unit's `pronounce` words in order. The browser independently checks both reconstructions before using the map.

When a valid map exists, the board reveals each mapped fragment only after the corresponding provider word boundary has started; the explanation portion does not continue writing the board. Continuous sentence audio is preserved rather than split into isolated TTS clips. Existing lessons and model outputs without a valid map remain readable through the bounded legacy reveal path; that fallback is not equivalent to semantic word-to-board verification. Provider timing and estimated timing remain distinguishable, and no missing provider source span is fabricated.

## Text-only paced teaching when voice is unavailable

When a learner has no voice session or voice-job creation/playback fails, the board does not reveal every sequence unit at once. The text-only path starts with the step introduction, then reveals one ordered write unit at a time and displays that unit's explanation. The learner can move between lesson steps; previously completed board lines remain visible. The caption control also controls these text explanations. This path keeps the lesson teachable without audio, but it does not claim spoken pronunciation or audio synchronization.

## Provider selection requires complete word alignment

The short Bengali Piper path is accepted only when both Piper's provider-level alignment flag and the mapped source-word coverage are complete. If either check is incomplete, MindLoom attempts Edge TTS before accepting approximate board timing. If Edge TTS also fails, the already-generated short Piper audio may be retained with its incomplete alignment explicitly reported; it is not labelled exact. Long Bengali narration uses chunked Edge TTS for provider word events. If that path fails, the player can use the paced text-only fallback.

A captured, unreviewed smoke sample (765 source characters) showed why this gate is needed: Piper generated audio quickly but supplied 84 mapped boundaries for 130 spoken words and marked alignment incomplete; Edge TTS supplied 130 boundaries and marked alignment complete, with higher generation latency. This is one technical smoke sample, not a voice-quality score or a general provider benchmark. Human/native-speaker review and repeated timing measurements are still required before making naturalness or quality claims.

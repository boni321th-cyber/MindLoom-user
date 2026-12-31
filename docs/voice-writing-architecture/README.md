# MindLoom Voice & Writing Intelligence Architecture

Status: research-backed design. Implement in independently testable batches.
Branch: work/voice-writing-sync-correction.

## 1. Product outcome

MindLoom should sound like a patient, skilled Bangladeshi classroom teacher—not a generic reader. It must pronounce Bengali naturally, preserve intelligible English technical terms inside Bengali explanations, explain mathematical notation in speech without corrupting visible formulas, and reveal board writing in synchronization with actual audio.

Optimize five outcomes independently:
1. Pedagogical delivery: discourse-aware phrasing, pauses, emphasis, pace, question intonation, and continuity.
2. Pronunciation: Bengali grapheme/phoneme behavior, conjuncts, vowel signs, proper names, numerals, units, symbols, abbreviations, and English technical vocabulary.
3. Language mixing: Bengali and English spans with correct language identity and a consistent teacher voice.
4. Synchronization: audio-derived timestamps mapped to exact source spans; estimates must never be labelled exact.
5. Reliability and affordability: provider abstraction, caching, bounded work, fallback behavior, and no mandatory heavyweight model in the free-tier runtime.

## 2. Research evidence and design implications

### Bengali TTS and normalization
- BanglaKontho reports a verified 20-hour single-speaker audiobook corpus, Bangla-specific normalization, and an MB-iSTFT-VITS experiment reporting 4.46 naturalness MOS and 9.5% WER. Removing its normalizer degraded reported naturalness and intelligibility. Normalization is therefore a first-class quality component.
- The corpus is reported as CC BY-NC 4.0 and must not be assumed suitable for commercial product training. Audiobook prosody is not identical to classroom conversation.
- Bangla G2P research includes dictionary-based encoder-decoder methods and morphology/syllabification-aware rule systems. Their results are dataset-dependent, not guarantees for MindLoom.
- Bengali text matching must preserve Unicode combining marks. The existing normalization regression fix must remain covered.

Implication: build a tested, source-span-preserving normalizer and pronunciation layer. Do not transliterate every English term or classify language by Unicode script alone. Preserve visible text separately from spoken text.

### Bengali-English code-switching
- Indic bilingual TTS research reports better handling of bilingual utterances than monolingual systems in tested Hindi-English and related Indic pairs.
- Mixlingual G2P work reports better Hindi-English pronunciation by explicitly modelling language-specific phonetic inventories rather than forcing every pronunciation into an English phoneset.
- These findings support language-aware pronunciation and bilingual evaluation, but are not direct proof of a specific Bengali-English provider's quality.

Implication: represent speech as ordered language spans and pronunciation overrides. Prefer one provider voice capable of coherent multilingual speech. Do not switch voices word-by-word by default. If a provider cannot handle mixed text, test phrase-level segmentation and voice continuity before adopting it.

### Long-form prosody and teacher delivery
- Multi-sentence TTS research finds that longer textual context and stronger contextual text features can improve cross-sentence prosody and coherence.
- Long-form TTS evaluation warns that isolated-sentence ratings do not fully represent paragraph-level listening experience.
- Audiobook evidence is useful for discourse continuity, but classroom teaching also needs question/answer turns, explanatory emphasis, and cognitive pauses.

Implication: plan narration from lesson structure, not isolated TTS calls. Encode instructional intent (definition, derivation, worked example, warning, question, recap) and desired delivery. This is generic lesson metadata, not topic-specific voice-engine logic.

### Evaluation
MOS alone is insufficient to establish superiority among strong systems. Use blind paired comparisons, native-speaker review, language-specific pronunciation checks, and long-form samples. Automated ASR WER is useful but has an error floor and may hide localized errors; it cannot be the sole quality gate.

## 3. Current repository baseline (audited)

Active implementation:
- src/engines/voice_engine.py: Piper Bengali synthesis/alignment, Edge-TTS word boundaries, optional Gemini TTS path, caching, and source-span mapping.
- api/index.py: authenticated lesson voice endpoints and job handling.
- app/lesson-audio.mjs: browser timeline, provider boundary indexing, fallback estimates, and board reveal.
- app/page.tsx: lesson player integration.

Current behavior and gaps:
- Bengali short passages prefer local Piper bn_BD-google-medium; Edge-TTS is used for English and fallback/longer cases.
- Optional Gemini is selected by MINDLOOM_VOICE_PROVIDER=gemini; it returns no provider word boundaries, so browser timing falls back to estimates.
- One language is currently selected for the whole narration track. There is no verified per-span Bengali-English language plan.
- Calm-teacher style prompting is only on the optional Gemini path. Piper and Edge-TTS do not share an equivalent expressive control interface.
- Provider word boundaries and Piper phoneme-derived boundaries are metadata, not a substitute for manually checked reference alignment.
- Browser fallback is explicitly approximate and must remain visibly distinguished from exact alignment.

The previous synchronization batch is complete on this branch. GitHub Actions run 52902763558 passed unit tests, web build, and migration validation; topic benchmark was skipped. This does not certify naturalness or human pronunciation quality.

## 4. Target architecture

### Layer A — Teaching Speech Planner
Input: validated lesson graph / narration units. Output: provider-neutral speech plan.

Each utterance should carry:
- utterance_id
- visible_text (what is displayed / written)
- spoken_text (what is pronounced)
- language_spans[] (source start/end, language tag, optional locale)
- pronunciation_overrides[] (exact source span and spoken form, reason/category)
- teaching_intent (explain, define, derive, example, ask, recap)
- prosody (pace class, pause intent, emphasis spans, question/continuation intent)
- source_map from every spoken span back to original visible/source text.

The planner must not invent facts or rewrite lesson meaning. It may add spoken expansions for notation only when deterministic and reversible through source mapping. Ambiguous tokens remain unchanged and are flagged for evaluation.

### Layer B — Multilingual Pronunciation Intelligence
Pipeline:
1. Unicode normalization preserving Bengali combining marks.
2. Locale/script/context-aware language-span detection.
3. Deterministic normalization for digits, dates, decimals, units, currency, abbreviations, and mathematical symbols.
4. Bengali G2P / dictionary lookup for known words and morphology-sensitive fallback.
5. English pronunciation lexicon for curriculum vocabulary and proper nouns.
6. Ambiguity handling: never silently replace a term if multiple pronunciations are plausible.
7. Produce spoken text plus exact source-span mapping.

Rules:
- Visible board notation remains unchanged unless the lesson itself requests a visual transformation.
- Spoken expansions map to the original symbol/word span.
- No lossy transliteration as global preprocessing.
- Keep a curated, evidence-backed lexicon; no giant dictionary dependency without measured value.
- Add dependencies only after accuracy, license, memory, CPU, startup, and deployment impact are measured.

### Layer C — Provider-neutral Prosody Plan
Provider-neutral intent maps to provider-specific controls only where supported:
- calm teacher persona;
- moderately slow default, selectively slower for difficult concepts;
- natural phrase/sentence pauses;
- gentle emphasis on important terms;
- question intonation;
- consistent speaker identity;
- no theatrical or exaggerated acting.

An adapter must declare which controls it truly supports. Unsupported controls must not be claimed as applied.

### Layer D — TTS Provider Adapters
Candidates:
- Current Piper bn_BD-google-medium baseline (local, bounded, low-cost; listener-test quality).
- Current Edge-TTS voices (Bangladesh locale where available; endpoint reliability and terms are constraints, not an SLA).
- Google Gemini TTS (validate exact current model IDs, Bengali locale quality, billing, availability, output format, and timestamp limitations).
- ElevenLabs Eleven v4 (validate current Bengali support, account access, cost, voice consistency, and commercial terms before integration).

No provider becomes default solely from documentation claims. Compare anonymized matched utterances and human listening. Keep current working fallback until a measured replacement is better and operationally acceptable.

### Layer E — Speech Alignment and Source Mapping
Priority:
1. Provider-native word timestamps when available and verified.
2. Forced alignment using a language-appropriate aligner and exact TTS transcript.
3. Phrase-level synchronization when word alignment is unavailable or low-confidence.
4. Duration/text estimate only as explicitly labelled degraded fallback.

Research candidates, not runtime dependencies yet:
- Montreal Forced Aligner Bengali model: review license and Linux/WSL deployment; benchmark exact generated audio.
- Bangla-Align: verify model availability, reproducibility, license, and deployment constraints.
- Multilingual aligner: only after Bengali-English accuracy is manually measured.

Forced alignment cannot repair an incorrect transcript. Never claim exact alignment when any source token is unmatched. Keep audio time as the sole browser playback clock.

### Layer F — Synchronized Teaching Player
- Board writing follows verified source-aligned pronunciation spans.
- Write lead is small/configurable and should be listener-tested.
- Do not reveal words during a later explanatory clause unless linked to a board operation.
- Grapheme-safe reveal remains mandatory.
- Pause, seek, speed changes, visibility changes, and metadata changes resynchronize from media time.
- Low-confidence timing uses phrase-level reveal, not fake precision.
- Captions and speed controls must not alter source alignment.

## 5. Provider benchmark protocol

### Test-set design
Build a small, real, manually reviewed corpus from actual MindLoom lesson narration patterns. Store source text, intended spoken form, language spans, pronunciation notes, and human reference timestamps separately. Include:
- conversational and formal Bangla;
- যুক্তাক্ষর, কার, ফলা, combining marks;
- Bengali-English technical code-switching;
- Romanized English names and proper nouns;
- numbers, dates, decimals, currency, units, abbreviations;
- equations and symbols;
- questions, emphasis, corrections, recap;
- multi-sentence and multi-minute passages.

Use consented or public-domain text/audio only. Do not copy restricted training corpora into production.

### Human evaluation
Native Bangladesh Bengali listeners, blind to provider identity, score:
- pronunciation correctness;
- intelligibility;
- naturalness;
- Bangladeshi locale/accent fit;
- code-switch fluency;
- teacher-like delivery;
- pacing and pause quality;
- long-form coherence.

Use paired preference comparisons for close systems. Record disagreement and confidence. Voice preference alone does not prove learner comprehension.

### Technical evaluation
Report:
- Bengali word/phoneme error where a validated recognizer or manual transcription exists;
- language-span pronunciation accuracy;
- exact source-token coverage;
- word-boundary error against manual timestamps;
- percentage of words with exact / forced / phrase / estimated timing;
- synthesis latency (cold/warm), real-time factor, audio bytes, cache hit rate;
- CPU, peak memory, model download size, mobile playback behavior;
- provider error/fallback rate and cost per minute under stated usage assumptions.

Establish baseline distributions before setting pass thresholds. Do not invent arbitrary quality scores.

## 6. Cost, privacy, and reliability guardrails

- No mandatory paid provider or always-on heavyweight model for free-tier lesson playback.
- Cache key includes normalized spoken text, language spans, voice/model, prosody settings, and normalizer version.
- Keep provider credentials server-side.
- Bound text length, concurrency, timeouts, model downloads, and alignment jobs.
- Do not upload learner-specific content to third parties unless product privacy policy and provider terms allow it.
- Provider outage must not break lesson text or board access.
- Log provider/fallback state without secrets or personal content.
- Review every voice/model/data license before bundling or redistributing it.

## 7. Implementation batches and acceptance criteria

### Batch 0 — Baseline and contract (completed)
- Audited active provider routes, settings, cache identity, and browser timing.
- Recorded current behavior and known gaps above.
- No provider switch, model download, or production deployment.

### Batch 1 — Speech-plan contract (implemented; CI verification underway)
- Added src/engines/speech_plan.py with immutable SpeechPlan, LanguageSpan, and PronunciationOverride contracts.
- Added conservative Bengali/Latin language-span detection; mixed-script tokens remain undetermined rather than guessed.
- Added source-map validation and explicit pronunciation override support.
- Integrated the plan into VoiceEngine before provider synthesis; existing source-span mapping now consumes the validated plan map.
- Added tests/test_speech_plan.py for language spans, mixed-script ambiguity, contextual numerals, Unicode text, pronunciation overrides, invalid maps, and intent/pace validation.
- Existing provider routing, cache behavior, and public API remain unchanged.
- Acceptance for this batch: transformations require explicit source mapping; unknown tokens are not rewritten; provider selection is not inferred from script spans.
- GitHub Actions run 52904612836: all required jobs passed — 669 Python unit tests, migration validation, browser playback and board-caption E2E, and Next.js production build. Topic benchmark was skipped by workflow.

### Batch 2 — Real Bengali-English benchmark corpus
- Derive reviewed cases from actual MindLoom lesson patterns and record expected pronunciations.
- No synthetic pass/fail placeholders.
- Native Bengali reviewer validation required for pronunciation labels.

### Batch 3 — Provider listening benchmark
- Generate matched clips with Piper, Edge-TTS, Gemini TTS, and Eleven v4 where legitimately available.
- Blind human comparison; record cost/latency/quality.
- No default-provider change without results.

### Batch 4 — Teacher Prosody Planner
- Map lesson intent to provider-neutral pace, pause, emphasis, question controls.
- Verify each adapter's supported controls.
- Compare full lesson passages, not isolated sentences only.

### Batch 5 — Alignment benchmark and integration
- Compare provider boundaries and language-appropriate forced aligners against manual annotations.
- Integrate only an aligner that improves measured accuracy within CPU/memory/license constraints.
- Prefer phrase-level fallback where exact word mapping is indefensible.

### Batch 6 — Player integration and release validation
- Connect speech plan, provider, and verified alignment to existing player without wholesale rewrite.
- Test browser/device controls, failure paths, accessibility, reduced motion.
- Full CI, code review, and explicit approval required before merge/deploy.

## 8. Non-goals and prohibited shortcuts

- Do not train a new foundation TTS model first.
- Do not install every speech/audio library "just in case."
- Do not select providers from marketing claims alone.
- Do not split each English word into a separate voice call.
- Do not map audio by proportional text length and call it exact.
- Do not create fake audio fixtures or dummy quality scores.
- Do not add topic-specific logic to the voice engine; lesson intent is input metadata only.
- Do not delete/replace working provider paths without measured equivalence or improvement.

## 9. Research references

1. BanglaKontho: Closing the Long-Form Gap in Bangla Text-to-Speech — https://scispace.com/papers/banglakontho-closing-the-long-form-gap-in-bangla-text-to-9z8rdyppptlr
2. On Improving Code Mixed Speech Synthesis with Mixlingual Grapheme-to-Phoneme Model — https://scispace.com/papers/on-improving-code-mixed-speech-synthesis-with-mixlingual-4sb1dwg0kf
3. Code-switching in Indic Speech Synthesisers — https://scispace.com/papers/code-switching-in-indic-speech-synthesisers-1kkalmtq8x
4. An Encoder-Decoder Based Grapheme-to-Phoneme Converter for Bangla Speech Synthesis — https://scispace.com/papers/an-encoder-decoder-based-grapheme-to-phoneme-converter-for-2l1hxw5acx
5. Simple and Effective Multi-sentence TTS with Expressive and Coherent Prosody — https://scispace.com/papers/simple-and-effective-multi-sentence-tts-with-expressive-and-2v71nn9w
6. Refining the Evaluation of Speech Synthesis: Blizzard Challenge 2023 — https://scispace.com/papers/refining-the-evaluation-of-speech-synthesis-a-summary-of-the-3jo0pn0h6e6s
7. Evaluating Long-form Text-to-Speech — https://scispace.com/papers/evaluating-long-form-text-to-speech-comparing-the-ratings-of-50ni7klqff
8. Improving Prosody Modelling with Cross-Utterance BERT Embeddings — https://scispace.com/papers/improving-prosody-modelling-with-cross-utterance-bert-3bz4feq3ex

Research is a design input, not proof that a model, corpus, or provider is licensed, affordable, or suitable for MindLoom production. Revalidate documentation and licenses before implementation.

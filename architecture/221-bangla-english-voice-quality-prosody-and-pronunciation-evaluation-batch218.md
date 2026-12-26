# Bangla/English Voice Quality, Prosody & Pronunciation Evaluation Architecture

**Document ID:** MINDLOOM-ARCH-VOICE-221  
**Research batch:** 218  
**Status:** IN_RESEARCH / DRAFT — provider audit and evaluation design only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive finding

Current voice code supports multiple synthesis paths:
- Piper Bengali model bn_BD-google-medium, with phoneme alignment;
- Edge TTS bn-BD-NabanitaNeural for Bengali and en-US-AriaNeural for English, with provider word-boundary events;
- optional Gemini TTS models/voice, with no word-level timestamps.

Current defaults:
- Edge rate, pitch and volume are +0%;
- Piper voice length scale is configurable;
- Gemini style prompt requests warm, clear, moderately slow teacher delivery;
- only Bengali/English language choice is mapped by the voice engine;
- UI exposes playback speed and captions, but no user-selectable voice profile was found;
- deterministic text normalization replaces only a small set of symbols (+, =, ×, ÷, −, ²) and two Bengali spelling variants;
- no native-speaker or educator voice-quality evaluation was found;
- current tests mock providers and audio; they prove code behavior, not pronunciation/naturalness.

A technically valid MP3 and word-boundary list do not prove a good teacher voice. Provider selection must be based on blind human evaluation for Bangla and English, not alignment metadata alone.

## 2. Current provider inventory

| Provider | Current use | Alignment | Strength | Limitation |
|---|---|---|---|---|
| Piper bn_BD-google-medium | Preferred for short Bengali narration; local model download/load | Phoneme/sample alignment mapped to word spans | Local generation after model load; no external TTS request for synthesis | Bengali only in current config; model cold-start/RAM and naturalness need measurement |
| Edge TTS bn-BD-NabanitaNeural | Bengali fallback/long narration | Provider WordBoundary events | Native word timestamps; broad phrase synthesis | External service; fixed voice; current rate/pitch/volume are neutral |
| Edge TTS en-US-AriaNeural | English narration | Provider WordBoundary events | Native word timestamps | US accent only; no current accent selection |
| Gemini TTS (optional env path) | Optional cloud provider | No provider word boundaries | Expressive voice/style prompt | Cloud cost/rights; alignment is coarse/none unless separate alignment pipeline is added |

The default voice is not a user-selected personal preference. Keep speaker choice separate from playback speed.

## 3. Bangla voice evaluation dimensions

Evaluate:
- native Bangladesh Bengali pronunciation;
- standard colloquial classroom delivery, not overly formal or theatrical;
- vowel/consonant clarity and aspiration;
- retroflex/dental distinctions where meaningful;
- conjunct consonants and loanwords;
- Bangla numerals and Arabic digits;
- English technical terms inside Bangla sentences;
- Bangla-English code-switching;
- mathematical symbols, equations, fractions, roots and exponents;
- chemical formulas, element names and units;
- punctuation, question intonation and sentence-final cadence;
- natural pause placement and emphasis;
- warm, calm teacher tone without robotic reading;
- stable pace at normal and slow playback.

Do not assume that a generic Bengali voice is automatically suitable for Bangladesh classroom teaching. Accent, vocabulary and pronunciation must be reviewed by native speakers.

## 4. English voice evaluation dimensions

Evaluate:
- intelligibility and consonant/vowel accuracy;
- technical vocabulary and abbreviations;
- mathematical/scientific notation;
- names and proper nouns;
- natural phrase stress and intonation;
- pause placement and rate;
- accent preference (current default en-US-AriaNeural);
- teacher-like warmth, clarity and patience;
- long-form listening fatigue.

Do not mix accent preference with correctness. A different accent can be acceptable if intelligible and explicitly selected.

## 5. Deterministic notation-to-speech layer

AI-generated pronounce text is not a substitute for a deterministic notation policy. Build a versioned transform registry for:
- integers, decimals, negatives, percentages and scientific notation;
- fractions, ratios, roots, powers and subscripts;
- algebra variables and Greek letters;
- units and unit prefixes;
- chemical formulae and reaction arrows;
- dates, time, currency and coordinates;
- punctuation and sentence boundaries;
- code identifiers and acronyms.

Each transform record:
- source notation/token;
- spoken form by language/locale;
- context rule;
- ambiguity state;
- pronunciation source/reviewer;
- version;
- source-span mapping.

Examples must be context-aware:
- H2O may be spoken as "H two O" in a formula lesson, not always translated to "water";
- x² may be "x squared" / "এক্সের বর্গ";
- 1/2 may be "one half" / "এক-দ্বিতীয়াংশ" depending on context;
- m/s may be "meters per second" / "মিটার প্রতি সেকেন্ড".

If notation is ambiguous, ask/choose a declared teaching convention; do not invent a pronunciation.

## 6. Prosody and teacher-style control

A voice profile should define:
- locale and voice ID;
- target rate range;
- pitch/volume defaults;
- pause policy;
- emphasis policy;
- sentence/phrase segmentation;
- technical-term pronunciation overrides;
- speaking style (calm teacher, neutral narrator, energetic presenter);
- model/provider version.

Avoid one global "slow" rate for every sentence. Use phrase-level pacing:
- slower for a new definition or difficult transformation;
- short pause after writing a formula;
- natural pause before a worked step;
- slightly faster for recap only if intelligibility remains high.

Rate/pitch adjustments must be evaluated for the actual provider. Browser playback speed is not equivalent to native TTS prosody; it changes the audio after synthesis.

## 7. Human evaluation protocol

Use ITU-T P.800/P.808 as methodological references for subjective listening evaluation, adapted to educational TTS.

### 7.1 Rating dimensions (1–5 anchored scale)
- intelligibility;
- pronunciation correctness;
- naturalness;
- prosody/intonation;
- pacing and pause quality;
- teacher warmth/patience;
- technical notation correctness;
- accent/locale fit;
- long-form listenability.

Use a separate overall preference rating. Do not collapse all dimensions into one unexplained MOS.

### 7.2 Raters
- native Bangladesh Bengali speakers for bn-BD;
- bilingual Bangla-English subject educators for technical lessons;
- English-proficient educators/native listeners for English;
- separate pronunciation reviewers for formula/technical vocabulary.

Use at least three independent ratings for initial screening; determine larger sample size through pilot variance and confidence-interval/power analysis. Raters must be blinded to provider/model where possible and audio order randomized.

### 7.3 Test material
Stratify by:
- short/long sentences;
- Bangla-only, English-only and code-switched;
- numerals, dates, currency, percentages;
- equations and symbols;
- chemistry formulae;
- proper nouns and unfamiliar terms;
- question/command/definition/example/recap;
- common Bangla phonetic contrasts;
- punctuation and clause complexity;
- normal and slow playback.

Maintain a reviewed gold transcript and pronunciation target for every item. Test sentences must be original or rights-cleared; do not copy copyrighted textbook passages.

### 7.4 Statistical reporting
Report:
- mean and median per dimension;
- confidence intervals;
- inter-rater agreement (ordinal-aware measure);
- per-language, per-domain and per-phonetic-category performance;
- pairwise preference with randomized A/B order;
- failure and unusable-audio rate.

Do not call objective ASR WER/CER a substitute for native-speaker pronunciation review. ASR may share model biases and can miss prosody/teaching quality.

## 8. Alignment quality evaluation

Track separate metrics:
- provider boundary coverage;
- mapped source-span precision/recall;
- monotonicity and overlap errors;
- unmatched token rate;
- write-token ↔ pronunciation-token mapping coverage;
- grapheme-safe reveal correctness;
- seek/pause/speed consistency;
- phrase/segment fallback proportion.

Alignment statuses:
- exact_word;
- mapped_phrase;
- phrase;
- segment;
- estimated;
- none.

Exact_word requires exact provider speech boundary plus an explicit write-token mapping. A provider timestamp alone is not enough.

## 9. Provider selection and fallback policy

Choose provider by:
1. language/locale support;
2. blind native-speaker quality;
3. technical pronunciation accuracy;
4. prosody and teacher style;
5. alignment capability;
6. latency/cold-start;
7. resource/cost;
8. data rights and privacy.

Fallback rules:
- if preferred provider fails, use a provider that has passed the same language quality gate;
- re-check AUDIO_TTS rights before external fallback;
- if alignment is unavailable, keep voice only if the UI can honestly label coarse/none and preserve board readability;
- do not resynthesize solely to fabricate timestamps;
- no provider is default solely because it emits word boundaries.

## 10. Voice dataset and regression suite

Create versioned, rights-cleared evaluation sets:
- Bangla pronunciation set;
- English pronunciation set;
- code-switch set;
- mathematical notation set;
- scientific notation set;
- prosody/teacher tone set;
- long-form listening set;
- alignment set.

Each item has source text digest, target spoken form, locale, phonetic/notation tags, reviewer and version. Provider/model changes trigger the relevant regression subset.

CI:
- unit tests for transforms and source-span mapping;
- mocked provider tests for failure/fallback;
- no live TTS on every commit;
- small manual/periodic live voice suite with cost cap;
- native-speaker review for provider/model upgrades.

## 11. Current limitations and required decisions

- No current voice selection UI; server chooses fixed voices by language.
- No evidence that Edge/Piper/Gemini outputs have been evaluated by Bangladeshi educators/native speakers.
- Gemini optional path has no word timestamps and may incur external cost.
- Piper phoneme alignment needs independent validation against spoken output.
- Edge word-boundary events do not establish write-to-speech alignment.
- Current symbol normalization is incomplete.
- Cache and voice profile versioning must include transform dictionary version and pronunciation overrides.
- Guest voice remains disabled; keep that boundary until quota/abuse/privacy policy is approved.

## 12. External standards and research

- ITU-T P.800: methods for subjective determination of transmission quality. https://www.itu.int/rec/T-REC-P.800
- ITU-T P.800.1: MOS terminology distinguishes listening/talking/conversational quality and subjective vs objective/model-derived scores. https://www.itu.int/rec/T-REC-P.800.1
- ITU-T P.808 (06/2021): in-force crowdsourced subjective speech-quality evaluation guidance, complementary to laboratory testing. https://www.itu.int/rec/T-REC-P.808-202106-P/en
- ITU-T P.835: subjective diagnostic method for speech quality and signal/noise/overall quality. https://www.itu.int/rec/T-REC-P.835
- Unicode UAX #29: grapheme cluster boundaries for safe multilingual text segmentation. https://www.unicode.org/reports/tr29/

## 13. Status

**IN_RESEARCH / DRAFT.** No provider quality test, native-speaker study, voice selection UI, pronunciation dictionary or TTS configuration change was made. Mocked audio tests are not voice-quality evidence.

No source code, tests, prompt, dependency, voice model, API, database, worker, merge or deployment changed.

**Next:** Batch 219 — end-to-end lesson-generation evaluation and real learner study design: content correctness, teaching quality, accessibility, retention and transfer across 25 subjects.

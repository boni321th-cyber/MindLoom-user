# 109 — Bengali Piper Voice Profile & Phoneme-to-Word Alignment Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 106  
**Document ID:** MINDLOOM-PIPER-ALIGNMENT-109  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source/model-card audit; no audio generated or human listening test performed  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Scope:** bn_BD Piper model metadata, 16-speaker inventory, inference parameter mismatch, Bengali teacher-voice selection, phoneme-to-word mapping correctness and synchronized board quality gates.  
**Change type:** Documentation only. No model download, audio generation, code, test, dependency, database, merge or deployment changed.

---

## 0. Executive conclusion

The configured Piper voice is a useful local Bengali baseline, but its current voice selection and alignment are not yet validated for the desired calm teacher experience.

Verified public model metadata:
- voice ID: bn_BD-google-medium;
- language metadata: Bengali Bangladesh (bn_BD), also model card mentions bn_IN;
- quality: medium;
- sample rate: 22,050 Hz;
- 16 speakers;
- model card states Piper 1.5+;
- model card default inference noise_scale=0.5 and noise_w=0.333;
- model was retrained from hifi_tts_92 in the current repository history.

Current MindLoom source:
- defaults to speaker_id 0;
- defaults length_scale to 1.12;
- hardcodes noise_scale 0.667;
- hardcodes noise_w_scale 0.333;
- maps phoneme sample alignments to source words by independently phonemizing each whitespace-delimited token and greedily searching forward through the utterance phoneme sequence.

Important findings:
1. The code's noise_scale 0.667 differs from the current model card's stated default 0.5. This may change voice variation/noise; no A/B quality evaluation has been run.
2. The model has 16 speaker IDs, but only speaker 0 is selected by default. There is no evidence that speaker 0 is the best calm teacher voice.
3. The word-boundary algorithm is greedy token-by-token phoneme sequence search, not a full-utterance forced alignment algorithm.
4. alignment_complete=true means every token found a phoneme sequence; it does not prove that the selected timestamps are accurate.
5. A repeated phoneme sequence later in the sentence could be matched to a token whose earlier phoneme sequence was missed, creating possible timing drift while later tokens still map.
6. The code has no human-adjudicated Bengali word-alignment accuracy corpus.

No audio quality, latency, pronunciation or alignment precision benchmark was performed.

---

## 1. Public model metadata

Sources:
- [Piper bn_BD Google medium model card](https://huggingface.co/rhasspy/piper-voices/blob/main/bn/bn_BD/google/medium/MODEL_CARD)
- [Piper voices.json metadata](https://huggingface.co/rhasspy/piper-voices/blob/main/voices.json)
- [Model retraining commit e9ab671](https://huggingface.co/rhasspy/piper-voices/commit/e9ab671f2a0e50a701b34361136ba3e6a3a9eb0c)

Model card facts:
- Language: bn_BD, with bn_IN also noted.
- Speakers: 16.
- Quality: medium.
- Sample rate: 22,050 Hz.
- Training: fine-tuned from the US English hifi_tts_92 base model.
- Default inference settings: noise_scale 0.5 and noise_w 0.333.
- Requires Piper 1.5 or higher.

The voices.json metadata maps 16 speaker IDs:
- 00737 → 0
- 01232 → 1
- 02194 → 2
- 03042 → 3
- 00779 → 4
- 01701 → 5
- 0834 → 6
- 1010 → 7
- 3108 → 8
- 3713 → 9
- 3958 → 10
- 4046 → 11
- 4811 → 12
- 5958 → 13
- 9169 → 14
- rm → 15

These IDs are technical speaker labels. Do not infer sensitive identity attributes or voice characteristics from the numeric IDs or training labels. Evaluate only the audio output and licensed metadata.

The Hugging Face main branch is mutable. This metadata is descriptive evidence, not a production pin. The model revision and file hashes must be captured in a reviewed manifest (see Batch 104).

---

## 2. Current MindLoom inference configuration

Source: src/engines/voice_engine.py, _generate_piper_with_alignment.

Current behavior:
- PIPER_SPEAKER_ID environment variable; default 0.
- PIPER_LENGTH_SCALE environment variable; default 1.12.
- noise_scale hardcoded 0.667.
- noise_w_scale hardcoded 0.333.
- Piper loaded with include_alignments=True.
- sentence chunks are synthesized and phoneme sample counts are used to recover timing.

### 2.1 Parameter mismatch

The model card states noise_scale=0.5 and noise_w=0.333. MindLoom currently uses noise_scale=0.667 and noise_w_scale=0.333.

This does not prove the current voice is worse. It does mean the deployed configuration differs from the model card recommendation and has no recorded A/B evidence.

Required experiment:
- hold speaker, text, model digest and runtime constant;
- compare noise_scale 0.5 versus 0.667;
- compare length_scale 1.0 versus 1.12;
- keep noise_w_scale 0.333 initially;
- collect multiple outputs for stochastic variance;
- use blind human ratings for intelligibility, naturalness, calmness, pronunciation and fatigue;
- measure word-alignment stability and output duration;
- do not choose a parameter solely from one short sentence.

Parameter values should be versioned in a VoiceProfile manifest rather than scattered environment variables and hardcoded constructor arguments.

### 2.2 Environment validation

PIPER_SPEAKER_ID is parsed as int without an explicit 0–15 check in the inspected method. PIPER_LENGTH_SCALE is parsed as float without an explicit finite/positive/range policy at this call site.

Required:
- validate speaker ID against the pinned model's actual speaker_id_map;
- validate length_scale as finite and within an owner-approved measured range;
- record the chosen speaker and synthesis settings in audio provenance;
- reject invalid configuration at startup/readiness, not halfway through a learner request.

Do not set final parameter ranges without benchmark and voice reviewer approval.

---

## 3. Current phoneme-to-word alignment algorithm

Source: src/engines/voice_engine.py, _piper_sentence_boundaries.

Observed steps:
1. Split source text into whitespace-delimited tokens using Unicode regex.
2. Strip a set of surrounding punctuation from each token.
3. Convert Piper phoneme alignment objects into a sequential phoneme/sample timeline.
4. For each source token, call voice.phonemize(token) independently.
5. Search forward from the current cursor for the first exact matching phoneme subsequence.
6. Map the first/last matching phoneme sample offsets to a word offset/duration.
7. Continue searching after the matched subsequence.
8. Set alignment_complete true when every token has a match.

Positive properties:
- uses actual phoneme sample durations, not character-count timing;
- retains source_start/source_end spans;
- preserves monotonic search cursor;
- reports incomplete alignment when some tokens cannot be mapped;
- handles punctuation stripping without deleting original source text spans.

### 3.1 Correctness risks

**A. Greedy subsequence matching**

The algorithm selects the first matching phoneme subsequence after the cursor. If a token's expected phonemes are absent or differ from the utterance-level phonemization, but a similar sequence occurs later, it may match a later word's sound.

**B. Word-isolated versus sentence-context phonemization**

The audio alignment sequence comes from sentence synthesis, while the expected phonemes are generated by phonemizing each word independently. Punctuation, context, abbreviations and phonemizer normalization can make these sequences differ.

**C. Completeness is not accuracy**

alignment_complete only verifies that all tokens were matched. It does not compare the selected boundary to a human reference, detect a wrong repeated-word match, or measure timing error.

**D. Partial alignment fallback**

The frontend estimates timing for unmatched words. That is acceptable only if the state remains ESTIMATED and the UI does not claim exact synchronization. A partially aligned sentence should not be represented as fully exact.

**E. Source span semantics**

Bengali Unicode grapheme clusters can contain multiple code points. The source offsets are code-point positions, not grapheme-cluster indices. This is appropriate for Python string slicing, but frontend rendering/highlighting must use the correct offset conversion (UTF-16 code units) and preserve whole grapheme clusters.

---

## 4. Required alignment algorithm evaluation

Do not replace the current algorithm blindly. Compare it against:

1. Current greedy phoneme subsequence matcher.
2. Full-utterance phoneme sequence alignment with dynamic programming.
3. A validated forced aligner, if a Bengali-compatible model and license are available.

The evaluation corpus must include:
- Bengali conjunct consonants;
- dependent vowel signs and diacritics;
- nukta and chandrabindu;
- punctuation and sentence boundaries;
- repeated identical words;
- short function words;
- numbers, decimals and units;
- mathematical symbols after pronunciation normalization;
- Bengali-English code switching;
- abbreviations and scientific terms;
- long compounds;
- missing/extra phonemes;
- source text changed by prepare_text;
- zero-width joiner/non-joiner only where curriculum text legitimately contains them.

Human annotators should mark word start/end timestamps on the actual generated audio, not on the source text alone.

Metrics:
- word-boundary coverage;
- start-time absolute error;
- end-time absolute error;
- median/p90/p95 timing error;
- monotonicity violations;
- word overlap/gap rate;
- wrong-token alignment rate;
- exact/estimated/unmatched ratio;
- per-category error (Bangla, English, code-switch, number, formula).

No pass threshold is assigned until the teaching/UX reviewer defines the acceptable visual lag.

---

## 5. Voice profile evaluation for a calm teacher

All 16 speaker IDs should be treated as candidates, not assumed interchangeable.

A blind evaluation should use identical:
- model digest;
- text;
- synthesis settings;
- audio normalization;
- loudness;
- output codec.

Corpus:
1. Bangla concept explanation.
2. Calm step-by-step instruction.
3. Formula and unit pronunciation.
4. English technical term inside Bangla sentence.
5. Number/decimal and negative sign.
6. Punctuation, comma and pause.
7. Long paragraph.
8. Repeated words and names.
9. Bangla vowel/conjunct-heavy words.
10. Student encouragement and clarification phrase.

Human rating dimensions:
- intelligibility;
- Bangladeshi Bengali acceptability;
- naturalness;
- calm teacher tone;
- pacing and pauses;
- pronunciation consistency;
- fatigue/listening comfort;
- perceived robotic artifacts.

Do not select the most expressive voice automatically. The product asks for calm, clear teacher narration, not theatrical emphasis.

---

## 6. Model license and training-data provenance

The model card lists OpenSLR 37 with Attribution-ShareAlike 4.0 International and CMU Indic resources with a separate CMU license.

Required before distribution:
- verify the exact model card at the pinned revision;
- preserve required attribution and notices;
- review model and training data terms separately;
- confirm whether model weights can be redistributed in the intended deployment;
- record license evidence in the model manifest.

The repository-level MIT label does not erase dataset-specific attribution/share-alike or CMU notice requirements. No legal approval is inferred.

---

## 7. Required regression tests

### Model profile
- all configured speaker IDs are within the pinned model map;
- invalid speaker ID fails readiness;
- length_scale NaN/Infinity/zero/negative/out-of-policy values are rejected;
- model card settings and chosen override are recorded;
- changing speaker/model/settings invalidates audio cache.

### Alignment
- repeated words do not shift later token boundaries;
- all source tokens map to the correct phoneme region;
- incomplete matches are marked partial/estimated;
- source_start/source_end preserve Bengali code points;
- frontend UTF-16 mapping highlights the correct full grapheme cluster;
- no boundary points outside the audio duration;
- boundaries are monotonic and non-overlapping unless explicitly justified.

### Quality
- human-adjudicated speaker comparison;
- fixed parameter A/B;
- Bengali scientific vocabulary;
- long-form narration fatigue;
- audio quality across chunk boundaries;
- no unexplained pronunciation change between cached and uncached runs.

---

## 8. Readiness state

| Area | State |
|---|---|
| bn_BD medium model metadata | PUBLICLY DOCUMENTED |
| 16 speaker inventory | PUBLICLY DOCUMENTED |
| Default speaker quality selection | NOT EVALUATED |
| Model card noise_scale | 0.5 |
| MindLoom noise_scale | 0.667 |
| length_scale default | 1.12; no A/B evidence |
| Speaker ID range validation | NOT EXPLICIT AT CALL SITE |
| Phoneme-derived word timestamps | IMPLEMENTED |
| Alignment accuracy against human references | NOT MEASURED |
| Greedy matcher false-alignment rate | UNKNOWN |
| Bengali grapheme highlight accuracy | NOT BENCHMARKED |
| Model/license approval | NOT RECORDED |

---

## 9. Next sequence

1. Pin exact model/config revision and hashes (Batch 104).
2. Add a versioned VoiceProfile manifest with explicit speaker/settings.
3. Run blind 16-speaker Bengali evaluation on a locked corpus.
4. A/B the model card noise_scale=0.5 against MindLoom's 0.667 setting.
5. Build a human word-alignment corpus with repeated words and Bangla Unicode cases.
6. Compare greedy matching with full-utterance dynamic programming and a licensed forced aligner.
7. Measure alignment error and UI highlight correctness before claiming synchronized writing.
8. Keep exact provider, phoneme-derived, forced, estimated and unavailable alignment states distinct.

**Final status:** IN_RESEARCH / DRAFT. Piper provides a credible local Bengali synthesis baseline, but voice choice and phoneme-to-word timestamp accuracy are not yet proven for a professional teacher-writing experience.

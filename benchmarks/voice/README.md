# Real MindLoom Bengali-English TTS Benchmark

Status: corpus intake and validation only. No provider has been scored.

## Non-negotiable evidence rule

Every benchmark item must come from a real MindLoom lesson, not a hand-written demonstration, test fixture, synthetic placeholder, or generated benchmark sentence. Keep original lesson provenance outside the public corpus; store only a stable, non-reversible source fingerprint. Do not include learner names, email addresses, account IDs, prompts containing personal data, or private student records.

The repository currently contains voice unit-test strings, but those are test inputs—not evidence of real learner-facing lesson text. They are explicitly excluded from this corpus.

## Corpus format

corpus.jsonl is UTF-8 JSON Lines: one independently reviewable narration item per line. It is intentionally not populated until real lesson material has been securely exported and reviewed.

Each record must contain:
- id: stable corpus-local identifier (not a database/user identifier).
- source_ref_sha256: SHA-256 fingerprint of the source lesson reference, never the raw reference.
- source_kind: mindloom_generated_lesson or mindloom_curated_lesson.
- source_permission: project_owned or explicitly_authorized.
- visible_text: exact user-visible narration from the real lesson.
- spoken_text: exact canonical text that every provider receives in the matched comparison.
- language_spans: manually reviewed spans in Python Unicode code-point offsets over visible_text.
- tags: observed linguistic/teaching phenomena, not a checklist to fabricate.
- review: native Bangladesh Bengali reviewer status and review date. Do not claim reviewed until a human has reviewed it.
- notes: optional factual annotation about ambiguous pronunciation or normalization.

Do not paraphrase visible_text to make a provider perform better. If deterministic normalization changes what is spoken, preserve it in spoken_text and document the transformation in the annotations. The exact same spoken_text must be passed to all four providers.

## Intake and validation

Run:

    python -m benchmarks.voice.validate_corpus --corpus benchmarks/voice/corpus.jsonl

Use --strict-coverage only after the corpus contains real lesson material. It checks whether the corpus actually covers the planned phenomena; it does not generate or add samples.

A record is rejected if provenance/permission is missing, text is empty, source fingerprint is malformed, language spans are out of range/overlapping, or likely direct personal identifiers are present. A successful validation means only that the corpus is structurally admissible—not that the pronunciation annotation is correct.

## Planned comparison protocol

1. Freeze the corpus and publish its SHA-256 digest before synthesis.
2. Pass identical spoken_text to Piper, Edge-TTS, Gemini TTS, and Eleven v4. Record exact model/voice IDs, API/library versions, region, generation settings, request timestamp, and failures.
3. Do not let one provider receive corrected or provider-optimized text unless that is a separately labelled experiment.
4. Randomize opaque sample/provider filenames for blind listening. Keep the key separately.
5. Use native Bangladesh Bengali listeners for pronunciation, intelligibility, Bangladesh locale fit, code-switch fluency, teacher-like delivery, pace, and long-form coherence. Report individual ratings and disagreement; do not fabricate a MOS.
6. Record cost, latency, audio duration, real-time factor, audio size, cache behavior, and alignment type/coverage.
7. Report missing credentials, failed requests, and unsupported features as unavailable—not as zero-cost or zero-error.

### Alignment caveat

Piper phoneme-derived boundaries and Edge word events are provider metadata. Gemini currently returns audio without word timestamps in MindLoom's adapter. ElevenLabs documents character-level alignment for its timestamped Text-to-Dialogue endpoint; character timing is not automatically equivalent to word-level source alignment. All timestamps must be independently checked against the actual audio before being called exact.

## Provider research snapshot (2026-12-31)

| Candidate | Verified capability | Benchmark caveat |
|---|---|---|
| Piper bn_BD-google-medium | Existing local Bangladesh Bengali baseline; model card lists bn_BD and bn_IN, 16 speakers, medium quality. | Single Bengali model is not a proven mixed-language teacher voice. Record exact model checksum/config and speaker. |
| Edge-TTS | Existing adapter returns WordBoundary events; voice catalogue is runtime-discoverable. | Uses an unofficial community client to an online Edge speech service; availability/terms are not a production SLA. Record exact voice short name and client version. |
| Google Gemini TTS | Google Cloud documents bn-BD as GA for Gemini-TTS. Current repository default model is gemini-3.8-flash-tts. | Existing adapter has no word timestamps. Record voice, location, model, style prompt, billing and request metadata. |
| Eleven v4 | ElevenLabs documents Bengali among v4's supported languages; Text-to-Dialogue supports timestamped output. | Verify account/API access, exact model/voice IDs, endpoint compatibility and commercial terms before implementation. Character alignment must be mapped and validated; no voice quality claim follows from language listing. |

## Current blocker

No verified real lesson export or native-listener review dataset is present in this repository. The corpus therefore remains empty by design. Do not substitute test fixtures or invent sample lessons. Once an approved export is supplied through the project's secure workflow, curate it, validate it, freeze its digest, and only then run synthesis.

## Next batch

After the real corpus is admitted:
- implement a benchmark-only provider runner that bypasses MindLoom's production fallback chain, so each provider's success/failure and audio are measured independently;
- capture provider-specific metadata and audio artifacts outside Git;
- collect blind human listening results;
- only then design Teacher Prosody Planner controls from observed errors and supported provider capabilities.


## References

- Piper Bangladesh Bengali model card: https://huggingface.co/rhasspy/piper-voices/blob/main/bn/bn_BD/google/medium/MODEL_CARD
- Piper CLI and voice model usage: https://github.com/hawkhai/piper-tts/blob/main/docs/CLI.md
- Edge-TTS upstream client and supported command/API behavior: https://github.com/rany2/edge-tts
- Edge-TTS PyPI release/version: https://pypi.org/project/edge-tts/
- Google Cloud Gemini-TTS language support and model guide: https://docs.cloud.google.com/text-to-speech/docs/gemini-tts
- Google Cloud Gemini 3.8 Flash TTS model details: https://docs.cloud.google.com/gemini/platform/models/gemini/3-8-flash-tts
- Google Cloud TTS pricing: https://cloud.google.com/text-to-speech/pricing
- ElevenLabs v4 model overview and Bengali support: https://elevenlabs.io/docs/overview/models
- ElevenLabs Text-to-Dialogue API: https://elevenlabs.io/docs/overview/capabilities/text-to-dialogue
- ElevenLabs timestamped Text-to-Dialogue API response: https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps
- ElevenLabs API pricing: https://elevenlabs.io/pricing/api

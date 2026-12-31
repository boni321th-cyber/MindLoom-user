# Real MindLoom Bengali-English TTS Benchmark

Status: real-lesson capture tooling is implemented; no lesson has been captured and no provider has been scored yet. The GitHub Actions capture job is opt-in and does not spend model quota on ordinary pushes.

## Non-negotiable evidence rule

Every benchmark item must come from a real response produced by MindLoom's normal lesson-generation API. The benchmark corpus must never contain hand-written narration, demonstration sentences, unit-test fixtures, synthetic placeholders, or fabricated provider output.

Generated records are labelled `mindloom_generated_lesson` and carry explicit `MindLoom /api/lesson` provenance. They are project-generated teaching outputs—not historical learner lessons. The capture tool does not impersonate a student, read old student records, or save a learning session.

The repository's existing unit-test strings and 215-prompt subject benchmark are not voice-corpus evidence. A prompt/topic is only a request to the live lesson engine; the captured narration itself must be the exact output returned by that engine.

## Generate the corpus from MindLoom itself

The capture tool calls the same `POST /api/lesson` endpoint used by the application. It does not call a separate mock generator and does not write any lesson content itself.

Start the current backend locally:

    pip install -r requirements.txt
    uvicorn api.index:app --host 127.0.0.1 --port 8000

Then capture the four initial subject lessons:

    python benchmarks/voice/capture_mindloom_lessons.py --api-base-url http://127.0.0.1:8000

Alternatively, run GitHub Actions → **MindLoom voice benchmark lesson capture** → **Run workflow**. That job starts the normal FastAPI app in an isolated runner using the repository's existing `GROQ_API_KEY` secret, generates the same four lessons, and uploads the JSONL as a workflow artifact. If the secret is unavailable, the workflow fails closed and generates nothing.

The default topics are:
- Mathematics: linear equations and equivalent operations.
- Physics: Newton's second law.
- Biology: photosynthesis (how plants make food using light).
- Computer Science: binary search.

These are topic requests, not benchmark narration samples. MindLoom generates the complete lesson through its regular question router, Global Core/orchestrator and AI lesson generator. The capture request explicitly asks for natural Bangladesh Bengali in every spoken field, English only for necessary technical terms, no Latin transliteration of Bengali, no repeated wording, and concise six-step lessons. These are learner-facing request constraints—not manually authored lesson content. The capture script extracts the exact ordered `say`, `pronounce` and `explain` fields from each successful API response.

To override a topic or add a second topic for a subject, repeat `--topic`:

    python benchmarks/voice/capture_mindloom_lessons.py --api-base-url http://127.0.0.1:8000 --topic mathematics="quadratic equations" --topic biology="cellular respiration"

The default capture destination is `artifacts/voice-benchmark/generated-lessons.jsonl`, which is ignored by Git. Generated lesson content and audio must stay out of source control. The script appends successful records; use a fresh output file for a new capture batch if you need a clean corpus snapshot.

The backend must have its normal `GROQ_API_KEY` configured. Each topic is a real model request and consumes the backend provider's quota/budget. The capture tool waits 65 seconds between requests by default to stay within MindLoom's default guest limit of three lesson requests per minute; change `--delay-seconds` only when the backend uses a different limit. The capture tool never reads or prints API credentials. It does not resubmit a failed subject request, avoiding accidental duplicate generation charges; the normal MindLoom AI engine still uses its configured model fallback order. Missing provider configuration, rate limits, or generation failures are reported as unavailable; no substitute sample is written.

## Provenance and review

Each generated record stores:
- a SHA-256 fingerprint of the canonical lesson output, not a student/account identifier;
- source kind `mindloom_generated_lesson` and permission `project_owned`;
- generator endpoint, API origin, API version, exact generator revision (GitHub commit when run in Actions), lesson model ID, timestamp, requested subject/topic/level;
- the subject actually selected by the router, orchestration status and reported engine names;
- lesson title and content hash;
- exact narration text and source offsets for provisional Bengali/Latin script spans.

The span detector is reused from MindLoom's provider-neutral `speech_plan`. Its output is provisional script classification, not a human pronunciation annotation. Every new record starts with `review.status = pending`. A native Bangladesh Bengali reviewer must verify the narration, language spans, code-switch labels and pronunciation-sensitive terms before the record is admitted to the frozen benchmark corpus. Add observed tags only after review; never fill coverage tags just to satisfy a checklist.

The tool does not write directly into `corpus.jsonl`. Review the generated file, then copy only approved records into the canonical corpus. Keep any private source material and reviewer identity outside the public corpus; use a non-identifying reviewer code.

## Corpus format

`corpus.jsonl` is UTF-8 JSON Lines: one independently reviewable narration item per line. It remains empty until actual MindLoom lesson output has been generated and reviewed.

For matched-provider comparison, `spoken_text` must be exactly equal to `visible_text`. If a separate pronunciation-normalization experiment is later introduced, it must preserve a source map and be stored as a separately labelled experiment—not silently substituted into the baseline.

Validate structural integrity:

    python -m benchmarks.voice.validate_corpus --corpus artifacts/voice-benchmark/generated-lessons.jsonl

Require human review before provider comparison:

    python -m benchmarks.voice.validate_corpus --corpus benchmarks/voice/corpus.jsonl --require-reviewed

Use `--strict-coverage` only after human reviewers have tagged the phenomena actually observed. Validation proves structural admissibility only; it does not prove factual accuracy, natural pronunciation, or language-span correctness.

## Planned comparison protocol

1. Freeze the reviewed corpus and publish its SHA-256 digest before synthesis.
2. Pass identical `spoken_text` to Piper, Edge-TTS, Gemini TTS, and Eleven v4. Record exact model/voice IDs, API/library versions, Piper model SHA-256, Gemini style hash/region, Edge rate/pitch/volume, Eleven output format, request timestamp, and failures.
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

## Provider-isolated matched-text runner

After real MindLoom lessons have been captured and a Bangladesh Bengali reviewer has marked the records `reviewed`, run:

    python benchmarks/voice/run_provider_benchmark.py --corpus benchmarks/voice/corpus.jsonl

The runner refuses pending/rejected records. It calls each provider directly and bypasses the production `generate_voice_with_alignment` fallback chain. Thus a Piper failure cannot silently turn into Edge audio, and every provider result has its own explicit status. For a first audio-only smoke test before human review, `--allow-pending-for-smoke-test` accepts only `pending` records and marks the manifest `unreviewed_smoke_only_not_for_scoring`. Rejected records remain blocked. This mode is only for producing auditionable audio; it must not be used to publish provider quality scores.

All providers receive the same source narration. To stay within the Eleven v4 Text-to-Dialogue API's documented 2,000-character request limit, the runner splits only at whitespace into identical source-preserving chunks (maximum 1,800 characters). Concatenating the chunks exactly reproduces the original narration. This is a matched-chunk comparison, not a claim that any provider retained full-document prosodic context. Each chunk records source offsets and a text hash.

Credentials and configuration:
- Piper: no API credential; the official `bn_BD-google-medium` model is downloaded into the ignored artifact cache.
- Edge-TTS: no API credential; uses the repository's existing `bn-BD-NabanitaNeural` voice by default. The upstream community client/service caveat still applies.
- Gemini: requires `GOOGLE_CLOUD_PROJECT` and working Google Application Default Credentials; model/voice/region/style use the same `VoiceEngine.gemini_tts_settings()` configuration as MindLoom.
- Eleven v4: requires `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID`; calls the timestamped Text-to-Dialogue endpoint directly with `model_id=eleven_v4`.

A missing credential is `unavailable`; a configured provider that fails at runtime is `error`. The runner never falls back to another provider or rewrites narration. Gemini audio is kept as WAV; Piper, Edge and Eleven output MP3. Audio and manifests are written under the ignored `artifacts/voice-benchmark/` directory. Large provider caches (including the Piper model) live temporarily outside that directory and are removed after each provider run. The manifest records corpus hash, identical text hashes, model/voice/client metadata, audio SHA-256, file sizes, duration, latency, optional real-time factor and available alignment data. MP3 duration is measured with `ffprobe` when installed; otherwise it remains null rather than being estimated. Eleven character-level alignment is not silently relabelled as word alignment.

Example with an explicit output directory:

    python benchmarks/voice/run_provider_benchmark.py --corpus benchmarks/voice/corpus.jsonl --output-dir artifacts/voice-benchmark/provider-runs

The runner may incur provider charges. The opt-in capture workflow passes optional Google and ElevenLabs repository secrets only to the isolated job; missing credentials are recorded as `unavailable`. Confirm the intended provider credentials/budget before configuring paid-provider secrets.

## Current status and next batch

Two successful real MindLoom capture runs are available as GitHub Actions artifacts:
- [Run 52909457298](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52909457298): three structurally valid lessons (Mathematics, Physics and Computer Science).
- [Run 52910250792](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52910250792): two structurally valid lessons (Mathematics and Biology).

The second run is the latest capture using the stricter learner-facing Bengali prompt. It confirms that the normal lesson API can generate Mathematics and Biology records, but it does not establish that all four subjects are reliably capturable: Physics and Computer Science did not produce valid records in this run. The two second-run records include API version, generator commit, model ID, routed subject, engine status, source text and SHA-256 provenance. All records in both runs remain `review.status=pending`; the canonical `corpus.jsonl` is still empty.

The latest isolated provider run used the exact two narration strings from run 52910250792:
- Piper: success for both; model `bn_BD-google-medium`. Phoneme-derived word alignment was complete for Mathematics and incomplete for Biology.
- Edge-TTS: success for both; voice `bn-BD-NabanitaNeural`. Word-boundary events were returned for each.
- Gemini: unavailable because `GOOGLE_CLOUD_PROJECT` was not configured.
- Eleven v4: unavailable because `ELEVENLABS_API_KEY` and/or `ELEVENLABS_VOICE_ID` were not configured.

These are audio availability/alignment observations, not quality scores. The manifest is explicitly marked `unreviewed_smoke_only_not_for_scoring`. Audio and manifests are retained in workflow artifacts (7-day retention); no lesson text or audio is committed to Git. MP3 duration remains null where `ffprobe` is not installed, rather than being estimated.

The latest generated narration still contains material pedagogical and language-quality defects. Mathematics narration repeats phrases and describes an equation incompletely. Biology includes a malformed pronunciation-like string (`সূর্য-ল-ক`), redundant explanation, and a mismatch between the visible explanation and scientific accuracy (for example, oversimplifying the photosynthesis products). The script-based language-span detector labels the output provisionally; it is not a human review. These samples must not enter the scored corpus.

Next:
- inspect the two latest lessons against their visible board content and scientific/mathematical correctness; reject or keep pending any defective record;
- improve lesson generation through the actual MindLoom lesson engine (not by editing benchmark narration), with evidence-based prompt/schema fixes and focused regression tests;
- generate valid outputs for all four subjects and preserve every successful response immediately;
- obtain native Bangladesh Bengali review before admitting records to the frozen corpus;
- rerun the same-text provider comparison on the approved corpus;
- collect blind listening ratings for pronunciation, intelligibility, code-switch fluency and teacher-like delivery;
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
- ElevenLabs API pricing: https://elevenlabs.io/pricing/api\n- Groq supported-model table, including documented model completion limits and Developer-plan rate limits: https://console.groq.com/docs/models\n- Groq API reference and model-specific reasoning options: https://console.groq.com/docs/api-reference\n

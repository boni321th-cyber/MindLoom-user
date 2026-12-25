# 108 — TTS Provider Cost, Bengali Coverage, Alignment & Operational Contract Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 105  
**Document ID:** MINDLOOM-TTS-PROVIDER-CONTRACT-108  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — provider and code-path audit; no provider request or audio benchmark executed  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Scope:** default provider selection, Piper local model, Edge-TTS online service, Gemini 3.8 TTS, Bengali coverage, alignment, billing, dependencies and free-tier compatibility.  
**Change type:** Documentation only. No code, API call, audio generation, dependency, test, database, merge or deployment changed.

---

## 0. Executive conclusion

MindLoom currently has three TTS paths with very different guarantees:

1. **Piper:** local/offline Bengali synthesis with phoneme-derived alignment. No per-request cloud TTS charge, but consumes CPU/RAM and downloads a model. It is the best candidate for a strict $0 API-cost baseline, subject to model license, hash pinning, resource and pronunciation evaluation.
2. **Edge-TTS:** Microsoft Edge online TTS service accessed through the third-party edge-tts package. It can return WordBoundary timing, but it is an online service accessed through a community package, not the Azure Speech API contract. No Microsoft API SLA, guaranteed quota, price schedule or production availability commitment was established in this research. Treat it as best-effort, not a guaranteed free production service.
3. **Gemini 3.8 Flash TTS:** current Google TTS model supports Bangla and expressive narration, but it is paid and has no free usage allowance on the current pricing page. It returns audio without word timestamps in the current adapter. It is not configured in the committed Render manifest and is opt-in through MINDLOOM_VOICE_PROVIDER=gemini.

**Current Render default:** render.yaml does not set MINDLOOM_VOICE_PROVIDER or GOOGLE_CLOUD_PROJECT. Therefore the Gemini path is not configured by the committed deployment manifest. The normal provider path uses Piper for Bengali and Edge-TTS for English/fallback.

For the user's strict $0 goal, Gemini must remain disabled unless an explicit budget is approved. Piper should be the default Bengali provider after model/license/resource checks; Edge-TTS should remain an optional best-effort fallback with clear operational caveats. The learner-facing writing/voice synchronization contract must distinguish exact provider alignment from estimated timing.

---

## 1. Actual provider selection in current source

Source: src/engines/voice_engine.py, generate_voice_with_alignment and gemini_tts_settings.

### 1.1 Default path when MINDLOOM_VOICE_PROVIDER is unset

- Bengali narration up to PIPER_MAX_TEXT_CHARS (default 900): Piper local synthesis with phoneme-derived word boundaries.
- Long Bengali narration: chunked Piper path, with Edge-TTS fallback if Piper chunk generation fails.
- English narration: Edge-TTS path with WordBoundary events.
- Edge-TTS chunking is used for long narration.
- Gemini is not automatically selected by the default path.

### 1.2 Explicit Gemini path

When MINDLOOM_VOICE_PROVIDER=gemini:
- call Gemini 3.8 TTS first;
- if Gemini fails, continue through the existing Piper/Edge fallback path;
- the code requires GOOGLE_CLOUD_PROJECT;
- the code creates genai.Client(enterprise=True, project=..., location=...);
- default model is gemini-3.8-flash-tts;
- only gemini-3.8-flash-tts and gemini-3.8-flash-lite-tts are accepted;
- default voice is Kore;
- default location is global;
- default style is a Bangladeshi Bengali classroom-teacher instruction for Bangla text;
- Gemini output is treated as WAV and cached;
- Gemini adapter returns an empty word-boundary list and alignment_complete=false.

### 1.3 Render configuration

Committed render.yaml:
- Python 3.12.0;
- free web service;
- installs requirements.txt only;
- no MINDLOOM_VOICE_PROVIDER;
- no GOOGLE_CLOUD_PROJECT;
- no GOOGLE_CLOUD_LOCATION;
- no separate voice worker.

Therefore Gemini cannot be considered configured or production-ready from the committed deployment manifest. The actual live Render environment was not inspected because the connected Render workspace is not the MindLoom deployment workspace.

---

## 2. Provider comparison

| Dimension | Piper local | Edge-TTS | Gemini 3.8 Flash TTS |
|---|---|---|---|
| Execution | local model/native inference | remote Edge online service | remote Google Cloud Gemini TTS |
| Bengali | bn_BD Google medium model | bn-BD NabanitaNeural configured | Bangla listed as supported |
| English | not primary configured model | en-US AriaNeural configured | supported |
| Per-request cloud TTS charge | none | no public API price contract established | paid |
| Local CPU/RAM | high relative to simple API work; measure | low local synthesis CPU, network I/O | low local synthesis CPU, network I/O |
| Word timing | phoneme-derived | WordBoundary events | no boundaries returned by current adapter |
| Long narration | chunked Piper, fallback Edge | chunked Edge | current adapter unary request; model token limit applies |
| Model/data supply chain | downloaded ONNX + JSON model | remote service/provider | Google API and cloud project |
| Offline operation | yes after model download | no | no |
| Production SLA | local model/runtime only | not established by package docs | Google Cloud service terms/quotas apply |
| $0 suitability | strongest candidate, CPU cost remains | best-effort only; not a contractual free tier | not compatible with strict $0 |
| Exact board sync | possible with phoneme alignment, must measure | provider word boundaries, must validate mapping | no exact word alignment; estimated fallback only |

---

## 3. Piper Bengali model — language and licensing

Current model path:
- rhasspy/piper-voices;
- bn/bn_BD/google/medium;
- model ID bn_BD-google-medium;
- 16 speakers listed in model metadata;
- 22,050 Hz sample rate in model card;
- medium quality.

Model card:
- https://huggingface.co/rhasspy/piper-voices/blob/main/bn/bn_BD/google/medium/MODEL_CARD

The model card lists:
- OpenSLR 37 dataset with Attribution-ShareAlike 4.0 International;
- CMU Indic resources with a separate CMU license;
- Piper 1.5 or higher requirement.

The repository-level Hugging Face model card labels the repository MIT, but the individual voice model card describes upstream training-data and CMU license conditions. Do not infer that the complete voice/model has only MIT obligations. Preserve model-specific license provenance and review the actual model artifact, card and source dataset terms.

Strengths:
- no per-character API billing;
- offline inference after download;
- phoneme alignment is available in the Piper integration;
- Bengali Bangladesh locale is explicitly represented.

Risks:
- local model may not sound as natural as cloud TTS;
- phoneme-derived timing is not automatically word-level accuracy; mapping phonemes back to source words must be tested;
- ONNX inference may consume a substantial fraction of the 512 MiB free web-service memory;
- current model URL is mutable main and has no SHA-256 verification (see Batch 104);
- cache and lock lifecycle are unbounded;
- model license obligations need review.

---

## 4. Edge-TTS — online service and contract caveat

The edge-tts project describes itself as a Python package that uses Microsoft Edge's online text-to-speech service:
- https://pypi.org/project/edge-tts/
- https://github.com/rany2/edge-tts

It supports listing Edge voices, rate/volume/pitch and audio/subtitle output. The current MindLoom adapter uses WordBoundary events from Edge-TTS.

Important distinction:
- edge-tts is not the same integration as the official Azure AI Speech SDK/API;
- package availability does not create a Microsoft service SLA;
- the research did not identify a published Microsoft API quota, price guarantee or production availability contract for this unofficial integration;
- service protocol/voice availability can change independently of MindLoom releases.

Recommendation:
- classify Edge-TTS as best-effort fallback, not a guaranteed free production dependency;
- isolate it behind ProviderAdapter;
- record provider error/voice ID/version and fallback state;
- use strict timeout and bounded output;
- never promise that Edge-TTS is free, unlimited or permanent;
- test fallback behavior when the service blocks, changes protocol or returns no boundaries.

---

## 5. Gemini 3.8 TTS — capabilities and billing

Official Google documentation:
- https://docs.cloud.google.com/gemini/platform/models/text-to-speech
- https://docs.cloud.google.com/gemini/platform/models/gemini/3-8-flash-tts
- https://docs.cloud.google.com/text-to-speech/docs/gemini-tts
- https://cloud.google.com/model-garden/pricing
- https://cloud.google.com/text-to-speech/pricing

### 5.1 Model support

Google's current model docs list:
- gemini-3.8-flash-tts;
- gemini-3.8-flash-lite-tts.

Bangla is included in the supported language table. Google describes Flash as higher fidelity/expressive and Flash-Lite as cost-efficient/high-volume. The current model page lists:
- 8,192 input tokens;
- 16,384 output tokens;
- streaming support;
- audio output formats and supported sample rates;
- locations global, us and eu.

The current adapter uses unary generate_content, not streamGenerateContent. It receives a complete audio object and stores a WAV file. Streaming is a possible future memory/latency improvement but does not itself solve word alignment.

### 5.2 Billing

Current Google pricing page (checked 2026-12-25):
- Gemini 3.8 Flash TTS has no free usage allowance on the listed pricing table;
- pricing page shows promotional rates through December 31, 2026;
- it lists text input and audio output as separately billed modalities;
- the pricing table lists higher rates from January 1, 2027.

The Google model documentation identifies the model as GA, while the pricing page still labels the promotional price period as Preview. Treat this as a documentation-stage/pricing-label inconsistency and re-check before enabling.

Strict $0 conclusion:
- do not enable Gemini TTS by default;
- do not assume the user's Groq free API budget covers Google TTS;
- do not rely on a free usage quota for Gemini 3.8 TTS;
- if enabled later, require per-user/day character and audio budget, hard monthly budget, provider spend alerts and a kill switch.

### 5.3 Alignment limitation

The current MindLoom adapter returns no word boundaries for Gemini. The frontend therefore uses estimated timing for unmatched words. This does not satisfy an exact word-by-word synchronized teacher writing contract.

Possible future routes:
- forced alignment using a separate validated aligner;
- provider with native word timestamps;
- use Gemini only for non-synchronized audio, while preserving Piper/Edge for synchronized board narration.

Do not claim exact word synchronization from Gemini TTS alone.

---

## 6. Dependency placement and free-tier architecture

Current base requirements include google-genai even though:
- Gemini provider is opt-in;
- Render manifest does not configure the Gemini project;
- default voice path uses Piper/Edge.

Recommendation:
- move google-genai to an optional gemini-tts dependency group;
- install it only in a worker/service where Gemini is explicitly enabled;
- keep the base API free of unused cloud-provider SDK dependencies;
- keep provider adapter loading lazy;
- ensure a missing optional provider package yields a clear PROVIDER_UNAVAILABLE state and falls back only under an approved policy.

Piper dependencies remain needed for default Bengali local voice, but their native memory/CPU cost must be measured. Edge-TTS is a network client, not a local speech model.

---

## 7. Provider routing policy proposal

Provider selection must be policy-based, not an uncontrolled exception chain.

Suggested policy:
1. Bengali short/medium synchronized narration: Piper first, if model hash/license/target readiness are approved.
2. English synchronized narration: Edge-TTS only as best-effort until a stable contracted provider is selected; verify actual boundary coverage.
3. Long Bengali narration: chunked Piper in a bounded worker; Edge fallback only if user accepts approximate/variable provider behavior.
4. Gemini: disabled by default under $0 policy; opt-in only with explicit budget.
5. If a provider returns no word boundaries, mark alignment_state=ESTIMATED or UNAVAILABLE; never label it EXACT.
6. Fallback must record original provider failure and actual provider used.
7. Provider choice must not silently change lesson text or semantic pronunciation.

A stable provider response envelope should include:
- provider_id;
- provider_model_id/version;
- voice_id;
- language/locale;
- audio_codec/sample_rate/channels;
- audio_duration_ms;
- alignment_state: EXACT_PROVIDER, PHONEME_DERIVED, FORCED_ALIGNMENT, ESTIMATED, NONE;
- boundary_count;
- source-text digest;
- audio digest;
- provider error/fallback reason;
- cost estimate/actual usage if provider returns usage metadata.

---

## 8. Required provider quality benchmark

No voice quality or speed benchmark was run in this audit.

Use a human-adjudicated Bengali/English corpus:
- standard Bangla teacher explanations;
- Bangladeshi place/person/science terms;
- equations and mathematical symbols;
- numbers, decimals, units and formula pronunciation;
- code-switching Bangla/English;
- punctuation, abbreviations and long sentences;
- repeated lesson paragraphs for cache consistency.

Measure:
- intelligibility and pronunciation error;
- Bangladeshi accent acceptability;
- prosody/pauses and teacher-like calmness;
- naturalness and speed;
- source-text coverage;
- exact word-boundary precision/recall;
- audio duration and output bytes;
- cold model load and warm synthesis latency;
- peak RSS and CPU;
- fallback frequency;
- provider error rate;
- cost per 1,000 characters / per lesson where applicable.

Blind human evaluation should compare providers without telling raters which model generated each clip. Do not treat a model's own self-evaluation as ground truth.

---

## 9. Required tests and release gates

### Piper
- pinned model/config revision and SHA-256;
- model license evidence;
- Bengali corpus pronunciation;
- phoneme-to-word boundary precision/recall;
- target Python 3.12 Linux import/inference;
- max input memory/CPU and output bytes;
- cancellation confirms process exit.

### Edge-TTS
- provider protocol/voice availability smoke;
- WordBoundary presence/coverage;
- network timeout and service unavailable fallback;
- no assumption of unlimited/free use;
- client handles changed voice IDs/no-boundary response.

### Gemini
- verify cloud project, region and billing;
- explicit budget and kill switch;
- model ID availability;
- Bengali corpus quality;
- 8,192 input token limit enforced before request;
- response byte/duration cap;
- no exact-alignment claim;
- no request without budget authorization.

### Cross-provider
- identical normalized narration text;
- fallback provenance;
- same source-text digest;
- no duplicate billing on retry where provider supports idempotency;
- output schema stable across providers;
- audio and alignment metadata bind to exact digest.

---

## 10. Owner decisions

1. Is Gemini TTS prohibited under strict $0, or can the owner approve a capped paid provider?
2. Is Edge-TTS acceptable as best-effort only, given no identified Microsoft API SLA/quota contract?
3. Should Piper remain the default Bengali voice after human quality evaluation and resource benchmark?
4. Should exact board synchronization be mandatory, allowing a lower-naturalness provider if it has better alignment?
5. Is estimated timing acceptable for a separate audio-only mode, while synchronized board mode requires exact/phoneme/forced alignment?
6. Should google-genai be moved out of base requirements and installed only when Gemini is enabled?
7. Who approves the Piper model/data license interpretation and model revision?

No owner choice is inferred.

---

## 11. Readiness state

| Provider | Language | Cost policy | Alignment | Deployment state |
|---|---|---|---|---|
| Piper | Bengali (Bangladesh) | local/no per-request API charge | phoneme-derived | default candidate; hash/license/resource gates open |
| Edge-TTS | Bengali/English | no contractual free API quota established | provider WordBoundary | best-effort online fallback |
| Gemini 3.8 TTS | Bangla + broad multilingual | paid; no free usage allowance shown | none in current adapter | opt-in only; Render project not configured |

**Final status:** IN_RESEARCH / DRAFT. The $0 default should be local Piper for Bengali after evidence gates, Edge-TTS only as best-effort fallback, and Gemini disabled unless an explicit paid budget is approved. Exact board synchronization remains a separate release gate.

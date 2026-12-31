# Voice Engine Reliability and Teaching Alignment

## Current implementation

- Short Bengali narration prefers the local Piper bn_BD-google-medium model and uses its phoneme alignment metadata; longer Bengali narration uses bounded chunking with a provider fallback. English narration uses Edge-TTS WordBoundary events. Provider selection and timestamps are not evidence of native-speaker pronunciation quality.
- Audio and raw boundary metadata are cached together under content-addressed SHA-256 keys. Cache writes use temporary files and atomic renames.
- Provider offsets are expressed in 100-nanosecond ticks and converted to seconds only at the API boundary.
- Speech preparation verbalizes mathematical symbols in the selected language (for example, Bengali "=" as "সমান" and English "=" as "equals") while retaining a source-span map. Provider word events are mapped from prepared speech back to the exact original source spans, including expanded symbols and leading whitespace. Unicode letter, number and combining-mark categories are retained during matching, so Bengali vowel signs and virama are not stripped into false word collisions. The backend marks alignment complete only when every original source token has an exact mapped span; the browser independently verifies full span coverage before trusting the flag. Unmatched events receive no fabricated source span.
- The learner UI preloads one lesson narration track before playback, so the first play action is initiated by a direct user click. Its active board timeline uses audio media time and provider word boundaries. A board unit advances during its own pronounce phrase, not throughout the following explanation; grapheme segmentation prevents Bangla conjuncts and emoji from being split during incremental writing.
- When provider alignment is incomplete, the UI estimates missing word times from the audio duration and text position. This is a degraded approximation, not exact word-level synchronization, and the learner is shown a notice.
- One language is currently selected for the whole narration track. Mixed Bengali-English speech is not yet split into language-specific segments, so code-switched names and technical terms still need dedicated pronunciation evaluation.
- The calm-teacher style instruction is available on the optional Gemini TTS path. Piper and Edge-TTS use fixed provider voices/rate settings; provider choice alone does not guarantee the same prosody or a native-speaker-approved Bengali reading.
- The Edge-TTS fallback uses Microsoft's Bangladesh-locale bn-BD-NabanitaNeural for Bengali and en-US-AriaNeural for English. The existing generate_voice interface remains available for older callers.
- The voice route requires an authenticated student, has a separate per-user rate limit, and stores its cache under /tmp by default for serverless filesystem compatibility.

## Reliability and provider limits

Edge-TTS is a community client for a consumer speech endpoint, not a contractual Azure Speech API integration. It depends on network access, endpoint availability, provider voice behavior, and service-side protocol compatibility. No SLA, guaranteed free quota, or permanent availability is claimed. The voice route returns a normal service error when synthesis is unavailable; lesson text remains available.

Browser SpeechSynthesisUtterance boundary events are not a reliable cross-browser foundation because MDN marks the boundary event as limited availability. When provider timestamps are missing, MindLoom currently uses a visibly disclosed duration/text-position estimate for the remaining words; this must never be described as exact synchronization.

## Bengali voice choice

Microsoft's current voice catalogue identifies bn-BD-NabanitaNeural and bn-BD-PradeepNeural as Bangla (Bangladesh), while bn-IN-TanishaaNeural is Bengali (India). MindLoom now defaults to the Bangladesh-locale female voice. This is a locale correction, not evidence that its pronunciation, prosody, or teacher tone has passed native-speaker evaluation.

## Model research

- Xeven7/tiny-swara reports a 4.5M-parameter, 8.24 MiB INT8 ONNX model and CPU inference results on two threads. Its model card also reports limitations in code-mixed English, names, numbers, and prosodic variation, and says it does not provide frame-level streaming. It is a possible low-resource offline candidate, not integrated.
- AI4Bharat IndicF5 supports Bengali but uses a substantially heavier research model pipeline and reference-audio conditioning; it is not a good default for a free, low-CPU API tier without measured hardware and license checks.
- A Bangla Montreal Forced Aligner model can provide word/phone timestamps but is about 61 MiB for its acoustic model and is published under CC BY-SA 4.0. It is not needed for generated Edge-TTS audio that already provides word events, and should not be added to the base runtime.
- ONNX Runtime Web supports browser CPU/WASM and selected WebGPU paths, but hardware/browser support differs. Any future on-device TTS must benchmark cold model download, RAM, CPU, battery, and mobile compatibility before activation.

## Required evaluation before claiming natural teacher voice

1. Native Bangladeshi Bengali listeners review pronunciation, prosody, pacing, stress, and clarity.
2. Include code-mixed English, proper names, numerals, mathematical notation, abbreviations, and long explanations.
3. Compare both available Bangladesh-locale voices; choose by measured learner preference rather than assumptions.
4. Test audio boundary alignment against manual reference annotations. Report the percentage of words mapped and timing error; do not equate provider metadata with human-perceived perfect sync.
5. Test current Chrome/Edge, Firefox, Safari where available, Android low-memory devices, pause/resume, seek, speed changes, interruption, and provider failure.
6. Measure synthesis latency, audio bytes, cache hit rate, CPU, memory, and provider failure rate under realistic concurrency.

## Research references

- MDN SpeechSynthesisUtterance boundary event: https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisUtterance/boundary_event
- Edge-TTS stream and WordBoundary implementation: https://github.com/rany2/edge-tts/blob/master/src/edge_tts/communicate.py
- Microsoft language and voice support: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support
- tiny-swara model card: https://huggingface.co/Xeven7/tiny-swara
- IndicF5 model card: https://huggingface.co/ai4bharat/IndicF5
- Bangla forced aligner model card: https://huggingface.co/chaos24/montreal_forced_aligner_bangla
- ONNX Runtime Web deployment guide: https://onnxruntime.ai/docs/tutorials/web/build-web-app

## Honest status

The backend and learner UI now carry provider word timestamps into the browser and use them for writing progression when source-token alignment is complete. This does not establish natural pronunciation, zero-latency playback, perfect timing on every device, or an always-available free voice provider. Human listening tests and device/browser validation remain open.

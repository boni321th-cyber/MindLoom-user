# Voice Engine Reliability and Teaching Alignment

## Current implementation

- The API uses Edge-TTS WordBoundary metadata and preserves each event's provider offset, duration, and text.
- Audio and raw boundary metadata are cached together under a content-addressed SHA-256 key. Cache writes use temporary files and atomic renames.
- Provider offsets are expressed in 100-nanosecond ticks and converted to seconds only at the API boundary.
- Word events are mapped to exact source-text spans. The API converts Python Unicode code-point offsets to browser UTF-16 code-unit offsets before returning them. Unmatched events receive no fabricated source span; alignment_complete is false if any source token cannot be mapped.
- The learner UI preloads one lesson narration track before playback, so the first play action is initiated by a direct user click. Writing progress follows the audio element's current playback time. Provider timestamps are used for mapped spans; unmatched words currently receive proportional estimated boundaries in the client. Those estimates are approximate, not provider timestamps or exact synchronization.
- Bengali defaults to Microsoft's Bangladesh-locale bn-BD-NabanitaNeural; English defaults to en-US-AriaNeural. The existing generate_voice interface remains available for older callers.
- The API defines separate guest/user rate-limit buckets and stores its cache under /tmp by default. However, the current frontend voice request requires an authenticated session; guest voice is not enabled.

## Reliability and provider limits

Edge-TTS is a community client for a consumer speech endpoint, not a contractual Azure Speech API integration. It depends on network access, endpoint availability, provider voice behavior, and service-side protocol compatibility. No SLA, guaranteed free quota, or permanent availability is claimed. The voice route returns a normal service error when synthesis is unavailable; lesson text remains available.

Browser SpeechSynthesisUtterance boundary events are not a reliable cross-browser foundation because MDN marks the boundary event as limited availability. The backend does not invent provider source spans, but the current frontend uses estimateTeachingBoundaries/mergeTeachingBoundaries to distribute unmatched words proportionally across audio duration. This is an approximate visual fallback only. The earlier blanket statement that no guessed timer is used is superseded. Until explicit write-span-to-speech-span maps are implemented, unmatched timing and symbol-to-word synchronization must be labelled coarse/approximate, never exact.

## Board-writing alignment limitation

The current board reveal maps overall spoken-segment progress onto the write string. It does not yet provide an exact per-written-token to per-spoken-token mapping for symbols/formulas. This is a phrase/segment-level relationship, not proof of exact word-to-writing synchronization.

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

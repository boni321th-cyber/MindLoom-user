# Voice Engine Reliability and Teaching Alignment

## Current implementation

- The API uses Edge-TTS WordBoundary metadata and preserves each event's provider offset, duration, and text.
- Audio and raw boundary metadata are cached together under a content-addressed SHA-256 key. Cache writes use temporary files and atomic renames.
- Provider offsets are expressed in 100-nanosecond ticks and converted to seconds only at the API boundary.
- Word events are mapped to exact source-text spans. The API converts Python Unicode code-point offsets to browser UTF-16 code-unit offsets before returning them. Unmatched events receive no fabricated source span; alignment_complete is false if any source token cannot be mapped.
- The learner UI preloads one lesson narration track before playback, so the first play action is initiated by a direct user click. Writing progress is derived from the audio element's current playback time and actual word timestamps.
- Bengali defaults to Microsoft's Bangladesh-locale bn-BD-NabanitaNeural; English defaults to en-US-AriaNeural. The existing generate_voice interface remains available for older callers.
- The voice route has a separate guest/user rate limit and stores its cache under /tmp by default for serverless filesystem compatibility.

## Reliability and provider limits

Edge-TTS is a community client for a consumer speech endpoint, not a contractual Azure Speech API integration. It depends on network access, endpoint availability, provider voice behavior, and service-side protocol compatibility. No SLA, guaranteed free quota, or permanent availability is claimed. The voice route returns a normal service error when synthesis is unavailable; lesson text remains available.

Browser SpeechSynthesisUtterance boundary events are not a reliable cross-browser foundation because MDN marks the boundary event as limited availability. MindLoom does not use a guessed timer as a substitute for missing word timestamps.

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


## Teacher-paced board presentation and voice fallback

The lesson board does not present the complete generated `say` paragraph as its default display when a structured sequence is available. It begins with the first small `write / pronounce / explain` unit. If voice playback is unavailable or word alignment is incomplete, the learner can move through the units manually; the interface does not reveal an entire step as though it were word-synchronized. When provider word-boundary alignment is complete, playback reveals the written unit and its spoken explanation from the returned timestamps.

The generation prompt now requests short board fragments (normally one word, at most four whitespace-separated words), followed by a short spoken explanation. This is a generation instruction, not a claim that every model output will obey it; sequence validation still checks the exact board reconstruction contract.

The Bangladesh Bengali primary voice remains `bn-BD-NabanitaNeural`. If Edge-TTS explicitly reports that this voice is not found, the voice engine retries once with Microsoft's listed Bangladesh Bengali alternative `bn-BD-PradeepNeural`. The chosen voice is stored in the content-addressed cache metadata. Other provider/network errors do not trigger voice switching. The API exposes a safe failure category instead of raw provider exception text, so server logs can distinguish voice-not-found, missing dependency, timeout, alignment and provider-unavailable conditions without leaking internal exception details.

Microsoft's current language-support catalogue lists both Bangladesh Bengali voices. This confirms the IDs are published voices; it does not guarantee the community Edge-TTS endpoint is available or that the voices sound like a professional teacher. Native-speaker pronunciation and prosody review remains required.

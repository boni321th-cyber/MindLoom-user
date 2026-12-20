export function lessonSpeechConfig(step) {
  if (!step || typeof step !== "object" || Array.isArray(step)) {
    throw new TypeError("A lesson step must be an object.");
  }
  const text = typeof step.say === "string"
    ? step.say.replace(/\r\n?/g, "\n").trim()
      .split("\n").map((line) => line.replace(/[ \t]+/g, " ").trim()).join("\n")
      .replace(/\n{3,}/g, "\n\n")
    : "";
  if (!text) throw new TypeError("A lesson step requires spoken text.");
  const draw = step.draw && typeof step.draw === "object" ? step.draw : {};
  const boardText = [draw.content, draw.expression]
    .find((value) => typeof value === "string" && value.trim())?.trim() || "";
  return {
    text,
    boardText,
    language: /[\u0980-\u09FF]/.test(text) ? "bn-BD" : "en-US",
  };
}


export function nextTextUnitEnd(text, current = 0) {
  if (typeof text !== "string" || !text.length) return 0;
  let index = Number.isFinite(current) ? Math.max(0, Math.min(text.length, Math.trunc(current))) : 0;
  while (index < text.length && /\s/u.test(text[index])) index += 1;
  while (index < text.length && !/\s/u.test(text[index])) index += 1;
  return index;
}

export function countRemainingTextUnits(text, current = 0) {
  if (typeof text !== "string" || !text.length) return 0;
  let position = Number.isFinite(current) ? Math.max(0, Math.min(text.length, Math.trunc(current))) : 0;
  let count = 0;
  while (position < text.length) {
    const next = nextTextUnitEnd(text, position);
    if (next <= position) break;
    position = next;
    count += 1;
  }
  return count;
}


export function boardTextProgressFromSpeech(speechText, boardText, speechProgress, current = 0) {
  if (typeof speechText !== "string" || typeof boardText !== "string" || !boardText.length) {
    return Number.isFinite(current) ? Math.max(0, Math.trunc(current)) : 0;
  }
  const speechUnits = countRemainingTextUnits(speechText, 0);
  const remainingSpeechUnits = countRemainingTextUnits(speechText, speechProgress);
  const spokenUnits = Math.max(0, speechUnits - remainingSpeechUnits);
  const boardUnits = countRemainingTextUnits(boardText, 0);
  if (!speechUnits || !boardUnits || !spokenUnits) return Math.max(0, Math.trunc(current || 0));
  const targetUnits = Math.min(boardUnits, Math.ceil(spokenUnits * boardUnits / speechUnits));
  let position = 0;
  for (let index = 0; index < targetUnits; index += 1) {
    const next = nextTextUnitEnd(boardText, position);
    if (next <= position) break;
    position = next;
  }
  return Math.max(Number.isFinite(current) ? Math.max(0, Math.trunc(current)) : 0, position);
}


export function spokenTextProgress(event, text, current = 0) {
  if (typeof text !== "string" || !text.length || !event || typeof event !== "object") {
    return Math.max(0, Number.isFinite(current) ? current : 0);
  }
  if (!Number.isFinite(event.charIndex)) {
    return Math.max(0, Math.min(text.length, Number.isFinite(current) ? Math.trunc(current) : 0));
  }
  const start = Math.max(0, Math.min(text.length, Math.trunc(event.charIndex)));
  const reportedLength = Number.isFinite(event.charLength) ? Math.trunc(event.charLength) : 0;
  let end = start + Math.max(0, reportedLength);
  if (reportedLength <= 0) {
    // Some browsers omit charLength. Reveal the current word, not just its first character.
    while (end < text.length && !/\s/.test(text[end])) end += 1;
  }
  const previous = Number.isFinite(current) ? Math.max(0, Math.trunc(current)) : 0;
  return Math.max(previous, Math.min(text.length, end));
}

export function createLessonSpeechController(synthesis, createUtterance, callbacks = {}) {
  if (!synthesis || typeof synthesis.speak !== "function" || typeof synthesis.cancel !== "function") throw new TypeError("A speech synthesis controller is required.");
  if (typeof createUtterance !== "function") throw new TypeError("An utterance factory is required.");
  let activeUtterance = null, activeAudio = null;
  const onState = typeof callbacks.onState === "function" ? callbacks.onState : () => {};
  const onError = typeof callbacks.onError === "function" ? callbacks.onError : () => {};
  function stop() {
    activeUtterance = null;
    if (activeAudio) { const audio = activeAudio; activeAudio = null; audio.onplay = audio.ontimeupdate = audio.onended = audio.onerror = null; audio.pause(); audio.src = ""; }
    synthesis.cancel(); onState("idle");
  }
  function speak(step, options = {}) {
    const config = lessonSpeechConfig(step);
    const onEnd = typeof options.onEnd === "function" ? options.onEnd : () => {};
    const onUtteranceError = typeof options.onError === "function" ? options.onError : () => {};
    const onBoundary = typeof options.onBoundary === "function" ? options.onBoundary : () => {};
    const requestedRate = Number(options.rate);
    const rate = Number.isFinite(requestedRate) ? Math.max(0.55, Math.min(1.15, requestedRate)) : 1;
    stop(); onError("");
    const startBrowserVoice = () => {
      const utterance = createUtterance(config.text);
      utterance.lang = config.language; utterance.rate = rate; utterance.pitch = 1; utterance.volume = 1;
      const voices = typeof synthesis.getVoices === "function" ? synthesis.getVoices() : [];
      const locale = config.language.toLowerCase();
      const preferred = voices.find((voice) => typeof voice.lang === "string" && voice.lang.toLowerCase() === locale)
        || voices.find((voice) => typeof voice.lang === "string" && voice.lang.toLowerCase().startsWith(config.language.slice(0, 2)));
      if (preferred) utterance.voice = preferred;
      utterance.onstart = () => onState("speaking");
      utterance.onboundary = (event = {}) => { if (activeUtterance === utterance && Number.isFinite(event.charIndex) && event.charIndex >= 0) onBoundary(event); };
      utterance.onend = () => { if (activeUtterance !== utterance) return; activeUtterance = null; onState("idle"); onEnd(); };
      utterance.onerror = (event = {}) => { if (activeUtterance !== utterance) return; activeUtterance = null; onState("idle"); if (event.error !== "canceled" && event.error !== "interrupted") { onError("Voice playback চালানো যায়নি। আবার চেষ্টা করো।"); onUtteranceError(event); } };
      activeUtterance = utterance; synthesis.speak(utterance);
    };
    if (step && typeof step.audio === "string" && step.audio && step.audio_mime === "audio/mpeg" && typeof Audio !== "undefined") {
      try {
        const audio = new Audio(`data:audio/mpeg;base64,${step.audio}`);
        audio.playbackRate = rate; activeAudio = audio;
        audio.onplay = () => { if (activeAudio === audio) onState("speaking"); };
        audio.ontimeupdate = () => { if (activeAudio === audio && Number.isFinite(audio.duration) && audio.duration > 0) onBoundary({ charIndex: Math.min(config.text.length, Math.floor(audio.currentTime / audio.duration * config.text.length)), charLength: 0 }); };
        audio.onended = () => { if (activeAudio !== audio) return; activeAudio = null; onState("idle"); onEnd(); };
        const fallback = () => { if (activeAudio !== audio) return; activeAudio = null; audio.onplay = audio.ontimeupdate = audio.onended = audio.onerror = null; audio.pause(); startBrowserVoice(); };
        audio.onerror = fallback;
        const playResult = audio.play(); if (playResult && typeof playResult.catch === "function") playResult.catch(fallback);
        return config;
      } catch { activeAudio = null; }
    }
    startBrowserVoice(); return config;
  }
  function setRate(value) { const rate = Number.isFinite(Number(value)) ? Math.max(0.55, Math.min(1.15, Number(value))) : 1; if (activeAudio) activeAudio.playbackRate = rate; if (activeUtterance) activeUtterance.rate = rate; }
  function pause() {
    if (activeAudio && !activeAudio.paused) { activeAudio.pause(); onState("paused"); return true; }
    if (!activeUtterance || !synthesis.speaking) return false;
    synthesis.pause(); onState("paused"); return true;
  }
  function resume() {
    if (activeAudio && activeAudio.paused) { const result = activeAudio.play(); if (result && typeof result.then === "function") result.then(() => onState("speaking")).catch(() => {}); return true; }
    if (!activeUtterance || !synthesis.paused) return false;
    synthesis.resume(); onState("speaking"); return true;
  }
  return Object.freeze({ speak, pause, resume, setRate, stop, dispose: stop });
}

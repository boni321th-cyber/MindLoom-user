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
  if (!synthesis || typeof synthesis.speak !== "function" || typeof synthesis.cancel !== "function") {
    throw new TypeError("A speech synthesis controller is required.");
  }
  if (typeof createUtterance !== "function") {
    throw new TypeError("An utterance factory is required.");
  }
  let activeUtterance = null;
  const onState = typeof callbacks.onState === "function" ? callbacks.onState : () => {};
  const onError = typeof callbacks.onError === "function" ? callbacks.onError : () => {};

  function stop() {
    // Clear ownership before cancel(), because browsers may emit a late cancel event.
    activeUtterance = null;
    synthesis.cancel();
    onState("idle");
  }

  function speak(step, options = {}) {
    const config = lessonSpeechConfig(step);
    const onEnd = typeof options.onEnd === "function" ? options.onEnd : () => {};
    const onUtteranceError = typeof options.onError === "function" ? options.onError : () => {};
    const onBoundary = typeof options.onBoundary === "function" ? options.onBoundary : () => {};
    stop();
    onError("");
    const utterance = createUtterance(config.text);
    utterance.lang = config.language;
    // Let the selected natural voice use its native speaking rhythm.
    // A forced 0.88 rate made explanations sound unnaturally slow.
    const requestedRate = Number(options.rate);
    utterance.rate = Number.isFinite(requestedRate) ? Math.max(0.55, Math.min(1.15, requestedRate)) : 1.0;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;
    const voices = typeof synthesis.getVoices === "function" ? synthesis.getVoices() : [];
    const locale = config.language.toLowerCase();
    const preferred = voices.find((voice) =>
      typeof voice.lang === "string" && voice.lang.toLowerCase() === locale
    ) || voices.find((voice) =>
      typeof voice.lang === "string" &&
      voice.lang.toLowerCase().startsWith(config.language.slice(0, 2))
    );
    if (preferred) utterance.voice = preferred;
    utterance.onstart = () => onState("speaking");
    // Word/sentence boundary events let the board catch up with the actual spoken position.
    utterance.onboundary = (event = {}) => {
      if (activeUtterance !== utterance) return;
      if (Number.isFinite(event.charIndex) && event.charIndex >= 0) onBoundary(event);
    };
    utterance.onend = () => {
      if (activeUtterance !== utterance) return;
      activeUtterance = null;
      onState("idle");
      onEnd();
    };
    utterance.onerror = (event = {}) => {
      if (activeUtterance !== utterance) return;
      activeUtterance = null;
      onState("idle");
      if (event.error !== "canceled" && event.error !== "interrupted") {
        onError("Voice playback চালানো যায়নি। আবার চেষ্টা করো।");
        onUtteranceError(event);
      }
    };
    activeUtterance = utterance;
    synthesis.speak(utterance);
    return config;
  }

  function pause() {
    if (!activeUtterance || !synthesis.speaking) return false;
    synthesis.pause();
    onState("paused");
    return true;
  }

  function resume() {
    if (!activeUtterance || !synthesis.paused) return false;
    synthesis.resume();
    onState("speaking");
    return true;
  }

  return Object.freeze({ speak, pause, resume, stop, dispose: stop });
}

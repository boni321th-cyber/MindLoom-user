export function lessonSpeechConfig(step) {
  if (!step || typeof step !== "object" || Array.isArray(step)) {
    throw new TypeError("A lesson step must be an object.");
  }
  const text = typeof step.say === "string" ? step.say.trim().replace(/\s+/g, " ") : "";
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

function chooseVoice(voices, language) {
  const prefix = language.slice(0, 2).toLowerCase();
  const matches = voices.filter((voice) =>
    typeof voice.lang === "string" && voice.lang.toLowerCase().startsWith(prefix)
  );
  const score = (voice) => {
    const name = String(voice.name || "").toLowerCase();
    return (name.includes("google") ? 4 : 0) +
      (name.includes("natural") ? 3 : 0) +
      (name.includes("neural") ? 3 : 0) +
      (name.includes("microsoft") ? 1 : 0) +
      (voice.localService === false ? 1 : 0) +
      (voice.lang.toLowerCase() === language.toLowerCase() ? 2 : 0);
  };
  return matches.sort((a, b) => score(b) - score(a))[0] || null;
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
  const onBoundary = typeof callbacks.onBoundary === "function" ? callbacks.onBoundary : () => {};
  const onComplete = typeof callbacks.onComplete === "function" ? callbacks.onComplete : () => {};

  function stop() {
    synthesis.cancel();
    activeUtterance = null;
    onState("idle");
  }

  function speak(step) {
    const config = lessonSpeechConfig(step);
    stop();
    onError("");
    const voices = typeof synthesis.getVoices === "function" ? synthesis.getVoices() : [];
    const voice = chooseVoice(voices, config.language);
    if (!voice) {
      const languageName = config.language === "bn-BD" ? "বাংলা" : "ইংরেজি";
      throw new Error(`এই browser-এ উপযুক্ত ${languageName} voice পাওয়া যায়নি। অন্য voice যোগ করে আবার চেষ্টা করো।`);
    }

    const utterance = createUtterance(config.text);
    utterance.lang = config.language;
    utterance.voice = voice;
    utterance.rate = 0.92;
    utterance.pitch = 1;
    utterance.volume = 1;
    utterance.onstart = () => onState("speaking");
    utterance.onboundary = (event) => {
      if (activeUtterance !== utterance) return;
      onBoundary(event, config.text);
    };
    utterance.onend = () => {
      if (activeUtterance !== utterance) return;
      activeUtterance = null;
      onComplete(config.text);
      onState("idle");
    };
    utterance.onerror = (event = {}) => {
      if (activeUtterance !== utterance) return;
      activeUtterance = null;
      onState("idle");
      if (event.error !== "canceled" && event.error !== "interrupted") {
        onError("Voice playback চালানো যায়নি। আবার চেষ্টা করো।");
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

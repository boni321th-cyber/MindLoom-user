import test from "node:test";
import assert from "node:assert/strict";
import { createLessonSpeechController, lessonSpeechConfig, spokenTextProgress, nextTextUnitEnd, countRemainingTextUnits, boardTextProgressFromSpeech } from "../src/app/lesson-voice.mjs";

test("fallback board handwriting advances one complete word at a time", () => {
  const text = "প্রথমে সূত্রটি বুঝি";
  const firstEnd = text.indexOf(" ");
  const secondEnd = text.indexOf(" ", firstEnd + 1);
  assert.equal(nextTextUnitEnd(text, 0), firstEnd);
  assert.equal(nextTextUnitEnd(text, firstEnd), secondEnd);
  assert.equal(countRemainingTextUnits(text, 0), 3);
  assert.equal(countRemainingTextUnits(text, firstEnd), 2);
});

test("board progression treats formula tokens as separate writing units", () => {
  const formula = "F = ma";
  assert.equal(nextTextUnitEnd(formula, 0), 1);
  assert.equal(nextTextUnitEnd(formula, 1), 3);
  assert.equal(countRemainingTextUnits(formula, 0), 3);
});

test("spoken word boundaries reveal the matching teacher board text, not narration", () => {
  const speech = "First say the target word slowly, then explain its meaning.";
  const board = "apple\\nউচ্চারণ: অ্যাপল\\nঅর্থ: আপেল";
  const first = boardTextProgressFromSpeech(speech, board, 5);
  const middle = boardTextProgressFromSpeech(speech, board, speech.indexOf("slowly"), first);
  const complete = boardTextProgressFromSpeech(speech, board, speech.length, middle);
  assert.equal(board.slice(0, first), "apple");
  assert.ok(middle > first);
  assert.equal(complete, board.length);
});

test("speech boundary reveals the complete word currently being spoken", () => {
  const text = "প্রথমে সূত্রটি বুঝি";
  assert.equal(spokenTextProgress({ charIndex: 0, charLength: 6 }, text), 6);
  assert.equal(spokenTextProgress({ charIndex: 7 }, text), 14);
});

test("speech progress is monotonic, bounded, and safe when browser metadata is missing", () => {
  const text = "Explain the derivative";
  assert.equal(spokenTextProgress({ charIndex: 8, charLength: 3 }, text, 12), 12);
  assert.equal(spokenTextProgress({ charIndex: 100, charLength: 20 }, text), text.length);
  assert.equal(spokenTextProgress({}, text, 4), 4);
  assert.equal(spokenTextProgress(null, text, 4), 4);
});

test("Bengali narration and board content remain paired", () => {
  assert.deepEqual(lessonSpeechConfig({
    say: "  প্রথমে কারণটি বুঝি।  ",
    draw: { content: "x + 2 = 5" },
  }), {
    text: "প্রথমে কারণটি বুঝি।",
    boardText: "x + 2 = 5",
    language: "bn-BD",
  });
});

test("English narration selects an English browser locale", () => {
  assert.deepEqual(lessonSpeechConfig({
    say: "First compare both sides.",
    draw: { expression: "a = b" },
  }), {
    text: "First compare both sides.",
    boardText: "a = b",
    language: "en-US",
  });
});

test("speech text whitespace is normalized without changing board math", () => {
  const result = lessonSpeechConfig({
    say: "  Explain   the   result. ",
    draw: { content: "  ∑ xᵢ = 10  " },
  });
  assert.equal(result.text, "Explain the result.");
  assert.equal(result.boardText, "∑ xᵢ = 10");
});

test("missing board text is safe but missing speech is rejected", () => {
  assert.equal(lessonSpeechConfig({ say: "A spoken explanation." }).boardText, "");
  assert.throws(() => lessonSpeechConfig({ say: "  " }), /spoken text/);
  assert.throws(() => lessonSpeechConfig(null), /object/);
});

function fakeSpeechEnvironment() {
  const utterances = [];
  const voices = [{ name: "Bangla voice", lang: "bn-BD" }, { name: "English voice", lang: "en-US" }];
  const synthesis = {
    speaking: false,
    paused: false,
    cancel() { this.speaking = false; this.paused = false; },
    speak(utterance) { utterances.push(utterance); this.speaking = true; this.paused = false; utterance.onstart?.(); },
    pause() { this.paused = true; },
    resume() { this.paused = false; },
    getVoices() { return voices; },
  };
  return { synthesis, utterances };
}

test("speech controller starts Bengali narration with matching voice", () => {
  const { synthesis, utterances } = fakeSpeechEnvironment();
  const states = [];
  const controller = createLessonSpeechController(
    synthesis, (text) => ({ text }), { onState: (state) => states.push(state) },
  );
  controller.speak({ say: "এবার সূত্রটি দেখি।", draw: { content: "a² + b²" } });
  assert.equal(utterances[0].lang, "bn-BD");
  assert.equal(utterances[0].voice.name, "Bangla voice");
  assert.equal(utterances[0].text, "এবার সূত্রটি দেখি।");
  assert.deepEqual(states, ["idle", "speaking"]);
});

test("speech controller pauses, resumes and stops the active utterance", () => {
  const { synthesis, utterances } = fakeSpeechEnvironment();
  const states = [];
  const controller = createLessonSpeechController(
    synthesis, (text) => ({ text }), { onState: (state) => states.push(state) },
  );
  controller.speak({ say: "Read this step." });
  assert.equal(controller.pause(), true);
  assert.equal(synthesis.paused, true);
  assert.equal(controller.resume(), true);
  assert.equal(synthesis.paused, false);
  controller.stop();
  assert.equal(synthesis.speaking, false);
  assert.equal(controller.pause(), false);
  assert.deepEqual(states, ["idle", "speaking", "paused", "speaking", "idle"]);
  assert.equal(utterances.length, 1);
});

test("speech controller reports runtime errors but suppresses cancellation errors", () => {
  const { synthesis, utterances } = fakeSpeechEnvironment();
  const errors = [];
  const states = [];
  const controller = createLessonSpeechController(
    synthesis, (text) => ({ text }), {
      onState: (state) => states.push(state),
      onError: (message) => errors.push(message),
    },
  );
  controller.speak({ say: "Hello." });
  utterances[0].onerror({ error: "network" });
  assert.match(errors.at(-1), /Voice playback/);
  controller.speak({ say: "Again." });
  utterances[1].onerror({ error: "canceled" });
  assert.equal(errors.at(-1), "");
  assert.equal(states.at(-1), "idle");
});

test("speech controller marks naturally completed audio as idle", () => {
  const { synthesis, utterances } = fakeSpeechEnvironment();
  const states = [];
  const controller = createLessonSpeechController(
    synthesis, (text) => ({ text }), { onState: (state) => states.push(state) },
  );
  controller.speak({ say: "A complete sentence." });
  utterances[0].onend();
  assert.equal(states.at(-1), "idle");
  assert.equal(controller.pause(), false);
});

test("late events from a canceled step cannot change the newer step state", () => {
  const { synthesis, utterances } = fakeSpeechEnvironment();
  const states = [];
  const errors = [];
  const controller = createLessonSpeechController(
    synthesis, (text) => ({ text }), {
      onState: (state) => states.push(state),
      onError: (message) => errors.push(message),
    },
  );
  controller.speak({ say: "First step." });
  controller.speak({ say: "Second step." });
  const stateCount = states.length;
  utterances[0].onend();
  utterances[0].onerror({ error: "network" });
  assert.equal(states.length, stateCount);
  assert.equal(states.at(-1), "speaking");
  assert.equal(errors.at(-1), "");
});

test("speech controller applies a safe requested rate and calls the step completion handler", () => {
  const { synthesis, utterances } = fakeSpeechEnvironment();
  let completed = 0;
  const controller = createLessonSpeechController(synthesis, (text) => ({ text }));
  controller.speak({ say: "A slow step." }, { rate: 0.6, onEnd: () => { completed += 1; } });
  assert.equal(utterances[0].rate, 0.6);
  utterances[0].onend();
  assert.equal(completed, 1);
});

test("speech controller clamps invalidly fast rates and ignores completion from stale utterances", () => {
  const { synthesis, utterances } = fakeSpeechEnvironment();
  let completed = 0;
  const controller = createLessonSpeechController(synthesis, (text) => ({ text }));
  controller.speak({ say: "Old step." }, { rate: 9, onEnd: () => { completed += 1; } });
  controller.speak({ say: "Current step." }, { rate: 0.9, onEnd: () => { completed += 10; } });
  assert.equal(utterances[0].rate, 1.15);
  assert.equal(utterances[1].rate, 0.9);
  utterances[0].onend();
  assert.equal(completed, 0);
  utterances[1].onend();
  assert.equal(completed, 10);
});


test("speech controller forwards real boundary positions only for the active utterance", () => {
  const { synthesis, utterances } = fakeSpeechEnvironment();
  const boundaries = [];
  const controller = createLessonSpeechController(synthesis, (text) => ({ text }));
  controller.speak({ say: "First sentence." }, { onBoundary: (event) => boundaries.push(event.charIndex) });
  utterances[0].onboundary({ charIndex: 7 });
  controller.speak({ say: "Second sentence." }, { onBoundary: (event) => boundaries.push(event.charIndex + 100) });
  utterances[0].onboundary({ charIndex: 12 });
  utterances[1].onboundary({ charIndex: 8 });
  assert.deepEqual(boundaries, [7, 108]);
});


test("neural audio playback pauses, resumes, and reports approximate spoken text progress", () => {
  const originalAudio = globalThis.Audio;
  const instances = [];
  class FakeAudio {
    constructor(source) { this.src = source; this.duration = 10; this.currentTime = 0; this.paused = true; instances.push(this); }
    play() { this.paused = false; this.onplay?.(); return Promise.resolve(); }
    pause() { this.paused = true; }
  }
  globalThis.Audio = FakeAudio;
  try {
    const { synthesis, utterances } = fakeSpeechEnvironment();
    const positions = []; let completed = 0;
    const controller = createLessonSpeechController(synthesis, (text) => ({ text }));
    controller.speak({ say: "প্রথমে সূত্রটি বুঝি", audio: "bXAz", audio_mime: "audio/mpeg" }, {
      rate: 1.1, onBoundary: (event) => positions.push(event.charIndex), onEnd: () => { completed += 1; },
    });
    assert.equal(utterances.length, 0); assert.equal(instances.length, 1);
    assert.match(instances[0].src, /^data:audio\/mpeg;base64,/); assert.equal(instances[0].playbackRate, 1.1);
    instances[0].currentTime = 5; instances[0].ontimeupdate(); assert.ok(positions[0] > 0);
    assert.equal(controller.pause(), true); assert.equal(instances[0].paused, true);
    assert.equal(controller.resume(), true); assert.equal(instances[0].paused, false);
    instances[0].onended(); assert.equal(completed, 1); controller.dispose();
  } finally { if (originalAudio === undefined) delete globalThis.Audio; else globalThis.Audio = originalAudio; }
});

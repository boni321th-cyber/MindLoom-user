import test from "node:test";
import assert from "node:assert/strict";
import { createLessonSpeechController } from "../src/app/lesson-voice.mjs";

class FakeAudio {
  constructor(src) {
    this.src = src;
    this.duration = 10;
    this.currentTime = 0;
    this.paused = true;
    this.playbackRate = 1;
    this.playCalls = 0;
    this.pauseCalls = 0;
    FakeAudio.instances.push(this);
  }
  play() {
    this.playCalls += 1;
    this.paused = false;
    this.onplay?.();
    return Promise.resolve();
  }
  pause() {
    this.pauseCalls += 1;
    this.paused = true;
  }
}
FakeAudio.instances = [];

test("audio narration advances the paired board caption from audio time and ends once", async () => {
  const previousAudio = globalThis.Audio;
  globalThis.Audio = FakeAudio;
  FakeAudio.instances = [];
  try {
    const progress = [];
    const states = [];
    let completed = 0;
    const synthesis = { speak() {}, cancel() {}, getVoices() { return []; } };
    const controller = createLessonSpeechController(synthesis, (text) => ({ text }));
    controller.speak(
      { say: "First explain the result.", audio: "b64", audio_mime: "audio/mpeg" },
      { onBoundary: (event) => progress.push(event), onEnd: () => { completed += 1; } },
    );
    const audio = FakeAudio.instances[0];
    assert.ok(audio);
    assert.match(audio.src, /^data:audio\/mpeg;base64,/);
    audio.currentTime = 5;
    audio.ontimeupdate();
    assert.equal(progress.length, 1);
    assert.equal(progress[0].charIndex, Math.floor("First explain the result.".length / 2));
    audio.onended();
    audio.onended();
    assert.equal(completed, 1);
    controller.dispose();
  } finally {
    if (previousAudio === undefined) delete globalThis.Audio;
    else globalThis.Audio = previousAudio;
  }
});

test("audio narration pause, resume, rate change and stop control the active audio element", async () => {
  const previousAudio = globalThis.Audio;
  globalThis.Audio = FakeAudio;
  FakeAudio.instances = [];
  try {
    const synthesis = { speak() {}, cancel() {}, getVoices() { return []; } };
    const controller = createLessonSpeechController(synthesis, (text) => ({ text }));
    controller.speak({ say: "Listen carefully.", audio: "b64", audio_mime: "audio/mpeg" });
    const audio = FakeAudio.instances[0];
    assert.equal(controller.pause(), true);
    assert.equal(audio.paused, true);
    assert.equal(controller.resume(), true);
    await Promise.resolve();
    assert.equal(audio.paused, false);
    controller.setRate(1.1);
    assert.equal(audio.playbackRate, 1.1);
    controller.stop();
    assert.equal(audio.paused, true);
    assert.equal(audio.src, "");
    assert.equal(controller.pause(), false);
  } finally {
    if (previousAudio === undefined) delete globalThis.Audio;
    else globalThis.Audio = previousAudio;
  }
});

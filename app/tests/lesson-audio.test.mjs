import test from "node:test";
import assert from "node:assert/strict";
import { activeStepAtTime, buildStepRanges, revealAlignedText } from "../lesson-audio.mjs";

test("step ranges preserve source offsets across lesson steps", () => {
  const ranges = buildStepRanges([{ say: "প্রথম কথা" }, { say: "দ্বিতীয় কথা" }]);
  assert.equal(ranges[0].start, 0);
  assert.equal(ranges[1].start, ranges[0].end + 2);
  assert.equal(ranges[1].text, "দ্বিতীয় কথা");
});

test("written words follow real audio word-boundary timestamps", () => {
  const text = "প্রথমে কারণটি বুঝি।";
  const boundaries = [
    { text: "প্রথমে", start: 0.3, end: 0.6, source_start: 0, source_end: 6 },
    { text: "কারণটি", start: 0.8, end: 1.1, source_start: 7, source_end: 13 },
    { text: "বুঝি।", start: 1.2, end: 1.5, source_start: 14, source_end: 19 },
  ];
  assert.equal(revealAlignedText(text, boundaries, 0.2), "প্রথমে");
  assert.equal(revealAlignedText(text, boundaries, 0.6), "প্রথমে");
  assert.equal(revealAlignedText(text, boundaries, 0.7), "প্রথমে কারণটি");
  assert.equal(revealAlignedText(text, boundaries, 1.1), "প্রথমে কারণটি বুঝি।");
});

test("active lesson step follows mapped word start times", () => {
  const ranges = buildStepRanges([{ say: "প্রথম কথা" }, { say: "দ্বিতীয় কথা" }]);
  const boundaries = [
    { text: "প্রথম", start: 0.2, end: 0.4, source_start: ranges[0].start, source_end: ranges[0].start + 5 },
    { text: "দ্বিতীয়", start: 1.4, end: 1.8, source_start: ranges[1].start, source_end: ranges[1].start + 6 },
  ];
  assert.equal(activeStepAtTime(ranges, boundaries, 0.5), 0);
  assert.equal(activeStepAtTime(ranges, boundaries, 1.3), 1);
});

test("unmapped provider words never create a fabricated source span", () => {
  const text = "x = 2";
  const boundaries = [
    { text: "x", start: 0.1, end: 0.2, source_start: 0, source_end: 1 },
    { text: "equals", start: 0.3, end: 0.5, source_start: null, source_end: null },
    { text: "two", start: 0.6, end: 0.8, source_start: 4, source_end: 5 },
  ];
  assert.equal(revealAlignedText(text, boundaries, 0.4), "x");
  assert.equal(revealAlignedText(text, boundaries, 0.8), "x = 2");
});

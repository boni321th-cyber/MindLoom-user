import test from "node:test";
import assert from "node:assert/strict";
import {
  activeSegmentAtTime,
  activeStepAtTime,
  buildTeachingTimeline,
  indexTeachingBoundaries,
  revealSegmentText,
  revealedWriteUnits,
} from "../lesson-audio.mjs";

const lesson = [
  {
    say: "একটি সমীকরণ সমাধান করি।",
    sequence: [
      { write: "x", pronounce: "এক্স", explain: "এটি অজানা মান।" },
      { write: "+ 2", pronounce: "যোগ দুই", explain: "এটি দুই যোগ বোঝায়।" },
      { write: "= 5", pronounce: "সমান পাঁচ", explain: "দুই পাশের মান সমান।" },
    ],
  },
  {
    say: "এবার দুই বিয়োগ করি।",
    sequence: [
      { write: "x = 5 - 2", pronounce: "এক্স সমান পাঁচ বিয়োগ দুই", explain: "অজানা মান আলাদা করতে দুই বিয়োগ করি।" },
    ],
  },
];

test("timeline orders pronunciation then explanation for each written unit", () => {
  const timeline = buildTeachingTimeline(lesson);
  assert.deepEqual(timeline.segments.map((item) => [item.kind, item.write]), [
    ["pronounce", "x"], ["explain", null],
    ["pronounce", "+ 2"], ["explain", null],
    ["pronounce", "= 5"], ["explain", null],
    ["pronounce", "x = 5 - 2"], ["explain", null],
  ]);
  assert.equal(timeline.stepRanges.length, 2);
  assert.ok(timeline.text.includes("এক্স"));
  assert.ok(timeline.text.includes("অজানা মান"));
});

test("active step and active segment follow provider audio timestamps", () => {
  const timeline = buildTeachingTimeline(lesson);
  const boundaries = timeline.segments.map((segment, index) => ({
    text: segment.text.split(/\s+/)[0],
    start: index * 0.8 + 0.2,
    end: index * 0.8 + 0.5,
    source_start: segment.start,
    source_end: Math.min(segment.end, segment.start + segment.text.split(/\s+/)[0].length),
  }));
  assert.equal(activeStepAtTime(timeline.stepRanges, boundaries, 0.3), 0);
  assert.equal(activeStepAtTime(timeline.stepRanges, boundaries, 5.9), 1);
  const indexed = indexTeachingBoundaries(timeline.segments, boundaries);
  assert.equal(activeSegmentAtTime(indexed, 0.3)?.kind, "pronounce");
  assert.equal(activeSegmentAtTime(indexed, 1.1)?.kind, "explain");
});

test("board unit appears at its corresponding spoken-word boundary", () => {
  const timeline = buildTeachingTimeline(lesson);
  const pronounce = timeline.segments.filter((item) => item.kind === "pronounce");
  const boundaries = pronounce.map((segment, index) => ({
    text: segment.text.split(/\s+/)[0],
    start: 0.5 + index,
    end: 0.8 + index,
    source_start: segment.start,
    source_end: Math.min(segment.end, segment.start + segment.text.split(/\s+/)[0].length),
  }));
  const indexed = indexTeachingBoundaries(timeline.segments, boundaries);
  assert.deepEqual(revealedWriteUnits(indexed, 0.3, 0), []);
  assert.deepEqual(revealedWriteUnits(indexed, 0.6, 0), ["x"]);
  assert.deepEqual(revealedWriteUnits(indexed, 1.6, 0), ["x", "+ "]);
  assert.deepEqual(revealedWriteUnits(indexed, 1.8, 0), ["x", "+ 2"]);
});

test("caption text reveals only words whose boundaries have started", () => {
  const timeline = buildTeachingTimeline(lesson);
  const segment = timeline.segments[0];
  const boundaries = [
    { text: "এক্স", start: 0.2, end: 0.5, source_start: segment.start, source_end: segment.start + segment.text.length },
  ];
  const indexed = indexTeachingBoundaries([segment], boundaries)[0];
  assert.equal(revealSegmentText(indexed, 0.05), "");
  assert.equal(revealSegmentText(indexed, 0.3), "এক্স");
});

test("legacy lesson without sequence stays readable without inventing write units", () => {
  const timeline = buildTeachingTimeline([{ say: "Legacy narration", draw: { content: "Existing board content" } }]);
  assert.equal(timeline.text, "Legacy narration");
  assert.equal(timeline.segments[0].write, null);
});

test("Bengali captions never reveal a partial grapheme or matra", () => {
  const timeline = buildTeachingTimeline([{ say: "কি" }]);
  const segment = timeline.segments[0];
  const indexed = indexTeachingBoundaries([segment], [{
    text: "ক", start: 0.1, end: 0.2,
    source_start: segment.start, source_end: segment.start + 1,
  }])[0];
  assert.equal(revealSegmentText(indexed, 0.15), "");
  const complete = indexTeachingBoundaries([segment], [{
    text: "কি", start: 0.1, end: 0.2,
    source_start: segment.start, source_end: segment.end,
  }])[0];
  assert.equal(revealSegmentText(complete, 0.15), "কি");
});

test("board writing reveals Bengali grapheme clusters against real word-boundary duration", () => {
  const timeline = buildTeachingTimeline([{
    say: "শব্দটি লিখি।",
    sequence: [{ write: "লিখন", pronounce: "লিখন", explain: "এটি লেখা।" }],
  }]);
  const segment = timeline.segments[0];
  const indexed = indexTeachingBoundaries([segment], [{
    text: "লিখন", start: 0.5, end: 1.1,
    source_start: segment.start, source_end: segment.end,
  }]);
  assert.deepEqual(revealedWriteUnits(indexed, 0.4, 0), []);
  assert.equal(Array.from(revealedWriteUnits(indexed, 0.7, 0)[0]).length, 2);
  assert.equal(revealedWriteUnits(indexed, 1.1, 0)[0], "লিখন");
});

test("board writing does not invent progress when provider timing is absent", () => {
  const timeline = buildTeachingTimeline([{
    say: "Write it.", sequence: [{ write: "x + 1", pronounce: "এক্স যোগ এক", explain: "যোগ করি।" }],
  }]);
  const indexed = indexTeachingBoundaries(timeline.segments, []);
  assert.deepEqual(revealedWriteUnits(indexed, 10, 0), []);
});

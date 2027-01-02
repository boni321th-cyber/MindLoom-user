import test from "node:test";
import assert from "node:assert/strict";
import {
  activeSegmentAtTime,
  activeStepAtTime,
  buildTeachingTimeline,
  estimateTeachingBoundaries,
  formatBoardNotation,
  indexTeachingBoundaries,
  mergeTeachingBoundaries,
  revealSegmentText,
  revealedBoardByStep,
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

test("timeline uses a step introduction and complete conversational sentence per board unit", () => {
  const timeline = buildTeachingTimeline(lesson);
  assert.deepEqual(timeline.segments.map((item) => [item.kind, item.write]), [
    ["explain", null], ["pronounce", "x"], ["pronounce", "+ 2"],
    ["pronounce", "= 5"], ["explain", null], ["pronounce", "x = 5 - 2"],
  ]);
  assert.equal(timeline.stepRanges.length, 2);
  assert.ok(timeline.text.includes("একটি সমীকরণ সমাধান করি।"));
  assert.ok(timeline.text.includes("এক্স। এটি অজানা মান।"));
  assert.ok(timeline.text.includes("এবার দুই বিয়োগ করি।"));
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
  assert.equal(activeSegmentAtTime(indexed, 0.3)?.kind, "explain");
  assert.equal(activeSegmentAtTime(indexed, 1.1)?.kind, "pronounce");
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
  assert.deepEqual(revealedWriteUnits(indexed, 1.1, 0), ["x"]);
  assert.deepEqual(revealedWriteUnits(indexed, 2.0, 0), ["x", "+ 2"]);
  assert.deepEqual(revealedWriteUnits(indexed, 2.3, 0), ["x", "+ 2"]);
});

test("caption text reveals only words whose boundaries have started", () => {
  const timeline = buildTeachingTimeline(lesson);
  const segment = timeline.segments[1];
  const boundaries = [
    { text: "এক্স", start: 0.2, end: 0.5, source_start: segment.start, source_end: segment.start + segment.text.length },
  ];
  const indexed = indexTeachingBoundaries([segment], boundaries)[0];
  assert.equal(revealSegmentText(indexed, 0.05), "");
  assert.equal(revealSegmentText(indexed, 0.3), "এক্স। এটি অজানা মান।");
});

test("legacy lesson without sequence stays readable without inventing write units", () => {
  const timeline = buildTeachingTimeline([{ say: "Legacy narration", draw: { content: "Existing board content" } }]);
  assert.equal(timeline.text, "Legacy narration");
  assert.equal(timeline.segments[0].write, null);
});


test("board writing accumulates across lesson steps and never exposes spoken pronunciation", () => {
  const timeline = buildTeachingTimeline(lesson);
  const boundaries = timeline.segments.map((segment, index) => ({
    text: segment.text.split(/\s+/)[0],
    start: index * 0.8 + 0.2,
    end: index * 0.8 + 0.7,
    source_start: segment.start,
    source_end: segment.end,
  }));
  const indexed = indexTeachingBoundaries(timeline.segments, boundaries);
  const visible = revealedBoardByStep(indexed, 99);
  assert.deepEqual(visible.map((item) => item.stepIndex), [0, 1]);
  assert.deepEqual(visible[0].units, ["x", "+ 2", "= 5"]);
  assert.deepEqual(visible[1].units, ["x = 5 - 2"]);
  assert.ok(indexed.filter((item) => item.kind === "explain").every((item) => item.write === null));
});

test("unaligned audio receives a duration-based teaching timeline", () => {
  const timeline = buildTeachingTimeline(lesson);
  const estimated = estimateTeachingBoundaries(timeline.segments, 12);
  assert.ok(estimated.every((segment) => Number.isFinite(segment.startTime)));
  assert.ok(estimated.every((segment) => segment.boundaries.length > 0));
  assert.ok(estimated.at(-1).boundaries.at(-1).end <= 12.001);
});

test("does not render a draw expression again when the sequence already writes it", async () => {
  const { isDuplicateBoardSource } = await import("../lesson-audio.mjs");
  const sequence = [{ write: "z = x + iy" }, { write: "|z| = √(x² + y²)" }];
  assert.equal(isDuplicateBoardSource(sequence, "z = x + iy |z| = √(x² + y²)"), true);
  assert.equal(isDuplicateBoardSource(sequence, "x² + y² = 4"), false);
  assert.equal(isDuplicateBoardSource([], "z = x + iy"), false);
});


test("partial provider alignment keeps exact word times and estimates only missing words", () => {
  const timeline = buildTeachingTimeline(lesson);
  const target = timeline.segments[1];
  const firstWord = target.text.trim().split(" ")[0];
  const exactStart = 1.25;
  const partial = mergeTeachingBoundaries(timeline.segments, [{
    text: firstWord,
    start: exactStart,
    end: exactStart + 0.2,
    source_start: target.start,
    source_end: target.start + firstWord.length,
  }], 12);
  const mergedTarget = partial[1];
  assert.equal(mergedTarget.boundaries[0].start, exactStart);
  assert.ok(mergedTarget.boundaries.length > 1);
  assert.ok(mergedTarget.boundaries.slice(1).every((item) => Number.isFinite(item.start)));
  assert.ok(partial.every((segment) => Number.isFinite(segment.startTime)));
});


test("plain-text mathematical powers display as proper superscripts", () => {
  assert.equal(formatBoardNotation("x^2 + y^{10} = a^n"), "x² + y¹⁰ = aⁿ");
  assert.equal(formatBoardNotation("x^2+y^2=4"), "x²+y²=4");
  assert.equal(formatBoardNotation("(x+1)^2 - x^-2"), "(x+1)² - x⁻²");
  assert.equal(formatBoardNotation("ordinary text stays unchanged"), "ordinary text stays unchanged");
});


test("progressive board writing never splits Bengali grapheme clusters", () => {
  const timeline = buildTeachingTimeline([{
    say: "এবার শব্দটি লিখি।",
    sequence: [{ write: "ক্ষেত্রের", pronounce: "ক্ষেত্রের", explain: "শব্দটি ধীরে ধীরে পড়ি।" }],
  }]);
  const segment = timeline.segments.find((item) => item.kind === "pronounce");
  const indexed = indexTeachingBoundaries([segment], [{
    text: segment.text,
    start: 0,
    end: 2,
    source_start: segment.start,
    source_end: segment.end,
  }]);
  const visible = revealedWriteUnits(indexed, 1, 0);
  const expectedGraphemes = [...new Intl.Segmenter("bn", { granularity: "grapheme" }).segment("ক্ষেত্রের")]
    .map((item) => item.segment);
  const expected = expectedGraphemes.slice(0, Math.ceil(expectedGraphemes.length / 2)).join("");
  assert.deepEqual(visible, [expected]);
  assert.ok(visible[0].length > 0);
});


test("board writing stays atomic when grapheme segmentation is unavailable", () => {
  const original = Intl.Segmenter;
  try {
    Object.defineProperty(Intl, "Segmenter", { configurable: true, value: undefined });
    const timeline = buildTeachingTimeline([{
      say: "এবার শব্দটি লিখি।",
      sequence: [{ write: "ক্ষেত্রের", pronounce: "ক্ষেত্রের", explain: "শব্দটি ধীরে ধীরে পড়ি।" }],
    }]);
    const segment = timeline.segments.find((item) => item.kind === "pronounce");
    const indexed = indexTeachingBoundaries([segment], [{
      text: segment.text,
      start: 0,
      end: 2,
      source_start: segment.start,
      source_end: segment.end,
    }]);
    assert.deepEqual(revealedWriteUnits(indexed, 0.5, 0), ["ক্ষেত্রের"]);
  } finally {
    Object.defineProperty(Intl, "Segmenter", { configurable: true, writable: true, value: original });
  }
});

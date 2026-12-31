import test from "node:test";
import assert from "node:assert/strict";
import {
  activeSegmentAtTime,
  activeStepAtTime,
  buildTeachingTimeline,
  estimateTeachingBoundaries,
  formatBoardNotation,
  hasCompleteSemanticRevealMapping,
  hasCompleteTeachingAlignment,
  indexTeachingBoundaries,
  isDuplicateBoardSource,
  mergeTeachingBoundaries,
  revealSegmentText,
  revealedBoardByStep,
  revealedWriteUnits,
  splitGraphemes,
  splitGraphemesFallback,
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

function boundariesForSegments(segments) {
  let time = 0.2;
  return segments.flatMap((segment) => [...segment.text.matchAll(/\S+/gu)].map((match) => {
    const start = match.index ?? 0;
    const boundary = {
      text: match[0],
      start: time,
      end: time + 0.22,
      source_start: segment.start + start,
      source_end: segment.start + start + match[0].length,
    };
    time += 0.4;
    return boundary;
  }));
}

test("semantic reveal completeness is separate from provider word-timing completeness", () => {
  const mapped = [{
    say: "এবার অজানা রাশিটি লিখি।",
    draw: { type: "text", content: "x" },
    sequence: [{
      write: "x",
      pronounce: "এক্স",
      explain: "এটি অজানা মান।",
      reveal: [{ write: "x", spoken: "এক্স" }],
    }],
  }];
  assert.equal(hasCompleteSemanticRevealMapping(mapped), true);
  const implicitOneToOne = [{
    say: "একটি চিহ্ন লিখি।",
    draw: { type: "text", content: "x" },
    sequence: [{ write: "x", pronounce: "এক্স", explain: "এটি অজানা মান।" }],
  }];
  assert.equal(hasCompleteSemanticRevealMapping(implicitOneToOne), true);
  assert.equal(hasCompleteSemanticRevealMapping(lesson), false);

  const invalid = [{
    ...mapped[0],
    sequence: [{
      ...mapped[0].sequence[0],
      reveal: [{ write: "x", spoken: "ওয়াই" }],
    }],
  }];
  assert.equal(hasCompleteSemanticRevealMapping(invalid), false);
  const mismatchedBoard = [{
    ...mapped[0],
    draw: { type: "text", content: "y" },
  }];
  assert.equal(hasCompleteSemanticRevealMapping(mismatchedBoard), false);
  assert.equal(hasCompleteSemanticRevealMapping([]), false);
});

test("timeline preserves the spoken introduction and ordered write/pronounce/explain units", () => {
  const timeline = buildTeachingTimeline(lesson);
  assert.deepEqual(timeline.segments.map((item) => [item.kind, item.write]), [
    ["explain", null], ["pronounce", "x"], ["pronounce", "+ 2"],
    ["pronounce", "= 5"], ["explain", null], ["pronounce", "x = 5 - 2"],
  ]);
  assert.equal(timeline.stepRanges.length, 2);
  assert.ok(timeline.text.includes("একটি সমীকরণ সমাধান করি।"));
  assert.ok(timeline.text.includes("এক্স। এটি অজানা মান।"));
  assert.ok(timeline.text.includes("এবার দুই বিয়োগ করি।"));
  const unit = timeline.segments.find((item) => item.write === "+ 2");
  assert.equal(unit.pronounceEnd, unit.start + "যোগ দুই".length);
  assert.equal(unit.pronounceWords, 2);
});

test("active step and active segment follow provider audio timestamps", () => {
  const timeline = buildTeachingTimeline(lesson);
  const boundaries = boundariesForSegments(timeline.segments);
  assert.equal(activeStepAtTime(timeline.stepRanges, boundaries, 0.3), 0);
  const secondStepFirstBoundary = boundaries.find((item) =>
    item.source_start >= timeline.stepRanges[1].start && item.source_start < timeline.stepRanges[1].end
  );
  assert.equal(activeStepAtTime(timeline.stepRanges, boundaries, secondStepFirstBoundary.start + 0.01), 1);
  const indexed = indexTeachingBoundaries(timeline.segments, boundaries);
  assert.equal(activeSegmentAtTime(indexed, 0.3)?.kind, "explain");
  const firstPronounce = indexed.find((item) => item.kind === "pronounce");
  assert.equal(activeSegmentAtTime(indexed, firstPronounce.startTime + 0.01)?.kind, "pronounce");
});

test("provider alignment is trusted only when every original source word has a valid span", () => {
  const timeline = buildTeachingTimeline(lesson);
  const complete = boundariesForSegments(timeline.segments);
  assert.equal(hasCompleteTeachingAlignment(timeline.segments, complete), true);
  assert.equal(hasCompleteTeachingAlignment(timeline.segments, complete.slice(1)), false);
  const malformed = complete.map((item, index) => index === 0
    ? { ...item, source_end: item.source_start }
    : item);
  assert.equal(hasCompleteTeachingAlignment(timeline.segments, malformed), false);
});

test("board writing follows pronunciation word boundaries and finishes before explanation", () => {
  const timeline = buildTeachingTimeline(lesson);
  const segment = timeline.segments.find((item) => item.write === "+ 2");
  const words = [...segment.text.matchAll(/\S+/gu)];
  const boundaries = words.map((match, index) => ({
    text: match[0],
    start: 1 + index,
    end: 1.2 + index,
    source_start: segment.start + (match.index ?? 0),
    source_end: segment.start + (match.index ?? 0) + match[0].length,
  }));
  const indexed = indexTeachingBoundaries([segment], boundaries);
  assert.deepEqual(revealedWriteUnits(indexed, 0.9, 0), []);
  assert.deepEqual(revealedWriteUnits(indexed, 1.1, 0), ["+"]);
  assert.deepEqual(revealedWriteUnits(indexed, 2.1, 0), ["+ 2"]);
  // The following words belong to explain, not pronounce: the completed board line stays unchanged.
  assert.deepEqual(revealedWriteUnits(indexed, 4.1, 0), ["+ 2"]);
});

test("explicit semantic reveal groups map spoken words to exact board fragments", () => {
  const timeline = buildTeachingTimeline([{
    say: "এবার চিহ্নটি লিখি।",
    sequence: [{
      write: "+ 2",
      pronounce: "যোগ দুই",
      explain: "এটি দুই যোগ করার ধাপ।",
      reveal: [
        { write: "+", spoken: "যোগ" },
        { write: "2", spoken: "দুই" },
      ],
    }],
  }]);
  const segment = timeline.segments.find((item) => item.write === "+ 2");
  assert.deepEqual(segment.revealGroups, [
    { write: "+", startWordIndex: 0, endWordIndex: 0 },
    { write: "2", startWordIndex: 1, endWordIndex: 1 },
  ]);
  const boundaries = [...segment.text.matchAll(/\S+/gu)].map((match, index) => ({
    text: match[0],
    start: 1 + index,
    end: 1.2 + index,
    source_start: segment.start + (match.index ?? 0),
    source_end: segment.start + (match.index ?? 0) + match[0].length,
  }));
  const indexed = indexTeachingBoundaries([segment], boundaries);
  assert.deepEqual(revealedWriteUnits(indexed, 1.1, 0), ["+"]);
  assert.deepEqual(revealedWriteUnits(indexed, 2.1, 0), ["+ 2"]);
  assert.deepEqual(revealedWriteUnits(indexed, 4.1, 0), ["+ 2"]);
});

test("invalid semantic reveal groups fall back to bounded legacy reveal", () => {
  const timeline = buildTeachingTimeline([{
    say: "এবার চিহ্নটি লিখি।",
    sequence: [{
      write: "+ 2",
      pronounce: "যোগ দুই",
      explain: "এটি দুই যোগ করার ধাপ।",
      reveal: [
        { write: "+", spoken: "যোগ" },
        { write: "3", spoken: "দুই" },
      ],
    }],
  }]);
  const segment = timeline.segments.find((item) => item.write === "+ 2");
  assert.equal(segment.revealGroups, null);
  const boundaries = [...segment.text.matchAll(/\S+/gu)].map((match, index) => ({
    text: match[0],
    start: 1 + index,
    end: 1.2 + index,
    source_start: segment.start + (match.index ?? 0),
    source_end: segment.start + (match.index ?? 0) + match[0].length,
  }));
  const indexed = indexTeachingBoundaries([segment], boundaries);
  assert.deepEqual(revealedWriteUnits(indexed, 1.1, 0), ["+"]);
  assert.deepEqual(revealedWriteUnits(indexed, 2.1, 0), ["+ 2"]);
});

test("invalid semantic map never falls back to positional word-to-board-token guessing", () => {
  const timeline = buildTeachingTimeline([{
    say: "এবার ধাপে ধাপে লিখি।",
    sequence: [{
      write: "longword x",
      pronounce: "প্রথম দ্বিতীয়",
      explain: "এটি একটি উদাহরণ।",
      reveal: [
        { write: "x", spoken: "প্রথম" },
        { write: "longword", spoken: "দ্বিতীয়" },
      ],
    }],
  }]);
  const segment = timeline.segments.find((item) => item.write === "longword x");
  assert.equal(segment.revealGroups, null);
  assert.equal(segment.semanticRevealInvalid, true);
  const spoken = [...segment.text.matchAll(/\\S+/gu)].slice(0, 2);
  const boundaries = spoken.map((match, index) => ({
    text: match[0],
    start: 1 + index,
    end: 1.2 + index,
    source_start: segment.start + (match.index ?? 0),
    source_end: segment.start + (match.index ?? 0) + match[0].length,
  }));
  const indexed = indexTeachingBoundaries([segment], boundaries);
  assert.equal(revealedWriteUnits(indexed, 1.1, 0)[0], "longw");
  assert.notEqual(revealedWriteUnits(indexed, 1.1, 0)[0], "longword");
});

test("caption text reveals only words whose provider boundaries have started", () => {
  const segment = buildTeachingTimeline(lesson).segments.find((item) => item.write === "x");
  const firstWordEnd = segment.start + "এক্স".length;
  const indexed = indexTeachingBoundaries([segment], [{
    text: "এক্স",
    start: 0.2,
    end: 0.5,
    source_start: segment.start,
    source_end: firstWordEnd,
  }])[0];
  assert.equal(revealSegmentText(indexed, 0.05), "");
  assert.equal(revealSegmentText(indexed, 0.3), "এক্স");
});

test("legacy lesson without sequence stays readable without inventing write units", () => {
  const timeline = buildTeachingTimeline([{ say: "Legacy narration", draw: { content: "Existing board content" } }]);
  assert.equal(timeline.text, "Legacy narration");
  assert.equal(timeline.segments[0].write, null);
});

test("board writing accumulates across steps and never exposes spoken pronunciation", () => {
  const timeline = buildTeachingTimeline(lesson);
  const indexed = indexTeachingBoundaries(timeline.segments, boundariesForSegments(timeline.segments));
  const visible = revealedBoardByStep(indexed, 99);
  assert.deepEqual(visible.map((item) => item.stepIndex), [0, 1]);
  assert.deepEqual(visible[0].units, ["x", "+ 2", "= 5"]);
  assert.deepEqual(visible[1].units, ["x = 5 - 2"]);
  assert.ok(indexed.filter((item) => item.kind === "explain").every((item) => item.write === null));
});

test("unaligned audio receives duration-based fallback boundaries", () => {
  const timeline = buildTeachingTimeline(lesson);
  const estimated = estimateTeachingBoundaries(timeline.segments, 12);
  assert.ok(estimated.every((segment) => Number.isFinite(segment.startTime)));
  assert.ok(estimated.every((segment) => segment.boundaries.length > 0));
  assert.ok(estimated.at(-1).boundaries.at(-1).end <= 12.001);
});

test("partial provider alignment keeps exact times and estimates only missing words", () => {
  const timeline = buildTeachingTimeline(lesson);
  const target = timeline.segments.find((item) => item.write === "+ 2");
  const firstWord = target.text.trim().split(/\s+/u)[0];
  const exactStart = 1.25;
  const partial = mergeTeachingBoundaries(timeline.segments, [{
    text: firstWord,
    start: exactStart,
    end: exactStart + 0.2,
    source_start: target.start,
    source_end: target.start + firstWord.length,
  }], 12);
  const mergedTarget = partial.find((item) => item.write === "+ 2");
  assert.equal(mergedTarget.boundaries[0].start, exactStart);
  assert.equal(mergedTarget.startTime, exactStart);
  assert.equal(activeSegmentAtTime(partial, exactStart + 0.01), mergedTarget);
  assert.ok(mergedTarget.boundaries.length > 1);
  assert.ok(mergedTarget.boundaries.slice(1).every((item) => Number.isFinite(item.start)));
  assert.ok(partial.every((segment) => Number.isFinite(segment.startTime)));
});

test("Bengali grapheme segmentation never splits a combining cluster or emoji", () => {
  const glyphs = splitGraphemes("বাংলা😀");
  assert.equal(glyphs.join(""), "বাংলা😀");
  assert.equal(glyphs.at(-1), "😀");
  assert.ok(glyphs.length < Array.from("বাংলা😀").length);
  const timeline = buildTeachingTimeline([{
    say: "শব্দটি পড়ি।",
    sequence: [{ write: "বাংলা", pronounce: "বাংলা ভাষা", explain: "এটি একটি উদাহরণ।" }],
  }]);
  const segment = timeline.segments.find((item) => item.write === "বাংলা");
  const boundaries = [...segment.text.matchAll(/\S+/gu)].map((match, index) => ({
    text: match[0], start: 0.2 + index, end: 0.4 + index,
    source_start: segment.start + (match.index ?? 0),
    source_end: segment.start + (match.index ?? 0) + match[0].length,
  }));
  const indexed = indexTeachingBoundaries([segment], boundaries);
  const partial = revealedWriteUnits(indexed, 0.3, 0)[0];
  assert.equal(partial, splitGraphemes("বাংলা").slice(0, 1).join(""));
  assert.equal(revealedWriteUnits(indexed, 1.3, 0)[0], "বাংলা");
});

test("conservative grapheme fallback keeps Bengali marks, conjuncts and emoji sequences intact", () => {
  assert.deepEqual(splitGraphemesFallback("কি"), ["কি"]);
  assert.deepEqual(splitGraphemesFallback("প্র"), ["প্র"]);
  assert.deepEqual(splitGraphemesFallback("ক্ষ"), ["ক্ষ"]);
  assert.deepEqual(splitGraphemesFallback("ক্‌ষ"), ["ক্‌ষ"]);
  assert.deepEqual(splitGraphemesFallback("👩🏽‍🏫"), ["👩🏽‍🏫"]);
  assert.deepEqual(splitGraphemesFallback("🇧🇩"), ["🇧🇩"]);
  for (const sample of ["বাংলা", "জ্ঞ", "ত্র", "কী", "👩🏽‍🏫🇧🇩"]) {
    assert.equal(splitGraphemesFallback(sample).join(""), sample);
  }
});

test("malformed or out-of-segment source spans are discarded", () => {
  const segment = buildTeachingTimeline(lesson).segments.find((item) => item.write === "x");
  const indexed = indexTeachingBoundaries([segment], [
    { text: "bad", start: 0.1, end: 0.2, source_start: segment.start, source_end: segment.end + 10 },
    { text: "bad", start: -1, end: 0.2, source_start: segment.start, source_end: segment.start + 1 },
    { text: "good", start: 0.2, end: 0.4, source_start: segment.start, source_end: segment.start + 1 },
  ])[0];
  assert.equal(indexed.boundaries.length, 1);
  assert.equal(indexed.boundaries[0].text, "good");
});

test("does not render a draw expression again when the sequence already writes it", () => {
  const sequence = [{ write: "z = x + iy" }, { write: "|z| = √(x² + y²)" }];
  assert.equal(isDuplicateBoardSource(sequence, "z = x + iy |z| = √(x² + y²)"), true);
  assert.equal(isDuplicateBoardSource(sequence, "x² + y² = 4"), false);
  assert.equal(isDuplicateBoardSource([], "z = x + iy"), false);
});

test("plain-text mathematical powers display as proper superscripts", () => {
  assert.equal(formatBoardNotation("x^2 + y^{10} = a^n"), "x² + y¹⁰ = aⁿ");
  assert.equal(formatBoardNotation("x^2+y^2=4"), "x²+y²=4");
  assert.equal(formatBoardNotation("(x+1)^2 - x^-2"), "(x+1)² - x⁻²");
  assert.equal(formatBoardNotation("ordinary text stays unchanged"), "ordinary text stays unchanged");
});

export function buildTeachingTimeline(steps) {
  const segments = [];
  const stepRanges = [];
  const parts = [];
  let cursor = 0;

  steps.forEach((step, stepIndex) => {
    const start = cursor;
    const sequence = Array.isArray(step?.sequence) ? step.sequence : [];
    if (sequence.length) {
      sequence.forEach((unit, unitIndex) => {
        for (const kind of ["pronounce", "explain"]) {
          const value = typeof unit?.[kind] === "string" ? unit[kind].trim() : "";
          if (!value) throw new TypeError("A teaching sequence contains an empty spoken segment.");
          const segmentStart = cursor;
          const end = segmentStart + value.length;
          segments.push({ kind, text: value, start: segmentStart, end, stepIndex, unitIndex,
            write: kind === "pronounce" ? unit.write : null, startTime: null, boundaries: [] });
          parts.push(value);
          cursor = end + 1;
        }
      });
    } else {
      const value = typeof step?.say === "string" ? step.say.trim() : "";
      if (!value) throw new TypeError("A legacy lesson step has no narration.");
      const segmentStart = cursor;
      const end = segmentStart + value.length;
      segments.push({ kind: "explain", text: value, start: segmentStart, end, stepIndex,
        unitIndex: -1, write: null, startTime: null, boundaries: [] });
      parts.push(value);
      cursor = end + 1;
    }
    stepRanges.push({ index: stepIndex, start, end: cursor - 1, text: step?.say || "" });
  });
  return { text: parts.join("\n"), segments, stepRanges };
}

export function indexTeachingBoundaries(segments, boundaries) {
  return segments.map((segment) => {
    const matched = boundaries.filter((item) =>
      typeof item.source_start === "number" && Number.isInteger(item.source_start) &&
      item.source_start >= segment.start && item.source_start < segment.end &&
      Number.isFinite(item.start) && Number.isFinite(item.end) &&
      typeof item.source_end === "number" && Number.isInteger(item.source_end)
    );
    return { ...segment, startTime: matched[0]?.start ?? null, boundaries: matched };
  });
}

export function activeStepAtTime(stepRanges, boundaries, currentTime, leadSeconds = 0) {
  let active = 0;
  for (const range of stepRanges) {
    const first = boundaries.find((item) =>
      typeof item.source_start === "number" && Number.isInteger(item.source_start) &&
      item.source_start >= range.start && item.source_start < range.end && Number.isFinite(item.start)
    );
    if (first && first.start <= currentTime + leadSeconds) active = range.index;
    else if (first && first.start > currentTime + leadSeconds) break;
  }
  return active;
}

export function activeSegmentAtTime(segments, currentTime, leadSeconds = 0) {
  let active = null;
  for (const segment of segments) {
    if (segment.startTime === null) continue;
    if (segment.startTime > currentTime + leadSeconds) break;
    active = segment;
  }
  return active;
}

function splitGraphemes(value) {
  const text = String(value ?? "");
  if (typeof Intl !== "undefined" && typeof Intl.Segmenter === "function") {
    return Array.from(new Intl.Segmenter("bn", { granularity: "grapheme" }).segment(text), item => item.segment);
  }
  // Fallback for older browsers: keep Bengali combining marks and virama-linked
  // consonants attached so a visible update never starts with a broken matra.
  const result = [];
  for (const character of Array.from(text)) {
    if (result.length && (/[\\p{M}]/u.test(character) || result[result.length - 1].endsWith("\\u09CD"))) {
      result[result.length - 1] += character;
    } else {
      result.push(character);
    }
  }
  return result;
}

function graphemeSafeEnd(value, requestedEnd) {
  const graphemes = splitGraphemes(value);
  let safeEnd = 0;
  let cursor = 0;
  for (const grapheme of graphemes) {
    cursor += grapheme.length;
    if (cursor > requestedEnd) break;
    safeEnd = cursor;
  }
  return safeEnd;
}

export function revealSegmentText(segment, currentTime, leadSeconds = 0) {
  let end = segment.start;
  for (const item of segment.boundaries) {
    if (item.start <= currentTime + leadSeconds) end = Math.max(end, Math.min(segment.end, item.source_end));
  }
  const requestedEnd = Math.max(0, end - segment.start);
  return segment.text.slice(0, graphemeSafeEnd(segment.text, requestedEnd)).trimEnd();
}

export function revealedWriteUnits(segments, currentTime, stepIndex, leadSeconds = 0) {
  const visible = [];
  for (const segment of segments) {
    if (segment.kind !== "pronounce" || segment.stepIndex !== stepIndex || !segment.write) continue;
    const boundaries = segment.boundaries.filter(item => Number.isFinite(item.start) && Number.isFinite(item.end));
    if (!boundaries.length) continue;
    const start = boundaries[0].start;
    const end = boundaries[boundaries.length - 1].end;
    const now = currentTime + leadSeconds;
    if (now < start) break;
    const graphemes = splitGraphemes(segment.write);
    if (!graphemes.length) continue;
    const progress = end > start ? Math.max(0, Math.min(1, (now - start) / (end - start))) : 1;
    const count = progress >= 1 ? graphemes.length : Math.ceil(graphemes.length * progress);
    const visibleText = graphemes.slice(0, count).join("");
    if (visibleText) visible.push(visibleText);
  }
  return visible;
}

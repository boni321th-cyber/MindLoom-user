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
          segments.push({
            kind, text: value, start: segmentStart, end,
            stepIndex, unitIndex,
            write: kind === "pronounce" ? unit.write : null,
          });
          parts.push(value);
          cursor = end + 1;
        }
      });
    } else {
      const value = typeof step?.say === "string" ? step.say.trim() : "";
      if (!value) throw new TypeError("A legacy lesson step has no narration.");
      const segmentStart = cursor;
      const end = segmentStart + value.length;
      segments.push({ kind: "explain", text: value, start: segmentStart, end, stepIndex, unitIndex: -1, write: null });
      parts.push(value);
      cursor = end + 1;
    }
    stepRanges.push({ index: stepIndex, start, end: cursor - 1, text: step?.say || "" });
  });

  return { text: parts.join("\n"), segments, stepRanges };
}

function firstBoundaryForSegment(segment, boundaries) {
  return boundaries.find((item) =>
    typeof item.source_start === "number" && Number.isInteger(item.source_start) &&
    item.source_start >= segment.start && item.source_start < segment.end &&
    Number.isFinite(item.start)
  );
}

export function activeStepAtTime(stepRanges, boundaries, currentTime, leadSeconds = 0.12) {
  let active = 0;
  for (const range of stepRanges) {
    const first = boundaries.find((item) =>
      typeof item.source_start === "number" && Number.isInteger(item.source_start) &&
      item.source_start >= range.start && item.source_start < range.end &&
      Number.isFinite(item.start)
    );
    if (first && first.start <= currentTime + leadSeconds) active = range.index;
    else if (first && first.start > currentTime + leadSeconds) break;
  }
  return active;
}

export function activeSegmentAtTime(segments, boundaries, currentTime, leadSeconds = 0.12) {
  let active = null;
  for (const segment of segments) {
    const first = firstBoundaryForSegment(segment, boundaries);
    if (first && first.start <= currentTime + leadSeconds) active = segment;
    else if (first && first.start > currentTime + leadSeconds) break;
  }
  return active;
}

export function revealSegmentText(segment, boundaries, currentTime, leadSeconds = 0.12) {
  let end = segment.start;
  for (const item of boundaries) {
    if (typeof item.source_start === "number" && Number.isInteger(item.source_start) &&
        typeof item.source_end === "number" && Number.isInteger(item.source_end) &&
        item.source_start >= segment.start && item.source_start < segment.end &&
        Number.isFinite(item.start) && item.start <= currentTime + leadSeconds) {
      end = Math.max(end, Math.min(segment.end, item.source_end));
    }
  }
  return segment.text.slice(0, Math.max(0, end - segment.start)).trimEnd();
}

export function revealedWriteUnits(segments, boundaries, currentTime, stepIndex, leadSeconds = 0.12) {
  const visible = [];
  for (const segment of segments) {
    if (segment.kind !== "pronounce" || segment.stepIndex !== stepIndex || !segment.write) continue;
    const first = firstBoundaryForSegment(segment, boundaries);
    if (first && first.start <= currentTime + leadSeconds) visible.push(segment.write);
  }
  return visible;
}

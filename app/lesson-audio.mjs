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
  let boundaryIndex = 0;
  return segments.map((segment) => {
    const matched = [];
    while (boundaryIndex < boundaries.length) {
      const item = boundaries[boundaryIndex];
      if (typeof item.source_start !== "number" || !Number.isInteger(item.source_start)) {
        boundaryIndex += 1;
        continue;
      }
      if (item.source_start < segment.start) { boundaryIndex += 1; continue; }
      if (item.source_start >= segment.end) break;
      if (Number.isFinite(item.start) && Number.isFinite(item.end) &&
          typeof item.source_end === "number" && Number.isInteger(item.source_end)) matched.push(item);
      boundaryIndex += 1;
    }
    return { ...segment, startTime: matched[0]?.start ?? null, boundaries: matched };
  });
}

export function activeStepAtTime(stepRanges, boundaries, currentTime, leadSeconds = 0.12) {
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

export function activeSegmentAtTime(segments, currentTime, leadSeconds = 0.12) {
  let low = 0, high = segments.length - 1, active = null;
  while (low <= high) {
    const middle = (low + high) >> 1;
    const startTime = segments[middle].startTime;
    if (startTime === null || startTime > currentTime + leadSeconds) high = middle - 1;
    else { active = segments[middle]; low = middle + 1; }
  }
  return active;
}

export function revealSegmentText(segment, currentTime, leadSeconds = 0.12) {
  let end = segment.start;
  for (const item of segment.boundaries) {
    if (item.start <= currentTime + leadSeconds) end = Math.max(end, Math.min(segment.end, item.source_end));
  }
  return segment.text.slice(0, Math.max(0, end - segment.start)).trimEnd();
}

export function revealedWriteUnits(segments, currentTime, stepIndex, leadSeconds = 0.12) {
  const visible = [];
  for (const segment of segments) {
    if (segment.startTime !== null && segment.startTime > currentTime + leadSeconds) break;
    if (segment.kind === "pronounce" && segment.stepIndex === stepIndex && segment.write) {
      if (segment.startTime !== null) visible.push(segment.write);
    }
  }
  return visible;
}

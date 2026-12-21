export function buildStepRanges(steps) {
  let cursor = 0;
  return steps.map((step, index) => {
    const text = typeof step?.say === "string" ? step.say : "";
    const start = cursor, end = start + text.length;
    cursor = end + (index < steps.length - 1 ? 2 : 0);
    return { index, start, end, text };
  });
}
export function activeStepAtTime(stepRanges, boundaries, currentTime, leadSeconds = 0.12) {
  let active = 0;
  for (const range of stepRanges) {
    const first = boundaries.find((item) =>
      Number.isInteger(item.source_start) && item.source_start >= range.start &&
      item.source_start < range.end && Number.isFinite(item.start)
    );
    if (first && first.start <= currentTime + leadSeconds) active = range.index;
    else if (first && first.start > currentTime + leadSeconds) break;
  }
  return active;
}
export function revealAlignedText(text, boundaries, currentTime, leadSeconds = 0.12) {
  let end = 0;
  for (const item of boundaries) {
    if (Number.isInteger(item.source_end) && Number.isFinite(item.start) &&
        item.start <= currentTime + leadSeconds) end = Math.max(end, item.source_end);
  }
  return text.slice(0, end).trimEnd();
}

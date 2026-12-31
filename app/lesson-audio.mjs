const SUPERSCRIPT_CHARACTERS = {
  "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴",
  "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹",
  "+": "⁺", "-": "⁻", "=": "⁼", "(": "⁽", ")": "⁾",
  "a": "ᵃ", "b": "ᵇ", "i": "ⁱ", "n": "ⁿ", "m": "ᵐ",
  "x": "ˣ", "y": "ʸ", "T": "ᵀ", "k": "ᵏ", "r": "ʳ",
};

/** Render plain-text powers as typographic superscripts without changing speech text. */
export function formatBoardNotation(value) {
  return String(value ?? "").replace(
    /(\([^()]+\)|[A-Za-zΑ-Ωα-ω0-9])\^(?:\{([^{}]+)\}|(-?\d+|[A-Za-z]))/gu,
    (match, base, bracedExponent, plainExponent) => {
      const exponent = bracedExponent ?? plainExponent ?? "";
      const superscript = [...exponent].map((character) => SUPERSCRIPT_CHARACTERS[character]);
      return superscript.length && superscript.every(Boolean)
        ? base + superscript.join("")
        : match;
    },
  );
}

function buildRevealGroups(pronounce, reveal, write) {
  if (!Array.isArray(reveal) || reveal.length === 0) return null;
  if (reveal.some((fragment) => !fragment || typeof fragment.write !== "string" ||
      typeof fragment.spoken !== "string" || !fragment.write.trim() || !fragment.spoken.trim())) return null;
  const stripTerminalPunctuation = (value) => String(value ?? "").replace(/[।.!?]+$/u, "");
  const expectedWords = stripTerminalPunctuation(pronounce).match(/\S+/gu) || [];
  const mappedSpeech = reveal.map((fragment) => fragment.spoken.trim()).join(" ");
  const mappedWords = stripTerminalPunctuation(mappedSpeech).match(/\S+/gu) || [];
  const expectedWrite = String(write ?? "").trim().match(/\S+/gu) || [];
  const mappedWrite = reveal.map((fragment) => fragment.write.trim()).join(" ").match(/\S+/gu) || [];
  if (expectedWords.length !== mappedWords.length ||
      expectedWords.some((word, index) => word !== mappedWords[index]) ||
      expectedWrite.length !== mappedWrite.length ||
      expectedWrite.some((word, index) => word !== mappedWrite[index])) return null;

  const groups = [];
  let cursor = 0;
  for (const fragment of reveal) {
    const words = fragment.spoken.match(/\S+/gu) || [];
    groups.push({ write: fragment.write.trim(), startWordIndex: cursor, endWordIndex: cursor + words.length - 1 });
    cursor += words.length;
  }
  return groups;
}

/**
 * True only when every spoken teaching unit has an exact semantic board-to-speech map.
 * Provider word timestamps alone do not prove which board fragment a word represents.
 */
export function hasCompleteSemanticRevealMapping(steps) {
  if (!Array.isArray(steps) || steps.length === 0) return false;
  return steps.every((step) => {
    const sequence = Array.isArray(step?.sequence) ? step.sequence : [];
    const board = typeof step?.draw?.content === "string" ? step.draw.content : "";
    if (!sequence.length || !board.trim()) return false;
    const reconstructed = sequence.map((unit) => String(unit?.write ?? "")).join(" ");
    const normalize = (value) => String(value ?? "").trim().split(/\s+/u).join(" ");
    if (normalize(reconstructed) !== normalize(board)) return false;
    return sequence.every((unit) => {
      const writeWords = String(unit?.write ?? "").trim().split(/\s+/u).filter(Boolean);
      const spokenWords = String(unit?.pronounce ?? "").trim().split(/\s+/u).filter(Boolean);
      if (unit?.reveal == null && writeWords.length === 1 && spokenWords.length === 1) return true;
      return buildRevealGroups(unit?.pronounce, unit?.reveal, unit?.write) !== null;
    });
  });
}

export function buildTeachingTimeline(steps) {
  const segments = [];
  const stepRanges = [];
  const parts = [];
  let cursor = 0;

  steps.forEach((step, stepIndex) => {
    const start = cursor;
    const sequence = Array.isArray(step?.sequence) ? step.sequence : [];
    if (sequence.length) {
      const introduction = typeof step?.say === "string" ? step.say.trim() : "";
      if (introduction) {
        const segmentStart = cursor;
        const end = segmentStart + introduction.length;
        segments.push({ kind: "explain", text: introduction, start: segmentStart, end, stepIndex,
          unitIndex: -1, write: null, pronounceEnd: null, pronounceWords: 0, startTime: null, boundaries: [] });
        parts.push(introduction);
        cursor = end + 1;
      }
      sequence.forEach((unit, unitIndex) => {
        const pronounce = typeof unit?.pronounce === "string" ? unit.pronounce.trim() : "";
        const explain = typeof unit?.explain === "string" ? unit.explain.trim() : "";
        if (!pronounce || !explain) throw new TypeError("A teaching sequence contains an empty spoken segment.");
        const separator = /[\u0980-\u09FF]/u.test(pronounce + explain) ? "। " : ". ";
        const spokenPronounce = pronounce.replace(/[।.!?]+$/u, "") || pronounce;
        const value = spokenPronounce + separator + explain;
        const segmentStart = cursor;
        const end = segmentStart + value.length;
        const pronounceEnd = segmentStart + spokenPronounce.length;
        const pronounceWords = (spokenPronounce.match(/\S+/gu) || []).length;
        const revealGroups = buildRevealGroups(spokenPronounce, unit.reveal, unit.write);
        segments.push({ kind: "pronounce", text: value, start: segmentStart, end, stepIndex, unitIndex,
          write: unit.write, revealGroups,
          semanticRevealInvalid: unit.reveal != null && revealGroups === null,
          pronounceEnd, pronounceWords, startTime: null, boundaries: [] });
        parts.push(value);
        cursor = end + 1;
      });
    } else {
      const value = typeof step?.say === "string" ? step.say.trim() : "";
      if (!value) throw new TypeError("A legacy lesson step has no narration.");
      const segmentStart = cursor;
      const end = segmentStart + value.length;
      segments.push({ kind: "explain", text: value, start: segmentStart, end, stepIndex,
        unitIndex: -1, write: null, pronounceEnd: null, pronounceWords: 0, startTime: null, boundaries: [] });
      parts.push(value);
      cursor = end + 1;
    }
    stepRanges.push({ index: stepIndex, start, end: cursor - 1, text: step?.say || "" });
  });
  return { text: parts.join("\n"), segments, stepRanges };
}

/**
 * Conservative fallback for environments without Intl.Segmenter.
 * Keeps combining marks, Bengali virama conjuncts, joiners, emoji modifiers,
 * variation selectors and regional-indicator pairs attached to their base.
 * It intentionally prefers a larger intact cluster over a broken grapheme.
 */
export function splitGraphemesFallback(value) {
  const characters = Array.from(String(value ?? ""));
  const clusters = [];
  const isMark = (character) => /\p{M}/u.test(character);
  const isVariationSelector = (character) => {
    const code = character.codePointAt(0);
    return (code >= 0xfe00 && code <= 0xfe0f) || (code >= 0xe0100 && code <= 0xe01ef);
  };
  const isEmojiModifier = (character) => {
    const code = character.codePointAt(0);
    return code >= 0x1f3fb && code <= 0x1f3ff;
  };
  const isRegionalIndicator = (character) => {
    const code = character.codePointAt(0);
    return code >= 0x1f1e6 && code <= 0x1f1ff;
  };
  const isJoiner = (character) => character === "\u200d" || character === "\u200c";
  const isVirama = (character) => /\u09cd|\u094d|\u0acd|\u0b4d|\u0c4d|\u0ccd|\u0d4d|\u0dca/u.test(character);

  for (const character of characters) {
    const previousCluster = clusters.at(-1);
    const previousCharacter = previousCluster ? Array.from(previousCluster).at(-1) : "";
    const regionalCount = previousCluster
      ? Array.from(previousCluster).filter(isRegionalIndicator).length
      : 0;
    const joinsPrevious = Boolean(previousCluster) && (
      isMark(character) ||
      isVariationSelector(character) ||
      isEmojiModifier(character) ||
      isJoiner(character) ||
      isJoiner(previousCharacter) ||
      isVirama(previousCharacter) ||
      (isRegionalIndicator(character) && isRegionalIndicator(previousCharacter) && regionalCount % 2 === 1) ||
      (previousCharacter === "\r" && character === "\n")
    );
    if (joinsPrevious) clusters[clusters.length - 1] += character;
    else clusters.push(character);
  }
  return clusters;
}

export function splitGraphemes(value) {
  const text = String(value ?? "");
  try {
    if (typeof Intl !== "undefined" && typeof Intl.Segmenter === "function") {
      return Array.from(new Intl.Segmenter("bn", { granularity: "grapheme" }).segment(text), (item) => item.segment);
    }
  } catch {
    // Fall through to the conservative Unicode-aware fallback.
  }
  return splitGraphemesFallback(text);
}

export function indexTeachingBoundaries(segments, boundaries) {
  return segments.map((segment) => {
    const matched = boundaries.filter((item) =>
      typeof item.source_start === "number" && Number.isInteger(item.source_start) &&
      typeof item.source_end === "number" && Number.isInteger(item.source_end) &&
      item.source_start >= segment.start && item.source_start < segment.end &&
      item.source_end > item.source_start && item.source_end <= segment.end &&
      Number.isFinite(item.start) && item.start >= 0 &&
      Number.isFinite(item.end) && item.end >= item.start
    ).sort((left, right) => left.start - right.start || left.source_start - right.source_start);
    return { ...segment, startTime: matched[0]?.start ?? null, boundaries: matched };
  });
}

export function hasCompleteTeachingAlignment(segments, boundaries) {
  const indexed = indexTeachingBoundaries(segments, Array.isArray(boundaries) ? boundaries : []);
  return indexed.every((segment) => {
    const expected = [...segment.text.matchAll(/\S+/gu)].map((match) => {
      const start = segment.start + (match.index ?? 0);
      return `${start}:${start + match[0].length}`;
    });
    if (!expected.length) return true;
    const actual = new Set(segment.boundaries.map((item) => `${item.source_start}:${item.source_end}`));
    return expected.every((span) => actual.has(span));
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

export function revealSegmentText(segment, currentTime, leadSeconds = 0) {
  let end = segment.start;
  for (const item of segment.boundaries) {
    if (Number.isFinite(item.start) && item.start <= currentTime + leadSeconds &&
        Number.isInteger(item.source_end) && item.source_end > segment.start) {
      end = Math.max(end, Math.min(segment.end, item.source_end));
    }
  }
  return segment.text.slice(0, Math.max(0, end - segment.start)).trimEnd();
}

export function estimateTeachingBoundaries(segments, duration) {
  if (!Number.isFinite(duration) || duration <= 0) return segments;
  const weights = segments.map((segment) => Math.max(1, segment.text.length));
  const total = weights.reduce((sum, weight) => sum + weight, 0);
  let elapsed = 0;
  return segments.map((segment, index) => {
    const segmentDuration = duration * weights[index] / total;
    const segmentStart = elapsed;
    elapsed += segmentDuration;
    const boundaries = [...segment.text.matchAll(/\S+/gu)].map((match) => {
      const offset = match.index ?? 0;
      const endOffset = offset + match[0].length;
      return {
        text: match[0],
        start: segmentStart + segmentDuration * offset / Math.max(1, segment.text.length),
        end: segmentStart + segmentDuration * endOffset / Math.max(1, segment.text.length),
        source_start: segment.start + offset,
        source_end: segment.start + endOffset,
      };
    });
    return { ...segment, startTime: segmentStart, boundaries };
  });
}

/** Keep exact provider word timings where available and estimate only unmatched words. */
export function mergeTeachingBoundaries(segments, boundaries, duration) {
  const estimated = estimateTeachingBoundaries(segments, duration);
  const exact = indexTeachingBoundaries(segments, Array.isArray(boundaries) ? boundaries : []);
  return estimated.map((segment, index) => {
    const exactBySpan = new Map(
      exact[index].boundaries.map((item) => [`${item.source_start}:${item.source_end}`, item]),
    );
    const merged = segment.boundaries.map((item) =>
      exactBySpan.get(`${item.source_start}:${item.source_end}`) ?? item,
    );
    return { ...segment, startTime: merged[0]?.start ?? segment.startTime, boundaries: merged };
  });
}

export function revealedBoardByStep(segments, currentTime, leadSeconds = 0) {
  const byStep = new Map();
  for (const segment of segments) {
    if (segment.kind !== "pronounce" || typeof segment.write !== "string" || !segment.write ||
        segment.startTime === null || !Number.isFinite(segment.pronounceEnd)) continue;
    if (segment.startTime > currentTime + leadSeconds) break;
    const spokenBoundaries = segment.boundaries
      .filter((item) =>
        Number.isFinite(item.start) && Number.isFinite(item.end) && item.end >= item.start &&
        Number.isInteger(item.source_start) && item.source_start >= segment.start &&
        item.source_start < segment.pronounceEnd
      )
      .sort((left, right) => left.start - right.start || left.source_start - right.source_start);
    const spokenWordStarts = [...new Set(spokenBoundaries.map((item) => item.source_start))];
    const totalSpokenWords = Math.max(1, segment.pronounceWords || spokenWordStarts.length);
    const startedWords = Math.min(totalSpokenWords,
      spokenBoundaries.filter((item) => item.start <= currentTime + leadSeconds)
        .reduce((seen, item) => seen.add(item.source_start), new Set()).size);
    if (startedWords === 0) continue;

    let partial;
    if (Array.isArray(segment.revealGroups) && segment.revealGroups.length) {
      partial = segment.revealGroups
        .filter((group) => group.endWordIndex < startedWords)
        .map((group) => group.write)
        .join(" ");
    } else {
      const writeTokens = segment.write.match(/\S+/gu) || [];
      if (!segment.semanticRevealInvalid && writeTokens.length === 1 && totalSpokenWords === 1) {
        partial = writeTokens[0];
      } else {
        // Without a valid semantic map, do not guess that spoken word N means board token N.
        // Advance conservatively through graphemes until the model supplies a verified map.
        const glyphs = splitGraphemes(segment.write);
        const count = Math.min(glyphs.length, Math.ceil(glyphs.length * startedWords / totalSpokenWords));
        partial = glyphs.slice(0, count).join("");
      }
    }
    partial = partial.trimEnd();
    if (!partial) continue;
    const units = byStep.get(segment.stepIndex) || [];
    units[segment.unitIndex] = partial;
    byStep.set(segment.stepIndex, units);
  }
  return [...byStep.entries()]
    .sort(([a], [b]) => a - b)
    .map(([stepIndex, units]) => ({ stepIndex, units: units.filter((unit) => typeof unit === "string" && unit.length > 0) }));
}

export function revealedWriteUnits(segments, currentTime, stepIndex, leadSeconds = 0) {
  return revealedBoardByStep(segments, currentTime, leadSeconds)
    .find((item) => item.stepIndex === stepIndex)?.units ?? [];
}

/** Avoid rendering a full draw expression a second time when the writing sequence already spells it out. */
export function isDuplicateBoardSource(sequence, source) {
  if (!Array.isArray(sequence) || sequence.length === 0 || typeof source !== "string" || !source.trim()) return false;
  const normalize = (value) => value.normalize("NFKC").replace(/\s+/gu, "").replace(/\\(?:left|right)\b/g, "").replace(/[${}]/g, "");
  const written = sequence.map((unit) => typeof unit?.write === "string" ? unit.write : "").filter(Boolean).join("");
  return Boolean(written) && normalize(source) === normalize(written);
}

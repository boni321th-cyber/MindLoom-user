export type LessonStepRange = { index: number; start: number; end: number; text: string };
export type LessonWordBoundary = { text: string; start: number; end: number; source_start: number | null; source_end: number | null };
export function buildStepRanges(steps: Array<{ say?: unknown }>): LessonStepRange[];
export function activeStepAtTime(stepRanges: LessonStepRange[], boundaries: LessonWordBoundary[], currentTime: number, leadSeconds?: number): number;
export function revealAlignedText(text: string, boundaries: LessonWordBoundary[], currentTime: number, leadSeconds?: number): string;

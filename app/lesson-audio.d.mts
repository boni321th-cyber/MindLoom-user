export type LessonTimelineSegment = {
  kind: "pronounce" | "explain";
  text: string;
  start: number;
  end: number;
  stepIndex: number;
  unitIndex: number;
  write: string | null;
};
export type LessonStepRange = { index: number; start: number; end: number; text: string };
export type LessonWordBoundary = { text: string; start: number; end: number; source_start: number | null; source_end: number | null };
export type TeachingTimeline = { text: string; segments: LessonTimelineSegment[]; stepRanges: LessonStepRange[] };
export function buildTeachingTimeline(steps: Array<{ say?: unknown; sequence?: Array<{ write: string; pronounce: string; explain: string }> }>): TeachingTimeline;
export function activeStepAtTime(stepRanges: LessonStepRange[], boundaries: LessonWordBoundary[], currentTime: number, leadSeconds?: number): number;
export function activeSegmentAtTime(segments: LessonTimelineSegment[], boundaries: LessonWordBoundary[], currentTime: number, leadSeconds?: number): LessonTimelineSegment | null;
export function revealSegmentText(segment: LessonTimelineSegment, boundaries: LessonWordBoundary[], currentTime: number, leadSeconds?: number): string;
export function revealedWriteUnits(segments: LessonTimelineSegment[], boundaries: LessonWordBoundary[], currentTime: number, stepIndex: number, leadSeconds?: number): string[];

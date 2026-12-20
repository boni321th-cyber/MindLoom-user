export type LessonSpeechStep = {
  say: string;
  draw?: { content?: string; expression?: string; [key: string]: unknown };
  audio?: string;
  audio_mime?: "audio/mpeg";
};
export type LessonSpeechConfig = {
  text: string;
  boardText: string;
  language: "bn-BD" | "en-US";
};
export function lessonSpeechConfig(step: LessonSpeechStep): LessonSpeechConfig;

export type LessonVoiceState = "idle" | "speaking" | "paused";
export type LessonSpeechCallbacks = {
  onState?: (state: LessonVoiceState) => void;
  onError?: (message: string) => void;
};
export type LessonSpeechController = {
  speak: (step: LessonSpeechStep, options?: { rate?: number; onEnd?: () => void; onError?: (event: { error?: string }) => void; onBoundary?: (event: { charIndex: number; charLength?: number }) => void }) => LessonSpeechConfig;
  setRate: (rate: number) => void;
  pause: () => boolean;
  resume: () => boolean;
  stop: () => void;
  dispose: () => void;
};
export function createLessonSpeechController(
  synthesis: SpeechSynthesis,
  createUtterance: (text: string) => SpeechSynthesisUtterance,
  callbacks?: LessonSpeechCallbacks,
): LessonSpeechController;


export function nextTextUnitEnd(text: string, current?: number): number;
export function countRemainingTextUnits(text: string, current?: number): number;
export function boardTextProgressFromSpeech(
  speechText: string, boardText: string, speechProgress: number, current?: number
): number;

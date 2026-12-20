declare module "lesson-voice" {
  export type LessonSpeechStep = {
    say: string;
    draw?: { content?: string; expression?: string };
    audio?: string;
    audio_mime?: "audio/mpeg";
  };

  export type LessonSpeechOptions = {
    rate?: number;
    onEnd?: () => void;
    onError?: (event: { error?: string }) => void;
    onBoundary?: (event: { charIndex: number; charLength?: number; name?: string }) => void;
  };

  export type LessonSpeechController = {
    speak(step: LessonSpeechStep, options?: LessonSpeechOptions): {
      text: string;
      boardText: string;
      language: "bn-BD" | "en-US";
    };
    setRate(rate: number): void;
    pause(): boolean;
    resume(): boolean;
    stop(): void;
    dispose(): void;
  };

  export function createLessonSpeechController(
    synthesis: SpeechSynthesis,
    createUtterance: (text: string) => SpeechSynthesisUtterance,
    callbacks?: {
      onState?: (state: "idle" | "speaking" | "paused") => void;
      onError?: (message: string) => void;
    },
  ): LessonSpeechController;
}

declare module "lesson-voice" {
  export function createLessonSpeechController(
    synthesis: SpeechSynthesis,
    createUtterance: (text: string) => SpeechSynthesisUtterance,
    callbacks?: { onError?: (message: string) => void },
  ): {
    speak(step: unknown, options?: {
      rate?: number;
      onEnd?: () => void;
      onBoundary?: (event: SpeechSynthesisEvent) => void;
    }): void;
    pause(): void;
    resume(): void;
    dispose(): void;
  };

  export function spokenTextProgress(
    event: { charIndex?: number; charLength?: number } | null | undefined,
    text: string,
    current?: number,
  ): number;
}

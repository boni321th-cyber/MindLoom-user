# Browser Animation and Synchronization Contracts

## Active learner lesson board

- The HTML audio element's `currentTime` is the sole playback clock. Do not create an independent timer for speech or writing.
- Use provider word-boundary timestamps when source spans are valid. The API maps prepared speech back to original source-text spans before sending boundaries to the browser.
- A sequence board unit is revealed during its own `pronounce` phrase. The subsequent `explain` phrase must not continue revealing that unit.
- When write-token count matches pronounce-word count, reveal the corresponding board token at each spoken-word boundary. When they differ, reveal by Unicode grapheme clusters; never slice Bangla text by UTF-16 code unit.
- If provider alignment is incomplete, estimate only missing word boundaries from media duration and text position. Keep exact provider boundaries, disclose the approximation, and never label the result exact.
- Pause and seek events repaint from the audio element's current time. Resume schedules frames only while audio is playing.
- Speed changes affect the media element; the same media clock continues to drive captions and board writing.
- The audio element does not autoplay. The initial play action must follow a direct user gesture.
- Hidden tabs cancel outstanding animation frames and repaint when visible.
- Reduced-motion preferences must disable or minimize visual writing animation without changing audio timing or lesson content.

## Legacy Python HTML templates

`src/engines/lesson_player.py` and `src/engines/handwriting_engine.py` contain separate HTML templates with their own proportional character reveal loops. They are not the synchronization implementation used by the active Next.js learner page. Keep them clearly classified as legacy until a complete repository call-site audit proves they can be safely removed; do not use their timing behavior as evidence for the active learner UI.

## Verification boundary

These are source-level contracts. Real browser behavior, native-speaker pronunciation quality, timing error, accessibility and mobile-device performance still require Playwright/browser validation on target devices. Synthetic timestamp tests prove deterministic mapping logic only; they do not prove that provider timestamps match human-perceived pronunciation.

# Real-device Bengali voice and board synchronization QA

## Why this is separate from CI

Chromium automation can verify event ordering, caption mapping, playback controls, and responsive overflow. It cannot judge whether a Bengali voice sounds natural, whether pronunciation is comfortable to listen to, or whether a real phone's audio focus and browser media stack behave correctly. No physical-device or human listening result is claimed by this checklist.

## Test setup

- Use a real Android phone and a real tablet; record model, OS version, browser name/version, and screen size.
- Use the production candidate URL and a normal learner account/test session. Do not use a mock speech provider.
- Test both generated SpeechSynthesis speech and an actual MP3-backed lesson when the feature is available.
- Test once on device speakers and once with headphones.
- Record the app build/commit, date, locale, selected Bengali voice (if shown), and network condition.

## Test cases

| ID | Scenario | What the tester must observe | Result |
|---|---|---|---|
| BD-01 | Bengali lesson, normal speed | Pronunciation, word boundaries, sentence rhythm and board text are understandable and natural | Not run |
| BD-02 | Bengali lesson, slower speed | Speech remains intelligible; captions do not run ahead or lag visibly | Not run |
| BD-03 | MP3 playback from start | Audio begins, captions start at the matching first segment, no duplicate narration | Not run |
| BD-04 | Seek forward and backward | Captions follow the actual audio timestamp after seeking | Not run |
| BD-05 | Pause and resume | Audio and board stop together; resume continues from the correct point | Not run |
| BD-06 | Background/foreground app | Returning to the browser does not leave speech and captions in different states | Not run |
| BD-07 | Incoming call/audio focus interruption | Playback pauses or recovers coherently; no overlapping utterances | Not run |
| BD-08 | Screen rotation and narrow viewport | Board remains readable, controls reachable, no clipped captions or horizontal page overflow | Not run |
| BD-09 | Long Bengali sentence and punctuation | Natural pauses, punctuation, numerals, mathematical symbols and English technical terms are spoken acceptably | Not run |
| BD-10 | Network interruption during MP3 load | Clear recoverable error; no false playing state or advancing captions without audio | Not run |

## Human scoring

For BD-01, BD-02 and BD-09, each listener should score separately from 1 (unusable) to 5 (excellent):

- Bengali pronunciation and phoneme clarity
- Naturalness, rhythm and pauses
- Correct pronunciation of numerals, units and technical terms
- Listening comfort over a multi-minute explanation
- Caption-to-speech alignment

For BD-03 through BD-10 record observed defects, steps to reproduce, and a short screen recording where privacy permits. A test passes only when the tester records the device/build and observed result; an empty checklist is not a pass.

## Result record template

- Tester:
- Date/time:
- App commit/build:
- Device model and Android version:
- Browser and version:
- Screen dimensions / orientation:
- Network condition:
- Speech path (SpeechSynthesis / MP3):
- Selected voice and rate:
- Test IDs and pass/fail:
- Naturalness scores (1–5):
- Defects with reproduction steps:
- Evidence location:

## Acceptance

Do not mark device QA complete until at least one phone and one tablet have been tested, both speech paths have been exercised where available, all synchronization cases pass, and two listeners independently rate Bengali naturalness. If only one listener is available, record that limitation rather than claiming full acceptance.

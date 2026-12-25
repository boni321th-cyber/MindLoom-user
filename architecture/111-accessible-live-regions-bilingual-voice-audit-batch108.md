# 111 — Accessible Live Regions, Bilingual Speech & Reduced-Motion Teaching Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 108  
**Document ID:** MINDLOOM-ACCESSIBLE-VOICE-111  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — frontend source audit; no screen-reader or browser accessibility test run  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** ARIA live-region behavior during progressive captions/board writing, keyboard access, reduced motion, bilingual Bangla-English language metadata and accessible math output.  
**Change type:** Documentation only. No frontend code, tests, dependencies, audio, database, merge or deployment changed.

---

## 0. Executive conclusion

MindLoom has several positive accessibility foundations:
- document language is declared as Bengali (bn);
- many controls have Bengali accessible labels;
- captions can be toggled on/off;
- playback speed options are present;
- error and status messages use alert/status roles;
- CSS includes prefers-reduced-motion rules;
- the board is presented as a labelled learning region.

However, the current progressive teaching UI creates live-region risks:
1. the full chalkboard is marked aria-live="polite" while its contents change during playback;
2. the board-writing area is also marked aria-live="polite";
3. the visual caption paragraph is inside an aria-live="polite" region and is updated as the revealed text prefix grows;
4. a screen reader may repeatedly announce an expanding prefix and/or the whole changing board, producing redundant announcements;
5. the board options container uses role="menu" and buttons use role="menuitem", but no arrow-key/roving-focus menu behavior was found in the inspected component;
6. the document lang is Bengali, but mixed English technical phrases are not explicitly marked lang="en";
7. the frontend selects one voice language for the entire narration based on whether any Bengali code point exists. A mixed Bangla-English explanation is therefore routed as one Bengali narration rather than language-segmented speech;
8. prefers-reduced-motion disables CSS animation, but the data logic still progressively changes board text over audio time.

These are source-level risks, not confirmed screen-reader failures. No NVDA, JAWS, VoiceOver, TalkBack, axe or manual keyboard audit was performed.

---

## 1. Positive accessibility evidence

Sources:
- app/layout.tsx
- app/page.tsx
- app/globals.css

Positive implementation:
- html lang="bn";
- message input and send button have accessible labels;
- board region has aria-label="শেখার বোর্ড";
- sidebar controls have accessible names;
- captions have an On/Off button with aria-pressed;
- errors use role="alert";
- asynchronous notices use role="status";
- reduced-motion CSS disables CSS animations/transitions;
- playback speed selector offers slower/normal/faster options.

These are useful foundations. They do not replace actual assistive-technology testing.

---

## 2. Live-region announcement amplification

### 2.1 Current markup

Current main includes:
- .board-writing with aria-live="polite";
- .chalkboard with aria-live="polite";
- .voice-caption with aria-live="polite";
- a caption paragraph whose text is progressively replaced as audio plays.

The audio sync loop calls revealSegmentText and revealedBoardByStep as currentTime advances. React state updates the caption and board content as boundaries/progress change.

### 2.2 Risk

A live region should announce meaningful updates, not continuously changing visual animation.

The caption paragraph contains an expanding prefix. Example:
- first update: "এক্স"
- next update: "এক্স সমান"
- next update: "এক্স সমান পাঁচ"
- next update: "এক্স সমান পাঁচ বিয়োগ"
- next update: "এক্স সমান পাঁচ বিয়োগ দুই"

With aria-live="polite", assistive technology may announce each changed prefix, potentially repeating already-spoken words.

The chalkboard live region can similarly announce the whole board or newly changed fragments as its descendants update. Nested/overlapping live regions can produce duplicate announcements.

### 2.3 Recommended structure

Separate visual animation from accessible announcements:
- visual caption: aria-live="off";
- visual board: aria-live="off";
- hidden announcement channel: one concise phrase/board-fragment announcement at a meaningful event;
- step-level status: announce "ধাপ ২" once when step changes;
- per-word announcements should be optional and rate-limited, not the default;
- do not announce every character of typewriter animation;
- use aria-atomic only where the intended announcement is a complete short unit;
- avoid multiple nested live regions announcing the same content.

For word-by-word synchronization, the visual caption can reveal each word while the hidden screen-reader channel announces only the new token or a grouped phrase once.

---

## 3. Board options menu keyboard behavior

Current source uses:
- a button with aria-haspopup="true" and aria-expanded;
- a div with role="menu";
- buttons with role="menuitem".

The inspected code closes the menu after actions, but no arrow-key navigation, Home/End behavior or roving tabindex was found.

A role=menu implies a menu keyboard interaction pattern. Native buttons inside a simple disclosure are often easier to operate than a custom ARIA menu.

Recommended choice:
- either implement the complete WAI-ARIA menu keyboard pattern (arrow keys, Home/End, Escape, focus return, roving tabindex);
- or remove role=menu/menuitem and use a labelled disclosure region containing ordinary buttons.

Do not keep menu roles without the expected keyboard behavior.

---

## 4. Bengali-English code-switching

### 4.1 Current language selection

In app/page.tsx, the request language is selected by a binary test:
- if any Bengali Unicode code point occurs in narrationText, language="bengali";
- otherwise language="english".

VoiceEngine then selects one language voice for the whole narration.

### 4.2 Consequence

A sentence such as:
"এখন acceleration-এর মান বের করি এবং velocity পরিবর্তন দেখি"

is routed entirely as Bengali because it contains Bengali characters. The English technical terms do not receive a separate English voice/phoneme route.

This may produce inconsistent English term pronunciation and makes word alignment more difficult when code-switching.

### 4.3 Required contract

The lesson narration should carry language spans:
- source_start/source_end;
- language tag (bn-BD, en, or supported locale);
- pronunciation override if required;
- provider/voice selection;
- alignment mapping.

The browser document should mark English spans with lang="en" and Bengali spans with lang="bn-BD" (or the approved BCP 47 tag). The TTS provider may synthesize separate language spans or use a bilingual voice if it passes human evaluation.

Do not split text at arbitrary character boundaries; split only at validated language/phrase spans while preserving punctuation and prosody.

---

## 5. Reduced-motion behavior

CSS includes prefers-reduced-motion rules that disable write-in animation and transitions.

However, the JavaScript still:
- updates revealed captions according to audio boundaries;
- progressively increases board text by time;
- schedules animation-frame synchronization while audio plays.

This may be acceptable because content is changing rather than a decorative motion effect, but it should be an explicit accessible behavior.

Recommended:
- with reduced motion, reveal each complete mapped board fragment at its word event without a typewriter/stroke animation;
- provide a "show complete board" mode;
- preserve pause/resume and captions;
- avoid continuous visual movement;
- do not force the user to follow animated timing to read the complete mathematical result.

---

## 6. Mathematical board semantics

The board currently renders visual notation and superscript formatting. Accessibility requires a semantic representation in addition to visual text:
- meaningful text alternative for equations;
- MathML or a tested accessible math renderer where available;
- reading order matching the lesson sequence;
- no duplicated spoken/visual equation announcements;
- symbols pronounced in the intended language;
- keyboard-accessible equation/diagram controls.

Do not assume that visual Unicode superscripts or canvas/SVG drawing automatically expose correct mathematical speech to screen readers.

---

## 7. Accessibility regression test plan

### Automated
- axe-core/Playwright scan for the lesson page and board menu;
- role/name/label checks;
- contrast checks;
- reduced-motion emulation;
- keyboard tab order and focus visibility;
- no nested/conflicting live-region warnings where tooling can detect them.

### Manual assistive technology
- NVDA + Firefox/Chrome on Windows;
- VoiceOver + Safari on macOS/iOS;
- TalkBack + Chrome on Android;
- keyboard-only operation without a mouse.

### Dynamic teaching cases
- short Bangla narration;
- Bangla-English code-switching;
- mathematical formula with superscripts;
- long explanation with progressive captions;
- exact provider boundaries;
- partial/estimated alignment;
- pause/resume/speed changes;
- captions off;
- reduced motion on.

### Acceptance behavior
- step changes are announced once;
- visual word-by-word captions do not repeatedly reannounce the entire prefix;
- board changes do not cause duplicate announcements;
- learner can access the full final equation without waiting for audio;
- reduced-motion mode shows readable content without typewriter motion;
- English terms are pronounced/tagged as English where intended.

---

## 8. Required implementation order

1. Remove overlapping aria-live from the full board and visual caption.
2. Add one dedicated concise announcement channel.
3. Fix menu semantics or implement full keyboard menu pattern.
4. Add language spans for mixed Bangla-English narration.
5. Add a reduced-motion complete-fragment mode.
6. Provide semantic accessible math output.
7. Add automated axe/keyboard tests and manual screen-reader checklist.
8. Validate on real audio and actual word-to-board reveal mapping (Batch 107).

Do not make the board inaccessible by removing all live updates. The objective is meaningful announcements without repeating every animation frame.

---

## 9. Readiness state

| Area | Status |
|---|---|
| Document language bn | IMPLEMENTED |
| Labels and error/status roles | PARTIAL IMPLEMENTED |
| Captions toggle | IMPLEMENTED |
| Reduced-motion CSS | IMPLEMENTED |
| Full board live region | NEEDS REVIEW |
| Visual caption live region | NEEDS REVIEW |
| Per-word screen-reader announcement policy | NOT DEFINED |
| Menu keyboard interaction | NOT VERIFIED |
| Mixed-language lang spans | NOT IMPLEMENTED |
| Bilingual TTS routing | SINGLE-LANGUAGE PER NARRATION |
| Accessible math semantics | NOT VERIFIED |
| Automated axe suite | NOT FOUND IN INSPECTED TESTS |
| Manual screen-reader validation | NOT RUN |

**Final status:** IN_RESEARCH / DRAFT. MindLoom has native accessibility foundations, but progressive voice/board updates need a deliberate announcement model and bilingual language-span contract before the teaching UI can claim accessible synchronized narration.

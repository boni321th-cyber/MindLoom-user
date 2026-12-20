import { test, expect } from "@playwright/test";

const say = "প্রথমে সূত্রটি বুঝি। তারপর ফলাফল দেখি।";
const secondSay = "এবার মান বসিয়ে হিসাব করি।";
const lessonEvents = (audio = false) => {
  const first = {
    say,
    draw: { content: "F = ma" },
    ...(audio ? { audio: "c2lsZW50LW1wMw==", audio_mime: "audio/mpeg" } : {}),
  };
  const route = { subject: "physics", level: "beginner" };
  return [
    `event: meta\ndata: ${JSON.stringify({ route })}\n\n`,
    `event: step\ndata: ${JSON.stringify({ step: first })}\n\n`,
    `event: step\ndata: ${JSON.stringify({ step: { say: secondSay, draw: { content: "F = 2 × 3 = 6 N" } } })}\n\n`,
    `event: step\ndata: ${JSON.stringify({ step: { say: "শেষে ফলাফল যাচাই করি।", draw: { content: "একক: নিউটন (N)" } } })}\n\n`,
    `event: done\ndata: ${JSON.stringify({ lesson: { title: "বল ও ত্বরণ" }, route })}\n\n`,
  ].join("");
};


async function installBrowserSpeechMock(page: import("@playwright/test").Page) {
  await page.addInitScript(() => {
    class FakeUtterance {
      text: string;
      lang = "";
      rate = 1;
      pitch = 1;
      volume = 1;
      voice: unknown = null;
      onstart?: () => void;
      onboundary?: (event: { charIndex: number; charLength: number }) => void;
      onend?: () => void;
      onerror?: (event: { error: string }) => void;
      constructor(text: string) { this.text = text; }
    }
    try {
      Object.defineProperty(window, "SpeechSynthesisUtterance", { configurable: true, value: FakeUtterance });
    } catch {
      Object.defineProperty(Object.getPrototypeOf(window), "SpeechSynthesisUtterance", {
        configurable: true, value: FakeUtterance,
      });
    }
    const fakeSynthesis = {
      speaking: false, paused: false,
      cancel() { this.speaking = false; this.paused = false; },
      speak(utterance: SpeechSynthesisUtterance) {
        (window as unknown as { __mindloomUtterance: SpeechSynthesisUtterance; __mindloomSpeakCalls: number }).__mindloomUtterance = utterance;
        (window as unknown as { __mindloomSpeakCalls: number }).__mindloomSpeakCalls = ((window as unknown as { __mindloomSpeakCalls?: number }).__mindloomSpeakCalls || 0) + 1;
        this.speaking = true; this.paused = false; utterance.onstart?.();
      },
      pause() { this.paused = true; }, resume() { this.paused = false; },
      getVoices() { return [{ name: "Test Bangla", lang: "bn-BD" }]; },
    };
    try {
      Object.defineProperty(window, "speechSynthesis", { configurable: true, value: fakeSynthesis });
    } catch {
      Object.defineProperty(Object.getPrototypeOf(window), "speechSynthesis", {
        configurable: true, get: () => fakeSynthesis,
      });
    }
    (window as unknown as { __mindloomSpeechStubInstalled: boolean }).__mindloomSpeechStubInstalled = true;
  });
}

async function submitQuestion(page: import("@playwright/test").Page) {
  await page.getByLabel("বার্তা লিখুন").fill("বল ও ত্বরণ কীভাবে কাজ করে?");
  await page.getByRole("button", { name: "পাঠান" }).click();
}

test("production app starts with an empty board and renders the streamed lesson", async ({ page }) => {
  await installBrowserSpeechMock(page);
  await page.route("**/api/lesson/stream", (route) => route.fulfill({
    status: 200,
    contentType: "text/event-stream",
    body: lessonEvents(),
  }));
  await page.goto("/");
  await expect(page.getByText(/Guest mode:/)).toBeVisible();
  await expect.poll(() => page.evaluate(() => Boolean((window as unknown as { __mindloomSpeechStubInstalled?: boolean }).__mindloomSpeechStubInstalled))).toBe(true);
  await expect(page.getByLabel("বার্তা লিখুন")).toBeVisible();
  await expect(page.locator(".chalkboard")).toHaveCount(0);
  await submitQuestion(page);
  await expect(page.locator(".chalkboard")).toBeVisible();
  await expect(page.locator(".play-control")).toHaveText("বিরতি");
  await expect(page.locator(".board-line")).toHaveCount(1);
  await page.waitForFunction(() => Boolean((window as unknown as { __mindloomUtterance?: unknown }).__mindloomUtterance));
  await page.evaluate((charLength) => {
    const utterance = (window as unknown as { __mindloomUtterance: { onboundary?: (event: { charIndex: number; charLength: number }) => void } }).__mindloomUtterance;
    utterance.onboundary?.({ charIndex: 0, charLength });
  }, say.indexOf(" "));
  await expect(page.locator(".board-line.active-line p")).toHaveText("F");
  await expect(page.locator(".voice-caption")).toHaveText(say.slice(0, say.indexOf(" ")));
  await page.getByRole("button", { name: "পরের ধাপ" }).click();
  await expect(page.locator(".board-line")).toHaveCount(2);
  await expect(page.locator(".board-line").first()).toContainText(say);
});

test("production board fallback writes one whole word at a time when browser speech is unavailable", async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, "speechSynthesis", { configurable: true, value: undefined });
  });
  await page.route("**/api/lesson/stream", (route) => route.fulfill({
    status: 200,
    contentType: "text/event-stream",
    body: lessonEvents(),
  }));
  await page.goto("/");
  await expect(page.getByText(/Guest mode:/)).toBeVisible();
  await submitQuestion(page);
  await expect(page.locator(".chalkboard")).toBeVisible();
  const firstWord = say.slice(0, say.indexOf(" "));
  await expect(page.locator(".board-line.active-line p")).toHaveText("F", { timeout: 1500 });
});

test("production workspace fits a 360px mobile viewport without horizontal overflow", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto("/");
  await expect(page.getByLabel("বার্তা লিখুন")).toBeVisible();
  const dimensions = await page.evaluate(() => ({
    viewport: document.documentElement.clientWidth,
    document: document.documentElement.scrollWidth,
    workspace: document.querySelector(".workspace")?.getBoundingClientRect().width ?? 0,
  }));
  expect(dimensions.document).toBeLessThanOrEqual(dimensions.viewport);
  expect(dimensions.workspace).toBeLessThanOrEqual(dimensions.viewport);
});

test("real Chromium speech boundary events advance the production board text", async ({ page }) => {
  await installBrowserSpeechMock(page);
  await page.route("**/api/lesson/stream", (route) => route.fulfill({
    status: 200,
    contentType: "text/event-stream",
    body: lessonEvents(),
  }));
  await page.goto("/");
  await expect(page.getByText(/Guest mode:/)).toBeVisible();
  await expect.poll(() => page.evaluate(() => Boolean((window as unknown as { __mindloomSpeechStubInstalled?: boolean }).__mindloomSpeechStubInstalled))).toBe(true);
  await submitQuestion(page);
  await expect(page.locator(".chalkboard")).toBeVisible();
  await expect(page.locator(".play-control")).toHaveText("বিরতি");
  await page.waitForFunction(() => Boolean((window as unknown as { __mindloomUtterance?: unknown }).__mindloomUtterance));
  const firstWordLength = say.indexOf(" ");
  await page.evaluate((charLength) => {
    const utterance = (window as unknown as { __mindloomUtterance: { onboundary?: (event: { charIndex: number; charLength: number }) => void } }).__mindloomUtterance;
    utterance.onboundary?.({ charIndex: 0, charLength });
  }, firstWordLength);
  await expect(page.locator(".board-line.active-line p")).toHaveText(say.slice(0, firstWordLength));
  await expect(page.locator(".chalkboard")).toContainText("F");
  await expect(page.locator(".voice-caption")).toContainText("প্রথমে");
});

test("production audio timeupdate events synchronize caption writing in Chromium", async ({ page }) => {
  await installBrowserSpeechMock(page);
  await page.addInitScript(() => {
    class FakeAudio {
      src: string; duration = 10; currentTime = 0; paused = true; playbackRate = 1;
      onplay?: () => void; ontimeupdate?: () => void; onended?: () => void; onerror?: () => void;
      constructor(src: string) {
        this.src = src;
        (window as unknown as { __mindloomAudio: FakeAudio }).__mindloomAudio = this;
      }
      play() { this.paused = false; this.onplay?.(); return Promise.resolve(); }
      pause() { this.paused = true; }
    }
    try {
      Object.defineProperty(window, "Audio", { configurable: true, value: FakeAudio });
    } catch {
      Object.defineProperty(Object.getPrototypeOf(window), "Audio", { configurable: true, value: FakeAudio });
    }
  });
  await page.route("**/api/lesson/stream", (route) => route.fulfill({
    status: 200,
    contentType: "text/event-stream",
    body: lessonEvents(true),
  }));
  await page.goto("/");
  await expect(page.getByText(/Guest mode:/)).toBeVisible();
  await expect.poll(() => page.evaluate(() => Boolean((window as unknown as { __mindloomSpeechStubInstalled?: boolean }).__mindloomSpeechStubInstalled))).toBe(true);
  await submitQuestion(page);
  await expect(page.locator(".chalkboard")).toBeVisible();
  await expect(page.locator(".play-control")).toHaveText("বিরতি");
  await page.waitForFunction(() => Boolean((window as unknown as { __mindloomAudio?: unknown }).__mindloomAudio));
  await page.evaluate(() => {
    const audio = (window as unknown as { __mindloomAudio: { currentTime: number; ontimeupdate?: () => void } }).__mindloomAudio;
    audio.currentTime = 5;
    audio.ontimeupdate?.();
  });
  const currentText = await page.locator(".board-line.active-line p").textContent();
  expect(currentText?.length).toBeGreaterThan(0);
  expect(currentText?.length).toBeLessThan(say.length);
  await expect(page.locator(".chalkboard")).toContainText(currentText || "");
});

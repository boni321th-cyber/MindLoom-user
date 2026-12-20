import { test, expect } from "@playwright/test";

const lessonFixture = {
  ok: true,
  route: { subject: "physics", level: "beginner" },
  lesson: {
    title: "বল ও ত্বরণ",
    steps: [
      { say: "প্রথমে সূত্রটি বুঝি। তারপর ফলাফল দেখি।", draw: { type: "text", content: "F = ma" } },
      { say: "এবার মান বসিয়ে হিসাব করি।", draw: { type: "text", content: "F = 2 × 3 = 6 N" } },
    ],
  },
};

test.beforeEach(async ({ page }) => {
  await page.route("**/api/lesson", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(lessonFixture),
    });
  });
});

test("renders the lesson board and keeps the board paired with the selected step", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/");
  await page.getByLabel("তোমার প্রশ্ন").fill("বল ও ত্বরণ কীভাবে কাজ করে?");
  await page.getByRole("button", { name: "শেখা শুরু করো" }).click();

  await expect(page.getByRole("heading", { name: "বল ও ত্বরণ" })).toBeVisible();
  await expect(page.getByTestId("spoken-caption")).toHaveText(lessonFixture.lesson.steps[0].say);
  await expect(page.locator(".board")).toHaveText("F = ma");

  await page.getByRole("button", { name: "পরের ধাপ" }).click();
  await expect(page.getByTestId("spoken-caption")).toHaveText(lessonFixture.lesson.steps[1].say);
  await expect(page.locator(".board")).toHaveText("F = 2 × 3 = 6 N");
});

test("fits a narrow mobile viewport without horizontal page overflow", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto("/");
  const dimensions = await page.evaluate(() => ({
    viewport: document.documentElement.clientWidth,
    document: document.documentElement.scrollWidth,
    shell: document.querySelector("main")?.getBoundingClientRect().width ?? 0,
  }));
  expect(dimensions.document).toBeLessThanOrEqual(dimensions.viewport);
  expect(dimensions.shell).toBeLessThanOrEqual(dimensions.viewport);
  await expect(page.getByRole("heading", { name: "যেকোনো প্রশ্ন থেকে শেখা শুরু করো।" })).toBeVisible();
});

test("browser speech boundary highlights the matching visible caption while board content stays visible", async ({ page }) => {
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
    const synthesis = {
      speaking: false,
      paused: false,
      cancel() { this.speaking = false; this.paused = false; },
      speak(utterance: FakeUtterance) {
        (window as unknown as { __mindloomUtterance: FakeUtterance }).__mindloomUtterance = utterance;
        this.speaking = true;
        this.paused = false;
        utterance.onstart?.();
      },
      pause() { this.paused = true; },
      resume() { this.paused = false; },
      getVoices() { return [{ name: "Test Bangla", lang: "bn-BD" }]; },
    };
    Object.defineProperty(window, "speechSynthesis", { configurable: true, value: synthesis });
    Object.defineProperty(window, "SpeechSynthesisUtterance", { configurable: true, value: FakeUtterance });
  });

  await page.goto("/");
  await page.getByLabel("তোমার প্রশ্ন").fill("বল ও ত্বরণ");
  await page.getByRole("button", { name: "শেখা শুরু করো" }).click();
  await page.getByRole("button", { name: "এই ধাপ শুনুন" }).click();
  await expect(page.getByRole("status")).toHaveText("শোনা হচ্ছে…");
  await page.evaluate(() => {
    const utterance = (window as unknown as { __mindloomUtterance: { onboundary?: (event: { charIndex: number; charLength: number }) => void } }).__mindloomUtterance;
    utterance.onboundary?.({ charIndex: 0, charLength: 6 });
  });
  await expect(page.locator(".spoken-completed")).toHaveText("প্রথমে");
  await expect(page.locator(".board")).toHaveText("F = ma");
  await page.getByRole("button", { name: "বিরতি" }).click();
  await expect(page.getByRole("status")).toHaveText("বিরতিতে আছে");
  await page.getByRole("button", { name: "চালিয়ে যাও" }).click();
  await expect(page.getByRole("status")).toHaveText("শোনা হচ্ছে…");
});


test("audio-element time updates advance the visible spoken caption in Chromium", async ({ page }) => {
  await page.addInitScript(() => {
    class FakeAudio {
      src: string;
      duration = 10;
      currentTime = 0;
      paused = true;
      playbackRate = 1;
      onplay?: () => void;
      ontimeupdate?: () => void;
      onended?: () => void;
      onerror?: () => void;
      constructor(src: string) {
        this.src = src;
        (window as unknown as { __mindloomAudio: FakeAudio }).__mindloomAudio = this;
      }
      play() { this.paused = false; this.onplay?.(); return Promise.resolve(); }
      pause() { this.paused = true; }
    }
    Object.defineProperty(window, "Audio", { configurable: true, value: FakeAudio });
  });
  await page.route("**/api/lesson", async (route) => {
    const audioLesson = structuredClone(lessonFixture);
    const firstStep = audioLesson.lesson.steps[0] as typeof audioLesson.lesson.steps[number] & { audio?: string; audio_mime?: string };
    firstStep.audio = "c2lsZW50LW1wMw==";
    firstStep.audio_mime = "audio/mpeg";
    await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(audioLesson) });
  });
  await page.goto("/");
  await page.getByLabel("তোমার প্রশ্ন").fill("বল ও ত্বরণ");
  await page.getByRole("button", { name: "শেখা শুরু করো" }).click();
  await page.getByRole("button", { name: "এই ধাপ শুনুন" }).click();
  await expect(page.getByRole("status")).toHaveText("শোনা হচ্ছে…");
  await page.evaluate(() => {
    const audio = (window as unknown as { __mindloomAudio: { currentTime: number; ontimeupdate?: () => void } }).__mindloomAudio;
    audio.currentTime = 5;
    audio.ontimeupdate?.();
  });
  const highlighted = await page.locator(".spoken-completed").textContent();
  expect(highlighted?.length).toBeGreaterThan(0);
  expect(highlighted?.length).toBeLessThan(lessonFixture.lesson.steps[0].say.length);
  await expect(page.locator(".board")).toHaveText("F = ma");
});

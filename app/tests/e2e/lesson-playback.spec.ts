import { test, expect } from '@playwright/test';

const lesson = {
  ok: true,
  lesson: {
    title: 'এক চলকের সমীকরণ',
    steps: [
      {
        say: 'প্রথমে অজানা রাশিটিকে চিনে নিই।',
        draw: { type: 'text', content: 'x + 2' },
        sequence: [
          { write: 'x', pronounce: 'এক্স', explain: 'এটি অজানা মান।', reveal: [{ write: 'x', spoken: 'এক্স' }] },
          { write: '+ 2', pronounce: 'যোগ দুই', explain: 'এখানে দুই যোগ করা হয়েছে।', reveal: [{ write: '+', spoken: 'যোগ' }, { write: '2', spoken: 'দুই' }] },
        ],
      },
      {
        say: 'এবার সমীকরণটি সম্পূর্ণ করি।',
        draw: { type: 'math', content: '= 5' },
        sequence: [
          { write: '= 5', pronounce: 'সমান পাঁচ', explain: 'দুই পাশের মান সমান।', reveal: [{ write: '=', spoken: 'সমান' }, { write: '5', spoken: 'পাঁচ' }] },
        ],
      },
    ],
  },
};

const legacyLesson = JSON.parse(JSON.stringify(lesson));
for (const step of legacyLesson.lesson.steps) {
  for (const unit of step.sequence) delete unit.reveal;
}

function boundariesFor(text: string) {
  const result: Array<{ text: string; start: number; end: number; source_start: number; source_end: number }> = [];
  const words = [...text.matchAll(/\S+/gu)];
  words.forEach((match, index) => {
    const start = match.index ?? 0;
    result.push({
      text: match[0], start: 0.25 + index * 0.32, end: 0.5 + index * 0.32,
      source_start: start, source_end: start + match[0].length,
    });
  });
  return result;
}

test('complete lesson playback reveals captions and cumulative board writing in sync', async ({ page }) => {
  await page.addInitScript(() => {
    (window as unknown as { __mindloomAudioPlayCount: number }).__mindloomAudioPlayCount = 0;
    class FakeAudio {
      src = '';
      preload = 'auto';
      playbackRate = 1;
      currentTime = 0;
      duration = 30;
      paused = true;
      ended = false;
      onloadedmetadata: (() => void) | null = null;
      onplay: (() => void) | null = null;
      onpause: (() => void) | null = null;
      onended: (() => void) | null = null;
      onerror: (() => void) | null = null;
      timer: number | undefined;
      constructor(src?: string) {
        this.src = src || '';
        setTimeout(() => this.onloadedmetadata?.(), 0);
      }
      play() {
        (window as unknown as { __mindloomAudioPlayCount: number }).__mindloomAudioPlayCount += 1;
        this.paused = false;
        this.ended = false;
        this.onplay?.();
        if (this.timer) clearInterval(this.timer);
        this.timer = window.setInterval(() => {
          this.currentTime += 0.25 * this.playbackRate;
          if (this.currentTime >= this.duration) {
            this.currentTime = this.duration;
            this.paused = true;
            this.ended = true;
            if (this.timer) clearInterval(this.timer);
            this.onended?.();
          }
        }, 20);
        return Promise.resolve();
      }
      pause() {
        this.paused = true;
        if (this.timer) clearInterval(this.timer);
        this.onpause?.();
      }
    }
    Object.defineProperty(window, 'Audio', { configurable: true, value: FakeAudio });
  });

  await page.route('**/api/lesson', async (route) => {
    await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(lesson) });
  });
  let voiceRequestSeen = false;
  let narrationText = '';
  await page.route('**/api/lesson/voice/jobs', async (route) => {
    expect(route.request().headers().authorization).toBe('Bearer e2e-access-token');
    voiceRequestSeen = true;
    narrationText = (route.request().postDataJSON() as { text: string }).text;
    await route.fulfill({
      status: 202, contentType: 'application/json',
      body: JSON.stringify({ ok: true, job_id: 'c3a1e24b-5d1e-4e2a-9f5b-5f1a4f7b2a11', status: 'queued' }),
    });
  });
  await page.route('**/api/lesson/voice/jobs/*', async (route) => {
    expect(route.request().headers().authorization).toBe('Bearer e2e-access-token');
    await route.fulfill({
      status: 200, contentType: 'application/json',
      body: JSON.stringify({
        ok: true, audio_base64: 'UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=',
        audio_mime: 'audio/wav', voice_provider: 'piper', voice_model: 'bn_BD-google-medium',
        alignment_complete: true, word_boundaries: boundariesFor(narrationText),
      }),
    });
  });

  await page.addInitScript(() => {
    const now = Math.floor(Date.now() / 1000);
    localStorage.setItem('sb-mindloom-e2e-auth-token', JSON.stringify({
      access_token: 'e2e-access-token', refresh_token: 'e2e-refresh-token',
      expires_in: 3600, expires_at: now + 3600, token_type: 'bearer',
      user: { id: '11111111-1111-4111-8111-111111111111', aud: 'authenticated',
        role: 'authenticated', email: 'student@example.test' },
    }));
  });
  await page.route('**/api/progress', async (route) => route.fulfill({
    status: 200, contentType: 'application/json',
    body: JSON.stringify({ ok:true, stats:{sessions:0,completed:0,completion_rate:0,skills_tracked:0},
      sessions:[],mastery:[],weaknesses:[],recommendations:[] }),
  }));
  await page.goto('/');
  await page.getByRole('textbox', { name: 'বার্তা লিখুন' }).fill('এক চলকের সমীকরণ বুঝিয়ে দাও');
  await page.getByRole('button', { name: 'পাঠান' }).click();
  await expect(page.locator('.board-step-indicator')).toHaveCount(0);
  await expect.poll(() => voiceRequestSeen, { timeout: 20_000 }).toBe(true);
  await expect(page.getByText(/কিছু বোর্ড-অংশের নির্দিষ্ট শব্দ-মানচিত্র নেই/u)).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'বোর্ডের সেটিংস' })).toBeVisible();
  await page.getByRole('button', { name: 'বোর্ডের সেটিংস' }).click();
  await page.getByRole('menuitem', { name: 'চালিয়ে যাও' }).click();
  await page.waitForFunction(() => (window as unknown as { __mindloomAudioPlayCount: number }).__mindloomAudioPlayCount > 0, { timeout: 20_000 });

  await expect(page.locator('.board-writing').first()).toContainText('x', { timeout: 8_000 });
  await expect(page.locator('.voice-caption p')).not.toHaveText('ক্যাপশন চালু আছে। অডিও শুরু হলে এখানে শিক্ষকের কথা দেখা যাবে।');
  await expect(page.locator('.board-step-indicator')).toHaveCount(0);
  await expect(page.locator('.board-writing').nth(1)).toContainText('= 5', { timeout: 8_000 });
  await expect(page.locator('.board-writing').first()).toContainText('+ 2');
  await expect(page.locator('.voice-caption p')).toContainText('দুই পাশের মান সমান', { timeout: 8_000 });
});



test('complete provider word timings do not hide missing semantic board mapping', async ({ page }) => {
  await page.addInitScript(() => {
    class FakeAudio {
      src = '';
      preload = 'auto';
      playbackRate = 1;
      currentTime = 0;
      duration = 30;
      paused = true;
      ended = false;
      onloadedmetadata: (() => void) | null = null;
      onplay: (() => void) | null = null;
      onpause: (() => void) | null = null;
      onended: (() => void) | null = null;
      onerror: (() => void) | null = null;
      constructor(src?: string) {
        this.src = src || '';
        setTimeout(() => this.onloadedmetadata?.(), 0);
      }
      play() { this.paused = false; this.onplay?.(); return Promise.resolve(); }
      pause() { this.paused = true; this.onpause?.(); }
    }
    Object.defineProperty(window, 'Audio', { configurable: true, value: FakeAudio });
    const now = Math.floor(Date.now() / 1000);
    localStorage.setItem('sb-mindloom-e2e-auth-token', JSON.stringify({
      access_token: 'e2e-access-token', refresh_token: 'e2e-refresh-token',
      expires_in: 3600, expires_at: now + 3600, token_type: 'bearer',
      user: { id: '11111111-1111-4111-8111-111111111111', aud: 'authenticated',
        role: 'authenticated', email: 'student@example.test' },
    }));
  });
  await page.route('**/api/progress', async (route) => route.fulfill({
    status: 200, contentType: 'application/json',
    body: JSON.stringify({ ok:true, stats:{sessions:0,completed:0,completion_rate:0,skills_tracked:0},
      sessions:[],mastery:[],weaknesses:[],recommendations:[] }),
  }));
  await page.route('**/api/lesson', async (route) => route.fulfill({
    status: 200, contentType: 'application/json', body: JSON.stringify(legacyLesson),
  }));
  let narrationText = '';
  await page.route('**/api/lesson/voice/jobs', async (route) => {
    narrationText = (route.request().postDataJSON() as { text: string }).text;
    await route.fulfill({
      status: 202, contentType: 'application/json',
      body: JSON.stringify({ ok: true, job_id: 'c3a1e24b-5d1e-4e2a-9f5b-5f1a4f7b2a11', status: 'queued' }),
    });
  });
  await page.route('**/api/lesson/voice/jobs/*', async (route) => route.fulfill({
    status: 200, contentType: 'application/json',
    body: JSON.stringify({
      ok: true, audio_base64: 'UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=',
      audio_mime: 'audio/wav', alignment_complete: true,
      word_boundaries: boundariesFor(narrationText),
    }),
  }));
  await page.goto('/');
  await page.getByRole('textbox', { name: 'বার্তা লিখুন' }).fill('এক চলকের সমীকরণ বুঝিয়ে দাও');
  await page.getByRole('button', { name: 'পাঠান' }).click();
  await expect(page.locator('.board-step-indicator')).toHaveCount(0);
  await expect(page.getByText(/কিছু বোর্ড-অংশের নির্দিষ্ট শব্দ-মানচিত্র নেই/u)).toBeVisible({ timeout: 20_000 });
  await page.getByRole('button', { name: 'বোর্ডের সেটিংস' }).click();
  await page.getByRole('button', { name: /Voice caption/u }).click();
  await expect(page.locator('.voice-caption')).toHaveCount(0);
  await expect(page.getByText(/কিছু বোর্ড-অংশের নির্দিষ্ট শব্দ-মানচিত্র নেই/u)).toHaveCount(0);
});

test('guest lesson stays text-only and keeps every sequence write available', async ({ page }) => {
  await page.route('**/api/lesson', async (route) => route.fulfill({
    status:200,contentType:'application/json',body:JSON.stringify(lesson),
  }));
  let voiceRequestSeen=false;
  await page.route('**/api/lesson/voice/**', async (route) => {
    voiceRequestSeen=true;
    await route.fulfill({status:401,contentType:'application/json',body:JSON.stringify({detail:'Sign in to continue.'})});
  });
  await page.goto('/');
  await page.getByRole('textbox',{name:'বার্তা লিখুন'}).fill('এক চলকের সমীকরণ বুঝিয়ে দাও');
  await page.getByRole('button',{name:'পাঠান'}).click();
  await expect(page.locator('.board-step-indicator')).toHaveCount(0);
  await expect(page.locator('.board-writing').first()).toContainText('x');
  await expect(page.locator('.board-writing').first()).not.toContainText('+ 2');
  await expect(page.locator('.board-writing').first()).toContainText('+ 2', { timeout: 5_000 });
  await expect(page.getByText('শিক্ষকের কণ্ঠ শুনতে সাইন ইন করো। লেখা ও বোর্ড ব্যবহার করা যাবে।')).toBeVisible();
  await page.getByRole('button',{name:'বোর্ডের সেটিংস'}).click();
  await page.getByRole('menuitem',{name:'পরের ধাপ'}).click();
  await expect(page.locator('.board-step-indicator')).toHaveCount(0);
  await expect(page.locator('.board-writing').nth(1)).not.toContainText('= 5');
  await expect(page.locator('.board-writing').nth(1)).toContainText('= 5', { timeout: 5_000 });
  expect(voiceRequestSeen).toBe(false);
});

test('signed-in lesson keeps teaching progressively when voice generation fails', async ({ page }) => {
  await page.addInitScript(() => {
    const now = Math.floor(Date.now() / 1000);
    localStorage.setItem('sb-mindloom-e2e-auth-token', JSON.stringify({
      access_token: 'e2e-access-token', refresh_token: 'e2e-refresh-token',
      expires_in: 3600, expires_at: now + 3600, token_type: 'bearer',
      user: { id: '11111111-1111-4111-8111-111111111111', aud: 'authenticated',
        role: 'authenticated', email: 'student@example.test' },
    }));
  });
  await page.route('**/api/progress', async (route) => route.fulfill({
    status: 200, contentType: 'application/json',
    body: JSON.stringify({ ok:true, stats:{sessions:0,completed:0,completion_rate:0,skills_tracked:0},
      sessions:[],mastery:[],weaknesses:[],recommendations:[] }),
  }));
  await page.route('**/api/lesson', async (route) => route.fulfill({
    status: 200, contentType: 'application/json', body: JSON.stringify(lesson),
  }));
  let voiceRequestSeen = false;
  await page.route('**/api/lesson/voice/jobs', async (route) => {
    voiceRequestSeen = true;
    await route.fulfill({
      status: 503, contentType: 'application/json',
      body: JSON.stringify({ detail: 'Voice provider unavailable for this lesson.' }),
    });
  });

  await page.goto('/');
  await page.getByRole('textbox', { name: 'বার্তা লিখুন' }).fill('এক চলকের সমীকরণ বুঝিয়ে দাও');
  await page.getByRole('button', { name: 'পাঠান' }).click();
  await expect(page.locator('.board-step-indicator')).toHaveCount(0);
  await expect.poll(() => voiceRequestSeen, { timeout: 20_000 }).toBe(true);

  const firstBoard = page.locator('.board-writing').first();
  await expect(firstBoard).toContainText('x', { timeout: 8_000 });
  await expect(firstBoard).not.toContainText('+ 2');
  await expect(firstBoard).toContainText('+ 2', { timeout: 5_000 });
  await expect(page.locator('.voice-caption p')).toContainText('এখানে দুই যোগ করা হয়েছে।');

  await page.getByRole('button', { name: 'বোর্ডের সেটিংস' }).click();
  await page.getByRole('menuitem', { name: 'পরের ধাপ' }).click();
  await expect(page.locator('.board-step-indicator')).toHaveCount(0);
  const secondBoard = page.locator('.board-writing').nth(1);
  await expect(secondBoard).not.toContainText('= 5');
  await expect(secondBoard).toContainText('= 5', { timeout: 5_000 });
  await expect(page.locator('.voice-caption p')).toContainText('দুই পাশের মান সমান।');
});

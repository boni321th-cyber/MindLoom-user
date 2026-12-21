"use client";
import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import katex from "katex";
import "katex/dist/katex.min.css";
import { createLessonSpeechController } from "./lesson-voice.mjs";

type Step = { say: string; draw?: { type?: string; content?: string; expression?: string } };
type Result = { ok: boolean; error?: string; detail?: string; lesson?: { title?: string; steps: Step[] }; route?: { subject?: string; level?: string } };
type VoiceState = "idle" | "speaking" | "paused";
const API = process.env.NEXT_PUBLIC_MINDLOOM_API_URL || "";

function firstWord(text: string) {
  return text.match(/^\s*\S+/u)?.[0] || "";
}

function spokenPrefix(text: string, event: SpeechSynthesisEvent) {
  const start = Math.max(0, event.charIndex || 0);
  let end = Math.min(text.length, start + Math.max(1, event.charLength || 1));
  while (end < text.length && !/\s/u.test(text[end])) end += 1;
  return text.slice(0, end).trimStart();
}

function MathBoard({ step, animate }: { step: Step; animate: boolean }) {
  const source = step.draw?.expression || step.draw?.content || "";
  const isMath = Boolean(step.draw?.expression) ||
    ["math", "equation", "formula"].includes(String(step.draw?.type || "").toLowerCase());
  const html = useMemo(() => {
    if (!isMath || !source) return "";
    try {
      return katex.renderToString(source, {
        displayMode: true,
        throwOnError: false,
        strict: "warn",
        trust: false,
      });
    } catch {
      return "";
    }
  }, [isMath, source]);

  return <div className={`board-writing${animate ? " is-writing" : ""}`} aria-label="শিক্ষার বোর্ড">
    {isMath && html
      ? <div className="math-output" dangerouslySetInnerHTML={{ __html: html }} />
      : <div className="board-plain">{source}</div>}
  </div>;
}

export default function Home() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [step, setStep] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [voiceState, setVoiceState] = useState<VoiceState>("idle");
  const [voiceError, setVoiceError] = useState("");
  const [visibleSay, setVisibleSay] = useState("");
  const [hasStarted, setHasStarted] = useState(false);
  const voiceController = useRef<ReturnType<typeof createLessonSpeechController> | null>(null);
  const current = result?.lesson?.steps?.[step];
  const count = result?.lesson?.steps?.length || 0;
  const progress = useMemo(() => count ? Math.round((step + 1) / count * 100) : 0, [step, count]);

  function stopSpeech() {
    if (voiceController.current) voiceController.current.stop();
    else if (typeof window !== "undefined" && "speechSynthesis" in window) window.speechSynthesis.cancel();
    setVoiceState("idle");
  }

  useEffect(() => () => {
    voiceController.current?.dispose();
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
  }, []);

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!question.trim() || busy) return;
    stopSpeech();
    setVoiceError("");
    setVisibleSay("");
    setHasStarted(false);
    setBusy(true);
    setError("");
    setResult(null);
    setStep(0);
    try {
      const response = await fetch(API + "/api/lesson", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question.trim() }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.detail || data.error || "পাঠ তৈরি করা যায়নি।");
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "সংযোগ করা যায়নি।");
    } finally {
      setBusy(false);
    }
  }

  function speak() {
    if (!current) return;
    if (typeof window === "undefined" || !("speechSynthesis" in window) || typeof SpeechSynthesisUtterance === "undefined") {
      setVoiceError("এই browser-এ speech playback সমর্থিত নয়।");
      return;
    }
    try {
      if (!voiceController.current) {
        voiceController.current = createLessonSpeechController(
          window.speechSynthesis,
          (text) => new SpeechSynthesisUtterance(text),
          {
            onState: (state) => {
              setVoiceState(state);
              if (state === "speaking") setVisibleSay((shown) => shown || firstWord(current.say));
            },
            onError: setVoiceError,
            onBoundary: (event, text) => {
              if (Number.isFinite(event.charIndex)) setVisibleSay(spokenPrefix(text, event));
            },
            onComplete: (text) => setVisibleSay(text),
          },
        );
      }
      setHasStarted(true);
      setVisibleSay(firstWord(current.say));
      voiceController.current.speak(current);
    } catch (err) {
      setVoiceState("idle");
      setVoiceError(err instanceof Error ? err.message : "Voice playback চালানো যায়নি।");
    }
  }

  function togglePause() {
    if (voiceState === "speaking") voiceController.current?.pause();
    else if (voiceState === "paused") voiceController.current?.resume();
  }

  function changeStep(next: number) {
    stopSpeech();
    setVoiceError("");
    setVisibleSay("");
    setHasStarted(false);
    setStep(next);
  }

  return <main className="shell">
    <div className="brand">MindLoom</div>
    <section className="hero">
      <h1>যেকোনো প্রশ্ন থেকে শেখা শুরু করো।</h1>
      <p>তোমার প্রশ্ন বুঝে বিষয়, শেখার স্তর ও ব্যাখ্যার ধাপ তৈরি করবে MindLoom।</p>
    </section>
    <form className="panel" onSubmit={submit}>
      <label htmlFor="question"><strong>তোমার প্রশ্ন</strong></label>
      <p className="muted">গণিত, বিজ্ঞান, ভাষা, সাধারণ জ্ঞান—যা জানতে চাও লিখো।</p>
      <textarea id="question" maxLength={6000} value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="যেমন: সালোকসংশ্লেষণ কীভাবে ঘটে? অথবা 2x² − 5x + 2 = 0 সমাধান করো।" />
      <div className="actions">
        <button className="primary" type="submit" disabled={busy || !question.trim()}>{busy ? "প্রশ্ন বিশ্লেষণ হচ্ছে…" : "শেখা শুরু করো"}</button>
        <span className="muted">{question.length}/6000</span>
      </div>
      {error && <p className="error" role="alert">{error}</p>}
    </form>
    {result?.lesson && current && <section className="lesson" aria-live="polite">
      <div className="teaching-board">
        <div className="spoken-writing" aria-live="polite">
          {hasStarted ? visibleSay : firstWord(current.say)}
        </div>
        <MathBoard step={current} animate={voiceState === "speaking"} />
      </div>
      <div className="stepnav">
        <button className="secondary" onClick={() => changeStep(Math.max(0, step - 1))} disabled={step === 0}>আগের অংশ</button>
        <button className="secondary" onClick={() => changeStep(Math.min(count - 1, step + 1))} disabled={step >= count - 1}>পরের অংশ</button>
      </div>
      <div className="actions teacher-controls">
        <button className="primary" onClick={speak}>{hasStarted ? "আবার শুনুন" : "শিক্ষকের মতো শুরু করুন"}</button>
        <button className="secondary" onClick={togglePause} disabled={voiceState === "idle"}>{voiceState === "paused" ? "চালিয়ে যাও" : "বিরতি"}</button>
        <button className="secondary" onClick={stopSpeech} disabled={voiceState === "idle"}>বন্ধ</button>
        <span className="muted" role="status" aria-live="polite">{voiceState === "speaking" ? "শিক্ষক বোঝাচ্ছেন…" : voiceState === "paused" ? "বিরতিতে আছে" : "শুরু করার অপেক্ষায়"}</span>
      </div>
      {voiceError && <p className="error" role="alert">{voiceError}</p>}
    </section>}
  </main>;
}

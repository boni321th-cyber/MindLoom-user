"use client";

import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import { activeSegmentAtTime, activeStepAtTime, buildTeachingTimeline, estimateTeachingBoundaries, formatBoardNotation, hasCompleteSemanticRevealMapping, hasCompleteTeachingAlignment, indexTeachingBoundaries, isDuplicateBoardSource, mergeTeachingBoundaries, revealSegmentText, revealedBoardByStep, splitGraphemes } from "./lesson-audio.mjs";
import katex from "katex";
import "katex/dist/katex.min.css";
import type { Session } from "@supabase/supabase-js";
import { getSupabase } from "../lib/supabase";

const BOARD_WRITE_LEAD_SECONDS = 0.08;

type LessonStep = { say: unknown; sequence?: Array<{ write: string; pronounce: string; explain: string; reveal?: Array<{ write: string; spoken: string }> }>; draw?: { type?: unknown; content?: unknown; expression?: unknown } };
type Lesson = {
  ok: boolean;
  error?: string;
  detail?: string;
  lesson?: { title?: unknown; steps: LessonStep[] };
  route?: { subject?: string; level?: string; language?: string };
  session?: { id: string; status: string };
  saved?: boolean;
};
type Progress = {
  stats: { sessions: number; completed: number; completion_rate: number; skills_tracked: number };
  sessions: { id: string; subject: string; topic_title: string; status: string }[];
  mastery: { subject: string; skill_key: string; mastery_score: number }[];
  weaknesses: { subject: string; skill_key: string; error_code: string; occurrences: number }[];
  recommendations: { subject: string; skill_key: string; recommendation_type: string; reason_code: string }[];
};
type QuizQuestion = { id: string; question: string; options: string[] };
type QuizFeedback = { is_correct: boolean; explanation: string; mastery?: { mastery_score: number } };

function displayText(value: unknown): string {
  if (typeof value === "string") return value;
  if (typeof value === "number" || typeof value === "boolean") return String(value);
  if (Array.isArray(value)) return value.map(displayText).filter(Boolean).join("\n");
  if (value && typeof value === "object") {
    const record = value as Record<string, unknown>;
    for (const key of ["text", "content", "say", "message", "explanation", "value"]) {
      if (record[key] !== undefined && record[key] !== null) return displayText(record[key]);
    }
    try { return JSON.stringify(value); } catch { return ""; }
  }
  return "";
}

function apiErrorMessage(payload: unknown, fallback: string): string {
  if (!payload || typeof payload !== "object") return fallback;
  const record = payload as Record<string, unknown>;
  const detail = record.detail ?? record.error ?? record.message;
  if (detail && typeof detail === "object" && !Array.isArray(detail)) {
    const reason = String((detail as Record<string, unknown>).reason ?? "");
    const voiceReasons: Record<string, string> = {
      voice_dependency_missing: "সার্ভারে ভয়েস তৈরির প্রয়োজনীয় প্যাকেজ ইনস্টল নেই।",
      voice_generation_timeout: "ভয়েস সার্ভার নির্ধারিত সময়ের মধ্যে উত্তর দেয়নি।",
      voice_alignment_unavailable: "ভয়েস তৈরি হলেও শব্দের সময় পাওয়া যায়নি; সঠিকভাবে বোর্ডের সঙ্গে মেলানো যাচ্ছে না।",
      voice_id_unavailable: "নির্বাচিত বাংলা কণ্ঠটি ভয়েস সেবায় পাওয়া যায়নি।",
      voice_provider_unreachable: "বাইরের ভয়েস সেবার সঙ্গে সার্ভারের সংযোগ হচ্ছে না।",
      voice_empty_audio: "ভয়েস সেবা খালি অডিও ফেরত দিয়েছে।",
      voice_provider_error: "ভয়েস সেবায় একটি অপ্রত্যাশিত সমস্যা হয়েছে।",
    };
    const message = displayText(detail);
    return [message, voiceReasons[reason]].filter(Boolean).join(" ");
  }
  if (Array.isArray(detail)) {
    const messages = detail.map((entry) => {
      if (!entry || typeof entry !== "object") return displayText(entry);
      const item = entry as Record<string, unknown>;
      const message = displayText(item.msg ?? item.message ?? item.error);
      const location = Array.isArray(item.loc) ? item.loc.slice(1).map(displayText).join(".") : "";
      return location && message ? `${location}: ${message}` : message || displayText(entry);
    }).filter(Boolean);
    return messages.join(" · ") || fallback;
  }
  return displayText(detail) || fallback;
}

const API_BASE_URL = (process.env.NEXT_PUBLIC_API_BASE_URL || "").replace(/\/+$/, "");
function apiUrl(path: string) {
  return `${API_BASE_URL}${path}`;
}

export default function Home() {
  const sb = getSupabase();
  const [session, setSession] = useState<Session | null>(null);
  const [ready, setReady] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [authMsg, setAuthMsg] = useState("");
  const [progress, setProgress] = useState<Progress | null>(null);
  const [question, setQuestion] = useState("");
  const [selectedSubject, setSelectedSubject] = useState("general");
  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [paused, setPaused] = useState(false);
  const [revealedSay, setRevealedSay] = useState("");
  const [revealedBoardUnits, setRevealedBoardUnits] = useState<Array<{ stepIndex: number; units: string[] }>>([]);
  const [speed, setSpeed] = useState(1);
  const [audioReady, setAudioReady] = useState(false);
  const [audioLoading, setAudioLoading] = useState(false);
  const [voiceUnavailable, setVoiceUnavailable] = useState(false);
  const [voiceNotice, setVoiceNotice] = useState("");
  const [captionsEnabled, setCaptionsEnabled] = useState(true);
  const [alignmentNotice, setAlignmentNotice] = useState("");
  const [boardOptionsOpen, setBoardOptionsOpen] = useState(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const audioUrlRef = useRef<string | null>(null);
  const wordBoundariesRef = useRef<Array<{text:string;start:number;end:number;source_start:number|null;source_end:number|null}>>([]);
  const stepRangesRef = useRef<ReturnType<typeof buildTeachingTimeline>["stepRanges"]>([]);
  const segmentsRef = useRef<ReturnType<typeof buildTeachingTimeline>["segments"]>([]);
  const activeSegmentTextRef = useRef("");
  const activeWriteRef = useRef("");
  const narrationTextRef = useRef("");
  const alignmentCompleteRef = useRef(false);
  const activeStepRef = useRef(0);
  const animationFrameRef = useRef<number | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [quiz, setQuiz] = useState<QuizQuestion[]>([]);
  const [quizIndex, setQuizIndex] = useState(0);
  const [selected, setSelected] = useState("");
  const [feedback, setFeedback] = useState<QuizFeedback | null>(null);
  const [quizScore, setQuizScore] = useState(0);
  const [quizError, setQuizError] = useState("");
  const [quizBusy, setQuizBusy] = useState(false);
  const [chatOpen, setChatOpen] = useState(true);

  const steps = lesson?.lesson?.steps ?? [];
  const current = steps[step];
  const currentSay = displayText(current?.say);
  const total = steps.length;
  const timeline = useMemo(() => buildTeachingTimeline(steps), [steps]);
  const narrationText = timeline.text;
  const stepRanges = timeline.stepRanges;
  stepRangesRef.current = stepRanges;
  narrationTextRef.current = narrationText;
  const supabaseReady = Boolean(sb);

  async function load(token: string) {
    const response = await fetch(apiUrl("/api/progress"), {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    });
    const data = await response.json();
    if (!response.ok) throw new Error(apiErrorMessage(data, "অগ্রগতি লোড করা যায়নি"));
    setProgress(data);
  }

  useEffect(() => {
    if (!sb) { setReady(true); return; }
    let active = true;
    sb.auth.getSession().then(({ data }) => {
      if (!active) return;
      setSession(data.session);
      if (data.session) load(data.session.access_token).catch((e) => setError(e.message));
      setReady(true);
    });
    const { data: { subscription } } = sb.auth.onAuthStateChange((_event, next) => {
      setSession(next);
      if (next) load(next.access_token).catch((e) => setError(e.message));
      else setProgress(null);
    });
    return () => { active = false; subscription.unsubscribe(); };
  }, [sb]);

  useEffect(() => {
    if (!narrationText || !steps.length) return;
    if (!session?.access_token) {
      setVoiceUnavailable(true);
      setVoiceNotice("শিক্ষকের কণ্ঠ শুনতে সাইন ইন করো। লেখা ও বোর্ড ব্যবহার করা যাবে।");
      setAudioReady(false); setAudioLoading(false); setPlaying(false); setPaused(false);
      setRevealedSay(""); setRevealedBoardUnits([]);
      return;
    }
    setVoiceUnavailable(false);
    setVoiceNotice("");
    let cancelled = false;
    let audio: HTMLAudioElement | null = null;
    let objectUrl: string | null = null;
    const controller = new AbortController();
    segmentsRef.current = timeline.segments;
    wordBoundariesRef.current = [];
    setAudioReady(false); setAudioLoading(true); setPlaying(false); setPaused(false); setRevealedSay(""); setRevealedBoardUnits([]); activeSegmentTextRef.current = ""; activeWriteRef.current = "";

    const sync = () => {
      if (!audio || cancelled) return;
      const boundaries = wordBoundariesRef.current;
      const ranges = stepRangesRef.current;
      const segment = activeSegmentAtTime(segmentsRef.current, audio.currentTime);
      const next = segment?.stepIndex ?? activeStepAtTime(ranges, boundaries, audio.currentTime);
      const range = ranges[next];
      if (range) {
        if (activeStepRef.current !== next) { activeStepRef.current = next; setStep(next); }
        const visible = segment ? revealSegmentText(segment, audio.currentTime) : "";
        activeSegmentTextRef.current = segment?.text || "";
        activeWriteRef.current = segment?.write || "";
        setRevealedSay((previous) => previous === visible ? previous : visible);
        // Put each board token just ahead of its spoken word, like a teacher writing before saying it.
        const visibleUnits = revealedBoardByStep(segmentsRef.current, audio.currentTime, BOARD_WRITE_LEAD_SECONDS);
        setRevealedBoardUnits((previous) =>
          JSON.stringify(previous) === JSON.stringify(visibleUnits) ? previous : visibleUnits
        );
      }
      if (!audio.paused && !audio.ended && !document.hidden) {
        animationFrameRef.current = window.requestAnimationFrame(sync);
      }
    };
    const syncNow = () => {
      if (animationFrameRef.current !== null) {
        window.cancelAnimationFrame(animationFrameRef.current);
        animationFrameRef.current = null;
      }
      sync();
    };
    const handleVisibilityChange = () => {
      if (document.hidden) {
        if (animationFrameRef.current !== null) {
          window.cancelAnimationFrame(animationFrameRef.current);
          animationFrameRef.current = null;
        }
      } else {
        syncNow();
      }
    };
    document.addEventListener("visibilitychange", handleVisibilityChange);

    const prepare = async () => {
      const headers = {
        "Content-Type": "application/json",
        ...(session?.access_token ? { Authorization: `Bearer ${session.access_token}` } : {}),
      };
      let response = await fetch(apiUrl("/api/lesson/voice/jobs"), {
        method: "POST",
        headers,
        body: JSON.stringify({
          text: narrationText,
          language: /^(en|english)/i.test(String(lesson?.route?.language || "")) ? "english" :
            /^(bn|bengali|bangla)/i.test(String(lesson?.route?.language || "")) ? "bengali" :
              /[\u0980-\u09FF]/.test(narrationText) ? "bengali" : "english",
        }),
        signal: controller.signal,
      });
      let data = await response.json();
      if (response.status === 202 && typeof data?.job_id === "string") {
        const jobId = encodeURIComponent(data.job_id);
        const deadline = Date.now() + 300_000;
        while (Date.now() < deadline) {
          await new Promise((resolve) => window.setTimeout(resolve, 800));
          if (cancelled) return;
          response = await fetch(apiUrl(`/api/lesson/voice/jobs/${jobId}`), {
            headers: session?.access_token ? { Authorization: `Bearer ${session.access_token}` } : {},
            signal: controller.signal,
          });
          data = await response.json();
          if (response.status !== 202) break;
        }
        if (response.status === 202) throw new Error("শিক্ষকের কণ্ঠ তৈরি হতে বেশি সময় লাগছে। আবার চেষ্টা করো।");
      }
      if (!response.ok || !data?.ok || typeof data.audio_base64 !== "string") {
        throw new Error(apiErrorMessage(data, "শিক্ষকের কণ্ঠ প্রস্তুত করা যায়নি।"));
      }
      if (cancelled) return;
      const binary = window.atob(data.audio_base64);
      const bytes = new Uint8Array(binary.length);
      for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i);
      objectUrl = URL.createObjectURL(new Blob([bytes], { type: data.audio_mime || "audio/mpeg" }));
      audio = new Audio(objectUrl);
      audio.preload = "auto"; audio.playbackRate = speed;
      audioRef.current = audio; audioUrlRef.current = objectUrl;
      wordBoundariesRef.current = Array.isArray(data.word_boundaries) ? data.word_boundaries : [];
      alignmentCompleteRef.current = Boolean(data.alignment_complete) &&
        hasCompleteTeachingAlignment(timeline.segments, wordBoundariesRef.current);
      const semanticRevealComplete = hasCompleteSemanticRevealMapping(steps);
      segmentsRef.current = alignmentCompleteRef.current
        ? indexTeachingBoundaries(timeline.segments, wordBoundariesRef.current)
        : timeline.segments;
      activeStepRef.current = 0;
      audio.onloadedmetadata = () => {
        if (!alignmentCompleteRef.current && audio && Number.isFinite(audio.duration) && audio.duration > 0) {
          segmentsRef.current = mergeTeachingBoundaries(timeline.segments, wordBoundariesRef.current, audio.duration);
        }
        syncNow();
        setAudioReady(true);
        setAudioLoading(false);
      };
      audio.onplay = () => {
        setPlaying(true); setPaused(false);
        if (animationFrameRef.current !== null) window.cancelAnimationFrame(animationFrameRef.current);
        if (!document.hidden) animationFrameRef.current = window.requestAnimationFrame(sync);
      };
      audio.onpause = () => {
        syncNow();
        if (!audio?.ended && !cancelled) setPaused(true);
      };
      audio.onseeked = () => syncNow();
      audio.onended = () => {
        if (animationFrameRef.current !== null) window.cancelAnimationFrame(animationFrameRef.current);
        const lastSegment = [...segmentsRef.current].reverse().find((item) => item.text);
        setStep(steps.length - 1); setRevealedSay(lastSegment?.text || "");
        const finalTime = audio && Number.isFinite(audio.duration) ? audio.duration : Number.MAX_SAFE_INTEGER;
        setRevealedBoardUnits(revealedBoardByStep(segmentsRef.current, finalTime));
        setPlaying(false); setPaused(false);
      };
      audio.onerror = () => {
        if (!cancelled) {
          setVoiceUnavailable(true);
          setVoiceNotice("অডিও চালানো যায়নি। লেখা ও বোর্ড ব্যবহার করা যাবে।");
          setPlaying(false); setPaused(false); setAudioReady(false);
        }
      };
      const alignmentMessages = [];
      if (!alignmentCompleteRef.current) {
        alignmentMessages.push("কিছু শব্দের নির্ভুল সময় পাওয়া যায়নি; সেগুলোর লেখা অডিওর মোট সময় ধরে আনুমানিকভাবে মেলানো হচ্ছে।");
      }
      if (!semanticRevealComplete) {
        alignmentMessages.push("কিছু বোর্ড-অংশের নির্দিষ্ট শব্দ-মানচিত্র নেই; ওই অংশের লেখা আনুমানিকভাবে কণ্ঠের সঙ্গে মিলছে।");
      }
      setAlignmentNotice(alignmentMessages.join(" "));
    };
    prepare().catch((error) => {
      if (cancelled || error?.name === "AbortError") return;
      setAudioLoading(false); setAudioReady(false); setVoiceUnavailable(true);
      setVoiceNotice(error instanceof Error ? error.message : "শিক্ষকের কণ্ঠ প্রস্তুত করা যায়নি। লেখা ও বোর্ড ব্যবহার করা যাবে।");
    });
    return () => {
      cancelled = true; controller.abort();
      document.removeEventListener("visibilitychange", handleVisibilityChange);
      if (animationFrameRef.current !== null) window.cancelAnimationFrame(animationFrameRef.current);
      if (audio) {
        audio.pause();
        audio.onplay = null; audio.onpause = null; audio.onseeked = null;
        audio.onloadedmetadata = null; audio.onended = null; audio.onerror = null;
        audio.src = "";
      }
      if (audioRef.current === audio) audioRef.current = null;
      if (audioUrlRef.current === objectUrl) audioUrlRef.current = null;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [narrationText, stepRanges, timeline.segments, session?.access_token, steps.length, lesson?.route?.language]);

  useEffect(() => {
    if (audioRef.current) audioRef.current.playbackRate = speed;
  }, [speed, audioReady]);

  useEffect(() => {
    if (!voiceUnavailable || !steps.length) return;
    const currentStep = steps[step];
    const sequence = Array.isArray(currentStep?.sequence) ? currentStep.sequence : [];
    let cancelled = false;
    let timeout: number | undefined;
    let nextIndex = 0;

    setRevealedBoardUnits((previous) => previous.filter((item) => item.stepIndex !== step));
    setRevealedSay(displayText(currentStep?.say));
    activeWriteRef.current = "";
    activeSegmentTextRef.current = displayText(currentStep?.say);

    const revealNextUnit = () => {
      if (cancelled || nextIndex >= sequence.length) return;
      const unit = sequence[nextIndex];
      nextIndex += 1;
      setRevealedBoardUnits((previous) => {
        const retained = previous.filter((item) => item.stepIndex !== step);
        retained.push({ stepIndex: step, units: sequence.slice(0, nextIndex).map((item) => item.write) });
        return retained.sort((left, right) => left.stepIndex - right.stepIndex);
      });
      setRevealedSay(displayText(unit.explain));
      activeWriteRef.current = unit.write;
      activeSegmentTextRef.current = displayText(unit.explain);
      if (nextIndex < sequence.length) timeout = window.setTimeout(revealNextUnit, 900);
    };

    if (sequence.length) timeout = window.setTimeout(revealNextUnit, 900);
    return () => {
      cancelled = true;
      if (timeout !== undefined) window.clearTimeout(timeout);
    };
  }, [voiceUnavailable, step, steps]);



  async function auth(event: FormEvent) {
    event.preventDefault();
    if (!sb) return;
    setBusy(true); setAuthMsg("");
    try {
      let userId: string | undefined;
      if (mode === "signup") {
        const { data, error: authError } = await sb.auth.signUp({ email, password });
        if (authError) throw authError;
        userId = data.user?.id;
        if (!data.session) { setAuthMsg("ইমেইল verification সম্পন্ন করে তারপর sign in করো।"); return; }
      } else {
        const { data, error: authError } = await sb.auth.signInWithPassword({ email, password });
        if (authError) throw authError;
        userId = data.user.id;
      }
      if (userId) {
        const { data: profile, error: profileError } = await sb.from("student_profiles")
          .select("user_id").eq("user_id", userId).maybeSingle();
        if (profileError) throw profileError;
        if (!profile) {
          const { error: insertError } = await sb.from("student_profiles").insert({
            user_id: userId, display_name: email.split("@")[0], preferred_language: "bn",
          });
          if (insertError) throw insertError;
        }
      }
    } catch (e) {
      setAuthMsg(e instanceof Error ? e.message : "অ্যাকাউন্ট যাচাই করা যায়নি।");
    } finally { setBusy(false); }
  }

  async function ask(event: FormEvent) {
    event.preventDefault();
    if (!question.trim()) return;
    // Guest lessons are public and are not attached to a student profile.
    audioRef.current?.pause();
    setChatOpen(false);
    setBusy(true); setError(""); setAlignmentNotice(""); setVoiceNotice(""); setVoiceUnavailable(false); setLesson(null); setStep(0); setPlaying(false); setPaused(false); setRevealedSay(""); setAudioReady(false); setAudioLoading(false);
    setQuiz([]); setFeedback(null);
    try {
      const token = session?.access_token;
      const response = await fetch(apiUrl("/api/lesson"), {
        method: "POST",
        headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
        body: JSON.stringify({ question: question.trim(), subject: selectedSubject }),
      });
      const raw: unknown = await response.json().catch(() => null);
      const data = raw as Lesson | null;
      if (!response.ok) throw new Error(apiErrorMessage(raw, "পাঠ তৈরি করা যায়নি"));
      if (!data?.ok || !data.lesson?.steps?.length)
        throw new Error(apiErrorMessage(raw, "পাঠ তৈরি করা যায়নি"));
      setLesson({ ...data, lesson: { ...data.lesson, title: displayText(data.lesson.title), steps: data.lesson.steps.map((item) => ({ ...item, say: displayText(item.say), draw: item.draw ? { type: item.draw.type, content: displayText(item.draw.content), expression: displayText(item.draw.expression) } : undefined })) } }); setStep(0); setRevealedSay(""); setPaused(false); setPlaying(false);
      if (token) await load(token);
    } catch (e) {
      setError(e instanceof Error ? e.message : displayText(e) || "সংযোগ সমস্যা");
    } finally { setBusy(false); }
  }

  async function complete() {
    if (!lesson?.session || !session) return;
    const response = await fetch(apiUrl(`/api/sessions/${lesson.session.id}/complete`), {
      method: "PATCH", headers: { Authorization: `Bearer ${session.access_token}` },
    });
    const data = await response.json();
    if (!response.ok) { setError(apiErrorMessage(data, "আপডেট ব্যর্থ")); return; }
    await load(session.access_token);
    setLesson({ ...lesson, session: { ...lesson.session, status: "completed" } });
  }

  async function generateQuiz() {
    if (!lesson?.session || !session) return;
    setQuizBusy(true); setQuizError(""); setFeedback(null); setQuiz([]);
    try {
      const response = await fetch(apiUrl("/api/assessment/generate"), {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${session.access_token}` },
        body: JSON.stringify({ session_id: lesson.session.id }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(data, "অনুশীলনী তৈরি হয়নি"));
      setQuiz(data.questions); setQuizIndex(0); setSelected(""); setQuizScore(0);
    } catch (e) { setQuizError(e instanceof Error ? e.message : "অনুশীলনী তৈরি হয়নি"); }
    finally { setQuizBusy(false); }
  }

  async function submitQuizAnswer() {
    const item = quiz[quizIndex];
    if (!item || !selected || !session) return;
    setQuizBusy(true); setQuizError("");
    try {
      const response = await fetch(apiUrl("/api/assessment/submit"), {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${session.access_token}` },
        body: JSON.stringify({ question_id: item.id, selected_option: selected }),
      });
      const data: QuizFeedback = await response.json();
      if (!response.ok) throw new Error(apiErrorMessage(data, "উত্তর জমা হয়নি"));
      setFeedback(data);
      if (data.is_correct) setQuizScore((value) => value + 1);
      await load(session.access_token);
    } catch (e) { setQuizError(e instanceof Error ? e.message : "উত্তর জমা হয়নি"); }
    finally { setQuizBusy(false); }
  }

  function togglePlayback() {
    const audio = audioRef.current;
    if (!audioReady || !audio) return;
    if (!audio.paused) { audio.pause(); setPaused(true); return; }
    if (audio.ended || (step >= total - 1 && audio.currentTime >= audio.duration)) {
      audio.currentTime = 0; setStep(0); activeStepRef.current = 0; setRevealedSay(""); setRevealedBoardUnits([]);
    } else if (!playing && step > 0) {
      const firstSegment = segmentsRef.current.find((item) => item.stepIndex === step && Number.isFinite(item.startTime));
      if (firstSegment?.startTime !== null && firstSegment?.startTime !== undefined) {
        audio.currentTime = firstSegment.startTime;
      }
    }
    audio.play().then(() => { setPlaying(true); setPaused(false); })
      .catch(() => setError("অডিও চালু করা যায়নি। আবার শুরু করার বোতাম চাপো।"));
  }

  function stopPlayback() {
    const audio = audioRef.current;
    if (audio) { audio.pause(); audio.currentTime = 0; }
    setPlaying(false); setPaused(false); setStep(0); activeStepRef.current = 0; setRevealedSay(""); setRevealedBoardUnits([]); activeSegmentTextRef.current = ""; activeWriteRef.current = "";
  }

  function changeStep(next: number) {
    const audio = audioRef.current;
    if (audio) {
      audio.pause();
      const firstSegment = segmentsRef.current.find((item) => item.stepIndex === next && Number.isFinite(item.startTime));
      audio.currentTime = firstSegment?.startTime ?? 0;
    }
    setPlaying(false); setPaused(false); activeStepRef.current = next; setStep(next); setRevealedSay("");
    if (audio) setRevealedBoardUnits(revealedBoardByStep(segmentsRef.current, audio.currentTime));
    activeSegmentTextRef.current = ""; activeWriteRef.current = "";
  }

  function askAboutCurrentStep() {
    const anchor = [activeWriteRef.current, activeSegmentTextRef.current || currentSay].filter(Boolean).join(" — ");
    setQuestion(`এই অংশটি বুঝিনি:\n${anchor || currentSay || "এই ধাপটি"}\n\nআরও সহজভাবে, অন্য উদাহরণ দিয়ে বুঝিয়ে বলো।`);
    audioRef.current?.pause();
    setPlaying(false);
    setPaused(false);
    setChatOpen(true);
  }

  function boardMarkup(item: LessonStep, visibleUnits: string[]) {
    const expression = displayText(item.draw?.expression);
    const content = displayText(item.draw?.content);
    const kind = String(item.draw?.type || "").toLowerCase();
    const sequence = Array.isArray(item.sequence) ? item.sequence : [];
    const source = kind === "graph" ? content : expression || content;
    const duplicateSource = sequence.length > 0 && isDuplicateBoardSource(sequence, source);
    const renderedSource = !source || duplicateSource ? null : ["math", "equation", "formula"].includes(kind)
      ? <div className="board-math" dangerouslySetInnerHTML={{ __html: katex.renderToString(source, { displayMode: true, throwOnError: false, strict: "warn", trust: false }) }} />
      : <pre>{formatBoardNotation(source)}</pre>;
    if (sequence.length) {
      const boardUnits = visibleUnits;
      return <>
        <div className="board-writing" aria-live="polite">{boardUnits.length ? boardUnits.map((unit, index) =>
          <span className="writing-unit" key={index}>{splitGraphemes(formatBoardNotation(unit)).map((glyph, glyphIndex) =>
            <span className="writing-char" key={glyphIndex} style={{ animationDelay: `${Math.min(glyphIndex, 12) * 12}ms` }}>{glyph}</span>
          )} </span>
        ) : <span className="board-writing-placeholder">শিক্ষকের ব্যাখ্যার সঙ্গে সঙ্গে লেখা এখানে আসবে…</span>}</div>
        {renderedSource}
      </>;
    }
    return renderedSource;
  }

  return (
    <main className={`workspace${chatOpen ? "" : " chat-closed"}`}>
      {chatOpen && <aside className="chat-sidebar">
        <header className="workspace-brand">
          <button type="button" className="chat-toggle sidebar-toggle" onClick={() => setChatOpen(false)} aria-label="সাইডবার বন্ধ করুন" title="সাইডবার বন্ধ করুন">☰</button>
          <strong>MindLoom</strong>
        </header>

        <div className="sidebar-scroll">
          {!ready ? null : !session ? (
            <section className="account-card">
              <p className="subtle">Guest mode: sign in ছাড়াই AI lesson ব্যবহার করা যাবে। Guest lesson বা অগ্রগতি কোনো student account-এ সংরক্ষণ হবে না।</p>
              {supabaseReady ? (
                <form onSubmit={auth}>
                  <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="ইমেইল" aria-label="ইমেইল" />
                  <input type="password" minLength={8} required value={password} onChange={(e) => setPassword(e.target.value)} placeholder="পাসওয়ার্ড" aria-label="পাসওয়ার্ড" />
                  <div className="account-actions">
                    <button className="small-primary" disabled={busy}>{mode === "login" ? "Sign in" : "অ্যাকাউন্ট তৈরি"}</button>
                    <button type="button" className="text-button" onClick={() => setMode(mode === "login" ? "signup" : "login")}>{mode === "login" ? "নতুন অ্যাকাউন্ট" : "Sign in"}</button>
                  </div>
                  {authMsg && <p className="subtle" role="status">{authMsg}</p>}
                </form>
              ) : (
                <div className="auth-config-notice" role="status">
                  <strong>অ্যাকাউন্ট ব্যবস্থা এখনো সংযুক্ত হয়নি</strong>
                  <p>এই ওয়েবসাইটে Supabase publishable key configure করা নেই। তাই নিরাপদ sign-up/sign-in চালু করা যাচ্ছে না।</p>
                  <p className="subtle">সংযোগ সম্পন্ন হলে এখানে ইমেইল দিয়ে নতুন account তৈরি ও sign in করা যাবে।</p>
                </div>
              )}
            </section>
          ) : (
            <section className="account-card">
              <div className="section-heading"><strong>তোমার শেখার অগ্রগতি</strong><button className="text-button" onClick={() => sb?.auth.signOut()}>Sign out</button></div>
              <p className="subtle account-email">{session.user.email}</p>
              {progress && <>
                <div className="mini-stats">
                  <div><strong>{progress.stats.sessions}</strong><span>পাঠ</span></div>
                  <div><strong>{progress.stats.completed}</strong><span>সম্পন্ন</span></div>
                  <div><strong>{progress.stats.skills_tracked}</strong><span>দক্ষতা</span></div>
                </div>
                <h3>দক্ষতার অগ্রগতি</h3>
                {progress.mastery.slice(0, 5).map((item, index) => (
                  <div className="mastery-item" key={item.subject + item.skill_key + index}>
                    <div><span>{item.skill_key}</span><b>{Math.round(Number(item.mastery_score))}%</b></div>
                    <div className="mastery-track"><i style={{ width: `${Math.max(0, Math.min(100, Number(item.mastery_score) || 0))}%` }} /></div>
                  </div>
                ))}
                <h3>যেসব বিষয়ে অনুশীলন দরকার</h3>
                {progress.weaknesses.slice(0, 4).map((item, index) => <p className="subtle list-line" key={index}>{item.subject} · {item.skill_key} ({item.occurrences})</p>)}
                <h3>পরবর্তী পরামর্শ</h3>
                {progress.recommendations.slice(0, 4).map((item, index) => <p className="subtle list-line" key={index}>{item.skill_key} · {item.recommendation_type}</p>)}
              </>}
              {session.user.app_metadata?.role === "admin" && <a className="admin-link" href="/admin">Admin panel</a>}
            </section>
          )}
        </div>

        <footer className="chat-footer">
          <form className="composer" onSubmit={ask}>
            <textarea id="question" maxLength={6000} value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="এখানে বার্তা লিখুন…"
              aria-label="বার্তা লিখুন"
            />
            <button className="send-button" aria-label="পাঠান" title="পাঠান" disabled={busy || !question.trim()}>
              {busy ? "…" : "↑"}
            </button>
            {error && <p className="inline-error" role="alert">{error}</p>}
          </form>
          <div className="subject-picker">
            <select id="subject-select" value={selectedSubject}
              onChange={(event) => setSelectedSubject(event.target.value)}
              aria-label="বিষয় নির্বাচন">
              <option value="general">সাধারণ</option>
              <option value="mathematics">গণিত</option>
              <option value="physics">পদার্থবিজ্ঞান</option>
              <option value="chemistry">রসায়ন</option>
              <option value="biology">জীববিজ্ঞান</option>
              <option value="english">ইংরেজি</option>
              <option value="bangla">বাংলা</option>
              <option value="geography">ভূগোল</option>
              <option value="ict">তথ্য ও যোগাযোগ প্রযুক্তি</option>
              <option value="electronics">ইলেকট্রনিক্স</option>
              <option value="astronomy">জ্যোতির্বিজ্ঞান</option>
              <option value="statistics">পরিসংখ্যান</option>
              <option value="economics">অর্থনীতি</option>
              <option value="history">ইতিহাস</option>
              <option value="science">সাধারণ বিজ্ঞান</option>
              <option value="music">সঙ্গীত</option>
            </select>
          </div>
        </footer>
      </aside>}

      <section className="teaching-stage" aria-label="শেখার বোর্ড">
        {!chatOpen && <button type="button" className="chat-toggle board-sidebar-toggle" onClick={() => setChatOpen(true)} aria-label="সাইডবার খুলুন" title="সাইডবার খুলুন">☰</button>}
        <div className="board-options">
          <button type="button" className="board-options-trigger" onClick={() => setBoardOptionsOpen((open) => !open)}
            aria-label="বোর্ডের সেটিংস" aria-expanded={boardOptionsOpen} aria-haspopup="true" title="বোর্ডের সেটিংস">⋮</button>
          {boardOptionsOpen && <div className="board-options-menu" role="menu" aria-label="পাঠ ও বোর্ডের নিয়ন্ত্রণ">
            <button type="button" className="board-option-action primary" role="menuitem" onClick={() => { togglePlayback(); setBoardOptionsOpen(false); }} disabled={!audioReady}>
              {playing ? paused ? "চালিয়ে যাও" : "বিরতি" : "চালিয়ে যাও"}
            </button>
            <button type="button" className="board-option-action" role="menuitem" onClick={() => { stopPlayback(); setBoardOptionsOpen(false); }} disabled={!audioReady}>বন্ধ</button>
            <button type="button" className="board-option-action" role="menuitem" disabled={step === 0} onClick={() => { changeStep(Math.max(0, step - 1)); setBoardOptionsOpen(false); }}>আগের ধাপ</button>
            <button type="button" className="board-option-action" role="menuitem" disabled={step >= total - 1} onClick={() => { changeStep(Math.min(total - 1, step + 1)); setBoardOptionsOpen(false); }}>পরের ধাপ</button>
            <button type="button" className="board-option-action" role="menuitem" onClick={() => { askAboutCurrentStep(); setBoardOptionsOpen(false); }}>এই অংশ বুঝিনি</button>
            {lesson?.session?.status !== "completed" && lesson?.session && <button type="button" className="board-option-action" role="menuitem" onClick={() => { void complete(); setBoardOptionsOpen(false); }}>পাঠ সম্পন্ন</button>}
            {lesson?.session && session && <button type="button" className="board-option-action" role="menuitem" disabled={quizBusy} onClick={() => { void generateQuiz(); setBoardOptionsOpen(false); }}>{quizBusy ? "অনুশীলনী তৈরি হচ্ছে…" : "অনুশীলনী"}</button>}
            <div className="board-option-separator" />
            <label className="board-option-row">কথা ও লেখার গতি
              <select value={speed} onChange={(event) => setSpeed(Number(event.target.value))}>
                <option value={0.75}>ধীর</option><option value={1}>স্বাভাবিক</option>
                <option value={1.25}>দ্রুত</option><option value={1.5}>খুব দ্রুত</option>
              </select>
            </label>
            <button type="button" className="board-option-toggle" onClick={() => setCaptionsEnabled((value) => !value)} aria-pressed={captionsEnabled}>
              <span>Voice caption</span><strong>{captionsEnabled ? "On" : "Off"}</strong>
            </button>
          </div>}
        </div>
        {lesson?.lesson && current && (
          <div className="board-content">
            <div className="chalkboard" aria-live="polite">
              <div className="board-step-indicator">ধাপ {step + 1} / {total}</div>
              {steps.slice(0, step + 1).map((boardStep, index) => {
                const visible = revealedBoardUnits.find((item) => item.stepIndex === index)?.units ?? [];
                return <article className={`board-line${index === step ? " active-line" : ""}`} key={index}>
                  <div className="line-body">
                    {boardMarkup(boardStep, visible)}
                  </div>
                </article>;
              })}
            </div>
            {captionsEnabled && <div className="voice-caption" aria-live="polite" aria-label="শিক্ষকের কণ্ঠের ক্যাপশন">
              <span className="voice-caption-label">শিক্ষকের কথা</span>
              <p>{(playing || paused || voiceUnavailable) ? revealedSay : "ক্যাপশন চালু আছে। অডিও শুরু হলে এখানে শিক্ষকের কথা দেখা যাবে।"}</p>
            </div>}
            <div className="board-controls">
              {error && <p className="inline-error" role="alert">{error}</p>}
              {audioLoading && <span className="subtle" role="status">শিক্ষকের কণ্ঠ ও শব্দের সময় প্রস্তুত হচ্ছে…</span>}
              {voiceNotice && <span className="subtle" role="status">{voiceNotice}</span>}
              {alignmentNotice && <span className="subtle" role="status">{alignmentNotice}</span>}
            </div>
            {quiz.length > 0 && <section className="quiz-panel">
              <div className="section-heading"><strong>পাঠভিত্তিক অনুশীলন</strong><span>{quizIndex < quiz.length ? `প্রশ্ন ${quizIndex + 1}/${quiz.length}` : "সম্পন্ন"} · সঠিক {quizScore}</span></div>
              {quizIndex < quiz.length ? <>
                <h3>{quiz[quizIndex].question}</h3>
                <div className="quiz-options">{quiz[quizIndex].options.map((option, index) => {
                  const letter = String.fromCharCode(65 + index);
                  return <label className="quiz-option" key={index}><input type="radio" name="quiz-answer" value={letter} checked={selected === letter} disabled={!!feedback} onChange={() => setSelected(letter)} /><span>{letter}. {option}</span></label>;
                })}</div>
                {feedback && <div className="quiz-feedback"><strong>{feedback.is_correct ? "সঠিক উত্তর!" : "আবার চেষ্টা করো।"}</strong><p>{feedback.explanation}</p></div>}
                {!feedback ? <button className="small-primary" disabled={!selected || quizBusy} onClick={() => void submitQuizAnswer()}>উত্তর জমা দাও</button> : <button className="small-primary" onClick={() => { setQuizIndex((v) => v + 1); setSelected(""); setFeedback(null); }}>পরের প্রশ্ন</button>}
              </> : <p>অনুশীলন শেষ: {quiz.length}টির মধ্যে {quizScore}টি সঠিক।</p>}
              {quizError && <p className="inline-error">{quizError}</p>}
            </section>}
          </div>
        )}
      </section>
    </main>
  );
}

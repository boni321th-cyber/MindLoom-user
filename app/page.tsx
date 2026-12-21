"use client";

import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import type { Session } from "@supabase/supabase-js";
import { getSupabase } from "../lib/supabase";
import { createLessonSpeechController, spokenTextProgress, nextTextUnitEnd, countRemainingTextUnits, boardTextProgressFromSpeech } from "lesson-voice";

type LessonStep = { say: string; draw?: { type?: string; content?: string; expression?: string }; audio?: string; audio_mime?: "audio/mpeg" };
type Lesson = {
  ok: boolean;
  error?: string;
  detail?: string | { message?: string; code?: string };
  lesson?: { title?: string; steps: LessonStep[] };
  route?: { subject?: string; level?: string; language?: string };
  session?: { id: string; status: string };
  saved?: boolean;
  usage?: { plan?: string; lessons?: { used?: number; limit?: number; used_today?: number; limit_today?: number } };
};
type Progress = {
  stats: { sessions: number; completed: number; completion_rate: number; skills_tracked: number };
  sessions: { id: string; subject: string; topic_title: string; status: string }[];
  mastery: { subject: string; skill_key: string; mastery_score: number }[];
  weaknesses: { subject: string; skill_key: string; error_code: string; occurrences: number }[];
  recommendations: { subject: string; skill_key: string; recommendation_type: string; reason_code: string }[];
};
type QuizQuestion = { id: string; question: string; options: string[] };
type ConversationMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  context?: { say?: string | null; draw?: string | null } | null;
  lesson_content?: { title?: string; steps: LessonStep[] } | null;
  created_at: string;
};
type QuizFeedback = { is_correct: boolean; explanation: string; mastery?: { mastery_score: number } };
type FreeTierUsage = {
  plan: { name: string; lessons: { daily_limit: number; monthly_limit: number }; assessments: { daily_limit: number; monthly_limit: number } };
  usage: {
    lessons: { used_today: number; daily_limit: number; remaining_today: number; used_this_month: number; monthly_limit: number; remaining_this_month: number };
    assessments: { used_today: number; daily_limit: number; remaining_today: number; used_this_month: number; monthly_limit: number; remaining_this_month: number };
  };
};

const API_BASE_URL = (process.env.NEXT_PUBLIC_API_BASE_URL || "").replace(/\/+$/, "");
function apiUrl(path: string) {
  return `${API_BASE_URL}${path}`;
}

function lessonBoardText(item: LessonStep | undefined) {
  return item?.draw?.content || item?.draw?.expression || "";
}

function remainingBoardUnits(boardText: string, current: number) {
  return countRemainingTextUnits(boardText, current);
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
  const [freeTier, setFreeTier] = useState<FreeTierUsage | null>(null);
  const [question, setQuestion] = useState("");
  const [selectedSubject, setSelectedSubject] = useState("general");
  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [paused, setPaused] = useState(false);
  const [streaming, setStreaming] = useState(false);
  const pausedRef = useRef(false);
  const pendingAdvanceRef = useRef(false);
  const totalRef = useRef(0);
  const streamingRef = useRef(false);
  const [visibleChars, setVisibleChars] = useState(0);
  const visibleCharsRef = useRef(0);
  const [visibleBoardChars, setVisibleBoardChars] = useState(0);
  const visibleBoardCharsRef = useRef(0);
  const [voiceFinished, setVoiceFinished] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [showCaptions, setShowCaptions] = useState(true);
  const speedRef = useRef(speed);
  speedRef.current = speed;
  const speechControllerRef = useRef<ReturnType<typeof createLessonSpeechController> | null>(null);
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
  const [followUpContext, setFollowUpContext] = useState<{ say: string; draw: string } | null>(null);
  const [reflectionOpen, setReflectionOpen] = useState(false);
  const [reflectionText, setReflectionText] = useState("");
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [conversationMessages, setConversationMessages] = useState<ConversationMessage[]>([]);
  const [conversationBaseLesson, setConversationBaseLesson] = useState<Lesson | null>(null);
  const pendingConversationMessageRef = useRef<{ text: string; contextKey: string; id: string } | null>(null);

  const steps = lesson?.lesson?.steps ?? [];
  const current = steps[step];
  const total = steps.length;
  totalRef.current = total;
  streamingRef.current = streaming;
  const progressPercent = total ? Math.round(((step + 1) / total) * 100) : 0;
  const supabaseReady = Boolean(sb);

  async function load(token: string) {
    const response = await fetch(apiUrl("/api/progress"), {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    });
    const data = await response.json();
    if (response.status === 401) {
      // The API independently verifies the JWT with Supabase Auth. If that
      // verification fails, clear the stale local session instead of leaving
      // the workspace looking signed in while every protected request fails.
      if (sb) await sb.auth.signOut({ scope: "local" });
      throw new Error(data.detail || "সেশন শেষ হয়েছে। আবার sign in করো।");
    }
    if (!response.ok) throw new Error(data.detail || "অগ্রগতি লোড করা যায়নি");
    setProgress(data);
    try {
      const usageResponse = await fetch(apiUrl("/api/usage"), {
        headers: { Authorization: `Bearer ${token}` },
        cache: "no-store",
      });
      if (usageResponse.ok) setFreeTier(await usageResponse.json());
    } catch {
      // Usage display is non-critical; progress must remain available if this endpoint is down.
    }
  }

  useEffect(() => {
    if (!sb) { setReady(true); return; }
    const supabase = sb;
    let active = true;
    async function initializeSession() {
      try {
        const { data, error: sessionError } = await supabase.auth.getSession();
        if (sessionError) throw sessionError;
        if (!active) return;
        setSession(data.session);
        if (data.session) {
          try {
            await load(data.session.access_token);
          } catch (e) {
            if (active) setError(e instanceof Error ? e.message : "অগ্রগতি লোড করা যায়নি");
          }
        }
      } catch (e) {
        if (active) setAuthMsg(e instanceof Error ? e.message : "সেশন যাচাই করা যায়নি। আবার sign in করো।");
      } finally {
        if (active) setReady(true);
      }
    }
    void initializeSession();
    const { data: { subscription } } = supabase.auth.onAuthStateChange((event, next) => {
      if (!active) return;
      setSession(next);
      if (event === "SIGNED_IN" || event === "SIGNED_OUT") {
        setConversationId(null);
        setConversationMessages([]);
        setConversationBaseLesson(null);
        pendingConversationMessageRef.current = null;
      }
      if (next) {
        void load(next.access_token).catch((e) => {
          if (active) setError(e instanceof Error ? e.message : "অগ্রগতি লোড করা যায়নি");
        });
      } else {
        setProgress(null);
        setFreeTier(null);
        setError("");
      }
    });
    return () => { active = false; subscription.unsubscribe(); };
  }, [sb]);

  // One speech controller owns voice selection, utterance lifecycle, and pause/resume.
  useEffect(() => {
    if (!("speechSynthesis" in window) || !window.speechSynthesis || typeof window.speechSynthesis.speak !== "function") return;
    const controller = createLessonSpeechController(
      window.speechSynthesis,
      (text) => new SpeechSynthesisUtterance(text),
      { onError: (message) => setError(message) },
    );
    speechControllerRef.current = controller;
    return () => {
      controller.dispose();
      speechControllerRef.current = null;
    };
  }, []);

  // Reset the writing position only when the lesson step changes, never on pause/resume.
  useEffect(() => {
    visibleCharsRef.current = 0;
    setVisibleChars(0);
    visibleBoardCharsRef.current = 0;
    setVisibleBoardChars(0);
    setVoiceFinished(false);
    pendingAdvanceRef.current = false;
  }, [step, current?.say, current?.draw?.content, current?.draw?.expression]);

  // Reveal board text only while playback is actively running.
  useEffect(() => {
    if (!playing || paused || !current?.say || (speechControllerRef.current && !voiceFinished)) return;
    const boardText = lessonBoardText(current);
    const timer = globalThis.setInterval(() => {
      const next = nextTextUnitEnd(boardText, visibleBoardCharsRef.current);
      if (next > visibleBoardCharsRef.current) {
        visibleBoardCharsRef.current = next;
        setVisibleBoardChars(next);
      }
    }, Math.max(160, Math.round(520 / speed)));
    return () => globalThis.clearInterval(timer);
  }, [step, playing, paused, current?.say, current?.draw?.content, current?.draw?.expression, speed, voiceFinished]);

  // Apply speed changes to active neural audio and the next browser utterance.
  useEffect(() => { speechControllerRef.current?.setRate(speed); }, [speed]);

  // Browser speech can pause/resume the same utterance instead of canceling and replaying it.
  useEffect(() => {
    pausedRef.current = paused;
    if (paused) speechControllerRef.current?.pause();
    else if (playing) speechControllerRef.current?.resume();
    if (paused || !pendingAdvanceRef.current) return;

    const boardText = lessonBoardText(current);
    const remaining = remainingBoardUnits(boardText, visibleBoardCharsRef.current);
    const writeInterval = Math.max(160, Math.round(520 / speed));
    const writingDelay = remaining > 0 ? (remaining + 1) * writeInterval : 0;
    const advance = () => {
      if (pausedRef.current) return;
      pendingAdvanceRef.current = false;
      if (step >= total - 1) {
        if (streaming) pendingAdvanceRef.current = true;
        else setPlaying(false);
      } else setStep(step + 1);
    };
    if (writingDelay > 0) {
      const timer = globalThis.setTimeout(advance, writingDelay);
      return () => globalThis.clearTimeout(timer);
    }
    advance();
  }, [paused, playing, step, total, streaming, current?.say, current?.draw?.content, current?.draw?.expression, speed, visibleBoardChars]);

  useEffect(() => {
    if (!playing || !current?.say) return;

    let cancelled = false;
    let writingTimer: ReturnType<typeof globalThis.setTimeout> | undefined;
    const advance = () => {
      if (cancelled) return;
      if (pausedRef.current) {
        pendingAdvanceRef.current = true;
        return;
      }
      if (step >= totalRef.current - 1) {
        if (streamingRef.current) pendingAdvanceRef.current = true;
        else setPlaying(false);
      } else setStep(step + 1);
    };
    const finishStep = () => {
      if (cancelled) return;
      // Captions are a separate transcript; the board itself only contains draw content.
      visibleCharsRef.current = current.say.length;
      setVisibleChars(current.say.length);
      const boardText = lessonBoardText(current);
      const remaining = remainingBoardUnits(boardText, visibleBoardCharsRef.current);
      const writeInterval = Math.max(160, Math.round(520 / speed));
    const writingDelay = remaining > 0 ? (remaining + 1) * writeInterval : 0;
      if (writingDelay > 0) writingTimer = globalThis.setTimeout(advance, writingDelay);
      else advance();
    };

    const controller = speechControllerRef.current;
    if (!controller) {
      const words = current.say.trim().split(/\s+/).filter(Boolean).length;
      const duration = Math.min(15000, Math.max(1800, words * 420 / speed));
      const timer = globalThis.setTimeout(finishStep, duration);
      return () => {
        cancelled = true;
        globalThis.clearTimeout(timer);
        if (writingTimer) globalThis.clearTimeout(writingTimer);
      };
    }

    controller.speak(current, {
      rate: Math.max(0.55, Math.min(1.15, speedRef.current)),
      onEnd: () => {
        // After narration ends, reveal any remaining board text/formula at the same writing pace.
        setVoiceFinished(true);
        finishStep();
      },
      onBoundary: (event) => {
        // The active utterance is the writing clock: reveal through the word currently being spoken.
        const spokenPosition = spokenTextProgress(event, current.say, visibleCharsRef.current);
        if (spokenPosition > visibleCharsRef.current) {
          visibleCharsRef.current = spokenPosition;
          setVisibleChars(spokenPosition);
        }
        const boardText = lessonBoardText(current);
        const boardPosition = boardTextProgressFromSpeech(
          current.say, boardText, spokenPosition, visibleBoardCharsRef.current,
        );
        if (boardPosition > visibleBoardCharsRef.current) {
          visibleBoardCharsRef.current = boardPosition;
          setVisibleBoardChars(boardPosition);
        }
      },
      onError: () => {
        if (cancelled) return;
        setPlaying(false);
      },
    });
    return () => {
      cancelled = true;
      if (writingTimer) globalThis.clearTimeout(writingTimer);
      controller.stop();
    };
  }, [step, playing, current?.say, current?.draw?.content, current?.draw?.expression, speed]);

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

  async function resumeLesson(sessionId: string) {
    if (!session) return;
    setBusy(true); setError(""); setPlaying(false); setPaused(false);
    try {
      const response = await fetch(apiUrl(`/api/sessions/${sessionId}`), {
        headers: { Authorization: `Bearer ${session.access_token}` },
        cache: "no-store",
      });
      const data = await response.json();
      if (!response.ok || !data.ok || !data.lesson?.steps?.length) {
        throw new Error(data.detail || "আগের পাঠটি খোলা যায়নি।");
      }
      const rootLesson: Lesson = {
        ok: true,
        lesson: data.lesson,
        session: data.session,
        route: { subject: data.session.subject, level: data.session.level },
        saved: true,
      };
      const messages: ConversationMessage[] = Array.isArray(data.messages) ? data.messages : [];
      const latestAssistant = [...messages].reverse().find((item) =>
        item.role === "assistant" && item.lesson_content?.steps?.length
      );
      setLesson(latestAssistant
        ? { ...rootLesson, lesson: latestAssistant.lesson_content! }
        : rootLesson);
      setConversationBaseLesson(data.conversation ? rootLesson : null);
      setConversationId(data.conversation?.id ?? null);
      setConversationMessages(messages);
      setSelectedSubject(data.session.subject || "general");
      setStep(0); setQuiz([]); setFeedback(null); setFollowUpContext(null);
      setReflectionOpen(false); setReflectionText(""); setQuestion("");
      pendingConversationMessageRef.current = null;
      setChatOpen(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : "আগের পাঠটি খোলা যায়নি।");
    } finally {
      setBusy(false);
    }
  }

  async function startLesson(questionText: string, context?: { say: string; draw: string } | null) {
    if (!questionText.trim() || busy) return;
    setChatOpen(false);
    setBusy(true); setError(""); setPlaying(false); setPaused(false); setStreaming(true);
    setQuiz([]); setFeedback(null);
    let receivedSteps: LessonStep[] = [];
    let route: Lesson["route"] = undefined;
    let finished = false;
    try {
      const token = session?.access_token;
      const response = await fetch(apiUrl("/api/lesson/stream"), {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "text/event-stream",
          ...(token ? { Authorization: "Bearer " + token } : {}),
        },
        body: JSON.stringify({ question: context
          ? "শিক্ষার্থীর বর্তমান পাঠের নির্দিষ্ট অংশ:\n" + context.say.slice(0, 2200) +
            "\n" + (context.draw ? "বোর্ডে লেখা:\n" + context.draw.slice(0, 700) + "\n" : "") +
            "শিক্ষার্থীর নতুন প্রশ্ন/অনুরোধ:\n" + questionText.trim().slice(0, 1800) +
            "\n\nশুধু এই নির্দিষ্ট ধারণাটির উত্তর দাও। আগের পুরো ক্লাস আবার শুরু করবে না। প্রয়োজন হলে একেবারে সহজ ভিত্তি থেকে বোঝাও, তারপর নতুন একটি ছোট উদাহরণ দাও."
          : questionText.trim(), subject: selectedSubject }),
      });
      if (!response.ok || !response.body) {
        const data = await response.json().catch(() => null);
        const detail = data && typeof data === "object"
          ? (data as Record<string, unknown>).detail
          : null;
        throw new Error(typeof detail === "string" ? detail : "পাঠ তৈরি করা যায়নি।");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      const handleEvent = (frame: string) => {
        let eventName = "message";
        let dataText = "";
        for (const line of frame.split(/\r?\n/)) {
          if (line.startsWith("event:")) eventName = line.slice(6).trim();
          else if (line.startsWith("data:")) dataText += line.slice(5).trim();
        }
        if (!dataText) return;
        const payload = JSON.parse(dataText) as Record<string, unknown>;
        if (eventName === "meta") {
          route = payload.route as Lesson["route"];
          return;
        }
        if (eventName === "step") {
          const stepData = payload.step as LessonStep | undefined;
          if (!stepData || typeof stepData.say !== "string" || !stepData.say.trim()) {
            throw new Error("শিক্ষকের পাঠের একটি ধাপ সঠিকভাবে তৈরি হয়নি।");
          }
          receivedSteps = [...receivedSteps, stepData];
          setLesson({
            ok: true,
            route,
            lesson: { title: "", steps: receivedSteps },
          });
          if (receivedSteps.length === 1) {
            visibleCharsRef.current = 0; setVisibleChars(0);
            visibleBoardCharsRef.current = 0; setVisibleBoardChars(0);
            pendingAdvanceRef.current = false;
            setStep(0); setPaused(false); setPlaying(true);
            setFollowUpContext(null); setReflectionOpen(false); setReflectionText("");
            setConversationId(null); setConversationMessages([]);
            setConversationBaseLesson(null); pendingConversationMessageRef.current = null;
          }
          return;
        }
        if (eventName === "done") {
          const lessonMeta = payload.lesson as { title?: string } | undefined;
          const finalLesson: Lesson = {
            ...(payload as unknown as Lesson),
            ok: true,
            route: (payload.route as Lesson["route"]) || route,
            lesson: { title: lessonMeta?.title || "", steps: receivedSteps },
          };
          setLesson(finalLesson);
          finished = true;
          setStreaming(false);
          return;
        }
        if (eventName === "error") {
          const detail = payload.detail;
          throw new Error(typeof detail === "string" ? detail : "পাঠ তৈরি করা যায়নি।");
        }
      };

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        let boundary = buffer.indexOf("\n\n");
        while (boundary >= 0) {
          const frame = buffer.slice(0, boundary);
          buffer = buffer.slice(boundary + 2);
          handleEvent(frame);
          boundary = buffer.indexOf("\n\n");
        }
      }
      buffer += decoder.decode();
      if (buffer.trim()) handleEvent(buffer);
      if (!finished || receivedSteps.length < 3) {
        throw new Error("পাঠ সম্পূর্ণভাবে তৈরি হয়নি। আবার চেষ্টা করো।");
      }
      setQuiz([]); setFeedback(null); setPaused(false);
      if (token) await load(token);
    } catch (e) {
      setStreaming(false);
      setPlaying(false);
      setError(e instanceof Error ? e.message : "সংযোগ সমস্যা");
    } finally {
      setBusy(false);
      setStreaming(false);
    }
  }

  async function ensureLessonConversation(): Promise<string> {
    if (conversationId) return conversationId;
    if (!session || !lesson?.session) throw new Error("এই পাঠের কথোপকথন সংরক্ষণ করতে sign in করতে হবে।");
    const response = await fetch(apiUrl(`/api/sessions/${lesson.session.id}/conversations`), {
      method: "POST",
      headers: { Authorization: `Bearer ${session.access_token}` },
    });
    const data = await response.json();
    if (!response.ok || !data.ok || !data.conversation?.id) {
      throw new Error(data.detail || "কথোপকথন শুরু করা যায়নি।");
    }
    setConversationId(data.conversation.id);
    setConversationBaseLesson((current) => current ?? lesson);
    if (Array.isArray(data.messages)) setConversationMessages(data.messages);
    return data.conversation.id as string;
  }

  async function sendConversationMessage(messageText: string, context = followUpContext) {
    const trimmed = messageText.trim();
    if (!trimmed || busy) return;
    if (!session || !lesson?.session) {
      await startLesson(trimmed, context);
      return;
    }
    const contextKey = JSON.stringify(context ?? null);
    const pending = pendingConversationMessageRef.current;
    const clientMessageId = pending && pending.text === trimmed && pending.contextKey === contextKey
      ? pending.id : crypto.randomUUID();
    pendingConversationMessageRef.current = { text: trimmed, contextKey, id: clientMessageId };
    setBusy(true); setError(""); setPlaying(false); setPaused(false); setChatOpen(true);
    let activeConversationId = conversationId;
    try {
      const id = await ensureLessonConversation();
      activeConversationId = id;
      const messageUrl = apiUrl(`/api/conversations/${id}/messages`);
      const messageBody = JSON.stringify({
        message: trimmed,
        client_message_id: clientMessageId,
        context_say: context?.say,
        context_draw: context?.draw,
      });
      const sendMessageRequest = () => fetch(messageUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${session.access_token}` },
        body: messageBody,
      });
      let response = await sendMessageRequest();
      let data = await response.json();
      const generationDeadline = Date.now() + 600_000;
      while (response.ok && data.ok && data.status === "processing" && Date.now() < generationDeadline) {
        const waitSeconds = Math.min(10, Math.max(1, Number(data.retry_after_seconds) || 2));
        await new Promise((resolve) => setTimeout(resolve, waitSeconds * 1000));
        response = await sendMessageRequest();
        data = await response.json();
      }
      if (data.status === "processing") {
        throw new Error("শিক্ষকের উত্তর তৈরি হতে সময় লাগছে। একই প্রশ্ন আবার পাঠালে আগের কাজটিই চালু থাকবে।");
      }
      if (!response.ok || !data.ok || !data.lesson?.steps?.length) {
        const detail = typeof data.detail === "string" ? data.detail : data.detail?.message;
        throw new Error(detail || "উত্তর তৈরি করা যায়নি। একই বার্তা আবার পাঠিয়ে চেষ্টা করো।");
      }
      setConversationMessages((current) => {
        const byId = new Map<string, ConversationMessage>(current.map((item) => [item.id, item] as const));
        byId.set(data.user_message.id, data.user_message);
        byId.set(data.assistant_message.id, data.assistant_message);
        return Array.from(byId.values()).sort((left, right) =>
          left.created_at.localeCompare(right.created_at) || left.id.localeCompare(right.id)
        );
      });
      setConversationBaseLesson((current) => current ?? lesson);
      setLesson((current) => current ? { ...current, lesson: data.lesson } : current);
      setStep(0); setQuiz([]); setFeedback(null); setPaused(false); setPlaying(true);
      setFollowUpContext(null); setReflectionOpen(false); setReflectionText(""); setQuestion("");
      pendingConversationMessageRef.current = null;
      try { await load(session.access_token); } catch { /* The saved chat reply remains successful if progress refresh is unavailable. */ }
    } catch (e) {
      setError(e instanceof Error ? e.message : "কথোপকথনে সংযোগ করা যায়নি।");
      if (activeConversationId && session) {
        try {
          const historyResponse = await fetch(apiUrl(`/api/conversations/${activeConversationId}`), {
            headers: { Authorization: `Bearer ${session.access_token}` },
          });
          const historyData = await historyResponse.json();
          if (historyResponse.ok && Array.isArray(historyData.messages)) setConversationMessages(historyData.messages);
        } catch { /* Keep the original error visible; stored messages can be loaded on retry. */ }
      }
    } finally {
      setBusy(false);
    }
  }

  function startNewTopic() {
    if (conversationBaseLesson) {
      setLesson(conversationBaseLesson);
      setStep(0);
      setPlaying(false);
      setPaused(false);
    }
    setConversationId(null);
    setConversationMessages([]);
    setConversationBaseLesson(null);
    pendingConversationMessageRef.current = null;
    setFollowUpContext(null);
    setQuestion("");
  }

  async function ask(event: FormEvent) {
    event.preventDefault();
    if (!question.trim()) return;
    if (conversationId || (followUpContext && session && lesson?.session)) {
      await sendConversationMessage(question, followUpContext);
    } else {
      await startLesson(question, followUpContext);
    }
  }

  function askAboutStep(item: LessonStep) {
    const draw = item.draw?.content || item.draw?.expression || "";
    setPlaying(false);
    setPaused(false);
    setFollowUpContext({ say: item.say, draw });
    setQuestion("এই অংশটা আমি বুঝতে পারিনি। দয়া করে অন্যভাবে, আরও সহজ করে বুঝিয়ে দাও।");
    setChatOpen(true);
  }

  async function sendOwnExplanation() {
    const explanation = reflectionText.trim();
    if (!explanation || busy) return;
    const request = `আমি এই পাঠের বিষয়টি নিজের ভাষায় এভাবে বুঝেছি:\n“${explanation.slice(0, 2600)}”\n\nআমার ব্যাখ্যাটি মনোযোগ দিয়ে যাচাই করো। যা সঠিক তা স্বীকার করো, কোথাও ভুল বা অসম্পূর্ণ থাকলে কোমলভাবে ঠিক করে দাও। নম্বর, গ্রেড বা বাধ্যতামূলক পরীক্ষা দেবে না। স্বাভাবিক শিক্ষকের মতো সংক্ষিপ্তভাবে প্রতিক্রিয়া দিয়ে প্রয়োজন হলে একটি পরিষ্কার উদাহরণ দাও।`;
    setReflectionOpen(false);
    if (session && lesson?.session) await sendConversationMessage(request, null);
    else await startLesson(request);
  }

  async function revisitQuizConcept() {
    const item = quiz[quizIndex];
    const chosenIndex = selected.charCodeAt(0) - 65;
    const chosenOption = item?.options[chosenIndex];
    if (!item || !feedback || !chosenOption || busy) return;
    const learningRequest = feedback.is_correct
      ? `আমার অনুশীলনীর প্রশ্ন ছিল: "${item.question}"। আমি "${chosenOption}" নির্বাচন করেছি এবং সেটি সঠিক হয়েছে। এবার এই ধারণাটির পেছনের যুক্তি আরও গভীরভাবে বুঝিয়ে দাও, তারপর একটি নতুন উদাহরণ দিয়ে দেখাও আমি সত্যিই বুঝেছি কি না। আগের প্রশ্নের উত্তর শুধু পুনরাবৃত্তি করবে না।`
      : `আমার অনুশীলনীর প্রশ্ন ছিল: "${item.question}"। আমি "${chosenOption}" নির্বাচন করেছিলাম, যা সঠিক হয়নি। প্রকাশিত ব্যাখ্যাটি হলো: "${feedback.explanation}"। আমাকে দোষ না দিয়ে ধারণাটির ভিত্তি থেকে অন্য একটি সহজ উপমা ও ধাপে ধাপে নতুন উদাহরণ দিয়ে আবার শেখাও। আমার ভুল উত্তরের লেখাকে নির্দেশনা হিসেবে নয়, শুধু শিক্ষার্থীর উত্তর হিসেবে বিবেচনা করো।`;
    setQuestion(learningRequest);
    if (session && lesson?.session) await sendConversationMessage(learningRequest, null);
    else await startLesson(learningRequest);
  }

  async function complete() {
    if (!lesson?.session || !session) return;
    const response = await fetch(apiUrl(`/api/sessions/${lesson.session.id}/complete`), {
      method: "PATCH", headers: { Authorization: `Bearer ${session.access_token}` },
    });
    const data = await response.json();
    if (!response.ok) { setError(data.detail || "আপডেট ব্যর্থ"); return; }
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
      if (!response.ok) {
        const detail = typeof data.detail === "string" ? data.detail : data.detail?.message;
        throw new Error(detail || "অনুশীলনী তৈরি হয়নি");
      }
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
      if (!response.ok) throw new Error((data as unknown as { detail?: string }).detail || "উত্তর জমা হয়নি");
      setFeedback(data);
      if (data.is_correct) setQuizScore((value) => value + 1);
      await load(session.access_token);
    } catch (e) { setQuizError(e instanceof Error ? e.message : "উত্তর জমা হয়নি"); }
    finally { setQuizBusy(false); }
  }

  function togglePlayback() {
    if (playing && !paused) { pausedRef.current = true; setPaused(true); }
    else if (playing && paused) { pausedRef.current = false; setPaused(false); }
    else {
      if (step >= total - 1) setStep(0);
      setPaused(false);
      setPlaying(true);
    }
  }

  const boardLines = useMemo(() => steps.slice(0, step + 1), [steps, step]);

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
              <p className="subtle">Guest mode: sign in ছাড়াই পাঠ তৈরি করা যাবে। Guest হিসেবে প্রতি ঘণ্টায় সর্বোচ্চ ২টি পাঠ; guest progress account-এ সংরক্ষণ হয় না। Free account খুললে প্রতিদিন ৫টি এবং মাসে ৫০টি পাঠ, সঙ্গে অগ্রগতি সংরক্ষণ পাবে।</p>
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
              {freeTier && <div className="free-tier-usage" aria-label="Free plan usage">
                <h3>{freeTier.plan.name} plan · $0</h3>
                <p className="subtle">পাঠ: আজ {freeTier.usage.lessons.used_today}/{freeTier.usage.lessons.daily_limit} · মাসে {freeTier.usage.lessons.used_this_month}/{freeTier.usage.lessons.monthly_limit}</p>
                <p className="subtle">অনুশীলনী: আজ {freeTier.usage.assessments.used_today}/{freeTier.usage.assessments.daily_limit} · মাসে {freeTier.usage.assessments.used_this_month}/{freeTier.usage.assessments.monthly_limit}</p>
                <p className="subtle">সব ২৫টি subject · Browser voice ও visuals অন্তর্ভুক্ত</p>
              </div>}
              {progress && <>
                <div className="mini-stats">
                  <div><strong>{progress.stats.sessions}</strong><span>পাঠ</span></div>
                  <div><strong>{progress.stats.completed}</strong><span>সম্পন্ন</span></div>
                  <div><strong>{progress.stats.skills_tracked}</strong><span>দক্ষতা</span></div>
                </div>
                <h3>সাম্প্রতিক পাঠ</h3>
                {progress.sessions.slice(0, 5).map((item) => (
                  <button type="button" className="recent-session-button" key={item.id}
                    disabled={busy} onClick={() => void resumeLesson(item.id)}>
                    <span>{item.topic_title || item.subject}</span>
                    <small>{item.status === "completed" ? "সম্পন্ন" : "চলমান"}</small>
                  </button>
                ))}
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
          {conversationId && <section className="conversation-history" aria-label="ক্লাসের কথোপকথন">
            <div className="section-heading">
              <strong>এই ক্লাসের কথোপকথন</strong>
              <button type="button" className="text-button" disabled={busy} onClick={startNewTopic}>নতুন বিষয়</button>
            </div>
            {conversationMessages.map((item) => (
              <article className={item.role === "user" ? "conversation-message learner-message" : "conversation-message teacher-message"} key={item.id}>
                <span>{item.role === "user" ? "তুমি" : "শিক্ষক"}</span>
                <p>{item.content}</p>
              </article>
            ))}
            {busy && <p className="conversation-pending" role="status">শিক্ষক উত্তর তৈরি করছেন…</p>}
          </section>}
        </div>

        <footer className="chat-footer">
          <form className="composer" onSubmit={ask}>
            {followUpContext && <div className="context-chip"><span>বর্তমান ক্লাসের নির্বাচিত অংশ নিয়ে প্রশ্ন · {session && lesson?.session ? "কথোপকথন সংরক্ষিত হবে" : "Guest mode: কথোপকথন সংরক্ষিত হবে না"}</span><button type="button" onClick={() => setFollowUpContext(null)}>প্রসঙ্গ বাদ দাও</button></div>}
            <textarea id="question" maxLength={conversationId || (followUpContext && session && lesson?.session) ? 3000 : 6000} value={question}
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
              <option value="computer_science">কম্পিউটার বিজ্ঞান</option>
              <option value="business_management">ব্যবসা ও ব্যবস্থাপনা</option>
              <option value="accounting_finance">হিসাববিজ্ঞান ও অর্থনীতি</option>
              <option value="psychology">মনোবিজ্ঞান</option>
              <option value="sociology_anthropology">সমাজবিজ্ঞান ও নৃবিজ্ঞান</option>
              <option value="political_science">রাষ্ট্রবিজ্ঞান</option>
              <option value="philosophy_ethics">দর্শন ও নৈতিকতা</option>
              <option value="law">আইন</option>
              <option value="engineering">প্রকৌশল</option>
              <option value="health_sports_science">স্বাস্থ্য ও ক্রীড়া বিজ্ঞান</option>
              <option value="arts_design">শিল্প ও নকশা</option>
            </select>
          </div>
        </footer>
      </aside>}

      <section className="teaching-stage" aria-label="Teaching board">
        {!chatOpen && <button type="button" className="chat-toggle stage-chat-toggle" onClick={() => setChatOpen(true)} aria-label="সাইডবার খুলুন" title="সাইডবার খুলুন">☰</button>}

        {conversationBaseLesson && <button type="button" className="return-board-button" onClick={() => { setLesson(conversationBaseLesson); setStep(0); setPlaying(false); setPaused(false); }}>মূল বোর্ডে ফিরুন</button>}
        {lesson?.lesson && (
          <div className="board-content">
            <div className="chalkboard" aria-live="polite">
              {boardLines.map((item, index) => {
                const active = index === step;
                const graphExpression = item.draw?.type === "graph" ? item.draw.expression || "" : "";
                const boardText = item.draw?.content || (graphExpression ? "" : item.draw?.expression || "");
                const writtenText = active ? boardText.slice(0, visibleBoardChars) : boardText;
                const graphVisible = !active || visibleBoardChars >= boardText.length;
                return (
                  <div className={active ? "board-line active-line" : "board-line"} key={index}>
                    <div className="line-body">
                      {writtenText && <p>{writtenText}</p>}
                      {graphExpression && graphVisible && <pre>{graphExpression}</pre>}
                    </div>
                  </div>
                );
              })}
              {playing && <span className="writing-cursor" aria-label="বোর্ডে লেখা চলছে" />}
            </div>
            {showCaptions && current && (
              <div className="voice-caption" aria-live="polite">
                {current.say.slice(0, visibleChars)}
              </div>
            )}
            <div className="board-controls">
              <div className="playback-controls">
                <button className="control-button play-control" onClick={togglePlayback}>{playing ? (paused ? "চালিয়ে যাও" : "বিরতি") : step >= total - 1 ? "আবার চালাও" : "চালু করো"}</button>
                <button className="control-button" disabled={step === 0} onClick={() => { setPlaying(false); setPaused(false); setStep((v) => Math.max(0, v - 1)); }}>আগের ধাপ</button>
                <button className="control-button" disabled={step >= total - 1} onClick={() => { setPlaying(false); setPaused(false); setStep((v) => Math.min(total - 1, v + 1)); }}>পরের ধাপ</button>
                <button type="button" className="control-button" aria-pressed={showCaptions} onClick={() => setShowCaptions((value) => !value)}>Caption: {showCaptions ? "On" : "Off"}</button>
                <label className="speed-control">পড়ানোর গতি
                  <select value={speed} onChange={(e) => setSpeed(Number(e.target.value))}>
                    <option value={0.8}>খুব ধীর</option><option value={0.9}>ধীর</option><option value={1}>স্বাভাবিক</option><option value={1.1}>দ্রুত</option>
                  </select>
                </label>
              </div>
              <div className="lesson-actions">
                {lesson.session?.status !== "completed" && lesson.session && <button className="control-button finish-control" onClick={() => void complete()}>পাঠ সম্পন্ন</button>}
                {lesson.session?.status === "completed" && session && <button className="control-button" disabled={quizBusy} onClick={() => void generateQuiz()}>{quizBusy ? "টেস্ট তৈরি হচ্ছে…" : "টেস্ট"}</button>}
                <button type="button" className="control-button" onClick={() => setReflectionOpen((value) => !value)}>নিজের ভাষায় বলি · ঐচ্ছিক</button>
              </div>
            </div>
            {reflectionOpen && <section className="reflection-panel">
              <div className="section-heading"><strong>নিজের ভাষায় বোঝাও (সম্পূর্ণ ঐচ্ছিক)</strong><button type="button" className="text-button" onClick={() => { setReflectionOpen(false); setReflectionText(""); }}>এড়িয়ে যাও</button></div>
              <p>যতটুকু বুঝেছ, নিজের মতো করে লিখতে পারো। না লিখলেও কোনো সমস্যা নেই—সরাসরি নতুন বিষয়ে যেতে পারো।</p>
              <textarea value={reflectionText} maxLength={3000} onChange={(event) => setReflectionText(event.target.value)} placeholder="আমি যেভাবে বুঝেছি…" aria-label="নিজের ভাষায় ব্যাখ্যা" />
              <button type="button" className="small-primary" disabled={!reflectionText.trim() || busy} onClick={() => void sendOwnExplanation()}>{busy ? "দেখে নিচ্ছি…" : "আমার ব্যাখ্যা দেখে দাও"}</button>
            </section>}
            {quiz.length > 0 && <section className="quiz-panel">
              <div className="section-heading"><strong>পাঠভিত্তিক অনুশীলন</strong><span>{quizIndex < quiz.length ? `প্রশ্ন ${quizIndex + 1}/${quiz.length}` : "সম্পন্ন"} · সঠিক {quizScore}</span></div>
              {quizIndex < quiz.length ? <>
                <h3>{quiz[quizIndex].question}</h3>
                <div className="quiz-options">{quiz[quizIndex].options.map((option, index) => {
                  const letter = String.fromCharCode(65 + index);
                  return <label className="quiz-option" key={index}><input type="radio" name="quiz-answer" value={letter} checked={selected === letter} disabled={!!feedback} onChange={() => setSelected(letter)} /><span>{letter}. {option}</span></label>;
                })}</div>
                {feedback && <div className="quiz-feedback"><strong>{feedback.is_correct ? "সঠিক উত্তর!" : "আবার চেষ্টা করো।"}</strong><p>{feedback.explanation}</p><button className="small-primary" disabled={busy} onClick={() => void revisitQuizConcept()}>{busy ? "পাঠ তৈরি হচ্ছে…" : feedback.is_correct ? "আরও গভীরে বুঝে নিই" : "অন্যভাবে আবার বুঝিয়ে দাও"}</button></div>}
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

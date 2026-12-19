"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import React, { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { apiFetch } from "@/lib/api";
import {
  markLessonCompleted,
  readLocalLessonSteps,
  recordLessonVisit,
  toggleLessonProgress,
  useProgressSlugs,
} from "@/lib/progress";
import type {
  AccountInfo,
  ExerciseAttemptEntry,
  ExerciseCheckResponse,
  LessonGlossaryItem,
  LessonNeighbor,
  LessonNoteItem,
  LessonPayload,
} from "@/lib/types";

const MARKER_DEFS = [
  ["v", "#7c5cff"],
  ["t", "#22d3ee"],
  ["g", "#34d399"],
  ["o", "#f59e0b"],
  ["m", "#8a97b1"],
]
  .map(
    ([id, fill]) =>
      `<marker id="ah-${id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M1 1 L9 5 L1 9 z" fill="${fill}"/></marker>`
  )
  .join("");

interface LessonPlayerProps {
  lesson: LessonPayload;
  glossary: LessonGlossaryItem[];
  next: LessonNeighbor | null;
  prev: LessonNeighbor | null;
  account: AccountInfo;
  onNeedPay: () => void;
}

function readStepFromLocation(stepCount: number, fallback1Based = 1): number {
  if (stepCount <= 0) return 0;
  if (typeof window !== "undefined") {
    const raw = new URLSearchParams(window.location.search).get("step");
    if (raw) {
      const parsed = Number.parseInt(raw, 10);
      if (!Number.isNaN(parsed)) {
        return Math.max(0, Math.min(stepCount - 1, parsed - 1));
      }
    }
  }
  return Math.max(0, Math.min(stepCount - 1, fallback1Based - 1));
}

export function LessonPlayer({ lesson, glossary, next, prev, account }: LessonPlayerProps) {
  const router = useRouter();
  const doneSlugs = useProgressSlugs();
  const isLessonDone = doneSlugs.includes(lesson.slug) || (account.signed_in && !!lesson.completed && doneSlugs.length === 0);
  const [stepState, setStepState] = useState({ step: 0, max: 0 });
  const [quizState, setQuizState] = useState(
    lesson.quiz_status ?? { attempted: 0, solved: 0, total: lesson.steps.filter((s) => !!s.exercise).length }
  );
  const [isMobile, setIsMobile] = useState(false);
  const [tip, setTip] = useState<{ idx: number; el: HTMLElement } | null>(null);
  const [toast, setToast] = useState("");
  const [sideMode, setSideMode] = useState<"explain" | "ai" | "notes">("explain");
  const [copied, setCopied] = useState(false);
  const [exerciseMap, setExerciseMap] = useState<
    Record<
      number,
      {
        selectedIndex?: number;
        checking?: boolean;
        result?: ExerciseCheckResponse;
        persisted?: ExerciseAttemptEntry;
      }
    >
  >({});
  const [hintOpen, setHintOpen] = useState<Record<number, boolean>>({});
  const [mobileSvgHeight, setMobileSvgHeight] = useState<number | null>(null);
  const [noteText, setNoteText] = useState("");
  const [notes, setNotes] = useState<LessonNoteItem[]>([]);
  const [aiQuestion, setAiQuestion] = useState("");
  const [aiAnswer, setAiAnswer] = useState("");
  const [aiBusy, setAiBusy] = useState(false);

  const svgRef = useRef<HTMLDivElement>(null);
  const tipRef = useRef<HTMLDivElement>(null);
  const stepsScrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const mq = window.matchMedia("(max-width: 800px)");
    const sync = () => setIsMobile(mq.matches);
    sync();
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, []);

  useEffect(() => {
    const fallbackStep = account.signed_in
      ? lesson.last_step ?? 1
      : readLocalLessonSteps()[lesson.slug] ?? 1;
    const initial = readStepFromLocation(lesson.steps.length, fallbackStep);
    setStepState({ step: initial, max: initial });
    setQuizState(
      lesson.quiz_status ?? { attempted: 0, solved: 0, total: lesson.steps.filter((s) => !!s.exercise).length }
    );
    setTip(null);
    setAiAnswer("");
    setCopied(false);
    setHintOpen({});
    setExerciseMap({});
    if (account.signed_in) {
      apiFetch<{ notes: LessonNoteItem[] }>(`/api/v1/notes?lesson_slug=${encodeURIComponent(lesson.slug)}`)
        .then((res) => setNotes(res.notes))
        .catch(() => {});
      apiFetch<{ attempts: Record<string, ExerciseAttemptEntry> }>(
        `/api/v1/lessons/${encodeURIComponent(lesson.slug)}/exercise/attempts`
      )
        .then((res) => {
          const restored: Record<number, { selectedIndex?: number; persisted?: ExerciseAttemptEntry }> = {};
          Object.entries(res.attempts || {}).forEach(([k, entry]) => {
            const idx = Number(k);
            if (!Number.isNaN(idx)) {
              const sel = Number(entry.selected_answer);
              restored[idx] = {
                selectedIndex: Number.isNaN(sel) ? undefined : sel,
                persisted: entry,
              };
            }
          });
          setExerciseMap(restored);
        })
        .catch(() => {});
    }
  }, [lesson.slug, lesson.steps.length, lesson.last_step, lesson.quiz_status, lesson.steps, account.signed_in]);

  useEffect(() => {
    recordLessonVisit(
      {
        slug: lesson.slug,
        title: lesson.title,
        part_slug: lesson.part_slug,
        part_title: lesson.part_title,
        total_steps: lesson.steps.length,
      },
      stepState.step + 1,
      account.signed_in
    );
  }, [lesson.slug, lesson.title, lesson.part_slug, lesson.part_title, lesson.steps.length, stepState.step, account.signed_in]);

  useEffect(() => {
    const onPopState = () => {
      const target = readStepFromLocation(lesson.steps.length);
      setStepState((prevState) => ({
        step: target,
        max: Math.max(prevState.max, target),
      }));
      setTip(null);
    };
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, [lesson.steps.length]);

  const stepIndex = stepState.step;
  const activeStep = lesson.steps[stepIndex];
  const isLast = stepIndex === lesson.steps.length - 1;

  // Build tag-safe auto-linked glossary HTML (each term linked once per lesson)
  const compiledMatchers = useMemo(
    () =>
      glossary.map((g, idx) => ({
        idx,
        re: new RegExp(`(?<![\\w@])(?:${g.m})(?![\\w@])`, "gi"),
      })),
    [glossary]
  );

  const linkedSteps = useMemo(() => {
    const used = new Set<number>();
    const annotate = (htmlText: string) => {
      let inCode = false;
      return htmlText
        .split(/(<[^>]+>)/)
        .map((chunk) => {
          if (!chunk) return chunk;
          if (chunk.startsWith("<")) {
            if (/^<code[\s>]/i.test(chunk)) inCode = true;
            else if (/^<\/code>/i.test(chunk)) inCode = false;
            return chunk;
          }
          if (inCode) return chunk;
          const matches: Array<{ s: number; e: number; idx: number }> = [];
          for (const m of compiledMatchers) {
            m.re.lastIndex = 0;
            let hit: RegExpExecArray | null;
            while ((hit = m.re.exec(chunk)) !== null) {
              matches.push({ s: hit.index, e: hit.index + hit[0].length, idx: m.idx });
            }
          }
          matches.sort((a, b) => a.s - b.s || b.e - b.s - (a.e - a.s));
          let out = "";
          let cursor = 0;
          for (const hit of matches) {
            if (hit.s < cursor) continue;
            if (used.has(hit.idx)) {
              out += chunk.slice(cursor, hit.e);
              cursor = hit.e;
              continue;
            }
            used.add(hit.idx);
            out += `${chunk.slice(cursor, hit.s)}<span class="kw" data-g="${hit.idx}">${chunk.slice(hit.s, hit.e)}</span>`;
            cursor = hit.e;
          }
          return out + chunk.slice(cursor);
        })
        .join("");
    };

    return lesson.steps.map((s) => ({
      body: s.body.map(annotate),
      key: annotate(s.key),
      interview: s.interview ? annotate(s.interview) : "",
    }));
  }, [lesson.steps, compiledMatchers]);

  const useMobileSvg = isMobile && !!lesson.vbM;
  const svgMarkup = useMemo(() => {
    const layers = lesson.steps
      .slice(0, stepIndex + 1)
      .map(
        (s, i) =>
          `<g class="${i < stepIndex ? "static" : "new"}">${useMobileSvg && s.svgM ? s.svgM : s.svg}</g>`
      )
      .join("");
    const vb = useMobileSvg ? lesson.vbM : lesson.vb || "0 0 920 460";
    return `<svg viewBox="${vb}" role="img" aria-label="${lesson.title}, step ${stepIndex + 1}"><defs>${MARKER_DEFS}</defs>${layers}</svg>`;
  }, [lesson, stepIndex, useMobileSvg]);

  useLayoutEffect(() => {
    const root = svgRef.current;
    if (!root) return;
    lesson.steps.slice(0, stepIndex + 1).forEach((s) => {
      (s.hide || []).forEach((id) => {
        const el = root.querySelector<HTMLElement>(`#${id}`);
        if (el) el.style.display = "none";
      });
    });
    // Preserve custom author opacity on animated SVG primitives
    root.querySelectorAll<SVGElement>(".fade[opacity], .pop[opacity]").forEach((el) => {
      const op = el.getAttribute("opacity");
      if (op) el.style.setProperty("--o", op);
    });
    // Dynamic mobile height fitting from vbM aspect ratio
    if (useMobileSvg && lesson.vbM) {
      const parts = lesson.vbM.trim().split(/\s+/).map(Number);
      if (parts.length === 4 && parts[2] > 0 && parts[3] > 0) {
        const w = root.clientWidth || 320;
        setMobileSvgHeight(Math.round((w * parts[3]) / parts[2]));
      }
    } else {
      setMobileSvgHeight(null);
    }
  }, [svgMarkup, lesson.steps, lesson.vbM, stepIndex, useMobileSvg]);

  const chipValues = useMemo(() => {
    const acc: Record<string, { val: string; hot: boolean }> = {};
    lesson.steps.slice(0, stepIndex + 1).forEach((s, i) => {
      Object.entries(s.stats || {}).forEach(([k, v]) => {
        acc[k] = { val: v, hot: i === stepIndex };
      });
    });
    return acc;
  }, [lesson.steps, stepIndex]);

  const goStep = useCallback(
    async (target: number) => {
      setTip(null);
      setCopied(false);
      if (target >= lesson.steps.length) {
        await markLessonCompleted(lesson.slug, account.signed_in);
        if (next) {
          router.push(`/learn/${next.slug}`);
          return;
        }
        setToast("Lesson complete ✓");
        setTimeout(() => setToast(""), 2200);
        return;
      }
      const clamped = Math.max(0, target);
      if (typeof window !== "undefined") {
        const url = new URL(window.location.href);
        if (clamped > 0) url.searchParams.set("step", String(clamped + 1));
        else url.searchParams.delete("step");
        const nextHref = `${url.pathname}${url.search}${url.hash}`;
        const curHref = `${window.location.pathname}${window.location.search}${window.location.hash}`;
        if (nextHref !== curHref) {
          window.history.pushState(null, "", nextHref);
        }
      }
      setStepState((prevState) => ({
        step: clamped,
        max: Math.max(prevState.max, clamped),
      }));
    },
    [lesson.steps.length, lesson.slug, account.signed_in, next, router]
  );

  async function handleCopyCode(snippet: string) {
    try {
      await navigator.clipboard?.writeText(snippet);
      setCopied(true);
      setToast("Code copied ✓");
      setTimeout(() => {
        setCopied(false);
        setToast("");
      }, 1800);
    } catch {
      setToast("Copy unavailable in this browser");
      setTimeout(() => setToast(""), 1800);
    }
  }

  async function checkExerciseOption(selectedIdx: number) {
    setExerciseMap((prevMap) => ({
      ...prevMap,
      [stepIndex]: {
        ...prevMap[stepIndex],
        selectedIndex: selectedIdx,
        checking: true,
      },
    }));
    try {
      const res = await apiFetch<ExerciseCheckResponse>(
        `/api/v1/lessons/${encodeURIComponent(lesson.slug)}/exercise/check`,
        {
          method: "POST",
          body: JSON.stringify({ step_index: stepIndex, selected_index: selectedIdx }),
        }
      );
      setExerciseMap((prevMap) => ({
        ...prevMap,
        [stepIndex]: {
          selectedIndex: selectedIdx,
          checking: false,
          result: res,
          persisted: { selected_answer: String(selectedIdx), is_correct: res.correct },
        },
      }));
      if (res.lesson_quiz) {
        setQuizState(res.lesson_quiz);
      } else {
        setQuizState((q) => ({
          attempted: Math.max(q.attempted, 1),
          solved: res.correct ? Math.max(q.solved, 1) : q.solved,
          total: q.total,
        }));
      }
      setToast(res.correct ? "Correct! ✓" : "Not quite — review the feedback.");
      setTimeout(() => setToast(""), 2000);
    } catch (err) {
      setExerciseMap((prevMap) => ({
        ...prevMap,
        [stepIndex]: { ...prevMap[stepIndex], checking: false },
      }));
      setToast(err instanceof Error ? err.message : "Could not check answer");
      setTimeout(() => setToast(""), 2000);
    }
  }

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setTip(null);
        return;
      }
      const tag = document.activeElement?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.key === "ArrowRight" && stepIndex + 1 < lesson.steps.length) {
        goStep(stepIndex + 1);
      } else if (e.key === "ArrowLeft") {
        goStep(stepIndex - 1);
      } else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        const dest = e.key === "ArrowDown" ? next : prev;
        if (!dest) return;
        e.preventDefault();
        router.push(`/learn/${dest.slug}`);
      }
    };

    const onClick = (e: MouseEvent) => {
      const target = e.target as HTMLElement;
      const kw = target.closest?.(".kw") as HTMLElement | null;
      if (kw) {
        const idx = Number(kw.dataset.g ?? 0);
        setTip((cur) => (cur && cur.el === kw ? null : { idx, el: kw }));
      } else if (!target.closest?.("#tip")) {
        setTip(null);
      }
    };

    const onScrollOrResize = () => setTip(null);
    document.addEventListener("keydown", onKey);
    document.addEventListener("click", onClick);
    document.addEventListener("scroll", onScrollOrResize, true);
    window.addEventListener("resize", onScrollOrResize);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("click", onClick);
      document.removeEventListener("scroll", onScrollOrResize, true);
      window.removeEventListener("resize", onScrollOrResize);
    };
  }, [goStep, stepIndex, lesson.steps.length, next, prev, router]);

  useLayoutEffect(() => {
    const box = tipRef.current;
    if (!tip || !box) return;
    const rect = tip.el.getBoundingClientRect();
    const left = Math.min(Math.max(12, rect.left), window.innerWidth - box.offsetWidth - 12);
    let top = rect.bottom + 8;
    if (top + box.offsetHeight > window.innerHeight - 12) {
      top = Math.max(12, rect.top - box.offsetHeight - 8);
    }
    box.style.left = `${left}px`;
    box.style.top = `${top}px`;
    tip.el.classList.add("open");
    return () => tip.el.classList.remove("open");
  }, [tip]);

  useEffect(() => {
    const strip = stepsScrollRef.current;
    const curBtn = strip?.querySelector<HTMLElement>(".st.cur");
    if (!strip || !curBtn) return;
    const left = curBtn.offsetLeft - (strip.clientWidth - curBtn.offsetWidth) / 2;
    strip.scrollTo({ left: Math.max(0, left), behavior: "smooth" });
  }, [stepIndex]);

  async function saveNote(e: React.FormEvent) {
    e.preventDefault();
    if (!noteText.trim()) return;
    try {
      const created = await apiFetch<LessonNoteItem>("/api/v1/notes", {
        method: "POST",
        body: JSON.stringify({ lesson_slug: lesson.slug, content: noteText }),
      });
      setNotes((prevN) => [created, ...prevN]);
      setNoteText("");
    } catch {
      setToast("Sign in to save notes.");
      setTimeout(() => setToast(""), 2000);
    }
  }

  async function askAi(e: React.FormEvent) {
    e.preventDefault();
    if (!aiQuestion.trim()) return;
    setAiBusy(true);
    try {
      const res = await apiFetch<{ answer: string; provider_used: string }>("/api/v1/ai/ask", {
        method: "POST",
        body: JSON.stringify({
          question: aiQuestion,
          lesson_slug: lesson.slug,
          mode: "explain",
        }),
      });
      setAiAnswer(res.answer);
    } catch (err) {
      setAiAnswer(err instanceof Error ? err.message : "AI lookup failed");
    } finally {
      setAiBusy(false);
    }
  }

  const diffClass = lesson.difficulty === "Beginner" ? "g" : lesson.difficulty === "Intermediate" ? "m" : "a";
  const curExercise = exerciseMap[stepIndex];

  return (
    <>
      <main className="lesson-main">
        <nav
          aria-label="Lesson breadcrumb"
          style={{
            display: "flex",
            flexWrap: "wrap",
            alignItems: "center",
            gap: 6,
            fontSize: 11.5,
            color: "var(--mut)",
            marginBottom: 4,
          }}
        >
          <Link href="/curriculum" style={{ color: "var(--acc)", textDecoration: "underline" }}>
            Curriculum
          </Link>
          <span>/</span>
          <Link href={`/curriculum/${lesson.part_slug}`} style={{ color: "var(--acc)", textDecoration: "underline" }}>
            {lesson.part_title}
          </Link>
          {lesson.chapter_title && lesson.chapter_slug && (
            <>
              <span>/</span>
              <Link
                href={`/curriculum/${lesson.part_slug}/${lesson.chapter_slug}`}
                style={{ color: "var(--acc)", textDecoration: "underline" }}
              >
                {lesson.chapter_title}
              </Link>
            </>
          )}
          <span>/</span>
          <span>{lesson.title}</span>
        </nav>

        <div className="lrow">
          <div>
            <h1>{lesson.title}</h1>
            {!useMobileSvg && <p className="lsub">{lesson.sub}</p>}
          </div>
          <div className="pills">
            <button
              type="button"
              className={`pill ${isLessonDone ? "g" : ""}`}
              style={{ cursor: "pointer", fontFamily: "var(--mono)" }}
              aria-pressed={isLessonDone}
              onClick={() => {
                toggleLessonProgress(lesson.slug, account.signed_in);
                setToast(isLessonDone ? "Marked incomplete" : "Lesson completed ✓");
                setTimeout(() => setToast(""), 1600);
              }}
            >
              {isLessonDone ? "Completed ✓" : "Mark complete"}
            </button>
            {quizState.total > 0 && (
              <span className={`pill ${quizState.solved >= quizState.total ? "g" : ""}`}>
                Quiz {quizState.solved}/{quizState.total}
              </span>
            )}
            <span className="pill">{lesson.duration_minutes} min</span>
            <span className={`pill ${diffClass}`}>{lesson.difficulty}</span>
            <span className="pill v">{lesson.steps.length} steps</span>
          </div>
        </div>

        <div className="canvas">
          <div className="chips">
            {lesson.chips.map(([key, label]) => {
              const info = chipValues[key];
              return (
                <div key={key} className={`chip ${info ? "set" : ""} ${info?.hot ? "hot" : ""}`}>
                  <small>{label}</small>
                  <b>{info ? info.val : "—"}</b>
                </div>
              );
            })}
          </div>

          <div
            id="svgwrap"
            ref={svgRef}
            style={mobileSvgHeight ? { height: `${mobileSvgHeight}px`, flex: "none" } : undefined}
            dangerouslySetInnerHTML={{ __html: svgMarkup }}
          />

          {lesson.legend && !useMobileSvg && (
            <div className="legend">
              {lesson.legend.map(([color, label]) => (
                <span key={label}>
                  <i style={{ background: color }} />
                  {label}
                </span>
              ))}
            </div>
          )}
        </div>

        <div className="stepper">
          <div className="hd">
            <span>In this lesson</span>
            <span>
              Step {stepIndex + 1} of {lesson.steps.length}
            </span>
          </div>
          <div className="steps" ref={stepsScrollRef}>
            {lesson.steps.map((s, idx) => (
              <button
                key={s.name + idx}
                type="button"
                className={`st ${idx < stepIndex ? "done" : ""} ${idx === stepIndex ? "cur" : ""}`}
                onClick={() => goStep(idx)}
              >
                <i>{idx < stepIndex ? "✓" : idx + 1}</i>
                <span>{s.name}</span>
              </button>
            ))}
          </div>
        </div>
      </main>

      <section id="side">
        <div className="side-tabs" role="tablist" aria-label="Lesson panel mode">
          <button
            type="button"
            role="tab"
            aria-selected={sideMode === "explain"}
            className={`side-tab ${sideMode === "explain" ? "active" : ""}`}
            onClick={() => setSideMode("explain")}
          >
            Explain
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={sideMode === "ai"}
            className={`side-tab ${sideMode === "ai" ? "active" : ""}`}
            onClick={() => setSideMode("ai")}
          >
            AI Tutor
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={sideMode === "notes"}
            className={`side-tab ${sideMode === "notes" ? "active" : ""}`}
            onClick={() => setSideMode("notes")}
          >
            Notes {notes.length > 0 ? `(${notes.length})` : ""}
          </button>
        </div>

        {sideMode === "explain" && (
          <>
            <div className="card">
              <div className="sh">
                <span>
                  STEP {stepIndex + 1} / {lesson.steps.length}
                </span>
                <span className="stag">{activeStep.tag}</span>
              </div>
              <h2 style={{ margin: "0 0 10px", fontSize: 18, fontWeight: 800, lineHeight: 1.3 }}>{activeStep.title}</h2>

              {linkedSteps[stepIndex].body.map((pHtml, idx) => (
                <p
                  key={idx}
                  style={{ margin: "0 0 10px", fontSize: 13, lineHeight: 1.6 }}
                  dangerouslySetInnerHTML={{ __html: pHtml }}
                />
              ))}

              {activeStep.code && (
                <div className="code-block">
                  <div className="code-block-hd">
                    <span>
                      {activeStep.code.title}{" "}
                      <span style={{ color: "var(--mut)", fontWeight: 600 }}>({activeStep.code.language})</span>
                    </span>
                    <button
                      type="button"
                      className="code-copy-btn"
                      onClick={() => handleCopyCode(activeStep.code!.snippet)}
                    >
                      {copied ? "Copied ✓" : "Copy"}
                    </button>
                  </div>
                  <pre>
                    <code>{activeStep.code.snippet}</code>
                  </pre>
                </div>
              )}

              {activeStep.exercise && (
                <div className="exercise-box">
                  <div className="exercise-hd">
                    <span>Quick check</span>
                    {activeStep.exercise.hint && (
                      <button
                        type="button"
                        onClick={() => setHintOpen((h) => ({ ...h, [stepIndex]: !h[stepIndex] }))}
                        style={{
                          background: "transparent",
                          border: 0,
                          padding: 0,
                          fontSize: 10.5,
                          fontWeight: 700,
                          color: "var(--acc)",
                          cursor: "pointer",
                          fontFamily: "var(--mono)",
                        }}
                      >
                        {hintOpen[stepIndex] ? "Hide hint" : "Show hint"}
                      </button>
                    )}
                  </div>
                  <div className="exercise-prompt">{activeStep.exercise.prompt}</div>
                  {hintOpen[stepIndex] && activeStep.exercise.hint && (
                    <p style={{ margin: "0 0 8px", fontSize: 11, color: "var(--mut)" }}>Hint: {activeStep.exercise.hint}</p>
                  )}
                  <div className="ex-opts">
                    {activeStep.exercise.options.map((opt, oIdx) => {
                      const isSelected = curExercise?.selectedIndex === oIdx;
                      const isCorrect =
                        (curExercise?.result &&
                          ((curExercise.result.correct && isSelected) || curExercise.result.expected_index === oIdx)) ||
                        (!curExercise?.result && curExercise?.persisted?.is_correct && isSelected);
                      const isWrong =
                        (curExercise?.result && !curExercise.result.correct && isSelected) ||
                        (!curExercise?.result && curExercise?.persisted && !curExercise.persisted.is_correct && isSelected);
                      return (
                        <button
                          key={oIdx}
                          type="button"
                          disabled={!!curExercise?.checking}
                          className={`ex-opt ${isCorrect ? "correct" : isWrong ? "wrong" : isSelected ? "selected" : ""}`}
                          onClick={() => checkExerciseOption(oIdx)}
                        >
                          <span style={{ fontWeight: 800, color: "var(--mut)" }}>{String.fromCharCode(65 + oIdx)}.</span>
                          <span>{opt}</span>
                        </button>
                      );
                    })}
                  </div>
                  {curExercise?.result && (
                    <div className={`ex-feedback ${curExercise.result.correct ? "ok" : "bad"}`}>
                      <strong>{curExercise.result.correct ? "Correct ✓" : "Try again:"}</strong>{" "}
                      {curExercise.result.explanation}
                      {curExercise.result.saved && (
                        <span style={{ display: "block", marginTop: 4, fontSize: 10.5, color: "var(--mut)" }}>
                          Saved to your progress history
                        </span>
                      )}
                    </div>
                  )}
                  {!curExercise?.result && curExercise?.persisted && (
                    <div className={`ex-feedback ${curExercise.persisted.is_correct ? "ok" : "bad"}`}>
                      <strong>
                        {curExercise.persisted.is_correct ? "Previously solved ✓" : "Previous attempt was incorrect"}
                      </strong>{" "}
                      — click any option to re-check.
                    </div>
                  )}
                </div>
              )}

              <div className="note key">
                <small>Takeaway</small>
                <span dangerouslySetInnerHTML={{ __html: linkedSteps[stepIndex].key }} />
              </div>

              {linkedSteps[stepIndex].interview && (
                <div className="note iv">
                  <small>Interview angle</small>
                  <span dangerouslySetInnerHTML={{ __html: linkedSteps[stepIndex].interview }} />
                </div>
              )}

              <div className="lesson-nav">
                <button type="button" className="btn ghost" disabled={stepIndex === 0} onClick={() => goStep(stepIndex - 1)}>
                  ← Back
                </button>
                <button type="button" className={`btn ${isLast ? "cta" : ""}`} onClick={() => goStep(stepIndex + 1)}>
                  {isLast ? "Finish lesson →" : `Next: ${lesson.steps[stepIndex + 1].name} →`}
                </button>
                <button
                  type="button"
                  className="btn ghost"
                  disabled={stepIndex === 0}
                  title="Reset to step 1"
                  onClick={() => goStep(0)}
                >
                  Reset
                </button>
              </div>
              <div style={{ marginTop: 8, textAlign: "center", fontSize: 11, color: "var(--mut)" }}>
                ← → change step · ↑ ↓ change lesson
              </div>

              {(prev || next) && (
                <nav
                  aria-label="Previous and next lesson"
                  style={{
                    marginTop: 10,
                    paddingTop: 10,
                    borderTop: "1px dashed var(--line)",
                    display: "flex",
                    justifyContent: "space-between",
                    gap: 8,
                    flexWrap: "wrap",
                    fontSize: 11.5,
                  }}
                >
                  {prev ? (
                    <Link href={`/learn/${prev.slug}`} style={{ color: "var(--acc)" }}>
                      ← {prev.title}
                    </Link>
                  ) : (
                    <span />
                  )}
                  {next && (
                    <Link href={`/learn/${next.slug}`} style={{ color: "var(--acc)", marginLeft: "auto" }}>
                      {next.title} →
                    </Link>
                  )}
                </nav>
              )}
            </div>

            <div className="card learn">
              <h4 style={{ margin: 0, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>You&apos;ll learn</h4>
              <ul>
                {lesson.learn.map(([text, threshold], idx) => {
                  const reached = stepState.max >= threshold;
                  return (
                    <li key={idx} className={reached ? "on" : ""}>
                      <span>{text}</span>
                    </li>
                  );
                })}
              </ul>
            </div>

            {((lesson.prerequisites?.length ?? 0) > 0 ||
              (lesson.practical_applications?.length ?? 0) > 0 ||
              (lesson.common_mistakes?.length ?? 0) > 0 ||
              (lesson.related?.length ?? 0) > 0) && (
              <div className="card" style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                {lesson.prerequisites && lesson.prerequisites.length > 0 && (
                  <div>
                    <h4 style={{ margin: "0 0 6px", fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                      Prerequisites
                    </h4>
                    <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                      {lesson.prerequisites.map((pr) => (
                        <Link key={pr.slug} href={`/learn/${pr.slug}`} className="pill" style={{ fontSize: 11 }}>
                          {pr.title}
                        </Link>
                      ))}
                    </div>
                  </div>
                )}

                {lesson.practical_applications && lesson.practical_applications.length > 0 && (
                  <div>
                    <h4 style={{ margin: "0 0 4px", fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                      Practical Uses
                    </h4>
                    <ul style={{ margin: 0, paddingLeft: 16, fontSize: 11.5, color: "var(--mut)", lineHeight: 1.5 }}>
                      {lesson.practical_applications.map((item, idx) => (
                        <li key={idx}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {lesson.common_mistakes && lesson.common_mistakes.length > 0 && (
                  <div>
                    <h4 style={{ margin: "0 0 4px", fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                      Common Pitfalls
                    </h4>
                    <ul style={{ margin: 0, paddingLeft: 16, fontSize: 11.5, color: "var(--mut)", lineHeight: 1.5 }}>
                      {lesson.common_mistakes.map((item, idx) => (
                        <li key={idx}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {lesson.related && lesson.related.length > 0 && (
                  <div>
                    <h4 style={{ margin: "0 0 6px", fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                      Related Lessons
                    </h4>
                    <div style={{ display: "flex", flexDirection: "column", gap: 4, fontSize: 12 }}>
                      {lesson.related.map((rl) => (
                        <Link key={rl.slug} href={`/learn/${rl.slug}`} style={{ color: "var(--acc)" }}>
                          → {rl.title}
                        </Link>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </>
        )}

        {sideMode === "ai" && (
          <div className="card">
            <h4 style={{ margin: "0 0 8px", fontSize: 12, textTransform: "uppercase", letterSpacing: "0.06em" }}>
              AI Tutor — Step {stepIndex + 1}: {activeStep.name}
            </h4>
            <p style={{ margin: "0 0 10px", fontSize: 12, color: "var(--mut)", lineHeight: 1.5 }}>
              Ask follow-up questions grounded in this lesson&apos;s concepts and glossary.
            </p>
            <form onSubmit={askAi} style={{ display: "flex", gap: 6 }}>
              <input
                type="text"
                placeholder="Ask AI about this step..."
                value={aiQuestion}
                onChange={(e) => setAiQuestion(e.target.value)}
                style={{
                  flex: 1,
                  padding: "7px 9px",
                  borderRadius: 8,
                  border: "1.5px solid var(--ink)",
                  background: "var(--panel2)",
                  fontSize: 12,
                  fontFamily: "var(--mono)",
                }}
              />
              <button type="submit" className="btn small" disabled={aiBusy}>
                {aiBusy ? "..." : "Ask"}
              </button>
            </form>
            {aiAnswer && (
              <div
                style={{
                  marginTop: 10,
                  padding: 10,
                  borderRadius: 8,
                  background: "var(--panel2)",
                  border: "1px solid var(--line)",
                  fontSize: 12,
                  lineHeight: 1.5,
                  whiteSpace: "pre-wrap",
                }}
              >
                {aiAnswer}
              </div>
            )}
            <div style={{ marginTop: 12, fontSize: 11, color: "var(--mut)" }}>
              Need multi-turn problem solving?{" "}
              <Link href="/ai-tutor" style={{ color: "var(--acc)", textDecoration: "underline" }}>
                Open full AI Tutor →
              </Link>
            </div>
          </div>
        )}

        {sideMode === "notes" && (
          <div className="card">
            <h4 style={{ margin: "0 0 8px", fontSize: 12, textTransform: "uppercase", letterSpacing: "0.06em" }}>
              Lesson Study Notes
            </h4>
            {account.signed_in ? (
              <form onSubmit={saveNote} style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                <textarea
                  rows={3}
                  placeholder="Save a note for this lesson..."
                  value={noteText}
                  onChange={(e) => setNoteText(e.target.value)}
                  style={{
                    padding: 8,
                    borderRadius: 8,
                    border: "1.5px solid var(--ink)",
                    background: "var(--panel2)",
                    fontSize: 12,
                    fontFamily: "var(--mono)",
                  }}
                />
                <button type="submit" className="btn small">
                  Save note
                </button>
              </form>
            ) : (
              <div style={{ fontSize: 12, color: "var(--mut)", lineHeight: 1.5 }}>
                Sign in with a free or demo account to persist study notes for {lesson.title}.
              </div>
            )}

            <div style={{ marginTop: 12, display: "flex", flexDirection: "column", gap: 8 }}>
              {notes.map((n) => (
                <div key={n.id} style={{ padding: 9, borderRadius: 8, background: "var(--panel2)", border: "1px solid var(--line)", fontSize: 11.5 }}>
                  {n.content}
                </div>
              ))}
              {account.signed_in && notes.length === 0 && (
                <div style={{ fontSize: 11, color: "var(--mut)" }}>No notes saved for this lesson yet.</div>
              )}
            </div>
          </div>
        )}
      </section>

      <div id="tip" ref={tipRef} className={`tip ${tip ? "show" : ""}`} role="dialog" aria-live="polite">
        <button type="button" className="x" aria-label="Close" onClick={() => setTip(null)}>
          ×
        </button>
        {tip && glossary[tip.idx] && (
          <>
            <h5>{glossary[tip.idx].t}</h5>
            <p style={{ margin: 0, lineHeight: 1.5 }}>{glossary[tip.idx].d}</p>
            <Link
              href={`/glossary/${glossary[tip.idx].t[0].match(/[0-9]/) ? "0-9" : glossary[tip.idx].t[0].toLowerCase()}#${glossary[tip.idx].slug}`}
              style={{ display: "inline-block", marginTop: 8, fontSize: 11, color: "var(--acc)", textDecoration: "underline" }}
            >
              Open in Glossary →
            </Link>
          </>
        )}
      </div>

      <div className={`toast ${toast ? "show" : ""}`}>{toast}</div>
    </>
  );
}

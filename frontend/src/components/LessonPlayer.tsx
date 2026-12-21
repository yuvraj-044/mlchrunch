"use client";

import { useRouter } from "next/navigation";
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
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
import { CodeBlock } from "./lesson/CodeBlock";
import { DiagramStage } from "./lesson/DiagramStage";
import { ExerciseCard, type ExerciseStepState } from "./lesson/ExerciseCard";
import { GlossaryPopover } from "./lesson/GlossaryPopover";
import { LessonAiPanel } from "./lesson/LessonAiPanel";
import { LessonHeader } from "./lesson/LessonHeader";
import { LessonNavigationFooter } from "./lesson/LessonNavigationFooter";
import { LessonNotesPanel } from "./lesson/LessonNotesPanel";
import { LessonStepper } from "./lesson/LessonStepper";
import { LessonSummary } from "./lesson/LessonSummary";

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
  const isLessonDone =
    doneSlugs.includes(lesson.slug) || (account.signed_in && !!lesson.completed && doneSlugs.length === 0);

  const [stepState, setStepState] = useState({ step: 0, max: 0 });
  const [quizState, setQuizState] = useState(
    lesson.quiz_status ?? {
      attempted: 0,
      solved: 0,
      total: lesson.steps.filter((s) => !!s.exercise).length,
    }
  );
  const [isMobile, setIsMobile] = useState(false);
  const [tip, setTip] = useState<{ idx: number; el: HTMLElement } | null>(null);
  const [toast, setToast] = useState("");
  const [sideMode, setSideMode] = useState<"explain" | "ai" | "notes">("explain");
  const [exerciseMap, setExerciseMap] = useState<Record<number, ExerciseStepState>>({});
  const [notes, setNotes] = useState<LessonNoteItem[]>([]);
  const toastTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    if (toastTimerRef.current) clearTimeout(toastTimerRef.current);
    toastTimerRef.current = setTimeout(() => setToast(""), 2000);
  }, []);

  useEffect(() => {
    return () => {
      if (toastTimerRef.current) clearTimeout(toastTimerRef.current);
    };
  }, []);

  useEffect(() => {
    const mq = window.matchMedia("(max-width: 800px)");
    const sync = () => setIsMobile(mq.matches);
    sync();
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, []);

  // Hydrate initial step, quiz stats, notes, and persisted exercise attempts per lesson
  useEffect(() => {
    const fallbackStep = account.signed_in
      ? lesson.last_step ?? 1
      : readLocalLessonSteps()[lesson.slug] ?? 1;
    const initial = readStepFromLocation(lesson.steps.length, fallbackStep);
    setStepState({ step: initial, max: initial });
    setQuizState(
      lesson.quiz_status ?? {
        attempted: 0,
        solved: 0,
        total: lesson.steps.filter((s) => !!s.exercise).length,
      }
    );
    setTip(null);
    setExerciseMap({});

    if (account.signed_in) {
      apiFetch<{ notes: LessonNoteItem[] }>(`/api/v1/notes?lesson_slug=${encodeURIComponent(lesson.slug)}`)
        .then((res) => setNotes(res.notes))
        .catch(() => {});
      apiFetch<{ attempts: Record<string, ExerciseAttemptEntry> }>(
        `/api/v1/lessons/${encodeURIComponent(lesson.slug)}/exercise/attempts`
      )
        .then((res) => {
          const restored: Record<number, ExerciseStepState> = {};
          Object.entries(res.attempts || {}).forEach(([k, entry]) => {
            const idx = Number(k);
            if (!Number.isNaN(idx)) {
              const sel = Number(entry.selected_answer);
              restored[idx] = {
                selectedIndex: Number.isNaN(sel) ? undefined : sel,
                textAnswer: entry.selected_answer,
                persisted: entry,
              };
            }
          });
          setExerciseMap(restored);
        })
        .catch(() => {});
    }
  }, [lesson.slug, lesson.steps.length, lesson.last_step, lesson.quiz_status, lesson.steps, account.signed_in]);

  // Persist last visited lesson & step cleanly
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
  }, [
    lesson.slug,
    lesson.title,
    lesson.part_slug,
    lesson.part_title,
    lesson.steps.length,
    stepState.step,
    account.signed_in,
  ]);

  // Browser Back / Forward step synchronization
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

  // Tag-safe glossary auto-linking (each term linked once per lesson)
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
    const linkText = (html: string): string => {
      if (!html) return html;
      return html
        .split(/(<[^>]+>)/g)
        .map((chunk) => {
          if (chunk.startsWith("<")) return chunk;
          let out = chunk;
          for (const { idx, re } of compiledMatchers) {
            if (used.has(idx)) continue;
            re.lastIndex = 0;
            if (re.test(out)) {
              used.add(idx);
              re.lastIndex = 0;
              out = out.replace(re, (match) => `<span class="kw" data-g="${idx}">${match}</span>`);
            }
          }
          return out;
        })
        .join("");
    };
    return lesson.steps.map((s) => ({
      body: s.body.map(linkText),
      key: linkText(s.key),
      interview: s.interview ? linkText(s.interview) : undefined,
    }));
  }, [lesson.steps, compiledMatchers]);

  const goStep = useCallback(
    async (target: number) => {
      setTip(null);
      if (target >= lesson.steps.length) {
        await markLessonCompleted(lesson.slug, account.signed_in);
        if (next) {
          router.push(`/learn/${next.slug}`);
          return;
        }
        showToast("Lesson complete ✓");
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
    [lesson.steps.length, lesson.slug, account.signed_in, next, router, showToast]
  );

  async function submitExercise(payload: { selectedIndex?: number; textAnswer?: string }) {
    setExerciseMap((prevMap) => ({
      ...prevMap,
      [stepIndex]: {
        ...prevMap[stepIndex],
        selectedIndex: payload.selectedIndex,
        textAnswer: payload.textAnswer,
        checking: true,
      },
    }));
    try {
      const res = await apiFetch<ExerciseCheckResponse>(
        `/api/v1/lessons/${encodeURIComponent(lesson.slug)}/exercise/check`,
        {
          method: "POST",
          body: JSON.stringify({
            step_index: stepIndex,
            selected_index: payload.selectedIndex,
            text_answer: payload.textAnswer,
          }),
        }
      );
      const savedVal =
        payload.selectedIndex !== undefined ? String(payload.selectedIndex) : payload.textAnswer || "";
      setExerciseMap((prevMap) => ({
        ...prevMap,
        [stepIndex]: {
          selectedIndex: payload.selectedIndex,
          textAnswer: payload.textAnswer,
          checking: false,
          result: res,
          persisted: { selected_answer: savedVal, is_correct: res.correct },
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
      showToast(res.correct ? "Correct! ✓" : "Not quite — review the feedback.");
    } catch (err) {
      setExerciseMap((prevMap) => ({
        ...prevMap,
        [stepIndex]: { ...prevMap[stepIndex], checking: false },
      }));
      showToast(err instanceof Error ? err.message : "Could not check answer");
    }
  }

  // Keyboard shortcuts & glossary click delegation
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setTip(null);
        return;
      }
      const tag = document.activeElement?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.key === "ArrowRight" && stepIndex + 1 < lesson.steps.length) {
        void goStep(stepIndex + 1);
      } else if (e.key === "ArrowLeft") {
        void goStep(stepIndex - 1);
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

  return (
    <>
      <main className="lesson-main">
        <LessonHeader
          lesson={lesson}
          isMobile={isMobile}
          isLessonDone={isLessonDone}
          quizSolved={quizState.solved}
          quizTotal={quizState.total}
          onToggleComplete={() => {
            toggleLessonProgress(lesson.slug, account.signed_in);
            showToast(isLessonDone ? "Marked incomplete" : "Lesson completed ✓");
          }}
        />

        <DiagramStage lesson={lesson} stepIndex={stepIndex} isMobile={isMobile} />

        <LessonStepper
          steps={lesson.steps}
          stepIndex={stepIndex}
          onSelectStep={(idx) => void goStep(idx)}
        />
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
              <h2 style={{ margin: "0 0 10px", fontSize: 18, fontWeight: 800, lineHeight: 1.3 }}>
                {activeStep.title}
              </h2>

              <div style={{ display: "flex", flexDirection: "column", gap: 10, fontSize: 12.5, lineHeight: 1.6 }}>
                {linkedSteps[stepIndex].body.map((html, idx) => (
                  <p key={idx} style={{ margin: 0 }} dangerouslySetInnerHTML={{ __html: html }} />
                ))}
              </div>

              {activeStep.code && <CodeBlock code={activeStep.code} onToast={showToast} />}

              {activeStep.exercise && (
                <ExerciseCard
                  key={`${lesson.slug}-${stepIndex}`}
                  exercise={activeStep.exercise}
                  state={exerciseMap[stepIndex]}
                  onCheckMcq={(selectedIndex) => void submitExercise({ selectedIndex })}
                  onCheckText={(textAnswer) => void submitExercise({ textAnswer })}
                />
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
                <button
                  type="button"
                  className="btn ghost"
                  disabled={stepIndex === 0}
                  onClick={() => void goStep(stepIndex - 1)}
                >
                  ← Back
                </button>
                <button
                  type="button"
                  className={`btn ${isLast ? "cta" : ""}`}
                  onClick={() => void goStep(stepIndex + 1)}
                >
                  {isLast ? "Finish lesson →" : `Next: ${lesson.steps[stepIndex + 1].name} →`}
                </button>
                <button
                  type="button"
                  className="btn ghost"
                  disabled={stepIndex === 0}
                  title="Reset to step 1"
                  onClick={() => void goStep(0)}
                >
                  Reset
                </button>
              </div>
              <div style={{ marginTop: 8, textAlign: "center", fontSize: 11, color: "var(--mut)" }}>
                ← → change step · ↑ ↓ change lesson
              </div>
            </div>

            <LessonNavigationFooter
              prev={prev}
              next={next}
              partSlug={lesson.part_slug}
              partTitle={lesson.part_title}
            />

            <LessonSummary lesson={lesson} maxStepReached={stepState.max} />
          </>
        )}

        {sideMode === "ai" && (
          <LessonAiPanel
            lessonSlug={lesson.slug}
            stepNumber={stepIndex + 1}
            stepName={activeStep.name}
          />
        )}

        {sideMode === "notes" && (
          <LessonNotesPanel
            lessonSlug={lesson.slug}
            lessonTitle={lesson.title}
            signedIn={account.signed_in}
            notes={notes}
            onNoteCreated={(created) => setNotes((prevN) => [created, ...prevN])}
            onToast={showToast}
          />
        )}
      </section>

      <GlossaryPopover tip={tip} glossary={glossary} onClose={() => setTip(null)} />
      <div className={`toast ${toast ? "show" : ""}`}>{toast}</div>
    </>
  );
}

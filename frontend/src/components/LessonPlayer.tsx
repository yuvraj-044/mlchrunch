"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import React, { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { apiFetch } from "@/lib/api";
import { markLessonCompleted } from "@/lib/progress";
import type { AccountInfo, LessonGlossaryItem, LessonNeighbor, LessonNoteItem, LessonPayload } from "@/lib/types";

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

export function LessonPlayer({ lesson, glossary, next, prev, account, onNeedPay }: LessonPlayerProps) {
  const router = useRouter();
  const [stepState, setStepState] = useState({ step: 0, max: 0 });
  const [isMobile, setIsMobile] = useState(false);
  const [tip, setTip] = useState<{ idx: number; el: HTMLElement } | null>(null);
  const [toast, setToast] = useState("");
  const [noteOpen, setNoteOpen] = useState(false);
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
    setStepState({ step: 0, max: 0 });
    setTip(null);
    setAiAnswer("");
    if (account.signed_in) {
      apiFetch<{ notes: LessonNoteItem[] }>(`/api/v1/notes?lesson_slug=${encodeURIComponent(lesson.slug)}`)
        .then((res) => setNotes(res.notes))
        .catch(() => {});
    }
  }, [lesson.slug, account.signed_in]);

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
    const annotate = (htmlText: string) =>
      htmlText
        .split(/(<[^>]+>)/)
        .map((chunk) => {
          if (!chunk || chunk.startsWith("<")) return chunk;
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
  }, [svgMarkup, lesson.steps, stepIndex]);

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
    (target: number) => {
      setTip(null);
      if (target >= lesson.steps.length) {
        markLessonCompleted(lesson.slug, account.signed_in);
        if (next) {
          if (next.locked) {
            onNeedPay();
          } else {
            router.push(`/learn/${next.slug}`);
          }
          return;
        }
        setToast("Lesson complete.");
        setTimeout(() => setToast(""), 2200);
        return;
      }
      const clamped = Math.max(0, target);
      setStepState((prevState) => ({
        step: clamped,
        max: Math.max(prevState.max, clamped),
      }));
    },
    [lesson.steps.length, lesson.slug, account.signed_in, next, onNeedPay, router]
  );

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
        if (dest.locked) onNeedPay();
        else router.push(`/learn/${dest.slug}`);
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
  }, [goStep, stepIndex, lesson.steps.length, next, prev, onNeedPay, router]);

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

  return (
    <>
      <main className="lesson-main">
        <div className="lrow">
          <h1>{lesson.title}</h1>
          <div className="pills">
            <span className="pill">{lesson.duration_minutes} min</span>
            <span className={`pill ${diffClass}`}>{lesson.difficulty}</span>
            <span className="pill v">{lesson.steps.length} steps</span>
          </div>
        </div>
        {!useMobileSvg && <p style={{ margin: 0, fontSize: 12, color: "var(--mut)" }}>{lesson.sub}</p>}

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

          <div id="svgwrap" ref={svgRef} dangerouslySetInnerHTML={{ __html: svgMarkup }} />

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
        <div className="card">
          <div className="sh">
            <span>
              STEP {stepIndex + 1} / {lesson.steps.length}
            </span>
            <span className="stag">{activeStep.tag}</span>
          </div>
          <h2 style={{ margin: "0 0 10px", fontSize: 18, fontWeight: 800 }}>{activeStep.title}</h2>

          {linkedSteps[stepIndex].body.map((pHtml, idx) => (
            <p
              key={idx}
              style={{ margin: "0 0 10px", fontSize: 13, lineHeight: 1.6 }}
              dangerouslySetInnerHTML={{ __html: pHtml }}
            />
          ))}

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

          <div style={{ display: "grid", gridTemplateColumns: "auto 1fr", gap: 10, marginTop: 14 }}>
            <button type="button" className="btn ghost" disabled={stepIndex === 0} onClick={() => goStep(stepIndex - 1)}>
              ← Back
            </button>
            <button type="button" className="btn" onClick={() => goStep(stepIndex + 1)}>
              {isLast ? "Finish lesson →" : `Next: ${lesson.steps[stepIndex + 1].name} →`}
            </button>
          </div>
          <div style={{ marginTop: 8, textAlign: "center", fontSize: 11, color: "var(--mut)" }}>
            ← → change step · ↑ ↓ change lesson
          </div>
        </div>

        <div className="card learn">
          <h4 style={{ margin: 0, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>You&apos;ll learn</h4>
          <ul>
            {lesson.learn.map(([text, threshold], idx) => {
              const reached = stepState.max >= threshold;
              return (
                <li key={idx} className={reached ? "on" : ""}>
                  <span>{reached ? "☑" : "☐"}</span>
                  <span>{text}</span>
                </li>
              );
            })}
          </ul>
        </div>

        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h4 style={{ margin: 0, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
              AI Tutor &amp; Study Notes
            </h4>
            <button type="button" className="btn ghost small" onClick={() => setNoteOpen((v) => !v)}>
              {noteOpen ? "Hide" : "Open"}
            </button>
          </div>

          {noteOpen && (
            <div style={{ marginTop: 12, display: "flex", flexDirection: "column", gap: 12 }}>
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
                    border: "1px solid var(--ink)",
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
                <div style={{ padding: 10, borderRadius: 8, background: "var(--panel2)", border: "1px solid var(--line)", fontSize: 11, whiteSpace: "pre-wrap" }}>
                  {aiAnswer}
                </div>
              )}

              {account.signed_in ? (
                <form onSubmit={saveNote} style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                  <textarea
                    rows={2}
                    placeholder="Save a note for this lesson..."
                    value={noteText}
                    onChange={(e) => setNoteText(e.target.value)}
                    style={{
                      padding: 8,
                      borderRadius: 8,
                      border: "1px solid var(--ink)",
                      background: "var(--panel2)",
                      fontSize: 12,
                      fontFamily: "var(--mono)",
                    }}
                  />
                  <button type="submit" className="btn ghost small">
                    Save note
                  </button>
                </form>
              ) : (
                <div style={{ fontSize: 11, color: "var(--mut)" }}>
                  Sign in to save persistent notes, or open <Link href="/ai-tutor" style={{ color: "var(--acc)", textDecoration: "underline" }}>AI Tutor</Link>.
                </div>
              )}

              {notes.map((n) => (
                <div key={n.id} style={{ padding: 8, borderRadius: 8, background: "var(--panel2)", fontSize: 11 }}>
                  {n.content}
                </div>
              ))}
            </div>
          )}
        </div>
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

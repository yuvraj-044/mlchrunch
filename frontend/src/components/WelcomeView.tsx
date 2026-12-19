"use client";

import Link from "next/link";
import React from "react";
import { useLastVisited, useProgressSlugs, useQuizSummary } from "@/lib/progress";
import type { AccountInfo, CurriculumItem, CurriculumPart, LearningProgressState } from "@/lib/types";
import { ALL_FAQS } from "./FaqModal";

const GETTING_AROUND: Array<[string, string]> = [
  ["Pick a lesson", "The course tree on the left lists every part and lesson. Click a lesson to open it."],
  ["Walk through the steps", "Each lesson is 9–10 short steps. Use Next and Back, arrow keys, or click any step in the bar."],
  ["Watch the diagram", "The animated SVG builds cumulatively as you step forward and updates live stat chips."],
  ["Read the explanation", "Every step gives plain-English intuition, a Takeaway, code examples, and knowledge-check quizzes."],
  ["Tap highlighted terms", "Dotted-underlined words are glossary terms. Click one for an instant definition."],
  ["Use Workspaces & AI Tutor", "Save lesson notes, upload CSV datasets for profiling, and practice with the AI Study Tutor."],
];

export function WelcomeView({
  parts,
  items,
  totalLessons,
  account,
  serverProgress,
}: {
  parts: CurriculumPart[];
  items: CurriculumItem[];
  totalLessons: number;
  account: AccountInfo;
  serverProgress?: LearningProgressState;
}) {
  const localDone = useProgressSlugs();
  const localLastVisited = useLastVisited();
  const localQuiz = useQuizSummary();

  // Strictly match authenticated DB state when signed in; otherwise use active guest storage
  const doneSlugs = account.signed_in && localDone.length === 0 && serverProgress ? serverProgress.done : localDone;
  const doneSet = new Set(doneSlugs);
  const lastVisited = localLastVisited || (account.signed_in ? serverProgress?.last_visited ?? null : null);
  const quizSummary = localQuiz || (account.signed_in ? serverProgress?.quiz_summary ?? null : null);

  const countable = items.filter((l) => l.slug !== "welcome");
  const nextUncompleted =
    countable.find((l) => !doneSet.has(l.slug) && !l.locked) ||
    items.find((l) => l.slug === "how-netflix-picks-your-next-show");

  const resumeItem = lastVisited ? items.find((i) => i.slug === lastVisited.slug) : undefined;
  const canResumeLast = !!(lastVisited && resumeItem && !resumeItem.locked);

  const startHref = canResumeLast
    ? `/learn/${lastVisited!.slug}${lastVisited!.step > 1 ? `?step=${lastVisited!.step}` : ""}`
    : nextUncompleted
      ? `/learn/${nextUncompleted.slug}`
      : "/learn/how-netflix-picks-your-next-show";

  const ctaLabel = canResumeLast
    ? `Resume: ${lastVisited!.title} (Step ${lastVisited!.step}) →`
    : doneSlugs.length > 0 && nextUncompleted
      ? `Continue with ${nextUncompleted.short_title} →`
      : "Get Started →";

  const mainParts = parts.filter((p) => p.part_slug !== "intro");
  const completedCount = countable.filter((l) => doneSet.has(l.slug)).length;
  const overallPct = totalLessons > 0 ? Math.round((completedCount / totalLessons) * 100) : 0;
  const topFaqs = ALL_FAQS.slice(0, 6);

  return (
    <>
      <main className="main-scroll">
        <div className="welcome-card">
          <h1 style={{ margin: "0 0 10px", fontSize: 28, fontWeight: 800, letterSpacing: "-0.02em" }}>
            Every AI/ML concept in five minutes or less.
          </h1>
          <p style={{ margin: "0 0 24px", fontSize: 13, color: "var(--mut)", lineHeight: 1.65 }}>
            Byte-sized, animated lessons taking you from machine learning foundations to transformers, CUDA kernels, and ML system design—paired with workspaces, dataset profiling, and an AI interview tutor.
          </p>

          <h2 style={{ fontSize: 12, textTransform: "uppercase", letterSpacing: "0.08em", color: "var(--mut)", marginBottom: 12 }}>
            Getting around
          </h2>
          <ol style={{ listStyle: "none", padding: 0, margin: "0 0 26px", display: "flex", flexDirection: "column", gap: 12 }}>
            {GETTING_AROUND.map(([title, desc], idx) => (
              <li key={title} style={{ display: "flex", gap: 12, alignItems: "flex-start" }}>
                <span
                  style={{
                    width: 26,
                    height: 26,
                    flexShrink: 0,
                    borderRadius: 8,
                    border: "1.5px solid var(--ink)",
                    background: "var(--green)",
                    display: "inline-flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontSize: 12,
                    fontWeight: 800,
                  }}
                >
                  {idx + 1}
                </span>
                <div>
                  <div style={{ fontWeight: 700, fontSize: 13 }}>{title}</div>
                  <div style={{ fontSize: 12, color: "var(--mut)", marginTop: 2, lineHeight: 1.5 }}>{desc}</div>
                </div>
              </li>
            ))}
          </ol>

          <h2 style={{ fontSize: 12, textTransform: "uppercase", letterSpacing: "0.08em", color: "var(--mut)", marginBottom: 12 }}>
            Common questions
          </h2>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {topFaqs.map(([q, a]) => (
              <details
                key={q}
                style={{
                  border: "1.5px solid var(--ink)",
                  borderRadius: 10,
                  padding: "10px 14px",
                  background: "var(--panel2)",
                }}
              >
                <summary style={{ cursor: "pointer", fontWeight: 700, fontSize: 13 }}>{q}</summary>
                <p style={{ margin: "8px 0 0", fontSize: 12, color: "var(--mut)", lineHeight: 1.55 }}>{a}</p>
              </details>
            ))}
          </div>
        </div>
      </main>

      <aside className="wpanel" aria-label="About the course">
        <Link href={startHref} className="btn" style={{ width: "100%", padding: "12px 16px", fontSize: 14 }}>
          {ctaLabel}
        </Link>

        <section className="card" aria-label="Your learning progress">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 6 }}>
            <h4 style={{ margin: 0, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
              Your Progress
            </h4>
            <span style={{ fontSize: 11.5, fontWeight: 800 }}>
              {completedCount}/{totalLessons} ({overallPct}%)
            </span>
          </div>
          <div
            style={{
              height: 8,
              borderRadius: 999,
              background: "var(--panel2)",
              border: "1px solid var(--line)",
              overflow: "hidden",
              marginBottom: 8,
            }}
          >
            <div style={{ height: "100%", width: `${overallPct}%`, background: "var(--ok)" }} />
          </div>
          {canResumeLast && (
            <div style={{ fontSize: 11.5, color: "var(--mut)", marginBottom: 6, lineHeight: 1.45 }}>
              Last visited:{" "}
              <Link href={startHref} style={{ color: "var(--acc)", fontWeight: 700 }}>
                {lastVisited!.title}
              </Link>{" "}
              (Step {lastVisited!.step}
              {lastVisited!.total_steps ? ` of ${lastVisited!.total_steps}` : ""})
            </div>
          )}
          {quizSummary && (
            <div style={{ fontSize: 11, color: "var(--mut)" }}>
              Quizzes solved: <b>{quizSummary.solved_count}</b> / {quizSummary.total_exercises}
              {quizSummary.attempted_count > 0 ? ` (${quizSummary.attempted_count} attempted)` : ""}
            </div>
          )}
        </section>

        <section className="card">
          <h4 style={{ margin: "0 0 10px", fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
            At a glance
          </h4>
          <div className="wglance">
            <div>
              <b>{totalLessons}</b>
              <small>lessons</small>
            </div>
            <div>
              <b>{mainParts.length}</b>
              <small>parts</small>
            </div>
            <div>
              <b>5 min</b>
              <small>or less each</small>
            </div>
            <div>
              <b>Free</b>
              <small>Intro &amp; Regression</small>
            </div>
          </div>
        </section>

        <section className="card">
          <h4 style={{ margin: "0 0 10px", fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
            Topics &amp; progress
          </h4>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
            {parts.map((p, i) => {
              const partCountable = p.lessons.filter((l) => l.slug !== "welcome");
              const partDone = partCountable.filter((l) => doneSet.has(l.slug)).length;
              return (
                <Link key={p.part_slug} href={`/curriculum/${p.part_slug}`} className="pill" style={{ fontSize: 11 }}>
                  <span>{i === 0 ? "00" : String(i).padStart(2, "0")}</span>
                  <span>{p.part_title.replace(/^Part \d+: /, "")}</span>
                  <span style={{ color: partDone > 0 ? "var(--ok)" : "var(--mut)", fontWeight: 700 }}>
                    {partDone}/{partCountable.length}
                  </span>
                </Link>
              );
            })}
          </div>
        </section>
      </aside>
    </>
  );
}

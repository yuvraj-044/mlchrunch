"use client";

import Link from "next/link";
import React from "react";
import { useProgressSlugs } from "@/lib/progress";
import type { CurriculumItem, CurriculumPart } from "@/lib/types";
import { ALL_FAQS } from "./FaqModal";

const GETTING_AROUND: Array<[string, string]> = [
  ["Pick a lesson", "The course tree on the left lists every part and lesson. Click a lesson to open it."],
  ["Walk through the steps", "Each lesson is 6 short steps. Use Next and Back, arrow keys, or click any step in the bar."],
  ["Watch the diagram", "The animated SVG builds cumulatively as you step forward and updates live stat chips."],
  ["Read the explanation", "Every step gives plain-English intuition, a Takeaway, and an Interview angle."],
  ["Tap highlighted terms", "Dotted-underlined words are glossary terms. Click one for an instant definition."],
  ["Use Workspaces & AI Tutor", "Save lesson notes, upload CSV datasets for profiling, and practice with the AI Study Tutor."],
];

export function WelcomeView({
  parts,
  items,
  totalLessons,
}: {
  parts: CurriculumPart[];
  items: CurriculumItem[];
  totalLessons: number;
}) {
  const doneSlugs = useProgressSlugs();
  const nextLesson =
    doneSlugs.length > 0
      ? items.find((l) => l.slug !== "welcome" && !doneSlugs.includes(l.slug) && !l.locked) ||
        items.find((l) => l.slug === "how-netflix-picks-your-next-show")
      : items.find((l) => l.slug === "how-netflix-picks-your-next-show");

  const startHref = nextLesson ? `/learn/${nextLesson.slug}` : "/learn/how-netflix-picks-your-next-show";
  const ctaLabel =
    doneSlugs.length > 0 && nextLesson ? `Continue with ${nextLesson.short_title} →` : "Get Started →";

  const mainParts = parts.filter((p) => p.part_slug !== "intro");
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
            The lesson screen
          </h4>
          <svg viewBox="0 0 300 180" role="img" aria-label="Schematic of the 6 lesson workspace regions" style={{ width: "100%", display: "block" }}>
            <rect x="1" y="1" width="298" height="178" rx="9" fill="var(--panel2)" stroke="var(--ink)" strokeWidth="1.5" />
            <rect x="8" y="8" width="54" height="164" rx="6" fill="var(--panel)" stroke="var(--ink)" strokeWidth="1.5" />
            <rect x="14" y="24" width="42" height="12" rx="3" fill="var(--green)" stroke="var(--ink)" strokeWidth="1" />
            <rect x="68" y="8" width="136" height="118" rx="6" fill="var(--panel)" stroke="var(--ink)" strokeWidth="1.5" />
            <circle cx="108" cy="56" r="14" fill="var(--i-vio1)" stroke="var(--ink)" strokeWidth="1.5" />
            <rect x="150" y="42" width="36" height="28" rx="5" fill="var(--i-org1)" stroke="var(--ink)" strokeWidth="1.5" />
            <line x1="122" y1="56" x2="150" y2="56" stroke="var(--ink)" strokeWidth="1.5" strokeDasharray="3 3" />
            <rect x="68" y="132" width="136" height="40" rx="6" fill="var(--panel)" stroke="var(--ink)" strokeWidth="1.5" />
            <rect x="210" y="8" width="82" height="96" rx="6" fill="var(--panel)" stroke="var(--ink)" strokeWidth="1.5" />
            <rect x="210" y="110" width="82" height="62" rx="6" fill="var(--panel)" stroke="var(--ink)" strokeWidth="1.5" />
          </svg>
          <p style={{ margin: "8px 0 0", fontSize: 11, color: "var(--mut)" }}>
            Course tree, animated stage, step bar, explanation, glossary popovers, and notes.
          </p>
        </section>

        <section className="card">
          <h4 style={{ margin: "0 0 10px", fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
            What is inside
          </h4>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
            {mainParts.map((p, i) => (
              <Link key={p.part_slug} href={`/curriculum/${p.part_slug}`} className="pill" style={{ fontSize: 11 }}>
                <span>{i + 1}</span>
                <span>{p.part_title.replace(/^Part \d+: /, "")}</span>
              </Link>
            ))}
          </div>
        </section>
      </aside>
    </>
  );
}

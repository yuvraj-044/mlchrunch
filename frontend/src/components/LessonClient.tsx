"use client";

import Link from "next/link";
import React from "react";
import { AppShell } from "./AppShell";
import { LessonPlayer } from "./LessonPlayer";
import type { CurriculumResponse, LessonResponse } from "@/lib/types";

export function LessonClient({
  slug,
  curriculum,
  lessonData,
}: {
  slug: string;
  curriculum: CurriculumResponse;
  lessonData: LessonResponse;
}) {
  const state = lessonData.state;

  return (
    <AppShell
      initialAccount={lessonData.account}
      parts={curriculum.parts}
      totalLessons={curriculum.total_lessons}
      activeSlug={slug}
    >
      {({ account, openAuth, openPaywall }) => {
        if (state.kind === "ok") {
          return (
            <LessonPlayer
              lesson={state.lesson}
              glossary={state.glossary}
              next={state.next}
              prev={state.prev}
              account={account}
              onNeedPay={openPaywall}
            />
          );
        }

        if (state.kind === "locked") {
          return (
            <main className="locked">
              <div style={{ maxWidth: 640, margin: "0 auto" }}>
                <div style={{ fontSize: 11, fontWeight: 700, color: "var(--mut)", marginBottom: 6 }}>
                  {state.part_title} · {state.duration_minutes} min · {state.difficulty}
                </div>
                <h1 style={{ margin: "0 0 10px", fontSize: 26, fontWeight: 800 }}>{state.title}</h1>
                <p style={{ margin: "0 0 18px", fontSize: 13, color: "var(--mut)" }}>{state.outline.sub}</p>

                {state.outline.learn.length > 0 && (
                  <ul className="lk-list">
                    {state.outline.learn.map((item, idx) => (
                      <li key={idx}>{item}</li>
                    ))}
                  </ul>
                )}

                <div style={{ fontSize: 12, color: "var(--mut)", margin: "16px 0 20px", lineHeight: 1.6 }}>
                  <b>{state.outline.steps.length} steps:</b> {state.outline.steps.join(" · ")}
                </div>

                <div style={{ fontSize: 12, fontWeight: 700, marginBottom: 12 }}>
                  This lesson is part of Lifetime Pro ({account.price_display} one-time, or try the Demo Pro account).
                </div>

                {state.outline.links.length > 0 && (
                  <nav aria-label="Related lessons" style={{ display: "flex", flexDirection: "column", gap: 6, marginBottom: 20, fontSize: 12, color: "var(--acc)" }}>
                    {state.outline.links.map((lk) => (
                      <Link key={lk.slug + lk.label} href={`/learn/${lk.slug}`}>
                        {lk.label}: {lk.title}
                      </Link>
                    ))}
                    <Link href="/curriculum">Full curriculum</Link>
                  </nav>
                )}

                <button
                  type="button"
                  className="btn cta"
                  onClick={() => {
                    if (!account.signed_in) openAuth();
                    else openPaywall();
                  }}
                >
                  {account.signed_in ? `Unlock for ${account.price_display}` : "Sign in to continue"}
                </button>
              </div>
            </main>
          );
        }

        return (
          <main className="locked">
            <h2 style={{ margin: "0 0 10px" }}>{state.kind === "soon" ? state.title : "Welcome"}</h2>
            <p style={{ color: "var(--mut)", marginBottom: 16 }}>This lesson is coming soon.</p>
            <Link href="/" className="btn ghost">
              Back to welcome
            </Link>
          </main>
        );
      }}
    </AppShell>
  );
}

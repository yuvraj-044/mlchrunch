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
                <nav
                  aria-label="Breadcrumb"
                  style={{
                    display: "flex",
                    flexWrap: "wrap",
                    gap: 6,
                    fontSize: 12,
                    color: "var(--mut)",
                    marginBottom: 8,
                  }}
                >
                  <Link href="/curriculum" style={{ color: "var(--acc)", textDecoration: "underline" }}>
                    Curriculum
                  </Link>
                  {state.part_slug && (
                    <>
                      <span>/</span>
                      <Link href={`/curriculum/${state.part_slug}`} style={{ color: "var(--acc)", textDecoration: "underline" }}>
                        {state.part_title}
                      </Link>
                    </>
                  )}
                  {state.part_slug && state.chapter_title && state.chapter_slug && (
                    <>
                      <span>/</span>
                      <Link
                        href={`/curriculum/${state.part_slug}/${state.chapter_slug}`}
                        style={{ color: "var(--acc)", textDecoration: "underline" }}
                      >
                        {state.chapter_title}
                      </Link>
                    </>
                  )}
                  <span>/</span>
                  <span>{state.title}</span>
                </nav>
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

                <div style={{ fontSize: 12, color: "var(--mut)", margin: "16px 0 16px", lineHeight: 1.6 }}>
                  <b>{state.outline.steps.length} steps:</b> {state.outline.steps.join(" · ")}
                </div>

                {state.outline.prerequisites && state.outline.prerequisites.length > 0 && (
                  <div style={{ marginBottom: 14 }}>
                    <div style={{ fontSize: 11, fontWeight: 700, textTransform: "uppercase", color: "var(--mut)", marginBottom: 6 }}>
                      Prerequisites
                    </div>
                    <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                      {state.outline.prerequisites.map((pr) => (
                        <Link key={pr.slug} href={`/learn/${pr.slug}`} className="pill">
                          {pr.title}
                        </Link>
                      ))}
                    </div>
                  </div>
                )}

                {state.outline.practical_applications && state.outline.practical_applications.length > 0 && (
                  <div style={{ marginBottom: 14, fontSize: 12 }}>
                    <div style={{ fontSize: 11, fontWeight: 700, textTransform: "uppercase", color: "var(--mut)", marginBottom: 4 }}>
                      Practical Applications
                    </div>
                    <ul style={{ margin: 0, paddingLeft: 18, color: "var(--mut)", lineHeight: 1.5 }}>
                      {state.outline.practical_applications.map((item, idx) => (
                        <li key={idx}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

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
            <div style={{ maxWidth: 520, margin: "0 auto" }}>
              <h2 style={{ margin: "0 0 10px" }}>{state.kind === "soon" ? state.title : "Welcome"}</h2>
              <p style={{ color: "var(--mut)", marginBottom: 16 }}>
                This lesson is currently unavailable. Explore all topics and lessons from the curriculum index.
              </p>
              <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
                <Link href="/" className="btn ghost">
                  Back to welcome
                </Link>
                <Link href="/curriculum" className="btn cta">
                  Browse curriculum
                </Link>
              </div>
            </div>
          </main>
        );
      }}
    </AppShell>
  );
}

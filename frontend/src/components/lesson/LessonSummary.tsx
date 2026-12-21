"use client";

import Link from "next/link";
import React from "react";
import type { LessonPayload } from "@/lib/types";

interface LessonSummaryProps {
  lesson: LessonPayload;
  maxStepReached: number;
}

export function LessonSummary({ lesson, maxStepReached }: LessonSummaryProps) {
  const hasExtras =
    (lesson.prerequisites?.length ?? 0) > 0 ||
    (lesson.practical_applications?.length ?? 0) > 0 ||
    (lesson.common_mistakes?.length ?? 0) > 0 ||
    (lesson.related?.length ?? 0) > 0;

  return (
    <>
      <div className="card learn">
        <h4 style={{ margin: 0, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.06em" }}>
          You&apos;ll learn
        </h4>
        <ul>
          {lesson.learn.map(([text, threshold], idx) => {
            const reached = maxStepReached >= threshold;
            return (
              <li key={idx} className={reached ? "on" : ""}>
                <span>{text}</span>
              </li>
            );
          })}
        </ul>
      </div>

      {hasExtras && (
        <div className="card" style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {lesson.prerequisites && lesson.prerequisites.length > 0 && (
            <details open>
              <summary style={{ cursor: "pointer", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                Prerequisites ({lesson.prerequisites.length})
              </summary>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginTop: 8 }}>
                {lesson.prerequisites.map((pr) => (
                  <Link key={pr.slug} href={`/learn/${pr.slug}`} className="pill" style={{ fontSize: 11 }}>
                    {pr.title}
                  </Link>
                ))}
              </div>
            </details>
          )}

          {lesson.practical_applications && lesson.practical_applications.length > 0 && (
            <details>
              <summary style={{ cursor: "pointer", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                Practical Uses ({lesson.practical_applications.length})
              </summary>
              <ul style={{ margin: "6px 0 0", paddingLeft: 16, fontSize: 11.5, color: "var(--mut)", lineHeight: 1.5 }}>
                {lesson.practical_applications.map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>
            </details>
          )}

          {lesson.common_mistakes && lesson.common_mistakes.length > 0 && (
            <details>
              <summary style={{ cursor: "pointer", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                Common Pitfalls ({lesson.common_mistakes.length})
              </summary>
              <ul style={{ margin: "6px 0 0", paddingLeft: 16, fontSize: 11.5, color: "var(--mut)", lineHeight: 1.5 }}>
                {lesson.common_mistakes.map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>
            </details>
          )}

          {lesson.related && lesson.related.length > 0 && (
            <details open>
              <summary style={{ cursor: "pointer", fontSize: 11, fontWeight: 800, textTransform: "uppercase", letterSpacing: "0.06em" }}>
                Related Lessons ({lesson.related.length})
              </summary>
              <div style={{ display: "flex", flexDirection: "column", gap: 4, marginTop: 6, fontSize: 12 }}>
                {lesson.related.map((rl) => (
                  <Link key={rl.slug} href={`/learn/${rl.slug}`} style={{ color: "var(--acc)" }}>
                    → {rl.title}
                  </Link>
                ))}
              </div>
            </details>
          )}
        </div>
      )}
    </>
  );
}

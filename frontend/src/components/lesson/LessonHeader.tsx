"use client";

import Link from "next/link";
import React from "react";
import type { LessonPayload } from "@/lib/types";

interface LessonHeaderProps {
  lesson: LessonPayload;
  isMobile: boolean;
  isLessonDone: boolean;
  quizSolved: number;
  quizTotal: number;
  onToggleComplete: () => void;
}

export function LessonHeader({
  lesson,
  isMobile,
  isLessonDone,
  quizSolved,
  quizTotal,
  onToggleComplete,
}: LessonHeaderProps) {
  const diffClass = lesson.difficulty === "Beginner" ? "g" : lesson.difficulty === "Intermediate" ? "m" : "a";

  return (
    <>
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
          {!isMobile && <p className="lsub">{lesson.sub}</p>}
        </div>
        <div className="pills">
          <button
            type="button"
            className={`pill ${isLessonDone ? "g" : ""}`}
            style={{ cursor: "pointer", fontFamily: "var(--mono)" }}
            aria-pressed={isLessonDone}
            onClick={onToggleComplete}
          >
            {isLessonDone ? "Completed ✓" : "Mark complete"}
          </button>
          {quizTotal > 0 && (
            <span className={`pill ${quizSolved >= quizTotal ? "g" : ""}`}>
              Quiz {quizSolved}/{quizTotal}
            </span>
          )}
          <span className="pill">{lesson.duration_minutes} min</span>
          <span className={`pill ${diffClass}`}>{lesson.difficulty}</span>
          <span className="pill v">{lesson.steps.length} steps</span>
        </div>
      </div>
    </>
  );
}

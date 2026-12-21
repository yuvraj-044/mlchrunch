"use client";

import Link from "next/link";
import React from "react";
import type { LessonNeighbor } from "@/lib/types";

interface LessonNavigationFooterProps {
  prev: LessonNeighbor | null;
  next: LessonNeighbor | null;
  partSlug: string;
  partTitle: string;
}

export function LessonNavigationFooter({ prev, next, partSlug, partTitle }: LessonNavigationFooterProps) {
  if (!prev && !next) return null;

  return (
    <nav
      aria-label="Previous and next lesson"
      className="card"
      style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        gap: 8,
        flexWrap: "wrap",
        padding: "10px 14px",
        fontSize: 11.5,
      }}
    >
      {prev ? (
        <Link href={`/learn/${prev.slug}`} style={{ color: "var(--acc)", fontWeight: 600 }}>
          ← {prev.title}
        </Link>
      ) : (
        <Link href={`/curriculum/${partSlug}`} style={{ color: "var(--mut)" }}>
          ← {partTitle}
        </Link>
      )}
      {next && (
        <Link href={`/learn/${next.slug}`} style={{ color: "var(--acc)", fontWeight: 600, marginLeft: "auto" }}>
          {next.title} →
        </Link>
      )}
    </nav>
  );
}

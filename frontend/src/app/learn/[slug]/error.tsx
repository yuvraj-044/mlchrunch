"use client";

import Link from "next/link";
import React from "react";

export default function LessonError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div style={{ minHeight: "100dvh", display: "grid", placeItems: "center", padding: 24 }}>
      <div className="card" style={{ maxWidth: 480, width: "100%" }}>
        <span className="pill a" style={{ marginBottom: 10 }}>
          Lesson load error
        </span>
        <h1 style={{ margin: "0 0 8px", fontSize: 22, fontWeight: 800 }}>Could not load this lesson</h1>
        <p style={{ margin: "0 0 16px", fontSize: 12.5, color: "var(--mut)", lineHeight: 1.55 }}>
          {error.message || "The backend API did not respond in time."}
        </p>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button type="button" className="btn cta" onClick={reset}>
            Try again
          </button>
          <Link href="/curriculum" className="btn ghost">
            Back to curriculum
          </Link>
        </div>
      </div>
    </div>
  );
}

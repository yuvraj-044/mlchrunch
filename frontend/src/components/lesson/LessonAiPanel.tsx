"use client";

import Link from "next/link";
import React, { useState } from "react";
import { apiFetch } from "@/lib/api";

interface LessonAiPanelProps {
  lessonSlug: string;
  stepNumber: number;
  stepName: string;
}

export function LessonAiPanel({ lessonSlug, stepNumber, stepName }: LessonAiPanelProps) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [busy, setBusy] = useState(false);

  async function askAi(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    setBusy(true);
    try {
      const res = await apiFetch<{ answer: string; provider_used: string }>("/api/v1/ai/ask", {
        method: "POST",
        body: JSON.stringify({
          question,
          lesson_slug: lessonSlug,
          mode: "explain",
        }),
      });
      setAnswer(res.answer);
    } catch (err) {
      setAnswer(err instanceof Error ? err.message : "AI lookup failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card">
      <h4 style={{ margin: "0 0 8px", fontSize: 12, textTransform: "uppercase", letterSpacing: "0.06em" }}>
        AI Tutor — Step {stepNumber}: {stepName}
      </h4>
      <p style={{ margin: "0 0 10px", fontSize: 12, color: "var(--mut)", lineHeight: 1.5 }}>
        Ask follow-up questions grounded in this lesson&apos;s concepts and glossary.
      </p>
      <form onSubmit={askAi} style={{ display: "flex", gap: 6 }}>
        <input
          type="text"
          placeholder="Ask AI about this step..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          style={{
            flex: 1,
            padding: "7px 9px",
            borderRadius: 8,
            border: "1.5px solid var(--ink)",
            background: "var(--panel2)",
            fontSize: 12,
            fontFamily: "var(--mono)",
          }}
        />
        <button type="submit" className="btn small" disabled={busy}>
          {busy ? "..." : "Ask"}
        </button>
      </form>
      {answer && (
        <div
          style={{
            marginTop: 10,
            padding: 10,
            borderRadius: 8,
            background: "var(--panel2)",
            border: "1px solid var(--line)",
            fontSize: 12,
            lineHeight: 1.5,
            whiteSpace: "pre-wrap",
          }}
        >
          {answer}
        </div>
      )}
      <div style={{ marginTop: 12, fontSize: 11, color: "var(--mut)" }}>
        Need multi-turn problem solving?{" "}
        <Link href="/ai-tutor" style={{ color: "var(--acc)", textDecoration: "underline" }}>
          Open full AI Tutor →
        </Link>
      </div>
    </div>
  );
}

"use client";

import Link from "next/link";
import React, { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import type { AccountInfo, CurriculumResponse } from "@/lib/types";

interface AiResponse {
  provider_used: string;
  model_used: string;
  answer: string;
  citations: Array<{ type: string; slug: string; title: string }>;
  job_id: string | null;
}

export default function AiTutorPage() {
  const [account, setAccount] = useState<AccountInfo>({
    signed_in: false, plan: "free", paid: false, theme: "light", preferred_ai_provider: "local-rag", price_display: "$9.99", was_price_display: "$19.99", is_demo: false,
  });
  const [curriculum, setCurriculum] = useState<CurriculumResponse | null>(null);
  const [lessonSlug, setLessonSlug] = useState("linear-regression");
  const [mode, setMode] = useState<"explain" | "interview_drill" | "quiz">("explain");
  const [provider, setProvider] = useState("local-rag");
  const [question, setQuestion] = useState("Explain why MSE squares residuals and when to prefer Huber loss.");
  const [result, setResult] = useState<AiResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch<AccountInfo>("/api/v1/auth/me").then(setAccount).catch(() => {});
    apiFetch<CurriculumResponse>("/api/v1/curriculum").then(setCurriculum).catch(() => {});
  }, []);

  async function handleAsk(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await apiFetch<AiResponse>("/api/v1/ai/ask", {
        method: "POST",
        body: JSON.stringify({ question, lesson_slug: lessonSlug, mode, provider }),
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "AI query failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <AppShell
      initialAccount={account}
      parts={curriculum?.parts || []}
      totalLessons={curriculum?.total_lessons || 110}
      showSidebar={false}
    >
      {() => (
        <main className="main-scroll" style={{ maxWidth: 960, width: "100%", margin: "0 auto", paddingBottom: 40 }}>
          <div className="card" style={{ marginBottom: 16 }}>
            <h1 style={{ margin: "0 0 6px", fontSize: 24, fontWeight: 800 }}>AI Concept Tutor &amp; Interview Drill</h1>
            <p style={{ margin: 0, fontSize: 12, color: "var(--mut)" }}>
              Grounded synthesis across all 110 lessons and glossary definitions. Runs locally offline via RAG or connects to Hugging Face / OpenAI-compatible APIs.
            </p>
          </div>

          <form onSubmit={handleAsk} className="card" style={{ display: "flex", flexDirection: "column", gap: 12, marginBottom: 16 }}>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: 10 }}>
              <label style={{ fontSize: 12 }}>
                <div style={{ fontWeight: 700, marginBottom: 4 }}>Lesson Context</div>
                <select
                  value={lessonSlug}
                  onChange={(e) => setLessonSlug(e.target.value)}
                  style={{ width: "100%", padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }}
                >
                  {(curriculum?.items || []).filter((i) => i.slug !== "welcome").map((l) => (
                    <option key={l.slug} value={l.slug}>{l.title}</option>
                  ))}
                </select>
              </label>

              <label style={{ fontSize: 12 }}>
                <div style={{ fontWeight: 700, marginBottom: 4 }}>Tutor Mode</div>
                <select
                  value={mode}
                  onChange={(e) => setMode(e.target.value as "explain" | "interview_drill" | "quiz")}
                  style={{ width: "100%", padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }}
                >
                  <option value="explain">Concept Explanation</option>
                  <option value="interview_drill">Mock Interview Drill</option>
                  <option value="quiz">Self-Check Quiz</option>
                </select>
              </label>

              <label style={{ fontSize: 12 }}>
                <div style={{ fontWeight: 700, marginBottom: 4 }}>AI Provider</div>
                <select
                  value={provider}
                  onChange={(e) => setProvider(e.target.value)}
                  style={{ width: "100%", padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }}
                >
                  <option value="local-rag">Local Curriculum RAG</option>
                  <option value="huggingface">Hugging Face Inference API</option>
                  <option value="openai-compatible">OpenAI-Compatible Endpoint</option>
                </select>
              </label>
            </div>

            <textarea
              rows={3}
              required
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask any ML, Deep Learning, LLM, CUDA, or System Design question..."
              style={{ padding: 10, borderRadius: 10, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 13 }}
            />

            <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
              <button type="submit" className="btn cta" disabled={busy}>
                {busy ? "Generating..." : "Run AI Tutor"}
              </button>
              <Link href="/integrations" style={{ fontSize: 12, color: "var(--acc)", textDecoration: "underline" }}>
                Configure AI Providers →
              </Link>
            </div>
            {error && <div style={{ color: "var(--acc)", fontSize: 12, fontWeight: 700 }}>{error}</div>}
          </form>

          {result && (
            <section className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10, fontSize: 11, color: "var(--mut)" }}>
                <span>Provider: <b>{result.provider_used}</b> ({result.model_used})</span>
                {result.job_id && <span>Saved to History (#{result.job_id.slice(0, 8)})</span>}
              </div>
              <div style={{ whiteSpace: "pre-wrap", fontSize: 13, lineHeight: 1.65 }}>{result.answer}</div>
              {result.citations.length > 0 && (
                <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 14, paddingTop: 10, borderTop: "1px solid var(--line)" }}>
                  {result.citations.map((c) => (
                    <Link
                      key={c.type + c.slug}
                      href={c.type === "lesson" ? `/learn/${c.slug}` : `/glossary`}
                      className="pill"
                    >
                      {c.type}: {c.title}
                    </Link>
                  ))}
                </div>
              )}
            </section>
          )}
        </main>
      )}
    </AppShell>
  );
}

"use client";

import Link from "next/link";
import React, { useEffect, useState } from "react";

export const ALL_FAQS: Array<[string, string]> = [
  ["Who is ByteML for?", "Anyone building end-to-end mastery in machine learning, deep learning, LLMs, inference engineering, and ML system design interviews. No prior ML background is assumed."],
  ["How long is a lesson?", "About 4 minutes, or 5 for advanced systems lessons. Each lesson is broken into short interactive steps you can pause and resume anytime."],
  ["Which lessons are free?", "All Intro lessons and the 1.1 Regression Basics chapter (8 lessons) plus the full 96-term glossary and curriculum explorer are free with no sign-in required."],
  ["What unlocks with Lifetime Pro?", "All 110 animated lessons across 12 parts, unlimited workspace dataset profiling, AI Tutor interview drills, and future curriculum updates."],
  ["How do demo accounts work?", "Use the Sign In dialog to try either Demo Free Learner or Demo Pro Learner in one click, or register your own account and test the checkout flow."],
  ["Is there a subscription?", "No. Lifetime Pro is a one-time $9.99 unlock with no recurring billing."],
  ["Can I save notes and datasets?", "Yes. Open the Workspace tab to create study projects, upload CSV/JSON/MD datasets for automated profiling, and attach notes to any lesson."],
  ["How does the AI Study Tutor work?", "It retrieves grounded context from our 110 lessons, glossary, and your workspace files locally out of the box—or connects to Hugging Face / OpenAI-compatible APIs when configured."],
  ["Is there a dark mode?", "Yes. Use the sun/moon switch in the top bar or configure your default theme in Settings."],
  ["How do I navigate with the keyboard?", "Inside any lesson, press Left/Right arrows to step through diagrams, Up/Down arrows to switch lessons, and Escape to close popovers or modals."],
  ["Can I get a refund?", "Digital purchases unlock instantly. If you experience duplicate billing or an account unlock issue, contact support@byteml.dev."],
  ["How do I contact support?", "Email support@byteml.dev with your registered account email."],
];

export function FaqModal() {
  const [open, setOpen] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <>
      <button
        type="button"
        className="help-btn"
        aria-label="FAQs"
        title="FAQs"
        aria-haspopup="dialog"
        onClick={() => setOpen(true)}
      >
        <svg viewBox="0 0 24 24" width={18} height={18} fill="none" stroke="currentColor" strokeWidth={2} aria-hidden="true">
          <circle cx="12" cy="12" r="9.5" />
          <path d="M9.2 9.3a2.9 2.9 0 0 1 5.6 1c0 1.9-2.8 2.3-2.8 4" />
          <circle cx="12" cy="17.6" r=".6" fill="currentColor" />
        </svg>
      </button>

      {open && (
        <div
          className="modal show"
          onClick={(e) => {
            if (e.target === e.currentTarget) setOpen(false);
          }}
        >
          <div className="help-box" role="dialog" aria-modal="true" aria-labelledby="faq-title">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
              <h3 id="faq-title" style={{ margin: 0, fontSize: 18, fontWeight: 800 }}>FAQs</h3>
              <button
                type="button"
                aria-label="Close"
                onClick={() => setOpen(false)}
                style={{
                  width: 30,
                  height: 30,
                  borderRadius: 999,
                  border: "1.5px solid var(--ink)",
                  background: "var(--panel2)",
                  cursor: "pointer",
                  fontWeight: 700,
                }}
              >
                ×
              </button>
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {ALL_FAQS.map(([q, a]) => (
                <details
                  key={q}
                  style={{
                    border: "1.5px solid var(--ink)",
                    borderRadius: 10,
                    padding: "10px 12px",
                    background: "var(--panel2)",
                  }}
                >
                  <summary style={{ cursor: "pointer", fontWeight: 700, fontSize: 13 }}>{q}</summary>
                  <p style={{ margin: "8px 0 0", fontSize: 12, color: "var(--mut)", lineHeight: 1.55 }}>{a}</p>
                </details>
              ))}
            </div>

            <div
              style={{
                display: "flex",
                flexWrap: "wrap",
                gap: 12,
                alignItems: "center",
                marginTop: 16,
                paddingTop: 12,
                borderTop: "1px solid var(--line)",
                fontSize: 12,
                color: "var(--acc)",
              }}
            >
              <Link href="/curriculum" onClick={() => setOpen(false)}>Curriculum</Link>
              <Link href="/glossary" onClick={() => setOpen(false)}>ML glossary</Link>
              <Link href="/refund" onClick={() => setOpen(false)}>Refund policy</Link>
              <Link href="/terms" onClick={() => setOpen(false)}>Terms</Link>
              <Link href="/privacy" onClick={() => setOpen(false)}>Privacy</Link>
              <span style={{ display: "inline-flex", alignItems: "center", gap: 6, marginLeft: "auto" }}>
                <a href="mailto:support@byteml.dev">support@byteml.dev</a>
                <button
                  type="button"
                  aria-label={copied ? "Copied" : "Copy email address"}
                  onClick={() => {
                    navigator.clipboard?.writeText("support@byteml.dev").then(() => {
                      setCopied(true);
                      setTimeout(() => setCopied(false), 1800);
                    }).catch(() => {});
                  }}
                  style={{
                    border: "1px solid var(--line)",
                    background: "var(--panel2)",
                    borderRadius: 6,
                    padding: "2px 6px",
                    fontSize: 11,
                    cursor: "pointer",
                  }}
                >
                  {copied ? "✓" : "Copy"}
                </button>
              </span>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

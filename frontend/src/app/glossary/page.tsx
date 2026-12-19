"use client";

import Link from "next/link";
import React, { useEffect, useState } from "react";
import { SimpleHeader } from "@/components/SimpleHeader";
import { apiFetch } from "@/lib/api";
import type { GlossaryTerm } from "@/lib/types";

interface GlossaryIndexData {
  total_terms: number;
  letters: Array<{ letter: string; count: number }>;
  groups: Record<string, GlossaryTerm[]>;
}

export default function GlossaryPage() {
  const [data, setData] = useState<GlossaryIndexData | null>(null);
  const [q, setQ] = useState("");

  useEffect(() => {
    const timer = setTimeout(() => {
      apiFetch<GlossaryIndexData>(`/api/v1/glossary?q=${encodeURIComponent(q)}`)
        .then(setData)
        .catch(() => {});
    }, 120);
    return () => clearTimeout(timer);
  }, [q]);

  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader />
      <main style={{ maxWidth: 960, width: "100%", margin: "0 auto", padding: "32px 20px 64px" }}>
        <h1 style={{ margin: "0 0 8px", fontSize: 30, fontWeight: 800 }}>Machine learning glossary</h1>
        <p style={{ margin: "0 0 18px", fontSize: 13, color: "var(--mut)" }}>
          {data ? `${data.total_terms} terms` : "Loading terms"} from machine learning, deep learning and LLMs, explained in plain English.
        </p>

        <input
          type="text"
          placeholder="Filter glossary terms (e.g. attention, LoRA, residual)..."
          value={q}
          onChange={(e) => setQ(e.target.value)}
          style={{
            width: "100%",
            maxWidth: 460,
            padding: "10px 12px",
            borderRadius: 10,
            border: "1.5px solid var(--ink)",
            background: "var(--panel)",
            fontFamily: "var(--mono)",
            fontSize: 13,
            marginBottom: 18,
          }}
        />

        {data && (
          <>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 28 }}>
              {data.letters.map((lt) => (
                <Link key={lt.letter} href={`/glossary/${lt.letter}`} className="pill" style={{ opacity: lt.count === 0 ? 0.45 : 1 }}>
                  <span style={{ textTransform: "uppercase" }}>{lt.letter}</span>
                  <span style={{ color: "var(--mut)" }}>{lt.count}</span>
                </Link>
              ))}
            </div>

            {Object.entries(data.groups).map(([lt, terms]) => (
              <section key={lt} style={{ marginBottom: 24 }}>
                <h2 style={{ fontSize: 16, fontWeight: 800, textTransform: "uppercase", marginBottom: 8 }}>{lt}</h2>
                <div style={{ display: "flex", flexWrap: "wrap", gap: "8px 16px" }}>
                  {terms.map((t) => (
                    <Link key={t.slug} href={`/glossary/${lt}#${t.slug}`} style={{ color: "var(--acc)", fontSize: 13, fontWeight: 600 }}>
                      {t.term}
                    </Link>
                  ))}
                </div>
              </section>
            ))}
          </>
        )}
      </main>
    </div>
  );
}

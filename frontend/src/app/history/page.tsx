"use client";

import React, { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import type { AccountInfo, CurriculumResponse, ExecutionJobItem } from "@/lib/types";

export default function HistoryPage() {
  const [account, setAccount] = useState<AccountInfo>({
    signed_in: false, plan: "free", paid: false, theme: "light", preferred_ai_provider: "local-rag", price_display: "$9.99", was_price_display: "$19.99", is_demo: false,
  });
  const [curriculum, setCurriculum] = useState<CurriculumResponse | null>(null);
  const [jobs, setJobs] = useState<ExecutionJobItem[]>([]);

  async function refreshJobs() {
    try {
      const me = await apiFetch<AccountInfo>("/api/v1/auth/me");
      setAccount(me);
      if (me.signed_in) {
        const res = await apiFetch<{ jobs: ExecutionJobItem[] }>("/api/v1/jobs");
        setJobs(res.jobs);
      }
    } catch {
      // ignore
    }
  }

  useEffect(() => {
    apiFetch<CurriculumResponse>("/api/v1/curriculum").then(setCurriculum).catch(() => {});
    refreshJobs();
  }, []);

  async function runStudyGuideJob() {
    await apiFetch("/api/v1/jobs", {
      method: "POST",
      body: JSON.stringify({ job_type: "study_guide", prompt: "Generate a 3-pillar ML interview prep guide." }),
    });
    setTimeout(refreshJobs, 500);
  }

  return (
    <AppShell
      initialAccount={account}
      parts={curriculum?.parts || []}
      totalLessons={curriculum?.total_lessons || 110}
      showSidebar={false}
    >
      {({ account: liveAcc, openAuth }) => (
        <main className="main-scroll" style={{ maxWidth: 980, width: "100%", margin: "0 auto", paddingBottom: 40 }}>
          <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap", marginBottom: 16 }}>
            <div>
              <h1 style={{ margin: "0 0 4px", fontSize: 24, fontWeight: 800 }}>Execution History &amp; Background Jobs</h1>
              <p style={{ margin: 0, fontSize: 12, color: "var(--mut)" }}>
                Tracks AI Tutor queries, dataset profiling runs, and background study-guide generation tasks.
              </p>
            </div>
            {liveAcc.signed_in && (
              <div style={{ display: "flex", gap: 8 }}>
                <button type="button" className="btn small" onClick={runStudyGuideJob}>
                  Queue Study Guide Job
                </button>
                <button type="button" className="btn ghost small" onClick={refreshJobs}>
                  Refresh
                </button>
              </div>
            )}
          </div>

          {!liveAcc.signed_in ? (
            <div className="card" style={{ textAlign: "center", padding: 32 }}>
              <p style={{ marginBottom: 14, fontSize: 13 }}>Sign in to inspect your execution history and queued jobs.</p>
              <button type="button" className="btn cta" onClick={openAuth}>
                Sign in / Try Demo Account
              </button>
            </div>
          ) : jobs.length === 0 ? (
            <div className="card" style={{ fontSize: 13, color: "var(--mut)" }}>
              No execution jobs yet. Run a query in AI Tutor or queue a dataset job from Workspace.
            </div>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              {jobs.map((j) => (
                <article key={j.id} className="card">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap", marginBottom: 8 }}>
                    <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                      <span className="pill g">{j.job_type}</span>
                      <span className="pill">{j.status}</span>
                      <span className="pill v">{j.provider}</span>
                    </div>
                    <span style={{ fontSize: 11, color: "var(--mut)" }}>{new Date(j.created_at).toLocaleString()}</span>
                  </div>
                  <pre style={{ margin: 0, padding: 10, borderRadius: 8, background: "var(--panel2)", fontSize: 11, overflowX: "auto" }}>
                    {JSON.stringify({ input: j.input_payload, output: j.output_payload, error: j.error_message }, null, 2)}
                  </pre>
                </article>
              ))}
            </div>
          )}
        </main>
      )}
    </AppShell>
  );
}

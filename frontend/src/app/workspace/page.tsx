"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import type { AccountInfo, CurriculumResponse, LessonNoteItem, UploadedFileItem, Workspace } from "@/lib/types";

export default function WorkspacePage() {
  const [account, setAccount] = useState<AccountInfo>({
    signed_in: false, plan: "free", paid: false, theme: "light", preferred_ai_provider: "local-rag", price_display: "$9.99", was_price_display: "$19.99", is_demo: false,
  });
  const [curriculum, setCurriculum] = useState<CurriculumResponse | null>(null);
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [selectedWs, setSelectedWs] = useState<string>("");
  const [files, setFiles] = useState<UploadedFileItem[]>([]);
  const [notes, setNotes] = useState<LessonNoteItem[]>([]);
  const [wsName, setWsName] = useState("");
  const [wsDesc, setWsDesc] = useState("");
  const [noteLesson, setNoteLesson] = useState("linear-regression");
  const [noteContent, setNoteContent] = useState("");
  const [statusMsg, setStatusMsg] = useState("");
  const [errMsg, setErrMsg] = useState("");

  const loadUserWorkspaces = useCallback(async () => {
    try {
      const me = await apiFetch<AccountInfo>("/api/v1/auth/me");
      setAccount(me);
      if (!me.signed_in) return;
      const wsRes = await apiFetch<{ workspaces: Workspace[] }>("/api/v1/workspaces");
      setWorkspaces(wsRes.workspaces);
      if (wsRes.workspaces.length > 0 && !selectedWs) {
        setSelectedWs(wsRes.workspaces[0].id);
      }
      const nRes = await apiFetch<{ notes: LessonNoteItem[] }>("/api/v1/notes");
      setNotes(nRes.notes);
    } catch {
      // ignore
    }
  }, [selectedWs]);

  useEffect(() => {
    apiFetch<CurriculumResponse>("/api/v1/curriculum").then(setCurriculum).catch(() => {});
    loadUserWorkspaces();
  }, [loadUserWorkspaces]);

  useEffect(() => {
    if (!selectedWs || !account.signed_in) return;
    apiFetch<{ files: UploadedFileItem[] }>(`/api/v1/workspaces/${selectedWs}/files`)
      .then((res) => setFiles(res.files))
      .catch(() => setFiles([]));
  }, [selectedWs, account.signed_in]);

  async function createWs(e: React.FormEvent) {
    e.preventDefault();
    setErrMsg("");
    try {
      const created = await apiFetch<Workspace>("/api/v1/workspaces", {
        method: "POST",
        body: JSON.stringify({ name: wsName, description: wsDesc }),
      });
      setWorkspaces((prev) => [created, ...prev]);
      setSelectedWs(created.id);
      setWsName("");
      setWsDesc("");
      setStatusMsg("Workspace created.");
    } catch (err) {
      setErrMsg(err instanceof Error ? err.message : "Could not create workspace");
    }
  }

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file || !selectedWs) return;
    setErrMsg("");
    setStatusMsg("Uploading & profiling...");
    const form = new FormData();
    form.append("file", file);
    try {
      const uploaded = await apiFetch<UploadedFileItem>(`/api/v1/workspaces/${selectedWs}/files`, {
        method: "POST",
        body: form,
      });
      setFiles((prev) => [uploaded, ...prev]);
      setStatusMsg(`Uploaded & profiled ${uploaded.filename}`);
    } catch (err) {
      setErrMsg(err instanceof Error ? err.message : "Upload failed");
      setStatusMsg("");
    }
    e.target.value = "";
  }

  async function runDatasetJob(fileId: string) {
    setErrMsg("");
    try {
      const job = await apiFetch<{ id: string }>("/api/v1/jobs", {
        method: "POST",
        body: JSON.stringify({ job_type: "dataset_analysis", workspace_id: selectedWs, file_id: fileId }),
      });
      setStatusMsg(`Dataset analysis job queued (${job.id.slice(0, 8)}). View results in History.`);
    } catch (err) {
      setErrMsg(err instanceof Error ? err.message : "Job failed");
    }
  }

  async function addNote(e: React.FormEvent) {
    e.preventDefault();
    if (!noteContent.trim()) return;
    try {
      const n = await apiFetch<LessonNoteItem>("/api/v1/notes", {
        method: "POST",
        body: JSON.stringify({ lesson_slug: noteLesson, workspace_id: selectedWs || null, content: noteContent }),
      });
      setNotes((prev) => [n, ...prev]);
      setNoteContent("");
      setStatusMsg("Note saved.");
    } catch (err) {
      setErrMsg(err instanceof Error ? err.message : "Failed to save note");
    }
  }

  async function deleteNote(id: string) {
    await apiFetch(`/api/v1/notes/${id}`, { method: "DELETE" });
    setNotes((prev) => prev.filter((n) => n.id !== id));
  }

  return (
    <AppShell
      initialAccount={account}
      parts={curriculum?.parts || []}
      totalLessons={curriculum?.total_lessons || 110}
      showSidebar={false}
    >
      {({ account: liveAcc, openAuth }) => (
        <main className="main-scroll" style={{ maxWidth: 1080, width: "100%", margin: "0 auto", paddingBottom: 40 }}>
          <div className="card" style={{ marginBottom: 16 }}>
            <h1 style={{ margin: "0 0 6px", fontSize: 24, fontWeight: 800 }}>Study Workspaces &amp; Dataset Lab</h1>
            <p style={{ margin: 0, fontSize: 12, color: "var(--mut)" }}>
              Organize study projects, upload CSV/JSON/Markdown datasets for automated Python statistical profiling, and manage lesson notes.
            </p>
          </div>

          {!liveAcc.signed_in ? (
            <div className="card" style={{ textAlign: "center", padding: 32 }}>
              <p style={{ marginBottom: 14, fontSize: 13 }}>Sign in (or use a 1-click Demo account) to create workspaces and upload datasets.</p>
              <button type="button" className="btn cta" onClick={openAuth}>
                Sign in / Try Demo Account
              </button>
            </div>
          ) : (
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 16 }}>
              <section className="card">
                <h2 style={{ margin: "0 0 12px", fontSize: 16, fontWeight: 800 }}>Workspaces</h2>
                <form onSubmit={createWs} style={{ display: "flex", flexDirection: "column", gap: 8, marginBottom: 14 }}>
                  <input
                    type="text"
                    required
                    placeholder="New workspace name (e.g. Transformer Study)"
                    value={wsName}
                    onChange={(e) => setWsName(e.target.value)}
                    style={{ padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontSize: 12, fontFamily: "var(--mono)" }}
                  />
                  <input
                    type="text"
                    placeholder="Description (optional)"
                    value={wsDesc}
                    onChange={(e) => setWsDesc(e.target.value)}
                    style={{ padding: 8, borderRadius: 8, border: "1px solid var(--line)", background: "var(--panel2)", fontSize: 12, fontFamily: "var(--mono)" }}
                  />
                  <button type="submit" className="btn small">Create Workspace</button>
                </form>

                <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                  {workspaces.map((w) => (
                    <div
                      key={w.id}
                      onClick={() => setSelectedWs(w.id)}
                      style={{
                        padding: 10,
                        borderRadius: 10,
                        border: "1.5px solid var(--ink)",
                        background: w.id === selectedWs ? "var(--sel)" : "var(--panel2)",
                        cursor: "pointer",
                      }}
                    >
                      <div style={{ fontWeight: 700, fontSize: 13 }}>{w.name}</div>
                      {w.description && <div style={{ fontSize: 11, color: "var(--mut)" }}>{w.description}</div>}
                    </div>
                  ))}
                </div>
              </section>

              <section className="card">
                <h2 style={{ margin: "0 0 12px", fontSize: 16, fontWeight: 800 }}>Dataset &amp; File Upload</h2>
                <p style={{ margin: "0 0 10px", fontSize: 12, color: "var(--mut)" }}>
                  Supported: `.csv`, `.json`, `.md`, `.txt` (max 5 MB). CSV uploads compute column means, standard deviations, and missing counts.
                </p>
                <label className="btn small" style={{ display: "inline-flex", marginBottom: 14 }}>
                  Upload File
                  <input type="file" accept=".csv,.json,.md,.txt" onChange={handleUpload} style={{ display: "none" }} />
                </label>

                {statusMsg && <div style={{ fontSize: 12, color: "var(--ok)", fontWeight: 700, marginBottom: 8 }}>{statusMsg}</div>}
                {errMsg && <div style={{ fontSize: 12, color: "var(--acc)", fontWeight: 700, marginBottom: 8 }}>{errMsg}</div>}

                <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                  {files.map((f) => (
                    <div key={f.id} style={{ padding: 10, borderRadius: 10, border: "1px solid var(--ink)", background: "var(--panel2)", fontSize: 12 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                        <b>{f.filename}</b>
                        <span>{(f.size_bytes / 1024).toFixed(1)} KB</span>
                      </div>
                      {f.profile_summary && (
                        <pre style={{ margin: "8px 0", padding: 8, background: "var(--panel)", borderRadius: 8, overflowX: "auto", fontSize: 11 }}>
                          {JSON.stringify(f.profile_summary, null, 2)}
                        </pre>
                      )}
                      <div style={{ display: "flex", gap: 8 }}>
                        <button type="button" className="btn small" onClick={() => runDatasetJob(f.id)}>
                          Run ML Readiness Job
                        </button>
                        <a href={`/api/v1/files/${f.id}/download`} className="btn ghost small">
                          Download
                        </a>
                      </div>
                    </div>
                  ))}
                </div>
              </section>

              <section className="card" style={{ gridColumn: "1 / -1" }}>
                <h2 style={{ margin: "0 0 12px", fontSize: 16, fontWeight: 800 }}>Study Notes</h2>
                <form onSubmit={addNote} style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 14 }}>
                  <select
                    value={noteLesson}
                    onChange={(e) => setNoteLesson(e.target.value)}
                    style={{ padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontSize: 12, fontFamily: "var(--mono)" }}
                  >
                    {(curriculum?.items || []).filter((i) => i.slug !== "welcome").map((l) => (
                      <option key={l.slug} value={l.slug}>{l.title}</option>
                    ))}
                  </select>
                  <input
                    type="text"
                    required
                    placeholder="Write study note..."
                    value={noteContent}
                    onChange={(e) => setNoteContent(e.target.value)}
                    style={{ flex: 1, minWidth: 220, padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontSize: 12, fontFamily: "var(--mono)" }}
                  />
                  <button type="submit" className="btn small">Save Note</button>
                </form>

                <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                  {notes.map((n) => (
                    <div key={n.id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: 10, borderRadius: 8, background: "var(--panel2)", border: "1px solid var(--line)", fontSize: 12 }}>
                      <div>
                        <span className="pill" style={{ marginRight: 8 }}>{n.lesson_slug}</span>
                        <span>{n.content}</span>
                      </div>
                      <button type="button" className="btn ghost small" onClick={() => deleteNote(n.id)}>
                        Delete
                      </button>
                    </div>
                  ))}
                </div>
              </section>
            </div>
          )}
        </main>
      )}
    </AppShell>
  );
}

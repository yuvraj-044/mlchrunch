"use client";

import React, { useState } from "react";
import { apiFetch } from "@/lib/api";
import type { LessonNoteItem } from "@/lib/types";

interface LessonNotesPanelProps {
  lessonSlug: string;
  lessonTitle: string;
  signedIn: boolean;
  notes: LessonNoteItem[];
  onNoteCreated: (note: LessonNoteItem) => void;
  onToast: (msg: string) => void;
}

export function LessonNotesPanel({
  lessonSlug,
  lessonTitle,
  signedIn,
  notes,
  onNoteCreated,
  onToast,
}: LessonNotesPanelProps) {
  const [noteText, setNoteText] = useState("");
  const [saving, setSaving] = useState(false);

  async function saveNote(e: React.FormEvent) {
    e.preventDefault();
    if (!noteText.trim()) return;
    setSaving(true);
    try {
      const created = await apiFetch<LessonNoteItem>("/api/v1/notes", {
        method: "POST",
        body: JSON.stringify({
          lesson_slug: lessonSlug,
          content: noteText.trim(),
        }),
      });
      onNoteCreated(created);
      setNoteText("");
      onToast("Note saved ✓");
    } catch {
      onToast("Sign in to save notes.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="card">
      <h4 style={{ margin: "0 0 8px", fontSize: 12, textTransform: "uppercase", letterSpacing: "0.06em" }}>
        Lesson Study Notes
      </h4>
      {signedIn ? (
        <form onSubmit={saveNote} style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          <textarea
            rows={3}
            placeholder="Save a note for this lesson..."
            value={noteText}
            onChange={(e) => setNoteText(e.target.value)}
            style={{
              padding: 8,
              borderRadius: 8,
              border: "1.5px solid var(--ink)",
              background: "var(--panel2)",
              fontSize: 12,
              fontFamily: "var(--mono)",
            }}
          />
          <button type="submit" className="btn small" disabled={saving || !noteText.trim()}>
            {saving ? "Saving..." : "Save note"}
          </button>
        </form>
      ) : (
        <div style={{ fontSize: 12, color: "var(--mut)", lineHeight: 1.5 }}>
          Sign in with a free or demo account to persist study notes for {lessonTitle}.
        </div>
      )}

      <div style={{ marginTop: 12, display: "flex", flexDirection: "column", gap: 8 }}>
        {notes.map((n) => (
          <div
            key={n.id}
            style={{
              padding: 9,
              borderRadius: 8,
              background: "var(--panel2)",
              border: "1px solid var(--line)",
              fontSize: 11.5,
              whiteSpace: "pre-wrap",
            }}
          >
            {n.content}
          </div>
        ))}
        {signedIn && notes.length === 0 && (
          <div style={{ fontSize: 11, color: "var(--mut)" }}>No notes saved for this lesson yet.</div>
        )}
      </div>
    </div>
  );
}

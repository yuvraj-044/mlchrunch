"use client";

import React, { useState } from "react";
import type { ExerciseAttemptEntry, ExerciseCheckResponse, LessonExercise } from "@/lib/types";

export interface ExerciseStepState {
  selectedIndex?: number;
  textAnswer?: string;
  checking?: boolean;
  result?: ExerciseCheckResponse;
  persisted?: ExerciseAttemptEntry;
}

interface ExerciseCardProps {
  exercise: LessonExercise;
  state?: ExerciseStepState;
  onCheckMcq: (selectedIdx: number) => void;
  onCheckText: (textAnswer: string) => void;
}

export function ExerciseCard({ exercise, state, onCheckMcq, onCheckText }: ExerciseCardProps) {
  const [hintOpen, setHintOpen] = useState(false);
  const [draftText, setDraftText] = useState(state?.textAnswer ?? state?.persisted?.selected_answer ?? "");

  return (
    <div className="exercise-box">
      <div className="ex-head">
        <span>Knowledge check</span>
        {exercise.hint && (
          <button
            type="button"
            className="btn ghost small"
            style={{ padding: "2px 8px", fontSize: 10.5 }}
            onClick={() => setHintOpen((v) => !v)}
          >
            {hintOpen ? "Hide hint" : "Show hint"}
          </button>
        )}
      </div>

      <div className="exercise-prompt">{exercise.prompt}</div>

      {hintOpen && exercise.hint && (
        <p style={{ margin: "0 0 8px", fontSize: 11, color: "var(--mut)" }}>Hint: {exercise.hint}</p>
      )}

      {exercise.kind === "text" ? (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (!draftText.trim() || state?.checking) return;
            onCheckText(draftText.trim());
          }}
          style={{ display: "flex", gap: 6, marginTop: 8 }}
        >
          <input
            type="text"
            value={draftText}
            onChange={(e) => setDraftText(e.target.value)}
            placeholder="Type your answer..."
            disabled={!!state?.checking}
            style={{
              flex: 1,
              padding: "7px 10px",
              borderRadius: 8,
              border: "1.5px solid var(--ink)",
              background: "var(--panel2)",
              fontSize: 12,
              fontFamily: "var(--mono)",
            }}
          />
          <button type="submit" className="btn small" disabled={!!state?.checking || !draftText.trim()}>
            {state?.checking ? "Checking..." : "Check"}
          </button>
        </form>
      ) : (
        <div className="ex-opts">
          {exercise.options.map((opt, oIdx) => {
            const isSelected = state?.selectedIndex === oIdx;
            const isCorrect =
              (state?.result &&
                ((state.result.correct && isSelected) || state.result.expected_index === oIdx)) ||
              (!state?.result && state?.persisted?.is_correct && isSelected);
            const isWrong =
              (state?.result && !state.result.correct && isSelected) ||
              (!state?.result && state?.persisted && !state.persisted.is_correct && isSelected);
            return (
              <button
                key={oIdx}
                type="button"
                disabled={!!state?.checking}
                className={`ex-opt ${isCorrect ? "correct" : isWrong ? "wrong" : isSelected ? "selected" : ""}`}
                onClick={() => onCheckMcq(oIdx)}
              >
                <span style={{ fontWeight: 800, color: "var(--mut)" }}>{String.fromCharCode(65 + oIdx)}.</span>
                <span>{opt}</span>
              </button>
            );
          })}
        </div>
      )}

      {state?.result && (
        <div className={`ex-feedback ${state.result.correct ? "ok" : "bad"}`}>
          <strong>{state.result.correct ? "Correct ✓" : "Try again:"}</strong>{" "}
          {state.result.explanation}
          {state.result.saved && (
            <span style={{ display: "block", marginTop: 4, fontSize: 10.5, color: "var(--mut)" }}>
              Saved to your progress history
            </span>
          )}
        </div>
      )}

      {!state?.result && state?.persisted && (
        <div className={`ex-feedback ${state.persisted.is_correct ? "ok" : "bad"}`}>
          <strong>
            {state.persisted.is_correct ? "Previously solved ✓" : "Previous attempt was incorrect"}
          </strong>{" "}
          — submit again to re-check.
        </div>
      )}
    </div>
  );
}

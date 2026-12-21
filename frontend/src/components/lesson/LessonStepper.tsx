"use client";

import React, { useEffect, useRef } from "react";
import type { LessonStep } from "@/lib/types";

interface LessonStepperProps {
  steps: LessonStep[];
  stepIndex: number;
  onSelectStep: (idx: number) => void;
}

export function LessonStepper({ steps, stepIndex, onSelectStep }: LessonStepperProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = scrollRef.current;
    if (!container) return;
    const active = container.querySelector<HTMLButtonElement>(".st.cur");
    if (active) {
      active.scrollIntoView({ behavior: "smooth", block: "nearest", inline: "center" });
    }
  }, [stepIndex]);

  return (
    <div className="stepper">
      <div className="hd">
        <span>In this lesson</span>
        <span>
          Step {stepIndex + 1} of {steps.length}
        </span>
      </div>
      <div className="steps" ref={scrollRef}>
        {steps.map((s, idx) => (
          <button
            key={s.name + idx}
            type="button"
            className={`st ${idx < stepIndex ? "done" : ""} ${idx === stepIndex ? "cur" : ""}`}
            aria-current={idx === stepIndex ? "step" : undefined}
            onClick={() => onSelectStep(idx)}
          >
            <i>{idx < stepIndex ? "✓" : idx + 1}</i>
            <span>{s.name}</span>
          </button>
        ))}
      </div>
    </div>
  );
}

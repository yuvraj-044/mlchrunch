"use client";

import React, { useLayoutEffect, useMemo, useRef, useState } from "react";
import type { LessonPayload } from "@/lib/types";

const MARKER_DEFS = [
  ["v", "#7c5cff"],
  ["t", "#22d3ee"],
  ["g", "#34d399"],
  ["o", "#f59e0b"],
  ["m", "#8a97b1"],
]
  .map(
    ([id, fill]) =>
      `<marker id="ah-${id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M1 1 L9 5 L1 9 z" fill="${fill}"/></marker>`
  )
  .join("");

interface DiagramStageProps {
  lesson: LessonPayload;
  stepIndex: number;
  isMobile: boolean;
}

export function DiagramStage({ lesson, stepIndex, isMobile }: DiagramStageProps) {
  const svgRef = useRef<HTMLDivElement>(null);
  const [mobileSvgHeight, setMobileSvgHeight] = useState<number | null>(null);

  const useMobileSvg = isMobile && !!lesson.vbM;

  const chipValues = useMemo(() => {
    const acc: Record<string, { val: string; hot: boolean }> = {};
    lesson.steps.slice(0, stepIndex + 1).forEach((s, i) => {
      Object.entries(s.stats || {}).forEach(([k, v]) => {
        acc[k] = { val: v, hot: i === stepIndex };
      });
    });
    return acc;
  }, [lesson.steps, stepIndex]);

  const svgMarkup = useMemo(() => {
    const layers = lesson.steps
      .slice(0, stepIndex + 1)
      .map(
        (s, i) =>
          `<g class="${i < stepIndex ? "static" : "new"}">${useMobileSvg && s.svgM ? s.svgM : s.svg}</g>`
      )
      .join("");
    const vb = useMobileSvg ? lesson.vbM : lesson.vb || "0 0 920 460";
    return `<svg viewBox="${vb}" role="img" aria-label="${lesson.title}, step ${stepIndex + 1}"><defs>${MARKER_DEFS}</defs>${layers}</svg>`;
  }, [lesson, stepIndex, useMobileSvg]);

  useLayoutEffect(() => {
    const root = svgRef.current;
    if (!root) return;
    lesson.steps.slice(0, stepIndex + 1).forEach((s) => {
      (s.hide || []).forEach((id) => {
        const el = root.querySelector<HTMLElement>(`#${id}`);
        if (el) el.style.display = "none";
      });
    });
    root.querySelectorAll<SVGElement>(".fade[opacity], .pop[opacity]").forEach((el) => {
      const op = el.getAttribute("opacity");
      if (op) el.style.setProperty("--o", op);
    });
    if (useMobileSvg && lesson.vbM) {
      const parts = lesson.vbM.trim().split(/\s+/).map(Number);
      if (parts.length === 4 && parts[2] > 0 && parts[3] > 0) {
        const w = root.clientWidth || 320;
        setMobileSvgHeight(Math.round((w * parts[3]) / parts[2]));
      }
    } else {
      setMobileSvgHeight(null);
    }
  }, [svgMarkup, lesson.steps, lesson.vbM, stepIndex, useMobileSvg]);

  return (
    <div className="canvas">
      <div className="chips">
        {lesson.chips.map(([key, label]) => {
          const info = chipValues[key];
          return (
            <div key={key} className={`chip ${info ? "set" : ""} ${info?.hot ? "hot" : ""}`}>
              <small>{label}</small>
              <b>{info ? info.val : "—"}</b>
            </div>
          );
        })}
      </div>

      <div
        id="svgwrap"
        ref={svgRef}
        style={mobileSvgHeight ? { height: `${mobileSvgHeight}px`, flex: "none" } : undefined}
        dangerouslySetInnerHTML={{ __html: svgMarkup }}
      />

      {lesson.legend && !useMobileSvg && (
        <div className="legend">
          {lesson.legend.map(([color, label]) => (
            <span key={label}>
              <i style={{ background: color }} />
              {label}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

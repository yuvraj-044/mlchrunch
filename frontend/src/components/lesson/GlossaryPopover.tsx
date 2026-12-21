"use client";

import Link from "next/link";
import React, { useLayoutEffect, useRef } from "react";
import type { LessonGlossaryItem } from "@/lib/types";

interface GlossaryPopoverProps {
  tip: { idx: number; el: HTMLElement } | null;
  glossary: LessonGlossaryItem[];
  onClose: () => void;
}

export function GlossaryPopover({ tip, glossary, onClose }: GlossaryPopoverProps) {
  const tipRef = useRef<HTMLDivElement>(null);

  useLayoutEffect(() => {
    const box = tipRef.current;
    if (!tip || !box) return;
    const rect = tip.el.getBoundingClientRect();
    const left = Math.min(Math.max(12, rect.left), window.innerWidth - box.offsetWidth - 12);
    let top = rect.bottom + 8;
    if (top + box.offsetHeight > window.innerHeight - 12) {
      top = Math.max(12, rect.top - box.offsetHeight - 8);
    }
    box.style.left = `${left}px`;
    box.style.top = `${top}px`;
    tip.el.classList.add("open");
    return () => tip.el.classList.remove("open");
  }, [tip]);

  const entry = tip ? glossary[tip.idx] : undefined;

  return (
    <div id="tip" ref={tipRef} className={`tip ${tip ? "show" : ""}`} role="dialog" aria-live="polite">
      <button type="button" className="x" aria-label="Close" onClick={onClose}>
        ×
      </button>
      {entry && (
        <>
          <h5>{entry.t}</h5>
          <p style={{ margin: 0, lineHeight: 1.5 }}>{entry.d}</p>
          <Link
            href={`/glossary/${entry.t[0].match(/[0-9]/) ? "0-9" : entry.t[0].toLowerCase()}#${entry.slug}`}
            style={{ display: "inline-block", marginTop: 8, fontSize: 11, color: "var(--acc)", textDecoration: "underline" }}
          >
            Open in Glossary →
          </Link>
        </>
      )}
    </div>
  );
}

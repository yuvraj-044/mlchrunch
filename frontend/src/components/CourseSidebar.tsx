"use client";

import Link from "next/link";
import React, { useLayoutEffect, useMemo, useRef, useState } from "react";
import { toggleLessonProgress, useProgressSlugs } from "@/lib/progress";
import type { CurriculumPart } from "@/lib/types";

let savedScrollTop = 0;
let savedOpenParts: Record<string, boolean> = {};

interface CourseSidebarProps {
  parts: CurriculumPart[];
  activeSlug: string;
  signedIn: boolean;
  totalLessons: number;
  drawer?: boolean;
  onNavigate?: () => void;
  onLockedClick?: (slug: string) => void;
}

export function CourseSidebar({
  parts,
  activeSlug,
  signedIn,
  totalLessons,
  drawer = false,
  onNavigate,
}: CourseSidebarProps) {
  const [query, setQuery] = useState("");
  const [openMap, setOpenMap] = useState<Record<string, boolean>>(savedOpenParts);
  const treeRef = useRef<HTMLDivElement>(null);
  const doneSlugs = useProgressSlugs();

  useLayoutEffect(() => {
    const el = treeRef.current;
    if (!el) return;
    el.scrollTop = savedScrollTop;
    const activeEl = el.querySelector(".les.active");
    if (activeEl) {
      const box = el.getBoundingClientRect();
      const item = activeEl.getBoundingClientRect();
      if (drawer || item.top < box.top || item.bottom > box.bottom) {
        activeEl.scrollIntoView({ block: "center" });
      }
    }
  }, [drawer, activeSlug]);

  const needle = query.trim().toLowerCase();
  const activePartSlug = useMemo(
    () => parts.find((p) => p.lessons.some((l) => l.slug === activeSlug))?.part_slug,
    [parts, activeSlug]
  );

  const validSlugs = useMemo(
    () => new Set(parts.flatMap((p) => p.lessons.filter((l) => l.slug !== "welcome").map((l) => l.slug))),
    [parts]
  );

  const doneCount = doneSlugs.filter((s) => validSlugs.has(s)).length;

  return (
    <aside className={`sidebar-box ${drawer ? "drawer" : "desktop-only"}`}>
      <div className="search" style={{ display: "flex", alignItems: "center", gap: 6 }}>
        <input
          type="text"
          placeholder="Search (e.g. XGBoost)"
          aria-label="Search lessons"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        {drawer && onNavigate && (
          <button
            type="button"
            className="btn ghost small"
            aria-label="Close course menu"
            onClick={onNavigate}
            style={{ padding: "5px 9px", borderRadius: 8 }}
          >
            ×
          </button>
        )}
      </div>

      <div
        className="tree"
        ref={treeRef}
        onScroll={(e) => {
          savedScrollTop = e.currentTarget.scrollTop;
        }}
      >
        {parts.map((part, pIdx) => {
          const countable = part.lessons.filter((l) => l.slug !== "welcome");
          const partDone = countable.filter((l) => doneSlugs.includes(l.slug)).length;

          const filtered = part.lessons.filter(
            (l) =>
              !needle ||
              l.title.toLowerCase().includes(needle) ||
              l.short_title.toLowerCase().includes(needle) ||
              part.part_title.toLowerCase().includes(needle) ||
              (l.chapter_title || "").toLowerCase().includes(needle)
          );
          if (filtered.length === 0) return null;

          const isOpen = !!needle || (openMap[part.part_slug] ?? (pIdx < 2 || part.part_slug === activePartSlug));
          const partMatch = part.part_title.match(/^Part (\d+): (.*)$/);

          // Group by chapter_title preserving order using stable chapter_slug
          const chapters: Array<{ name: string | null; slug: string | null; rows: typeof filtered }> = [];
          for (const les of filtered) {
            const last = chapters[chapters.length - 1];
            if (!last || last.name !== les.chapter_title) {
              chapters.push({ name: les.chapter_title, slug: les.chapter_slug ?? null, rows: [les] });
            } else {
              last.rows.push(les);
            }
          }

          return (
            <div key={part.part_slug} className={`part ${isOpen ? "open" : ""}`}>
              <div
                className="ph"
                role="button"
                tabIndex={0}
                onClick={() => {
                  setOpenMap((prev) => {
                    const next = { ...prev, [part.part_slug]: !isOpen };
                    savedOpenParts = next;
                    return next;
                  });
                }}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    setOpenMap((prev) => {
                      const next = { ...prev, [part.part_slug]: !isOpen };
                      savedOpenParts = next;
                      return next;
                    });
                  }
                }}
              >
                <span className="chev">▶</span>
                {partMatch ? (
                  <>
                    <span className="pn">{String(partMatch[1]).padStart(2, "0")}</span>
                    <span>{partMatch[2]}</span>
                  </>
                ) : (
                  <span>{part.part_title}</span>
                )}
                <Link
                  href={`/curriculum/${part.part_slug}`}
                  title={`Open ${part.part_title} topic overview`}
                  onClick={(e) => {
                    e.stopPropagation();
                    onNavigate?.();
                  }}
                  style={{
                    marginLeft: "auto",
                    fontSize: 10,
                    color: "var(--acc)",
                    textDecoration: "none",
                    padding: "1px 4px",
                  }}
                >
                  ↗
                </Link>
                <span className="cnt" style={{ marginLeft: 4 }}>
                  {partDone}/{countable.length}
                </span>
              </div>

              <div className="pbody">
                {chapters.map((ch) => (
                  <div key={ch.name ?? "root"}>
                    {ch.name && (
                      ch.slug ? (
                        <Link
                          href={`/curriculum/${part.part_slug}/${ch.slug}`}
                          className="ch"
                          style={{ display: "block", textDecoration: "none", color: "inherit" }}
                          onClick={() => onNavigate?.()}
                        >
                          {ch.name}
                        </Link>
                      ) : (
                        <div className="ch">{ch.name}</div>
                      )
                    )}
                    {ch.rows.map((les) => {
                      const isWelcome = les.slug === "welcome";
                      const isDone = !les.locked && (isWelcome || doneSlugs.includes(les.slug));
                      const isActive = les.slug === activeSlug || (isWelcome && activeSlug === "welcome");

                      return (
                        <Link
                          key={les.slug}
                          href={isWelcome ? "/" : `/learn/${les.slug}`}
                          className={`les ${isActive ? "active" : ""} ${isDone ? "done" : ""}`}
                          onClick={() => {
                            onNavigate?.();
                          }}
                        >
                          <span
                            className={`bul ${les.locked ? "nt" : ""}`}
                            role={les.locked ? undefined : "checkbox"}
                            aria-checked={les.locked ? undefined : isDone}
                            aria-label={
                              les.locked
                                ? undefined
                                : isWelcome
                                  ? "Welcome is always complete"
                                  : `Mark ${les.title} as ${isDone ? "not done" : "done"}`
                            }
                            onClick={(e) => {
                              if (les.locked) return;
                              e.preventDefault();
                              e.stopPropagation();
                              if (!isWelcome) {
                                toggleLessonProgress(les.slug, signedIn);
                              }
                            }}
                          >
                            {isDone ? "✓" : ""}
                          </span>
                          <span className="num">{String(les.local_order).padStart(2, "0")}</span>
                          <span className="tt" title={les.title}>
                            {les.short_title}
                          </span>
                          {les.locked && (
                            <svg className="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} aria-label="Locked">
                              <rect x="4" y="11" width="16" height="10" rx="2" />
                              <path d="M8 11V7a4 4 0 0 1 8 0v4" />
                            </svg>
                          )}
                        </Link>
                      );
                    })}
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>

      <div className="sfoot">
        <span>PROGRESS</span>
        <span>
          {doneCount} / {totalLessons}
        </span>
      </div>
    </aside>
  );
}

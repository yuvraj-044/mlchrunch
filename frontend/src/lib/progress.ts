"use client";

import { useMemo, useSyncExternalStore } from "react";
import { apiFetch } from "./api";
import type { AccountInfo, LastVisitedInfo, LearningProgressState } from "./types";

const STORAGE_KEY = "done";
const OWNER_KEY = "byteml_progress_owner";
const VISIT_KEY = "byteml_last_visited";
const STEPS_KEY = "byteml_lesson_steps";
const QUIZ_KEY = "byteml_quiz_summary";
const EVENT_NAME = "byteml-done";
const EMPTY_JSON = "[]";
const EMPTY_OBJ_JSON = "{}";

function subscribe(callback: () => void) {
  window.addEventListener(EVENT_NAME, callback);
  window.addEventListener("storage", callback);
  return () => {
    window.removeEventListener(EVENT_NAME, callback);
    window.removeEventListener("storage", callback);
  };
}

function getKeySnapshot(key: string, fallback: string): string {
  try {
    return localStorage.getItem(key) ?? fallback;
  } catch {
    return fallback;
  }
}

function emitProgressChange(): void {
  if (typeof window !== "undefined") {
    window.dispatchEvent(new Event(EVENT_NAME));
  }
}

export function readLocalProgress(): string[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function readLocalLessonSteps(): Record<string, number> {
  try {
    const raw = localStorage.getItem(STEPS_KEY);
    const parsed = raw ? JSON.parse(raw) : {};
    return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : {};
  } catch {
    return {};
  }
}

export function applyServerProgressState(state: LearningProgressState, ownerId?: string | null): void {
  try {
    if (ownerId) localStorage.setItem(OWNER_KEY, ownerId);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state.done || []));
    localStorage.setItem(STEPS_KEY, JSON.stringify(state.lesson_steps || {}));
    if (state.last_visited) {
      localStorage.setItem(VISIT_KEY, JSON.stringify(state.last_visited));
    } else {
      localStorage.removeItem(VISIT_KEY);
    }
    if (state.quiz_summary) {
      localStorage.setItem(QUIZ_KEY, JSON.stringify(state.quiz_summary));
    } else {
      localStorage.removeItem(QUIZ_KEY);
    }
  } catch {
    // ignore storage errors
  }
  emitProgressChange();
}

export function clearAccountProgressCache(): void {
  try {
    localStorage.removeItem(STORAGE_KEY);
    localStorage.removeItem(VISIT_KEY);
    localStorage.removeItem(STEPS_KEY);
    localStorage.removeItem(QUIZ_KEY);
    localStorage.setItem(OWNER_KEY, "guest");
  } catch {
    // ignore storage errors
  }
  emitProgressChange();
}

export async function syncProgressForAccount(account: AccountInfo): Promise<void> {
  if (!account.signed_in || !account.user_id) {
    try {
      const prevOwner = localStorage.getItem(OWNER_KEY);
      if (prevOwner && prevOwner !== "guest") {
        clearAccountProgressCache();
      } else if (!prevOwner) {
        localStorage.setItem(OWNER_KEY, "guest");
      }
    } catch {
      // ignore
    }
    return;
  }

  let prevOwner: string | null = null;
  try {
    prevOwner = localStorage.getItem(OWNER_KEY);
  } catch {
    // ignore
  }

  try {
    const serverState = await apiFetch<LearningProgressState>("/api/v1/progress");
    const guestDone = prevOwner === "guest" ? readLocalProgress() : [];

    // Only carry over anonymous guest progress if signing into a fresh account with 0 DB progress
    if (prevOwner === "guest" && serverState.done.length === 0 && guestDone.length > 0) {
      const merged = await apiFetch<LearningProgressState>("/api/v1/progress", {
        method: "PUT",
        body: JSON.stringify({ done: guestDone }),
      });
      applyServerProgressState(merged, account.user_id);
      return;
    }

    applyServerProgressState(serverState, account.user_id);
  } catch {
    // ignore network failure during initial hydration
  }
}

export function writeProgress(done: string[], syncServer: boolean, signedIn: boolean): Promise<void> {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(done));
  } catch {
    // ignore storage errors
  }
  emitProgressChange();

  if (syncServer && signedIn) {
    return apiFetch<LearningProgressState>("/api/v1/progress", {
      method: "PUT",
      body: JSON.stringify({ done }),
    })
      .then((res) => {
        applyServerProgressState(res);
      })
      .catch(() => {});
  }
  return Promise.resolve();
}

export function toggleLessonProgress(slug: string, signedIn: boolean): string[] {
  const current = readLocalProgress();
  const next = current.includes(slug) ? current.filter((x) => x !== slug) : [...current, slug];
  void writeProgress(next, true, signedIn);
  return next;
}

export function markLessonCompleted(slug: string, signedIn: boolean): Promise<void> {
  const current = readLocalProgress();
  if (!current.includes(slug)) {
    return writeProgress([...current, slug], true, signedIn);
  }
  return Promise.resolve();
}

export function recordLessonVisit(
  lesson: { slug: string; title: string; part_slug?: string; part_title?: string; total_steps?: number },
  step: number,
  signedIn: boolean
): void {
  const visit: LastVisitedInfo = {
    slug: lesson.slug,
    title: lesson.title,
    part_slug: lesson.part_slug,
    part_title: lesson.part_title,
    step,
    total_steps: lesson.total_steps,
  };
  try {
    localStorage.setItem(VISIT_KEY, JSON.stringify(visit));
    const stepsMap = readLocalLessonSteps();
    stepsMap[lesson.slug] = step;
    localStorage.setItem(STEPS_KEY, JSON.stringify(stepsMap));
  } catch {
    // ignore
  }
  emitProgressChange();

  if (signedIn) {
    apiFetch<LearningProgressState>("/api/v1/progress/visit", {
      method: "POST",
      body: JSON.stringify({ lesson_slug: lesson.slug, step }),
    })
      .then((res) => applyServerProgressState(res))
      .catch(() => {});
  }
}

export function useProgressSlugs(): string[] {
  const raw = useSyncExternalStore(
    subscribe,
    () => getKeySnapshot(STORAGE_KEY, EMPTY_JSON),
    () => EMPTY_JSON
  );
  return useMemo(() => {
    try {
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }, [raw]);
}

export function useLastVisited(): LastVisitedInfo | null {
  const raw = useSyncExternalStore(
    subscribe,
    () => getKeySnapshot(VISIT_KEY, ""),
    () => ""
  );
  return useMemo(() => {
    if (!raw) return null;
    try {
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed.slug === "string" ? (parsed as LastVisitedInfo) : null;
    } catch {
      return null;
    }
  }, [raw]);
}

export function useQuizSummary(): LearningProgressState["quiz_summary"] | null {
  const raw = useSyncExternalStore(
    subscribe,
    () => getKeySnapshot(QUIZ_KEY, EMPTY_OBJ_JSON),
    () => EMPTY_OBJ_JSON
  );
  return useMemo(() => {
    try {
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed.total_exercises === "number"
        ? (parsed as LearningProgressState["quiz_summary"])
        : null;
    } catch {
      return null;
    }
  }, [raw]);
}

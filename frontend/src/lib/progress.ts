"use client";

import { useMemo, useSyncExternalStore } from "react";
import { apiFetch } from "./api";

const STORAGE_KEY = "done";
const EVENT_NAME = "byteml-done";
const EMPTY_JSON = "[]";

function subscribe(callback: () => void) {
  window.addEventListener(EVENT_NAME, callback);
  window.addEventListener("storage", callback);
  return () => {
    window.removeEventListener(EVENT_NAME, callback);
    window.removeEventListener("storage", callback);
  };
}

function getSnapshot(): string {
  try {
    return localStorage.getItem(STORAGE_KEY) ?? EMPTY_JSON;
  } catch {
    return EMPTY_JSON;
  }
}

function getServerSnapshot(): string {
  return EMPTY_JSON;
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

export function writeProgress(done: string[], syncServer: boolean, signedIn: boolean): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(done));
  } catch {
    // ignore storage errors
  }
  window.dispatchEvent(new Event(EVENT_NAME));

  if (syncServer && signedIn) {
    apiFetch<{ done: string[] }>("/api/v1/progress", {
      method: "PUT",
      body: JSON.stringify({ done }),
    }).catch(() => {});
  }
}

export function toggleLessonProgress(slug: string, signedIn: boolean): string[] {
  const current = readLocalProgress();
  const next = current.includes(slug) ? current.filter((x) => x !== slug) : [...current, slug];
  writeProgress(next, true, signedIn);
  return next;
}

export function markLessonCompleted(slug: string, signedIn: boolean): void {
  const current = readLocalProgress();
  if (!current.includes(slug)) {
    writeProgress([...current, slug], true, signedIn);
  }
}

export function useProgressSlugs(): string[] {
  const raw = useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
  return useMemo(() => {
    try {
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }, [raw]);
}

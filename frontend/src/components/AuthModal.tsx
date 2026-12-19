"use client";

import React, { useState } from "react";
import { apiFetch, setStoredToken } from "@/lib/api";
import type { AccountInfo } from "@/lib/types";

interface AuthModalProps {
  open: boolean;
  onClose: () => void;
  onAuthenticated: (account: AccountInfo) => void;
}

export function AuthModal({ open, onClose, onAuthenticated }: AuthModalProps) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  if (!open) return null;

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const endpoint = mode === "login" ? "/api/v1/auth/login" : "/api/v1/auth/register";
      const body = mode === "login" ? { email, password } : { email, password, display_name: displayName };
      const res = await apiFetch<{ token: string; account: AccountInfo }>(endpoint, {
        method: "POST",
        body: JSON.stringify(body),
      });
      setStoredToken(res.token);
      onAuthenticated(res.account);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setBusy(false);
    }
  }

  async function handleDemo(tier: "free" | "pro") {
    setBusy(true);
    setError("");
    try {
      const res = await apiFetch<{ token: string; account: AccountInfo }>("/api/v1/auth/demo", {
        method: "POST",
        body: JSON.stringify({ tier }),
      });
      setStoredToken(res.token);
      onAuthenticated(res.account);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Demo sign-in failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div
      className="modal show"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="box" role="dialog" aria-modal="true" aria-labelledby="auth-modal-title">
        <h3 id="auth-modal-title" style={{ margin: "0 0 6px", fontSize: 18, fontWeight: 800 }}>
          {mode === "login" ? "Sign in to ByteML" : "Create your ByteML account"}
        </h3>
        <p style={{ margin: "0 0 16px", fontSize: 12, color: "var(--mut)" }}>
          Sync lesson progress, workspace datasets, notes, and Pro access across devices.
        </p>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginBottom: 14 }}>
          <button type="button" className="btn small" disabled={busy} onClick={() => handleDemo("pro")}>
            Demo Pro User
          </button>
          <button type="button" className="btn ghost small" disabled={busy} onClick={() => handleDemo("free")}>
            Demo Free User
          </button>
        </div>

        <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          {mode === "register" && (
            <input
              type="text"
              placeholder="Display name"
              required
              value={displayName}
              onChange={(e) => setDisplayName(e.target.value)}
              style={{
                padding: "9px 11px",
                borderRadius: 9,
                border: "1.5px solid var(--ink)",
                background: "var(--panel2)",
                fontFamily: "var(--mono)",
                fontSize: 12,
              }}
            />
          )}
          <input
            type="email"
            placeholder="Email address"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            style={{
              padding: "9px 11px",
              borderRadius: 9,
              border: "1.5px solid var(--ink)",
              background: "var(--panel2)",
              fontFamily: "var(--mono)",
              fontSize: 12,
            }}
          />
          <input
            type="password"
            placeholder="Password (min 6 chars)"
            required
            minLength={6}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={{
              padding: "9px 11px",
              borderRadius: 9,
              border: "1.5px solid var(--ink)",
              background: "var(--panel2)",
              fontFamily: "var(--mono)",
              fontSize: 12,
            }}
          />

          {error && <div style={{ fontSize: 12, color: "var(--acc)", fontWeight: 700 }}>{error}</div>}

          <button type="submit" className="btn cta" disabled={busy}>
            {busy ? "Working..." : mode === "login" ? "Sign in" : "Create account"}
          </button>
        </form>

        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 14, fontSize: 12 }}>
          <button
            type="button"
            onClick={() => {
              setMode(mode === "login" ? "register" : "login");
              setError("");
            }}
            style={{ background: "none", border: 0, color: "var(--acc)", cursor: "pointer", fontFamily: "var(--mono)", fontWeight: 700 }}
          >
            {mode === "login" ? "Need an account? Register" : "Already have an account? Sign in"}
          </button>
          <button type="button" className="btn ghost small" onClick={onClose}>
            Cancel
          </button>
        </div>
      </div>
    </div>
  );
}

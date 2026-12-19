"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import React, { useState } from "react";
import { SimpleHeader } from "@/components/SimpleHeader";
import { apiFetch, setStoredToken } from "@/lib/api";
import type { AccountInfo } from "@/lib/types";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await apiFetch<{ token: string; account: AccountInfo }>("/api/v1/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setStoredToken(res.token);
      router.push("/");
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in failed");
      setBusy(false);
    }
  }

  async function demo(tier: "free" | "pro") {
    setBusy(true);
    const res = await apiFetch<{ token: string }>("/api/v1/auth/demo", {
      method: "POST",
      body: JSON.stringify({ tier }),
    });
    setStoredToken(res.token);
    router.push("/");
    router.refresh();
  }

  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader ctaHref="/" ctaLabel="Back to course" />
      <main style={{ maxWidth: 420, width: "100%", margin: "48px auto", padding: "0 16px" }}>
        <div className="card">
          <h1 style={{ margin: "0 0 6px", fontSize: 22, fontWeight: 800 }}>Sign in to ByteML</h1>
          <p style={{ margin: "0 0 16px", fontSize: 12, color: "var(--mut)" }}>Quick demo logins or email/password sign-in.</p>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginBottom: 14 }}>
            <button type="button" className="btn small" disabled={busy} onClick={() => demo("pro")}>Demo Pro</button>
            <button type="button" className="btn ghost small" disabled={busy} onClick={() => demo("free")}>Demo Free</button>
          </div>
          <form onSubmit={onSubmit} style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            <input type="email" required placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} style={{ padding: 9, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }} />
            <input type="password" required placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} style={{ padding: 9, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }} />
            {error && <div style={{ color: "var(--acc)", fontSize: 12, fontWeight: 700 }}>{error}</div>}
            <button type="submit" className="btn cta" disabled={busy}>Sign in</button>
          </form>
          <p style={{ marginTop: 12, fontSize: 12 }}>
            No account? <Link href="/register" style={{ color: "var(--acc)", textDecoration: "underline" }}>Register</Link>
          </p>
        </div>
      </main>
    </div>
  );
}

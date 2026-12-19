"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import React, { useState } from "react";
import { SimpleHeader } from "@/components/SimpleHeader";
import { apiFetch, setStoredToken } from "@/lib/api";

export default function RegisterPage() {
  const router = useRouter();
  const [displayName, setDisplayName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await apiFetch<{ token: string }>("/api/v1/auth/register", {
        method: "POST",
        body: JSON.stringify({ display_name: displayName, email, password }),
      });
      setStoredToken(res.token);
      router.push("/");
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed");
      setBusy(false);
    }
  }

  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader ctaHref="/" ctaLabel="Back to course" />
      <main style={{ maxWidth: 420, width: "100%", margin: "48px auto", padding: "0 16px" }}>
        <div className="card">
          <h1 style={{ margin: "0 0 6px", fontSize: 22, fontWeight: 800 }}>Create ByteML Account</h1>
          <form onSubmit={onSubmit} style={{ display: "flex", flexDirection: "column", gap: 10, marginTop: 14 }}>
            <input type="text" required placeholder="Display Name" value={displayName} onChange={(e) => setDisplayName(e.target.value)} style={{ padding: 9, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }} />
            <input type="email" required placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} style={{ padding: 9, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }} />
            <input type="password" required minLength={6} placeholder="Password (min 6 chars)" value={password} onChange={(e) => setPassword(e.target.value)} style={{ padding: 9, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }} />
            {error && <div style={{ color: "var(--acc)", fontSize: 12, fontWeight: 700 }}>{error}</div>}
            <button type="submit" className="btn cta" disabled={busy}>Create Account</button>
          </form>
          <p style={{ marginTop: 12, fontSize: 12 }}>
            Already registered? <Link href="/login" style={{ color: "var(--acc)", textDecoration: "underline" }}>Sign in</Link>
          </p>
        </div>
      </main>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import React, { Suspense, useState } from "react";
import { SimpleHeader } from "@/components/SimpleHeader";
import { apiFetch } from "@/lib/api";

function SandboxCheckoutBody() {
  const params = useSearchParams();
  const router = useRouter();
  const sessionId = params.get("session_id") || "";
  const rawNext = params.get("next") || "";
  const nextPath = rawNext.startsWith("/learn/") ? rawNext : "/learn/statistics-for-ml-expectation-variance-clt-mle";
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState(false);

  async function confirmPayment() {
    setBusy(true);
    setError("");
    try {
      await apiFetch("/api/v1/checkout/sandbox/confirm", {
        method: "POST",
        body: JSON.stringify({ session_id: sessionId }),
      });
      setDone(true);
      setTimeout(() => {
        router.push(nextPath);
        router.refresh();
      }, 800);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Confirmation failed");
      setBusy(false);
    }
  }

  return (
    <main style={{ maxWidth: 520, width: "100%", margin: "48px auto", padding: "0 16px" }}>
      <div className="card">
        <span className="pill m" style={{ marginBottom: 10 }}>Local Sandbox Checkout</span>
        <h1 style={{ margin: "0 0 8px", fontSize: 22, fontWeight: 800 }}>Complete ByteML Lifetime Pro</h1>
        <p style={{ margin: "0 0 16px", fontSize: 12, color: "var(--mut)", lineHeight: 1.6 }}>
          `STRIPE_SECRET_KEY` is not set, so ByteML is running its deterministic sandbox checkout flow. Confirming below executes the real backend entitlement upgrade and unlocks all 110 lessons for your account.
        </p>
        <div style={{ padding: 10, borderRadius: 8, background: "var(--panel2)", fontSize: 11, marginBottom: 16 }}>
          Session ID: <code>{sessionId || "missing"}</code>
        </div>
        {error && <div style={{ color: "var(--acc)", fontSize: 12, fontWeight: 700, marginBottom: 10 }}>{error}</div>}
        {done ? (
          <div style={{ color: "var(--ok)", fontWeight: 800, fontSize: 14 }}>
            Pro unlocked! Redirecting to previously gated lesson...
          </div>
        ) : (
          <div style={{ display: "flex", gap: 10 }}>
            <button type="button" className="btn cta" disabled={busy || !sessionId} onClick={confirmPayment}>
              {busy ? "Unlocking..." : "Confirm Sandbox Payment ($9.99)"}
            </button>
            <Link href="/" className="btn ghost">Cancel</Link>
          </div>
        )}
      </div>
    </main>
  );
}

export default function SandboxCheckoutPage() {
  return (
    <div style={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <SimpleHeader ctaHref="/" ctaLabel="Back to course" />
      <Suspense fallback={<div style={{ padding: 40, textAlign: "center" }}>Loading checkout...</div>}>
        <SandboxCheckoutBody />
      </Suspense>
    </div>
  );
}

"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import React, { useState } from "react";
import { apiFetch } from "@/lib/api";
import type { AccountInfo } from "@/lib/types";

interface PaywallModalProps {
  open: boolean;
  onClose: () => void;
  account: AccountInfo;
  onOpenAuth: () => void;
}

export function PaywallModal({ open, onClose, account, onOpenAuth }: PaywallModalProps) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  if (!open) return null;

  async function handleCheckout() {
    if (!account.signed_in) {
      onClose();
      onOpenAuth();
      return;
    }
    setBusy(true);
    setError("");
    try {
      const res = await apiFetch<{ session_id: string; checkout_url: string; provider: string }>("/api/v1/checkout", {
        method: "POST",
      });
      if (res.provider === "sandbox") {
        onClose();
        const curPath =
          typeof window !== "undefined" && window.location.pathname.startsWith("/learn/")
            ? `&next=${encodeURIComponent(window.location.pathname)}`
            : "";
        router.push(`/checkout/sandbox?session_id=${encodeURIComponent(res.session_id)}${curPath}`);
      } else {
        window.location.href = res.checkout_url;
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not start checkout");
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
      <div className="box" role="dialog" aria-modal="true" aria-labelledby="paywall-title">
        <h3 id="paywall-title" style={{ margin: "0 0 6px", fontSize: 18, fontWeight: 800 }}>
          Unlock the full 110-lesson course
        </h3>
        <p style={{ margin: "0 0 12px", fontSize: 12, color: "var(--mut)" }}>
          Intro and Regression Basics are free. Unlock all 12 parts with a single lifetime payment.
        </p>

        <div style={{ fontSize: 24, fontWeight: 800, marginBottom: 12 }}>
          <s style={{ color: "var(--mut)", fontSize: 16, marginRight: 8 }}>{account.was_price_display}</s>
          {account.price_display}{" "}
          <small style={{ fontSize: 12, fontWeight: 600, color: "var(--mut)" }}>lifetime</small>
        </div>

        <ul style={{ margin: "0 0 16px", paddingLeft: 18, fontSize: 12, display: "flex", flexDirection: "column", gap: 6 }}>
          <li>110 animated lessons across 12 AI/ML parts</li>
          <li>Classical ML, Deep Learning, LLMs, CUDA &amp; ML Compilers</li>
          <li>ML System Design interview case studies &amp; AI drills</li>
          <li>Unlimited study workspaces &amp; dataset profiling</li>
        </ul>

        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          <button type="button" className="btn cta" disabled={busy} onClick={handleCheckout}>
            {busy ? "Preparing checkout..." : account.signed_in ? `Unlock Lifetime Pro (${account.price_display})` : "Sign in to continue"}
          </button>
          <button type="button" className="btn ghost" onClick={onClose}>
            Maybe later
          </button>
        </div>

        {error && <div style={{ marginTop: 10, fontSize: 12, color: "var(--acc)", fontWeight: 700 }}>{error}</div>}

        <p style={{ margin: "12px 0 0", fontSize: 11, color: "var(--mut)" }}>
          {account.signed_in ? `Signed in as ${account.email}. ` : "Sign in first so Pro follows your account. "}
          By paying you agree to the <Link href="/terms" style={{ textDecoration: "underline" }}>Terms</Link> and{" "}
          <Link href="/refund" style={{ textDecoration: "underline" }}>Refund policy</Link>.
        </p>
      </div>
    </div>
  );
}

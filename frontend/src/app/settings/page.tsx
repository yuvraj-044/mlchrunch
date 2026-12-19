"use client";

import React, { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import type { AccountInfo, CurriculumResponse } from "@/lib/types";

interface BillingResponse {
  plan: string;
  paid: boolean;
  purchased_at: string | null;
  orders: Array<{
    id: string;
    provider: string;
    external_session_id: string;
    status: string;
    amount_cents: number;
    currency: string;
    created_at: string;
  }>;
}

export default function SettingsPage() {
  const [account, setAccount] = useState<AccountInfo>({
    signed_in: false, plan: "free", paid: false, theme: "light", preferred_ai_provider: "local-rag", price_display: "$9.99", was_price_display: "$19.99", is_demo: false,
  });
  const [curriculum, setCurriculum] = useState<CurriculumResponse | null>(null);
  const [billing, setBilling] = useState<BillingResponse | null>(null);
  const [displayName, setDisplayName] = useState("");
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [provider, setProvider] = useState("local-rag");
  const [msg, setMsg] = useState("");

  useEffect(() => {
    apiFetch<CurriculumResponse>("/api/v1/curriculum").then(setCurriculum).catch(() => {});
    apiFetch<AccountInfo>("/api/v1/auth/me")
      .then((me) => {
        setAccount(me);
        setDisplayName(me.display_name || "");
        setTheme(me.theme);
        setProvider(me.preferred_ai_provider);
        if (me.signed_in) {
          apiFetch<BillingResponse>("/api/v1/billing/orders").then(setBilling).catch(() => {});
        }
      })
      .catch(() => {});
  }, []);

  async function saveProfile(e: React.FormEvent) {
    e.preventDefault();
    const updated = await apiFetch<AccountInfo>("/api/v1/auth/profile", {
      method: "PATCH",
      body: JSON.stringify({ display_name: displayName, theme, preferred_ai_provider: provider }),
    });
    setAccount(updated);
    document.documentElement.setAttribute("data-theme", updated.theme);
    localStorage.setItem("theme", updated.theme);
    setMsg("Profile saved.");
  }

  return (
    <AppShell
      initialAccount={account}
      parts={curriculum?.parts || []}
      totalLessons={curriculum?.total_lessons || 110}
      showSidebar={false}
    >
      {({ account: liveAcc, openAuth, openPaywall }) => (
        <main className="main-scroll" style={{ maxWidth: 880, width: "100%", margin: "0 auto", paddingBottom: 40 }}>
          <div className="card" style={{ marginBottom: 16 }}>
            <h1 style={{ margin: "0 0 6px", fontSize: 24, fontWeight: 800 }}>Account Settings &amp; Billing</h1>
            <p style={{ margin: 0, fontSize: 12, color: "var(--mut)" }}>
              Manage profile preferences, default AI tutor provider, and Lifetime Pro entitlement.
            </p>
          </div>

          {!liveAcc.signed_in ? (
            <div className="card" style={{ textAlign: "center", padding: 32 }}>
              <button type="button" className="btn cta" onClick={openAuth}>
                Sign in to manage settings
              </button>
            </div>
          ) : (
            <div style={{ display: "grid", gap: 16 }}>
              <form onSubmit={saveProfile} className="card" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                <h2 style={{ margin: 0, fontSize: 16, fontWeight: 800 }}>Profile &amp; Preferences</h2>
                <label style={{ fontSize: 12 }}>
                  <div style={{ fontWeight: 700, marginBottom: 4 }}>Display Name</div>
                  <input
                    type="text"
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                    style={{ width: "100%", padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)" }}
                  />
                </label>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                  <label style={{ fontSize: 12 }}>
                    <div style={{ fontWeight: 700, marginBottom: 4 }}>Default Theme</div>
                    <select
                      value={theme}
                      onChange={(e) => setTheme(e.target.value as "light" | "dark")}
                      style={{ width: "100%", padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)" }}
                    >
                      <option value="light">Light</option>
                      <option value="dark">Dark</option>
                    </select>
                  </label>
                  <label style={{ fontSize: 12 }}>
                    <div style={{ fontWeight: 700, marginBottom: 4 }}>Preferred AI Provider</div>
                    <select
                      value={provider}
                      onChange={(e) => setProvider(e.target.value)}
                      style={{ width: "100%", padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)" }}
                    >
                      <option value="local-rag">Local Curriculum RAG</option>
                      <option value="huggingface">Hugging Face</option>
                      <option value="openai-compatible">OpenAI-Compatible</option>
                    </select>
                  </label>
                </div>
                <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
                  <button type="submit" className="btn small">Save Preferences</button>
                  {msg && <span style={{ fontSize: 12, color: "var(--ok)", fontWeight: 700 }}>{msg}</span>}
                </div>
              </form>

              <section className="card">
                <h2 style={{ margin: "0 0 8px", fontSize: 16, fontWeight: 800 }}>Plan &amp; Entitlement</h2>
                <p style={{ margin: "0 0 12px", fontSize: 13 }}>
                  Current Plan: <b>{liveAcc.paid ? "Lifetime Pro (All 110 Lessons Unlocked)" : "Free Tier (8 Lessons Unlocked)"}</b>
                </p>
                {!liveAcc.paid && (
                  <button type="button" className="btn cta" onClick={openPaywall}>
                    Upgrade to Lifetime Pro ({liveAcc.price_display})
                  </button>
                )}

                {billing && billing.orders.length > 0 && (
                  <div style={{ marginTop: 16 }}>
                    <h3 style={{ fontSize: 13, fontWeight: 800, marginBottom: 8 }}>Payment Orders</h3>
                    {billing.orders.map((o) => (
                      <div key={o.id} style={{ padding: 10, borderRadius: 8, background: "var(--panel2)", border: "1px solid var(--line)", fontSize: 12, marginBottom: 6 }}>
                        <b>{o.provider.toUpperCase()}</b> · {o.status} · ${(o.amount_cents / 100).toFixed(2)} {o.currency.toUpperCase()} · Session `{o.external_session_id}`
                      </div>
                    ))}
                  </div>
                )}
              </section>
            </div>
          )}
        </main>
      )}
    </AppShell>
  );
}

"use client";

import React, { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import type { AccountInfo, CurriculumResponse } from "@/lib/types";

interface IntegrationsResponse {
  ai_providers: Array<{
    id: string;
    name: string;
    configured: boolean;
    requires_key: boolean;
    default_model: string;
    notes: string;
    user_config: { model_name: string; endpoint_url: string; is_enabled: boolean } | null;
  }>;
  platform_integrations: Array<{
    id: string;
    name: string;
    configured: boolean;
    mode: string;
  }>;
}

export default function IntegrationsPage() {
  const [account, setAccount] = useState<AccountInfo>({
    signed_in: false, plan: "free", paid: false, theme: "light", preferred_ai_provider: "local-rag", price_display: "$9.99", was_price_display: "$19.99", is_demo: false,
  });
  const [curriculum, setCurriculum] = useState<CurriculumResponse | null>(null);
  const [data, setData] = useState<IntegrationsResponse | null>(null);
  const [hfModel, setHfModel] = useState("Qwen/Qwen2.5-7B-Instruct");
  const [oaEndpoint, setOaEndpoint] = useState("");
  const [oaModel, setOaModel] = useState("gpt-4o-mini");
  const [savedMsg, setSavedMsg] = useState("");

  useEffect(() => {
    apiFetch<AccountInfo>("/api/v1/auth/me").then(setAccount).catch(() => {});
    apiFetch<CurriculumResponse>("/api/v1/curriculum").then(setCurriculum).catch(() => {});
    apiFetch<IntegrationsResponse>("/api/v1/integrations")
      .then((res) => {
        setData(res);
        const hf = res.ai_providers.find((p) => p.id === "huggingface");
        if (hf?.user_config?.model_name) setHfModel(hf.user_config.model_name);
        const oa = res.ai_providers.find((p) => p.id === "openai-compatible");
        if (oa?.user_config?.endpoint_url) setOaEndpoint(oa.user_config.endpoint_url);
        if (oa?.user_config?.model_name) setOaModel(oa.user_config.model_name);
      })
      .catch(() => {});
  }, []);

  async function saveProvider(provider: "huggingface" | "openai-compatible", modelName: string, endpointUrl = "") {
    await apiFetch("/api/v1/integrations", {
      method: "PUT",
      body: JSON.stringify({ provider, model_name: modelName, endpoint_url: endpointUrl, is_enabled: true }),
    });
    setSavedMsg(`Saved ${provider} settings.`);
  }

  return (
    <AppShell
      initialAccount={account}
      parts={curriculum?.parts || []}
      totalLessons={curriculum?.total_lessons || 110}
      showSidebar={false}
    >
      {({ account: liveAcc, openAuth }) => (
        <main className="main-scroll" style={{ maxWidth: 940, width: "100%", margin: "0 auto", paddingBottom: 40 }}>
          <div className="card" style={{ marginBottom: 16 }}>
            <h1 style={{ margin: "0 0 6px", fontSize: 24, fontWeight: 800 }}>Integrations &amp; Provider Configuration</h1>
            <p style={{ margin: 0, fontSize: 12, color: "var(--mut)" }}>
              Inspect active backend integrations (Supabase, Stripe, Hugging Face, OpenAI-compatible) and configure per-user AI model settings.
            </p>
          </div>

          {data && (
            <div style={{ display: "grid", gap: 16 }}>
              <section className="card">
                <h2 style={{ margin: "0 0 12px", fontSize: 16, fontWeight: 800 }}>Platform Infrastructure</h2>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))", gap: 10 }}>
                  {data.platform_integrations.map((p) => (
                    <div key={p.id} style={{ padding: 12, borderRadius: 10, border: "1.5px solid var(--ink)", background: "var(--panel2)" }}>
                      <div style={{ fontWeight: 800, fontSize: 13 }}>{p.name}</div>
                      <div style={{ fontSize: 12, color: "var(--mut)", marginTop: 4 }}>
                        Mode: <b>{p.mode}</b> · Env configured: <b>{p.configured ? "Yes" : "Fallback active"}</b>
                      </div>
                    </div>
                  ))}
                </div>
              </section>

              <section className="card">
                <h2 style={{ margin: "0 0 12px", fontSize: 16, fontWeight: 800 }}>AI Providers</h2>
                <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                  {data.ai_providers.map((p) => (
                    <div key={p.id} style={{ padding: 12, borderRadius: 10, border: "1.5px solid var(--ink)", background: "var(--panel2)" }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                        <b>{p.name}</b>
                        <span className={`pill ${p.configured ? "g" : "m"}`}>{p.configured ? "Ready" : "Requires env key"}</span>
                      </div>
                      <p style={{ margin: "6px 0 0", fontSize: 12, color: "var(--mut)" }}>{p.notes}</p>
                    </div>
                  ))}
                </div>

                {!liveAcc.signed_in ? (
                  <div style={{ marginTop: 14 }}>
                    <button type="button" className="btn small" onClick={openAuth}>Sign in to save custom model settings</button>
                  </div>
                ) : (
                  <div style={{ display: "grid", gap: 12, marginTop: 16, paddingTop: 14, borderTop: "1px solid var(--line)" }}>
                    <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
                      <input
                        type="text"
                        value={hfModel}
                        onChange={(e) => setHfModel(e.target.value)}
                        placeholder="Hugging Face model ID"
                        style={{ flex: 1, minWidth: 240, padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }}
                      />
                      <button type="button" className="btn small" onClick={() => saveProvider("huggingface", hfModel)}>
                        Save HF Model
                      </button>
                    </div>
                    <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
                      <input
                        type="text"
                        value={oaEndpoint}
                        onChange={(e) => setOaEndpoint(e.target.value)}
                        placeholder="OpenAI-compatible base URL (e.g. http://localhost:11434/v1)"
                        style={{ flex: 1, minWidth: 240, padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }}
                      />
                      <input
                        type="text"
                        value={oaModel}
                        onChange={(e) => setOaModel(e.target.value)}
                        placeholder="Model name"
                        style={{ width: 180, padding: 8, borderRadius: 8, border: "1.5px solid var(--ink)", background: "var(--panel2)", fontFamily: "var(--mono)", fontSize: 12 }}
                      />
                      <button type="button" className="btn small" onClick={() => saveProvider("openai-compatible", oaModel, oaEndpoint)}>
                        Save Endpoint
                      </button>
                    </div>
                    {savedMsg && <div style={{ fontSize: 12, color: "var(--ok)", fontWeight: 700 }}>{savedMsg}</div>}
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

"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import React, { useEffect, useState } from "react";
import { apiFetch, setStoredToken } from "@/lib/api";
import { readLocalProgress, useProgressSlugs, writeProgress } from "@/lib/progress";
import type { AccountInfo, CurriculumPart } from "@/lib/types";
import { AuthModal } from "./AuthModal";
import { BrandLogo } from "./BrandLogo";
import { CourseSidebar } from "./CourseSidebar";
import { FaqModal } from "./FaqModal";
import { PaywallModal } from "./PaywallModal";

interface AppShellProps {
  initialAccount: AccountInfo;
  parts?: CurriculumPart[];
  totalLessons?: number;
  activeSlug?: string;
  welcomeMode?: boolean;
  showSidebar?: boolean;
  children: (ctx: {
    account: AccountInfo;
    openAuth: () => void;
    openPaywall: () => void;
    refreshAccount: () => Promise<void>;
  }) => React.ReactNode;
}

export function AppShell({
  initialAccount,
  parts = [],
  totalLessons = 110,
  activeSlug = "welcome",
  welcomeMode = false,
  showSidebar = true,
  children,
}: AppShellProps) {
  const pathname = usePathname();
  const router = useRouter();
  const [account, setAccount] = useState<AccountInfo>(initialAccount);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [authOpen, setAuthOpen] = useState(false);
  const [paywallOpen, setPaywallOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const [toolsOpen, setToolsOpen] = useState(false);
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const doneSlugs = useProgressSlugs();

  useEffect(() => {
    const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
    setTheme(cur);
  }, []);

  useEffect(() => {
    setAccount(initialAccount);
  }, [initialAccount]);

  useEffect(() => {
    if (!account.signed_in) return;
    let cancelled = false;
    apiFetch<{ done: string[] }>("/api/v1/progress")
      .then((res) => {
        if (cancelled) return;
        if (Array.isArray(res.done) && res.done.length > 0) {
          writeProgress(res.done, false, true);
        } else {
          const local = readLocalProgress();
          if (local.length > 0) {
            writeProgress(local, true, true);
          }
        }
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, [account.signed_in]);

  async function refreshAccount() {
    try {
      const next = await apiFetch<AccountInfo>("/api/v1/auth/me");
      setAccount(next);
      router.refresh();
    } catch {
      // ignore
    }
  }

  function toggleTheme() {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    document.documentElement.setAttribute("data-theme", next);
    try {
      localStorage.setItem("theme", next);
    } catch {
      // ignore
    }
    if (account.signed_in) {
      apiFetch<AccountInfo>("/api/v1/auth/profile", {
        method: "PATCH",
        body: JSON.stringify({ theme: next }),
      }).catch(() => {});
    }
  }

  async function handleSignOut() {
    await apiFetch("/api/v1/auth/signout", { method: "POST" }).catch(() => {});
    setStoredToken(null);
    setMenuOpen(false);
    setAccount({ ...account, signed_in: false, user_id: null, email: null, display_name: null, plan: "free", paid: false });
    router.refresh();
  }

  const pct = totalLessons > 0 ? Math.min(100, Math.round((doneSlugs.length / totalLessons) * 100)) : 0;

  return (
    <div className="appshell">
      <header className="topbar">
        {showSidebar && (
          <button
            type="button"
            className="navbtn"
            aria-label="Open course menu"
            aria-expanded={drawerOpen}
            onClick={() => setDrawerOpen(true)}
          >
            <svg viewBox="0 0 24 24" width={18} height={18} fill="none" stroke="currentColor" strokeWidth={2}>
              <path d="M4 7h16M4 12h16M4 17h16" />
            </svg>
          </button>
        )}

        <Link href="/" className="brand">
          <BrandLogo size={32} />
          <span>
            Byte<span style={{ color: "var(--acc)" }}>ML</span>
          </span>
        </Link>

        <nav className="nav-links" aria-label="Primary navigation">
          <Link href="/" className={`nav-pill ${pathname === "/" || pathname.startsWith("/learn") ? "active" : ""}`}>
            Learn
          </Link>
          <Link href="/curriculum" className={`nav-pill ${pathname.startsWith("/curriculum") ? "active" : ""}`}>
            Curriculum
          </Link>
          <Link href="/glossary" className={`nav-pill ${pathname.startsWith("/glossary") ? "active" : ""}`}>
            Glossary
          </Link>
          <div style={{ position: "relative" }}>
            <button
              type="button"
              className={`nav-pill ${
                ["/workspace", "/ai-tutor", "/history", "/integrations", "/settings"].some((p) => pathname.startsWith(p))
                  ? "active"
                  : ""
              }`}
              style={{ background: toolsOpen ? "var(--panel2)" : "transparent", cursor: "pointer", fontFamily: "var(--mono)" }}
              aria-expanded={toolsOpen}
              onClick={() => setToolsOpen((v) => !v)}
            >
              Tools ▾
            </button>
            {toolsOpen && (
              <div
                role="menu"
                style={{
                  position: "absolute",
                  left: 0,
                  top: "calc(100% + 8px)",
                  width: 190,
                  background: "var(--panel)",
                  border: "1.5px solid var(--ink)",
                  borderRadius: 12,
                  boxShadow: "var(--shadow)",
                  padding: 8,
                  zIndex: 90,
                  display: "flex",
                  flexDirection: "column",
                  gap: 4,
                  fontSize: 12,
                }}
              >
                <Link href="/workspace" onClick={() => setToolsOpen(false)} style={{ padding: "5px 8px", borderRadius: 6 }}>
                  Workspace &amp; Datasets
                </Link>
                <Link href="/ai-tutor" onClick={() => setToolsOpen(false)} style={{ padding: "5px 8px", borderRadius: 6 }}>
                  AI Tutor
                </Link>
                <Link href="/history" onClick={() => setToolsOpen(false)} style={{ padding: "5px 8px", borderRadius: 6 }}>
                  Execution History
                </Link>
                <Link href="/integrations" onClick={() => setToolsOpen(false)} style={{ padding: "5px 8px", borderRadius: 6 }}>
                  Integrations
                </Link>
                <Link href="/settings" onClick={() => setToolsOpen(false)} style={{ padding: "5px 8px", borderRadius: 6 }}>
                  Settings
                </Link>
              </div>
            )}
          </div>
        </nav>

        <div className="sp" />

        <div className="hright">
          <div className="ppill" title={`${doneSlugs.length} of ${totalLessons} lessons complete`}>
            <span>
              {doneSlugs.length} / {totalLessons} <span className="plbl">lessons</span>
            </span>
            <div className="ptrack" role="progressbar" aria-valuemin={0} aria-valuemax={totalLessons} aria-valuenow={doneSlugs.length}>
              <div className="pfill" style={{ width: `${pct}%` }} />
            </div>
            <span>{pct}%</span>
          </div>

          <FaqModal />

          <button
            type="button"
            className="tswitch"
            role="switch"
            aria-label="Dark mode"
            aria-checked={theme === "dark"}
            onClick={toggleTheme}
          >
            <span className="knob" />
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="4" />
              <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
            </svg>
            <svg viewBox="0 0 24 24">
              <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" />
            </svg>
          </button>

          {!account.signed_in ? (
            <button type="button" className="btn ghost small" onClick={() => setAuthOpen(true)}>
              Sign in
            </button>
          ) : (
            <div style={{ position: "relative" }}>
              <button
                type="button"
                className="btn ghost small"
                aria-haspopup="menu"
                aria-expanded={menuOpen}
                onClick={() => setMenuOpen((v) => !v)}
              >
                <span
                  style={{
                    width: 20,
                    height: 20,
                    borderRadius: 999,
                    background: "var(--acc)",
                    color: "#fff",
                    display: "inline-flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontSize: 11,
                  }}
                >
                  {(account.display_name || account.email || "U").charAt(0).toUpperCase()}
                </span>
                <span>{account.display_name || account.email}</span>
                {account.paid && (
                  <span
                    style={{
                      background: "var(--green)",
                      border: "1px solid var(--ink)",
                      borderRadius: 999,
                      padding: "1px 6px",
                      fontSize: 10,
                    }}
                  >
                    Pro
                  </span>
                )}
              </button>

              {menuOpen && (
                <div
                  role="menu"
                  style={{
                    position: "absolute",
                    right: 0,
                    top: "calc(100% + 8px)",
                    width: 230,
                    background: "var(--panel)",
                    border: "1.5px solid var(--ink)",
                    borderRadius: 12,
                    boxShadow: "var(--shadow)",
                    padding: 10,
                    zIndex: 90,
                    display: "flex",
                    flexDirection: "column",
                    gap: 6,
                    fontSize: 12,
                  }}
                >
                  <div style={{ paddingBottom: 6, borderBottom: "1px solid var(--line)" }}>
                    <div style={{ fontWeight: 700 }}>{account.display_name}</div>
                    <div style={{ color: "var(--mut)", fontSize: 11 }}>{account.email}</div>
                  </div>
                  <Link href="/settings" onClick={() => setMenuOpen(false)} style={{ padding: "4px 6px", borderRadius: 6 }}>
                    Profile &amp; Billing ({account.paid ? "Pro" : "Free"})
                  </Link>
                  <Link href="/workspace" onClick={() => setMenuOpen(false)} style={{ padding: "4px 6px", borderRadius: 6 }}>
                    Workspaces &amp; Notes
                  </Link>
                  <Link href="/integrations" onClick={() => setMenuOpen(false)} style={{ padding: "4px 6px", borderRadius: 6 }}>
                    AI &amp; Integrations
                  </Link>
                  {!account.paid && (
                    <button
                      type="button"
                      className="btn cta small"
                      onClick={() => {
                        setMenuOpen(false);
                        setPaywallOpen(true);
                      }}
                    >
                      Upgrade to Pro
                    </button>
                  )}
                  <button type="button" className="btn ghost small" onClick={handleSignOut}>
                    Sign out
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </header>

      <div
        className={`wrap ${welcomeMode ? "welcome-mode" : ""}`}
        style={!showSidebar ? { gridTemplateColumns: "minmax(0, 1fr)" } : undefined}
      >
        {showSidebar && (
          <>
            {drawerOpen && <div className="scrim" onClick={() => setDrawerOpen(false)} />}
            <CourseSidebar
              parts={parts}
              activeSlug={activeSlug}
              signedIn={account.signed_in}
              totalLessons={totalLessons}
              drawer={drawerOpen}
              onNavigate={() => setDrawerOpen(false)}
              onLockedClick={() => {
                if (!account.signed_in) setAuthOpen(true);
                else setPaywallOpen(true);
              }}
            />
          </>
        )}

        {children({
          account,
          openAuth: () => setAuthOpen(true),
          openPaywall: () => {
            if (!account.signed_in) setAuthOpen(true);
            else setPaywallOpen(true);
          },
          refreshAccount,
        })}
      </div>

      <AuthModal
        open={authOpen}
        onClose={() => setAuthOpen(false)}
        onAuthenticated={(nextAcc) => {
          setAccount(nextAcc);
          router.refresh();
        }}
      />

      <PaywallModal
        open={paywallOpen}
        onClose={() => setPaywallOpen(false)}
        account={account}
        onOpenAuth={() => setAuthOpen(true)}
      />
    </div>
  );
}

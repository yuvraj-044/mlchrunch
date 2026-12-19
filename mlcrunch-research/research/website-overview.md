# MLCrunch Website & Dashboard Overview

**Target URL:** `https://mlcrunch.app/`  
**Investigation Date:** December 19, 2026  
**Tooling Used:** REA (`rea-agents@6.7.0`) browser scenario captures, script exports, and static JavaScript analysis (`analyze-javascript-application`, `inspect-analysis-view`).

---

## 1. Executive Summary

**MLCrunch** is an interactive AI/Machine Learning learning platform built around short, step-animated visual lessons and interview preparation. Its tagline is *"Every AI/ML concept in five minutes or less."*

Empirical route probing confirms that MLCrunch does **not** expose a separate `/dashboard` or `/account` route—both `GET /dashboard` and `GET /account` return HTTP `404` (`ev_4d02fd76bb7112c080d1c3603b26a32e4cf36f387cb996cc1ffbf4e593eac8b6`, steps 16–17). Instead, the persistent `AppShell` workspace served at `/` and `/learn/[slug]` **is** the MLCrunch dashboard: it combines course navigation, search, completion tracking, interactive animated lessons, account/theme/help controls, and unlock status in a single viewport-locked (`100dvh`) application shell.

---

## 2. Course Scope & Monetization Model

| Attribute | Observed Value | Evidence |
| :--- | :--- | :--- |
| **Total Curriculum** | **110** lessons across **12** parts + `Intro` (3 lessons + `Welcome`) | `0dt-e-_vu20ur.js` (`j` array, `o = n.length - 1 = 110`); `home_capture.json` |
| **Free Lessons** | **8** lessons (`Intro`: 3; `1.1 Regression Basics`: 5) + `Welcome` | `0dt-e-_vu20ur.js` (`h` & `i` arrays); `pages_capture.json` |
| **Gated Lessons** | **102** lessons (all 110 are currently published in `available`) | `11_wait_linear_reg.html` (`"available"` length = 111 incl. `Welcome`) |
| **Glossary Size** | **824** terms across 27 groups (`0-9`, `A`–`Z`) | `more_capture.json` (`/glossary` DOM) |
| **Pricing Model** | **One-time lifetime unlock** (no subscription); server-localized PPP price (`₹449` / `was: ₹899` observed from test IP; FAQ text cites `$9.99`) | `11_wait_linear_reg.html` (`account` Flight prop); `0dt-e-_vu20ur.js` (`S` FAQ array) |
| **Auth & Payments** | Google Sign-In + Supabase Auth + Stripe Checkout | `2pu4_xefkoern.js` (module `87457`); `0dt-e-_vu20ur.js` (`/api/checkout`); `/privacy` |

---

## 3. High-Level Dashboard Sections

1. **Top Utility Bar (`header.topbar`):** Brand mark (`MLCrunch` animated pixel robot + wordmark), global progress pill (`X / 110 lessons` + progressbar + `%`), FAQs dialog button (`?`), Light/Dark theme switch, and `Sign in` button (or authenticated `AccountMenu` dropdown with `Pro` badge).
2. **Left Course Tree Sidebar (`aside` / mobile `.drawer`):** Live search input, collapsible accordion tree of `Intro` + Parts `01`–`12` with per-part completion counts (`0/3`, `0/23`), per-lesson completion checkboxes or lock icons, and sticky `PROGRESS X / 110` footer.
3. **Main Stage (`main`):**
   - On `/`: **Welcome Dashboard** (`Getting around` 6-step guide, `Common questions` FAQ accordion) + right-hand **About the course** (`aside.wpanel`: adaptive `Get Started` / `Continue with ...` CTA, `At a glance` metrics, `The lesson screen` 6-part schematic SVG, `What is inside` topic pills).
   - On `/learn/[slug]` (free/unlocked): **Lesson Workspace** (title + duration/difficulty/step pills, `canvas` with stat chips + cumulative animated SVG diagram `#svgwrap` + legend, `In this lesson` horizontal step bar).
   - On `/learn/[slug]` (locked): **Locked Preview Card** (title, subtitle, `You'll learn` bullets, step titles, Previous/Next/Related links, `Sign in to continue` / `Unlock` CTA).
4. **Right Explanation Panel (`section#side` on unlocked lessons):** Step counter & category badge, narrative paragraphs with clickable `.kw` glossary terms, `Takeaway` & `Interview angle` cards, `<- Back` / `Next` buttons, keyboard shortcut hint, and `You'll learn` progressive checklist.
5. **Global Overlays:** `#tip` Glossary Popover, FAQs Modal (`12` questions + legal/support footer), Google Sign-In Modal, and Paywall / Checkout Modal.

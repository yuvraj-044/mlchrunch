# Page Hierarchy & Route Analysis

## 1. Site Map & Route Inventory

Observed via `https://mlcrunch.app/sitemap.xml` (`ev_423c72766e4717b9971c9c4cddfa3724ece419a09c3e75dc1560c247a680576c`, step 14), `robots.txt` (step 15), and direct browser probes (`ev_4d02fd76bb7112c080d1c3603b26a32e4cf36f387cb996cc1ffbf4e593eac8b6`):

| Route | Count | Status | Layout Shell | Purpose |
| :--- | :---: | :---: | :--- | :--- |
| `/` | 1 | `200 OK` | Full Dashboard (`AppShell`) | Welcome overview, onboarding guide, top-6 FAQs, adaptive CTA |
| `/learn/[slug]` | 110 | `200 OK` | Full Dashboard (`AppShell`) | 8 free interactive lessons + 102 locked preview pages |
| `/curriculum` | 1 | `200 OK` | Standalone Header | Complete 12-part curriculum directory with `Free` badges |
| `/curriculum/[part]` | 12 | `200 OK` | Standalone Header | Part-level breakdown with lesson objectives & step lists |
| `/glossary` | 1 | `200 OK` | Standalone Header | 824-term A–Z index with letter counts |
| `/glossary/[letter]` | 27 | `200 OK` | Standalone Header | Plain-English definitions for letter group (`0-9`, `a`–`z`) |
| `/privacy` | 1 | `200 OK` | Standalone Header | Privacy policy (lists Google, Stripe, Supabase, Vercel) |
| `/refund` | 1 | `200 OK` | Standalone Header | Final-sale digital refund policy (`support@mlcrunch.app`) |
| `/terms` | 1 | `200 OK` | Standalone Header | Terms of service & lifetime access definition |
| `/sitemap.xml` | 1 | `200 OK` | XML | Lists all 155 public HTML routes |
| `/robots.txt` | 1 | `200 OK` | Text | Allows `/` and AI crawlers; disallows `/api/` and `/auth/` |
| `/dashboard` | — | `404` | Next.js 404 | Confirmed non-existent (`dashboard_capture.json`, step 16) |
| `/account` | — | `404` | Next.js 404 | Confirmed non-existent (`dashboard_capture.json`, step 17) |

---

## 2. Page-by-Page Breakdown

### 2.1 `/` — Welcome Dashboard
- **Evidence:** `ev_04fd1d6a3b8fd6a6d1efe2d9e2acc1dce78e56ff6d832f2816e762c43aaa7a5c` (`home_capture.json`), `home_dom.txt`, `home_screenshot.png`.
- **Structure:** Renders `AppShell` with `state.kind === "welcome"`.
  - **Center (`main.welcome`):** `<h1>` (*"Every AI/ML concept in five minutes or less."*), `Getting around` ordered list (`6` steps on desktop, `3` condensed steps on mobile), and `Common questions` (`6` `<details>` accordions).
  - **Right Aside (`aside.wpanel`, `>= 1280px`):** Primary CTA (`Get Started ->` or `Continue with <lesson> ->`), `At a glance` (`110 lessons`, `12 parts`, `5 min or less each`, `Free Intro and Regression Basics`), `The lesson screen` (6-number diagram), and `What is inside` (Parts 1–12 pills).

### 2.2 `/learn/[slug]` — Free Lesson Workspace vs. Locked Preview
- **Free Lessons (8 routes):**
  - `Intro`: `how-netflix-picks-your-next-show`, `how-chatgpt-answers-you`, `how-uber-predicts-your-eta-and-price`.
  - `1.1 Regression Basics`: `vectors-and-matrices`, `linear-regression`, `data-splits-and-baselines`, `regression-metrics-and-diagnosis`, `regularization-l1-l2-ridge-lasso`.
  - **Observed Payload (`11_wait_linear_reg.html`):** Server hydrates `state: { kind: "ok", lesson: { title, vb, vbM, legend, sub, chips, learn, steps }, glossary: [...], next, prev }`.
- **Locked Lessons (102 routes, e.g. `/learn/statistics-for-ml-expectation-variance-clt-mle`):**
  - **Observed Payload (`13_wait_locked.html`):** Server omits `lesson.steps` and `glossary`, returning `state: { kind: "locked", title, outline: { sub, learn, steps, links } }`.
  - **Rendered UI (`13_wait_locked.png`):** Displays title, subtitle, `✓` learning outcomes, numbered step titles summary (`9 steps: ...`), `"This lesson is part of the full course."`, `Previous` / `Next` / `Related` / `Full curriculum` links, and `"Sign in to continue"` (or `"Unlock for <price>"` when signed in).

### 2.3 `/curriculum` and `/curriculum/[part]`
- **Evidence:** `more_capture.json` (`05_wait_curriculum.png`), `deep_capture.json` (`01_wait_part.png`).
- **Header:** Minimal `MLCrunch` brand link + `Start free lesson` pill button (links to free lesson, no course sidebar).
- **`/curriculum`:** 12 part jump pills, `Intro (free)` section, and all 12 parts with `Free` tags on free lessons and `schema.org/ItemList` JSON-LD.
- **`/curriculum/[part]`:** Breadcrumb (`Curriculum / Part N: ...`), chapter headings, per-lesson learning bullet lists, and inline step title lists.

### 2.4 `/glossary` and `/glossary/[letter]`
- **Evidence:** `more_capture.json` (`07_wait_glossary.png`), `deep_capture.json` (`03_wait_glossary_a.png`).
- **`/glossary`:** Displays `"824 terms from machine learning, deep learning and LLMs, explained in plain English."`, 27 letter count pills (`0-9` [1], `A` [41], ..., `Z` [3]), and alphabetical term links pointing to `/glossary/<letter>#<slug>`.
- **`/glossary/[letter]`:** Renders the same 27-pill navigation bar (active letter highlighted green) and full plain-English definitions for that letter group.

### 2.5 `/privacy`, `/refund`, `/terms`
- **Evidence:** `pages_capture.json` (`14_goto_refund.png`, `15_goto_terms.png`), `deep_capture.json` (`05_wait_privacy.png`).
- **Header:** Minimal `MLCrunch` brand link + `Back to the course` button (`/`).
- **Content:** Static legal documentation dated `Last updated December 9, 2026`. `/privacy` explicitly names **Google** (sign-in), **Stripe** (payments), **Supabase** (database and auth), and **Vercel** (hosting).

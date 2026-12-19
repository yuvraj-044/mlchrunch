# MLCrunch Website Investigation Report

**Target:** `https://mlcrunch.app/`  
**Investigation Date:** December 19, 2026  
**Methodology:** Passive & scenario-based browser captures, script export, and static JavaScript analysis via REA (`rea-agents@6.7.0`), observing only publicly accessible pages and shipped client assets without bypassing authentication, payment gates, or access controls.

---

## 1. Website Overview

**MLCrunch** (`mlcrunch.app`) is an interactive, step-by-step AI and Machine Learning learning platform structured around short (~4–5 minute), animated lessons with interview-focused takeaways.

- **Core Value Proposition:** *"Every AI/ML concept in five minutes or less."* — 110 animated lessons organized into 12 main parts plus an Intro section, alongside an 824-term plain-English ML glossary.
- **Monetization Model:** **One-time lifetime unlock** (no recurring subscription). Free access covers `Welcome`, 3 `Intro` case-study lessons, and 5 `1.1 Regression Basics` lessons (8 free lessons total). The remaining 102 lessons are gated behind Google Sign-In + Stripe Checkout. Pricing is dynamically geo-localized/PPP-adjusted on the server (observed as `₹449` with `was: "₹899"` from the test IP, while static FAQ prose cites `$9.99`).
- **Editorial & Pedagogical Pattern:** Every lesson decomposes a concept into numbered sequential steps (`4–10+` steps) pairing a cumulative animated SVG diagram and live stat chips with concise narrative prose, a **Takeaway** callout, an **Interview angle** callout, inline auto-linked glossary terms, and a **You'll learn** progress checklist.

---

## 2. Page Hierarchy & Page-by-Page Analysis

Per `sitemap.xml`, `robots.txt`, and captured navigation links, the public surface consists of **155 indexable URLs** across 6 route families:

```text
mlcrunch.app
├── /                                     Welcome / Course Overview (inside 3-column AppShell)
├── /learn/[slug]                         110 Lesson pages (8 free full lessons, 102 locked preview pages)
├── /curriculum                           Full 12-part curriculum index
│   └── /curriculum/[part-slug]           12 Part detail pages (e.g. /curriculum/classical-machine-learning)
├── /glossary                             824-term A–Z glossary index
│   └── /glossary/[letter]                27 Letter pages (0-9, a–z)
├── /privacy                              Privacy policy
├── /refund                               Refund policy
├── /terms                                Terms of service
├── /sitemap.xml                          XML sitemap (155 URLs)
└── /robots.txt                           Crawler rules (disallows /api/ and /auth/)
```

### 2.1 `/` (Home / Welcome)
- **Layout:** Persistent top bar + left course tree sidebar + central `main.welcome` column + right `aside.wpanel` ("About the course", visible at `>= 1280px`).
- **Main Content:**
  - `<h1>`: *"Every AI/ML concept in five minutes or less."*
  - **Getting around:** 6 numbered onboarding steps on desktop (`how-d`), condensed to 3 steps on mobile (`how-m`).
  - **Common questions:** 6 expandable `<details>`/`<summary>` FAQ items (`Who is this course for?`, `How long is a lesson?`, `Which lessons are free?`, `How much does the full course cost?`, `How do I pay?`, `Can I get a refund?`).
- **Right Panel (`wpanel`):**
  - Primary CTA button (`Get Started ->` linking to `/learn/how-netflix-picks-your-next-show`, or `Continue with <Next Lesson> ->` once progress exists in `localStorage`).
  - **At a glance:** 4 metric tiles (`110 lessons`, `12 parts`, `5 min or less each`, `Free Intro and Regression Basics`).
  - **The lesson screen:** Numbered schematic SVG illustrating the 6 regions of the lesson workspace.
  - **What is inside:** Numbered pill list of Parts 1–12.

### 2.2 `/learn/[slug]` (Lesson Workspace — Free vs. Locked)
- **Free Lessons (8 routes):**
  - Intro (3): `/learn/how-netflix-picks-your-next-show`, `/learn/how-chatgpt-answers-you`, `/learn/how-uber-predicts-your-eta-and-price`
  - 1.1 Regression Basics (5): `/learn/vectors-and-matrices`, `/learn/linear-regression`, `/learn/data-splits-and-baselines`, `/learn/regression-metrics-and-diagnosis`, `/learn/regularization-l1-l2-ridge-lasso`
  - **Structure:** Header (`<h1>`, duration pill `4 min`/`5 min`, difficulty pill `Beginner`/`Intermediate`/`Advanced`, step count pill), `canvas` card (stat chips row, cumulative animated SVG diagram `#svgwrap`, optional color legend), `stepper` bar ("In this lesson" clickable step nodes `1..N`), `#side` column (step counter `STEP X / N`, step category tag e.g. `PROBLEM`/`CONCEPT`/`MATH`, `<h2>`, narrative paragraphs with underlined `.kw` glossary spans, `Takeaway` box, `Interview angle` box, `<- Back` / `Next: <Step> ->` buttons, keyboard hint), and `You'll learn` progressive checklist card.
- **Locked Lessons (102 routes, e.g., `/learn/statistics-for-ml-expectation-variance-clt-mle`):**
  - Server-side access check omits the `lesson.steps` and `glossary` payloads and returns `state.kind = "locked"` with a public `outline` object (`sub`, `learn[]`, `steps[]` titles, `links[]` for Previous/Next/Related).
  - Renders a centered preview card inside the `AppShell` listing learning outcomes, step titles, navigation links to Previous/Next/Related lessons and `/curriculum`, plus a CTA (`"Sign in to continue"` when signed out; `"Unlock for <price>"` when signed in).
- **Coming Soon State (`state.kind = "soon"`):** Supported in client code (`"This lesson is coming soon."`), though all 110 curriculum lessons are currently in `available` (111 titles including `Welcome`).

### 2.3 `/curriculum` and `/curriculum/[part-slug]`
- Standalone minimal header (`MLCrunch` logo + `Start free lesson` CTA; no course sidebar).
- `/curriculum`: Hero summary + pill anchor links to Parts 1–12 + full listing of Intro (free) and all 12 parts with chapters, lesson titles, `Free` badges on free lessons, and 1-line descriptions. Includes `schema.org/ItemList` and `BreadcrumbList` JSON-LD.
- `/curriculum/[part-slug]` (12 pages): Breadcrumb (`Curriculum / Part N: ...`), part title, lesson count, chapter groupings, and per-lesson cards showing `Free` badge, subtitle, `You'll learn` bullet list, and inline list of step titles (`9 steps: ...`).

### 2.4 `/glossary` and `/glossary/[letter]`
- Standalone minimal header (`MLCrunch` logo + `Start free lesson` CTA).
- `/glossary`: *"Machine learning glossary — 824 terms from machine learning, deep learning and LLMs, explained in plain English."* Renders 27 letter filter pills (`0-9` through `Z`) with term counts per letter, followed by grouped term links (`/glossary/<letter>#<term-slug>`).
- `/glossary/[letter]` (27 pages): Letter pill bar (active letter highlighted green) + full plain-English definitions for every term starting with that letter/digit.

### 2.5 Legal Pages (`/privacy`, `/refund`, `/terms`)
- Standalone minimal header (`MLCrunch` logo + `Back to the course` button). All dated *"Last updated December 9, 2026"*.
- `/privacy`: Explains data collection (Google name/email/avatar, Stripe payment reference, lesson completion progress, light/dark theme preference) and third-party processors (`Google`, `Stripe`, `Supabase`, `Vercel`).
- `/refund`: Final-sale digital unlock policy; directs duplicate-charge or unlock failures to `support@mlcrunch.app`.
- `/terms`: Lifetime access definition, single-user Google-linked account rules, Stripe payment terms.

---

## 3. Feature Inventory

| Feature | Inputs | Outputs / Behavior | Interaction Flow | Dependencies | Subscription / Auth Required? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Course Tree & Real-Time Search** | Search query string (`input[placeholder*="Search"]`); click part headers or lesson links | Filters parts/chapters/lessons case-insensitively by lesson title, part name, or chapter name; auto-expands matching parts; scrolls active lesson into view | Type query -> tree updates synchronously -> click lesson -> navigates via Next.js `<Link>` (or opens paywall/sign-in if locked) | Client state + curriculum array `j` | **No** (browse/search is free; opening locked lessons triggers auth/paywall) |
| **Step-by-Step Lesson Player** | Click `Next`/`Back`, click step pill in `In this lesson`, or press `ArrowRight`/`ArrowLeft`/`ArrowUp`/`ArrowDown` | Advances/rewinds cumulative SVG diagram, triggers CSS keyframe animations on `.new` step, updates stat chips (`.set`, `.hot`), updates narrative + Takeaway + Interview angle, ticks off `You'll learn` items | Open lesson -> step through 1..N -> clicking `Finish lesson ->` on last step marks lesson done and navigates to `next` lesson (or triggers paywall if `next.locked`) | Next.js Router, CSS keyframes, Vercel Analytics events (`lesson_started`, `step_reached`) | **Free** for 8 lessons; **Paid** for 102 lessons |
| **Inline Glossary Popover** | Click underlined `.kw[data-g]` span; click `×`, outside, `Escape`, scroll, or resize | Positions floating `#tip` dialog near clicked term (clamped inside viewport, flips above if near bottom); renders title + HTML definition | Click underlined word -> read popover -> dismiss via `×` / click away / `Esc` | Lesson-scoped `glossary` prop + regex matcher | **Free** in free lessons; full `/glossary` is **free** |
| **Progress Tracking & Sync** | Click sidebar checkbox `.bul` or finish a lesson (`Finish lesson ->`) | Updates `localStorage["done"]`, dispatches `mlc-done` custom event, updates sidebar/header progress counters (`X / 110 lessons`, `%`), and sends `PUT /api/progress` if signed in | Check/uncheck lesson -> instant UI update across sidebar, header pill, and `Get Started`/`Continue` CTA | `useSyncExternalStore`, `localStorage`, `/api/progress` | **Local-only without sign-in**; **Cross-device sync requires Google sign-in** |
| **Light / Dark Theme Switch** | Click `.tswitch` (`role="switch"`, `aria-label="Dark mode"`) | Sets `data-theme="dark"\|"light"` on `<html>`, saves `localStorage["theme"]`, dispatches `mlc-theme` event, updates Google Sign-In button theme (`outline` vs `filled_black`) | Toggle switch -> pre-hydration inline script prevents flash on subsequent loads | `localStorage`, CSS custom properties | **No** |
| **FAQs Modal & Support Copy** | Click `?` header button (`aria-label="FAQs"`); click `<summary>` or copy-email button | Opens dialog with all 12 FAQs (vs. 6 on homepage), links to `/curriculum`, `/glossary`, `/refund`, `/terms`, `/privacy`, and copies `support@mlcrunch.app` via `navigator.clipboard` | Click `?` -> expand questions -> close with `×`, backdrop click, or `Esc` | Client React state, Clipboard API | **No** |
| **Google Sign-In** | Click `Sign in` or locked lesson CTA when signed out | Opens modal rendering Google Identity Services pill button (with SHA-256 nonce) or falls back to Supabase OAuth redirect (`/auth/callback?next=...`) | Click `Sign in` -> Google ID token -> `supabase.auth.signInWithIdToken` -> reloads target route | Google GSI (`accounts.google.com/gsi/client`), `@supabase/ssr` | **Auth flow itself** |
| **Account Menu & Sign Out** | Click account trigger pill (avatar initial, name, `Pro` badge if paid) | Opens dropdown showing name, email, `MLCrunch Pro` status (if paid), and `POST /auth/signout` form | Click trigger -> view status or click `Sign out` | `/auth/signout` | **Requires sign-in** |
| **Paywall & Stripe Checkout** | Click locked lesson while signed in, or `Pay <price>` inside paywall modal | Opens paywall modal showing `was` strikethrough price, current `price`, feature bullets, terms/refund notice; clicking `Pay` sends `POST /api/checkout` and redirects `window.location.href = b.url` | Signed-in unpaid user clicks locked lesson -> paywall modal -> `POST /api/checkout` -> Stripe hosted checkout | Stripe Checkout (server-created URL), Vercel Analytics (`paywall_seen`, `checkout_click`) | **Requires Google sign-in** (dev mode uses `/api/dev-unlock`) |

---

## 4. UI and UX Analysis

- **Visual Aesthetic:** Warm neo-brutalist notebook/retro-terminal aesthetic. Light mode uses warm parchment (`--bg: #f4ebe0`, `--panel: #f9f2e8`, `--ink: #1d1b18`) with crisp `1.5px` solid borders and hard offset shadows (`--shadow: 2px 3px 0 var(--ink)`). Dark mode shifts to charcoal (`--bg: #211e1a`, `--panel: #28241f`, `--ink: #efe6d6`).
- **Typography:** Monospace-first (`JetBrains Mono` loaded as WOFF2 via `next/font`, mapped to both `--mono` and `--sans`), reinforcing an engineering/technical study aesthetic.
- **Responsive Layout Strategy:**
  - **Desktop (`> 800px`):** Fixed `100dvh` app shell (`flex-direction: column`) with CSS grid `.wrap`: persistent left sidebar tree + main stage + right explanation panel (`#side`) or welcome aside (`wpanel` at `>= 1280px`).
  - **Mobile (`<= 800px`):** Left sidebar collapses into a slide-over `.drawer` (`width: min(86vw, 340px)`) opened by the top-left hamburger button (`.navbtn`) with a `.scrim` backdrop. Lesson diagrams switch to mobile-tailored viewBoxes (`vbM`, e.g., `0 0 400 472`) and mobile SVG layers (`svgM`), dynamically sizing `#svgwrap` height to fit the viewport above the sticky `In this lesson` stepper and `Next`/`Back` controls.
- **Accessibility & Ergonomics:**
  - Semantic landmarks (`<header>`, `<aside>`, `<main>`, `<section>`), `role="progressbar"`, `role="switch"`, `role="checkbox"`, `role="dialog"`, `role="menu"`, and `aria-label` attributes on icon controls and SVG diagrams.
  - Full keyboard navigation inside lessons (`←`/`→` steps, `↑`/`↓` lessons, `Escape` closes popovers/modals, disabled automatically inside `INPUT`/`TEXTAREA`/`SELECT` or with modifier keys).
  - First-visit animated robot mascot splash screen controlled via `sessionStorage["splash"]` and pre-hydration `<script>` (`data-nosplash` set on repeat views in the same session).

---

## 5. Technical Architecture

### 5.1 Observed Technology Stack
| Layer | Observed Technology | Evidence |
| :--- | :--- | :--- |
| **Framework & Bundler** | Next.js App Router + Turbopack + React Server Components (RSC) | `/_next/static/immutable/chunks/turbopack-2wermtckgezei.js`, `?_rsc=...` prefetch requests, `self.__next_f` Flight payloads |
| **Styling** | Tailwind CSS v4 base utilities + custom CSS design tokens | `0ifp0nn6htror.css` (`--spacing: .25rem`, custom theme tokens) |
| **Auth & Database** | Supabase SSR (`@supabase/ssr` `0.12.7`) + Google Identity Services | `2pu4_xefkoern.js` (`createBrowserClient`, `https://wqctbgnpelnwnlpyzmgd.supabase.co`, `flowType: "pkce"`, `signInWithIdToken` + `signInWithOAuth` fallback) |
| **Payments** | Stripe Checkout (server-initiated redirect) | `0dt-e-_vu20ur.js` (`POST /api/checkout` -> `window.location.href = b.url`), `/terms`, `/privacy` |
| **Hosting & Analytics** | Vercel + Vercel Web Analytics (`@vercel/insights`) | `/_vercel/insights/script.js`, `event("lesson_started")`, `event("step_reached")`, `event("paywall_seen")`, `event("checkout_click")`, `event("signin_click")` |
| **SEO / Structured Data** | Dynamic `<title>`, OpenGraph/Twitter tags, `schema.org` JSON-LD, XML Sitemap | `WebSite`, `Organization`, `LearningResource`, `ItemList`, `BreadcrumbList` JSON-LD blocks in SSR HTML |

### 5.2 Frontend Architecture & Client-Side Data Flow
1. **Server-Driven Lesson & Entitlement Hydration:**
   - Visiting `/learn/[slug]` streams an RSC/SSR payload containing `slug`, `paid` (boolean), `available` (array of 111 published titles), `account` (`{ signedIn, email, name, authEnabled, price, was }`), and `state` (`{ kind: "ok", lesson, glossary, next, prev }` | `{ kind: "locked", title, outline }` | `{ kind: "soon", title }`).
   - Importantly, locked lesson content (`steps`, SVG diagrams, narrative) is **never** sent to unauthenticated/unpaid clients; only `outline` metadata is transmitted.
2. **Client-Side Curriculum & Lesson Engine (`0dt-e-_vu20ur.js`, module `63784`):**
   - Stores the full 12-part + Intro tree (`j`), short sidebar labels (`k`), slugifier (`m`), and per-lesson difficulty overrides (`G` + chapter defaults `F`).
   - Renders cumulative SVG diagrams by wrapping `steps[0..step-1]` in `<g class="static">` (CSS overrides `animation-duration: 0s !important; animation-delay: 0s !important`) and `steps[step]` in `<g class="new">`, then executing `useLayoutEffect` to copy `opacity` attributes onto `--o` CSS custom properties and hide elements listed in `step.hide` via `#<id>`.
   - Auto-links glossary terms at runtime using compiled word-boundary RegExes (`(?<![\w@])(?:<pattern>)(?![\w@])`, case-insensitive), splitting HTML strings on tags (`/(<[^>]+>)/`) and tracking a per-lesson `Set` so each term is highlighted only on its first occurrence.
3. **Progress Persistence & Sync:**
   - Uses `useSyncExternalStore` backed by `localStorage.getItem("done")` (JSON array of completed lesson titles) and `mlc-done` + `storage` events for cross-component reactivity.
   - On mount when `account.signedIn === true`, fetches `GET /api/progress` -> `{ done }`: if server returns an array, overwrites local `done` without re-PUTting (`w(b, false)`); otherwise, if local `done` is non-empty, pushes local progress up via `PUT /api/progress`. Subsequent toggles write `localStorage` immediately and fire-and-forget `PUT /api/progress`.
4. **Authentication Flow (`2pu4_xefkoern.js`, module `87457`):**
   - Lazily loads `https://accounts.google.com/gsi/client` via `requestIdleCallback` (300ms fallback).
   - Generates a random UUID nonce, hashes it with `crypto.subtle.digest("SHA-256", ...)` for `google.accounts.id.initialize`, and on callback passes `{ provider: "google", token: credential, nonce }` to `supabase.auth.signInWithIdToken(...)`, then navigates via `window.location.assign(nextPath)`.
   - If GSI fails to load or `client_id` is absent, falls back to `supabase.auth.signInWithOAuth({ provider: "google", options: { redirectTo: origin + "/auth/callback?next=..." } })`.
5. **Publicly Observed Client-to-Server Interfaces:**
   - `GET /api/progress` -> `{ done: string[] }` (called on signed-in mount)
   - `PUT /api/progress` with `{ done: string[] }` (called on signed-in progress mutation)
   - `POST /api/checkout` -> `{ url: string }` or `{ error?: string }` (creates Stripe Checkout session)
   - `POST /api/dev-unlock` (only invoked when `account.authEnabled === false`, i.e., local dev builds)
   - `POST /auth/signout` (HTML form submission from user dropdown menu)
   - `GET /auth/callback?next=...` (Supabase PKCE OAuth fallback redirect target)
6. **Error Handling:**
   - `localStorage` reads/writes and JSON parsing are wrapped in `try/catch` with safe `[]` / `"light"` fallbacks.
   - `/api/progress` fetch failures fail silently (`.catch(() => {})`) so offline/guest usage never breaks the lesson UI.
   - Checkout errors surface `b.error ?? "Could not start checkout"` inline in the paywall modal (`#c2410c` text); Google GSI sign-in errors show `"Sign in failed. Please try again."` in the sign-in modal, or fall back to OAuth redirect if the GSI script fails to load.

---

## 6. Evidence Ledger

| Finding Category | Evidence Artifact / ID | Summary of Observed Proof |
| :--- | :--- | :--- |
| **Homepage & Initial Assets** | `ev_04fd1d6a3b8fd6a6d1efe2d9e2acc1dce78e56ff6d832f2816e762c43aaa7a5c` (`home_capture.json`) | Captured DOM (`105,226` chars), accessibility tree, screenshot (`59a0b482...`), `g_state` cookie, `sessionStorage["splash"]`, RSC prefetches, and Google GSI iframe load |
| **Script Export Manifest** | `ev_a7a3cd924b59dc1e71a479f0cf4a326e6c81ce8c2ea104faa3db9d1995e1a54b` (`export_scripts_result.json`) | Exported 11 scripts (`1,073,875` bytes total): 9 Next.js/Turbopack chunks + `/_vercel/insights/script.js` + Google GSI `client` |
| **Static JS Analysis (REA)** | `ev_7f5ce8b1009612029ec170d75445072b0f4e09719da52eb5d35cd92c35a195c6` (`js_app_evidence.json`), Summary `ev_3b148ae6898e322f6088b40fcbecf32266c321a817ada26d716ffda91fa9bf0a`, Item `ev_4c6c1c1fd4603174fa2285e7a29ebd47d9e95db86de3ef6386afee11ea2ea4d9` | Parsed 10/11 JS files (`219,580` AST nodes, 32 findings, 18 request relations); `0dt-e-_vu20ur.js` mapped to `jag_node_df7562...` |
| **Interactive Pages & States** | `ev_f530dd7ff773f8201c5f8dc16741a718f87fceeaceee171bfddcaf5c337acbd4` (`pages_capture.json`) | Verified sidebar search (`XGBoost`), dark mode toggle, Sign-In modal, free lessons (`how-netflix-picks-your-next-show`, `linear-regression`), locked preview (`statistics-for-ml-expectation-variance-clt-mle`), `/refund`, `/terms`, PPP pricing (`₹449` / `was: ₹899`), and `app.css` (`47,668` bytes) |
| **Curriculum, Glossary, Sitemap & Stepping** | `ev_423c72766e4717b9971c9c4cddfa3724ece419a09c3e75dc1560c247a680576c` (`more_capture.json`) | Verified 12-FAQ modal, `/curriculum`, `/glossary` (824 terms), `Next:` step transitions (steps 1->2->3 in `linear-regression`), `sitemap.xml` (155 unique URLs), `robots.txt` |
| **Subpages, Glossary Popover & Progress** | `deep_capture.json` & `interact_capture.json` | Verified `/curriculum/classical-machine-learning`, `/glossary/a`, `/privacy`, `#tip` glossary popover on `regression`, and `localStorage["done"]` update + header/sidebar counter increment (`1/110`, `1%`) |
| **Mobile Responsive Capture** | `mobile_capture.json` (`390x844`, `2x` DPR) | Verified `.navbtn` drawer, `.scrim`, condensed 3-step `how-m` welcome guide, sticky bottom `Get Started`, and `vbM`/`svgM` portrait lesson diagram |

---

## 7. Unknowns and Limitations

1. **Server-Side Implementation & Database Schema:** `robots.txt` disallows `/api/` and `/auth/`. Because we did not authenticate or probe protected backend routes, the exact server-side implementations of `/api/checkout`, `/api/progress`, `/auth/callback`, `/auth/signout`, Stripe webhook entitlement fulfillment, PPP currency/country lookup tables, and Supabase PostgreSQL/RLS schemas remain **unknown**.
2. **Signed-In & Paid ("Pro") Runtime Behavior:** All captures ran unauthenticated (`signedIn: false`, `paid: false`). While client code shows `account.signedIn`, `account.paid`, `um-pro`, `MLCrunch Pro`, and `PUT /api/progress`, the authenticated server responses and unlocked-state transitions were not observed at runtime.
3. **Locked Lesson Payloads (102 Lessons):** Lesson `steps`, SVG markup, `chips`, and lesson-specific `glossary` entries for the 102 paid lessons are server-gated and never delivered to unpaid browsers.
4. **Static Analysis Coverage Limits (REA):** During `analyze_javascript_application`, `3g_zagls8j8a9.js` (`230,009` bytes, React/Next runtime chunk) exhausted the default `1024 MiB` isolated JS worker heap, leaving `1` application unknown and `46,344` semantic unknowns (semantic graph truncated at `100,000` nodes). Also, `0c0hxoamwjsbw.js` appeared in `<script>` tags on page HTML; it is inferred to be a small Next.js/Turbopack chunk not separately exported from the homepage network capture.
5. **Playwright Response Body Caveat:** Per REA `capture_browser_scenario` limitations, `Response.body()` reflects Playwright's API exposure and does not verify raw wire bytes or full request initiator stacks; `completeness.status` is marked `"incomplete"` for events where `request_body` / `network-content` states were `"not_exposed"` on preflight/aborted/cached items.

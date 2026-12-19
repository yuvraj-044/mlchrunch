# MLCrunch Dashboard & Feature Investigation

This document details every dashboard section, navigation flow, input control, information display pattern, and dynamic state update observed in `mlcrunch.app`.

---

## 1. Dashboard Sections (`AppShell` on `/` & `/learn/[slug]`)

Evidence from `0dt-e-_vu20ur.js` (module `63784`), `home_capture.json`, `pages_capture.json`, `interact_capture.json`, and `dashboard_capture.json`:

| Section | Container / Selector | Contents & Role | Visibility |
| :--- | :--- | :--- | :--- |
| **1. Top Bar** | `header.topbar` | Mobile menu button (`.navbtn`), `MLCrunch` pixel-robot brand link (`/`), spacer, progress pill (`.ppill`), FAQs button (`.help-btn`), dark mode switch (`.tswitch`), `Sign in` button (`.gsign`) or `AccountMenu` (`.um`) | Persistent across `/` and `/learn/[slug]` |
| **2. Course Tree Sidebar** | `aside` (desktop) / `aside.drawer` (mobile) | Search box (`.search input`), scrollable course tree (`.tree`) grouped by `Intro` and Parts `01`–`12`, sticky `PROGRESS` footer (`.sfoot`) | Always visible on desktop (`>800px`); slide-over drawer on mobile |
| **3a. Welcome Main & Aside** | `main.welcome` + `aside.wpanel` | Hero headline, `Getting around` (6 steps desktop / 3 mobile), `Common questions` (6 FAQs), adaptive `Get Started`/`Continue` CTA, `At a glance`, `The lesson screen` diagram, `What is inside` pills | Shown on `/` (`state.kind === "welcome"`); `wpanel` shown at `>=1280px` |
| **3b. Lesson Stage** | `main` (inside `.wrap`) | Lesson header (`.lrow`: `<h1>`, duration/difficulty/step pills), subtitle (`.sub`), interactive `canvas` (stat `.chips`, `#svgwrap` diagram, `.legend`), and `.stepper` (`In this lesson` step strip) | Shown on `/learn/[slug]` when `state.kind === "ok"` |
| **3c. Explanation & Checklist** | `section#side` | Active step card (`STEP X / N`, `.stag` badge, `<h2>`, narrative paragraphs with `.kw` glossary spans, `.note.key` Takeaway, `.note.iv` Interview angle, `.nav` Back/Next, `.kbd` hint) + `.card.learn` (`You'll learn` checklist) | Shown on `/learn/[slug]` when `state.kind === "ok"` |
| **3d. Locked / Soon Card** | `main > .locked` | Preview card (`title`, `outline.sub`, `lk-list` outcomes, `lk-steps` step list, `lk-links` prev/next/related/curriculum, `Sign in to continue` or `Unlock` CTA) or `"coming soon"` card | Shown when `state.kind === "locked"` or `"soon"` |
| **4. Overlays & Popovers** | `#tip`, `.help-modal`, `.modal.signin`, `.modal` (paywall) | Glossary term definition tooltip, 12-question FAQs modal, Google Sign-In dialog, and Stripe Checkout paywall modal | Shown on demand |

---

## 2. Navigation & Interactions

1. **Sidebar Lesson & Part Navigation:**
   - **Part Headers (`.ph`):** Clicking any part header toggles its open/closed state in module-level state `C` (`0dt-e-_vu20ur.js` lines 88–92). By default, `Intro`, `Part 01`, and whichever part contains the active lesson start expanded (`t[j] ?? (j < 2 || d === I)`). Evidence: `dashboard_capture.json` step 02 expanded `02 Deep Learning`.
   - **Lesson Links (`.les`):** Unlocked lessons navigate via Next.js `<Link href="/learn/<slug>">` (`Welcome` navigates to `/`). Locked lessons intercept `onClick` (`a.preventDefault(), k(j)`), opening the Sign-In modal (if signed out) or Paywall modal (if signed in). Evidence: `dashboard_capture.json` step 07 clicked `06 Statistics for ML` and opened the Sign-In modal while keeping URL at `/`.
   - **Scroll Persistence:** `.tree` saves `scrollTop` in module variable `B` and restores + centers `.les.active` in `useLayoutEffect`.
2. **Lesson Stepping & Keyboard Shortcuts:**
   - **Buttons:** `← Back` (disabled at step 0) and `Next: <NextStepName> →` (becomes `Finish lesson →` on the final step).
   - **Step Strip (`.stepper .steps`):** Clicking any numbered step button `1..N` jumps directly to that step and smoothly centers `.st.cur` horizontally (`scrollTo({ behavior: "smooth" })`). Evidence: `dashboard_capture.json` step 12 jumped from Step 1 to Step 5.
   - **Keyboard Shortcuts (`document.addEventListener("keydown")`):**
     - `ArrowRight` / `ArrowLeft`: Next / previous step.
     - `ArrowDown` / `ArrowUp`: Next / previous lesson (triggers paywall if target lesson is locked).
     - `Escape`: Dismisses `#tip` glossary popover, FAQs modal, or user menu.
     - Ignored when focus is inside `INPUT`, `TEXTAREA`, `SELECT`, or when `metaKey`/`ctrlKey`/`altKey` are held. Evidence: `dashboard_capture.json` step 14 pressed `ArrowRight` and advanced Step 5 -> Step 6.
   - **Lesson Completion on Finish:** Clicking `Finish lesson →` on the last step automatically adds `lesson.title` to `localStorage["done"]`, syncs `/api/progress` if signed in, and navigates to `next.slug` (or opens paywall if `next.locked`, or shows `"Lesson complete."` toast for 2.2s if no `next`).
3. **Mobile Drawer Navigation (`<= 800px`):**
   - Clicking `.navbtn` (`aria-label="Open course menu"`) opens `.drawer` over `.scrim`; clicking `.scrim` or navigating to a lesson closes it. Evidence: `mobile_capture.json` step 02–03.

---

## 3. Input Fields & Controls Inventory

| Control | Element & Attributes | Input Type / Accepted Values | Effect / Output |
| :--- | :--- | :--- | :--- |
| **Course Search** | `input[placeholder="Search (e.g. XGBoost)"]` | Free text string | Case-insensitive substring match against `lesson.title`, `part`, and `chapter`; auto-expands matching parts (`dashboard_capture` / `pages_capture` step 02–03) |
| **Completion Checkbox** | `span.bul[role="checkbox"]` | Click toggle (`aria-checked`) | Prevents link navigation (`preventDefault` + `stopPropagation`), toggles `lesson.title` in `localStorage["done"]`; disabled (`Welcome is always complete`) on `Welcome` |
| **Dark Mode Switch** | `button.tswitch[role="switch"][aria-label="Dark mode"]` | Click toggle (`aria-checked`) | Toggles `data-theme="dark"\|"light"` on `<html>`, persists `localStorage["theme"]`, re-renders Google GSI button theme |
| **FAQs Button & Accordions** | `button.help-btn[aria-label="FAQs"]`, `details.help-q > summary` | Click / `Escape` | Opens 12-item FAQ modal (`6` inline on `/`); `<details>` natively expands/collapses answers |
| **Copy Support Email** | `button.help-copy[aria-label="Copy email address"]` | Click | Copies `support@mlcrunch.app` via `navigator.clipboard.writeText`, shows checkmark for 1800ms |
| **Glossary Term Trigger** | `span.kw[data-g="<index>"]` | Click | Opens/toggles floating `#tip` popover with term title & definition; dismisses on `×`, outside click, `Esc`, scroll, or resize (`interact_capture` step 02–03) |
| **Step Controls** | `.stepper button.st`, `.nav button.btn` | Click / Arrow keys | Updates `step` state and tracks `max` step reached |
| **Sign-In & Account Menu** | `button.gsign`, `button.um-trigger`, `form[action="/auth/signout"]` | Click / Google GSI | Opens Google Sign-In modal or signed-in menu (`MLCrunch Pro` status + `Sign out` POST) |
| **Paywall CTA** | `.modal button.btn.cta` | Click | If signed out -> Sign-In modal; if signed in -> `POST /api/checkout` -> Stripe redirect; if `!authEnabled` -> `POST /api/dev-unlock` |

---

## 4. How Information Is Displayed

- **Hierarchy & Scannability:** Course tree numbers parts (`01`–`12`), names sub-chapters in uppercase monospace (`1.1 REGRESSION BASICS`), and numbers lessons locally within each part (`01`–`23`). Long titles are mapped to concise labels via dictionary `k` with full title preserved in `title` attribute.
- **Lesson Metadata & Badges:** Three top pills show estimated duration (`4 min` / `5 min` derived from difficulty `"Advanced" ? 5 : 4`), difficulty (`Beginner` green, `Intermediate` neutral, `Advanced` amber), and step count (`N steps` violet).
- **Diagram Canvas & Stat Chips:** Stat chips appear above the SVG diagram (`chips` array `[key, label]`), displaying `—` until populated by a step's `stats` map. The SVG stage renders crisp outlined vector nodes, plots, and flow arrows on a diagonal grid pattern (`.canvas`) with optional 3-dot legend (`request path`, `data / events`, `feedback / deploy`).
- **Pedagogical Card Pattern:** Every step presents: (1) `STEP X / N` + uppercase category tag (`.stag`: `PROBLEM`, `CONCEPT`, `MATH`, etc.), (2) concise `<h2>` question/headline, (3) 1–3 short paragraphs, (4) violet `TAKEAWAY` summary card, and (5) warm-orange `INTERVIEW ANGLE` card.

---

## 5. Components That Update Dynamically

| Component | Trigger | Dynamic Update Mechanism & Observed Evidence |
| :--- | :--- | :--- |
| **Top Progress Pill (`.ppill`)** | Checking `.bul` or finishing a lesson | Subscribes via `useSyncExternalStore` to `mlc-done` & `storage` events; recomputes `count / 110` and `Math.round(count / 110 * 100)%` width (`0 -> 1 / 110 lessons, 1%` in `interact_capture` & `dashboard_capture` step 06) |
| **Sidebar Part & Footer Counters (`.cnt`, `.sfoot`)** | Checking `.bul` or finishing a lesson | Re-evaluates `done` array from `useSyncExternalStore`; updates e.g. `Intro 0/3 -> 1/3` and `PROGRESS 0 / 110 -> 1 / 110` (`dashboard_capture` step 06) |
| **Welcome CTA (`Get Started` / `Continue with ...`)** | Completing any lesson in `localStorage["done"]` | `ae` component scans `n` for first incomplete available lesson when `done.length > 0`; dynamically changed `"Get Started ->"` to `"Continue with ChatGPT Answers ->"` (`dashboard_capture` step 06) |
| **Course Tree Filter (`.tree`)** | Typing in `.search input` | Filters parts/chapters/lessons in-memory (`r`) and forces `open = true` on matching parts (`pages_capture` step 03: `"XGBoost"` narrowed tree to Part `01 -> 1.3 -> 15 Forests and XGBoo...`) |
| **Stat Chips (`.chips`)** | Advancing/rewinding lesson steps | Accumulates `step.stats` from `0..y`; applies `.set` when populated and `.hot` (green highlight) only when updated on the active step `y` (`dashboard_capture` step 13: `RMSE $20k` turned `.set.hot`; step 15 cooled `RMSE` and kept `8`, `100`, `50`, `$20k`) |
| **Cumulative SVG Stage (`#svgwrap`)** | Changing lesson step `y` | Concatenates `steps[0..y]` into `<svg>`; marks `0..y-1` as `.static` and `y` as `.new`; `useLayoutEffect` hides `#id` targets in `step.hide` (e.g., step 6 hid scatter plot from steps 1–5 and drew gradient-descent parabola) |
| **Step Bar (`.stepper`)** | Changing lesson step `y` | Marks `< y` buttons `.done` (`✓`), active `y` button `.cur`, updates `"Step X of N"`, and calls `scrollTo` to center `.cur` |
| **You'll Learn Checklist (`.card.learn`)** | Reaching higher `max` step index | Monotonic `j.max = Math.max(a.max, d)` ticks off each item `[text, thresholdStep]` as `className="on"` when `j.max >= thresholdStep` (`dashboard_capture` step 13/15) |
| **Glossary Tooltip (`#tip`)** | Clicking `.kw[data-g]` | Computes anchor `getBoundingClientRect()`, clamps `left` within `12px` viewport margin, flips above word if bottom overflows viewport, toggles `.open` class on clicked span (`interact_capture` step 03) |
| **Google Sign-In Button & Theme** | Toggling `.tswitch` | Sets `data-theme`, persists `localStorage["theme"]`, dispatches `mlc-theme`, and re-renders GSI button (`outline` vs `filled_black`) |

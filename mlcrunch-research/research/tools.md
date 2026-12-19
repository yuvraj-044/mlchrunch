# Publicly Accessible Tools on MLCrunch

**Target:** `https://mlcrunch.app/`  
**Verification Scope:** All 8 free lessons (`ev_f3c4597afbc925a313bd4006251076e4c769ffaaaaaf8e0cc8511766959a82ff`, `ev_f530dd7ff773f8201c5f8dc16741a718f87fceeaceee171bfddcaf5c337acbd4`), Welcome & Dashboard interactions (`ev_04fd1d6a3b8fd6a6d1efe2d9e2acc1dce78e56ff6d832f2816e762c43aaa7a5c`, `ev_4d02fd76bb7112c080d1c3603b26a32e4cf36f387cb996cc1ffbf4e593eac8b6`), Curriculum & Glossary (`ev_423c72766e4717b9971c9c4cddfa3724ece419a09c3e75dc1560c247a680576c`), Glossary/Progress interactions (`interact_capture.json`), and static bundle analysis (`0dt-e-_vu20ur.js`, `2pu4_xefkoern.js`, `0ifp0nn6htror.css`).

> **Note:** Empirical inspection of all 8 free lessons confirmed `0` `<input>`, `<select>`, `<textarea>`, or `<canvas>` playgrounds inside `<main>` (`ev_f3c4597a...`). MLCrunch's interactive tools are built into its shared `AppShell` workspace and standalone reference directories (`/curriculum`, `/glossary`).

---

## Tool 1: Interactive Step-by-Step Lesson Player & SVG Diagram Engine

- **Purpose:** Guides learners through multi-step AI/ML concepts (9–10 steps in inspected free lessons) by pairing cumulative animated vector diagrams and live metric chips with plain-English explanations, takeaways, and interview angles.
- **Inputs:**
  - Clicks on `Next: <Step> →` / `Finish lesson →` and `← Back` buttons (`section#side .nav`).
  - Clicks on numbered step nodes `1..N` in the `In this lesson` strip (`.stepper .steps button.st`).
  - Keyboard shortcuts (`ArrowLeft`, `ArrowRight`, `ArrowUp`, `ArrowDown`, `Escape`), ignored when focus is in `INPUT`/`TEXTAREA`/`SELECT` or modifier keys are pressed.
  - Responsive viewport width (`matchMedia("(max-width: 800px)")` + `resize` listener).
- **Outputs:**
  - Cumulative `<svg>` diagram (`#svgwrap`) updated to `steps[0..step]`.
  - Populated stat chips (`.chips`), with updated step values highlighted (`.set.hot`).
  - Step narrative, `Takeaway` (`.note.key`), `Interview angle` (`.note.iv`), and progressive `You'll learn` checklist (`.card.learn li.on`).
  - Completing the final step (`Finish lesson →`) marks the lesson done, navigates to `next.slug`, opens paywall if `next.locked`, or displays a 2.2s `"Lesson complete."` toast.
- **Processing Workflow:**
  1. Hydrates `lesson` and `glossary` props from Next.js SSR/RSC (`0dt-e-_vu20ur.js`, component `K`).
  2. Builds `<svg viewBox>` by wrapping `steps[0..y-1]` in `<g class="static">` (CSS zeroes entrance durations/delays) and `steps[y]` in `<g class="new">` (plays `.fade`, `.pop`, `.grow`, `.dash` animations).
  3. In `useLayoutEffect`, transfers `opacity` attributes on `.fade`/`.pop` nodes to `--o` CSS custom properties and hides `#<id>` elements listed in `step.hide` across `0..y`.
  4. Folds `step.stats` from `0..y` to compute active chip values and smooth-scrolls `.st.cur` to center inside `.stepper .steps`.
  5. Emits `lesson_started` and `step_reached` events via `@vercel/insights`.
- **UI Components:** Header pills (`.lrow .pills`), `.canvas` (`.chips`, `#svgwrap`, `.legend`), `.stepper` (`.hd`, `.steps`), `#side` (`.card`, `.stag`, `.note.key`, `.note.iv`, `.nav`, `.kbd`, `.card.learn`), and `.toast`.
- **Dependencies:** React 19 (`useState`, `useMemo`, `useLayoutEffect`, `useEffect`, `useCallback`, `useRef`), Next.js `useRouter`, `0ifp0nn6htror.css` keyframes (`fi`, `po`, `gr`, `ds`), and `@vercel/insights`.
- **Error Handling:** Guards `matchMedia`, missing DOM refs (`if (!a) return`), missing `interview` field, and missing `next`/`prev` neighbors; disables `← Back` at step 0 and clamps step indices with `Math.max(0, b)`.
- **Free vs. Paid Functionality:** **Free** (no sign-in) for 8 lessons (`Intro` [3] + `1.1 Regression Basics` [5]). The remaining **102** lessons require Google Sign-In + one-time lifetime purchase (`₹449` PPP / `$9.99` FAQ); unpaid users receive only `state.kind === "locked"` outline previews (`title`, `sub`, `learn`, step titles, neighbor links).

---

## Tool 2: Course Tree Search & Filter

- **Purpose:** Instant client-side search and hierarchical navigation across all 110 lessons, 12 parts, and sub-chapters.
- **Inputs:** Text string typed into `input[placeholder="Search (e.g. XGBoost)"]`; clicks on part headers (`.ph`) or lesson items (`.les`).
- **Outputs:** Filtered sidebar tree showing only parts/chapters/lessons matching the query (case-insensitive substring match against lesson title, part title, or chapter name); automatically expands matching parts; clicking an unlocked lesson navigates via Next.js `<Link>`, while clicking a locked lesson opens Sign-In or Paywall.
- **Processing Workflow:**
  1. `D` component (`0dt-e-_vu20ur.js` lines 46–158) trims/lowercases search state `r`.
  2. Filters static curriculum array `j` across parts and chapters, keeping local lesson numbering (`n: ++p`) intact.
  3. Forces `open = true` whenever search query `G` is non-empty; otherwise respects manual toggles stored in module map `C` or defaults (`j < 2 || d === I`).
  4. Saves `.tree` `scrollTop` in module variable `B` and centers `.les.active` on layout.
- **UI Components:** `aside` / `aside.drawer`, `.search input`, `.tree`, `.part`, `.ph`, `.pbody`, `.chap`, `.ch`, `.les`.
- **Dependencies:** React state/refs, Next.js `<Link>`, static curriculum tree `j` & short-label map `k`.
- **Error Handling:** Null-checks optional chapter names (`(a || "").toLowerCase()`); hides parts with zero matching rows (`if (!r.length) return null`); prevents default navigation on locked lessons.
- **Free vs. Paid Functionality:** Searching, browsing, and expanding all 12 parts and 110 lesson titles is **100% free** without sign-in; opening the 102 locked lessons triggers sign-in/purchase.

---

## Tool 3: Lesson Progress Tracker & Cloud Sync

- **Purpose:** Tracks completed lessons across the 110-lesson curriculum, updates completion percentages in real time, and drives the adaptive `"Continue with ..."` CTA.
- **Inputs:** Clicks on sidebar completion checkboxes (`span.bul[role="checkbox"]`) or finishing a lesson via `Finish lesson →`.
- **Outputs:**
  - Updates `localStorage["done"]` (JSON array of completed lesson titles).
  - Updates header `.ppill` (`X / 110 lessons`, progressbar `aria-valuenow`, `%`), sidebar part counts (`.cnt`), sidebar footer (`PROGRESS X / 110`), and Welcome CTA (`Get Started →` -> `Continue with <Next Lesson> →`).
  - Sends `PUT /api/progress` when signed in.
- **Processing Workflow:**
  1. `useSyncExternalStore` hook `u()` subscribes to custom `mlc-done` and `storage` events (`0dt-e-_vu20ur.js` lines 11–36).
  2. Clicking `.bul` calls `e.preventDefault(); e.stopPropagation()` so navigation does not fire, toggles the lesson title in `localStorage["done"]`, and dispatches `mlc-done`.
  3. On mount with `account.signedIn === true`, fetches `GET /api/progress`: if `done` is an array, updates local store without re-uploading (`w(b, false)`); otherwise uploads non-empty local progress via `PUT /api/progress`.
- **UI Components:** `span.bul[role="checkbox"]`, header `.ppill` (`role="progressbar"`), `.sfoot`, and Welcome CTA `ae`.
- **Dependencies:** `window.localStorage`, `useSyncExternalStore`, `fetch("/api/progress")`, and `z`/`$` sets of valid curriculum titles.
- **Error Handling:** Wraps `JSON.parse` in `try/catch` (returning `[]` on malformed storage); ignores `Welcome` toggles (`d !== g`); swallows `/api/progress` network errors (`.catch(() => {})`) so offline/guest tracking never fails.
- **Free vs. Paid Functionality:** Local tracking (`localStorage`) is **free** without sign-in on unlocked lessons; cross-device server sync (`GET`/`PUT /api/progress`) requires **Google sign-in** (free to create an account); locked lessons disable checkboxes (`className="bul nt"`).

---

## Tool 4: Inline Context Glossary Popover (`#tip`)

- **Purpose:** Automatically detects and highlights technical ML terms inside lesson prose and displays plain-English definitions on demand without leaving the lesson step.
- **Inputs:** Clicks on underlined `.kw[data-g]` spans; dismissal via `×` button, clicking outside `#tip`, pressing `Escape`, scrolling, or resizing the window.
- **Outputs:** Floating `#tip` dialog (`role="dialog"`, `aria-live="polite"`) displaying term heading (`<h5>`) and definition (`<p>`), positioned dynamically near the clicked word.
- **Processing Workflow:**
  1. Component `K` filters lesson-scoped glossary items `i` and compiles regexes `RegExp("(?<![\\w@])(?:" + a.m + ")(?![\\w@])", "gi")` (`0dt-e-_vu20ur.js` lines 172–226).
  2. Splits HTML strings by tags (`/(<[^>]+>)/`) so HTML attributes are never altered; collects non-overlapping matches (longest match wins on tie) and uses a per-lesson `Set` so each term is wrapped in `<span class="kw" data-g="...">` only on its first occurrence.
  3. On click, `useLayoutEffect` measures `el.getBoundingClientRect()` and `#tip` dimensions, clamps horizontal position (`12px` margin), and flips `#tip` above the term if `bottom + height > innerHeight - 12`.
- **UI Components:** `span.kw[data-g]`, floating `div#tip`, close button `.x`.
- **Dependencies:** Lesson `glossary` SSR prop, DOM `getBoundingClientRect()`, `document` click/keydown/scroll listeners.
- **Error Handling:** Null-checks `#tip` and `o` state; falls back to `+(c.dataset.g ?? 0)`; ignores empty text fragments.
- **Free vs. Paid Functionality:** Available **free** inside the 8 free lessons; only accessible in the 102 paid lessons after purchase.

---

## Tool 5: Standalone ML Glossary Directory (`/glossary` & `/glossary/[letter]`)

- **Purpose:** Publicly browsable reference dictionary of **824** ML, deep learning, and LLM terms organized alphabetically.
- **Inputs:** Navigation to `/glossary`, clicking any of the 27 letter pills (`0-9`, `A`–`Z`) or term anchor links (`/glossary/<letter>#<slug>`).
- **Outputs:** Term counts per letter pill on `/glossary`, jump links to term anchors, and full plain-English definitions on `/glossary/[letter]` (`ev_423c7276...` step 07, `deep_capture.json` step 03).
- **Processing Workflow:** Server-rendered Next.js pages (`SSG/ISR`) grouping glossary entries into 27 letter buckets (`0-9`, `a`–`z`) with anchor IDs and `BreadcrumbList` JSON-LD.
- **UI Components:** Standalone top header (`MLCrunch` + `Start free lesson`), 27 letter filter pills, alphabetical link grid (`/glossary`), and definition list (`/glossary/[letter]`).
- **Dependencies:** Next.js `<Link>`, static glossary dataset, `0ifp0nn6htror.css`.
- **Error Handling:** Unknown letters fall back to standard Next.js routing/404.
- **Free vs. Paid Functionality:** **100% free**, no sign-in or purchase required.

---

## Tool 6: Curriculum Explorer & Locked Lesson Previewer (`/curriculum` & `/learn/[slug]`)

- **Purpose:** Lets prospective learners inspect the full 110-lesson syllabus, chapter structure, learning objectives, and step titles across all 12 parts before signing in or paying.
- **Inputs:** Visiting `/curriculum`, clicking part anchor pills (`Part 1`–`Part 12`), visiting `/curriculum/[part]`, or visiting any locked `/learn/[slug]`.
- **Outputs:** Part index with `Free` badges, per-lesson learning outcome bullets, step title lists, and `Previous` / `Next` / `Related` lesson links (`13_wait_locked.png`, `05_wait_curriculum.png`, `01_wait_part.png`).
- **Processing Workflow:** `/curriculum` and `/curriculum/[part]` render full metadata statically with `schema.org/ItemList` JSON-LD; locked `/learn/[slug]` routes strip `steps` and `glossary` server-side and pass `state: { kind: "locked", title, outline }`.
- **UI Components:** Part anchor pills, `Free` badges, `.locked` preview card (`.lk-list`, `.lk-steps`, `.lk-links`, CTA button).
- **Dependencies:** Next.js App Router, `<Link>`, server entitlement gate.
- **Error Handling:** Unpublished slugs render `state.kind === "soon"` (`"This lesson is coming soon."`); invalid slugs return Next.js 404.
- **Free vs. Paid Functionality:** **100% free** to browse and preview; unlocking the full interactive steps requires Google Sign-In + lifetime purchase.

---

## Tool 7: Light / Dark Theme Switcher

- **Purpose:** Switches the entire workspace (including SVG diagram CSS variables and Google Sign-In button style) between warm parchment light mode and charcoal dark mode, persisting across sessions.
- **Inputs:** Click on `button.tswitch[role="switch"][aria-label="Dark mode"]`.
- **Outputs:** Sets `data-theme="dark"|"light"` on `<html>`, writes `localStorage["theme"]`, dispatches `mlc-theme` event, and switches Google GSI button theme (`outline` <-> `filled_black`).
- **Processing Workflow:**
  1. Inline pre-hydration `<script>` (`try{document.documentElement.setAttribute('data-theme',localStorage.getItem('theme')||'light')}catch(e){}`) prevents flash of wrong theme (`11_wait_linear_reg.html`).
  2. Component `Q` (`0dt-e-_vu20ur.js` lines 563–590) uses `useSyncExternalStore` on `mlc-theme` to keep `aria-checked` synchronized.
- **UI Components:** Pill toggle `.tswitch` with sliding `.knob`, sun SVG, and moon SVG.
- **Dependencies:** `localStorage`, `mlc-theme` custom event, CSS custom properties in `0ifp0nn6htror.css`.
- **Error Handling:** Wraps `localStorage.getItem` / `setItem` in `try/catch` so restricted storage modes fall back to `"light"` without throwing.
- **Free vs. Paid Functionality:** **100% free**, no sign-in required.

---

## Tool 8: FAQs Modal & Support Email Copy Tool

- **Purpose:** Provides self-service answers to 12 common product/billing/navigation questions, quick links to legal/reference pages, and one-click support email copying.
- **Inputs:** Click on `?` button (`.help-btn[aria-label="FAQs"]`), clicks on `<summary>` accordions, click on copy button (`.help-copy`), or dismissal via `×` / backdrop / `Escape`.
- **Outputs:** Modal dialog (`role="dialog"`, `aria-modal="true"`) locking background body scroll, displaying 12 expandable `<details>` items, links to `/curriculum`, `/glossary`, `/refund`, `/terms`, `/privacy`, `mailto:support@mlcrunch.app`, and an 1800ms checkmark state on copy (`more_capture.json` step 03).
- **Processing Workflow:** Component `V` (`0dt-e-_vu20ur.js` lines 597–675) toggles modal state, saves/restores `document.body.style.overflow`, attaches `Escape` listener, and calls `navigator.clipboard?.writeText("support@mlcrunch.app")`.
- **UI Components:** `.help-btn`, `.help-modal`, `.help-box`, `details.help-q`, `.help-legal`, `.help-copy`.
- **Dependencies:** Browser Clipboard API (`navigator.clipboard`), Next.js `<Link>`.
- **Error Handling:** Optional chaining on `navigator.clipboard?.writeText(...)` with `.catch(() => {})`; cleanly restores `body.style.overflow` on unmount/close.
- **Free vs. Paid Functionality:** **100% free**, no sign-in required.

---

## Tool 9: Google Sign-In, Account Menu & Stripe Paywall Flow

- **Purpose:** Authenticates users via Google to persist progress across devices and unlocks all 102 paid lessons via one-time Stripe Checkout.
- **Inputs:** Click on `Sign in` (`.gsign`), locked lesson CTA, `Continue with Google`, `Pay <price>`, or `Sign out` form button.
- **Outputs:**
  - Opens `.modal.signin` rendering Google GSI pill button (`width: 280`).
  - When signed in (`AccountMenu`), shows user avatar initial, name, email, `MLCrunch Pro` status (if `paid`), and `POST /auth/signout` form.
  - When signed in and unpaid, clicking `Pay <price>` calls `POST /api/checkout` and redirects `window.location.href` to Stripe Checkout.
- **Processing Workflow:**
  1. Module `87457` (`2pu4_xefkoern.js`) lazily injects `https://accounts.google.com/gsi/client` via `requestIdleCallback`.
  2. Generates UUID nonce + SHA-256 hex digest, initializes Google GSI, and on credential callback executes `supabase.auth.signInWithIdToken({ provider: "google", token, nonce })`, then redirects via `window.location.assign(next)`.
  3. If GSI fails to load or `client_id` is absent, falls back to `supabase.auth.signInWithOAuth({ provider: "google", options: { redirectTo: origin + "/auth/callback?next=..." } })`.
  4. `PaywallModal` (`N` in `0dt-e-_vu20ur.js`) tracks `paywall_seen`, `signin_click`, and `checkout_click` analytics events; on checkout click, `POST /api/checkout` -> `window.location.href = b.url` (or `POST /api/dev-unlock` when `!account.authEnabled`).
- **UI Components:** `.gsign`, `.modal.signin`, `.um` / `.um-menu` (`AccountMenu`), `.modal` (`PaywallModal`).
- **Dependencies:** Google Identity Services (`80609088759-binb8d2jbib7g14o9slupav1p0buucg0.apps.googleusercontent.com`), `@supabase/ssr` `0.12.7` (`https://wqctbgnpelnwnlpyzmgd.supabase.co`), Stripe Checkout backend (`/api/checkout`), Web Crypto API (`crypto.subtle.digest`).
- **Error Handling:**
  - GSI script load failure sets `i.current = true` and falls back seamlessly to Supabase OAuth redirect.
  - `signInWithIdToken` error displays `"Sign in failed. Please try again."` inline (`#c2410c`).
  - `POST /api/checkout` non-OK response throws `Error(b.error ?? "Could not start checkout")`, caught and displayed inline in `PaywallModal` while resetting loading state.
- **Free vs. Paid Functionality:** Creating/using a Google account is **free** (enables cloud progress sync). Unlocking the 102 gated lessons requires completing the **one-time lifetime payment** (`₹449` PPP / `$9.99` FAQ).

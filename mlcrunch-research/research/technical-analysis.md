# Technical Architecture & Evidence Analysis

## 1. Technology Stack & Evidence

| Layer | Technology | Observed Evidence |
| :--- | :--- | :--- |
| **Framework & Bundler** | Next.js App Router + Turbopack + React Server Components | `/_next/static/immutable/chunks/turbopack-2wermtckgezei.js`, `?_rsc=` prefetch calls (`home_capture.json`), `self.__next_f` Flight payloads (`11_wait_linear_reg.html`) |
| **Styling** | Tailwind CSS v4 utilities + custom CSS variables | `0ifp0nn6htror.css` (`47,668` bytes, `--spacing:.25rem`, custom theme tokens) |
| **Authentication & DB** | Supabase SSR (`@supabase/ssr` `0.12.7`) + Google Identity Services | `2pu4_xefkoern.js` (`createBrowserClient`, `https://wqctbgnpelnwnlpyzmgd.supabase.co`, `flowType:"pkce"`, `signInWithIdToken` & `signInWithOAuth`), `/privacy` |
| **Payments** | Stripe Checkout (server-created redirect session) | `0dt-e-_vu20ur.js` (`POST /api/checkout` -> `window.location.href = b.url`), `/terms`, `/privacy` |
| **Hosting & Analytics** | Vercel + Vercel Web Analytics (`@vercel/insights`) | `/_vercel/insights/script.js` (`4,518` bytes), `I.event(...)` calls in `0dt-e-_vu20ur.js` |

---

## 2. Exported JavaScript Bundles & Static Analysis (REA)

Using `rea export-web-scripts` (`ev_a7a3cd924b59dc1e71a479f0cf4a326e6c81ce8c2ea104faa3db9d1995e1a54b`) and `rea analyze-javascript-application` (`ev_7f5ce8b1009612029ec170d75445072b0f4e09719da52eb5d35cd92c35a195c6`), 11 scripts (`1,073,875` bytes total) were inventoried:

- `0dt-e-_vu20ur.js` (`45,743` B, REA node `jag_node_df7562372ca0f0a45898240aef05424f581a194e08afe4dca054002391caf89d`): Main `AppShell` dashboard, `CourseSidebar`, `LessonPlayer`, `PaywallModal`, `FAQModal`, `UserMenu`, `ProgressPill`, `WelcomeView`, and curriculum manifest `j`.
- `2pu4_xefkoern.js` (`269,553` B, `jag_node_5167d476902c5bb4943675eda2a78b350e60ea51c98aa698928d113f30cb065a`): Supabase SSR browser client, Google GSI `SignInModal` (module `87457`), `@vercel/insights` client, and Buffer polyfill.
- `3g_zagls8j8a9.js` (`230,009` B), `3pg13eswcou_o.js` (`170,938` B), `2z6n81chw9yez.js` (`28,724` B), `36myozxih_714.js` (`13,756` B), `turbopack-2wermtckgezei.js` (`11,776` B), `3nkuzkgqbuu7k.js` (`7,871` B), `1p9uu9nf5-a1r.js` (`5,361` B): Next.js App Router, React DOM, and Turbopack runtime chunks.
- `/_vercel/insights/script.js` (`4,518` B) and `https://accounts.google.com/gsi/client` (`285,626` B): Third-party analytics and Google Identity Services.

---

## 3. Client-Side Data Flow & State Management

### 3.1 Server-to-Client RSC Hydration
Every `/learn/[slug]` response embeds Flight props into `AppShell`:
- `slug`: string
- `paid`: boolean (server-checked entitlement)
- `available`: array of `111` published lesson titles (incl. `Welcome`)
- `account`: `{ signedIn, email, name, authEnabled, price, was }` (observed unauthenticated: `price: "₹449"`, `was: "₹899"` — PPP/geo-localized server-side)
- `state`:
  - `{ kind: "ok", lesson, glossary, next, prev }` (only sent for free lessons or entitled paid accounts)
  - `{ kind: "locked", title, outline: { sub, learn, steps, links } }` (lesson steps & SVG markup are **not** sent to unpaid clients)
  - `{ kind: "soon", title }`

### 3.2 Progress Sync & Storage Keys
- **`localStorage["done"]`:** JSON array of completed lesson titles. Managed via `useSyncExternalStore` subscribing to `mlc-done` and `storage` events (`0dt-e-_vu20ur.js` lines 11–36).
- **`localStorage["theme"]`:** `"light"` or `"dark"`. Read synchronously by an inline `<script>` before hydration to prevent theme flash; updates dispatch `mlc-theme`.
- **`sessionStorage["splash"]`:** Set to `"1"` on first page load in a tab; subsequent loads set `data-nosplash` on `<html>`.
- **Signed-in Sync (`GET` & `PUT /api/progress`):** When `account.signedIn` transitions to `true`, the client fetches `GET /api/progress`. If `done` is an array, it replaces local state without re-uploading (`w(b, false)`). Otherwise, if local `done` is non-empty, it seeds the server via `PUT /api/progress`. Subsequent toggles update `localStorage` first and fire-and-forget `PUT /api/progress`.

### 3.3 SVG Diagram & Glossary Engine
- **Cumulative SVG Engine:** Renders `<defs>` arrowheads + `steps.slice(0, step + 1)` inside `<g class="static">` (prior steps) and `<g class="new">` (current step). In `useLayoutEffect`, elements matching `.fade[opacity], .pop[opacity]` have their `opacity` attribute moved to `--o`, and any IDs in `step.hide` get `display: none`.
- **Glossary Auto-Linker:** Precompiles `RegExp("(?<![\\w@])(?:" + term.m + ")(?![\\w@])", "gi")` for lesson-scoped glossary entries, splits HTML strings on tags (`/(<[^>]+>)/`), sorts matches by start index (ties broken by longest match), and tracks a per-lesson `Set` so each glossary term is underlined once per lesson.

---

## 4. Publicly Observed API & Auth Interfaces

| Endpoint | Method | Caller / Trigger | Request / Response Shape |
| :--- | :--- | :--- | :--- |
| `/api/progress` | `GET` | Signed-in `AppShell` mount | Returns `{ done: string[] }` |
| `/api/progress` | `PUT` | Completion toggle when `signedIn` | Body `{ done: string[] }`, `Content-Type: application/json` |
| `/api/checkout` | `POST` | Paywall `Pay <price>` button | Returns `{ url: string }` or `{ error?: string }` (`!a.ok` throws) |
| `/api/dev-unlock` | `POST` | Paywall button when `!authEnabled` | Dev-only unlock simulation followed by `router.refresh()` |
| `/auth/signout` | `POST` | `AccountMenu` `<form>` submit | Server sign-out & cookie clearing |
| `/auth/callback` | `GET` | Supabase OAuth fallback redirect | Query `?next=<encoded_path>` |

---

## 5. Error Handling & Analytics

- **Graceful Client Fallbacks:** `localStorage` operations and `JSON.parse` wrap in `try/catch` (returning `[]` or `"light"`). `PUT/GET /api/progress` swallow network errors (`.catch(() => {})`) so local progress never blocks UI.
- **Auth Resilience:** Google GSI loads lazily via `requestIdleCallback`; if script loading fails or `client_id` is unset, `SignInModal` automatically falls back to `supabase.auth.signInWithOAuth` redirect flow.
- **Checkout & Sign-In Errors:** `PaywallModal` catches failed `POST /api/checkout` responses and renders `b.error ?? "Could not start checkout"` inline (`#c2410c`); `SignInModal` renders `"Sign in failed. Please try again."` on `signInWithIdToken` error.
- **Analytics Events:** Tracks `lesson_started`, `step_reached`, `paywall_seen`, `checkout_click`, and `signin_click` via `@vercel/insights`.

---

## 6. Consolidated REA Evidence Index

| Evidence ID | Capture / Operation | Scope Verified |
| :--- | :--- | :--- |
| `ev_04fd1d6a3b8fd6a6d1efe2d9e2acc1dce78e56ff6d832f2816e762c43aaa7a5c` | `capture_browser_scenario` (`home_capture.json`) | Homepage DOM, accessibility tree, screenshot, cookies/sessionStorage, RSC prefetches, Google GSI iframe |
| `ev_a7a3cd924b59dc1e71a479f0cf4a326e6c81ce8c2ea104faa3db9d1995e1a54b` | `export_web_scripts` (`export_scripts_result.json`) | 11 exported scripts with SHA-256 digests and byte lengths |
| `ev_7f5ce8b1009612029ec170d75445072b0f4e09719da52eb5d35cd92c35a195c6` | `analyze_javascript_application` (`js_app_evidence.json`) | Static AST/semantic graph across exported scripts (`ev_3b148ae6...` summary, `ev_4c6c1c1f...` `0dt` item view) |
| `ev_f530dd7ff773f8201c5f8dc16741a718f87fceeaceee171bfddcaf5c337acbd4` | `capture_browser_scenario` (`pages_capture.json`) | Search (`XGBoost`), Dark mode, Sign-In modal, free & locked lessons, `/refund`, `/terms`, PPP pricing, `app.css` |
| `ev_423c72766e4717b9971c9c4cddfa3724ece419a09c3e75dc1560c247a680576c` | `capture_browser_scenario` (`more_capture.json`) | 12-item FAQs modal, `/curriculum`, `/glossary`, `Next:` step transitions, `sitemap.xml`, `robots.txt` |
| `deep_capture.json`, `interact_capture.json`, `mobile_capture.json` | `capture_browser_scenario` | `/curriculum/[part]`, `/glossary/[letter]`, `/privacy`, `#tip` popover, `localStorage["done"]`, `390x844` drawer & `vbM` |
| `ev_4d02fd76bb7112c080d1c3603b26a32e4cf36f387cb996cc1ffbf4e593eac8b6` | `capture_browser_scenario` (`dashboard_capture.json`) | Part accordion toggle, FAQ accordion, sidebar locked click, stepper jump, `ArrowRight`, `Continue with...` CTA, `/dashboard` & `/account` 404 probes |

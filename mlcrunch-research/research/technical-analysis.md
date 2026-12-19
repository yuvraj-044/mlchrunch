# Publicly Observable Frontend Architecture

**Target:** `https://mlcrunch.app/`  
**Investigation Date:** December 19, 2026  
**Methodology:** REA (`rea-agents@6.7.0`) browser scenario captures, `export-web-scripts`, `analyze-javascript-application`, and direct static inspection of exported bundles and captured DOM/Flight payloads.

---

## 1. Framework & Libraries (Verified vs. Inferred)

| Component | Detected Technology & Exact Version | Verification Status & Evidence |
| :--- | :--- | :--- |
| **Meta-Framework** | **Next.js `16.5.1` (App Router)** | **Verified:** `window.next={version:"16.5.1",appDir:!0}` in `3g_zagls8j8a9.js`; `?_rsc=` prefetch requests and `self.__next_f` Flight streams in `home_capture.json` / `11_wait_linear_reg.html` |
| **UI Library** | **React `19.3.0-canary-89d7b2b4-20261123`** + `react-dom` | **Verified:** Exact canary version string present in `2z6n81chw9yez.js`, `3g_zagls8j8a9.js`, `3pg13eswcou_o.js` |
| **Bundler / Runtime** | **Turbopack** | **Verified:** `turbopack-2wermtckgezei.js` and `globalThis.TURBOPACK` registrations in every chunk |
| **Styling & Font** | **Tailwind CSS v4** utilities + custom CSS tokens + **JetBrains Mono** (`next/font`) | **Verified:** `--spacing:.25rem`, `--default-transition-duration:.15s`, `@font-face{font-family:JetBrains Mono...}` in `0ifp0nn6htror.css` (`47,668` B) |
| **Auth / BaaS SDK** | **`@supabase/ssr` `0.12.7`** + **`@supabase/supabase-js` `2.120.0`** | **Verified:** Exact `"X-Client-Info":"supabase-ssr/0.12.7 createBrowserClient"` and `supabase-js/2.120.0` strings in `2pu4_xefkoern.js` |
| **Analytics** | **`@vercel/analytics` (`@vercel/insights`)** | **Verified:** `/_vercel/insights/script.js` (`4,518` B) + module `28977` in `2pu4_xefkoern.js` (`window.va` event calls) |
| **Icon / Diagram Library** | **Custom inline SVGs** (no third-party icon/chart library detected) | **Verified:** Hand-authored `<svg>` markup for robot logo, lock, sun/moon, Google G, and cumulative lesson diagrams in `0dt-e-_vu20ur.js` |
| **State Management** | **Built-in React Hooks + `useSyncExternalStore`** (no Redux/Zustand) | **Verified:** `0dt-e-_vu20ur.js` uses `useState`, `useMemo`, `useCallback`, `useSyncExternalStore` on `localStorage` + `window` events |

---

## 2. JavaScript Modules Inventory

Exported via `rea export-web-scripts` (`ev_a7a3cd924b59dc1e71a479f0cf4a326e6c81ce8c2ea104faa3db9d1995e1a54b`) and analyzed via `rea analyze-javascript-application` (`ev_7f5ce8b1009612029ec170d75445072b0f4e09719da52eb5d35cd92c35a195c6`):

| Chunk File | Size | Turbopack Module IDs (Sample / Key) | Role |
| :--- | :---: | :--- | :--- |
| `0dt-e-_vu20ur.js` | `45,743` B | `63784` (main app), `18566` (`useRouter` re-export) | **Application Core:** `AppShell`, `CourseSidebar`, `LessonPlayer`, `WelcomeView`, `PaywallModal`, `FAQModal`, `UserMenu`, `ProgressPill`, `ThemeSwitch`, curriculum manifest `j` |
| `2pu4_xefkoern.js` | `269,553` B | `87457` (`SignInModal` + Supabase client), `28977` (`@vercel/analytics`), `9156` (cookie serializer), `230`/`321` (`Buffer` polyfill) | **Auth, Analytics & Polyfills:** Supabase SSR PKCE client, Google GSI loader/modal, Vercel event tracker |
| `3g_zagls8j8a9.js` | `230,009` B | `94553` (App Router mount) + 24 runtime modules | **React DOM & Next.js Bootstrap** (`window.next` initialization) |
| `3pg13eswcou_o.js` | `170,938` B | `76562` (`useRouter`), `90809`, `5550` + 85 modules | **Next.js Client Router & RSC Flight Client** |
| `2z6n81chw9yez.js` | `28,724` B | `71645` (`react`), `43476` (`react/jsx-runtime`) + 30 modules | **React Core & JSX Runtime** |
| `36myozxih_714.js` | `13,756` B | `28298` (`useRouterBFCache`) + 15 modules | **App Router BFCache & Navigation State** |
| `turbopack-2wermtckgezei.js` | `11,776` B | Runtime loader (`globalThis.TURBOPACK`) | **Turbopack Module Runtime** |
| `3nkuzkgqbuu7k.js` | `7,871` B | `22016` (`<Link>` + `useLinkStatus`) + 5 modules | **Next.js `<Link>` Component** |
| `1p9uu9nf5-a1r.js` | `5,361` B | `18576` (`ErrorBoundary` / `WarningIcon`), `68027` | **Next.js Default Error UI** |
| `/_vercel/insights/script.js` | `4,518` B | External script | **Vercel Web Analytics Collector** |
| `accounts.google.com/gsi/client` | `285,626` B | External script | **Google Identity Services (One Tap / Button)** |
| `0c0hxoamwjsbw.js` | Unknown | Referenced in HTML `<script>` tags (`11_wait_linear_reg.html`) | **Unverified:** Not exported in capture bodies; likely Turbopack chunk manifest/loader |

---

## 3. Publicly Exposed API Interfaces (Client-Observed)

All routes below were observed directly in `0dt-e-_vu20ur.js`, `2pu4_xefkoern.js`, `home_capture.json`, and `robots.txt` (`Disallow: /api/`, `Disallow: /auth/`):

| Interface | Method | Trigger | Observed Client Contract |
| :--- | :---: | :--- | :--- |
| **`/api/progress`** | `GET` | Signed-in `AppShell` mount | Expects JSON `{ done: string[] }` |
| **`/api/progress`** | `PUT` | Signed-in lesson completion toggle | Sends `Content-Type: application/json`, body `{ done: string[] }`; swallows errors |
| **`/api/checkout`** | `POST` | Paywall `Pay <price>` click (`signedIn`) | Expects JSON `{ url: string }` or `{ error?: string }`; redirects `window.location.href = b.url` |
| **`/api/dev-unlock`** | `POST` | Paywall click when `!account.authEnabled` | Dev-only unlock simulation followed by `router.refresh()` |
| **`/auth/signout`** | `POST` | `AccountMenu` `<form>` submit | Server-side sign-out & cookie clearing |
| **`/auth/callback`** | `GET` | OAuth redirect fallback (`?next=<path>`) | PKCE code exchange redirect target |
| **Next.js RSC Routes** | `GET` | `<Link>` hover/viewport prefetch & navigation | `?_rsc=<hash>` Flight payloads for `/`, `/learn/[slug]`, `/curriculum`, `/glossary` |
| **Supabase Auth Token** | `POST` | `signInWithIdToken` | `https://wqctbgnpelnwnlpyzmgd.supabase.co/auth/v1/token?grant_type=id_token` (constructed by `supabase-js`) |

---

## 4. Client-Side Data Flow

1. **Pre-Hydration Inline Script (`<head>`):**
   - Reads `localStorage["theme"]` (default `"light"`) and sets `data-theme` on `<html>` to avoid FOUC.
   - Reads `sessionStorage["splash"]`: if absent, marks `sessionStorage["splash"] = "1"` (plays robot splash animation); if present, sets `data-nosplash` on `<html>`.
2. **Server-to-Client Hydration (RSC / Flight):**
   - Hydrates `AppShell` with `{ slug, paid, account: { signedIn, email, name, authEnabled, price, was }, available, state }`.
   - For unlocked lessons, `state.kind === "ok"` supplies `{ lesson, glossary, next, prev }`. For locked lessons, `state.kind === "locked"` supplies only `outline` (`sub`, `learn`, `steps` titles, `links`).
3. **Reactive Progress Store (`localStorage["done"]`):**
   - Managed via `useSyncExternalStore(subscribe, () => localStorage.getItem("done") ?? "[]", () => "[]")`.
   - Local mutations dispatch `window.dispatchEvent(new Event("mlc-done"))`, updating header `.ppill`, sidebar counts, `.sfoot`, and `/` CTA simultaneously.
   - When `account.signedIn === true`, `AppShell` reconciles with `GET /api/progress` on mount (preferring server `done` array if returned; otherwise uploading non-empty local `done` via `PUT /api/progress`).

---

## 5. Authentication Flow at the UI Level

Observed directly in `2pu4_xefkoern.js` (module `87457`) and `0dt-e-_vu20ur.js`:

1. **Lazy Script Initialization:** On mount, `requestIdleCallback` (300ms fallback) injects `https://accounts.google.com/gsi/client` once.
2. **Nonce & GSI Setup:** Generates `crypto.randomUUID()` as raw nonce, hashes it via `crypto.subtle.digest("SHA-256", ...)`, and calls `google.accounts.id.initialize({ client_id, nonce: sha256Hex, callback })`.
3. **Opening Sign-In (`mlcrunch:signin` custom event):**
   - Triggered by top-bar `Sign in` button, clicking a locked lesson in the sidebar while signed out, or clicking `Sign in to continue` on a locked lesson page / paywall modal.
   - Opens `.modal.signin` (`"Sign in to MLCrunch"`) and renders the Google pill button (`theme: "dark" ? "filled_black" : "outline"`, `width: 280`).
4. **Credential Exchange & Redirect:**
   - On Google callback, calls `supabase.auth.signInWithIdToken({ provider: "google", token: credential, nonce: rawNonce })`.
   - On error: displays `"Sign in failed. Please try again."` inside the modal.
   - On success: navigates via `window.location.assign(returnUrl)` so SSR/RSC re-renders with authenticated session cookies.
5. **OAuth Fallback:** If GSI fails to load or `client_id` is missing, dispatches `supabase.auth.signInWithOAuth({ provider: "google", options: { redirectTo: origin + "/auth/callback?next=...", queryParams: { prompt: "select_account" } } })`.
6. **Signed-In State & Sign-Out:** `AppShell` renders `AccountMenu` (`.um` with avatar initial, name/email, `Pro` badge when `paid === true`, and `<form action="/auth/signout" method="post">`).

---

## 6. Third-Party Integrations

| Provider | Client Integration Point | Observed Purpose & Evidence |
| :--- | :--- | :--- |
| **Google Identity Services** | `https://accounts.google.com/gsi/client` + `gsi/button` iframe | Google Sign-In (`client_id`: `80609088759-binb8d2jbib7g14o9slupav1p0buucg0.apps.googleusercontent.com`) |
| **Supabase** | `https://wqctbgnpelnwnlpyzmgd.supabase.co` (`sb_publishable_...` anon key) | PKCE auth session cookies (`@supabase/ssr`), Google ID token exchange, database persistence (confirmed by `/privacy`) |
| **Stripe** | Server-side via `POST /api/checkout` -> `window.location.href = b.url` | Hosted one-time payment checkout (confirmed by `/terms`, `/privacy`, and `0dt-e-_vu20ur.js`) |
| **Vercel & Vercel Analytics** | `/_vercel/insights/script.js` + module `28977` | Hosting & custom event tracking (`lesson_started`, `step_reached`, `paywall_seen`, `checkout_click`, `signin_click`) |

---

## 7. Client-Side Processing

- **Cumulative SVG Diagram Assembly:** Builds `<svg>` HTML from `steps[0..step]`, assigning `.static` to prior layers and `.new` to the active step, copying `opacity` attributes to `--o`, and hiding `#id` selectors listed in `step.hide`.
- **Glossary Auto-Linking:** Compiles word-boundary regexes `(?<![\w@])(?:<m>)(?![\w@])` per lesson, splits HTML on tags so attributes stay untouched, resolves overlapping matches by earliest start / longest length, and highlights each term at most once per lesson.
- **Course Tree Filtering & Difficulty Derivation:** Filters 110 lessons in-memory (`O(N)` string match) and computes difficulty/duration pills from chapter defaults `F` + lesson override map `G`.
- **Viewport-Aware Positioning:** Dynamically computes `#svgwrap` pixel height on mobile (`<= 800px`) and clamps/flips `#tip` glossary popovers inside viewport bounds.

---

## 8. Verified Findings vs. Assumptions & Unverified Areas

### Verified Directly from Observed Artifacts
- Exact versions: Next.js `16.5.1`, React `19.3.0-canary-89d7b2b4-20261123`, `@supabase/ssr` `0.12.7`, `@supabase/supabase-js` `2.120.0`, Turbopack runtime, Tailwind v4 CSS tokens.
- Exact client module responsibilities, `localStorage`/`sessionStorage` keys (`done`, `theme`, `splash`), custom events (`mlc-done`, `mlc-theme`, `mlcrunch:signin`), client API endpoints, Google GSI + `signInWithIdToken` flow, and server-side stripping of locked lesson `steps`.
- Geo-localized/PPP pricing injection in SSR props (`price: "₹449"`, `was: "₹899"` observed vs. `$9.99` in static FAQ text).

### Assumptions & Inferences (Not Directly Observed)
1. **Backend Database & Stripe Webhooks:** Inferred that Supabase stores user purchase/entitlement and `user_progress` tables updated via `/api/progress` and Stripe webhooks (disclosed in `/privacy` and implied by `GET`/`PUT /api/progress` + `POST /api/checkout`, but server code and SQL schemas were not observed).
2. **`0c0hxoamwjsbw.js` Role:** Referenced in HTML `<script>` tags but absent from exported script bodies; inferred to be a small Next.js/Turbopack chunk manifest/loader.
3. **PPP Pricing Mechanism:** Inferred that server-side IP/geo headers (e.g., Vercel geo headers) select `account.price` and `account.was`; exact country-to-price mapping table is server-side and unobservable.
4. **Authenticated UI Execution:** `AccountMenu` (`Pro` badge) and `PUT /api/progress` live network calls were observed in static JS (`0dt-e-_vu20ur.js`), not executed in a live signed-in session.

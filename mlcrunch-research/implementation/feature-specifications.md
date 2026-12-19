# Independent Feature Implementation Specifications

**Clean-Room Mandate:** This specification describes an independent, original software architecture providing comparable interactive dashboard and learning features. All source code, styling, UI components, lessons, glossary entries, and vector diagrams must be authored independently without copying proprietary code, assets, or data.

---

## 1. System Architecture

- **Framework:** Next.js (App Router, TypeScript) with Server Components for server-side entitlement gating (never shipping gated step content to unpaid clients).
- **Styling:** Tailwind CSS v4 + CSS custom properties (`:root` light theme and `:root[data-theme="dark"]`), monospace-first typography (`JetBrains Mono` via `next/font/google`).
- **Auth & Persistence:** Supabase Auth (Google One Tap `signInWithIdToken` + PKCE OAuth fallback) and PostgreSQL with Row-Level Security (`entitlements`, `user_progress`).
- **Payments:** Stripe Checkout one-time payment sessions + signature-verified webhook handler (`checkout.session.completed`).

---

## 2. Dashboard Component & State Architecture

### 2.1 `AppShell` (Persistent Dashboard Frame)
- **Header (`TopBar`):**
  - Mobile hamburger button (`aria-expanded`, opens slide-over sidebar drawer on `<= 800px`).
  - Brand link (`/`).
  - Global `ProgressPill`: subscribes to `useProgress()` (`X / N lessons`, animated fill bar, percentage).
  - `FaqModalTrigger` (`?` button opening full FAQ dialog with copy-to-clipboard support email).
  - `ThemeSwitch` (`role="switch"`, toggles `data-theme`, persists `localStorage["theme"]`).
  - Auth control: `SignInButton` when signed out; `AccountMenu` (avatar initial, display name, `Pro` pill if `entitled`, dropdown with `POST /auth/signout`) when signed in.
- **Left Sidebar (`CourseSidebar`):**
  - Search `<input>` filtering parts, chapters, and lessons case-insensitively; auto-expands parts with matches.
  - Accordion part list preserving scroll offset and centering active lesson on mount.
  - Per-lesson completion checkbox (`role="checkbox"`) calling `e.preventDefault(); e.stopPropagation()` to toggle completion without navigating; locked lessons display a lock icon and open `AuthModal` (signed out) or `PaywallModal` (signed in).
  - Footer displaying `PROGRESS X / N`.

### 2.2 `WelcomeDashboard` (`/`)
- Main column: `GettingAround` (6 desktop steps / 3 condensed mobile steps) + top-6 `<details>` FAQ accordion.
- Right panel (`>= 1280px`): Adaptive CTA (`Get Started ->` when `completedCount === 0`; `Continue with <NextIncompleteLesson> ->` when `> 0`), `AtAGlance` stats card, `WorkspaceSchematic` SVG, and `PartIndexPills`.

### 2.3 `LessonWorkspace` (`/learn/[slug]`)
- **Unlocked State (`kind === "ok"`):**
  - Header row: Title + duration (`4 min` / `5 min`), difficulty (`Beginner` / `Intermediate` / `Advanced`), and step count pills.
  - `DiagramCanvas`: Accumulates `step.stats` from `0..currentStep` into stat chips (`.set`, `.hot` on active step); renders cumulative SVG layers (`0..currentStep-1` static, `currentStep` animated `.new`); hides IDs listed in `step.hideElementIds`; switches to `mobileViewBox` / `mobileSvgLayer` at `<= 800px`.
  - `StepBar`: Horizontal scrollable step buttons (`1..N`), auto-centered on step change.
  - `NarrativeCard`: Step header + tag, sanitized prose with auto-linked `.kw` glossary spans (matched once per lesson via tag-aware boundary RegEx), `Takeaway` and `InterviewAngle` callouts, `← Back` / `Next: <Step> →` / `Finish lesson →` controls, and keyboard navigation (`←`, `→`, `↑`, `↓`, `Escape`).
  - `LearnChecklist`: Monotonically ticks items off as `maxReachedStep >= checkpoint.unlockAtStepIndex`.
  - `GlossaryPopover`: Viewport-clamped floating dialog anchored to clicked `.kw` element.
- **Locked State (`kind === "locked"`):**
  - Server strips `steps` and `glossary`, returning only `title`, `summary`, `learningOutcomes`, `stepTitles`, and neighbor links (`Previous`, `Next`, `Related`, `/curriculum`) with a `Sign in to continue` or `Unlock` CTA.

---

## 3. Data & API Contracts

### 3.1 Client Progress Store (`useProgress`)
- Backed by `localStorage["done"]` and `useSyncExternalStore` listening to `"storage"` + custom `"progress-updated"` events.
- When `account.signedIn` becomes `true`, fetches `GET /api/progress` -> `{ done: string[] }`. Merges/hydrates server state and sends `PUT /api/progress` (`{ done: string[] }`) on subsequent toggles.

### 3.2 Server Endpoints
| Endpoint | Method | Auth | Contract |
| :--- | :---: | :---: | :--- |
| `/api/progress` | `GET` | Required (`401`) | Returns `{ done: string[] }` for `auth.uid()` |
| `/api/progress` | `PUT` | Required (`401`) | Validates canonical lesson IDs, upserts `user_progress`, returns `{ done }` |
| `/api/checkout` | `POST` | Required (`401`) | Rejects `409` if already `paid`; creates Stripe Checkout Session (`mode: "payment"`), returns `{ url }` |
| `/api/webhooks/stripe` | `POST` | Stripe Signature | Verifies `Stripe-Signature`, idempotently sets `entitlements.paid = true` on `checkout.session.completed` |
| `/auth/callback` | `GET` | Public | Validates relative `next` path (no open redirect), exchanges PKCE code, redirects |
| `/auth/signout` | `POST` | Session | Clears Supabase session cookies, redirects to `/` |

---

## 4. Non-Functional & Verification Requirements

- **Security:** Never leak paid lesson steps in RSC props when unentitled; validate `next` redirect targets against open redirects; sanitize or restrict rich text/SVG to trusted server-side authored content; enforce RLS on all Supabase tables.
- **Testing:** Unit tests (Vitest) for slugifier, glossary auto-linker, and entitlement filter; integration tests for `/api/progress`, `/api/checkout`, and webhook signature verification; Playwright E2E tests covering desktop (`1440x900`) and mobile (`390x844`) dashboard interactions.

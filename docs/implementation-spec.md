# Independent Implementation Specifications

**Clean-Room Principle:** This specification defines an independent implementation offering comparable interactive AI/ML learning features. All source code, styling, UI components, lesson prose, glossary definitions, and SVG diagrams must be authored originally—never copied from third-party proprietary bundles, assets, or content.

---

## 1. Architecture & Recommended Tech Stack

| Layer | Specification | Rationale |
| :--- | :--- | :--- |
| **Framework** | **Next.js (App Router, TypeScript)** | Supports SSR/RSC streaming for instant SEO-friendly lesson & glossary pages, server-side entitlement gating (never leaking paid lesson steps to unauthenticated clients), and route handlers for `/api/*` |
| **Styling** | **Tailwind CSS v4 + CSS Custom Properties** | Clean light/dark theme switching (`[data-theme="dark"]`), warm tactile paper-and-ink palette, monospace-first typography (`JetBrains Mono` via `next/font/google`) |
| **Auth & DB** | **Supabase Auth (Google OAuth / One Tap ID Token) + PostgreSQL with RLS** | Server-verified session cookies (`@supabase/ssr`), user progress table, and purchase entitlement table |
| **Payments** | **Stripe Checkout + Webhook Fulfillment** | One-time lifetime unlock (or configurable pricing tiers), server-side Checkout Session creation, idempotent `checkout.session.completed` webhook handler |
| **Content Storage** | **Typed MDX / JSON / TypeScript Content Modules (Server-Only)** | Keeps lesson steps, diagrams, and glossary definitions strictly on the server until entitlement is verified |
| **Testing** | **Vitest + React Testing Library + Playwright E2E** | Unit tests for slugifier, glossary linker, progress store; E2E tests for step playback, gating, theme, search, and mobile drawer |

---

## 2. Core Data Models & Content Schemas

### 2.1 Curriculum Taxonomy (`src/lib/curriculum.ts`)
```ts
export type Difficulty = "Beginner" | "Intermediate" | "Advanced";

export interface LessonMeta {
  id: string;                 // Stable identifier
  slug: string;               // URL-safe kebab slug
  title: string;              // Full lesson title
  shortTitle?: string;        // Compact sidebar label
  partSlug: string;           // Parent part slug
  partTitle: string;          // e.g. "Part 1: Classical Machine Learning"
  chapterTitle?: string;      // Optional sub-chapter
  order: number;              // Global 1-based lesson number
  durationMinutes: 4 | 5;
  difficulty: Difficulty;
  free: boolean;              // Publicly accessible without payment
  published: boolean;         // False renders "Coming soon" placeholder
  summary: string;            // 1-sentence subtitle
  learningOutcomes: string[]; // Bullet list for preview & "You'll learn"
  stepTitles: string[];       // Public step titles (safe for locked preview)
}
```

### 2.2 Lesson Step & Cumulative Animated Diagram Engine (`src/lib/lesson-types.ts`)
Rather than shipping imperative animation scripts per lesson, represent each lesson as declarative, cumulative vector layers:

```ts
export interface StatChipDef {
  key: string;
  label: string;
}

export interface LessonStep {
  id: string;
  name: string;               // Short stepper tab label
  tag: "PROBLEM" | "CONCEPT" | "MATH" | "SYSTEM" | "CODE" | "RECAP";
  title: string;
  bodyHtml: string[];         // Paragraphs (sanitized HTML/rich text)
  takeawayHtml: string;
  interviewAngleHtml?: string;
  stats?: Record<string, string | number>; // Chips updated at this step
  svgLayer: string;           // Sanitized/author-controlled SVG <g> contents (desktop)
  mobileSvgLayer?: string;    // Optional portrait-optimized SVG <g> (<= 800px)
  hideElementIds?: string[];  // IDs from prior steps to hide once superseded
}

export interface LessonContent extends LessonMeta {
  viewBox: string;            // e.g. "0 0 920 460"
  mobileViewBox?: string;     // e.g. "0 0 400 472"
  legend?: Array<{ colorVar: string; label: string }> | false;
  chips: StatChipDef[];
  learnCheckpoints: Array<{ text: string; unlockAtStepIndex: number }>;
  steps: LessonStep[];
}
```

**Rendering Rules:**
1. Render `<svg viewBox={activeViewBox}>` containing `<defs>` (reusable arrowheads/markers) followed by `steps.slice(0, currentStep + 1)`.
2. Steps `0 .. currentStep - 1` render inside `<g class="layer-static">` where CSS zeroes out entrance animation durations/delays (`animation-duration: 0s !important; animation-delay: 0s !important`) while keeping continuous flow animations (e.g., dashed path offset).
3. Step `currentStep` renders inside `<g class="layer-active">` so `.fade`, `.pop`, and `.grow` CSS keyframes play smoothly with per-element `--delay` custom properties.
4. Any element IDs listed in `hideElementIds` across `0 .. currentStep` are hidden (`display: none`).
5. Compute active chip values by folding `step.stats` from `0 .. currentStep`; mark a chip `set` when populated and `hot` when updated on `currentStep`.

### 2.3 Glossary Term & Auto-Linker (`src/lib/glossary.ts`)
```ts
export interface GlossaryTerm {
  slug: string;
  term: string;               // Display heading
  aliasesPattern: string;     // Safe regex alternation for auto-linking
  definitionHtml: string;     // Plain-English explanation
  letterGroup: string;        // "0-9" | "a".."z"
  lessonTitles?: string[];    // Optional scoping to specific lessons
}
```
- **Auto-Linking Algorithm:** Split HTML segments by tags (`/(<[^>]+>)/`) so attributes and tag names are never matched. Match non-overlapping occurrences using word-boundary lookarounds (`(?<![\w@])(?:...)(?![\w@])`), prioritizing longest match when offsets tie. Track a per-lesson `Set<string>` so each glossary term is underlined only on its first appearance in the lesson.
- **Security:** Author glossary definitions in trusted build-time content files or sanitize via DOMPurify/rehype before rendering.

### 2.4 Database Schema (PostgreSQL / Supabase)
```sql
-- User profile & lifetime entitlement
create table public.entitlements (
  user_id uuid primary key references auth.users(id) on delete cascade,
  paid boolean not null default false,
  stripe_customer_id text,
  stripe_session_id text unique,
  purchased_at timestamptz
);

-- Lesson completion progress
create table public.user_progress (
  user_id uuid primary key references auth.users(id) on delete cascade,
  completed_slugs text[] not null default '{}',
  updated_at timestamptz not null default now()
);

-- Row-Level Security
alter table public.entitlements enable row level security;
alter table public.user_progress enable row level security;

create policy "Users read own entitlement"
  on public.entitlements for select using (auth.uid() = user_id);

create policy "Users manage own progress"
  on public.user_progress for all using (auth.uid() = user_id);
```
*(Entitlement writes occur exclusively via server-side Stripe webhook using service-role credentials—never from client requests.)*

---

## 3. Route & Component Specifications

### 3.1 Routes
| Route | Rendering | Access Rule | Purpose |
| :--- | :--- | :--- | :--- |
| `/` | SSR + Client `AppShell` | Public | Onboarding steps, expandable top-6 FAQs, "At a glance" & "What is inside" cards, adaptive `Get Started` / `Continue` CTA |
| `/learn/[slug]` | Dynamic SSR + Client `AppShell` | Free lessons: public; Paid lessons: checks server session + `entitlements.paid` | Full interactive lesson workspace if entitled, otherwise `LockedPreview` with learning outcomes & step titles |
| `/curriculum` | SSG/ISR | Public | Part anchor pills + full course directory with `Free` badges and `ItemList` JSON-LD |
| `/curriculum/[part]` | SSG/ISR | Public | Part-level breakdown with per-lesson objectives and step summaries |
| `/glossary` | SSG/ISR | Public | A–Z pill index with term counts and anchor links |
| `/glossary/[letter]` | SSG/ISR | Public | Full definitions for all terms in the selected letter group |
| `/privacy`, `/refund`, `/terms` | Static | Public | Policy pages with minimal header (`Back to the course`) |

### 3.2 Key UI Components
1. **`AppShell`:**
   - Top bar (`header.topbar`): Mobile drawer trigger (`.navbtn`), brand logo, overall progress pill (`X / N lessons` + progressbar + `%`), FAQs modal trigger (`?`), light/dark theme switch (`role="switch"`), and `Sign in` button or `AccountMenu` (avatar, name, `Pro` badge when paid).
   - Grid body (`.wrap`): Persistent desktop sidebar (`.drawer` overlay on `<= 800px`) + `<main>` + optional `#side` / `wpanel`.
2. **`CourseSidebar`:**
   - Real-time search `<input>` filtering parts, chapters, and lessons; auto-expands parts matching query; preserves scroll position across route transitions; centers active lesson on mount.
   - Interactive completion checkbox (`.bul`, `role="checkbox"`) on unlocked lessons; lock icon on gated lessons that triggers `onRequestUnlock(slug)`.
   - Footer displaying `PROGRESS X / N`.
3. **`LessonPlayer`:**
   - Top metadata row (`title`, duration pill, difficulty pill, step count pill).
   - `DiagramCanvas`: Stat chips grid + `#svgwrap` + optional legend.
   - `StepBar`: Horizontal scrollable list of numbered step buttons (`done` checkmarks, `cur` highlight, auto-centered via `scrollTo`).
   - `NarrativeCard`: Step header + tag, prose with clickable `.kw` terms, `Takeaway` and `Interview angle` callouts, `<- Back` / `Next: <name> ->` (or `Finish lesson ->`), keyboard listener (`ArrowLeft`, `ArrowRight`, `ArrowUp`, `ArrowDown`, `Escape`), and `You'll learn` progressive checklist (`maxReachedStep >= checkpoint.unlockAtStepIndex`).
   - `GlossaryPopover` (`#tip`): Viewport-clamped floating dialog anchored to clicked `.kw` element, closed via `×`, outside click, `Escape`, scroll, or resize.
4. **`AuthModal` & `PaywallModal`:**
   - `AuthModal`: Renders Google Sign-In button with cryptographic nonce (`signInWithIdToken`) and OAuth redirect fallback (`/auth/callback?next=...`).
   - `PaywallModal`: Displays localized/configured one-time price, value bullets, terms/refund disclosure, and action button (`Continue with Google` if signed out; `Pay <price>` -> `POST /api/checkout` -> Stripe Checkout redirect if signed in).

---

## 4. API Contracts

### 4.1 `GET /api/progress`
- **Auth:** Required (returns `401` if unauthenticated).
- **Response (`200 OK`):** `{ "done": ["linear-regression", ...] }` (or canonical slug/title list).

### 4.2 `PUT /api/progress`
- **Auth:** Required (`401` if unauthenticated).
- **Request Body:** `{ "done": string[] }` — validated against known published lesson identifiers (max array length capped, deduplicated).
- **Response (`200 OK`):** `{ "done": string[] }`.

### 4.3 `POST /api/checkout`
- **Auth:** Required (`401` if unauthenticated).
- **Pre-check:** Rejects with `409 Conflict` if `entitlements.paid === true` (prevents duplicate purchases).
- **Behavior:** Resolves country/currency pricing server-side (e.g., Geo header -> Stripe Price ID mapping), creates a Stripe Checkout Session (`mode: "payment"`, `client_reference_id: user.id`, `customer_email: user.email`, `success_url`, `cancel_url`), and returns `{ "url": session.url }`.

### 4.4 `POST /api/webhooks/stripe`
- **Auth:** Verifies `Stripe-Signature` header using webhook signing secret.
- **Behavior:** On `checkout.session.completed` with `payment_status === "paid"`, idempotently upserts `entitlements` (`paid = true`) for `client_reference_id` / metadata `user_id`.

### 4.5 `GET /auth/callback` & `POST /auth/signout`
- `GET /auth/callback?code=...&next=...`: Validates `next` as a safe same-origin relative path (preventing open redirects), exchanges PKCE code for Supabase session cookies, redirects to `next`.
- `POST /auth/signout`: Clears session cookies via `supabase.auth.signOut()` and redirects to `/`.

---

## 5. Client-Side State & Pre-Hydration Scripts

- **Theme Flash Prevention:** Inline `<script>` in `app/layout.tsx` `<head>` reads `localStorage.getItem("theme")` (default `"light"`) and sets `document.documentElement.dataset.theme` before first paint.
- **Progress Store (`useProgress`):** Implemented via `useSyncExternalStore` subscribing to `storage` (cross-tab) and a custom window event (`progress-updated`).
  - Guest users: persisted strictly in `localStorage`.
  - Sign-in reconciliation: On signed-in hydration, merge union of guest `localStorage` completions and server `user_progress.completed_slugs` (or prefer server if non-empty, syncing guest-only items up cleanly).

---

## 6. Verification & Testing Plan

1. **Unit Tests (Vitest):**
   - Slug generation determinism and uniqueness across all curriculum titles.
   - Glossary auto-linker: ignores HTML tag internals, respects word boundaries, links each term once per lesson, handles overlapping regex matches deterministically.
   - Entitlement gating helper: verifies free vs. paid route resolution never leaks `steps` or `svgLayer` when `paid === false`.
2. **API Integration Tests:**
   - Unauthenticated calls to `GET/PUT /api/progress` and `POST /api/checkout` return `401`.
   - `POST /api/checkout` rejects already-paid accounts with `409`.
   - Stripe webhook signature verification rejects tampered payloads and idempotently grants `paid = true` on valid events.
3. **End-to-End Tests (Playwright):**
   - Desktop (`1440x900`) and mobile (`390x844`) layout checks: sidebar search filtering, drawer open/close, light/dark toggle persistence across reload, step progression (`Next`, `Back`, keyboard arrows), glossary popover open/dismiss, `localStorage` progress increment, and locked lesson preview CTA flow.

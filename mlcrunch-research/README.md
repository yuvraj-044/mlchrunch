# MLCrunch Reverse Engineering & Dashboard Investigation

This directory documents the reverse-engineering investigation of `https://mlcrunch.app/` conducted with **REA (`rea-agents@6.7.0`)**, focusing on publicly accessible pages, exported client bundles, and the interactive MLCrunch learning dashboard (`AppShell`).

## Key Takeaways

- **Dashboard Architecture:** MLCrunch has no separate `/dashboard` or `/account` route (both return HTTP `404`). The persistent `AppShell` on `/` and `/learn/[slug]` **is** the dashboard—combining the top progress/auth/theme bar, searchable 12-part course sidebar, welcome overview or cumulative animated SVG lesson stage, narrative/checklist panel, and modal overlays.
- **Tech Stack:** Next.js App Router + Turbopack + React Server Components (`?_rsc=`), Tailwind CSS v4 + custom light/dark CSS tokens (`JetBrains Mono`), Google Identity Services + `@supabase/ssr` (`0.12.7` PKCE), Stripe Checkout (one-time lifetime unlock with server-side PPP pricing), and Vercel Web Analytics.
- **Dynamic Dashboard Updates:** Completing a lesson via checkbox or `Finish lesson →` updates `localStorage["done"]` and reactively updates the header progress pill (`X / 110 lessons`, `%`), sidebar part counters, sidebar footer, and the `/` welcome CTA (`Get Started` -> `Continue with <Next Lesson>`) via `useSyncExternalStore`, syncing to `PUT /api/progress` when signed in.

## Directory Structure

- [`research/website-overview.md`](file:///Users/yuvii/mlchrunch/mlcrunch-research/research/website-overview.md) — High-level product scope, monetization model, and dashboard overview.
- [`research/pages.md`](file:///Users/yuvii/mlchrunch/mlcrunch-research/research/pages.md) — Complete 155-URL route map and page-by-page analysis.
- [`research/features.md`](file:///Users/yuvii/mlchrunch/mlcrunch-research/research/features.md) — Detailed dashboard breakdown: every section, navigation flow, input/control, display pattern, and dynamic component update.
- [`research/tools.md`](file:///Users/yuvii/mlchrunch/mlcrunch-research/research/tools.md) — Per-tool investigation (purpose, inputs, outputs, workflow, UI, dependencies, error handling, and free vs. paid gating) across all 9 publicly accessible tools.
- [`research/ui-analysis.md`](file:///Users/yuvii/mlchrunch/mlcrunch-research/research/ui-analysis.md) — Visual design tokens, responsive desktop/mobile architecture, SVG animation UX, and accessibility.
- [`research/technical-analysis.md`](file:///Users/yuvii/mlchrunch/mlcrunch-research/research/technical-analysis.md) — Next.js/Turbopack bundle analysis, RSC hydration, auth/checkout/progress flows, and REA Evidence index.
- [`research/limitations.md`](file:///Users/yuvii/mlchrunch/mlcrunch-research/research/limitations.md) — Scope boundaries, unobservable server internals, and REA static-analysis heap limits.
- [`implementation/feature-specifications.md`](file:///Users/yuvii/mlchrunch/mlcrunch-research/implementation/feature-specifications.md) — Clean-room independent implementation specifications.

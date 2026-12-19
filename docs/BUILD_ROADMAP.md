# Build Roadmap — ByteML (Independent MLCrunch Alternative)

**Objective:** Build a full-stack, independently engineered AI/ML interactive learning and study platform reproducing every researched feature of `mlcrunch.app` (free and gated) plus full backend persistence, workspaces, dataset analysis, AI tutor integration, and end-to-end testing.

---

## Architecture Overview

- **Frontend (`frontend/`):** Next.js 16 (App Router) + React 19 + TypeScript + Tailwind CSS v4 (`JetBrains Mono` neo-brutalist warm light/dark design system).
- **Backend (`backend/`):** Python 3.14 + FastAPI + SQLAlchemy 2 + Pydantic v2 + `BackgroundTasks` async job runner.
- **Database & Auth:**
  - Production target: Supabase PostgreSQL + RLS (`supabase/migrations/001_initial_schema.sql`), Supabase Auth, Supabase Storage.
  - Local runnable mode: SQLite (`backend/data/byteml.db`) via SQLAlchemy, PBKDF2-SHA256 + HS256 JWT auth, and local object storage (`backend/storage/`) with identical API contracts and strict per-user isolation.
- **AI & Integrations:**
  - Configurable AI provider registry (`local-rag`, `huggingface`, `openai-compatible`).
  - Built-in local retrieval-augmented ML tutor & interview evaluator (backed by the 110-lesson & glossary corpus) so AI features execute real logic offline, seamlessly upgrading to Hugging Face Inference API (`HF_TOKEN`) or any OpenAI-compatible API when configured.
  - Stripe Checkout integration (`STRIPE_SECRET_KEY`) with a deterministic local sandbox checkout mode for end-to-end purchase/webhook verification without live card credentials.

---

## Build Phases

1. **Phase 1 — Planning & Tracking (Current):** Create `docs/BUILD_ROADMAP.md`, `docs/FEATURE_TRACKER.md`, `docs/IMPLEMENTATION_STATUS.md`.
2. **Phase 2 — Backend & Database Foundation (`backend/`):**
   - Python `uv` / `.venv` environment with FastAPI, SQLAlchemy, PyJWT, Passlib/PBKDF2, httpx, python-multipart, pytest.
   - SQLAlchemy models (`users`, `entitlements`, `user_progress`, `lessons`, `glossary_terms`, `workspaces`, `uploaded_files`, `lesson_notes`, `execution_jobs`, `payment_orders`, `integration_configs`).
   - Supabase PostgreSQL + RLS migration (`supabase/migrations/001_initial_schema.sql`).
   - Seed script generating full 110-lesson curriculum (all 12 parts + Intro, each with multi-step narratives, takeaways, interview angles, stat chips, `You'll learn` checkpoints, and animated SVG diagrams), 300+ glossary terms across `0-9` and `A-Z`, 2 demo accounts (`demo_free@byteml.dev`, `demo_pro@byteml.dev`), and sample CSV datasets.
3. **Phase 3 — Backend APIs & Services (`backend/app/routers/`):**
   - `/api/v1/auth` (register, login, demo-login, me, profile update, signout)
   - `/api/v1/curriculum` & `/api/v1/lessons/{slug}` (entitlement-enforced server gating, search, step outlines)
   - `/api/v1/glossary` (letter groups, search, paginated terms)
   - `/api/v1/progress` (`GET`/`PUT` synced completion tracking)
   - `/api/v1/checkout` & `/api/v1/billing` (Stripe session creation, webhook fulfillment, sandbox checkout completion for local QA, order history)
   - `/api/v1/workspaces`, `/api/v1/files`, `/api/v1/notes` (project management, CSV/JSON/MD file upload + statistical profiling, per-lesson notes)
   - `/api/v1/ai` & `/api/v1/jobs` (AI concept explainer, interview mock quiz evaluator, background dataset/study jobs, execution history)
   - `/api/v1/integrations` (provider config, health probes)
4. **Phase 4 — Frontend (`frontend/`):**
   - Design system (`globals.css` with exact warm light/dark CSS tokens & SVG animation keyframes `@keyframes fi`, `po`, `gr`, `ds`).
   - `AppShell` (topbar, progress pill, FAQs modal, theme switch, auth/account menu, searchable 12-part sidebar, mobile drawer).
   - `/` Welcome dashboard, `/learn/[slug]` interactive lesson player + cumulative SVG engine + `#tip` glossary popover + embedded lesson AI & notes drawer, `/curriculum`, `/curriculum/[part]`, `/glossary`, `/glossary/[letter]`.
   - `/workspace` (projects, dataset CSV upload & profiler, lesson notes), `/ai-tutor` (AI concept explainer & interview drill), `/history` (background job & AI execution history), `/settings` (profile, theme, billing/Pro status), `/integrations` (AI/Supabase/Stripe config), `/login`, `/register`, `/checkout/sandbox`, `/privacy`, `/refund`, `/terms`.
5. **Phase 5 — Verification & QA:**
   - Backend `pytest` suite covering auth, entitlement gating, progress sync, checkout/webhook, file profiling, AI tutor, and background jobs.
   - Frontend TypeScript & Next.js production build + Playwright headless browser E2E verification across desktop and mobile viewports.
   - Produce `docs/FINAL_TESTING_REPORT.md`, `docs/FEATURE_COMPLETION_REPORT.md`, and `docs/KNOWN_LIMITATIONS.md`.

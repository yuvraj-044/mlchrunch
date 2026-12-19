# ByteML — Independent AI/ML Interactive Learning Platform

**ByteML** is an independent, full-stack alternative to `mlcrunch.app`, engineered from clean-room specifications and research documented in [`mlcrunch-research/`](./mlcrunch-research/) and [`docs/`](./docs/). It delivers **110 interactive animated lessons across 12 parts + Intro**, a searchable A–Z ML glossary, server-enforced Free vs. Lifetime Pro entitlement gating, study workspaces with CSV dataset statistical profiling, background analysis jobs, and a configurable AI Study Tutor.

---

## Architecture

```text
┌────────────────────────────────────────────────────────────────────┐
│  Frontend (Next.js 16 App Router · React 19 · TypeScript · TW v4)  │
│  • AppShell + Searchable 12-Part Sidebar + Light/Dark Theme        │
│  • Cumulative SVG LessonPlayer + Inline Glossary Popover (#tip)    │
│  • Workspaces, AI Tutor, Execution History, Settings & Sandbox Pay │
└───────────────────────────────┬────────────────────────────────────┘
                                │ /api/v1/* (Next.js rewrite + cookies)
┌───────────────────────────────▼────────────────────────────────────┐
│  Backend (Python 3.14 · FastAPI · SQLAlchemy 2 · PyJWT)            │
│  • Auth, Entitlement Gating, Progress Sync, Checkout & Webhooks    │
│  • CSV/JSON/MD Profiler, Background Job Runner, AI RAG Synthesizer │
├────────────────────────────────────────────────────────────────────┤
│  Persistence & Integrations                                        │
│  • Local Dev: SQLite (backend/data/byteml.db) + Local Storage      │
│  • Production: Supabase PostgreSQL + RLS + Auth + Storage          │
│  • Payments: Stripe Checkout + HMAC Webhooks (or Sandbox Checkout) │
│  • AI: Local Curriculum RAG, Hugging Face API, OpenAI-Compatible   │
└────────────────────────────────────────────────────────────────────┘
```

---

## Repository Structure

```text
mlchrunch/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entrypoint & lifespan seeder
│   │   ├── config.py                # Pydantic settings (.env)
│   │   ├── database.py              # SQLAlchemy engine & session factory
│   │   ├── models.py                # ORM models (Users, Entitlements, Lessons, Workspaces, Jobs)
│   │   ├── schemas.py               # Request/response Pydantic schemas
│   │   ├── security.py              # PBKDF2 password hashing & HS256 JWT auth
│   │   ├── seed.py                  # Idempotent seeder (111 entries, glossary, demo users, CSV)
│   │   ├── curriculum_catalog.py    # Clean-room 110-lesson + Intro catalog
│   │   ├── diagram_templates.py     # Cumulative declarative SVG diagram builders
│   │   ├── glossary_catalog.py      # 96-term A–Z ML glossary
│   │   ├── routers/                 # auth, curriculum, glossary, progress, billing, workspaces, ai, jobs, integrations
│   │   └── services/                # ai_service, profiler_service, payment_service, storage_service, job_runner
│   ├── supabase/migrations/
│   │   └── 001_initial_schema.sql   # Production PostgreSQL + Row-Level Security schema
│   ├── tests/                       # Pytest API & integration test suite
│   ├── pyproject.toml
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/                     # App Router pages (/, /learn/[slug], /curriculum, /glossary, /workspace, /ai-tutor, /history, /settings, /integrations, /checkout/sandbox, /login, /register, legal)
│   │   ├── components/              # AppShell, CourseSidebar, LessonPlayer, WelcomeView, AuthModal, PaywallModal, FaqModal
│   │   └── lib/                     # api.ts, server-api.ts, progress.ts, types.ts
│   ├── package.json
│   └── .env.example
├── docs/                            # Investigation, roadmap, feature tracker, QA & limitation reports
└── mlcrunch-research/               # Structured reverse-engineering & dashboard research artifacts
```

---

## Core Features

| Area | Capabilities |
| :--- | :--- |
| **Interactive Lessons (`/learn/[slug]`)** | 110 lessons across 12 parts + Intro; cumulative SVG animations (`static` vs `new` layers, `step.hide`), live stat chips, `Takeaway` & `Interview angle` cards, `You'll learn` checkpoints, and keyboard navigation (`←` `→` `↑` `↓` `Esc`). |
| **Course Navigation & Progress** | Real-time sidebar search (`Search (e.g. XGBoost)`), collapsible part accordions, completion checkboxes persisted to `localStorage` and synced via `GET`/`PUT /api/v1/progress`. |
| **Glossary System (`/glossary`)** | Tag-aware inline term auto-linking inside lesson prose with viewport-clamped `#tip` popovers, plus standalone `0-9` / `A`–`Z` directory. |
| **Free vs. Lifetime Pro Gating** | 8 free lessons (`Intro` + `1.1 Regression Basics`); 102 Pro lessons gated server-side (returning only outline previews when unentitled). Includes Stripe Checkout + HMAC-SHA256 webhook verification and local sandbox checkout. |
| **Workspaces & Dataset Lab (`/workspace`)** | Create study workspaces, upload `.csv`/`.json`/`.md`/`.txt` files (max 5 MB) with automated numeric profiling (`min`, `max`, `mean`, `std`, `missing`), download files, and manage per-lesson notes. |
| **AI Tutor & Background Jobs (`/ai-tutor`, `/history`)** | Concept explainer, mock interview drill, and self-check quiz modes powered by local curriculum RAG offline or Hugging Face / OpenAI-compatible APIs, with persisted execution history. |
| **Theme & Accessibility** | Warm neo-brutalist Light & Dark modes (`JetBrains Mono`), pre-hydration flash prevention, mobile slide-over drawer (`<= 800px`), and 12-item FAQs modal. |

---

## Quick Start (Local Development)

### Prerequisites
- **Python 3.12+** and [`uv`](https://docs.astral.sh/uv/)
- **Node.js 20+** and [`pnpm`](https://pnpm.io/)

### 1. Start the Backend (`http://127.0.0.1:8000`)
```bash
cd backend
cp .env.example .env   # Optional: defaults work out of the box with local SQLite
uv sync
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
On startup, the backend automatically creates `backend/data/byteml.db` and seeds the 110-lesson curriculum, glossary terms, demo accounts, and a sample `house_prices_sample.csv` dataset.

### 2. Start the Frontend (`http://127.0.0.1:3000`)
```bash
cd frontend
cp .env.example .env.local   # Optional: defaults to http://127.0.0.1:8000
pnpm install
pnpm dev
```
Open **http://localhost:3000** in your browser. Interactive Swagger API docs are available at **http://127.0.0.1:8000/docs**.

---

## Demo Accounts

Click **Sign in** in the top navigation bar and choose a 1-click demo login, or enter credentials manually:

| Account | Email | Password | Access Level |
| :--- | :--- | :--- | :--- |
| **Demo Free** | `demo_free@byteml.dev` | `DemoUser123!` | 8 free lessons, glossary, workspaces, local AI tutor, upgrade/checkout flow |
| **Demo Pro** | `demo_pro@byteml.dev` | `DemoUser123!` | All 110 lessons unlocked, `Pro` badge, synced progress, full workspaces & jobs |

---

## API Surface Overview

| Group | Endpoints |
| :--- | :--- |
| **Health** | `GET /api/v1/health` |
| **Auth & Profile** | `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `POST /api/v1/auth/demo`, `POST /api/v1/auth/signout`, `GET /api/v1/auth/me`, `PATCH /api/v1/auth/profile` |
| **Curriculum & Lessons** | `GET /api/v1/curriculum?q=...`, `GET /api/v1/curriculum/{part_slug}`, `GET /api/v1/lessons/{slug}` |
| **Glossary & Progress** | `GET /api/v1/glossary`, `GET /api/v1/glossary/{letter}`, `GET /api/v1/progress`, `PUT /api/v1/progress` |
| **Billing** | `POST /api/v1/checkout`, `POST /api/v1/checkout/sandbox/confirm`, `POST /api/v1/webhooks/stripe`, `GET /api/v1/billing/orders` |
| **Workspaces & Files** | `GET/POST /api/v1/workspaces`, `DELETE /api/v1/workspaces/{id}`, `GET/POST /api/v1/workspaces/{id}/files`, `GET /api/v1/files/{id}/download`, `DELETE /api/v1/files/{id}`, `GET/POST /api/v1/notes`, `PATCH/DELETE /api/v1/notes/{id}` |
| **AI, Jobs & Config** | `POST /api/v1/ai/ask`, `GET/POST /api/v1/jobs`, `GET /api/v1/jobs/{id}`, `GET/PUT /api/v1/integrations` |

---

## Running Tests & Quality Checks

### Backend (`pytest`)
```bash
cd backend
uv run pytest -v
```
*(Latest run: `8 / 8 passed` covering auth, entitlement gating, curriculum/glossary/progress, sandbox & Stripe webhook billing, workspaces, CSV profiling, AI tutor, background jobs, and user isolation.)*

### Frontend (`tsc` + `next build`)
```bash
cd frontend
pnpm run typecheck && pnpm run build
```
*(Latest run: `0` TypeScript errors and `0` Next.js build errors across all 18 routes.)*

---

## Production Deployment (Supabase, Stripe, AI Providers)

1. **Database:** Run [`backend/supabase/migrations/001_initial_schema.sql`](./backend/supabase/migrations/001_initial_schema.sql) in your Supabase SQL editor to provision tables and Row-Level Security policies.
2. **Backend Environment (`backend/.env`):**
   - `DATABASE_URL` — PostgreSQL connection string for Supabase
   - `JWT_SECRET` — Strong random secret for session signing
   - `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_STORAGE_BUCKET`
   - `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` (omit for local sandbox checkout)
   - `HF_TOKEN`, `HF_MODEL`, or `OPENAI_COMPAT_BASE_URL` / `OPENAI_COMPAT_API_KEY` (omit to use built-in `local-rag`)
3. **Frontend Environment (`frontend/.env.local`):**
   - `NEXT_PUBLIC_BACKEND_URL` pointing to your deployed FastAPI origin.

---

## Research & QA Reports

- [Research Overview](./mlcrunch-research/README.md)
- [Build Roadmap](./docs/BUILD_ROADMAP.md)
- [Feature Tracker](./docs/FEATURE_TRACKER.md)
- [Final Testing Report](./docs/FINAL_TESTING_REPORT.md)
- [Feature Completion Report](./docs/FEATURE_COMPLETION_REPORT.md)
- [Known Limitations](./docs/KNOWN_LIMITATIONS.md)

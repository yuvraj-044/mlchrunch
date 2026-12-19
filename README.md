# ByteML — Independent AI/ML Interactive Learning Platform

An independent, full-stack alternative to `mlcrunch.app` built with **Next.js 16 (App Router, TypeScript, Tailwind CSS v4)** and **Python FastAPI + SQLAlchemy** (with Supabase PostgreSQL + RLS migrations and local SQLite zero-config support).

## Features

- **110 Animated Lessons across 12 Parts + Intro:** Cumulative declarative SVG diagrams, stat chips, `Takeaway` & `Interview angle` callouts, `You'll learn` checkpoints, and keyboard navigation (`←` `→` `↑` `↓` `Esc`).
- **Real-Time Course Search & Progress Sync:** Client-side `localStorage` tracking synced via `GET`/`PUT /api/v1/progress` for authenticated accounts.
- **Inline Glossary Popovers & A–Z Reference (`/glossary`):** Tag-aware term auto-linking inside lessons plus searchable letter directory.
- **Free vs. Lifetime Pro Gating:** 8 free lessons (`Intro` + `1.1 Regression Basics`) and 102 Pro lessons with server-enforced gating, Stripe Checkout + webhook support, and deterministic local sandbox checkout.
- **Study Workspaces & Dataset Profiler (`/workspace`):** Project organization, CSV/JSON/MD file upload (computing numeric min/max/mean/std and missing counts), lesson notes, and background ML-readiness jobs.
- **AI Study Tutor & Execution History (`/ai-tutor`, `/history`, `/integrations`):** Local retrieval-augmented tutor out of the box plus configurable Hugging Face (`HF_TOKEN`) and OpenAI-compatible adapters.

---

## Quick Start (Local Development)

### 1. Start the Backend (`http://127.0.0.1:8000`)
```bash
cd backend
cp .env.example .env   # optional; runs out of the box with local SQLite
uv sync
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
The backend automatically initializes `backend/data/byteml.db` and seeds all 110 lessons, glossary entries, sample CSV dataset, and demo accounts on startup.

### 2. Start the Frontend (`http://127.0.0.1:3000`)
```bash
cd frontend
pnpm install
pnpm dev
```
Open `http://127.0.0.1:3000`.

---

## Demo Accounts

Use the **Sign in** modal (`Demo Pro User` / `Demo Free User` buttons) or sign in with credentials:

| Role | Email | Password | Access |
| :--- | :--- | :--- | :--- |
| **Demo Free** | `demo_free@byteml.dev` | `DemoUser123!` | 8 free lessons + glossary + workspaces + local AI tutor |
| **Demo Pro** | `demo_pro@byteml.dev` | `DemoUser123!` | All 110 lessons unlocked + Pro badge + synced progress |

---

## Running Tests

### Backend (`pytest`)
```bash
cd backend
uv run pytest -v
```

### Frontend Typecheck & Production Build
```bash
cd frontend
pnpm run typecheck && pnpm run build
```

---

## Supabase & Production Configuration

1. Apply `backend/supabase/migrations/001_initial_schema.sql` to your Supabase PostgreSQL instance.
2. Set `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, and `HF_TOKEN` in `backend/.env`.

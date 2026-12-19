# Implementation Status

**Last Updated:** 2026-12-20  
**Current Phase:** Phase 2 Complete — Upgraded Lesson Screen (`F01`–`F20`) implemented and verified end-to-end; flagship lessons upgraded before bulk 110-lesson curriculum authoring.

## Implemented Components
- **Backend (`backend/`):** Python 3.14 + FastAPI + SQLAlchemy + Pydantic + PyJWT, serving 111 seeded curriculum entries (`110` countable lessons + `Welcome`), `96` glossary entries across `0-9` and `A`–`Z`, idempotent lesson-record upsert syncing (`seed_database`), 2 demo accounts (`demo_free@byteml.dev`, `demo_pro@byteml.dev`), sample workspace & CSV dataset, answer-stripped exercise endpoints (`POST /api/v1/lessons/{slug}/exercise/check`, `GET /api/v1/lessons/{slug}/exercise/attempts`) persisted in `exercise_attempts`, SMIL/cumulative SVG templates (`diagram_templates.py`), and configurable AI providers (`local-rag`, `huggingface`, `openai-compatible`).
- **Database Migration (`backend/supabase/migrations/001_initial_schema.sql`):** Production PostgreSQL + Row-Level Security schema including `public.exercise_attempts` alongside zero-config local SQLite (`backend/data/byteml.db`).
- **Frontend (`frontend/`):** Next.js `16.5.3` (App Router + Turbopack) + React `19.3.1` + TypeScript `5.9.3` + Tailwind CSS v4, implementing exact `LESSON_LAYOUT_REFERENCE.md` desktop (`272px minmax(0,1fr) 330px`), tablet (`<= 1180px`), and mobile (`<= 800px`) layouts, framed `main.lesson-main`, horizontal stepper connectors, `Explain | AI Tutor | Notes` panel tabs, `.code-block` with copy feedback, interactive `.exercise-box` evaluation & history restore, `.kw` glossary `#tip` popover, and responsive mobile drawer controls.

## Completed vs Remaining Scope (Before Full Curriculum Phase)
- **Completed:** Full lesson screen architecture, responsive breakpoints, diagram animation primitives (`.fade`, `.pop`, `.dash`, SMIL `<animateMotion>`), code block presentation + clipboard copy, backend-evaluated exercises + DB persistence, and flagship upgraded lessons (`linear-regression`, `how-netflix-picks-your-next-show`, `regularization-l1-l2-ridge-lasso`).
- **Remaining:** Bulk authoring of rich step-by-step domain content and exercises across the remaining 107 generic lessons in the 110-lesson curriculum (explicitly deferred until Lesson Screen Phase 2 verification passed).

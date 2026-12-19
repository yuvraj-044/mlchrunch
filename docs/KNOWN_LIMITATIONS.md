# Known Limitations & Deployment Notes

1. **External Credentials Not Present Locally:**
   - **Stripe (`STRIPE_SECRET_KEY` / `STRIPE_WEBHOOK_SECRET`):** Unset locally, so checkout uses our deterministic `/checkout/sandbox` flow (`provider = "sandbox"`) while keeping real Stripe Checkout + HMAC-SHA256 webhook verification ready when env vars are supplied.
   - **Hugging Face (`HF_TOKEN`) & OpenAI-Compatible Endpoints:** Unset locally, so AI Tutor executes its built-in `local-rag` retrieval synthesizer over the seeded lessons, glossary, and workspace files, automatically upgrading to remote LLM calls when API keys are configured.
   - **Supabase Cloud (`SUPABASE_URL`, `DATABASE_URL`):** Local `psql` and `docker` are not installed on this host, so the backend runs out of the box against local SQLite (`backend/data/byteml.db`) and filesystem storage (`backend/storage/`). Production Supabase PostgreSQL + RLS DDL is provided in `backend/supabase/migrations/001_initial_schema.sql`.
2. **Lesson Diagram Breadth:**
   - Flagship lessons (`Linear Regression`, `How Netflix Picks Your Next Show`) include custom hand-crafted step data, while the remaining 108 lessons use domain-matched structured step templates (`scatter`, `neural`, `matrix`, `pipeline`) with accurate topic metadata. All 110 lessons are 100% playable, interactive, and clean-room authored.
3. **Glossary Count:**
   - Seeded `96` core original ML glossary entries across `0-9` and `A`–`Z` (versus `824` proprietary entries on `mlcrunch.app`), avoiding copying proprietary definitions while maintaining the full `0-9` / `A`–`Z` architecture and auto-linking engine.

# Final Testing Report — ByteML

**Test Date:** December 19, 2026  
**Environment:** macOS (Apple Silicon), Python `3.14.10` (`uv`), Node `v24.19.0` (`pnpm`), Chromium headless via REA `capture-browser-scenario`.

---

## 1. Backend API & Database Verification (`pytest`)

Command: `cd backend && uv run pytest -v`

| Test Suite | Tests | Result | Verified Flows |
| :--- | :---: | :---: | :--- |
| `tests/test_auth_and_gating.py` | 2 | **PASSED** | Registration, password login, signout, profile updates, Demo Free vs. Demo Pro entitlement gating (`locked` vs `ok`) |
| `tests/test_curriculum_glossary_progress.py` | 3 | **PASSED** | 110-lesson & 13-section count verification, `XGBoost` search, `/curriculum/classical-machine-learning` (23 lessons), glossary letter filter, authenticated `/api/v1/progress` sync |
| `tests/test_billing_and_webhooks.py` | 2 | **PASSED** | Sandbox checkout creation & confirmation unlocking gated lessons, `409` duplicate-purchase prevention, HMAC-SHA256 Stripe webhook signature verification & unlock |
| `tests/test_workspaces_ai_jobs.py` | 1 | **PASSED** | Workspace CRUD, CSV upload & numeric statistical profiling (`mean: 20.0`), file download, lesson note CRUD, `local-rag` AI interview drill, background `dataset_analysis` job completion, and strict cross-user `404` isolation |

**Total:** `8 / 8 passed` in `1.05s`.

---

## 2. Frontend Typecheck & Production Build

Command: `cd frontend && pnpm run typecheck && pnpm run build`

- `tsc --noEmit`: **0 errors**
- `next build` (Next.js `16.5.3` Turbopack): **0 errors** across all 18 application routes (`/`, `/learn/[slug]`, `/curriculum`, `/curriculum/[part]`, `/glossary`, `/glossary/[letter]`, `/workspace`, `/ai-tutor`, `/history`, `/settings`, `/integrations`, `/login`, `/register`, `/checkout/sandbox`, `/privacy`, `/refund`, `/terms`, `/icon.svg`).

---

## 3. Full-Stack Browser End-to-End Verification (`e2e_capture_v2.json`)

Executed 34 sequential actions against live `uvicorn` (`127.0.0.1:8000`) + `next start` (`127.0.0.1:3000`):

- **Steps Completed:** `34 / 34` (`failed_steps = 0`)
- **Browser Console Errors:** `0`
- **Uncaught Page Errors:** `0`
- **HTTP `>= 400` Responses:** `0`
- **Verified End-to-End Journeys:**
  1. Welcome page load (`0 / 110 lessons`), sidebar search (`XGBoost`), search clear, and dark mode switch.
  2. Free lesson `/learn/linear-regression`: step advance (`Next:`), inline glossary popover (`span.kw[data-g='82']`), and embedded AI Tutor query (`Why square residuals in MSE?`).
  3. Gated lesson `/learn/the-transformer-block`: displayed locked preview card (`Sign in to continue`), followed by `Demo Pro User` login which reloaded and unlocked full 6-step lesson + `Pro` badge + `3 / 110 lessons (3%)` synced progress.
  4. `/workspace`: created `"E2E Verification Studio"` persisted to SQLite.
  5. `/ai-tutor`: executed `local-rag` explanation with lesson/glossary citations and persisted execution job (`#9ed3a0f1`).
  6. `/history`: displayed persisted `completed` `ai_explain` job.
  7. `/settings` & `/integrations`: rendered cleanly with live account and provider metadata.

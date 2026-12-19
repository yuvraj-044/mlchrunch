# MLCrunch Lesson Screen — Interaction & State Specification

All observed state transitions, event handlers, persistence rules, and edge cases from `0dt-e-_vu20ur.js` and live REA scenarios (`ev_8006c64e...`, `interact_capture.json`, `dashboard_capture.json`).

---

## 1. Intra-Lesson Navigation & Step Progression

### 1.1 Triggers
- **Click `Next: <Step> →` / `Finish lesson →`:** Calls `goToStep(step + 1)`.
- **Click `← Back`:** Calls `goToStep(step - 1)` (disabled when `step === 0`).
- **Click Stepper Node `1..N` (`.st`):** Calls `goToStep(index)` (supports jumping forward or backward to any step non-linearly).
- **Keyboard Shortcuts (`document` `keydown`):**
  - Ignored if `document.activeElement.tagName` is `INPUT`, `TEXTAREA`, or `SELECT`, or if `metaKey`, `ctrlKey`, or `altKey` is pressed.
  - `ArrowRight`: If `step + 1 < steps.length`, advances to `step + 1` *(note: does NOT auto-trigger `Finish lesson` past the last step—only button click finishes)*.
  - `ArrowLeft`: Moves to `Math.max(0, step - 1)`.
  - `ArrowDown`: Navigates to `next` lesson (`e.preventDefault()`); if `next.locked`, opens Sign-In/Paywall modal instead of navigating.
  - `ArrowUp`: Navigates to `prev` lesson (`e.preventDefault()`); if `prev.locked`, opens Sign-In/Paywall modal.
  - `Escape`: Closes `#tip` glossary popover (or FAQs modal / User Menu if open).

### 1.2 Side Effects on Step Change
1. Dismisses any open glossary popover (`setTip(null)`).
2. Updates `{ step: target, max: Math.max(prev.max, target) }`.
3. Rebuilds `#svgwrap`:
   - `steps[0..step-1]` wrapped in `<g class="static">` (animations finish instantly via `animation-duration: 0s !important`).
   - `steps[step]` wrapped in `<g class="new">` (entrance animations `.fade`, `.pop`, `.grow` play with `--d` delays).
   - `useLayoutEffect` translates `opacity` attributes on `.fade`/`.pop` into `--o` and applies `display: none` to any `#id` listed in `hide` across `steps[0..step]`.
4. Recomputes `.chips` by merging `stats` from `steps[0..step]`; sets `.hot` only on keys modified by `steps[step]`.
5. Updates `.card.learn` checkboxes: item `i` gets `.on` whenever `max >= learn[i][1]` (monotonic—jumping backward does **not** uncheck learned items).
6. Smooth-scrolls `.stepper .steps` horizontally so `.st.cur` centers in view.

---

## 2. Lesson Completion & Post-Completion Flow

Verified in `lesson_deep_capture.json` (`ev_8006c64e...`, steps 04 & 14):

1. Clicking **`Finish lesson →`** on the final step (`target >= steps.length`):
   - Checks `localStorage["done"]` for `lesson.title`; if absent, appends `lesson.title`, writes `localStorage["done"]`, dispatches `mlc-done` event, and sends `PUT /api/progress` if `signedIn`.
   - Immediately updates `.ppill`, sidebar `.bul` checkmark, part counter `.cnt`, and `.sfoot`.
2. **Post-Completion Routing:**
   - **If `next` exists and `!next.locked`:** Calls `router.push("/learn/" + next.slug)` (observed RSC prefetch/fetch to `/learn/data-splits-and-baselines` in step 4).
   - **If `next` exists and `next.locked`:** Calls `onNeedPay(next.slug)` — if signed out, opens `.modal.signin` (observed in step 14 on `Regularization`, keeping URL on `/learn/regularization-l1-l2-ridge-lasso`); if signed in & unpaid, opens Paywall modal.
   - **If `next === null`:** Displays `.toast.show` (`"Lesson complete."`) for `2200ms`.

---

## 3. Page Refresh & State Persistence

Verified in `lesson_deep_capture.json` (steps 06–09) and `0dt-e-_vu20ur.js`:

| State Piece | Storage Mechanism | Survives Page Refresh? | Cross-Device (Signed In)? |
| :--- | :--- | :---: | :---: |
| **Completed Lessons** | `localStorage["done"]` (array of lesson *titles*) | **Yes** | **Yes** (`GET`/`PUT /api/progress`) |
| **Theme (`light`/`dark`)** | `localStorage["theme"]` | **Yes** (applied pre-hydration) | `UNKNOWN` (no profile PATCH observed in client JS) |
| **Splash Shown Flag** | `sessionStorage["splash"]` | **Yes** (per browser tab session) | No |
| **Current Step Index (`step` / `max`)** | React `useState({ step: 0, max: 0 })` | **No** (resets to `STEP 1 / N` on reload; `ev_8006c64e...` step 09) | No |
| **Sidebar Scroll & Open Parts** | Module-scoped JS variables `B` and `C` | **Across SPA routes only** (resets on hard reload) | No |

---

## 4. Inline Glossary Popover (`#tip`)

Verified in `interact_capture.json` (step 02–03):
- **Auto-Linking Scope:** Scans `body[]`, `key`, and `interview` strings sequentially within a lesson; each glossary entry is linked **only on its first occurrence** per lesson using a shared `Set`.
- **Click Behavior:** Clicking `.kw[data-g]` toggles `#tip` for that element (clicking the same `.kw` twice closes it; clicking another `.kw` moves it).
- **Positioning (`useLayoutEffect`):**
  - `left = clamp(elRect.left, 12, window.innerWidth - tipWidth - 12)`
  - Default `top = elRect.bottom + 8`; if `top + tipHeight > window.innerHeight - 12`, flips above: `top = Math.max(12, elRect.top - tipHeight - 8)`.
  - Adds `.open` background highlight to the active `.kw` span.
- **Dismissal Triggers:** `×` button, clicking anywhere outside `.kw` and `#tip`, `Escape` key, any `scroll` event (`capture: true`), or window `resize`.

---

## 5. Sidebar Interactions Inside Lesson Screen

- **Checkbox (`.bul`):** Clicking `.bul` calls `e.preventDefault(); e.stopPropagation()` to toggle completion without navigating. `Welcome` is locked checked (`"Welcome is always complete"`). Locked lessons omit `role="checkbox"` (`className="bul nt"`).
- **Part Accordion (`.ph`):** Expands/collapses `.pbody`; defaults to open for `Intro`, `Part 01`, and the active lesson's part.
- **Search Input (`.search input`):** Filters lessons synchronously; clearing search restores manual part expand/collapse states.
- **Locked Lesson Click:** Calls `e.preventDefault()` and opens Sign-In modal (if signed out) or Paywall modal (if signed in).

---

## 6. Unknowns (Gated & Authenticated States)

- Exact runtime behavior of authenticated `GET /api/progress` merge conflicts when both server and guest `localStorage["done"]` contain distinct completions was observed in code (`Array.isArray(b) ? w(b, false) : v().length && w(v())` — server overwrites local if server returns an array!) but **not** executed live without signing in.
- Behavior of any paid-only lesson (if any differs from `LessonPlayer`) is **UNKNOWN** without a paid account.

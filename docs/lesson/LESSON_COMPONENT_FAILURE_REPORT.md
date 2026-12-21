# ByteML — Lesson Screen Component Failure Report

**Audit Date:** 2026-12-21  
**Active Route:** `/learn/[slug]` (`frontend/src/app/learn/[slug]/page.tsx`)  
**Primary Component Audited:** `frontend/src/components/LessonPlayer.tsx` (`947` lines)

---

## 1. Component Relationship Map (Before Rebuild)

```
frontend/src/app/learn/[slug]/page.tsx  (SSR fetch: /api/v1/curriculum + /api/v1/lessons/{slug})
  └── frontend/src/components/LessonClient.tsx  (handles ok | locked | soon | welcome)
        └── frontend/src/components/AppShell.tsx  (Topbar + CourseSidebar + AuthModal + PaywallModal)
              ├── frontend/src/components/CourseSidebar.tsx  (Parts -> Chapters -> Lessons)
              └── frontend/src/components/LessonPlayer.tsx  (947-line monolith rendering everything)
```

---

## 2. Specific Failures & Root Causes Identified

| # | Area | Source File | Root Cause | Impact |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **Monolithic Architecture** | `frontend/src/components/LessonPlayer.tsx` (`947` lines) | Breadcrumbs, header pills, stat chips, SVG stage, stepper, step tabs, rich narrative prose, code block + copy, exercise card, takeaway/interview notes, prev/next lesson navigation, "You'll learn" checklist, prerequisites/pitfalls/related card, AI tutor drawer, study notes, glossary `#tip` popover, toast, keyboard shortcuts, and `?step=` URL sync all live inside one component. | Hard to maintain, test, or fix individual sections without risking regressions across unrelated features. |
| 2 | **Missing Loading & Error Boundaries** | `frontend/src/app/learn/[slug]/` | Neither `loading.tsx` nor `error.tsx` exists for `/learn/[slug]`. | Users navigating directly to a lesson see a blank screen during SSR fetch and an unhandled Next.js error boundary on backend failure. |
| 3 | **Missing `text` Exercise Renderer** | `frontend/src/components/LessonPlayer.tsx` | `LessonExercise` supports `kind: "mcq" \| "text"` and backend `POST /api/v1/lessons/{slug}/exercise/check` validates `text_answer`, but the UI only renders MCQ buttons. | Text-response exercises cannot be answered in the UI. |
| 4 | **No Expandable/Structured Context Sections** | `frontend/src/components/LessonPlayer.tsx` | Below the `"You'll learn"` card, Prerequisites, Practical Uses, Common Pitfalls, and Related Lessons are stacked as raw uncollapsible blocks inside `#side`, increasing vertical clutter compared to the focused reference screen. | Right narrative panel becomes long and harder to scan on desktop and tablet. |
| 5 | **No Code Syntax Copy/Header Metadata Consistency** | `frontend/src/components/LessonPlayer.tsx` | Code block rendering is inline inside the step card rather than a reusable `CodeBlock` component with language badge, title, line wrapping, and reliable copy state reset per step. | Less reusable and inconsistent across steps. |
| 6 | **Missing Separate `LessonNavigationFooter`** | `frontend/src/components/LessonPlayer.tsx` | Previous/Next lesson navigation is embedded inside `.lesson-nav` step controls, which becomes `position: fixed; bottom: 0` on mobile (`<= 800px`), causing the neighbor lesson links to crowd the fixed bottom mobile bar. | On mobile (`<= 800px`), the fixed bottom bar contains both step buttons and stacked lesson links, taking excessive vertical screen height. |
| 7 | **Glossary Popover Coupling** | `frontend/src/components/LessonPlayer.tsx` | `#tip` popover positioning, click delegation, and close button are inline inside the monolith. | Difficult to reuse on locked previews or isolate keyboard/scroll close behavior. |
| 8 | **Mobile Chip & Tablet Panel Tuning** | `frontend/src/app/globals.css` (`L1187–L1240`) | Mobile `.chips` uses `overflow-x: auto` with `flex: 0 0 auto` instead of fitting cleanly with compact padding; `.lesson-nav` includes nested prev/next links inside the fixed bar. | Slightly crowded mobile bottom bar and horizontal scrolling on short chip strips. |

---

## 3. Target Modular Rebuild Architecture

Replace the monolithic internals of `LessonPlayer.tsx` (keeping `LessonClient.tsx` connected to `LessonPlayer` so there are **no duplicate unused lesson components**) with focused modules under `frontend/src/components/lesson/`:

- `frontend/src/components/lesson/LessonHeader.tsx` — Breadcrumbs (`Curriculum / Part / Subtopic / Lesson`), title, subtitle, completion toggle, quiz pill, duration, difficulty, and step count pills.
- `frontend/src/components/lesson/DiagramStage.tsx` — Live stat chips, cumulative responsive SVG stage (`vb` / `vbM`), mobile height fitting, and legend.
- `frontend/src/components/lesson/LessonStepper.tsx` — Horizontal step bar with connector lines, active/done indicators, and auto-scroll.
- `frontend/src/components/lesson/CodeBlock.tsx` — Styled code block with language/title header and clipboard copy button with feedback.
- `frontend/src/components/lesson/ExerciseCard.tsx` — Supports **both** `mcq` and `text` exercises, expandable hint toggle, server-side check (`POST /exercise/check`), instant feedback, and restored attempt state.
- `frontend/src/components/lesson/LessonSummary.tsx` — `"You'll learn"` checklist + compact expandable `<details>` sections for Prerequisites, Practical Uses, Common Pitfalls, and Related Lessons.
- `frontend/src/components/lesson/LessonNavigationFooter.tsx` — Clean Previous Lesson / Next Lesson / Topic links cleanly separated from the fixed mobile step bar.
- `frontend/src/components/lesson/LessonAiPanel.tsx` — Lesson-scoped AI Tutor drawer tab.
- `frontend/src/components/lesson/LessonNotesPanel.tsx` — Persistent user study notes tab.
- `frontend/src/components/lesson/GlossaryPopover.tsx` — Reusable `#tip` definition popover with keyboard/scroll dismiss and glossary link.
- `frontend/src/app/learn/[slug]/loading.tsx` — Branded loading skeleton for direct URL access.
- `frontend/src/app/learn/[slug]/error.tsx` — Recoverable client error boundary with Retry and Curriculum links.

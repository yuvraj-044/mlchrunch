# MLCrunch Lesson Screen — Complete Reference Specification

**Reference Target:** `https://mlcrunch.app/learn/[slug]`  
**Verified Lessons Inspected:** All 8 publicly accessible free lessons (`How Netflix Picks Your Next Show`, `How ChatGPT Answers You`, `How Uber Predicts Your ETA and Price`, `Vectors and Matrices`, `Linear Regression`, `Data, Splits and Baselines`, `Regression Metrics and Diagnosis`, `Regularization: L1, L2, Ridge, Lasso`) plus locked preview (`/learn/statistics-for-ml-expectation-variance-clt-mle`).  
**REA Evidence:** `ev_04fd1d6a...`, `ev_f530dd7f...`, `ev_423c7276...`, `ev_f3c4597a...`, `ev_8006c64e...`, `interact_capture.json`, `mobile_capture.json`.

---

## 1. High-Level Purpose & Structural Paradigm

The MLCrunch lesson screen (`/learn/[slug]`) is a **viewport-locked (`100dvh`), 3-column interactive visual learning workstation** on desktop (`> 1180px`) that collapses cleanly across tablet (`<= 1180px`) and mobile (`<= 800px`).

Across all 8 inspected free lessons spanning two distinct curriculum categories (**Intro End-to-End Case Studies** and **1.1 Classical ML / Math & Regression**), MLCrunch uses **one unified layout and component architecture** (`AppShell` → `LessonPlayer`), differentiating lessons purely through data props:

1. **Intro Case Studies (`Netflix`, `ChatGPT`, `Uber`):**
   - `10` steps per lesson (`Problem` → domain pipeline stages → `Recap`).
   - Taller desktop SVG viewBoxes (`0 0 920 520` / `0 0 920 530`; mobile `0 0 400 468`).
   - Explicit 3-item color `legend` below the SVG canvas (`tokens/vectors/probabilities`, `request path/data/feedback`, `route/...`).
   - Step category badges (`.stag`) use domain stage labels (`Problem`, `Tokens`, `Embeddings`, `Attention`, `Model`, `Output`, `Sampling`, `Generation`, `Training`, `Recap`, `Graph`, `ETA`, `Forecast`, `Pricing`, `Serving`, `Feedback`).
   - Some steps use SMIL `<animateMotion>` particles along vector paths (observed in `Netflix` Step 1).
2. **Classical ML / Math Lessons (`Vectors`, `Linear Regression`, `Data Splits`, `Metrics`, `Regularization`):**
   - `9–10` steps per lesson.
   - Standard `0 0 920 460` desktop viewBox (`0 0 400 472` mobile).
   - `legend: false` (axis labels and callout pills inside the SVG plot carry meaning directly).
   - Step category badges (`.stag`) use pedagogical tags: `Concept`, `Math`, `Pitfall`, `Diagnosis`, `Variant`, `Code idea`, `Result`, `Recap`.
3. **Interactive Exercises, Quizzes & Code Sandboxes:**
   - **Observed across all 8 free lessons:** `0` `<input>`, `<select>`, `<textarea>`, or `<canvas>` elements inside `<main>`, and `0` `<pre>` multi-line code editors or graded quizzes.
   - Code concepts (e.g., `Regularization` Step 7 tagged `Code idea`, `Linear Regression` Step 3) use inline `<code>` pills inside prose rather than an executable REPL.
   - **102 Locked Lessons:** `UNKNOWN` whether any paid lesson embeds custom interactive widgets beyond the shared `LessonPlayer` (`LessonPlayer` code in `0dt-e-_vu20ur.js` contains no quiz/editor renderer; it only renders `lesson.steps[].svg`, `body`, `key`, `interview`, `stats`, and `hide`).

---

## 2. Top-Level Screen Regions

```text
+-----------------------------------------------------------------------------------+
| HEADER (.topbar): [Menu?] [Logo MLCrunch]   [Progress Pill] [FAQs] [Theme] [Auth] |
+------------------+----------------------------------------+-----------------------+
| SIDEBAR (aside)  | MAIN STAGE (<main>)                    | RIGHT PANEL (#side)   |
| 272px            | minmax(0, 1fr)                         | 330px                 |
|                  |                                        |                       |
| [Search input]   | [Lesson Title]  [4m] [Diff] [N steps]  | STEP X / N    [TAG]   |
|                  | [1-line subtitle]                      | <h2>Step Heading</h2> |
| v Intro     0/3  | +------------------------------------+ | Narrative <p> with    |
|   ✓ 01 Welcome   | | STAT CHIPS (.chips) [4-5 boxes]    | | dotted .kw glossary   |
|   o 02 Netflix   | |                                    | | terms & <code> pills  |
|                  | | CUMULATIVE SVG STAGE (#svgwrap)    | |                       |
| v 01 Classical   | | (diagonal grid bg + .static/.new)  | | [TAKEAWAY (.key)]     |
|   1.1 REGRESSION | |                                    | | [INTERVIEW (.iv)]     |
|   o 01 Vectors   | | [Optional .legend]                 | | [← Back] [Next: ...→] |
|   • 02 Linear    | +------------------------------------+ | ← → step · ↑ ↓ lesson |
|   o 06 Stats 🔒  | +------------------------------------+ | +-------------------+ |
|                  | | IN THIS LESSON       STEP X OF N   | | YOU'LL LEARN        | |
|                  | | [1]---[2]---[3]---...---[N]        | | ☑ Objective 1       | |
|                  | +------------------------------------+ | ☐ Objective 2       | |
| PROGRESS  X/110  |                                        | +-------------------+ |
+------------------+----------------------------------------+-----------------------+
```

---

## 3. Data Schema Hydrated to Lesson Screen

Each unlocked `/learn/[slug]` route receives the following structure via Next.js RSC Flight props:

```ts
interface MLCrunchLessonScreenProps {
  slug: string;
  paid: boolean;
  available: string[]; // 111 published titles (incl. "Welcome")
  account: {
    signedIn: boolean;
    email: string | null;
    name: string | null;
    authEnabled: boolean;
    price: string;     // Server geo/PPP localized (e.g., "₹449" or "$9.99")
    was: string;       // Strikethrough anchor (e.g., "₹899")
  };
  state: {
    kind: "ok" | "locked" | "soon" | "welcome";
    lesson?: {
      title: string;
      sub: string;
      vb: string;      // Desktop viewBox, e.g. "0 0 920 460" or "0 0 920 520"
      vbM?: string;    // Mobile viewBox, e.g. "0 0 400 472" or "0 0 400 468"
      legend?: Array<[string, string]> | false;
      chips: Array<[string, string]>;        // 4 or 5 [key, label] pairs
      learn: Array<[string, number]>;        // [objectiveHtml, unlockAtStepIndex]
      steps: Array<{
        name: string;                        // Short stepper label (1-2 words)
        tag: string;                         // Uppercase badge label
        title: string;                       // Step H2 headline
        body: string[];                      // 1-3 HTML paragraphs (may contain <code>)
        key: string;                         // Takeaway HTML
        interview?: string;                  // Interview angle HTML
        svg: string;                         // Desktop <g> inner SVG markup
        svgM?: string;                       // Mobile <g> inner SVG markup
        stats?: Record<string, string>;      // Chip values populated at this step
        hide?: string[];                     // Element IDs (#id) to display:none once reached
      }>;
    };
    glossary?: Array<{
      m: string;       // Regex alternation pattern
      t: string;       // Term title
      d: string;       // Definition HTML (may contain <code>)
      l?: string | string[]; // Lesson scope filter
      o?: string;      // Override lesson scope
      r?: boolean;     // Suppress/replace flag
      x?: boolean;     // Exclude flag
    }>;
    next: { slug: string; locked: boolean } | null;
    prev: { slug: string; locked: boolean } | null;
  };
}
```

---

## 4. Reference Captures

- [Netflix Step 1 (Intro Case Study, dark mode, legend + animateMotion)](./captures/lesson_netflix_step1.png)
- [Linear Regression Step 5 (Active `RMSE` chip, squares visual, Stepper)](./captures/lesson_linear_step5.png)
- [Linear Regression Step 9 (`Finish lesson →`, all 9 steps & You'll learn ticked)](./captures/lesson_linear_step9.png)
- [ChatGPT Step 5 (`5` chips, `~100` layers, `0 0 920 520` architecture diagram)](./captures/lesson_chatgpt_step5.png)
- [Glossary Popover (`#tip` anchored to underlined `.kw` term)](./captures/lesson_glossary_popover.png)
- [Locked Lesson Preview (`/learn/statistics-for-ml-expectation-variance-clt-mle`)](./captures/lesson_locked_preview.png)
- [Finish Last Free Lesson → Sign-In Modal Trigger](./captures/lesson_finish_locked_modal.png)
- [Mobile 390×844 Lesson View (`vbM`/`svgM`, sticky bottom nav)](./captures/lesson_mobile_390.png)

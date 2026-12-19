# UI and UX Analysis

## 1. Visual Design System & Tokens

Extracted from `0ifp0nn6htror.css` (`47,668` bytes, captured in `pages_capture.json`):

- **Aesthetic Style:** Tactile neo-brutalist notebook / technical zine. Crisp `1.5px` dark-ink borders (`--ink`), solid `2px 3px 0 var(--ink)` drop shadows (`--shadow`), rounded card corners, and a subtle diagonal grid pattern behind lesson diagrams and locked previews.
- **Typography:** Monospace throughout (`--font-jb`, `"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace`) loaded as self-hosted `.woff2` files via `next/font`.
- **Light & Dark Theme Palette:**

| Token | Light Mode (`:root`) | Dark Mode (`:root[data-theme=dark]`) | Role |
| :--- | :--- | :--- | :--- |
| `--bg` | `#f4ebe0` | `#211e1a` | App canvas background |
| `--panel` | `#f9f2e8` | `#28241f` | Card, header, sidebar surface |
| `--panel2` | `#f1e7d9` | `#302b25` | Secondary container / stat chip fill |
| `--ink` / `--txt` | `#1d1b18` | `#efe6d6` | Primary text, borders, hard shadows |
| `--mut` | `#6f6961` | `#a3998b` | Secondary / muted labels |
| `--acc` | `#d0683a` | `#d97a4f` | Brand accent, glossary underline, `Interview angle` tint |
| `--vio` | `#7c63d0` | `#a994ec` | Violet step pill & `Takeaway` accent |
| `--ok` / `--green` | `#2f8a43` / `#cfe3b2` | `#7fc278` / `#3f4c2b` | Completion checkmarks, CTA fill, active chip |

---

## 2. Layout & Responsive UX

- **Desktop (`> 800px`):** `100dvh` flex column (`appshell`) containing `header.topbar` + CSS grid `.wrap`. On lesson pages, the sidebar, central diagram canvas + stepper, and right narrative/checklist panel all remain visible simultaneously without full-page vertical scrolling. On `/`, `aside.wpanel` appears at `>= 1280px`.
- **Mobile (`<= 800px`, verified at `390x844` in `mobile_capture.json`):**
  - Left sidebar converts into a fixed slide-over `.drawer` (`width: min(86vw, 340px)`) toggled by `.navbtn` with a `.scrim` overlay.
  - Welcome page replaces the 6-item `how-d` list with a concise 3-item `how-m` list and pins `Get Started` at the bottom (`wstart-m`).
  - Lesson diagrams switch to mobile-specific aspect ratios (`vbM` / `svgM`, e.g., `0 0 400 472`) and dynamically calculate `#svgwrap` pixel height on `resize` (`Math.min(Math.max(f, 300), 1.535 * width)`) so the diagram, stepper, and `Next`/`Back` buttons fit comfortably on a phone screen.

---

## 3. Micro-Interactions, Onboarding & Accessibility

- **Animated SVG Progression:** Stepping forward animates only the newly added `<g class="new">` layer (`fi` fade, `po` spring pop `cubic-bezier(.2,1.4,.4,1)`, `gr` bar grow, `ds` dashed flow), while prior layers (`.static`) snap into place immediately (`animation-duration: 0s !important`). Stepping backward replays cleanly without visual stutter.
- **Splash Screen:** First-visit robot mascot splash uses CSS keyframes (`wink`, `splashPop`, `splashRise`, `splashOut`) and sets `sessionStorage["splash"] = "1"` in an inline pre-hydration script so repeat navigation in the same tab skips the splash (`data-nosplash`).
- **Accessibility:** Proper ARIA roles (`progressbar`, `switch`, `checkbox`, `dialog`, `menu`), `aria-expanded` on drawer/menu triggers, keyboard shortcuts (`←`, `→`, `↑`, `↓`, `Escape`) guarded against input focus, and visible `:focus` outlines.
- **Friction & Paywall UX:** Users can test 8 full interactive lessons, search all 110 titles, browse `/curriculum` and all 824 `/glossary` terms, and even preview the learning objectives and step titles of locked lessons before seeing the Google Sign-In or `$9.99` (PPP-adjusted) Stripe prompt.

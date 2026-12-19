# MLCrunch Lesson Screen — Layout, Grid & Visual Token Reference

Exact spatial geometry, responsive rules, typography scale, and CSS visual tokens measured from `app.css` (`0ifp0nn6htror.css`) and captured screenshots.

---

## 1. Viewport Grid Geometry

### Desktop (`> 1180px`, tested at `1440×900`)
- **Shell:** `.appshell { display: flex; flex-direction: column; height: 100dvh; }`
- **Topbar:** `padding: 12px 20px; gap: 16px; border-bottom: 1.5px solid var(--ink);`
- **Grid (`.wrap`):**
  - `grid-template-columns: 272px minmax(0, 1fr) 330px;`
  - `gap: 12px; padding: 12px; flex: 1; min-height: 0;`
  - Left `aside`, center `main`, and right `#side` each scroll independently without outer page scrolling.
  - `aside` & `main` & `.card`: `background: var(--panel); border: 1px solid var(--line); border-radius: 16px;`
  - `main`: `padding: 14px 18px; display: flex; flex-direction: column; overflow: hidden;`

### Tablet (`801px – 1180px`)
- `@media (max-width: 1180px)`:
  - `.wrap { grid-template-columns: 230px minmax(0, 1fr); overflow: auto; }`
  - `.wrap > main { height: calc(100vh - 80px); }`
  - `#side { grid-column: 1 / -1; }` (stacks full-width below the sidebar + canvas stage).

### Mobile (`<= 800px`, tested at `390×844`)
- `@media (max-width: 800px)`:
  - `.wrap { display: block; padding: 4px; padding-bottom: 84px; overflow: auto; }`
  - `.wrap > aside { display: none; }` (replaced by fixed `.drawer`: `width: min(86vw, 340px); box-shadow: 4px 0 0 var(--ink); border-radius: 0 16px 16px 0;`)
  - `.wrap > main { height: auto; padding: 8px 6px; overflow: visible; margin-bottom: 12px; }`
  - `.navbtn { display: flex; }` (`34×34px` hamburger button in topbar).
  - `.chips { flex-wrap: nowrap; gap: 4px; width: 100%; }` — each `.chip` shrinks evenly (`flex: 1 1 0; min-width: 0; padding: 4px 5px;`).
  - `#svgwrap`: Uses `vbM` (`0 0 400 472` or `0 0 400 468`) and JS-computed height: `clamp(300px, availableViewportHeight, 1.535 * clientWidth)`.
  - `.steps`: Horizontal scroll (`overflow-x: auto`), `.st { flex: 0 0 76px; }` with per-item connecting line.
  - `.nav` (Back/Next): `position: fixed; bottom: 0; left: 0; right: 0; z-index: 20; padding: 10px 14px calc(10px + env(safe-area-inset-bottom)); border-top: 1px solid var(--line); box-shadow: 0 -4px 12px #00000014;`.
  - `.kbd` hidden; `.um-name` & `.um-chev` hidden; `.ppill` text hidden at `<= 760px` and whole pill hidden at `<= 520px`; `.help-btn` hidden at `<= 380px`.

---

## 2. Typography & Spacing Scale

- **Font Family:** `JetBrains Mono` (`--mono` and `--sans` both resolve to JetBrains Mono).
- **Sizes:**
  - Brand wordmark: `30px` (`21px` `<= 800px`, `18px` `<= 380px`), `font-weight: 800`
  - Lesson `<h1>`: `24px` (`20px` `<= 800px`), `letter-spacing: -0.5px`
  - Step `<h2>`: `22px`, `line-height: 1.25`
  - Narrative `<p>`: `14px`, `line-height: 1.6`
  - Inline `<code>` / `.eg`: `12.5px`, `background: var(--panel2); border: 1px solid var(--line); border-radius: 6px; padding: 1px 6px`
  - `.note` (Takeaway / Interview): `13px`, `line-height: 1.55`, `padding: 12px`; `<small>` header `10px` uppercase `letter-spacing: 0.8px`
  - Stat `.chip`: `small` `10px` (`7.5px` mobile), `b` `15px` (`11px` mobile)
  - Stepper `.st`: `10.5px`, `line-height: 1.25`, icon box `26×26px` (`border-radius: 5px`)
  - Sidebar `.les`: `13px`, `padding: 7px 8px`, `gap: 8px`

---

## 3. Color System & Elevation

| Role | Light Value | Dark Value | Usage |
| :--- | :--- | :--- | :--- |
| `--bg` | `#f4ebe0` | `#211e1a` | Outer app background |
| `--panel` | `#f9f2e8` | `#28241f` | Sidebar, main card, topbar, stepper |
| `--panel2` | `#f1e7d9` | `#302b25` | Inputs, chips, pills, secondary buttons |
| `--dia` | `#f7efe4` | `#24201c` | Diagram canvas base |
| `--line` | `#ddd3c5` | `#342f28` | Subtle card & divider borders |
| `--ink` / `--txt` | `#1d1b18` | `#efe6d6` | Primary text, crisp borders, hard shadows |
| `--mut` | `#6f6961` | `#a3998b` | Muted subtitles, labels, inactive text |
| `--acc` | `#d0683a` | `#d97a4f` | Brand accent, glossary dotted underline, `.stag`, Interview tint (`14%`) |
| `--vio` | `#7c63d0` | `#a994ec` | Step count pill (`22%`), Takeaway tint (`16%`) |
| `--ok` / `--green` | `#2f8a43` / `#cfe3b2` | `#7fc278` / `#3f4c2b` | Progress fill, completion checkmarks, active chip `.hot`, primary CTA |
| `--sel` | `#e8efd9` | `#3b422e` | Active lesson highlight in sidebar |
| `--shc` | `#1d1b18` | `#050403` | Hard offset shadow color (`3px 4px 0` on `.canvas`, `1.5px 2.5px 0` on `.btn`) |

---

## 4. Diagram Surface & Animation Specs

- **Canvas Background:** Diagonal `30deg` / `-30deg` `1px` grid (`38px` repeat) at `7%` `--ink` opacity layered over `color-mix(in srgb, var(--acc) 9%, var(--dia))` with `2px solid var(--ink)` border and `3px 4px 0 var(--shc)` shadow.
- **Animation Classes:**
  - `.fade`: `opacity: 0` → `var(--o, 1)` over `0.5s` (`--d` delay)
  - `.pop`: spring scale `0.3` → `1` over `0.45s cubic-bezier(.2, 1.4, .4, 1)`
  - `.grow`: horizontal bar `scaleX(0)` → `1` over `0.8s`
  - `.dash`: `stroke-dasharray: 6 6`, infinite `1s linear` offset `-24px`
  - `.static`: overrides `.pop`, `.fade:not(.dash)`, `.grow` to `animation-duration: 0s !important; animation-delay: 0s !important;`

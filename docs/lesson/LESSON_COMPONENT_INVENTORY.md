# MLCrunch Lesson Screen — Component Inventory

Every UI component observed on `/learn/[slug]` across desktop (`1440×900`) and mobile (`390×844`), mapped to its exact structure, props, states, and visual treatments.

---

## 1. Persistent Header (`header.topbar`)

Notice what is **intentionally absent** on MLCrunch's lesson header: there are **no** top-level page tabs (`Curriculum`, `Glossary`, etc. live inside the FAQs modal footer or direct links). The header stays minimal so focus remains on the lesson.

| Component | Class / Role | Visible Elements & States |
| :--- | :--- | :--- |
| **Mobile Menu Trigger** | `button.navbtn` | `34×34px` rounded square (`8px` radius), hamburger SVG (`aria-label="Open course menu"`, `aria-expanded`). Hidden `> 800px`. |
| **Brand Link** | `a.brand` (`href="/"`) | `34×34px` animated pixel robot (`svg.plogo`) + `ML` (`--txt`) + `Crunch` (`--acc`), `30px` bold monospace (`21px` on mobile). |
| **Global Progress Pill** | `div.ppill` | Displays `X / 110 lessons`, `.ptrack` (`110×8px` bar with `.pfill`), and `Y%`. Below `760px` hides text labels (`60px` bar); below `520px` hidden completely. |
| **FAQs Button** | `button.help-btn` | `30×30px` circle with `?` icon (`aria-label="FAQs"`, `aria-haspopup="dialog"`). Opens 12-question modal (`hidden <= 380px`). |
| **Dark Mode Switch** | `button.tswitch` (`role="switch"`) | `60×30px` pill (`52px` on `<= 800px`), sun + moon SVGs, `23px` green `.knob` sliding `translate(30px)` in dark mode. |
| **Auth / User Control** | `button.gsign` OR `.um` | Signed out: Google `G` icon + `Sign in`. Signed in: `.um-trigger` pill (circular `.um-avatar`, `.um-name`, optional gold `.um-pro` badge, chevron `.um-chev`) opening `.um-menu` (`260px` dropdown with name, email, `MLCrunch Pro` box if paid, and `POST /auth/signout` form). |

---

## 2. Left Course Sidebar (`aside` / `aside.drawer`)

| Component | Class / Role | Behavior & States |
| :--- | :--- | :--- |
| **Search Input** | `.search input` | `placeholder="Search (e.g. XGBoost)"`. Filters parts/chapters/lessons live; non-empty query auto-expands all matching parts. |
| **Part Group** | `.part` / `.part.open` | Header `.ph` shows `▶` chevron (rotates `90deg` when open), padded part number `.pn` (`01`–`12`), part title, and right-aligned `.cnt` (`done/total`). |
| **Chapter Subheader** | `.chap .ch` | Uppercase `10.5px` muted label (e.g., `1.1 REGRESSION BASICS`). |
| **Lesson Row** | `a.les` | States: default, `.active` (`--sel` green tint + bold), `.done`, `.soon` (`opacity: .55`). Contains: <br>1) `.bul` (`14×14px` circle checkbox; active uses radial orange dot; done uses green fill + `✓`; locked uses `.bul.nt` non-interactive circle)<br>2) `.num` (`18px` zero-padded local index)<br>3) `.tt` (truncated short label via `k` map, full title in `title` attribute)<br>4) `.ic` (lock SVG on locked lessons). |
| **Sidebar Footer** | `.sfoot` | Sticky bottom bar showing `PROGRESS` and `X / 110`. |
| **Mobile Scrim** | `.scrim` | Fixed full-screen dark translucent backdrop (`#1d1b188c`) shown behind `.drawer` when open (`z-index: 65`, drawer `70`). |

---

## 3. Center Main Stage (`<main>` — Unlocked Lesson)

| Component | Class / Role | Contents & Visual Details |
| :--- | :--- | :--- |
| **Lesson Header Row** | `.lrow` | `<h1>` (`24px` desktop, `20px` mobile) + `.pills` (`4 min` / `5 min` neutral, `Beginner`/`Intermediate`/`Advanced` tinted pill, `N steps` violet-tinted pill). |
| **Subtitle** | `p.sub` | `12px` muted monospace 1-line summary. Hidden when mobile SVG mode (`useMobileSvg`) is active so diagram gets maximum vertical space. |
| **Diagram Canvas** | `.canvas` | `2px solid var(--ink)` border, `3px 4px 0 var(--shc)` hard shadow, `14px` radius, warm diagonal crosshatch background (`30deg`/`-30deg` lines + `9%` `--acc` tint). Contains `.ctop` (`.chips`), `#svgwrap`, and optional `.legend`. |
| **Stat Chips** | `.chips` > `.chip` | 4–5 cards (`min-width: 104px` desktop; `flex: 1 1 0` single nowrap row on mobile). Shows `small` uppercase label + `b` value (`—` when unset). `.set` turns `b` to `--txt`; `.hot` highlights the chip updated on the *current* step with `--green` fill, `--ink` border, and `1.5px 2px 0` shadow. |
| **SVG Stage** | `#svgwrap` > `svg` | Cumulative `<g class="static">` (`steps[0..y-1]`) + `<g class="new">` (`steps[y]`). Uses CSS variables `--i-vio0..2`, `--i-grn0..2`, `--i-org0..2`, `--i-teal0..2`, `--i-neu0..2` so diagrams adapt smoothly to dark mode. |
| **Color Legend** | `.legend` | Optional row of `10×10px` color squares + labels (`request path`, `data / events`, `feedback / deploy` or lesson-specific legend). Hidden on mobile `vbM`. |
| **Step Strip** | `.stepper` | Header `"IN THIS LESSON"` + `"STEP X OF N"`. `.steps` uses `::before` horizontal connecting line behind `26×26px` step squares (`.st i`), `.done` green fill + `✓`, `.cur` green fill + `2px` border + shadow. Desktop fits all steps across full width (`flex: 1 1 0`); mobile switches to `flex: 0 0 76px` horizontal scroll. |

---

## 4. Right Panel (`section#side`)

| Component | Class / Role | Contents & Visual Details |
| :--- | :--- | :--- |
| **Step Card** | `.card` | Top `.sh` row (`STEP X / N` + `.stag` pill border `--acc`), `<h2>` (`22px` bold), 1–3 `<p>` (`14px`, line-height `1.6`) with inline `<code>` badges and `.kw` underlined glossary terms. |
| **Takeaway Box** | `.note.key` | `16%` `--vio` tinted box (`1px solid var(--line)`, `10px` radius) with uppercase `TAKEAWAY` label and concise summary. |
| **Interview Angle Box** | `.note.iv` | `14%` `--acc` tinted box with uppercase `INTERVIEW ANGLE` label and interview framing tip. |
| **Step Navigation** | `.nav` | `← Back` (`button.btn.ghost`, disabled on Step 1) + `Next: <NextStepName> →` (or `Finish lesson →` on final step, `flex: 1`). On `<= 800px`, fixed bottom bar with safe-area padding and top shadow. |
| **Keyboard Hint** | `.kbd` | Centered `11px` muted hint: `← → change step · ↑ ↓ change lesson`. Hidden `<= 800px`. |
| **You'll Learn Card** | `.card.learn` | `YOU'LL LEARN` heading + `ul > li` items (`12.5px`). Unreached items show `15×15px` empty border square (`:before`); reached items (`maxStep >= threshold`) add `.on` turning square green with `✓`. |

---

## 5. Locked Lesson Card (`.locked`) & Overlays

- **Locked Preview (`state.kind === "locked"`):** Centered `.locked` container (`grid-column: 2 / -1` on desktop) over diagonal grid background displaying `<h2>` title, subtitle, `.lk-list` (`✓` bullet outcomes), `.lk-steps` (`N steps: Title 1 · Title 2 · ...`), `"This lesson is part of the full course."`, `.lk-links` (`Previous`, `Next`, `Related`, `Full curriculum`), and CTA (`"Sign in to continue"` or `"Unlock for <price>"`).
- **Glossary Popover (`#tip.tip`):** `290px` fixed card (`role="dialog"`, `aria-live="polite"`) with `<h5>` term title, `<p>` definition (supports `<code>`), and `22×22px` `×` close button.
- **Toast (`.toast`):** Fixed bottom-center pill (`opacity: 0` → `1` via `.show`) displaying `"Lesson complete."` for `2200ms` only when finishing a lesson with `next === null`.
- **Modals:** `.modal.signin` (Google GSI button + Cancel) and Paywall `.modal` (price, strikethrough anchor, 4 bullets, Checkout/Sign-In CTA, Terms/Refund links).

# Unknowns and Investigation Limitations

1. **Server-Side Implementations (`/api/*` & `/auth/*`):**
   - `robots.txt` disallows `/api/` and `/auth/`. Per ethical and scope constraints, protected endpoints were not probed directly.
   - Server logic for Stripe session creation (`/api/checkout`), Stripe webhook entitlement verification, PPP currency/geo-pricing resolution, `/api/progress` validation, and Supabase PostgreSQL/RLS table schemas remain **unknown** (only client call signatures and public `/privacy` disclosures were observed).
2. **Authenticated & Paid ("Pro") Runtime State:**
   - All browser captures ran unauthenticated (`signedIn: false`, `paid: false`).
   - Authenticated UI elements (`AccountMenu`, `MLCrunch Pro` badge, `PUT /api/progress` live HTTP responses, and unlocked state for the 102 gated lessons) are documented from static inspection of `0dt-e-_vu20ur.js` and `2pu4_xefkoern.js`, not live authenticated execution.
3. **Gated Lesson Content (102 Lessons):**
   - For locked `/learn/[slug]` routes, the server transmits only public `outline` metadata (`title`, `sub`, `learn`, `steps` titles, `links`). Step narratives, stat chips, SVG diagrams, and lesson-specific glossary lists for paid lessons are unobservable without purchase.
4. **REA Static Analysis Heap Limit:**
   - During `analyze_javascript_application` (`ev_7f5ce8b1009612029ec170d75445072b0f4e09719da52eb5d35cd92c35a195c6`), `3g_zagls8j8a9.js` (`230,009` bytes, React/Next runtime chunk) exhausted the default `1024 MiB` isolated JavaScript worker heap, leaving `1` application unknown and truncating the semantic graph at `100,000` nodes (`46,344` semantic unknowns).
   - One referenced Next.js chunk (`0c0hxoamwjsbw.js`) appeared in page HTML `<script>` tags but was not captured in exported network bodies; its contents are inferred to be an auxiliary Next.js/Turbopack chunk.
5. **Playwright Capture Boundary:**
   - Per REA `capture_browser_scenario` semantics, `Response.body()` reflects Playwright's API view rather than raw wire bytes, and `completeness.status` is `"incomplete"` on captures containing cached/preflight transactions with `not_exposed` bodies.

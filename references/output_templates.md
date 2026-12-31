# Standard Output Templates (v4.1 §0–§11 + Appendix A & B)

Every `MASTER_GROWTH_PLAN.md` MUST use the exact section numbering below (`## 0` through `## 11`, plus `## Appendix A` and `## Appendix B`). Always export the final Gatekeeper-approved plan to `<PROJECT_SLUG>_ORGANIC_GROWTH_REPORT.pdf` via `scripts/export_pdf.py` and deliver both `.md` and `.pdf`.

---

## 1. Master Organic Growth Execution Plan (`MASTER_GROWTH_PLAN.md`)

### `## 0. Executive Summary`
- Product Name, Legal Entity, Business Model Archetype (if inferred as `HYPOTHESIS`, state top candidate + what would change under runner-up), Stage (`lean` or `scale`), Target Markets/Locales, Audit Date.
- True Binding Constraint (1 sentence) + North Star Metric (1 metric).
- Top 5 P0/P1 priorities ranked by impact on the binding constraint (every fact tagged with one of the 8 evidence statuses).
- Gate status summary (Gate 1 / Gate 2 / Gate 3 readiness; reminder: nothing promotional before Gate 2).

### `## 1. Baseline & Discrepancy Register`
- Cross-surface baseline snapshot (Website vs Apple App Store vs Google Play from `web_evidence.json` + `store_evidence.json`).
- **Live Discrepancy Register (`LV-01`..`LV-N`)**:
  `ID | Surface | Finding | Evidence Status & Date | Severity (P0-P3) | Owner | Closure Test & Proof Command`
- **ID Crosswalk Table** (required whenever updating an existing baseline plan so old `LV-*` IDs are never silently renumbered or reused).

### `## 2. Binding Constraint & Strategy`
- Archetype diagnosis from `references/archetypes.md` (load ONLY the matching archetype).
- Separate funnel table per audience side / intent (e.g., Supply vs Demand for marketplaces; Acquisition -> Activation -> Retention for apps/SaaS): `Stage | Metric | Current Value (Status) | Bottleneck | Priority Lever`.
- Market scope & translation policy: launch market first (`regional` default unless `worldwide` requested); recommend a new locale ONLY when market data proves demand AND a named native reviewer exists (otherwise place in **"Later — Evidence Needed"**).

### `## 3. Technical SEO`
- **3.1 Hotfixes & Leakage:** Broken store CTAs, missing attribution (`UTM` / `ct` & `pt`), preview/admin hosts, soft-404s, non-200 sitemap URLs.
- **3.2 Server & Prerendering Starter:** Exact server/edge guidance (CSR vs SSR/SSG/prerendering, canonicals, clean `404`/`410`, redirect hops `<=1`, deep links `AASA` non-redirect JSON + `assetlinks.json`).
- **3.3 Closure Proof Commands:** Copy-pasteable `curl` / inspection commands proving each technical `LV-*` row closed.
- **3.4 Rendering & Core Web Vitals:** Raw vs headless-rendered word counts & links, PageSpeed Insights lab metrics (`LCP`, `INP`, `CLS`), and CrUX field data (`NOT_ASSESSED` if `CRUX_API_KEY` absent or insufficient traffic).
- **3.5 Search Console, Bing & IndexNow:** Verification, sitemap submission, Bing Webmaster Tools (feeds ChatGPT search), optional IndexNow setup.
- **3.6 Information Architecture:** Core landing pages, Q&A / comparison pages opening with a 40–60 word direct answer, internal linking, no thin doorway pages.
- **3.7 Structured Data:** `Organization`, `SoftwareApplication`/`MobileApplication` using `inLanguage` (NEVER `availableLanguage`), visible FAQ content (`FAQPage` rich results ended `2026-05-07`, markup optional).
- **3.8 Crawler Policy & `robots.txt`:** 3-tier AI crawler matrix (`OAI-SearchBot`/`ChatGPT-User`/`GPTBot`; `Claude-SearchBot`/`Claude-User`/`ClaudeBot`; `PerplexityBot`/`Perplexity-User`), control tokens (`Google-Extended`, `Applebot-Extended`), and `Googlebot` / `Bingbot` / `Applebot` + bot-access firewall parity.

### `## 4. Visibility in AI Answers (GEO & AEO)`
- **4.1 What Results Show Today:** Current entity presence and gaps (`VERIFIED_CURRENT` or `UNKNOWN` until benchmark run).
- **4.2 Five Pillars:** (1) Crawlability & Bing/OAI index access; (2) Cross-surface Entity Fact Consistency table (Website vs Apple vs Play); (3) Answer-First Q&A pages from real public questions (`collect_market.py`); (4) Citations vs Shortlist Recommendations distinction; (5) Third-party corroboration & reviews.
- **4.3 Monthly AI-Answer Benchmark & Method:** Fixed prompt set covering every side & target language, 3 fresh-session runs per engine/month from target country via `scripts/benchmark_sheet.py`, mention rate reporting, and turning every wrong AI fact into an `LV-*` row.

### `## 5. App Store & Google Play Listings (Dual-Store ASO)`
- **5.1 Baseline ASO Scorecard & Market Gap (from `collect_market.py` + `audit_mobile_codebase.py`):**
  - **Weighted 0–100 ASO Baseline Scorecard** (per `platform_rules.json` `aso_scorecard_weights`: Title/Subtitle `20%`, Keywords/Metadata `20%`, Visual Assets `25%`, Conversion Copy & Trust `15%`, Ratings/Reviews `10%`, Localization/Extras/Tech `10%`; Grade `A` 85–100, `B` 70–84, `C` 50–69, `D` 30–49, `F` 0–29; specify `Challenger` vs `Dominant` maturity tier).
  - Explicit disclaimer: *"Search API order approximates App Store search; it is not the on-device ranking."*
  - Keyword table: `Term | Locale | Source | relevance_hint | competition_hint | our_rank | popularity (or UNKNOWN) | Decision` (recommend validating Apple Search Ads popularity 5–100 before locking final iOS 100-char keywords).
  - Recurring competitor snapshots (top-10 across `>=3` terms) + competitor 1–3★ review pain-point themes.
- **5.2 Listing Architecture per Side / Intent & Origin Storefronts:** Main listing + origin-country tourist/visitor storefront localizations where relevant (e.g. `en-US` for US visitors even during a regional launch) + Apple Custom Product Pages (up to 70, keyword-assigned) and Google Play Custom Store Listings (up to 50) with unique attribution links (`ct`/`pt` and `referrer` UTM).
- **5.3 Platform Rules, Categories, Tags & Policy Compliance:** Exact rules from `references/platform_rules.json` (Unicode NFC character limits, Apple LLM app tags, Apple Secondary Category, storefront localizations, Google Play **5 App Tags**, `1024x500` Feature Graphic, Play title blocklist, age ratings `4+/9+/13+/16+/18+`, no unattributed Play testimonials, and Android Vitals thresholds Crash `< 1.09%` / ANR `< 0.47%` + R8 shrinking).
- **5.4 Metadata Drafts with Exact Character Counts:** Pre-linted via `scripts/lint_deliverables.py` (every non-English locale tagged `DRAFT_ONLY — REQUIRES NATIVE SPEAKER REVIEW`; target `>= 1,500` natural chars on Google Play Full Description to leverage Play NLP indexing). Include optional Apple In-App Events (`30`/`50` chars) & Google Play Promotional Content / LiveOps (`80`/`500` chars) for seasonal moments (post-Gate 2).
- **5.5 Visual Assets & Icon Critique:** App Icon legibility check at 48dp/60px, screenshot hierarchy (up to 10 iOS / 8 Play) written for conversion first (noting screenshot-caption OCR ranking is `HYPOTHESIS`, not confirmed Apple policy), Play `1024x500` Feature Graphic, promo video audit (A/B test Video vs No Video), and alt text.
- **5.6 Reviews Without Gating & Reply SOP:** Neutral, delayed in-app review timing (zero pre-prompt sentiment questions; never wired to a button; Apple max 3 prompts/365d), public review-theme signals (`HYPOTHESIS`), and a **100% 48-hour reply SOP** for 1–3★ reviews.
- **5.7 Traffic-Gated Store Experiments:** Apple Product Page Optimization & Google Play Store Listing Experiments — enforce a minimum traffic floor (`>= 1,000` store page views/week per locale from `platform_rules.json`; below that, ship bold sequential upgrades), test one variable at a time, and judge strictly on **activated users / retained installers** (not raw installs).

### `## 6. Operating Model`
- 4 named human roles, 8-state item lifecycle (`IDEA` -> `MEASURED`) with version-bound Founder approval, `<15` min weekly Founder Digest (`state == QA_PASSED`), and Monday weekly growth loop (`WEEKLY_BRIEF.md` + `ingest_metrics.py`).

### `## 7. 90-Day Execution Ladder & Timeline`
- Dated Mermaid Gantt chart (or dated phase table) aligned to Gates 1, 2, and 3 (`references/gates.md`).
- Calendar notes (regional holidays, slower holiday app-review windows).
- 4-Week Consecutive Expansion Gate (`references/gates.md`).
- Audience posting windows in IANA timezones (`{audience_timezones}`), labeled `HYPOTHESIS` until replaced by 4–6 weeks of account data.

### `## 8. Agent Prompts`
- Project-instantiated versions of Agent 1 (Mode A/B), Agent 2 (Multilingual Draft), and Agent 3 (Independent Gatekeeper — 22-Point Audit) from `references/agent_prompts.md`.

### `## 9. Worked Examples`
- Project-tailored worked `Evidence`, `Items`, and `Experiments` rows (clearly tagged `ILLUSTRATIVE` if pre-launch or `VERIFIED_CURRENT` once populated).

### `## 10. Build Triggers & Kill Criteria`
- `lean` vs `scale` build-triggers table (`references/operating_model.md`).
- Archetype Day-30 & Day-60 growth kill criteria (`references/archetypes.md`).
- All **5 automation kill criteria** (`14+` days stale evidence; Gatekeeper passes everything; founder rewrites drafts; checking slower than writing; binding constraint unmoved).

### `## 11. Sign-Off Checklist`
- Table: `Gate / Item | Owner (Named Person) | Due Date | Status | Sign-Off Evidence` (covering Brand Truth v1, Brand Truth v1.1, Gate 1 P0 closure, Native Reviewer assignment, Privacy/Compliance sign-off, Gate 2 activation attribution).

---

### `## Appendix A — Brand Truth Skeleton (v1 & v1.1)`

```markdown
# BRAND_TRUTH.md — {product}

## Version 1 — Core Product & Market Truth (Sign by Day 7; blocks store listings & core pages)
- **Status:** UNSIGNED_DRAFT | SIGNED_V1
- **Signed By (Founder):** _________________ | **Date:** YYYY-MM-DD
- **Legal Entity & Registration:** [FOUNDER_CONFIRMED / UNKNOWN]
- **Canonical URLs:** Website / Support / Privacy / Terms / Apple ID / Google Play ID
- **Support Contact:** [verified email]
- **Live Markets & Launch Cities:** [explicit list; list non-live cities as NOT_LIVE]
- **One-Sentence Description:** [approved positioning]
- **Category / Anti-Positioning:** We ARE `{category}`; we are NOT `{not_category}`
- **Audience Sides & Minimum Age:** [e.g. 18+ / 13+ / 4+]
- **Verification / Safety Wording:** [what IS checked AND explicitly what is NOT checked]
- **Prohibited Claims:** [e.g. "#1", "100% safe", unverified user counts, unattributed quotes]
- **AI Crawler Policy Decision:** Search indexing [ALLOW/BLOCK] | User fetch [ALLOW/BLOCK] | Model training [ALLOW/BLOCK]

## Version 1.1 — Commercial, Mechanics, Privacy & Assets (Sign by Day 21; blocks pricing, mechanics & UGC)
- **Status:** UNSIGNED_DRAFT | SIGNED_V1_1
- **Signed By (Founder & Privacy Specialist):** _________________ | **Date:** YYYY-MM-DD
- **Pricing & In-App Purchases (Apple vs Google Play):** [exact parity table]
- **Locations / Venues (if applicable):** [verified rules; never invent partner names]
- **Core Product Mechanics:** [exact user flow & activation definition]
- **User-Content & Photo Consent Rules:** [explicit consent wording & social-channel rights]
- **Data Flows & SDK Disclosures (Privacy Specialist):** [Play Data Safety vs Apple Privacy Labels]
- **Approved Screenshots & Visual Assets:** [approved asset IDs]
- **Verified UI Languages & Named Native Reviewers:** [locale -> reviewer name]
```

---

### `## Appendix B — Sources Checked`
- Table: `Source / Rule / Endpoint | URL or File | Date Checked (YYYY-MM-DD) | Evidence Status`

---

## 2. Five Operations Board CSVs (Generated by `scripts/make_board.py`)

1. `evidence.csv`: `evidence_id,date_checked,surface,claim_or_metric,observed_value,evidence_status,source_url_or_file,expires_on,owner`
2. `discrepancies.csv`: `lv_id,severity,surface,issue_summary,evidence_id,recommended_fix,owner,status,closure_test`
3. `items.csv`: `item_id,version,state,channel,audience_side,locale,title,linked_lv_or_goal,claim_ids,native_reviewer,gatekeeper_verdict,approved_by_founder,target_date,publish_mode,published_url`
4. `experiments.csv`: `exp_id,hypothesis,variable,surface_and_locale,primary_metric,guardrail_metric,sample_window,baseline_value,result,decision`
5. `signoff.csv`: `signoff_id,item_or_gate,version,role,owner,due_date,status,signed_at,proof_link`

---

## 3. Standalone Deliverables (Team Action Sheet & Client ASO Sign-Off Pack)

Export focused stakeholder PDFs using `scripts/export_pdf.py --banner-title "<Custom Banner>"`:

### 3.1 Team ASO Action Plan (`<PROJECT_SLUG>_ASO_ACTION_PLAN_ANDROID_IOS.pdf`)
Action-items-only execution sheet grouped by workstream (`Sign-Offs & Keyword Prep`, `Store Console Compliance`, `Dual-Store Metadata & Custom Pages`, `Visual Assets & CRO`, `Mobile Codebase Engineering` from `audit_mobile_codebase.py`, and `4-Week Roadmap + Post-Gate 2 Loop`).

### 3.2 Client & Stakeholder ASO Metadata & Keyword Review Pack (`<PROJECT_SLUG>_ASO_METADATA_KEYWORDS_CLIENT_REVIEW.pdf`)
Self-contained approval pack for founders, clients, and native reviewers **before** editing Google Play Console or App Store Connect:
1. **Page-1 Founder / Client Decisions Table ("What We Need From You"):** Numbered decision table upfront covering anything blocking release or store review — e.g., naming the exact feature gated behind any paid Pass/IAP (prevents Apple review rejection for vague paid-tier copy), verification/trust scope clarifications, final subtitle options, and native reviewer owners with target dates.
2. **Executive Before vs. After Storefront Transformation Table** (live store state vs. proposed upgrade across titles, subtitles, languages, Play description depth, release notes, trust URLs, and custom pages) + **Phased Language Rollout** (Phase 1 launch locales vs. Phase 2 origin-country visitor storefronts).
3. **Live Competitor Ratings, Keyword Brand-Collision Filter & Evidence Coverage:** Combine `collect_market.py` + optional Monid AI (`DataForSEO` `/labs/app-store-app-intersection`, `/labs/google-play-app-intersection`, `/labs/*-keywords-for-app`, and localized `/app-store/search` & `/google-play/search`; omit `order_by` on Labs endpoints when default volume sorting applies). Explicitly **flag and filter out high-volume brand collisions** (e.g., unrelated insurance/consumer brands, competitor brand names, and out-of-market `"near me"` queries) before selecting Apple 100-char keywords, state **evidence-coverage counts per locale**, include a transparent **`ASA Popularity (5–100)`** column (`Pending ASA check` for non-US locales without numeric DataForSEO Labs volumes), and avoid backtick-wrapping plain numbers inside tables.
4. **Zero-Cost 10-Minute On-Device Autocomplete Check & Pre-Sized `<100`-Char Swap Table:** For regional or non-US locales lacking reliable numeric search-volume APIs, include a brief pre-upload on-device phone autocomplete checklist (paired with Apple Ads popularity 5–100) and a pre-sized `<100`-character Apple keyword swap table so reviewers can substitute stronger local terms without recalculating character budgets.
5. **Complete Self-Contained Multilingual Copy with English Meaning Glosses & Cultural Check:** Print every single locale's full Apple & Google Play copy directly inside the PDF (never link out to a `.json` file for client or native reviewers); format Apple 100-char keyword strings cleanly without awkward wrapping. Add an **`English Meaning`** gloss column beside every non-English short metadata field so English-speaking founders can review intent line-by-line. Run a **Cultural & Municipal Trademark Check** on translated product/tier/pass names (and cross-check matching in-app localization strings so an accidental municipal or trademark collision does not ship inside the app either). Mark all unreviewed non-English locales `DRAFT_ONLY — REQUIRES NATIVE SPEAKER REVIEW`.
6. **Launch-Day Custom Store Pages, Categories & Play Tags Copy:** Full self-contained copy (including full Play CSL description) and attribution URLs for Apple Custom Product Pages (CPP + non-overlapping keywords), Google Play Custom Store Listings (CSL), Apple Secondary Category, and Google Play 5 App Tags.
7. **Linter-Verified Character Count Matrix:** Compact table showing exact Unicode NFC counts across all locales and custom pages (`PASS — 0 errors, 0 warnings` from `lint_deliverables.py`).
8. **Claims-to-Confirm Verification Table:** Explicitly separate deterministic linter checks (character limits and store policy rules) from factual product truth by listing every factual claim in store copy alongside its named owner, linked issue/file, and sign-off date before publishing.
9. **Formal Client & Stakeholder Sign-Off Sheet:** Structured approval table for Founder/Client, Native Reviewers, Privacy Specialist, and Mobile Product Lead.
10. **Client Revision & Multi-City Expansion Sync Checklist:** Whenever a founder/client adds a new launch city, revises Pass/IAP gating, or updates verification wording, automatically verify **30-char title/subtitle fit** (switching to a scalable city-neutral title when multiple cities exceed 30 chars) and **100-char Apple keyword swaps** (moving city tokens into keywords while dropping duplicate title tokens and unbacked low-priority terms), flag every fit trade-off upfront on Page 1, and sync `BRAND_TRUTH.md`, `board/discrepancies.csv`, JSON drafts, and all stakeholder PDFs in one pass.

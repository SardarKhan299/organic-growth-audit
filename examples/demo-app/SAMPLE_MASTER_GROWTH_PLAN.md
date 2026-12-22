# PocketPulse — Organic Growth Audit & 90-Day Execution Plan (`ILLUSTRATIVE` Demo)

> [!NOTE]
> **Illustrative Fictional Demo:** PocketPulse (`pocketpulse.example`) is a fictional product created solely to demonstrate the `organic-growth-audit` v2.0.0 report format (`§0–§11` + Appendix A & B). Every observation below is tagged `ILLUSTRATIVE`, `HYPOTHESIS`, `RECOMMENDATION`, `UNKNOWN`, or `NOT_ASSESSED` — zero fabricated live verification claims appear in this file.

## 0. Executive Summary

- **Product:** PocketPulse (`PocketPulse Labs — Fictional Demo`) (`ILLUSTRATIVE`)
- **Business Model Archetype:** `b2c_mobile_app` (`ILLUSTRATIVE`) — runner-up `b2b_saas` would shift focus from App Store/Play ASO to bottom-of-funnel web comparison pages (`HYPOTHESIS`).
- **Operating Stage:** `lean` (`<100` active users band, `ILLUSTRATIVE`)
- **Launch Market & Scope:** `regional` (`US` launch market first; `en-US` primary locale; `ILLUSTRATIVE`)
- **Plan Date:** `2026-12-22`
- **True Binding Constraint:** High-intent store discovery, product-page conversion, and Day-7 habit activation (`RECOMMENDATION`).
- **North Star Metric:** Weekly Active Retained Budgeters completing at least one bill check-in per week (`RECOMMENDATION`).
- **Gate Status:** Pre-Gate 1 (`BRAND_TRUTH.md` v1 unsigned; **no promotional campaigns before Gate 2**).

### Top 5 Priorities Ranked by Impact on the Binding Constraint
1. **Close broken generic store CTAs (`LV-01`, P0):** Replace generic `apps.apple.com` / `play.google.com/store` homepage links with real app IDs and attribution parameters (`RECOMMENDATION`).
2. **Sign `BRAND_TRUTH.md` v1 & v1.1 (`LV-02`, P0):** Lock pricing, subscription disclosure, and Data Safety / Apple Privacy parity before publishing copy (`RECOMMENDATION`).
3. **Add SSR/prerendered landing HTML (`LV-03`, P0):** Ensure core landing pages serve crawlable H1, direct lead, and store links without requiring JS execution (`RECOMMENDATION`).
4. **Refresh en-US Dual-Store metadata from market data (`LV-04`, P1):** Replace bare brand-only titles with lint-verified, non-repeating keyword sets (`RECOMMENDATION`).
5. **Implement neutral delayed in-app review (`LV-05`, P1):** Trigger native review prompt after a completed bill-reminder milestone without any pre-prompt sentiment gate (`RECOMMENDATION`).

---

## 1. Baseline & Discrepancy Register

### Live Discrepancy Register (`ILLUSTRATIVE` Rows)

| ID | Surface | Finding | Evidence Status & Date | Severity | Owner | Closure Test & Proof Command |
|---|---|---|---|---|---|---|
| LV-01 | Web | Homepage download buttons point to generic store domains without app IDs or attribution parameters | `ILLUSTRATIVE` (`2026-12-22`) | P0 | Web Engineer (TBD) | `curl -s https://pocketpulse.example \| grep -E 'id999000111\|com\.pocketpulse\.app'` |
| LV-02 | Cross-Surface | `BRAND_TRUTH.md` v1 and v1.1 unsigned; privacy/IAP parity unconfirmed | `UNKNOWN` (`2026-12-22`) | P0 | Founder + Privacy Lead (TBD) | Signed `BRAND_TRUTH.md` committed and recorded in `signoff.csv` |
| LV-03 | Web | Raw HTML shell missing server-rendered product summary and `SoftwareApplication` JSON-LD | `ILLUSTRATIVE` (`2026-12-22`) | P0 | Web Engineer (TBD) | `python3 scripts/collect_web.py --url https://pocketpulse.example --out evidence/web_evidence.json` |
| LV-04 | Apple & Google Play | Bare 11-character brand title leaves high-intent keyword budget unused | `ILLUSTRATIVE` (`2026-12-22`) | P1 | Growth Owner (TBD) | `python3 scripts/lint_deliverables.py --aso-json aso_draft.json` returns `PASS` |
| LV-05 | Mobile App | Zero public ratings on launch storefronts; no neutral in-app review trigger instrumented | `ILLUSTRATIVE` (`2026-12-22`) | P1 | Mobile Engineer (TBD) | Code review confirms native `in_app_review` / `SKStoreReviewController` with zero pre-prompt gating |

### ID Crosswalk Table
- Initial baseline audit (`LV-01` through `LV-05`); no prior IDs remapped (`ILLUSTRATIVE`).

---

## 2. Binding Constraint & Strategy

Loaded archetype: **`b2c_mobile_app`** (`references/archetypes.md`).

| Funnel Stage | Metric | Current Value | Bottleneck | Priority Lever |
|---|---|---|---|---|
| Store Discovery | App Store & Play Impressions | `NOT_ASSESSED` (awaiting console export) | Bare title & unclustered keywords (`ILLUSTRATIVE`) | Single-variable metadata updates grounded in `collect_market.py` (`RECOMMENDATION`) |
| Product Page | Product Page Views -> Installs CVR | `NOT_ASSESSED` | Generic screenshots & zero ratings (`ILLUSTRATIVE`) | Benefit-led Screenshot #1 + neutral in-app review (`RECOMMENDATION`) |
| Activation | First Bill Reminder Created (`24h`) | `UNKNOWN` | Attribution not wired end-to-end (`ILLUSTRATIVE`) | Gate 2 event tracking + `UTM` / `ct` & `pt` attribution (`RECOMMENDATION`) |
| Retention | Day-7 Retained Budgeters | `UNKNOWN` | Habit trigger untested (`HYPOTHESIS`) | Weekly bill check-in loop & experiment guardrail (`RECOMMENDATION`) |

**Translation Policy (`regional` launch first):** Expand to `en-GB` / `en-CA` / non-English locales **only** after market data confirms demand AND a named Native Reviewer is assigned in `signoff.csv` (`RECOMMENDATION`). Candidate non-English locales (`es-MX`, `de-DE`, `fr-FR`) remain in **"Later — Evidence Needed"** until `collect_market.py` and console exports show demand (`RECOMMENDATION`).

---

## 3. Technical SEO

- **3.1 Hotfixes & Leakage:** Replace generic store URLs with `https://play.google.com/store/apps/details?id=com.pocketpulse.app&referrer=utm_source%3Dwebsite%26utm_medium%3Dcta` and `https://apps.apple.com/us/app/id999000111?pt=PROVIDER_ID&ct=website_cta&mt=8` (`RECOMMENDATION`).
- **3.2 Server & Prerendering Starter:** Serve SSR or static HTML for `/`, `/features`, `/pricing`, `/faq`, and `/privacy`; enforce self-referencing canonicals, real HTTP `404` on unknown paths, `<=1` redirect hop, non-redirect HTTP `200` JSON on `/.well-known/apple-app-site-association`, and package-matched `/.well-known/assetlinks.json` (`RECOMMENDATION`).
- **3.3 Closure Proof Commands:**
  ```bash
  curl -sI https://pocketpulse.example/robots.txt | grep -iE '^(HTTP|content-type)'
  curl -sI https://pocketpulse.example/.well-known/apple-app-site-association | grep -iE '^(HTTP|content-type|location)'
  ```
- **3.4 Rendering & Core Web Vitals:** Compare raw vs headless Chrome `--dump-dom` output via `scripts/collect_web.py --psi`. Target Good CWV: LCP `<= 2.5s`, INP `<= 200ms`, CLS `<= 0.1` (`RECOMMENDATION`). Field CrUX data remains `NOT_ASSESSED` without `CRUX_API_KEY` or sufficient site traffic (`NOT_ASSESSED`).
- **3.5 Search Console, Bing & IndexNow:** Verify domain property in Google Search Console and Bing Webmaster Tools (Bing feeds ChatGPT search alongside OpenAI's own index built by `OAI-SearchBot`), submit `/sitemap.xml`, and optionally enable IndexNow (`RECOMMENDATION`).
- **3.6 Information Architecture:** Publish focused pain-point pages (`/bill-reminder-app`, `/subscription-tracker`, `/faq`) opening with a 40–60 word direct answer under the H1 (`RECOMMENDATION`).
- **3.7 Structured Data:** Emit `Organization` and `MobileApplication` using `inLanguage` (never `availableLanguage`). Keep visible FAQ answers; `FAQPage` rich results stopped showing in Google on `2026-05-07` so markup is optional (`RECOMMENDATION`).
- **3.8 Crawler Policy & `robots.txt`:** Allow `Googlebot`, `Bingbot`, `Applebot`, AI search indexers (`OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`), and user-fetch agents (`ChatGPT-User`, `Claude-User`, `Perplexity-User`). Model training bots (`GPTBot`, `ClaudeBot`) and control tokens (`Google-Extended`, `Applebot-Extended`) are an explicit Founder decision recorded in `BRAND_TRUTH.md` v1 (`RECOMMENDATION`).

---

## 4. Visibility in AI Answers (GEO & AEO)

- **4.1 What Results Show Today:** `UNKNOWN` until the first monthly benchmark run completes (`UNKNOWN`).
- **4.2 Five Pillars:** (1) Unblocked crawlability for `Bingbot` and AI search bots; (2) Cross-surface entity parity across Website, Apple, and Play; (3) Answer-First Q&A pages sourced from public competitor/review questions; (4) Separate **Citations** (linked source pages) from **Shortlist Recommendations** (consistent third-party corroboration); (5) Neutral review velocity (`RECOMMENDATION`).
- **4.3 Monthly AI-Answer Benchmark & Method:** Store 15 fixed prompts covering primary buyer intents in `en-US`, run each prompt 3 times per engine (`ChatGPT`, `Perplexity`, `Claude`, `Google_AI_Overviews`) in fresh sessions from the `US` via `scripts/benchmark_sheet.py`, track mention rate per engine, and convert every incorrect AI-stated fact into an `LV-*` row (`RECOMMENDATION`).

---

## 5. App Store & Google Play Listings (Dual-Store ASO)

- **5.1 Market & Competitive Gap:** *Search API order approximates App Store search; it is not the on-device ranking.*

| Term | Locale | Source | relevance_hint | competition_hint | our_rank | popularity | Decision |
|---|---|---|---|---|---|---|---|
| bill reminder | en-US | `profile.seed_keywords` | `ILLUSTRATIVE` | `ILLUSTRATIVE` | `UNKNOWN` | `UNKNOWN` | Target in subtitle/keywords after live run (`RECOMMENDATION`) |
| subscription tracker | en-US | `profile.seed_keywords` | `ILLUSTRATIVE` | `ILLUSTRATIVE` | `UNKNOWN` | `UNKNOWN` | Target in secondary slot & CPP (`RECOMMENDATION`) |
| weekly budget planner | en-US | `profile.seed_keywords` | `ILLUSTRATIVE` | `ILLUSTRATIVE` | `UNKNOWN` | `UNKNOWN` | Test in Play short description (`RECOMMENDATION`) |

- **5.2 Listing Architecture & Custom Pages:** Main `en-US` listing targets bill reminders + cashflow clarity; create 1 Apple Custom Product Page (of up to 70 allowed, keyword-assigned) and 1 Google Play Custom Store Listing (of up to 50 allowed) focused on subscription tracking with dedicated `ct`/`pt` and `referrer` UTM links (`RECOMMENDATION`).
- **5.3 Platform Rules:** Apple counts Unicode NFC **characters** (Name `30`, Subtitle `30`, Keywords `100` comma-separated with zero spaces, Promo `170`, Description `4000`; age ratings `4+/9+/13+/16+/18+`; LLM app tags generated from metadata). Google Play limits Title `30`, Short Description `80`, Full Description `4000`, What's New `500`, and blocks ranking/promo terms (`#1`, `top`, `best`, `free`, `no ads`), emojis, repeated special chars, and unattributed testimonials (`RECOMMENDATION`).
- **5.4 Metadata Draft (`en-US`, `ILLUSTRATIVE`):**
  - Apple Name (`29/30`): `PocketPulse: Bill & Cash Plan`
  - Apple Subtitle (`28/30`): `Track bills and save weekly.`
  - Apple Keywords (`79/100`): `expense,tracker,savings,money,finance,reminder,split,receipts,recurring,budgets`
  - Google Play Title (`29/30`): `PocketPulse: Bill & Cash Plan`
  - Google Play Short Description (`76/80`): `Track recurring bills, spot unused subscriptions, and plan weekly cashflow.`
  - Private Apple 100-char keyword baseline on live storefront: `NOT_ASSESSED` (`NOT_ASSESSED`).
- **5.5 Visual Assets:** Design screenshots for conversion first (benefit headline + real UI). Note that Apple screenshot-caption OCR search ranking is unconfirmed (`HYPOTHESIS`) (`RECOMMENDATION`).
- **5.6 Reviews Without Gating:** Trigger native `in_app_review` / `SKStoreReviewController` neutrally after the user completes their third on-time bill check-in — never ask a sentiment question first, never wire to a button, and respect Apple's max 3 prompts per 365 days (`RECOMMENDATION`).
- **5.7 Store Experiments:** Run one-variable-at-a-time Apple Product Page Optimization and Google Play Store Listing Experiments judged on **activated users** (first bill reminder created within 24h), not raw installs (`RECOMMENDATION`).

---

## 6. Operating Model

- **Four Named Human Roles:** Founder/Growth Owner, Community/Market Operator, Privacy/Compliance Specialist, and Native Reviewer (required before any non-English locale).
- **8-State Item Lifecycle:** `IDEA -> BRIEF_APPROVED -> DRAFT_READY -> LANG_APPROVED -> QA_PASSED -> APPROVED -> PUBLISHED -> MEASURED` (exits: `HOLD`, `REJECTED`, `NEEDS_VALIDATION`). Founder sets `APPROVED` bound to exact `(item_id, version)` via the `<15` min weekly Founder Digest (`state == QA_PASSED`). Publishing stays **manual** (`RECOMMENDATION`).
- **Monday Weekly Loop (`America/New_York`):** Re-run collectors + `scripts/ingest_metrics.py`, write `WEEKLY_BRIEF.md` (3–5 ranked actions), draft via Agent 2, review via Agent 3 (different model), sign off Thursday, publish manually Friday (`RECOMMENDATION`).

---

## 7. 90-Day Execution Ladder & Timeline

```mermaid
gantt
    title PocketPulse 90-Day Gated Organic Growth Plan (ILLUSTRATIVE)
    dateFormat YYYY-MM-DD
    section Gate 1 Foundation
    Sign Brand Truth v1 & fix P0 store CTAs :2026-12-23, 7d
    SSR landing pages & Sign Brand Truth v1.1 :2026-12-30, 14d
    section Gate 2 Activation
    Wire UTM/ct-pt attribution & activation events :2027-01-13, 14d
    Launch en-US ASO refresh & neutral review trigger :2027-01-20, 10d
    section Gate 3 Compounding
    Weekly Q&A pages, PPO/SLE tests & AI benchmark :2027-01-30, 45d
```

- **Calendar Notes:** Account for late-December App Store review slowdowns (`2026-12-23` to `2026-12-28`) and US New Year budgeting demand spike in January (`HYPOTHESIS`).
- **4-Week Consecutive Expansion Gate:** Do not launch secondary countries or translations until `US` weekly activated budgeters hit target for 4 consecutive weeks, market data shows demand, and a Native Reviewer is named (`RECOMMENDATION`).
- **Audience Posting Windows (`America/New_York`, `America/Los_Angeles`):** Initial windows Tuesday–Thursday `08:00–10:00` local (`HYPOTHESIS` — replace with actual account analytics after 4–6 weeks).

---

## 8. Agent Prompts

Instantiate all three canonical prompts from `references/agent_prompts.md` with PocketPulse's signed `BRAND_TRUTH.md`:
- **Agent 1 (Audit & Evidence):** Mode A closes `LV-01`..`LV-05` with proof commands (never self-closes); Mode B runs Monday intelligence prioritized by `b2c_mobile_app` activation.
- **Agent 2 (Multilingual Draft):** Requires signed Brand Truth (`v1`/`v1.1`), `BRIEF_APPROVED`, valid `claim_id` per fact, 40–60 word leads, exact Unicode NFC char counts; stops at `DRAFT_READY`.
- **Agent 3 (Independent Gatekeeper — 22-Point Audit):** Runs on a separate model instance; outputs `PASSED`, `FAILED`, or `NEEDS_VALIDATION` with exact `PASS | WARN | BLOCK` counts (`model-reviewed`).

---

## 9. Worked Examples

See `references/worked_examples.md` for complete `ILLUSTRATIVE` rows for `evidence.csv` (`EV-001`), `items.csv` (`ITM-004`), and `experiments.csv` (`EXP-001`).

---

## 10. Build Triggers & Kill Criteria

- **Stage Build Triggers (`lean` -> `scale`):** Keep manual publishing and CSV ingestion until `>30` approved items/week across `>=3` locales for 4 consecutive clean weeks (`references/operating_model.md`).
- **Archetype Day-30 / Day-60 Growth Kill Criteria (`b2c_mobile_app`):**
  - **Day 30:** If store product-page CVR or Day-1 activation sits flat after 2 listing iterations, fix onboarding before scaling traffic.
  - **Day 60:** If Day-7 retention shows zero lift across 4 weekly cycles, kill underperforming channels and refocus on the top converting intent cluster (`RECOMMENDATION`).
- **Five Automation Kill Criteria (Pause Workflow Immediately If Any Trips):**
  1. `evidence.csv` not updated for `14+` days (`RECOMMENDATION`).
  2. Independent Gatekeeper passes `100%` of drafts across `2+` consecutive cycles (`RECOMMENDATION`).
  3. Founder rewrites `>30%` of `QA_PASSED` drafts (`RECOMMENDATION`).
  4. Reviewing/checking AI drafts takes longer than writing directly.
  5. Binding-constraint metric (Weekly Active Retained Budgeters) has not moved after 60 days.

---

## 11. Sign-Off Checklist

| Gate / Item | Owner (Named Person) | Due Date | Status | Sign-Off Evidence |
|---|---|---|---|---|
| `BRAND_TRUTH.md` v1 signed | Founder (TBD) | `2026-12-29` | `PENDING` | Signed doc in repo (`ILLUSTRATIVE`) |
| Gate 1 — P0 `LV-01`..`LV-03` closed | Web Engineer + Founder (TBD) | `2027-01-05` | `PENDING` | `board/discrepancies.csv` (`ILLUSTRATIVE`) |
| `BRAND_TRUTH.md` v1.1 signed | Founder + Privacy Specialist (TBD) | `2027-01-12` | `PENDING` | Signed doc + SDK parity (`ILLUSTRATIVE`) |
| Gate 2 — End-to-end activation & attribution | Mobile Engineer + Growth Owner (TBD) | `2027-01-21` | `PENDING` | `evidence/metrics_*.json` (`ILLUSTRATIVE`) |
| Gate 3 — Repeat use & support capacity | Founder (TBD) | `2027-02-20` | `PENDING` | `board/experiments.csv` (`ILLUSTRATIVE`) |

---

## Appendix A — Brand Truth Skeleton (v1 & v1.1)

- **Version 1 (Due Day 7):** Legal entity (`PocketPulse Labs — Fictional Demo`), canonical URLs (`https://pocketpulse.example`), live markets (`US`), one-sentence positioning, `4+` age rating, prohibited claims (`#1`, `free` in Play title, unattributed quotes), AI crawler training decision (`UNSIGNED_DRAFT`).
- **Version 1.1 (Due Day 21):** Pricing & IAP parity, core bill-check-in activation definition, UGC/photo consent rules, Privacy Specialist SDK disclosure sign-off, approved screenshots, verified UI languages (`UNSIGNED_DRAFT`).

## Appendix B — Sources Checked

| Source / Rule | URL or File | Date Checked | Evidence Status |
|---|---|---|---|
| Platform Rules Registry v2.0.0 | `references/platform_rules.json` | `2026-12-22` | `ILLUSTRATIVE` |
| Apple App Store Search & Product Page | `https://developer.apple.com/app-store/search/` | `2026-12-22` | `ILLUSTRATIVE` |
| Google Play Store Listing Policy | `https://support.google.com/googleplay/android-developer/answer/9898842` | `2026-12-22` | `ILLUSTRATIVE` |
| PocketPulse Demo Observations | Fictional demo — no live endpoints queried | `2026-12-22` | `ILLUSTRATIVE` |

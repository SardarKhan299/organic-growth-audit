# PocketPulse — Sample Worldwide Organic Growth Audit & Execution Plan (Fictional Demo)

- **Audit Date:** `2026-12-21`
- **Product:** PocketPulse (`com.example.pocketpulse` / iOS `id999999999`, Fictional Worldwide Example)
- **Archetype & Operating Tier:** `b2c_mobile_app` | `lean_v4` (3 bounded roles, 4 Notion/Airtable tables, manual-publish approval gate)
- **Market Scope:** `worldwide` (16 major global Google Play & Apple App Store storefronts audited via `--worldwide`)
- **Live Evidence Cost:** `$0.00` (stdlib live web + Apple iTunes Lookup + global Google Play storefront collectors)

---

## 1. Executive Verdict & Binding Constraint

- **True Binding Constraint (`VERIFIED_CURRENT: 2026-12-21` + `HYPOTHESIS`):** **Global Storefront Conversion, Translation Gaps & Early Crawlability** — the homepage currently serves a client-side shell (`12` raw HTML words) with broken generic store CTA links (`https://play.google.com` instead of the app listing), and 11 of 14 non-English global Play storefronts currently fall back to English titles.
- **Proposed North Star Metric (`RECOMMENDATION` — pending founder sign-off in `BRAND_TRUTH.md`):** **Weekly Active Users Completing >= 3 Focus Sessions**, paired with **Global Store Listing CVR >= 25%**.

### Top 3 P0/P1 Fixes
1. **`LV-01` (P0):** Replace broken store CTA links (`play.google.com` / `apps.apple.com` homepages) with exact package/App ID deep links + UTM `referrer` tags (`VERIFIED_CURRENT: 2026-12-21`).
2. **`LV-02` (P0):** Pre-render core landing pages (`/` and `/features`) into real SSR HTML (`>= 400` words, `<link rel="canonical">`, `1` comparison HTML `<table>`, `3` visible Q&A `<h2>`s) and return real HTTP `404` on unknown routes (`VERIFIED_CURRENT: 2026-12-21`).
3. **`LV-03` (P1):** Expand bare `11`-char store titles across iOS and Android to utilize the full `30`-char keyword budget and roll out native-reviewed translations across all high-impact Google Play & App Store global locales (`de`, `es`, `fr`, `pt-BR`, `ja`, `ko`, `it`, `id`, `hi`, `ar`, `tr`, `zh`) (`VERIFIED_CURRENT: 2026-12-21`).

---

## 2. Sample Live Discrepancy Register (`LV-01`..`LV-03`)

| ID | Surface | Finding | Evidence Status & Date | Severity | Owner | Acceptance Test |
|---|---|---|---|---|---|---|
| **`LV-01`** | Web CTAs | Store buttons link to generic store homepages without app IDs, leaking high-intent mobile web visitors. | `VERIFIED_CURRENT` (`2026-12-21`) | **P0** | Web | All Play & Apple CTAs include exact app IDs and UTM parameters. |
| **`LV-02`** | Web SEO | Homepage raw HTML contains `12` words (CSR shell), missing canonical, and unknown paths return soft-404 HTTP `200`. | `VERIFIED_CURRENT` (`2026-12-21`) | **P0** | Web | Raw HTML `>= 400` words, valid canonical, real HTTP `404` on unknown URLs. |
| **`LV-03`** | Global Dual-Store ASO | Both stores use bare brand title `"PocketPulse"` (`11/30` chars); only `en`, `de`, `es` are localized while `fr`, `pt-BR`, `ja`, `ko`, `it`, `id`, `hi`, `ar`, `tr`, `zh` fall back to English; private iOS keyword field is `NOT_ASSESSED`. | `VERIFIED_CURRENT` (`2026-12-21`) + `NOT_ASSESSED` | **P1** | Growth | Updated titles pass `lint_deliverables.py` (`0` errors) and Wave-1/Wave-2 global Play & iOS translations complete native review. |

---

## 3. Global Store Translation Coverage & Sample ASO Metadata (Pre-Validated by `lint_deliverables.py`)

Because `market_scope: worldwide`, this audit covers **every global translation** supported by Google Play and Apple App Store rather than over-indexing on a single country:

| Wave / Locale | Live Status | Recommended Title (`<=30`) | Recommended Subtitle / Play Short Desc | Native / Approval Gate |
|---|---|---|---|---|
| **Core `en-US` / `en-GB`** | Live (bare title) | `PocketPulse: Focus Timer` (`24/30`) | `Stay focused with calm Pomodoro sessions, streak tracking & zero clutter.` (`73/80`) | `HOLD` pending `BRAND_TRUTH.md` |
| **Wave 1 `de-DE`** | Localized | `PocketPulse: Fokus-Timer` (`24/30`) | `Bleib fokussiert mit ruhigen Pomodoro-Sitzungen und klaren Tageszielen.` (`71/80`) | **DRAFT — REQUIRES NATIVE SPEAKER REVIEW** |
| **Wave 1 `es-ES` / `es-419`** | Localized | `PocketPulse: Temporizador` (`25/30`) | `Concéntrate con sesiones Pomodoro, rachas diarias y cero distracciones.` (`71/80`) | **DRAFT — REQUIRES NATIVE SPEAKER REVIEW** |
| **Wave 1 `fr-FR`** | EN fallback | `PocketPulse: Minuteur Focus` (`27/30`) | `Restez concentré avec des sessions Pomodoro calmes et un suivi d'habitudes.` (`75/80`) | **DRAFT — REQUIRES NATIVE SPEAKER REVIEW** |
| **Wave 1 `pt-BR`** | EN fallback | `PocketPulse: Timer de Foco` (`26/30`) | `Mantenha o foco com sessões Pomodoro calmas, metas e zero distrações.` (`69/80`) | **DRAFT — REQUIRES NATIVE SPEAKER REVIEW** |
| **Wave 1 `ja-JP`** | EN fallback | `PocketPulse: 集中タイマー` (`19/30`) | `シンプルなポモドーロタイマーで毎日の集中習慣と作業効率を無理なく継続。` (`35/80`) | **DRAFT — REQUIRES NATIVE SPEAKER REVIEW** |
| **Wave 2 (`ko`, `it`, `id`, `hi`, `ar`, `tr`, `zh`)** | EN fallback | Localize Title (`<=30`), Short Desc (`<=80`) & Screenshots per Play Console locale | Apply native keyword research per storefront; match in-app UI strings where available | **DRAFT — REQUIRES NATIVE SPEAKER REVIEW** |

- **Apple `en-US` Subtitle (`29/30`):** `Build calm daily study habits` | **Keywords (`74/100`):** `pomodoro,clock,productivity,work,deep,routine,tracker,interval,minimal,adhd`
- **Review Velocity Policy (`RECOMMENDATION`):** Trigger native Play Core `ReviewManager` / Apple `SKStoreReviewController` strictly on a **later, neutral app open** after `>= 3` completed focus sessions with zero pre-prompt sentiment questions (no review gating).

---

## 4. Sample 3-Tier AI Crawler & `Bingbot` `robots.txt` Policy

```txt
User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Perplexity-User
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: *
Allow: /

Sitemap: https://pocketpulse.example/sitemap.xml
```

---

## 5. Sample Day-30 & Day-60 Kill / Pivot Criteria (`RECOMMENDATION`)

- **Day-30 Gate:** SSR landing pages live, broken store links fixed (`LV-01`, `LV-02`), Wave-1 global Play/iOS translations live, and Store Listing Experiment #1 completed (`>= 14` days). **Pivot trigger:** If store listing CVR stays `< 20%`, pause top-of-funnel content and overhaul screenshots + Session-1 onboarding first.
- **Day-60 Gate:** Visible `>= 4.4★` public store rating in primary markets and `>= 20%` lift in organic global installs. **Kill/Pivot trigger:** If Day-7 retention stays `< 10%`, freeze acquisition campaigns and run a product retention sprint before resuming marketing.

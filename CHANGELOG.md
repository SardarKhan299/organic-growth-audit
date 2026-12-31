# Changelog

All notable changes to `organic-growth-audit` are documented in this file.

## [2.4.0] — 2026-12-31

Landing Page CRO/GEO & `app-ads.txt` checkpoints, native Android Kotlin/Java codebase auditing (AdMob policy, UMP Consent Mode v2 & payment-journey analytics), and Client Multi-City Revision Sync (`48` passing offline unit tests).

### Added & Changed
- **Landing Page CRO, GEO & `/app-ads.txt` Checks (`scripts/collect_web.py`):**
  - Added `/app-ads.txt` endpoint probing (`valid_ad_entries` parsing + `APP_ADS_TXT_INVALID` `P1` flag when `/app-ads.txt` returns an HTML shell or `0` valid `DIRECT`/`RESELLER` lines).
  - Added `inspect_landing_cro_and_geo()` checking desktop-to-mobile QR bridges (`MISSING_DESKTOP_QR_BRIDGE`), interactive previews/forms, web analytics tags, Q&A H2 headings, HTML `<table>` citation blocks (`NO_STRUCTURED_QA_OR_TABLE`), and opening paragraph word count.
- **Native Android + AdMob Policy + Payment Funnel Auditing (`scripts/audit_mobile_codebase.py`):**
  - Extended scanning beyond Flutter `lib/*.dart` to native Android `app/src/main/**/*.{kt,java}` and `app/build.gradle(.kts)`.
  - Added AdMob monetization & policy guardrails (`ADMOB_HARDCODED_PROD_ID` `P0`, `ADMOB_BANNER_MISSING_PAUSE_RESUME` `P1`, `ADMOB_NATIVE_MISSING_ADCHOICES_OR_DESTROY` `P1`, `UMP_CONSENT_ANALYTICS_DEFAULT_ON` `P1`).
  - Added core payment-journey analytics coverage tracking (`paywall_viewed` → `payment_offerings_fetched/failed` → `payment_initiated` → `payment_subscribed/cancelled/failed`, `PAYMENT_FUNNEL_EVENTS_INCOMPLETE`) and zero-PII sanitizer detection.
- **Client Multi-City Expansion Sync Checklist (`references/output_templates.md` §3.2, `SKILL.md`):** Formalized 30-char title/subtitle fit flagging, 100-char Apple keyword swap trade-offs, and single-pass `BRAND_TRUTH.md` + `discrepancies.csv` + PDF synchronization.
- **Regression Tests (`tests/test_mobile_codebase_audit.py`):** Added unit tests covering native Android AdMob/UMP/payment-funnel detection, web CRO/GEO/`app-ads.txt` checks, and multi-city revision guardrails.

## [2.3.0] — 2026-12-29

Client ASO Review Pack rigor upgrade (`46` passing offline unit tests) — founder decisions upfront, keyword brand-collision filtering, zero-cost on-device autocomplete swap table, English meaning glosses with cultural/municipal checks, and Claims-to-Confirm verification.

### Added & Changed
- **Client ASO Sign-Off Pack Guardrails (`references/output_templates.md` §3.2, `SKILL.md`, `README.md`):**
  1. Added **Page-1 Founder / Client Decisions Table ("What We Need From You")** upfront for blocking choices (e.g., naming the exact feature gated behind any paid IAP/Pass to prevent App Store rejection).
  2. Added **Keyword Brand-Collision & Geo-Relevance Filtering** (explicitly flag & drop unrelated high-volume US brand/insurer collisions, competitor-brand searches, and out-of-market `"near me"` queries) plus **per-locale evidence-coverage counts**.
  3. Added **Zero-Cost 10-Minute On-Device Autocomplete Check & Pre-Sized `<100`-Char Swap Table** for regional / non-US locales lacking numeric API search volume.
  4. Added **`English Meaning` Gloss Column** beside every non-English short metadata field + **Cultural & Municipal Trademark Check** (including cross-checking matching in-app localization strings).
  5. Added **Claims-to-Confirm Verification Table** separating deterministic linter checks from factual product truth with named owners and due dates before release.
- **Regression Test (`tests/test_mobile_codebase_audit.py`):** Added unit test verifying `references/output_templates.md` §3.2 enforces all 5 Client ASO Sign-Off Pack guardrails alongside the existing zero-leakage suite.

## [2.2.0] — 2026-12-29

Client & Stakeholder ASO Metadata Sign-Off Pack, Apple CPP / Play CSL linting, and PDF table print polish (`45` passing offline unit tests).

### Added & Changed
- **Client & Stakeholder ASO Sign-Off Pack Template (`references/output_templates.md` §3, `SKILL.md`):** Standardized standalone Team Action Plan and Client ASO Metadata & Keyword Review Pack deliverables — including Executive Before vs. After Storefront Transformation table, Phased Language Rollout (with origin-country tourist/visitor storefronts), Monid AI `DataForSEO` keyword volume & localized storefront ranking guidance, transparent `ASA Popularity (5–100)` column, self-contained full copy for all locales directly in the PDF, Launch-Day Apple CPP / Play CSL + Categories & 5 Play Tags copy, and a formal Client Sign-Off Sheet.
- **Custom Store Pages Linting (`scripts/lint_deliverables.py`, `tests/test_mobile_codebase_audit.py`):** Added deterministic validation for `custom_pages` (`apple.promotional_text <= 170`, `apple.keywords <= 100` with no comma spaces, `google_play.title <= 30` + Play blocklist/emoji checks, `google_play.short_description <= 80`, `google_play.full_description <= 4000`).
- **PDF Print Table Polish (`scripts/export_pdf.py`):** Replaced `td code { overflow-wrap: anywhere; }` with `overflow-wrap: break-word; word-break: normal;` so numeric figures and short inline code never break mid-digit across table columns.

## [2.1.0] — 2026-12-28

Dedicated Dual-Store ASO & Mobile Codebase Technical Audit upgrades (pure Python 3.10+ stdlib, 44 passing offline unit tests).

### Added & Changed
- **Mobile Codebase Technical ASO & Privacy Auditor (`scripts/audit_mobile_codebase.py`):** Scans Flutter/Android/iOS repos for non-ARB custom localization tables, `CFBundleLocalizations` parity, iOS Universal Link entitlements (`applinks:`) vs Android `autoVerify`, `PrivacyInfo.xcprivacy`, Meta/Facebook Android SDK auto-logging flags, `NSLocationAlways*` background location, Android R8 release shrinking, IAP SKU catalogs, `FirebaseAnalytics`/`in_app_review` calls, and `fastlane/metadata/`.
- **Expanded ASO Rules (`references/platform_rules.json` & `scripts/rules.py`):** Added sourced rules for Apple `screenshots_max` (`10`), Apple In-App Events (`30`/`50`/`120`), Google Play `screenshots_max` (`8`), `feature_graphic_px` (`1024x500`), `app_tags_max` (`5`), Play LiveOps Promotional Content (`80`/`500`), Play Full Description recommended floor (`1,500` chars), `ab_test_min_weekly_store_views` (`1,000`), Android Vitals thresholds (`1.09%` crash / `0.47%` ANR), and 6-dimension `aso_scorecard_weights` (0–100 Challenger vs Dominant rubric).
- **Linter & PDF Exporter (`scripts/lint_deliverables.py`, `scripts/export_pdf.py`):** Added `PLAY_FULL_DESC_THIN` advisory warning, Apple In-App Event & Play LiveOps character limit validation, and `--banner-title` support for team action-plan PDFs.
- **Templates, Skill Docs & Tests (`SKILL.md`, `references/output_templates.md`, `tests/test_mobile_codebase_audit.py`):** Documented `audit_mobile_codebase.py`, 0–100 ASO Baseline Scorecard, origin-country visitor storefronts, 5 Play Tags, Feature Graphic, seasonal In-App Events/LiveOps, 48-hour Review Reply SOP, traffic-gated PPO/SLE testing, and offline regression tests.

## [2.0.0] — 2026-12-22

Major v4.1 alignment and accuracy upgrade across all collectors, rules, linter, operating system, weekly loop, PDF exporter, and automated test suite.

### Added & Changed
- **Prompt 0 (Gap Analysis & Regression Tests):** Added `docs/GAP_ANALYSIS.md` mapping `v1.2.0` against v4.1 `§0–§11` + Appendix A & B, plus `tests/` (`unittest` suite + marked synthetic fixtures in `tests/fixtures/`).
- **Prompt 1 (Sourced Platform Rules & Loader):** Rewrote `references/platform_rules.json` (`schema_version: 2.0.0`) so every rule carries `value`, `unit`, `source_url`, `verified_at`, `evidence_status`, and `notes`. Fixed Apple 100-character limit (not bytes), Apple LLM app tags, accurate US/CA/ES/UK/NL/DE/FR/MX/BR/JP/IN storefront localizations, Apple `4+/9+/13+/16+/18+` age ratings, Play `title_blocklist`, Google `2026-05-07` FAQ rich results change, `inLanguage` rule, 3-tier AI crawler taxonomy + control tokens, and separated unconfirmed screenshot-caption OCR into `hypotheses`. Added `scripts/rules.py` central loader.
- **Prompt 2 (Unicode-Safe Policy & Evidence Linter):** Rewrote `scripts/lint_deliverables.py` to read 100% from `scripts/rules.py`. Fixed Unicode NFC `len()` counting, CJK/Hangul/Thai & Arabic/Turkish repeated-word detection, full-width comma `，`, Play title/developer blocklist lookarounds (`#1`, `Top`, `No Ads`, emojis), unattributed Play testimonial warning, untagged growth-number FAIL, incomplete `LV-` row FAIL, stale `VERIFIED_CURRENT` (`>7d`) / `VERIFIED_AT_DATE` (`>30d`) FAIL, rule freshness FAIL (`--allow-stale`), optional `--require-v41-sections`, and field-count table output.
- **Prompt 3 (Honest Web Collector):** Upgraded `scripts/collect_web.py` with honest `UNKNOWN` + exit `3` on network failure, `urllib.robotparser` per-agent matrix, per-bot user-agent firewall access checks, headless Chrome `--dump-dom` rendered inspection (`NOT_ASSESSED` without Chrome), store CTA ID + attribution (`UTM` / `ct` & `pt`) checks on raw + rendered DOM, 30-URL sitemap crawl, AASA/assetlinks deep-link validation, free PageSpeed Insights (`--psi`) + optional CrUX API, `entity_facts` extraction, and closure proof commands on every flag.
- **Prompt 4 (Dual-Store Collector):** Upgraded `scripts/collect_stores.py` with honest `UNKNOWN` + exit `3` on total network failure, defensive Apple product page HTML parser (subtitle, promo text, IAPs, privacy labels, developer/support/privacy URLs; raw HTML archived to `evidence/raw/`; only 100-char keyword field kept `NOT_ASSESSED`), attribute-order-independent Play parser + Data Safety fetch, hostname-based preview/admin host classification (`badmintonclub.com` never flagged; `myapp-admin.vercel.app` flagged P0), short-description translation fallback (never titles), deduplicated missing-language flags, cross-surface consistency table, deterministic review-theme bucketing (`references/review_themes.json`, no reviewer names), and `>90d` staleness as `RECOMMENDATION`.
- **Prompt 5 (Keyword & Competitor Collector):** Added `scripts/collect_market.py` (seed terms `<=40`/locale, 3s rate-limited + 24h cached iTunes Search API, Google Play search + top-10 parser, recurring competitors, `relevance_hint`/`competition_hint`/`our_rank`/`opportunity`, Search API disclaimer, optional `--popularity-csv` and `--suggest`, public Q&A extraction).
- **Prompt 6 (Single-Link Resolver & Expanded Archetypes):** Added `scripts/resolve_app.py` (Apple/Play/Website single-URL resolution, ranked `HYPOTHESIS` business-model candidates, `regional` default, 5 confirmation questions, evidence-gated translation policy). Added `game` and `content_community` archetypes to `references/archetypes.md` and renamed `lean_v4`/`scale_v3` to `lean`/`scale` (keeping legacy aliases).
- **Prompt 7 (Environment Check & Sandboxed Fallback):** Added `scripts/check_network.py` (5s timeout per required host, exit `0`/`3`), `scripts/ingest_agent_fetch.py` (sandbox web-fetch fallback), and upgraded `scripts/pack_for_chat.py` (matched archetype only, strips CLI commands in audit mode, adds archetypes + templates in gatekeeper mode, prints token estimate & warns `>60,000`).
- **Prompt 8 (v4.1 Operating System):** Added `references/agent_prompts.md` (Agent 1 Mode A/B, Agent 2 Multilingual Draft, canonical Agent 3 Independent Gatekeeper — 22-Point Audit), `references/operating_model.md` (4 human roles, 8 item states + version-bound approval, Founder Digest, IANA cadence, build triggers, 5 automation kill criteria), `references/gates.md` (Gates 1–3 + 4-week expansion gate), `references/worked_examples.md`, updated `references/output_templates.md` (`§0–§11` + Appendix A Brand Truth v1/v1.1 + Appendix B), and added `scripts/make_board.py`.
- **Prompt 9 (Weekly Growth Loop & Benchmarks):** Added Monday weekly mode to `SKILL.md` (`<250` lines), `scripts/ingest_metrics.py` (ASC/Play/GSC/GA4 CSV exports with locale number parsing + WoW deltas), and `scripts/benchmark_sheet.py` (monthly AI-answer benchmark sheet generator & summarizer).
- **Prompt 10 (Verified PDF Exporter, Honest Demo & Cleanup):** Upgraded `scripts/export_pdf.py` (Mermaid via `mmdc` or boxed `"Diagram: see the Markdown source"`, GitHub callout boxes, page-breaking code blocks, post-render PDF text verification, page count output, `model-reviewed` Gatekeeper banner). Rebuilt `examples/demo-app/` strictly `ILLUSTRATIVE` in v4.1 `§0–§11` numbering. Removed all product-specific leftovers and updated `README.md` with honest environment capabilities and limits.
- **Prompt 11 (Verification & Honest Scorecard):** Added `docs/SCORECARD.md` and `docs/ORGANIC_GROWTH_AUDIT_v2_SCORECARD.pdf` with command-verified evidence across all 7 scorecard rows.

## [1.2.0] — 2026-12-22
- Added worldwide multi-locale Play Store / App Store audit mode and mandatory Markdown + PDF report delivery.

## [1.0.0] — 2026-12-21
- Initial public release of `organic-growth-audit`.

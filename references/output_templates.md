# Standard Output Templates (`v4.1` Grade)

Use these exact structures for every audited project so stakeholders and teams get consistent, decision-ready deliverables.

---

## 1. Master Organic Growth Execution Plan (`MASTER_GROWTH_PLAN.md` + Exported `.pdf`)

*(Always export the final Gatekeeper-approved `MASTER_GROWTH_PLAN.md` to `<PROJECT_SLUG>_ORGANIC_GROWTH_REPORT.pdf` via `scripts/export_pdf.py` and share both links with stakeholders.)*

1. **Executive Verdict & Project Snapshot**
   - Product Name, Business Model Archetype, Stage, Target Markets/Locales, Audit Date.
   - True Binding Constraint (1 sentence) + North Star Metric (1 metric).
   - Top 5 P0/P1 Fixes ranked by impact vs effort (with Evidence Status tags).
2. **Evidence Summary & Live Discrepancy Register (`LV-01`..`LV-N`)**
   - Markdown table: `ID | Surface (Web/Play/iOS/Code/Legal) | Finding | Evidence Status & Date | Severity (P0-P3) | Owner | Acceptance Test`.
3. **Technical SEO, Rendering & Core Web Vitals (`website_url`)**
   - Raw HTML crawlability (CSR vs SSR/prerender), HTTP status hygiene (`/robots.txt`, `/sitemap.xml`, real `404`), canonicals & `hreflang`, mobile CWV (`LCP`, `INP`, `CLS`), broken store CTAs & deep links (`AASA` / `assetlinks.json`), valid `JSON-LD` (`Organization`, `MobileApplication`/`SoftwareApplication` using `inLanguage`).
4. **Dual-Store ASO Blueprint (Google Play + Apple App Store)**
   - **Global Translation Coverage Matrix (when `market_scope: worldwide`):** Audit **every** translation provided by Google Play / Apple App Store (`--worldwide` + `--fastlane-dir` if repo exists) — explicitly listing which Play/iOS languages are localized live, which major global locales are falling back to English, and providing prioritized translation rollouts & copy drafts across all high-value global markets (never over-indexing on a single country like `NL` for a worldwide app!).
   - Current vs Recommended metadata tables per target locale (every string pre-validated by `scripts/lint_deliverables.py` with exact character count!).
   - Storefront cross-indexing strategy (e.g., Apple secondary locales), Play Data Safety vs Apple Privacy Labels parity, IAP/billing parity, screenshot storyboard hierarchy, and policy-compliant neutral delayed `in_app_review` trigger design.
5. **GEO & AEO (AI Search Visibility)**
   - 3-tier `robots.txt` AI crawler policy block (Search vs User-Fetch vs Training).
   - Optional `/llms.txt` structure + Answer-First citation architecture.
   - 15-Prompt Monthly GEO Benchmark table tailored to the product's exact ICP & target languages (scored manually or via API across ChatGPT, Perplexity, Claude, Google AI Overviews).
6. **Archetype Growth Strategy & 90-Day Gated Roadmap**
   - Phase 0 (Week 1 — Fix Leakage & Sign `BRAND_TRUTH.md`)
   - Phase 1 (Days 8–30 — Core SEO/ASO/Supply or Activation Foundation)
   - Phase 2 (Days 31–60 — Content, Distribution & Iteration)
   - Phase 3 (Days 61–90 — Scale Winners or Trigger Kill/Pivot)
   - Explicit **Day-30 & Day-60 Stop / Pivot Kill Criteria**.
7. **Stage-Appropriate Growth Operations Blueprint**
   - `lean_v4` (3 roles, 4 tables, manual publish, `<15` min/week founder digest) OR `scale_v3` (only if justified by stage/volume).

---

## 2. `BRAND_TRUTH.md` Skeleton (Per-Project Approval Gate)

```markdown
# BRAND_TRUTH.md — <Product Name>
- **Status:** UNSIGNED_DRAFT (Must be signed by Founder before public publishing)
- **Owner:** <Founder / Product Owner>
- **Last Signed:** YYYY-MM-DD

## 1. Verified Product Facts
- Official Brand Name & Legal Entity: [FOUNDER_CONFIRMED / UNKNOWN]
- Official Website & Support/Privacy URLs:
- Live Platforms & Store IDs (Android / iOS / Web):
- Pricing, Free Tier & IAP Structure:
- Active Geographies & Supported Languages:

## 2. Approved Value Propositions & Positioning
- Core promise (1 sentence):
- Primary target audience(s):
- Explicit anti-positioning ("What we are NOT"):

## 3. Compliance, Safety & Privacy Boundaries
- Verified identity/safety mechanisms (exact wording allowed):
- Forbidden claims (e.g., "100% safe", "#1 app", unverified user counts):
- Data privacy & SDK disclosures owner:

## 4. Tone of Voice (Per Locale)
- Primary language style rules:
- Secondary language(s) native reviewer assigned:
```

---

## 3. 4-Table Operations Board (Notion / Airtable CSV Schemas)

1. **`evidence.csv`**  
   `evidence_id,date_checked,surface,claim_or_metric,observed_value,status_tag,source_url_or_file,expires_on`
2. **`discrepancies.csv`**  
   `lv_id,severity,surface,issue_summary,evidence_id,recommended_fix,owner,status,acceptance_test`
3. **`items.csv`**  
   `item_id,channel,locale,title,linked_lv_or_goal,evidence_ids,draft_status,native_reviewed,gatekeeper_status,approval_status,content_hash,publish_mode,published_url`
4. **`experiments.csv`**  
   `exp_id,hypothesis,archetype_lever,target_metric,baseline_value,success_threshold,kill_threshold,start_date,review_date,outcome`

# `organic-growth-audit` (`v2.3.0`) — Open, LLM-Agnostic Organic Growth & Weekly Execution Skill

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Spec-Agent%20Skills%20(SKILL.md)-2563eb.svg)](https://agentskills.io)
[![Python 3.10+ Stdlib](https://img.shields.io/badge/Scripts-Python%203.10%2B%20Stdlib%20(Zero%20Deps)-0f766e.svg)](#requirements-and-cost)
[![Tests](https://img.shields.io/badge/Tests-unittest%20(Offline%20Fixtures)-7c3aed.svg)](#running-tests)

Give an AI coding agent **one link** (a Website URL, Google Play link, or Apple App Store link) and generate a **v4.1-aligned, evidence-backed Organic Growth Audit (`§0–§11` + Appendix A & B)** plus a **Monday Weekly Growth Loop** covering **Technical SEO, Dual-Store ASO, Keyword & Competitor Research, GEO/AEO (AI Search Visibility), and Stage-Adaptive Growth Ops** — exported as both editable Markdown (`MASTER_GROWTH_PLAN.md`) and a verified A4 stakeholder PDF.

---

## Honest Environment Capability Matrix

Different LLM environments have different tool and network capabilities. `organic-growth-audit` adapts explicitly instead of pretending every environment behaves identically:

| Environment | Direct Collectors (`web`/`stores`/`market`) | Headless Chrome Rendering & PDF Export | Weekly Console CSV Ingestion | How It Runs |
|---|---|---|---|---|
| **Laptop Coding Agents** (Claude Code, Codex CLI, Cursor, Antigravity) | **Full** (all Python 3.10+ stdlib scripts run natively) | **Full** (when Chrome/Chromium is installed; skips cleanly if absent) | **Full** (`ingest_metrics.py`, `make_board.py`, `benchmark_sheet.py`) | Clone/install skill and run `SKILL.md` Step 0 -> Step 6 directly. |
| **Sandboxed Cloud Agents** (e.g. Claude web/desktop code sandbox) | **Requires Allowed Domains** OR **Agent Web-Fetch Fallback** | PDF export works if browser binary is present; otherwise deliver `.md` | **Full** (local uploaded CSVs) | Run `scripts/check_network.py` first. If blocked (exit `3`), allow required domains (in Claude: paid individual **Settings > Capabilities**; Team/Enterprise **Organization settings > Capabilities**; Free allows package managers only) OR capture pages via the agent's web-fetch tool and ingest with `scripts/ingest_agent_fetch.py`. |
| **Plain Web Chats (No Shell / Tools)** (ChatGPT, Claude.ai, Gemini Web UI) | **External** (run collectors locally first) | **External** (run `export_pdf.py` locally) | **External** | Run collectors locally, pack a chat bundle with `scripts/pack_for_chat.py --mode audit` (or `--mode gatekeeper`), and upload/paste into the chat. |

---

## Known Limits & Honesty Guarantees

- **App Store search order:** `scripts/collect_market.py` queries Apple's public iTunes Search API (rate-limited `>=3s`, cached 24h). **Search API order approximates App Store search; it is not the on-device ranking.**
- **Keyword popularity / search volume:** Never invented. Without a user-supplied `--popularity-csv` export (Apple Ads / ASO tool), popularity is recorded strictly as `UNKNOWN`.
- **Private store console fields:** Public Apple product pages expose Subtitle and In-App Purchases, but the **100-character Apple keyword field** and private Store/Search Console funnels remain `NOT_ASSESSED` unless the user exports CSVs (`scripts/ingest_metrics.py`).
- **Real install growth requires the weekly loop:** A one-time audit finds leakage; sustained growth in store impressions, product page views, installs, and activated users comes from running the **Monday Weekly Growth Loop** (`SKILL.md` Mode 2), testing one variable at a time, and judging experiments on **activated users**.
- **Failed network checks are never marked verified:** Any collector whose required probes fail exits `3` and writes `evidence_status: "UNKNOWN"`.

---

## Preview the Honest Demo & v2.0 Scorecard

- **Illustrative v4.1 Demo (`examples/demo-app/`):** Every finding is explicitly marked `ILLUSTRATIVE` (zero fake `VERIFIED_*` claims) and follows exact v4.1 `§0–§11` + Appendix A & B numbering:
  - [`examples/demo-app/SAMPLE_MASTER_GROWTH_PLAN.md`](./examples/demo-app/SAMPLE_MASTER_GROWTH_PLAN.md)
  - [`examples/demo-app/SAMPLE_ORGANIC_GROWTH_REPORT.pdf`](./examples/demo-app/SAMPLE_ORGANIC_GROWTH_REPORT.pdf)
- **Evidence-Backed v2.0 Scorecard (`docs/`):**
  - [`docs/SCORECARD.md`](./docs/SCORECARD.md) · [`docs/ORGANIC_GROWTH_AUDIT_v2_SCORECARD.pdf`](./docs/ORGANIC_GROWTH_AUDIT_v2_SCORECARD.pdf) · [`docs/GAP_ANALYSIS.md`](./docs/GAP_ANALYSIS.md)

---

## Install

### Option 1 — Local Symlink Installer (Antigravity, Claude Code, Codex CLI)
```bash
git clone https://github.com/SardarKhan299/organic-growth-audit.git
cd organic-growth-audit
chmod +x install.sh
./install.sh
```
*(For project-scoped installation: `./install.sh --project /path/to/your-repo`.)*

### Option 2 — Universal Skills CLI / Claude Code Plugin
```bash
npx skills add SardarKhan299/organic-growth-audit
```

---

## Quick Start (Full CLI Pipeline)

Keep each audited product outside this repository (e.g., `growth-projects/<slug>/`):

```bash
# Step 0: Check required network hosts (5s timeout each; exits 0 or 3)
python3 scripts/check_network.py --url "https://yourapp.com"

# Step 1: Start from ONE link (App Store, Google Play, or Website) -> profile.draft.yaml
python3 scripts/resolve_app.py \
  --url "https://apps.apple.com/us/app/yourapp/id123456789" \
  --out ./growth-projects/myapp/profile.draft.yaml

# Step 2: Collect live Web, Dual-Store, and Market evidence ($0 default)
python3 scripts/collect_web.py \
  --url "https://yourapp.com" --android-id "com.your.app" --ios-id "123456789" \
  --psi --out ./growth-projects/myapp/evidence/web_evidence.json

python3 scripts/collect_stores.py \
  --android-id "com.your.app" --ios-id "123456789" \
  --countries "US" --languages "en" --profile-website "https://yourapp.com" \
  --web-evidence ./growth-projects/myapp/evidence/web_evidence.json \
  --out ./growth-projects/myapp/evidence/store_evidence.json

python3 scripts/collect_market.py \
  --profile ./growth-projects/myapp/profile.yaml \
  --store-evidence ./growth-projects/myapp/evidence/store_evidence.json \
  --out ./growth-projects/myapp/evidence/market_evidence.json

# Seed the 5-table v4.1 operations board (evidence, discrepancies, items, experiments, signoff)
python3 scripts/make_board.py \
  --evidence-dir ./growth-projects/myapp/evidence \
  --out-dir ./growth-projects/myapp/board

# Step 4: Run deterministic Unicode-safe ASO/SEO/Evidence linter (must exit 0)
python3 scripts/lint_deliverables.py \
  --plan ./growth-projects/myapp/MASTER_GROWTH_PLAN.md \
  --aso-json ./growth-projects/myapp/aso_draft.json \
  --require-v41-sections

# Step 5: Pack Independent Gatekeeper (22-Point Audit) bundle for a second LLM / fresh session
python3 scripts/pack_for_chat.py \
  --profile ./growth-projects/myapp/profile.yaml \
  --evidence-dir ./growth-projects/myapp/evidence \
  --brand-truth ./growth-projects/myapp/BRAND_TRUTH.md \
  --draft-plan ./growth-projects/myapp/MASTER_GROWTH_PLAN.md \
  --aso-json ./growth-projects/myapp/aso_draft.json \
  --mode gatekeeper \
  --out ./growth-projects/myapp/gatekeeper_bundle.md

# Step 6: Export verified stakeholder PDF (renders/boxes Mermaid & callouts, checks extracted text)
python3 scripts/export_pdf.py \
  --input ./growth-projects/myapp/MASTER_GROWTH_PLAN.md \
  --out ./growth-projects/myapp/MYAPP_ORGANIC_GROWTH_REPORT.pdf \
  --gatekeeper-status PASSED --blocks 0 --warns 0

# Optional: Audit local mobile repo (Flutter/Android/iOS) for Technical ASO & Privacy gaps
python3 scripts/audit_mobile_codebase.py \
  --repo ./my-mobile-app \
  --out ./growth-projects/myapp/evidence/codebase_evidence.json

# Optional: Export focused Team Action Sheet or Client ASO Sign-Off Pack PDF
python3 scripts/export_pdf.py \
  --input ./growth-projects/myapp/MYAPP_ASO_METADATA_KEYWORDS_CLIENT_REVIEW.md \
  --out ./growth-projects/myapp/MYAPP_ASO_METADATA_KEYWORDS_CLIENT_REVIEW.pdf \
  --banner-title "Android & iOS ASO Metadata & Keyword Review Pack (Client Sign-Off)"
```

### Monday Weekly Growth Loop Scripts
```bash
# Ingest App Store Connect, Play Console, GSC, and optional GA4 CSV exports with WoW deltas
python3 scripts/ingest_metrics.py \
  --period "2026-12-15..2026-12-21" \
  --asc-csv ./exports/asc.csv --play-csv ./exports/play.csv --gsc-csv ./exports/gsc.csv \
  --previous ./growth-projects/myapp/evidence/metrics_prev.json \
  --out ./growth-projects/myapp/evidence/metrics_2026-12-22.json

# Generate or summarize the Monthly AI-Answer Benchmark sheet (3 runs/engine)
python3 scripts/benchmark_sheet.py init --prompts-json ./prompts.json --country US --out ./board/ai_benchmark_2026-12.csv
python3 scripts/benchmark_sheet.py summarize --input ./board/ai_benchmark_2026-12.csv
```

---

## Requirements and Cost

- **Default Cost: `$0`** — Pure Python **3.10+ standard library only** (`zero pip install`). Uses free public endpoints (Apple iTunes Lookup/Search/RSS, public Apple & Play pages, Google PageSpeed Insights API).
- **Optional Free API Keys:**
  - `PSI_API_KEY` (higher PageSpeed Insights quota)
  - `CRUX_API_KEY` (Chrome UX Report field LCP/INP/CLS)
- **Optional Paid Flag:** `--use-monid` on `collect_web.py` invokes the paid Monid CLI (DataForSEO OnPage) only if explicitly passed by the user.
- **Optional Local Tools (auto-detected, skipped cleanly when absent):** Chrome/Chromium (headless DOM rendering & PDF export), `pandoc` (GFM -> HTML5; stdlib fallback included), `mmdc` (Mermaid -> SVG; boxed note fallback included), `pdftotext` (PDF text leak verification; stdlib fallback included).

---

## Running Tests

All unit and regression tests run 100% offline against marked synthetic fixtures in `tests/fixtures/`:
```bash
python3 -m unittest discover -s tests -v
```

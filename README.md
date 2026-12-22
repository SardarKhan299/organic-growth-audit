# `organic-growth-audit` — Open, LLM-Agnostic Organic Growth Audit Skill

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Spec-Agent%20Skills%20(SKILL.md)-2563eb.svg)](https://agentskills.io)
[![Python 3 Stdlib](https://img.shields.io/badge/Scripts-Python%203%20Stdlib%20(Zero%20Deps)-0f766e.svg)](#requirements)
[![Works on Any LLM](https://img.shields.io/badge/LLMs-Antigravity%20%7C%20Claude%20%7C%20Codex%20%7C%20Cursor%20%7C%20Web%20Chat-7c3aed.svg)](#install-in-any-llm)

Give any AI agent a **Website URL**, **Google Play ID**, and/or **Apple App Store ID** — and generate an **evidence-backed, policy-compliant Organic Growth Audit & 90-Day Execution Plan** covering **Technical/On-Page SEO, Dual-Store ASO, GEO/AEO (AI Search Visibility), and Stage-Adaptive Growth Ops**, exported as **both editable Markdown (`MASTER_GROWTH_PLAN.md`) and a human-readable styled PDF report**.

---

## Why This Skill Exists (vs Generic "Marketing Prompts")

| Generic AI Marketing Prompt | `organic-growth-audit` |
|---|---|
| Guesses tech stack, invents search volumes, misses broken live links | **Deterministic Python 3 stdlib collectors** inspect live HTML, headers, redirects, `robots.txt`, `sitemap.xml`, `assetlinks.json`, Apple iTunes API + public RSS reviews, and Google Play storefronts first (`$0` default cost) |
| Self-reviews and rubber-stamps hallucinated numbers | **Programmatic ASO/SEO Linter** + **17-Point Independent Gatekeeper** run in a fresh chat or second LLM (`0–10` score, `PASS` / `FAIL`) |
| Gives copy-paste advice to every business | **Archetype & Stage Router** adapts automatically across `two_sided_marketplace`, `b2c_mobile_app`, `b2b_saas`, and `local_service_ecommerce` (`lean_v4` vs `scale_v3`) |
| Locked to one AI vendor | **100% LLM-agnostic** (`SKILL.md` + `references/` + `scripts/`): works identically in Antigravity, Claude Code, Codex CLI, Cursor, and Web Chat (ChatGPT / Claude.ai / Gemini) |

---

## Preview a Real Example Report

Before running it on your own product, inspect the worked fictional demo in [`examples/demo-app/`](./examples/demo-app/):
- **Editable Markdown Report:** [`examples/demo-app/SAMPLE_MASTER_GROWTH_PLAN.md`](./examples/demo-app/SAMPLE_MASTER_GROWTH_PLAN.md)
- **Human-Readable Styled PDF:** [`examples/demo-app/SAMPLE_ORGANIC_GROWTH_REPORT.pdf`](./examples/demo-app/SAMPLE_ORGANIC_GROWTH_REPORT.pdf)
- **Sample Profile & Linter-Verified ASO JSON:** [`examples/demo-app/profile.yaml`](./examples/demo-app/profile.yaml) · [`examples/sample_aso_draft.json`](./examples/sample_aso_draft.json)

---

## Install in Any LLM

### Option 1 — 1-Command Local Installer (Antigravity + Claude Code + Codex CLI)
Clone (or unzip) this folder anywhere on your machine and run:

```bash
git clone https://github.com/SardarKhan299/organic-growth-audit.git
cd organic-growth-audit
chmod +x install.sh
./install.sh
```

This symlinks `organic-growth-audit` into:
- `~/.gemini/config/skills/organic-growth-audit` (**Antigravity**)
- `~/.claude/skills/organic-growth-audit` (**Claude Code**)
- `~/.codex/skills/organic-growth-audit` (**OpenAI Codex CLI**)

*(Prefer project-scoped installation? Run `./install.sh --project /path/to/your-repo`.)*

### Option 2 — Agent Skills CLI / Claude Code Plugin Marketplace
```bash
# Universal Agent Skills CLI (Antigravity, Claude Code, Cursor, Codex, Windsurf)
npx skills add SardarKhan299/organic-growth-audit

# Or inside Claude Code:
/plugin marketplace add SardarKhan299/organic-growth-audit
/plugin install organic-growth-audit@organic-growth-audit-marketplace
```

### Option 3 — Cursor
Reference `./SKILL.md` from `.cursor/rules/` or install via `npx skills add SardarKhan299/organic-growth-audit`.

---

## How to Use (Step-by-Step)

### A. Inside Antigravity, Claude Code, Codex CLI, or Cursor (1 Prompt)
Pick the prompt matching your product type and paste your real URLs/IDs:

**1. Worldwide Mobile App + Website (`market_scope: worldwide`)**
> *"Use `organic-growth-audit` to audit `https://yourapp.com`, Android `com.your.app`, and iOS `123456789` — `market_scope: worldwide` (audit all Play Store & App Store translations), business model `b2c_mobile_app`, stage `lean_v4`. Deliver both `MASTER_GROWTH_PLAN.md` and the styled `.pdf` report."*

**2. Regional / Single-Country App or Marketplace (`market_scope: regional`)**
> *"Use `organic-growth-audit` to audit `https://yourapp.com`, Android `com.your.app`, and iOS `123456789` for `US,GB` (`en`), `market_scope: regional`, business model `two_sided_marketplace`, stage `lean_v4`."*

**3. Web-Only SaaS / Website (`b2b_saas`)**
> *"Use `organic-growth-audit` to audit `https://yoursaas.com` (web-only, no mobile apps), `market_scope: worldwide`, business model `b2b_saas`, stage `lean_v4`."*

*(Optional: include `repo_path: /path/to/your/codebase` if you also want `CODEBASE_CONFIRMED` checks on SSR rendering, `Info.plist` / `locales_config.xml`, analytics/privacy SDKs, and `in_app_review` compliance.)*

---

### B. Full Manual CLI Pipeline (Any Terminal or CI)
Keep each audited product in its own folder outside this skill repo (e.g., `growth-projects/<slug>/`):

```bash
# 1. Copy the blank project profile template
mkdir -p ./growth-projects/myapp/evidence
cp examples/project_profile.template.yaml ./growth-projects/myapp/profile.yaml

# 2. Collect live web SEO/GEO evidence ($0 default; add --use-monid for Lighthouse/DataForSEO)
python3 scripts/collect_web.py \
  --url "https://yourapp.com" \
  --out ./growth-projects/myapp/evidence/web_evidence.json

# 3. Collect live Google Play & Apple App Store evidence
#    Use --worldwide for global apps (16 major markets), or --countries / --languages for regional apps
python3 scripts/collect_stores.py \
  --android-id "com.your.app" \
  --ios-id "123456789" \
  --worldwide \
  --out ./growth-projects/myapp/evidence/store_evidence.json

# 4. Ask your AI agent (or Web Chat bundle below) to draft MASTER_GROWTH_PLAN.md + aso_draft.json

# 5. Run deterministic ASO/SEO/policy linter (must return PASS with 0 errors)
python3 scripts/lint_deliverables.py \
  --plan ./growth-projects/myapp/MASTER_GROWTH_PLAN.md \
  --aso-json ./growth-projects/myapp/aso_draft.json

# 6. Pack the Independent 17-Point Gatekeeper bundle (run in a fresh chat or 2nd LLM)
python3 scripts/pack_for_chat.py \
  --profile ./growth-projects/myapp/profile.yaml \
  --evidence-dir ./growth-projects/myapp/evidence \
  --brand-truth ./growth-projects/myapp/BRAND_TRUTH.md \
  --draft-plan ./growth-projects/myapp/MASTER_GROWTH_PLAN.md \
  --aso-json ./growth-projects/myapp/aso_draft.json \
  --mode gatekeeper \
  --out ./growth-projects/myapp/gatekeeper_bundle.md

# 7. Export human-readable styled PDF report (share both .md and .pdf!)
python3 scripts/export_pdf.py \
  --input ./growth-projects/myapp/MASTER_GROWTH_PLAN.md \
  --out ./growth-projects/myapp/MYAPP_ORGANIC_GROWTH_REPORT.pdf \
  --verdict "PASS — 9.4/10"
```

---

### C. Zero-CLI Web Chat Mode (ChatGPT, Claude.ai, Gemini Web UI)
1. Run steps `1–3` above locally to collect live evidence (`$0`).
2. Pack everything into one ready-to-upload prompt file:
   ```bash
   python3 scripts/pack_for_chat.py \
     --profile ./growth-projects/myapp/profile.yaml \
     --evidence-dir ./growth-projects/myapp/evidence \
     --mode audit \
     --out ./growth-projects/myapp/chat_bundle_audit.md
   ```
3. Upload/paste `chat_bundle_audit.md` into **ChatGPT, Claude.ai, or Gemini** to generate your plan.
4. Save the result, run step `6` (`--mode gatekeeper`), and paste `gatekeeper_bundle.md` into a **second LLM** for independent QA before exporting the PDF (step `7`).

---

### What Every Audit Delivers (Kept Outside This Skill in `growth-projects/<slug>/`)
1. **`MASTER_GROWTH_PLAN.md`** — Editable full audit, `LV-01`..`LV-N` discrepancy register, SEO/ASO/GEO fixes, 90-day roadmap & kill criteria.
2. **`<SLUG>_ORGANIC_GROWTH_REPORT.pdf`** — Clean, human-readable A4 stakeholder PDF with Gatekeeper score banner and print-styled tables.
3. **`BRAND_TRUTH.md`** — Founder sign-off checklist (must be signed before publishing public copy).
4. **`aso_draft.json`** — Programmatically linted store & web metadata + JSON-LD.
5. **4 Notion/Airtable CSVs** — `evidence.csv`, `discrepancies.csv`, `items.csv`, `experiments.csv`.
6. **`gatekeeper_bundle.md`** — Ready-to-paste bundle for a 2nd-LLM independent 17-point QA check (`0–10` rating).

---

## Requirements

- **Python 3.10+** (pure stdlib — **zero `pip install` needed**).
- **PDF export (`scripts/export_pdf.py`):** Uses `pandoc` (optional, pure Python fallback included) + headless Chrome/Chromium/Brave/Edge (or `weasyprint` / `wkhtmltopdf`).
- **Paid APIs:** **None required** (`$0` by default). Optional `--use-monid` flag adds DataForSEO OnPage + mobile Lighthouse if you have Monid CLI installed.

---

## Feedback & Rating

Try `organic-growth-audit` on your own app or website, review your Gatekeeper score (`0–10`), and share your rating or improvement ideas using [`CONTRIBUTING.md`](./CONTRIBUTING.md)!

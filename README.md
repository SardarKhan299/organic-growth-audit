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
git clone https://github.com/<YOUR_ORG_OR_USER>/organic-growth-audit.git
cd organic-growth-audit
chmod +x install.sh
./install.sh
```

This symlinks `organic-growth-audit` into:
- `~/.gemini/config/skills/organic-growth-audit` (**Antigravity**)
- `~/.claude/skills/organic-growth-audit` (**Claude Code**)
- `~/.codex/skills/organic-growth-audit` (**OpenAI Codex CLI**)

*(Prefer project-scoped installation? Run `./install.sh --project /path/to/your-repo`.)*

### Option 2 — Agent Skills CLI / Claude Code Plugin Marketplace (After Publishing to GitHub)
```bash
# Universal Agent Skills CLI (Antigravity, Claude Code, Cursor, Codex, Windsurf)
npx skills add <YOUR_ORG_OR_USER>/organic-growth-audit

# Or inside Claude Code:
/plugin marketplace add <YOUR_ORG_OR_USER>/organic-growth-audit
/plugin install organic-growth-audit@organic-growth-audit-marketplace
```

### Option 3 — Cursor
Reference `./SKILL.md` from `.cursor/rules/` or install via `npx skills add`.

### Option 4 — Zero-CLI Web Chat Mode (ChatGPT, Claude.ai, Gemini Web UI)
Run the free collectors locally (`--worldwide` checks top 16 global Play/App Store locales, or pass `--countries` / `--languages` for regional apps), pack everything into one clean bundle, and upload/paste it into any web chat:
```bash
python3 scripts/collect_web.py --url "https://yourproduct.com" --out ./growth-projects/myapp/evidence/web_evidence.json
python3 scripts/collect_stores.py --android-id "com.your.app" --ios-id "123456789" --worldwide --out ./growth-projects/myapp/evidence/store_evidence.json
python3 scripts/pack_for_chat.py \
  --profile ./growth-projects/myapp/profile.yaml \
  --evidence-dir ./growth-projects/myapp/evidence \
  --mode audit \
  --out ./growth-projects/myapp/chat_bundle_audit.md
```

---

## Quick Usage (1 Prompt in Any AI Agent)

Once installed, open **Antigravity, Claude Code, Codex, or Cursor** and prompt:

> *"Use `organic-growth-audit` to audit `https://yourapp.com`, Android `com.your.app`, and iOS `123456789` — `market_scope: worldwide` (audit all Play Store & App Store translations), business model `b2c_mobile_app`, stage `lean_v4`."*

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

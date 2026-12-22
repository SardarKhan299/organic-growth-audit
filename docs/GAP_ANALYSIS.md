# Gap Analysis vs. Reference Plan (v4.1)

Baseline evaluated: `organic-growth-audit` `v1.2.0` (commit `1c0fe8f`, 22 Dec 2026) against FROY Hybrid Growth Execution Plan v4.1 (16 Dec 2026).

| Reference Section | Status in v1.2.0 | Where in Repo | Gaps to Close in v2.0.0 |
|---|---|---|---|
| **§0 Executive Summary & Core Rules** | Partly | `references/growth-governance.md`, `references/output_templates.md` | Linter did not block untagged growth numbers or stale dates; failed network probes still wrote `VERIFIED_CURRENT`. |
| **§1 Baseline & Discrepancy Register** | Partly | `scripts/collect_web.py`, `scripts/collect_stores.py`, `references/output_templates.md` | Missing automatic `LV-` board seeder (`make_board.py`), missing closure proof commands per flag, missing cross-surface consistency table, missing JS-rendered DOM check. |
| **§2 Binding Constraint & Strategy** | Partly | `references/archetypes.md` | Missing `game` and `content_community` archetypes; missing one-link profile inference (`resolve_app.py`); no side-by-side funnel measurement guidance. |
| **§3 Technical SEO** | Partly | `scripts/collect_web.py`, `references/platform_rules.json` | Homepage-only crawl (no sitemap crawl up to 30 URLs), no `robotparser` per-agent check, no bot-access check, no free PageSpeed Insights / CrUX check, no server/prerender starter guidance. |
| **§4 AI Answers (GEO/AEO)** | Partly | `references/platform_rules.json`, `references/output_templates.md` | Missing structured monthly benchmark run-sheet & summarizer (`benchmark_sheet.py`), missing entity_facts extraction and cross-surface comparison. |
| **§5 App Store & Google Play Listings** | Partly | `scripts/collect_stores.py`, `scripts/lint_deliverables.py`, `references/platform_rules.json` | US/CA/ES storefront localizations inaccurate; Apple keywords counted bytes instead of chars; CJK/Arabic repetition missed; Play `#1`/`Top`/`No Ads` missed; Apple public subtitle/IAP page not parsed; no keyword/competitor research (`collect_market.py`). |
| **§6 Operating Model** | Partly | `references/archetypes.md`, `references/output_templates.md` | Missing 4 named human roles, full item state machine (`IDEA`→`MEASURED`), version-bound founder approval, founder digest view, IANA timezone cadence (`references/operating_model.md`). |
| **§7 Execution Ladder & Gates** | Partly | `references/output_templates.md` | Missing explicit Gate 1 / Gate 2 / Gate 3 definitions, 4-week expansion gate (`references/gates.md`), calendar/holiday notes, dated Mermaid Gantt, and weekly loop (`ingest_metrics.py`). |
| **§8 Agent Prompts** | No (1 of 3) | `references/gatekeeper_checklist.md` only | Missing full generalized system prompts for Agent 1 (Audit & Evidence Mode A/B) and Agent 2 (Multilingual Draft); Gatekeeper check count inconsistent (`15` vs `17`). |
| **§9 Worked Examples** | No | — | Missing `ILLUSTRATIVE` worked Evidence, Items, and Experiments rows (`references/worked_examples.md`). |
| **§10 Build Triggers & Kill Criteria** | Partly | `references/growth-governance.md`, `references/archetypes.md` | Missing full build-triggers table ("why not now" / "build when") and v4.1's 5 automation kill criteria. |
| **§11 Sign-Off Checklist** | No | — | Missing formal sign-off checklist (`signoff.csv` and §11 template section). |
| **Appendix A — Brand Truth Skeleton** | Partly | `references/output_templates.md` | Missing explicit Brand Truth `v1` (Day 7) vs `v1.1` (Day 21) split and crawler-policy decision block. |
| **Appendix B — Platform Rules & Sources** | Partly | `references/platform_rules.json` | Rules lacked per-rule `source_url`, `verified_at`, `evidence_status`; unconfirmed screenshot-caption OCR mixed into rules instead of `hypotheses`; scripts hard-coded limits/terms instead of loading via `scripts/rules.py`. |

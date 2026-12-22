# Contributing & Rating This Skill

Thank you for testing **`organic-growth-audit`**!

## How to Rate & Share Feedback After Running an Audit

When you test this skill on your own product or client project, share a quick rating (1–5★) in GitHub Discussions/Issues or with your team using this template:

```markdown
- **LLM / Tool Used:** (e.g., Antigravity / Claude Code / Codex / Cursor / ChatGPT Web)
- **Archetype Tested:** (two_sided_marketplace | b2c_mobile_app | b2b_saas | local_service_ecommerce)
- **Deterministic Linter Result:** (PASS / FAIL)
- **Independent Gatekeeper Score:** (X.X / 10)
- **Usefulness Rating:** (1–5★)
- **Biggest Real Bug Caught:** (e.g., broken store link, missing canonical, app-ads.txt split, missing locale)
- **What Should Be Improved Next:** ...
```

## Rules for Pull Requests
1. Keep the skill **100% product-agnostic** — never commit real company/client URLs, credentials, or private reports inside this repo.
2. Any update to `references/platform_rules.json` MUST include `last_verified_date` (`YYYY-MM-DD`) and official `source_urls`.
3. Keep all scripts under `scripts/` strictly **Python 3 stdlib** (zero required `pip install` dependencies).
4. Verify before submitting:
   ```bash
   python3 -m py_compile scripts/*.py
   python3 scripts/lint_deliverables.py \
     --aso-json examples/sample_aso_draft.json \
     --plan examples/demo-app/SAMPLE_MASTER_GROWTH_PLAN.md
   ```

# Worked Board Examples (`ILLUSTRATIVE` — v4.1 §9)

> **Notice:** All rows below describe a fictional utility app (**PocketPulse**, `https://pocketpulse.example`, `com.pocketpulse.app`, iOS `999000111`). Every value is marked `ILLUSTRATIVE` — never copy these facts into any real product audit.

---

## 1. Worked `evidence.csv` Row (`ILLUSTRATIVE`)

| Field | Example Value |
|---|---|
| `evidence_id` | `EV-001` |
| `date_checked` | `2026-12-22` |
| `surface` | `Web` |
| `claim_or_metric` | `Homepage Apple App Store CTA destination` |
| `observed_value` | `Points to generic https://apps.apple.com/ (missing app ID and ct/pt attribution)` |
| `evidence_status` | `ILLUSTRATIVE` *(in a real run: `VERIFIED_CURRENT`)* |
| `source_url_or_file` | `evidence/web_evidence.json#homepage.generic_store_links` |
| `expires_on` | `2026-12-29` *(7 days for `VERIFIED_CURRENT`; 30 days for `VERIFIED_AT_DATE`)* |
| `owner` | `Web Engineer (Name TBD)` |

---

## 2. Worked `items.csv` Row (`ILLUSTRATIVE`)

| Field | Example Value |
|---|---|
| `item_id` | `ITM-004` |
| `version` | `v1` |
| `state` | `QA_PASSED` |
| `channel` | `Apple App Store` |
| `audience_side` | `Personal budgeters (B2C)` |
| `locale` | `en-US` |
| `title` | `en-US Subtitle & 100-Char Keyword Refresh (Cycle 1)` |
| `linked_lv_or_goal` | `LV-03 / Lift App Store Search impressions on budget-planner cluster` |
| `claim_ids` | `EV-002, BT-v1-04` |
| `native_reviewer` | `N/A (EN)` |
| `gatekeeper_verdict` | `PASSED (model-reviewed: 22 PASS, 0 WARN, 0 BLOCK)` |
| `approved_by_founder` | `PENDING (Founder Digest)` |
| `target_date` | `2026-12-29` |
| `publish_mode` | `manual` |
| `published_url` | `""` *(populated when moved to `PUBLISHED`)* |
| `evidence_status` | `ILLUSTRATIVE` |

---

## 3. Worked `experiments.csv` Row (`ILLUSTRATIVE`)

| Field | Example Value |
|---|---|
| `exp_id` | `EXP-001` |
| `hypothesis` | `Replacing generic Screenshot #1 with an expense-alert outcome caption lifts product-page-to-install conversion without hurting Day-7 activation (HYPOTHESIS).` |
| `variable` | `Google Play Screenshot #1 (Store Listing Experiment, 50/50 split)` |
| `surface_and_locale` | `Google Play — en-US` |
| `primary_metric` | `Activated users (completed first budget setup within 24h of install)` |
| `guardrail_metric` | `Day-7 uninstall rate and crash-free sessions` |
| `sample_window` | `14 days (minimum 400 store listing visitors per variant)` |
| `baseline_value` | `UNKNOWN (record from Play Console export before launch)` |
| `result` | `PENDING` |
| `decision` | `PENDING (SCALE | ITERATE | KILL | INCONCLUSIVE)` |
| `evidence_status` | `ILLUSTRATIVE` |

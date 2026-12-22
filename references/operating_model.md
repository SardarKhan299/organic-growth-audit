# Operating Model, Item Lifecycle, Build Triggers & Kill Criteria (v4.1 §6 & §10)

This operating model prevents over-building while guaranteeing every published asset is evidence-backed, version-bound, and human-approved.

---

## 1. Four Named Human Roles (Required Before Publishing)

Every project MUST assign a real named person (one person may hold multiple roles in `lean` stage, except native language review requires genuine native fluency):

| Role | Responsibilities | Required From |
|---|---|---|
| **1. Founder / Growth Owner** | Signs `BRAND_TRUTH.md` (v1 & v1.1), reviews the weekly Founder Digest (`<15` min), sets `APPROVED` on exact `(item_id, version)`, owns Day-30 / Day-60 kill decisions. | Day 1 |
| **2. Market / Community Operator** | Supply-side acquisition & local ground ops for `two_sided_marketplace`; community, creator, and customer-interview lead for other archetypes. Executes manual publishing. | Day 1 |
| **3. Native Reviewer (per non-English locale)** | Reviews every non-English store listing, web page, and post; advances items from `DRAFT_READY` to `LANG_APPROVED`. Machine translation is never publish-ready. | Before any non-English launch |
| **4. Privacy / Compliance Specialist** | Signs data-flow, SDK disclosure, Data Safety, Apple Privacy Label, and GDPR/age-rating wording in Brand Truth v1.1. | Before Gate 1 / Day 21 |

---

## 2. Item Lifecycle & Version-Bound Approval

Every deliverable tracked in `items.csv` follows a strict 8-state progression with 3 explicit exit states:

```text
IDEA -> BRIEF_APPROVED -> DRAFT_READY -> LANG_APPROVED -> QA_PASSED -> APPROVED -> PUBLISHED -> MEASURED

Exit states (from any pre-PUBLISHED state):
- HOLD             (paused by Founder; reason recorded)
- REJECTED         (closed; will not ship)
- NEEDS_VALIDATION (triggered automatically if a linked claim_id expires or evidence contradicts draft)
```

### Non-Negotiable State Transition Rules
1. **English-only items** may move directly from `DRAFT_READY` to Independent Gatekeeper review (`QA_PASSED`), noting `native_reviewer = N/A (EN)`. All non-English items MUST pass through `LANG_APPROVED` signed by the named Native Reviewer first.
2. **Only the Founder / Growth Owner** may set `APPROVED`, and approval is strictly bound to an exact `(item_id, version)` pair (recorded in `signoff.csv` and `items.csv`).
3. **Any edit after `QA_PASSED` or `APPROVED`** increments `version` (e.g., `v1` -> `v2`) and resets state to `DRAFT_READY` (requiring fresh Gatekeeper review + fresh Founder approval).
4. **Expired claim rule:** If any linked `claim_id` in `evidence.csv` passes its expiry date (`VERIFIED_CURRENT` >7d or `VERIFIED_AT_DATE` >30d), the item automatically moves to `NEEDS_VALIDATION` until re-verified.
5. **Publishing rule:** `PUBLISHED` requires recording the live `published_url` or platform `post_id` and timestamp. Manual publishing is mandatory until the automated publisher build trigger below is met.

---

## 3. Founder Digest View (`<15` Minutes / Week)

Create a single saved view over `items.csv`:
- **Filter:** `state == QA_PASSED`
- **Sort:** `target_date` ascending (earliest first)
- **Columns shown:** `item_id`, `version`, `channel`, `locale`, `audience_side`, `title`, `claim_ids`, `gatekeeper_verdict`, `target_date`, `approval_action`.
- The Founder reviews ONLY `QA_PASSED` items once per week and sets `APPROVED` (or `HOLD` / `REJECTED` with a 1-line note).

---

## 4. Weekly Cadence & Timezone Discipline

- **Team cadence timezone:** `{team_timezone}` (IANA identifier, e.g., `Asia/Karachi`, `Europe/Amsterdam`, `America/New_York`).
  - **Monday AM (`{team_timezone}`):** Run collectors (`collect_web.py`, `collect_stores.py`, `collect_market.py`), ingest console exports (`ingest_metrics.py`), run Agent 1 Mode B, produce `WEEKLY_BRIEF.md` (3–5 ranked actions).
  - **Tuesday:** Founder approves briefs (`BRIEF_APPROVED`); Agent 2 drafts (`DRAFT_READY`).
  - **Wednesday:** Native Reviewer approves non-English drafts (`LANG_APPROVED`); Agent 3 runs Independent Gatekeeper on a second model (`QA_PASSED`).
  - **Thursday:** Founder Digest sign-off (`APPROVED` with exact `item_id` + `version`).
  - **Friday / Scheduled Window:** Manual publishing (`PUBLISHED` with live URL/post ID); log active experiments.
  - **First Monday of Month:** Run Monthly AI-Answer Benchmark (`scripts/benchmark_sheet.py`).
- **Audience posting windows:** Always specified in each target audience's **IANA timezone** (`{audience_timezones}`). All initial posting windows MUST be labeled `HYPOTHESIS` and replaced with actual account/platform engagement data after **4 to 6 weeks**.

---

## 5. Build Triggers Table (When to Upgrade from `lean` to `scale`)

Do **NOT** build infrastructure prematurely. Unlock each component ONLY when its concrete trigger fires:

| Component | Why Not Now (`lean` default) | Build When (`scale` trigger) |
|---|---|---|
| **Analytics Agent** | Manual weekly CSV exports via `ingest_metrics.py` take `<10` min and avoid brittle API auth maintenance. | `>=3` active channels with `>1,000` weekly sessions/installs where manual CSV downloads exceed 45 min/week. |
| **Operations Agent** | 5 CSV/Notion tables + weekly brief cover `<=30` items/week cleanly. | Sustained `>30` approved items/week across `>=3` locales for 4 consecutive weeks. |
| **Support / Review-Reply Agent** | Early review volume (`<20`/week) is highest-leverage founder learning — never outsource early user signal. | `>50` public store reviews or support tickets per week with stable FAQ taxonomy. |
| **Git Repository & Strict JSON Schemas** | Adds PR overhead when one founder approves `<10` items/week. | `>=3` contributors authoring drafts concurrently or CI compliance audit required. |
| **Automated API Publisher** | High brand/policy risk before tone, claims, and approval flow are battle-tested. | `>30` approved items/week AND 4 consecutive zero-incident manual weeks AND idempotent dry-run + `(item_id, version)` hash check + instant kill switch tested. |
| **Multi-Agent Orchestrator** | Linear Monday->Thursday loop is easy to inspect and debug manually. | Weekly manual handoffs between Agent 1/2/3 exceed 2 hours/week of pure copy-paste coordination. |
| **Automated Performance Tracker** | Weekly `ingest_metrics.py` WoW diff is sufficient while sample sizes are small. | Running `>=4` concurrent store/web experiments requiring automated cohort joins. |

---

## 6. Five Automation Kill Criteria (v4.1 §10 — Mandatory)

Stop or pause the automated/AI growth workflow immediately if **ANY** of these five conditions occurs:

1. **Stale Evidence (`14+` days):** `evidence.csv` has not been updated with fresh verified observations for `14` or more days.
2. **Rubber-Stamp Gatekeeper:** Agent 3 (Independent Gatekeeper) passes `100%` of drafts without catching real warnings/blocks across `2+` consecutive cycles (indicates prompt drift or same-session bias).
3. **Founder Rewriting Drafts:** The Founder / Growth Owner has to substantially rewrite `>30%` of `QA_PASSED` drafts (indicates broken `BRAND_TRUTH.md` or Agent 2 prompt alignment).
4. **Checking Slower Than Writing:** Reviewing, fixing, and verifying AI drafts takes longer than a human writing them directly from scratch.
5. **Zero Movement on Binding Constraint:** The archetype's binding-constraint metric (North Star / activation metric, not vanity impressions) has not moved after 60 days of executed, verified changes.

# Execution Gates & Market Expansion Policy (v4.1 §7)

Growth work is strictly gated so acquisition never pours traffic into broken funnels, unverified claims, or empty supply.

---

## Gate 1 — Truth & Technical Foundation (Target: Day 14 | Hard Latest: Day 21)

**Purpose:** Eliminate storefront/web leakage, policy violations, and contradictory claims before creating ongoing campaigns.

**Exit Criteria (ALL required):**
1. Every `P0` technical and cross-surface truth row (`LV-*` in `discrepancies.csv`) is **CLOSED** with recorded proof command / screenshot — or **explicitly accepted in writing** by the Founder with a documented risk note.
2. `BRAND_TRUTH.md` **v1** signed by Day 7; **v1.1** signed by Day 21 (including Privacy/Compliance specialist sign-off on Data Safety / Apple Privacy Labels).
3. Core web pages crawlable by `Googlebot`, `Bingbot`, and approved AI search crawlers; store CTAs carry real app IDs and attribution parameters (`UTM` / `ct` & `pt`).
4. Named human owners assigned for all 4 roles in `references/operating_model.md` (with Native Reviewer named for every non-English launch locale).

---

## Gate 2 — Measurable Activation & Attribution (Target: Day 30)

**Purpose:** Prove that new visitors and store users can be measured all the way to real product value before spending effort on broad promotion.

> **HARD RULE:** **Nothing promotional before Gate 2.** No outbound social campaigns, paid boosts, PR pushes, or promotional blasts until Gate 2 is verified closed.

**Exit Criteria (ALL required):**
1. **Archetype Activation Measurable End-to-End:**
   - `two_sided_marketplace`: Demand-side visitors reliably see available, verified supply in the launch zone, and supply/demand funnels are tracked separately.
   - `b2c_mobile_app`: Core activation event (first aha-moment) is instrumented and tied to install cohort.
   - `b2b_saas`: Signup-to-activation event is tracked end-to-end per landing page and traffic source.
   - `local_service_ecommerce`: Bookings or completed orders are attributable to channel and page.
   - `game`: Tutorial / first-session completion (`level_1_complete`) is tracked with store attribution.
   - `content_community`: First core engagement action (reply, save, follow, or lesson completion) is tracked with attribution.
2. **Traffic Sources Attributable:** Store links carry `referrer` UTM (Google Play) and `ct`/`pt` campaign tokens (Apple App Store); Search Console, Bing Webmaster Tools, and store console exports (`ingest_metrics.py`) are live.
3. **Zero Critical Safety / Trust Blockers Open:** No unresolved P0 privacy, safety, or billing-parity discrepancies remain.

---

## Gate 3 — Proven Repeat Use & Operational Capacity (Target: Day 60)

**Purpose:** Confirm organic growth is compounding on real retention and operational readiness before scaling channels or geographies.

**Exit Criteria (ALL required):**
1. Activation and completion metrics are verified trustworthy (no broken attribution or noisy spikes).
2. Repeat usage / retention supports higher acquisition volume without leaking users (meets archetype Day-60 threshold in `references/archetypes.md`).
3. Support, moderation, or trust-and-safety capacity is verified for 2x–3x current weekly volume.
4. None of the **5 automation kill criteria** in `references/operating_model.md` has tripped.

---

## 4-Week Consecutive Market / City Expansion Gate (v4.1 §7.3)

Never launch a second city, country, or new store locale on intuition alone. Expand to a new market ONLY when **ALL** of the following hold for **four consecutive weeks** in the current launch market:

1. **Core Metric Stability:** Weekly North Star / activation metric meets or exceeds target across 4 consecutive weeks (for marketplaces: reliable weekly supply fulfillment in the launch zone without manual emergency patching).
2. **Evidence of Target-Market Demand:** Market data (`collect_market.py`, Search Console, or console acquisition exports) shows verified demand in the candidate market (our terms rank or are searched there, OR direct competitors are actively localized there).
3. **Operational Readiness:** A named Native Reviewer (if new language) and local/community operator are assigned in `signoff.csv` before any translated listing or city page goes live.
4. **Zero Open P0s:** No P0 technical, store policy, or trust-and-safety discrepancies remain open in the primary market.

*(Any candidate locale lacking demand evidence or a named native reviewer MUST be listed under **"Later — Evidence Needed"** with the exact proof required to unlock it.)*

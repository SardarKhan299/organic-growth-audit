# Business-Model Archetypes & Stage-Adaptive Scaling

Load ONLY the archetype matching `business_model` in the project's `profile.yaml` and the operating tier matching `stage`. Never give generic copy-paste advice across different business models.

---

## 1. Business-Model Strategy Modules

### A. `two_sided_marketplace` (e.g., local meetup, booking, peer-to-peer, services)
- **True Binding Constraint:** Hyper-local supply density in a narrow geography and time window (cold-start failure happens when demand arrives to an empty supply side).
- **North Star Metric:** Completed, verified successful transactions/meetups per active geography per week.
- **Channel & Execution Priority:**
  1. Fix storefront/web leakage & trust mismatches (broken store CTAs, privacy/billing parity, local language availability).
  2. Supply-first acquisition & local ground operations in **1 narrow launch zone** (never spread thin across multiple cities until liquidity threshold is met).
  3. Dual-intent ASO (Custom Product Pages / Store Listings segmented by Supply-side vs Demand-side intents).
  4. Local city/neighborhood SEO + GEO entity authority (Answer-First pages answering "how it works", safety/verification, local rules).
- **Anti-Pattern to Block:** Scaling broad top-of-funnel ads or multi-city SEO before 1 launch zone has reliable weekly supply fulfillment.

### B. `b2c_mobile_app` (e.g., personal finance, utility, fitness, habit, productivity)
- **True Binding Constraint:** High-intent store discovery + Store Listing conversion rate + Day-7 activation/retention habit.
- **North Star Metric:** Weekly Active Retained Users (or Trial-to-Paid Conversions per weekly install cohort).
- **Channel & Execution Priority:**
  1. Dual-Store ASO keyword architecture across Tier-1 & target locales (Title/Subtitle/Keywords + benefit-led screenshots).
  2. Neutral, delayed `in_app_review` after a verified aha-moment (strictly no pre-prompt review gating) to break out of `<20` review cold start.
  3. Pain-point web utility pages (free calculators, checklists, comparison pages) driving deep-linked mobile installs via App Links / Universal Links.
  4. Short-form organic video distribution (Reels, TikTok, Shorts) with original audio, high 3-second retention hooks, and zero-throttle link placement (bio/pinned comment/landing page).

### C. `b2b_saas` (including `micro_saas`, compliance tools, developer tools)
- **True Binding Constraint:** Qualified buyer trust, urgency around a concrete regulatory/ROI pain, and clear demo/signup conversion.
- **North Star Metric:** Qualified Waitlist / Free-Tool Signups → Active Paying Teams per month.
- **Channel & Execution Priority:**
  1. High-intent Bottom-of-Funnel SEO + GEO (regulatory guides, template libraries, "vs" comparisons, interactive self-assessment/ROI tools).
  2. Founder-led authority & community distribution (LinkedIn, niche Reddit/forums, local industry associations — value-first, zero spam).
  3. Structured entity clarity (`SoftwareApplication`, `Organization`, authoritative citations, transparent pricing & compliance/GDPR trust pages).
  4. Lead magnet → segmented email nurture → direct conversion.

### D. `local_service_ecommerce` (local businesses, clinics, D2C brands)
- **True Binding Constraint:** Local Map Pack / high-intent product SERP visibility, social proof velocity, and checkout/booking friction.
- **North Star Metric:** Attributed Qualified Bookings or Profitable Organic Orders per week.
- **Channel & Execution Priority:**
  1. Google Business Profile (local) or clean faceted Category/Product architecture (`Product` / `LocalBusiness` schema, real reviews, fast mobile CWV).
  2. High-intent transactional & comparison landing pages (avoiding thin duplicate doorway pages).
  3. Post-purchase neutral review collection + UGC/photo proof + local citations.

---

## 2. Stage-Adaptive Operations Mode (Prevent Over-Building)

Select the operating blueprint strictly by `stage` and weekly publishing volume:

| Stage | Trigger | Operating Blueprint |
|---|---|---|
| **`lean_v4` (Default for Pre-Launch / Seed / `<1k` users or `<=30` items/week)** | Early-stage product, 0–500 active users, solo founder or small team. | **3 bounded roles:** (1) Evidence & Intel Collector, (2) EN/Local Drafter, (3) Independent Gatekeeper (separate chat/model). **4 Notion/Airtable tables** (`Evidence`, `Discrepancies`, `Items`, `Experiments`). **Manual publishing** after founder approval. Weekly `<15` min founder digest. |
| **`scale_v3` (Unlock ONLY after `>1k` active users OR `>30` approved items/week)** | Proven product-market fit, steady weekly publishing cadence across multiple channels. | Upgrade to Git-enforced JSON schemas, automated weekly analytics/attribution ingestion, and idempotent official-API publisher strictly gated behind `approval_status == APPROVED`, immutable `content_hash`, dry-run test pass, and instant kill switch. |

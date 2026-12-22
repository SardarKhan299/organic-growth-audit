# Business-Model Archetypes & Stage-Adaptive Scaling

Load **ONLY** the archetype matching `business_model` in `profile.yaml` and the operating tier matching `stage` (`lean` or `scale`). Never apply generic copy-paste advice across different business models.

---

## 1. Business-Model Strategy Modules

### A. `two_sided_marketplace` (e.g., local meetup, booking, peer-to-peer, services)
- **True Binding Constraint:** Hyper-local supply density in a narrow geography and time window (cold-start failure occurs when demand arrives to empty supply).
- **North Star Metric:** Completed, verified successful transactions per active geography per week.
- **Activation Gate (Gate 2):** Demand-side users reliably see available, verified supply in the launch zone end to end.
- **Channel & Execution Priority:**
  1. Close P0 storefront/web leakage & trust mismatches (broken store CTAs, privacy/billing parity, local language availability).
  2. Supply-first acquisition & local ground operations in **1 narrow launch zone** (never expand until the 4-week expansion gate in `references/gates.md` holds).
  3. Dual-intent ASO: Custom Product Pages (Apple) and Custom Store Listings (Google Play) segmented by Supply-side vs Demand-side intents with attribution links.
  4. Local city/neighborhood SEO + GEO entity authority (40–60 word direct answers on how it works, safety/verification, local rules).
- **Day-30 / Day-60 Growth Kill Criteria:**
  - **Day 30:** If active supply in the launch zone has not reached minimum liquidity for reliable matching, pause all demand-side promotion and double down on supply operations.
  - **Day 60:** If completed weekly transactions have not grown week-over-week across 3 consecutive weeks, pivot acquisition channel or supply incentive before expanding geographies.

### B. `b2c_mobile_app` (e.g., personal finance, utility, fitness, habit, productivity)
- **True Binding Constraint:** High-intent store discovery + Store Listing conversion rate + Day-7 activation/retention habit.
- **North Star Metric:** Weekly Active Retained Users (or Trial-to-Paid Conversions per weekly install cohort).
- **Activation Gate (Gate 2):** Core activation event is tracked end to end with source attribution.
- **Channel & Execution Priority:**
  1. Dual-Store ASO keyword architecture grounded in live market data (`collect_market.py`) + benefit-led screenshots & CPPs/CSLs per intent.
  2. Neutral, delayed native in-app review after a verified value milestone (strictly zero pre-prompt review gating).
  3. Pain-point web utility pages (free calculators, checklists, comparison pages) deep-linked via Universal Links / App Links with UTMs.
  4. Consistent weekly metadata/creative experiments judged on **activated users**, not raw installs.
- **Day-30 / Day-60 Growth Kill Criteria:**
  - **Day 30:** If store product-page-to-install conversion or Day-1 activation sits flat after 2 listing iterations, fix onboarding/value proposition before scaling traffic.
  - **Day 60:** If Day-7 retention or activated-user cost shows zero lift across 4 weekly cycles, kill underperforming channels and re-focus on the top converting intent cluster.

### C. `b2b_saas` (including `micro_saas`, compliance tools, developer tools)
- **True Binding Constraint:** Qualified buyer trust, urgency around a concrete regulatory/ROI pain, and clear signup-to-activation conversion.
- **North Star Metric:** Qualified Signups / Free-Tool Users → Active Paying Teams per month.
- **Activation Gate (Gate 2):** Signup-to-activation event is tracked end to end with attributable traffic sources.
- **Channel & Execution Priority:**
  1. High-intent Bottom-of-Funnel SEO + GEO (regulatory guides, templates, honest `"vs"` comparisons, interactive ROI/self-assessment tools opening with 40–60 word direct answers).
  2. Founder-led authority & community distribution by named people with disclosed affiliation (zero astroturfing).
  3. Cross-surface entity clarity (`SoftwareApplication`, `Organization`, transparent pricing, security/GDPR trust pages).
  4. Lead magnet → segmented email nurture → self-serve trial or booked demo.
- **Day-30 / Day-60 Growth Kill Criteria:**
  - **Day 30:** If qualified signups from BoFu pages are zero after indexation is verified, revise ICP pain framing and comparison positioning.
  - **Day 60:** If trial-to-active-team conversion fails to improve after onboarding and trust-page updates, halt content volume expansion and interview churned signups.

### D. `local_service_ecommerce` (local businesses, clinics, D2C brands)
- **True Binding Constraint:** Local Map Pack / high-intent product SERP visibility, social proof velocity, and checkout/booking friction.
- **North Star Metric:** Attributed Qualified Bookings or Profitable Organic Orders per week.
- **Activation Gate (Gate 2):** Bookings or orders are end-to-end attributable to channel and landing page.
- **Channel & Execution Priority:**
  1. Google Business Profile (local) or clean Category/Product architecture (`Product` / `LocalBusiness` schema, real reviews, fast mobile CWV).
  2. High-intent transactional & service-area landing pages (no thin doorway pages).
  3. Post-purchase neutral review collection + real photo proof + consistent NAP/local citations.
- **Day-30 / Day-60 Growth Kill Criteria:**
  - **Day 30:** If attributed bookings/orders do not register cleanly in analytics, freeze campaign spend until tracking closes.
  - **Day 60:** If organic bookings/orders fail to exceed baseline after local SEO and review-velocity execution, audit pricing/offer competitiveness before adding new pages.

### E. `game` (mobile casual, puzzle, mid-core, multiplayer games)
- **True Binding Constraint:** Store conversion rate (icon, trailer, first 3 screenshots), Day-1/Day-7 retention, and organic chart/genre keyword visibility.
- **North Star Metric:** Day-7 Retained Players (and IAP/Ad ARPDAU per weekly organic install cohort).
- **Activation Gate (Gate 2):** Tutorial completion (`level_1_complete` or equivalent) and store attribution are tracked end to end.
- **Channel & Execution Priority:**
  1. Visual-first ASO: Apple Product Page Optimization & Google Play Store Listing Experiments testing icon, promo video, and gameplay-first screenshots one variable at a time.
  2. Apple In-App Events & Google Play Promotional Content tied to real dated seasons, tournaments, or updates.
  3. Genre & mechanic keyword clustering via `collect_market.py` + localized listings only where market data proves demand and a native reviewer is assigned.
  4. Community loops (Discord, YouTube/TikTok gameplay clips by named creators with disclosed affiliation).
- **Day-30 / Day-60 Growth Kill Criteria:**
  - **Day 30:** If Day-1 retention or tutorial completion is below genre viability, fix core game loop/FTUE before expanding acquisition.
  - **Day 60:** If store conversion experiments fail to lift organic installs after 3 sequential tests, rework visual positioning and genre framing.

### F. `content_community` (media apps, creator networks, forums, learning communities)
- **True Binding Constraint:** Repeat weekly engagement (returning readers/contributors), original indexable answers, and member-generated retention loops.
- **North Star Metric:** Weekly Active Contributors / Returning Engaged Members per week.
- **Activation Gate (Gate 2):** First core engagement action (save, reply, follow, or complete lesson) is tracked with channel attribution.
- **Channel & Execution Priority:**
  1. Indexable, SSR-rendered canonical question/topic pages opening with concise direct answers and clean internal linking (blocking low-value thin/search-parameter pages from crawl).
  2. Entity & author credibility (`Person`, `Organization`, transparent editorial policy) to win AI answer citations and shortlist mentions.
  3. Neutral in-app review prompts after repeat consumption streaks + newsletter/RSS/push re-engagement loops.
  4. Value-first cross-community participation by named editors/founders with disclosed affiliation.
- **Day-30 / Day-60 Growth Kill Criteria:**
  - **Day 30:** If newly published topic pages fail to index or attract organic impressions in Search Console, fix technical crawlability and query alignment.
  - **Day 60:** If returning weekly readers/members fail to grow despite impression gains, prioritize retention hooks and content depth over publishing volume.

---

## 2. Stage-Adaptive Operations Mode (Prevent Over-Building)

Select the operating tier strictly by `stage` and weekly publishing volume (`lean_v4` and `scale_v3` are accepted as legacy aliases for `lean` and `scale`):

| Stage | Trigger | Operating Blueprint |
|---|---|---|
| **`lean`** *(legacy alias: `lean_v4`)* | Pre-launch / Seed / `<1k` active users OR `<=30` approved items/week. | **4 named human roles** (see `references/operating_model.md`), **3 bounded agent prompts** (`Agent 1` Evidence/Intel, `Agent 2` Draft, `Agent 3` Independent Gatekeeper), **5 board CSVs/tables** (`Evidence`, `Discrepancies`, `Items`, `Experiments`, `Sign-off`), **manual publishing** after version-bound founder approval, `<15` min weekly founder digest. |
| **`scale`** *(legacy alias: `scale_v3`)* | Unlock ONLY when build triggers in `references/operating_model.md` fire (`>1k` active users OR `>30` approved items/week AND 4+ consecutive clean manual weeks). | Add Git-enforced schemas, automated console analytics ingestion, and idempotent official-API publisher strictly gated behind `state == APPROVED`, exact `(item_id, version)`, dry-run test pass, and instant kill switch. |

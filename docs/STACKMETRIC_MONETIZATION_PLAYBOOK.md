# StackMetric Monetization & Growth Playbook

> **Channel:** StackMetric (`UC4mvKqaT4zpBtmlJXZLtyTA`, configured handle `@stackmetric` in `channels.json` / `CHANNEL_BRANDING_COPY_PASTE.md`; note `@stackmetric365` mismatch in `reels_pipeline/reel_configs.py`)
> **Niche:** Visual Tech Systems, AI Infrastructure & Fintech Unit Economics (US + India Dual-Geo)
> **Last Verified:** 2026-12-20 (grounded directly in local logs, rendered media probes, PeakCut credential state, and installed YouTube skills under `.agents/skills/`)

---

## Executive Snapshot & Grounded Current State

### 1. Credential & Telemetry State (Read-Only Verification — 2026-12-20)
Live YouTube Data API / YouTube Analytics API metrics (**subscriber count, 90-day Shorts views, 12-month public watch hours, CTR, AVD, and Viewed-vs-Swiped-Away**) are **currently unobserved** because both local OAuth tokens are expired/revoked:

| Credential Store | File Inspected | Current Status | Observed Detail |
| :--- | :--- | :--- | :--- |
| **PeakCut Account Store** | `C:\Users\MEET\Downloads\peakcut\data\users\u_local\accounts\accounts.json` (`yt_UC4mvKqaT4zpBtmlJXZLtyTA`) + `apps.json` | **EXPIRED / REVOKED** | `refresh_token` and Google `id`/`secret` exist, but `Credentials.refresh()` fails with `RefreshError: ('invalid_grant: Token has been expired or revoked.')`. |
| **StackMetric Studio Token** | `C:\Users\MEET\Downloads\stackmetric-antigravity-yt\stackmetric-antigravity-yt\token.json` | **EXPIRED / REVOKED** | Token expired `2026-12-11 11:03:20`; `Credentials.refresh()` also fails with `RefreshError: ('invalid_grant: Token has been expired or revoked.')` (consistent with Google Cloud OAuth Testing-mode 7-day token expiry). |

> **Rule of Precision:** No subscriber counts, view counts, or watch-hour totals are estimated or fabricated in this playbook. Every roadmap milestone below uses verified YouTube Partner Program (YPP) rules and niche benchmarks from `.agents/skills/claude-youtube/` paired with StackMetric's directly observed production inventory.

### 2. Observed Production & Upload Inventory
- **Daily Shorts Pipeline (`reels_pipeline/upload_log.json`):** **21 YouTube Shorts** uploaded/scheduled across 3 weekly batches (`2026-11-30T13:30:00Z` through `2026-12-20T13:30:00Z`, daily 19:00 IST), matching 21 rendered `1080x1920` MP4s in `reels_pipeline/output/`:
  - *Batch 1 (Nov 30–Dec 6):* `rupee_fall` (`1Yj3XheTeb0`), `razorpay_ipo` (`HAYmqVud0FQ`), `rbi_card_rules` (`_oPrviBO5vM`), `fpi_record_inflow` (`FYFvduKjqwQ`), `ai_jobs_india` (`v6C3Di0COIM`), `us_tariff_india` (`x5X4Qd_TlN0`), `35bn_ipo_unlock` (`YyzeuKGVLy0`).
  - *Batch 2 (Dec 7–Dec 13):* `20261207_rbi_rate_hike` (`LNMx8C8qB60`), `20261207_rbi_ai_rules` (`6R-9N-dFgtQ`), `20261207_nvidia_sec_delay` (`AzWVG8r4FeA`), `20261207_openai_revenue_miss` (`isTWxFPo_jU`), `20261207_quantum_warning` (`e62CfUrYIA8`), `20261207_gemini_api_reset` (`eiZuruPetGA`), `20261207_upi_aa_shift` (`nWu3u41gs9Y`).
  - *Batch 3 (Dec 14–Dec 20):* `20261214_broadcom_ai_boom` (`MC3FQqME-l8`), `20261214_rbi_kill_switch` (`TOfiQ2EtT3Y`), `20261214_sensex_fed_selloff` (`esvl67Ue6KY`), `20261214_uk_meta_ai_probe` (`3vKetROllSs`), `20261214_eu_cloud_gatekeepers` (`z0-u27P_kU4`), `20261214_white_house_ai_dec31` (`_FBRhOJYgLo`), `20261214_apple_gemini_ai_deal` (`wTZpyfpvhxM`).
- **StackMetric Remotion Studio (`stackmetric-antigravity-yt/episodes/batch_upload_summary.json`):** **5 additional confirmed YouTube URLs** scheduled `2026-12-01` to `2026-12-09` (`14:00:00Z`) — 2 `16:9` episodes (`ep01_long_cloudflare_ddos_edge` `Mtppxd5N82k` and `ep02_long_stripe_idempotency_1t` `4H49Glrnk4M`) and 3 Shorts (`LZmCrUUzJJI`, `YAM2ahAK6_A`, `FMH08nCtj9I`) — plus 10 entries with `"video_url": "UNKNOWN"`. **Total confirmed YouTube uploads across logs: 26.**
- **Critical Watch-Hour & Mid-Roll Bottleneck (`ffprobe` on `episodes/*_long*/out_long_mastered.mp4`):** Although `production_schedule.json` listed `duration_target_sec: 540–660`, all 6 rendered `16:9` episodes are actually **41.1s–59.2s**:
  - `ep01_long_cloudflare_ddos_edge` (`Mtppxd5N82k`): `50.6s`
  - `ep02_long_stripe_idempotency_1t` (`4H49Glrnk4M`): `41.1s`
  - `ep02_upi_architecture_long`: `59.2s`
  - `ep03_long_discord_scylladb_trillions`: `42.7s`
  - `ep04_long_npu_vs_cloud_gpu_economics`: `42.8s`
  - `ep05_long_upi_15b_settlement_scale`: `41.5s`
  - **Consequence:** StackMetric currently has **zero true >8-minute long-form videos** on YouTube, which blocks meaningful watch-hour accumulation and prevents >8-minute mid-roll ad placement (which roughly doubles Long-Form RPM).
- **Audio / Music Pool Advantage (`reels_pipeline/6_assemble.py`):** `make_bgm()` synthesizes an original procedural ambient synth pad in NumPy with **0 licensed music tracks**. Under YouTube's Shorts revenue-pool rules (`shorts-playbook.md`), **0 music tracks = 100% of the creator's 45% Shorts pool allocation** (vs. 50% with 1 licensed track or 33% with 2 tracks) and zero Content ID risk.
- **Instagram Cross-Posting Backlog (`reels_pipeline/instagram_log.json`):** **10 Reels** posted on `2026-12-05` to `@deadpoolwolverine7282026` (`ig_17841410092986006`); **11 Shorts** from Nov 30–Dec 20 remain pending Instagram upload (`8_post_instagram.py --all-pending`).

---

## Part 1: YPP Roadmap — Shorts (10M/90d) vs. Long-Form (4,000 Watch Hrs) + 500-Sub Fan Funding

Per `.agents/skills/claude-youtube/references/monetization-guide.md`, YouTube Partner Program (YPP) monetization has two distinct thresholds (plus 2FA, zero active strikes, linked AdSense, and ~1 month review):

| YPP Tier | Subscriber Gate | Upload Gate | Attention Gate (Either/Or) | Unlocked Native Features |
| :--- | :--- | :--- | :--- | :--- |
| **Expanded Tier (Fan Funding)** | **500 subs** | 3 public uploads / 90d *(already satisfied: 26 confirmed)* | **3,000 watch hrs (12 mo)** **OR** **3M Shorts views (90d)** | Channel Memberships (70/30 split, $0.99–$499.99, up to 25 tiers), Super Chat / Super Thanks / Stickers (70/30 split; Super Thanks works on Shorts), Shopping |
| **Full Tier (AdSense + Premium)** | **1,000 subs** | Active channel standing | **4,000 watch hrs (12 mo)** **OR** **10M Shorts views (90d)** | Watch-page AdSense, Shorts Ad Pool (45% creator share), YouTube Premium (~55% creator share; 15–30% of revenue on Premium-leaning tech channels) |

### Strategic Path Analysis for StackMetric

1. **Do NOT rely on Shorts AdSense as the primary revenue goal — use Shorts for Subscriber & Funnel Velocity:**
   - **Shorts RPM Reality:** Typical Shorts RPM is `$0.01–$0.07` per 1K views, rising up to `$0.05–$0.30` in Finance (`$50–$300` per 1M views). Even hitting 10M Shorts views in 90 days would yield only ~$500–$3,000 total pool payout *after* Full YPP approval, and Shorts lose algorithmic push after ~28–30 days (Sept 2025 freshness decay).
   - **View Inflation Caveat (March 2025):** YouTube counts any playback/loop as a Shorts view (~30% higher raw totals), but monetization distributes on **`engagedViews`** (retained attention). Always track `engagedViews`, **Viewed vs. Swiped Away** (target **75%+**; `<60%` = broken hook), and **Completion / Loop Rate** (target **70%+** for aggressive promotion).
2. **Make 4,000 Public Watch Hours (True >8-Minute Long-Form) the Full-YPP & High-RPM Engine:**
   - **Watch-Hour Math:** StackMetric's current ~45s `16:9` episodes generate only ~`12.5` watch hours per 1,000 views (requiring ~320,000 views for 4,000 hours). By contrast, a **10-minute (`600s`) Long-Form video** achieving a healthy **50% AVD** (5 min watched) yields **83.3 watch hours per 1,000 views** — meaning **48,000 total views** across a 6–8 video evergreen library reaches 4,000 watch hours (and **36,000 views** reaches 3,000 hours for the 500-sub Expanded Tier).
   - **RPM Multiplier:** US Personal Finance (`$20–$40+` RPM), Business (`$15–$30` RPM), and Tech/Software (`$15–$25` RPM) pay **100x–500x more per 1K views** than Shorts, and crossing **8 minutes** enables **mid-roll ads**, which roughly **doubles** Long-Form RPM (`analytics-guide.md`).
3. **3-Phase YPP Activation Sequence (Once OAuth Telemetry Is Restored):**
   - **Phase A — Baseline Audit & 500-Sub Push (Weeks 1–4):** Restore OAuth, pull `engagedViews`, `Viewed vs Swiped Away`, and `subscribersGained` for the 26 uploaded videos into `stackmetric-antigravity-yt/episodes/channel_learnings.md`. Cut/replace any Short opening with `<60%` Viewed-vs-Swiped-Away. Use daily Shorts to drive the **500-sub** gate while launching **1 true 8–12 min Long-Form anchor per week** (4 videos/month).
   - **Phase B — Expanded YPP Fan Funding at 500 Subs + 3,000 Watch Hrs / 3M Shorts Views:**
     - Enable **Super Thanks** immediately on all Shorts and Long-Form videos (0 friction, 70/30 split, $1–$500 range, $2K/user/week cap).
     - Launch **2–3 clean Channel Membership tiers** (avoid paywalling core videos shown to non-members):
       - *Tier 1 ($2.99/mo):* Early access to architecture diagrams & weekly topic poll voting.
       - *Tier 2 ($9.99/mo):* Full high-res SVG/PDF system tear-sheets, unit-economics spreadsheets, and monthly Q&A post.
   - **Phase C — Full YPP at 1,000 Subs + 4,000 Watch Hrs (or 10M Shorts Views):**
     - Enable Watch-Page Pre/Mid/Post-roll ads on >8-min episodes + Shorts Pool ads (retaining 100% creator pool share via procedural BGM).
     - **July 2025 "Inauthentic Content" Compliance Guardrail:** YouTube actively demonetizes mass-produced/templated channels. Protect StackMetric by keeping bespoke data visualizations varied per beat (`kpi_hero`, `bar_chart`, `line_trend`, `flow_diagram`, `split_compare`), writing sharp original engineering analysis (`SOUL.md`), avoiding repetitive boilerplate scripts, and enabling YouTube's synthetic/altered media disclosure where required.

---

## Part 2: High-RPM US + India Fintech/AI Pillar Cadence & Shorts-to-Long-Form Bridge Funnel

### 1. Geographic RPM Reality & Q4→Q1 Seasonality
From `monetization-guide.md` and `analytics-guide.md`:
- **US vs. India RPM Gap:** US Finance RPM is **$15–$25+** (Personal Finance **$20–$40+**, Tech/Software **$15–$25**) vs. India Finance RPM at **$0.50–$1.50**. US viewers are **5–8x more valuable** than SE Asian viewers for ad revenue.
- **Seasonal Window (Dec 20 → Jan):** **Q4 (Oct–Dec)** delivers **30–60% higher CPMs**, whereas **January** has the **cheapest CPMs of the year**. Therefore, the **Dec 21–27** window should prioritize **subscriber capture, email lead-magnet opt-ins, and high-intent US/India bridge clicks** rather than chasing raw short-term ad yield, then use January to stack >8-minute evergreen US-tilted Long-Form assets before Q1/Q2 brand budgets reset.

### 2. Dual-Geo Pillar Strategy (60% US/Global Tier-1 Tech Economics / 40% India High-Velocity Fintech)
A 100% India-news Shorts channel risks locking the algorithm into `$0.50–$1.50` RPM traffic; a 100% niche US systems channel grows slower early on. StackMetric should run a deliberate **Dual-Geo Engine** (`yt-content-planner` + `yt-plan` sustainable 12-week cadence):

| Weekly Slot | Format | Geo / RPM Target | Core Pillars | Primary Job |
| :--- | :--- | :--- | :--- | :--- |
| **Mon–Wed, Sat–Sun (4–5 Shorts)** | 9:16 Short (35–55s, zero licensed music) | **US / Global Tier-1** (`$15–$40+` Long-Form halo) | AI Infrastructure Economics, Custom Silicon, Cloud/API Pricing, DevTools Stack | Attract Tier-1 engineers, founders, and high-ticket B2B/SaaS sponsors |
| **Thu–Fri (2 Shorts)** | 9:16 Short (35–55s, zero licensed music) | **India Fintech / Macro** (High share & sub velocity) | RBI Policy/Compliance, UPI/NPCI Rails, Indian Banks, AI Data Center Capex | Fast subscriber velocity, comment debate, Indian brokerage/fintech affiliate clicks |
| **Sunday Anchor (1 Video/wk)** | **16:9 Long-Form (8–12 min, chapters from `0:00`)** | **US + Global English** (with India fintech case studies) | *Hidden Architecture* & *Tech Economics* deep dives | **4,000 watch-hour engine**, >8-min mid-rolls, high-trust sponsor/lead-magnet conversion |
| **Tue & Fri (2 Posts/wk)** | **YouTube Community Tab** (Polls / Chart Teasers) | All subscribers | Next-week topic vote or stat quiz | Bridges Shorts audience (~10% overlap) into Long-Form anchor |

### 3. Shorts-to-Long-Form Bridge Funnel
Per `shorts-playbook.md`, channels pairing Shorts + Long-Form grow **40–60% faster**, but Shorts and Long-Form have only **~10% natural audience overlap** and **<1% passive conversion** from YouTube's "Related video" link alone. StackMetric must run an active **4-point bridge**:

1. **YouTube Studio "Related Video" Pairing (Mandatory on Every Short):**
   - Attach the topically closest Long-Form video to every Short (currently `Mtppxd5N82k` for Cloudflare/Infra Shorts and `4H49Glrnk4M` for Stripe/Payments/Fintech Shorts; swap to new 8–12 min anchors as each ships).
2. **Tight Beat-6 Loop + Non-Intrusive Bridge Cue:**
   - Do NOT insert a slow "go watch my long video" outro that kills the >70% Short completion rate (`yt-hook-scripter` + `shorts-playbook.md`). Keep the final spoken line tight and loopable, and let on-screen micro-text / badge + the pinned comment carry the deep-dive handoff.
3. **First-150-Character Description Bridge (`yt-description-writer` & `seo-playbook.md`):**
   - Only the first **125–150 characters** show before "Show more" and in mobile/search previews. Place the primary keyword + 1-line payoff + the Long-Form / Lead-Magnet link in those first 150 characters.
4. **2-Hour Pinned Comment & Reply Sprint (`algorithm-guide.md` & `yt-comment`):**
   - Videos with **50+ comment replies within 2 hours** see **15–20% higher reach**. At `13:30 UTC` (`19:00 IST`) publish time, pin **one** debate-sparking question + labeled link to the matching Long-Form video/lead magnet, and reply under 30 words to early comments.

---

## Part 3: Immediate Monetization Slots (Affiliate, Newsletter, Lead Magnet & Sponsorships)

Per `monetize.md`, channels under 1K–10K subs should **not wait for AdSense** — prioritize **External Funnels, Affiliates, and Micro-Sponsorships** immediately across every Short and Long-Form description.

### 1. Standardized Description Template (`<5,000` chars; `yt-description-writer` compliant)
> **Pipeline Fix Required:** `reel_configs.py` currently ends descriptions with `@stackmetric365`, whereas `channels.json` and `CHANNEL_BRANDING_COPY_PASTE.md` define `@stackmetric`. Standardize on the verified live channel handle before uploading Dec 21–27.

```text
[HOOK + PRIMARY KEYWORD — <=150 chars total above "Show more"]
[1-sentence concrete payoff with verified metric/date]. Full system breakdown -> [LINK: Long-Form Episode or Playlist]

[LEAD MAGNET / NEWSLETTER SLOT — lines 3-5]
Get our weekly 1-page Architecture & Unit Economics Tear-Sheets (free): [LINK: Beehiiv/Substack/Landing Page]

Key numbers in this breakdown:
- [Verified Fact 1 with source/date]
- [Verified Fact 2 with source/date]
- [Verified Fact 3 with source/date]

[AFFILIATE / TOOL STACK SLOT — labeled clearly; include disclosure if affiliate]
Tools & data sources we track (affiliate/partner links):
- AI & Cloud Infra / Dev Stack: [Labeled Link — e.g., Cloud GPU / IDE / API platform]
- Market & Fintech Research: [Labeled Link — e.g., Koyfin / TradingView / Broker]
(Disclosure: Some links above are affiliate links that support StackMetric at no extra cost to you.)

[SPONSOR / BUSINESS SLOT]
Sponsor & B2B inquiries (US/India Fintech, AI Infra, DevTools): [sponsors@stackmetric.example]

Watch next:
- [Labeled Long-Form Link 1]
- [Labeled Long-Form Link 2]

Follow @stackmetric for daily visual tech & money breakdowns.
#Keyword1 #Keyword2 #StackMetric #Shorts
```
*(Hard Rules from `yt-description-writer` & `seo-playbook.md`: Keep Shorts hashtags to **3–5 max** at the bottom and <=60 chars total; never exceed 15 hashtags or YouTube ignores all of them; skip timestamps/chapters on Shorts, require `0:00` + >=3 chapters >=10s on Long-Form; every link must be labeled).*

### 2. Ready-to-Use Pinned Comment Slots (Post Immediately at `13:30 UTC`)
- **Slot A — US AI / DevTools Shorts:**
  `Which model or stack wins enterprise budgets in 2027 — and why? Full unit-economics tear-sheet (free weekly PDF): [Labeled Newsletter Link] | Deep dive -> [Labeled Long-Form Link]`
- **Slot B — India Fintech / RBI / Macro Shorts:**
  `Does tighter RBI oversight slow fintech innovation or protect scale? Grab our free Fintech & Payments Architecture notes here: [Labeled Newsletter Link] | Full UPI/Payments breakdown -> [Labeled Long-Form Link]`

### 3. Lead Magnet, Digital Product & Funnel Math
Using conservative industry benchmarks from `monetize.md`:
- **Free Lead Magnet (Zero-Cost Production):** *"StackMetric 2026 Tech & Fintech Unit Economics Tear-Sheet Pack"* — bundle the exact SVG/PNG chart stages and primary-source numbers already produced by `reels_pipeline/4_prepare_assets.py` and `stackmetric-antigravity-yt` into a weekly Notion page or PDF via **Substack** (10% fee if paid, free newsletter), **Beehiiv**, or **Ko-fi** (0% platform fee).
- **Benchmark Funnel Conversion (`monetize.md`):**
  - Video viewers -> Landing page: **1–3%**
  - Landing page -> Email opt-in: **20–40%**
  - Email -> Paid digital offer (e.g., **$29–$99** *System Design & Fintech Economics Visual Deck* or *Remotion/AI Pipeline Kit*): **2–5%**
  - Example scale checkpoint (from `monetization-guide.md`): 500 buyers at $99 = **$49,500** independent of AdSense RPM.

### 4. Immediate Affiliate & B2B Sponsorship Categories + Rate Card
- **Highest-Converting Affiliate Fit by Geo:**
  - *US/Global Audience:* AI coding assistants/IDEs, cloud GPU/API credits, developer hosting, B2B SaaS/analytics, global investing/data terminals (TradingView, Koyfin).
  - *India Audience:* SEBI-registered discount brokers/investment platforms (Zerodha/Dhan/Smallcase-style partner programs), fintech/developer upskilling cohorts, cloud hosting.
- **Sponsorship Rate Card Benchmarks (`monetization-guide.md`):**
  - Once Long-Form or bundled packages hit **5K–15K avg views**, standard flat integration floor is **$1,000–$1,500/video** (`50K–250K` avg views = **$1,250–$6,250**).
  - **Pre-YPP Micro-Sponsor Package (Sellable Now):** Bundle **7 consecutive weekly Shorts mentions + 7 pinned comments/description links + 1 newsletter feature** for B2B AI/DevTools/Fintech startups seeking high-intent engineering & finance eyeballs at a flat **$300–$750/week** pilot rate.
- **Mandatory FTC & Platform Disclosure Checklist (`monetization-guide.md`, `$53,088` penalty per violation — both brand and creator liable):**
  - [ ] Enable YouTube Studio **"Paid promotion"** toggle (required, but NOT sufficient alone).
  - [ ] **Verbal disclosure** in the first **15–30 seconds** (`"This breakdown is sponsored by [Brand]"`).
  - [ ] **Visual on-screen disclosure** visible for **10+ seconds**.
  - [ ] **Written disclosure** (`#ad` or `Sponsored by [Brand]`) in the **first 2 lines** of the description *above* "Show more".
  - [ ] **AI Content Double Disclosure** if sponsored content includes synthetic narration/visuals.

---

## Part 4: Exact Action Items for the Dec 21–27, 2026 Batch

All 7 videos target **19:00 IST (`13:30:00Z`)** daily from **Mon Dec 21 -> Sun Dec 27, 2026**, using non-overlapping Dec 18–20 news topics:

| Date (`13:30Z`) | Topic | Geo & RPM Tier | Primary Affiliate / Sponsor Fit | Shorts-to-Long-Form Bridge Target |
| :--- | :--- | :--- | :--- | :--- |
| **Mon Dec 21** | OpenAI GPT-Live-1.2 & $300 hardware delay / Spring 2027 IPO chatter | **US/Global Tier-1** (AI/Finance) | AI voice/realtime APIs, hardware/tech newsletters, pre-IPO market trackers | `ep04_long_npu_vs_cloud_gpu_economics` (once expanded/uploaded) or Tech Economics playlist |
| **Tue Dec 22** | Google Gemini Helium fast agent model + Dec 18 Search Core update | **US/Global Tier-1** (AI/SaaS/SEO) | AI agent frameworks, developer APIs, SEO/analytics SaaS | New 8–12 min Anchor #1: *AI Model & Search Economics 2026* |
| **Wed Dec 23** | Anthropic hits ~55% enterprise LLM API spend (Menlo Ventures) + Claude agent scaling | **US/Global Tier-1** (**Peak B2B Sponsor Fit**) | Enterprise AI infra, LLM observability, cloud compute, API gateways | `ep04` Cloud API vs On-Device Economics + Newsletter Tear-Sheet |
| **Thu Dec 24** | RBI clears Kotak 9.99% IndusInd stake & orders KYC/AML/DEA audit (626th board) | **India High-Velocity** (Banking/Fintech) | Indian equity/wealth platforms, banking/KYC compliance SaaS | `ep02_long_stripe_idempotency_1t` (`4H49Glrnk4M`) / RBI & Banking playlist |
| **Fri Dec 25** | Global AI cooling vs India market rotation & Q2 7.9% GDP (Motilal Oswal Dec report) | **US + India Crossover** (Macro/Markets) | Global/India brokerages, macro research tools, financial newsletters | Market & Macro Economics playlist + Lead Magnet CTA |
| **Sat Dec 26** | India AI Data Center surge (Neysa, Yotta, CtrlS, Netweb) & server capex boom | **India + Global Infra** (Semis/Cloud Capex) | Cloud/GPU hosting partners, Indian tech equity research | `ep01_long_cloudflare_ddos_edge` (`Mtppxd5N82k`) |
| **Sun Dec 27** | GitHub Copilot GA inside Apple Xcode & AI coding stack economics | **US/Global Tier-1** (**Peak Dev Affiliate Fit**) | AI coding tools, Mac/Apple dev ecosystems, cloud CI/CD & dev tools | Weekly Sunday Long-Form Anchor + Lead Magnet opt-in |

### Concrete Execution Checklist for Dec 21–27

1. **P0 — Restore StackMetric YouTube OAuth Before Upload (`7_upload_schedule.py`):**
   - Run `py reels_pipeline/7_upload_schedule.py` interactively to complete browser OAuth for channel `UC4mvKqaT4zpBtmlJXZLtyTA`, refreshing `stackmetric-antigravity-yt/token.json` (and reconnecting `yt_UC4mvKqaT4zpBtmlJXZLtyTA` in PeakCut).
   - **Permanent Fix:** In Google Cloud Console, publish the OAuth consent screen from **Testing** to **Production** so refresh tokens stop expiring every 7 days (`invalid_grant`).
2. **P0 — Upgrade Descriptions & Handle in `reels_pipeline/reel_configs.py`:**
   - Replace `@stackmetric365` with `@stackmetric` (matching `channels.json`).
   - Put the primary keyword + **Newsletter/Lead-Magnet or Related-Video link** inside the **first 150 characters** of all 7 Dec 21–27 descriptions, keep hashtags to **3–5** at the bottom, and keep **0 licensed music tracks** in `6_assemble.py` (`make_bgm()` preserves 100% pool share).
3. **P0 — Attach Bridges & Run the 2-Hour Comment Loop Daily at `13:30 UTC` (`19:00 IST`):**
   - In YouTube Studio, set **Related Video** on each Short (linking to `Mtppxd5N82k`, `4H49Glrnk4M`, or the new Dec 27 Long-Form anchor).
   - Post the **Pinned Comment** (question + labeled link) within 15 minutes of go-live and reply (<30 words) to comments during the first 2 hours.
4. **P1 — Clear Instagram Cross-Posting Queue (`8_post_instagram.py`):**
   - Verify Instagram token/quota via `py reels_pipeline/8_post_instagram.py --all-pending --dry-run`, then cross-post the 11 pending Nov 30–Dec 20 Reels plus the 7 Dec 21–27 Reels to `@deadpoolwolverine7282026` with consistent funnel CTAs in bio/captions.
5. **P1 — Pull First Real Channel Baseline & Fix the <1-Min "Long-Form" Gap:**
   - Immediately after OAuth is restored, pull `views`, `engagedViews`, `estimatedMinutesWatched`, `subscribersGained`, and `Viewed vs Swiped Away` for all 26 uploaded videos and log winners/losers in `stackmetric-antigravity-yt/episodes/channel_learnings.md`.
   - Ship **1 true 8–12 minute (`480–720s`) Long-Form video** starting Sun Dec 27 (expanding `ep04` or *Enterprise AI API + Agent Economics*) with `0:00` timestamped chapters (>=3 chapters, >=10s each) so watch-hour accumulation and >8-min mid-roll eligibility begin immediately.

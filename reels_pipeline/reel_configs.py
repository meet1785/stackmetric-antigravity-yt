"""
7 Verified Dec 2026 Viral Reels/Shorts — Mon Dec 21 -> Sun Dec 27, 2026 (7:00 PM IST / 13:30 UTC).
Each beat locks spoken copy 1:1 to a bespoke data chart/diagram so Edge-TTS WordBoundary controls exact cuts.
"""
from datetime import datetime, timedelta, timezone

CYAN = (0, 229, 255)
GREEN = (34, 197, 94)
RED = (239, 68, 68)
AMBER = (245, 158, 11)
BLUE = (59, 130, 246)
PURPLE = (168, 85, 247)


def slot(offset_days: int, hour_utc: int = 13, minute_utc: int = 30) -> str:
    dt = datetime(2026, 12, 21, hour_utc, minute_utc, 0, tzinfo=timezone.utc) + timedelta(days=offset_days)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


RAW_REELS = [
    {
        "id": "20261221_openai_gpt_live_hardware",
        "title": "OpenAI Delays $300 Device To 2027 As GPT-Live Ships #Shorts",
        "tags": [
            "OpenAI", "GPT-Live-1.2", "OpenAI hardware", "Jony Ive", "LoveFrom",
            "OpenAI IPO 2027", "ChatGPT voice", "AI economics", "StackMetric"
        ],
        "description": (
            "OpenAI shipped GPT-Live-1.2 video on Dec 18 while its $300+ device slipped to Spring 2027. Full deep-dive -> [Pinned Link]\n\n"
            "Key takeaways:\n"
            "- GPT-Live-1.2 adds full-duplex live video, screen sharing, and 41 voices ($0.05/min audio, $0.07/min video API)\n"
            "- Supply-chain shifts & Apple trade-secret litigation pushed the Jony Ive hardware target to March-April 2027\n"
            "- Leadership is pivoting the device toward enterprise permissions ahead of Spring 2027 IPO talk\n\n"
            "Full Deep-Dive Video: Watch the long-form AI hardware breakdown pinned in comments on @stackmetric\n"
            "Weekly Brief (Newsletter): [Placeholder: stackmetric.substack.com]\n"
            "Research Stack (Affiliate): [Placeholder: partner-tool-link] (FTC Disclosure: may earn a commission at no extra cost)\n"
            "AI Disclosure: Voiceover and motion charts assisted by AI tools.\n\n"
            "Would you buy a $300 AI speaker before an IPO? Drop your take below!\n"
            "Follow @stackmetric for visual fintech & AI architecture breakdowns.\n"
            "#OpenAI #GPTLive #AIHardware #TechEconomics #Shorts"
        ),
        "publish_at": slot(0),
        "category": "Tech Economics",
        "beats": [
            {
                "text": "You can run OpenAI's live video AI today, but why did its 300 dollar device fail to launch before 2027?",
                "tag": "DEC 18 OPENAI SPLIT",
                "headline": "Voice Video Now;\nHardware Waits Until Spring",
                "badge": "SPRING 2027 IPO CHATTER",
                "accent": CYAN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "$300+",
                    "hero_label": "LOVEFROM AI SPEAKER SLIPS AS GPT-LIVE-1.2 GOES LIVE",
                    "cards": [
                        ("GPT-LIVE-1.2", "Dec 18", "Full-Duplex Video"),
                        ("HARDWARE", "Spring 2027", "Mar-Apr Earliest"),
                        ("IPO TARGET", "Spring 2027", "Feb Filing Talk"),
                    ],
                },
            },
            {
                "text": "On December 18, OpenAI shipped GPT-Live-1.2, letting ChatGPT see your camera and screen in real time across 41 voices.",
                "tag": "SOFTWARE ROLLOUT",
                "headline": "Full-Duplex Video API\nGoes Live At 7 Cents",
                "badge": "41 VOICES IN 11 LANGUAGES",
                "accent": GREEN,
                "visual": {
                    "kind": "bar_chart",
                    "chart_title": "GPT-Live-1.2 API Session Cost (Cents/Min)",
                    "labels": ["Quip Free", "Audio API", "Video API"],
                    "values": [0, 5, 7],
                    "unit": "c",
                    "highlight_idx": 2,
                },
            },
            {
                "text": "Meanwhile, OpenAI's portable speaker with Jony Ive's LoveFrom hit supply shifts and Apple trade-secret litigation fallout.",
                "tag": "HARDWARE BOTTLENECK",
                "headline": "Supply Friction & Lawsuits\nStall Physical Launch",
                "badge": "LOVEFROM STUDIO DESIGN",
                "accent": RED,
                "visual": {
                    "kind": "flow_diagram",
                    "title": "Why The Screenless AI Speaker Slipped",
                    "nodes": [
                        ("Jony Ive LoveFrom Design", "Portable screenless doughnut AI device", CYAN),
                        ("Supply & Apple Litigation", "Manufacturing shifts & trade-secret friction", RED),
                        ("Spring 2027 Window", "Earliest ship target moves to Mar-Apr 2027", AMBER),
                    ],
                },
            },
            {
                "text": "So Sam Altman and Greg Brockman steered the 300 dollar device toward corporate boardrooms with meeting controls.",
                "tag": "ENTERPRISE PIVOT",
                "headline": "Consumer Gadget Shifts\nInto Corporate Rooms",
                "badge": "ADMIN PERMISSIONS ADDED",
                "accent": BLUE,
                "visual": {
                    "kind": "split_compare",
                    "left_title": "Early Consumer Pitch",
                    "left_color": AMBER,
                    "left_points": ["Ambient home voice device", "Always-on consumer assistant", "Lower seat-level predictability"],
                    "right_title": "Enterprise Boardroom Pivot",
                    "right_color": GREEN,
                    "right_points": ["Meeting summarization tools", "IT permission & audit controls", "Higher B2B contract visibility"],
                },
            },
            {
                "text": "That timeline aligns with Spring 2027 IPO chatter, with public filings floated as early as late February.",
                "tag": "CAPITAL MARKETS",
                "headline": "Hardware & IPO Timelines\nConverge On Spring 2027",
                "badge": "FILINGS FLOATED FOR FEB",
                "accent": PURPLE,
                "visual": {
                    "kind": "timeline_steps",
                    "title": "OpenAI Software, Hardware & IPO Roadmap",
                    "steps": [
                        ("DEC 18: LIVE 1.2", "Audio + live video API ships globally", GREEN),
                        ("FEB 2027?: S-1", "Potential early IPO filing window", PURPLE),
                        ("MAR-APR: DEVICE", "Earliest $300+ LoveFrom hardware ship", AMBER),
                        ("SPRING 27: IPO", "Target public listing chatter", CYAN),
                    ],
                },
            },
            {
                "text": "Would you pay 300 dollars for OpenAI hardware before an IPO? Watch our full AI breakdown pinned below.",
                "tag": "SOFTWARE VS SILICON",
                "headline": "Software Ships Instantly;\nHardware Takes Capital",
                "badge": "FULL BREAKDOWN PINNED BELOW",
                "accent": CYAN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "0.07/m",
                    "hero_label": "API VIDEO REVENUE TODAY WHILE HARDWARE WAITS FOR 2027",
                    "cards": [
                        ("SOFTWARE", "Live Dec 18", "Instant Margin"),
                        ("SPEAKER", "Mar-Apr 27", "Supply Heavy"),
                        ("FULL VIDEO", "Pinned Link", "Watch Deep-Dive"),
                    ],
                },
            },
        ],
    },
    {
        "id": "20261221_google_gemini_helium_core",
        "title": "Google Drops Gemini Helium & Dec 18 Search Update #Shorts",
        "tags": [
            "Gemini Helium", "Google DeepMind", "Google Core Update", "Dec 18 2026",
            "AI agents", "LLM pricing", "SEO 2026", "Antigravity", "StackMetric"
        ],
        "description": (
            "Google launched Gemini Helium (-40%+ tokens, $1.50/$7.50) & finished its Dec 18 Core Update. Full breakdown -> [Pinned Link]\n\n"
            "Key takeaways:\n"
            "- Gemini Helium replaces Gemini 4 Hydrogen with 1M context and configurable thinking levels\n"
            "- Matches Hydrogen intelligence while cutting output tokens over 40% for parallel agent swarms\n"
            "- Google Search December 2026 Core Update wrapped Dec 18 after starting Dec 2\n\n"
            "Full Deep-Dive Video: Watch our agent unit-economics breakdown pinned in comments on @stackmetric\n"
            "Weekly Brief (Newsletter): [Placeholder: stackmetric.substack.com]\n"
            "Research Stack (Affiliate): [Placeholder: partner-tool-link] (FTC Disclosure: may earn a commission at no extra cost)\n"
            "AI Disclosure: Voiceover and motion charts assisted by AI tools.\n\n"
            "Are you tuning AI agent costs or auditing Search traffic first? Comment below!\n"
            "Follow @stackmetric for visual fintech & AI architecture breakdowns.\n"
            "#GeminiHelium #GoogleSearch #AIAgents #SEO2026 #Shorts"
        ),
        "publish_at": slot(1),
        "category": "Tech Economics",
        "beats": [
            {
                "text": "If you run AI agents or search traffic, December 18 just slashed token cost before Google finished its update. How?",
                "tag": "DEC 18 DOUBLE DROP",
                "headline": "40% Fewer Output Tokens\nPlus A 16-Day Core Rollout",
                "badge": "$1.50 IN / $7.50 OUT PER 1M",
                "accent": CYAN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "-40%",
                    "hero_label": "GEMINI HELIUM OUTPUT TOKENS VS HYDROGEN AT SAME SCORE",
                    "cards": [
                        ("CONTEXT", "1M Tokens", "Unified Window"),
                        ("INPUT RATE", "$1.50 / 1M", "Flat API Price"),
                        ("CORE UPDATE", "Dec 2-18", "16-Day Rollout"),
                    ],
                },
            },
            {
                "text": "Google DeepMind replaced Gemini 4 Hydrogen with Gemini Helium, matching top scores while cutting output tokens over 40 percent.",
                "tag": "AGENT EFFICIENCY",
                "headline": "Same Intelligence Score\nWith Far Leaner Output",
                "badge": "BUILT FOR PARALLEL SWARMS",
                "accent": GREEN,
                "visual": {
                    "kind": "bar_chart",
                    "chart_title": "Output Token Spend For Equivalent Score (%)",
                    "labels": ["Hydrogen 4", "Helium Default"],
                    "values": [100, 58],
                    "unit": "%",
                    "highlight_idx": 1,
                },
            },
            {
                "text": "At 1.50 dollars input and 7.50 output per million tokens, configurable thinking levels slash multi-agent coding bills.",
                "tag": "THINKING CONTROLS",
                "headline": "Tune Reasoning Depth\nFrom Minimal To Extra-High",
                "badge": "POWERS GEMINI & ANTIGRAVITY",
                "accent": BLUE,
                "visual": {
                    "kind": "split_compare",
                    "left_title": "Fixed Reasoning Cost",
                    "left_color": RED,
                    "left_points": ["Over-thinks simple tool calls", "Bloats multi-agent output bills", "Slows parallel subagent loops"],
                    "right_title": "Helium Thinking Tiers",
                    "right_color": GREEN,
                    "right_points": ["Low/minimal mode for fast steps", "Extra-high reserved for hard math", "1M context at flat $1.50/$7.50"],
                },
            },
            {
                "text": "That same day, Google completed its December 2026 Search Core Update after 16 days across every language.",
                "tag": "SEARCH INFRASTRUCTURE",
                "headline": "December Core Update\nWraps After 16 Days",
                "badge": "DEC 2 START -> DEC 18 END",
                "accent": AMBER,
                "visual": {
                    "kind": "timeline_steps",
                    "title": "Google's December 2026 Search & AI Timeline",
                    "steps": [
                        ("NOV ANNOUNCE", "Unusually early pre-update heads-up", BLUE),
                        ("DEC 2 START", "Broad global core update begins", AMBER),
                        ("DEC 18 DUAL", "Helium ships + Core rollout completes", GREEN),
                        ("DEC 25+ AUDIT", "Wait 7 days before baseline traffic check", CYAN),
                    ],
                },
            },
            {
                "text": "Search teams face sharper long-tail relevance and personalization, so analysts warn waiting seven days before judging traffic.",
                "tag": "SEO ACTION PLAN",
                "headline": "Don't Panic On Day One\nBefore Holiday Noise Clears",
                "badge": "LONG-TAIL & PERSONALIZATION",
                "accent": PURPLE,
                "visual": {
                    "kind": "flow_diagram",
                    "title": "How Operators Should React Post-Dec 18",
                    "nodes": [
                        ("Long-Tail & Personalization", "Core update reshuffles complex query rank", AMBER),
                        ("Wait Full 7-Day Window", "Avoid holiday-week false traffic comparisons", BLUE),
                        ("Pair Search With AI Agents", "Use Helium to cut content & audit ops cost", GREEN),
                    ],
                },
            },
            {
                "text": "Are you upgrading agent workflows or auditing search rankings first? Watch our full breakdown pinned below.",
                "tag": "STACKMETRIC QUESTION",
                "headline": "Cheaper Agents Meet\nStricter Search Quality",
                "badge": "FULL BREAKDOWN PINNED BELOW",
                "accent": CYAN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "DEC 18",
                    "hero_label": "ONE DATE CHANGED BOTH AI COMPUTE AND ORGANIC SEARCH",
                    "cards": [
                        ("MODEL", "Helium", "40%+ Less Output"),
                        ("SEARCH", "Core Done", "Wait 7 Days"),
                        ("FULL VIDEO", "Pinned Link", "Watch Deep-Dive"),
                    ],
                },
            },
        ],
    },
    {
        "id": "20261221_anthropic_enterprise_agents",
        "title": "How Anthropic Won 55% Of Enterprise AI Spend #Shorts",
        "tags": [
            "Anthropic", "Claude agents", "Menlo Ventures", "Enterprise AI",
            "OpenAI market share", "LLM API spend", "AI engineering", "StackMetric"
        ],
        "description": (
            "Anthropic won 55% of enterprise LLM API spend & scaled 43,000 Claude agents (Dec 2026 study). Full breakdown -> [Pinned Link]\n\n"
            "Key takeaways:\n"
            "- Enterprise LLM API share: Anthropic 55% (up from 40%), OpenAI 31%, Google 9% in a $177B deployment market\n"
            "- Anthropic internal agent-to-employee ratio hit ~8:1 (43,000 active Claude agents vs 5,300 staff)\n"
            "- 100-agent teams reached 95% score 10x faster than 10-agent teams using just 1.14x output tokens\n\n"
            "Full Deep-Dive Video: Watch our multi-agent economics breakdown pinned in comments on @stackmetric\n"
            "Weekly Brief (Newsletter): [Placeholder: stackmetric.substack.com]\n"
            "Research Stack (Affiliate): [Placeholder: partner-tool-link] (FTC Disclosure: may earn a commission at no extra cost)\n"
            "AI Disclosure: Voiceover and motion charts assisted by AI tools.\n\n"
            "Will multi-agent fleets replace single-chat tools in 2027? Drop your view below!\n"
            "Follow @stackmetric for visual fintech & AI architecture breakdowns.\n"
            "#Anthropic #ClaudeAgents #EnterpriseAI #TechEconomics #Shorts"
        ),
        "publish_at": slot(2),
        "category": "Tech Economics",
        "beats": [
            {
                "text": "You might bet on ChatGPT, but why did corporate teams risk 55 percent of AI spend on Anthropic before 2027?",
                "tag": "MENLO VENTURES DATA",
                "headline": "43,000 Claude Agents\nBeat Single Chatbots",
                "badge": "$177B ENTERPRISE DEPLOYMENT WAVE",
                "accent": CYAN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "55%",
                    "hero_label": "ENTERPRISE LLM API SPEND CAPTURED BY ANTHROPIC",
                    "cards": [
                        ("OPENAI SHARE", "31%", "Enterprise API"),
                        ("GOOGLE SHARE", "9%", "Enterprise API"),
                        ("TOTAL MARKET", "$177B", "AI Deployment"),
                    ],
                },
            },
            {
                "text": "Menlo Ventures shows Anthropic climbing from 40 to 55 percent of enterprise API dollars, beating OpenAI at 31 and Google at 9.",
                "tag": "CORPORATE SHIFT",
                "headline": "Anthropic Climbs From 40%\nTo Dominant 55% Share",
                "badge": "PRODUCTION WORKLOAD LEADER",
                "accent": GREEN,
                "visual": {
                    "kind": "bar_chart",
                    "chart_title": "Enterprise LLM API Spend Share (%)",
                    "labels": ["Anthropic Prior", "Anthropic Now", "OpenAI Now", "Google Now"],
                    "values": [40, 55, 31, 9],
                    "unit": "%",
                    "highlight_idx": 1,
                },
            },
            {
                "text": "In December 2026, Anthropic revealed it runs 43,000 active Claude agents alongside 5,300 employees, an 8 to 1 ratio.",
                "tag": "DEC 2026 SCALING STUDY",
                "headline": "Eight Active Agents For\nEvery Human Employee",
                "badge": "43,000 AGENTS / 5,300 STAFF",
                "accent": BLUE,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "8:1",
                    "hero_label": "ACTIVE CLAUDE AGENTS PER HUMAN AT ANTHROPIC",
                    "cards": [
                        ("CLAUDE FLEET", "43,000", "Active Agents"),
                        ("WORKFORCE", "5,300", "Employees"),
                        ("100-AGENT GAIN", "10x Speed", "1.14x Tokens"),
                    ],
                },
            },
            {
                "text": "Week-long open-ended agent work jumped from 4 percent in March to 70 percent in October, while collaboration success hit 41 percent.",
                "tag": "WORKLOAD SHIFT",
                "headline": "Multi-Day Agent Tasks\nSurge From 4% To 70%",
                "badge": "MAR -> OCT 2026 BENCHMARK",
                "accent": PURPLE,
                "visual": {
                    "kind": "bar_chart",
                    "chart_title": "Anthropic Internal Agent Shift: Mar vs Oct 2026 (%)",
                    "labels": ["Mar Multi-Day", "Oct Multi-Day", "Mar Collab OK", "Oct Collab OK"],
                    "values": [4, 70, 5, 41],
                    "unit": "%",
                    "highlight_idx": 1,
                },
            },
            {
                "text": "Internal tests found 100-agent teams hit 95 percent performance ten times faster than 10 agents, using just 14 percent more output tokens.",
                "tag": "TEAM SCALING FACTOR",
                "headline": "100 Agents Move 10x Faster\nFor 1.14x Output Cost",
                "badge": "MARGINAL TOKEN OVERHEAD",
                "accent": GREEN,
                "visual": {
                    "kind": "split_compare",
                    "left_title": "10-Agent Team",
                    "left_color": AMBER,
                    "left_points": ["1x baseline completion speed", "Sequential R&D bottlenecks", "Longer wait for 95% score"],
                    "right_title": "100-Agent Swarm",
                    "right_color": GREEN,
                    "right_points": ["10x faster to 95% score", "Parallel codebase & research", "Only 1.14x output token use"],
                },
            },
            {
                "text": "Will multi-agent fleets replace single-prompt tools in 2027? Watch our full enterprise breakdown pinned below.",
                "tag": "2027 SOFTWARE LOCK-IN",
                "headline": "From Chat Subscriptions\nTo Agentic Infrastructure",
                "badge": "FULL BREAKDOWN PINNED BELOW",
                "accent": CYAN,
                "visual": {
                    "kind": "flow_diagram",
                    "title": "Why Enterprises Lock In Agent Stacks",
                    "nodes": [
                        ("55% Enterprise API Share", "Production coding & workflow dominance", CYAN),
                        ("8:1 Agent-To-Human Ratio", "Multi-day autonomous R&D execution", BLUE),
                        ("Watch Full Deep-Dive", "Link pinned in comments below", GREEN),
                    ],
                },
            },
        ],
    },
    {
        "id": "20261221_rbi_kotak_indusind_audit",
        "title": "RBI Clears Kotak 9.99% IndusInd Stake & Bank Audit #Shorts",
        "tags": [
            "RBI", "Kotak Mahindra Bank", "IndusInd Bank", "626th RBI Board",
            "KYC AML audit", "DEA Fund", "Indian banking", "fintech India", "StackMetric"
        ],
        "description": (
            "RBI cleared Kotak for 9.99% of IndusInd on Dec 18 & ordered KYC/AML & DEA audits (626th Board). Deep-dive -> [Pinned Link]\n\n"
            "Key takeaways:\n"
            "- Kotak Mahindra Bank cleared to acquire up to 9.99% paid-up capital/voting rights in IndusInd Bank within 1 year\n"
            "- Dropping below 5% requires fresh prior RBI approval to climb back above 5%\n"
            "- 626th Central Board in Shillong referred KYC/AML, DEA Fund & Customer Service to the Independent Thematic Review Committee\n\n"
            "Full Deep-Dive Video: Watch our Indian banking governance breakdown pinned in comments on @stackmetric\n"
            "Weekly Brief (Newsletter): [Placeholder: stackmetric.substack.com]\n"
            "Research Stack (Affiliate): [Placeholder: partner-tool-link] (FTC Disclosure: may earn a commission at no extra cost)\n"
            "AI Disclosure: Voiceover and motion charts assisted by AI tools.\n\n"
            "Is tougher oversight bullish for Indian private banks in 2027? Comment below!\n"
            "Follow @stackmetric for Indian fintech & policy breakdowns.\n"
            "#RBI #KotakBank #IndusIndBank #IndianBanking #Shorts"
        ),
        "publish_at": slot(3),
        "category": "Financial Mechanics",
        "beats": [
            {
                "text": "If you hold Indian bank stocks, why did RBI clear Kotak's 9.99 percent stake before audit risks hit?",
                "tag": "DEC 18 RBI ACTIONS",
                "headline": "One-Year Acquisition Cap;\nITRC Reviews KYC & DEA",
                "badge": "626TH CENTRAL BOARD MEETING",
                "accent": CYAN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "9.99%",
                    "hero_label": "MAX KOTAK MAHINDRA STAKE APPROVED IN INDUSIND BANK",
                    "cards": [
                        ("DEADLINE", "1 Year", "Or Approval Lapses"),
                        ("FLOOR RULE", "5.00%", "Re-Approval Trigger"),
                        ("626TH BOARD", "3 Themes", "KYC, DEA, Service"),
                    ],
                },
            },
            {
                "text": "On December 18, the RBI cleared Kotak Mahindra Bank to acquire up to 9.99 percent of IndusInd Bank within one year.",
                "tag": "EQUITY APPROVAL",
                "headline": "Kotak Gets 12 Months\nTo Build Up To 9.99%",
                "badge": "PAID-UP CAPITAL & VOTING",
                "accent": GREEN,
                "visual": {
                    "kind": "flow_diagram",
                    "title": "RBI's Dec 18 Approval Mechanics For Kotak",
                    "nodes": [
                        ("Dec 18 RBI Approval Letter", "Clears up to 9.99% aggregate IndusInd stake", CYAN),
                        ("Strict 1-Year Execution Window", "Unused approval cancels automatically after 1 yr", AMBER),
                        ("Hard 9.99% Ownership Ceiling", "Aggregate holding cannot breach 9.99% limit", BLUE),
                    ],
                },
            },
            {
                "text": "There is a strict guard: Kotak cannot cross 9.99 percent, and dipping below 5 percent triggers fresh approval to rebuild.",
                "tag": "OWNERSHIP GUARDRAIL",
                "headline": "Cross Below 5% And\nApproval Resets To Zero",
                "badge": "5% TO 9.99% CORRIDOR",
                "accent": AMBER,
                "visual": {
                    "kind": "split_compare",
                    "left_title": "5.00% To 9.99% Band",
                    "left_color": GREEN,
                    "left_points": ["Covered under Dec 18 clearance", "Must complete within 12 months", "Hard cap at 9.99% voting stake"],
                    "right_title": "Drop Below 5.00%",
                    "right_color": RED,
                    "right_points": ["Cannot re-cross 5% freely", "Fresh prior RBI sign-off needed", "Prevents stealth stake swings"],
                },
            },
            {
                "text": "Meanwhile, at its 626th Central Board meeting in Shillong, Governor Sanjay Malhotra's board ordered independent thematic reviews.",
                "tag": "626TH RBI BOARD",
                "headline": "Shillong Board Sends Three\nCore Areas To ITRC",
                "badge": "BANKING TREND 2025-26 DRAFT",
                "accent": BLUE,
                "visual": {
                    "kind": "timeline_steps",
                    "title": "626th Central Board Governance Referrals",
                    "steps": [
                        ("CHAIRED IN SHILLONG", "Governor Sanjay Malhotra reviews 2025-26 draft", BLUE),
                        ("01. KYC / AML", "External check on identity & laundering rules", RED),
                        ("02. DEA FUND", "Depositor Education & Awareness scheme audit", AMBER),
                        ("03. SERVICE", "Customer service standards across banks", GREEN),
                    ],
                },
            },
            {
                "text": "An external Independent Thematic Review Committee will audit KYC and anti-money laundering controls, the DEA fund, and customer service.",
                "tag": "COMPLIANCE SCOPE",
                "headline": "Independent Audit Hits\nKYC, Unclaimed Funds & UX",
                "badge": "EXTERNAL ITRC OVERSIGHT",
                "accent": RED,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "ITRC",
                    "hero_label": "INDEPENDENT THEMATIC REVIEW COMMITTEE MANDATE",
                    "cards": [
                        ("KYC / AML", "Controls", "Fraud & Compliance"),
                        ("DEA FUND", "Scheme", "Depositor Claims"),
                        ("STANDARDS", "Service", "Customer Protection"),
                    ],
                },
            },
            {
                "text": "Does tighter KYC and stake oversight strengthen Indian banks for 2027? Watch our full banking breakdown pinned below.",
                "tag": "2027 BANKING OUTLOOK",
                "headline": "Capital Flexibility Meets\nStricter Governance",
                "badge": "FULL BREAKDOWN PINNED BELOW",
                "accent": CYAN,
                "visual": {
                    "kind": "split_compare",
                    "left_title": "Capital Signal",
                    "left_color": CYAN,
                    "left_points": ["Kotak cleared up to 9.99%", "1-year strategic window", "Signals orderly bank stakes"],
                    "right_title": "Compliance Signal",
                    "right_color": AMBER,
                    "right_points": ["External KYC/AML review", "DEA fund scrutiny rises", "Watch full video below"],
                },
            },
        ],
    },
    {
        "id": "20261221_india_rotation_gdp_79",
        "title": "Global AI Cools 15% As India Hits 7.9% GDP Growth #Shorts",
        "tags": [
            "India GDP 7.9%", "Motilal Oswal", "Eagle Eye December 2026", "FPI rotation",
            "Nifty 50", "AI pullback", "Indian economy", "macro investing", "StackMetric"
        ],
        "description": (
            "Global AI cooled ~15% while India posted 7.9% Q2 GDP (Motilal Oswal Dec 2026 report). Full macro breakdown -> [Pinned Link]\n\n"
            "Key takeaways:\n"
            "- MoSPI Q2 FY27 real GDP printed 7.9% YoY vs 7.6% consensus and 7.2% RBI projection\n"
            "- Driven by 9.3% manufacturing growth and 9.8% construction expansion\n"
            "- Global AI & semiconductor leaders pulled back ~15% from highs, driving capital rotation into India\n\n"
            "Full Deep-Dive Video: Watch our 2027 global capital rotation breakdown pinned in comments on @stackmetric\n"
            "Weekly Brief (Newsletter): [Placeholder: stackmetric.substack.com]\n"
            "Research Stack (Affiliate): [Placeholder: partner-tool-link] (FTC Disclosure: may earn a commission at no extra cost)\n"
            "AI Disclosure: Voiceover and motion charts assisted by AI tools.\n\n"
            "Will India's domestic growth trade beat US AI valuations in 2027? Comment below!\n"
            "Follow @stackmetric for visual fintech & AI architecture breakdowns.\n"
            "#IndiaGDP #GlobalMarkets #MotilalOswal #Nifty50 #Shorts"
        ),
        "publish_at": slot(4),
        "category": "Financial Mechanics",
        "beats": [
            {
                "text": "Before you risk chasing global AI stocks down 15 percent, why are funds rotating into India's 7.9 percent GDP?",
                "tag": "MOTILAL OSWAL DEC REPORT",
                "headline": "Capital Rotates To Domestic\nGrowth After Tech Pullback",
                "badge": "Q2 BEAT: 7.9% VS 7.2% RBI",
                "accent": GREEN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "7.9%",
                    "hero_label": "INDIA Q2 FY27 REAL GDP GROWTH (BEATING 7.2% RBI FORECAST)",
                    "cards": [
                        ("RBI CALL", "7.2%", "Consensus 7.6%"),
                        ("MFG GROWTH", "9.3%", "YoY Expansion"),
                        ("CONSTRUCTION", "9.8%", "YoY Expansion"),
                    ],
                },
            },
            {
                "text": "India's second-quarter real GDP accelerated to 7.9 percent, beating both consensus at 7.6 and the RBI's 7.2 percent estimate.",
                "tag": "MOSPI MACRO PRINT",
                "headline": "Real Output Beats Every\nMajor Forecast Track",
                "badge": "Q2 FY26-27 REAL GDP",
                "accent": CYAN,
                "visual": {
                    "kind": "bar_chart",
                    "chart_title": "India Q2 FY27 GDP & Sector Growth (% YoY)",
                    "labels": ["RBI Est", "Consensus", "Actual GDP", "Mfg YoY"],
                    "values": [7.2, 7.6, 7.9, 9.3],
                    "unit": "%",
                    "highlight_idx": 2,
                },
            },
            {
                "text": "Meanwhile, Motilal Oswal's December Eagle Eye report notes global AI and chip giants pulled back roughly 15 percent from peaks.",
                "tag": "VALUATION RESET",
                "headline": "Stretched Tech Multiples\nSpark Geographic Shift",
                "badge": "~15% GLOBAL AI PULLBACK",
                "accent": AMBER,
                "visual": {
                    "kind": "split_compare",
                    "left_title": "Global AI Trade",
                    "left_color": RED,
                    "left_points": ["Pulled back ~15% from highs", "Heavy capex payback scrutiny", "Crowded mega-cap positioning"],
                    "right_title": "India Growth Trade",
                    "right_color": GREEN,
                    "right_points": ["7.9% real GDP beat", "Broadening domestic earnings", "Strong foreign inflow magnet"],
                },
            },
            {
                "text": "Inside India's print, manufacturing jumped 9.3 percent and construction surged 9.8 percent on steady domestic capital spending.",
                "tag": "GROWTH ENGINES",
                "headline": "Factories & Infrastructure\nAnchor The Rotation",
                "badge": "9.8% CONSTRUCTION SURGE",
                "accent": BLUE,
                "visual": {
                    "kind": "flow_diagram",
                    "title": "How Capital Flows From Peak AI To India",
                    "nodes": [
                        ("Global Tech Profit-Taking", "Funds trim ~15% cooled semiconductor exposure", AMBER),
                        ("India Macro Surprise (7.9%)", "Manufacturing +9.3% & Construction +9.8%", BLUE),
                        ("Institutional Equity Inflows", "Capital rotates into Nifty & capex leaders", GREEN),
                    ],
                },
            },
            {
                "text": "Instead of paying peak multiples for one US AI trade, global institutions are diversifying into India's earnings breadth.",
                "tag": "PORTFOLIO STRATEGY",
                "headline": "Four Signals Behind The\nDecember Strategy Shift",
                "badge": "EAGLE EYE PLAYBOOK",
                "accent": PURPLE,
                "visual": {
                    "kind": "timeline_steps",
                    "title": "The December 2026 Rotation Sequence",
                    "steps": [
                        ("01. AI COOLING", "Global tech & chips slip ~15% off highs", RED),
                        ("02. GDP BEAT", "India posts 7.9% vs 7.2% RBI projection", GREEN),
                        ("03. REAL CAPEX", "Mfg 9.3% & construction 9.8% lead", BLUE),
                        ("04. FPI ROTATION", "Foreign funds diversify beyond US mega-cap", CYAN),
                    ],
                },
            },
            {
                "text": "Will India's domestic growth trade outrun global AI valuations in 2027? Watch our full macro breakdown pinned below.",
                "tag": "2027 ALLOCATION BET",
                "headline": "Growth Breadth Versus\nConcentrated Tech Risk",
                "badge": "FULL BREAKDOWN PINNED BELOW",
                "accent": CYAN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "9.8%",
                    "hero_label": "CONSTRUCTION & MANUFACTURING DRIVE NON-AI GROWTH",
                    "cards": [
                        ("GLOBAL AI", "-15%", "Off Peaks"),
                        ("INDIA GDP", "7.9%", "Q2 Surprise"),
                        ("FULL VIDEO", "Pinned Link", "Watch Deep-Dive"),
                    ],
                },
            },
        ],
    },
    {
        "id": "20261221_india_ai_datacenter_boom",
        "title": "Inside India's $4.5B AI Data Center Server Boom #Shorts",
        "tags": [
            "India data centers", "Neysa", "Yotta", "CtrlS", "Netweb Technologies",
            "AI servers India", "IndiaAI Mission", "sovereign cloud", "StackMetric"
        ],
        "description": (
            "India AI data centers scale toward 7.5 GW ($4.5B+ per 100 MW): CtrlS, Yotta, Neysa & Netweb. Full deep-dive -> [Pinned Link]\n\n"
            "Key takeaways:\n"
            "- Operational capacity pushed past 1.75-2 GW toward 7-7.5 GW projected by FY30\n"
            "- High-density 30-80 kW/rack liquid-cooled AI halls drive ₹39,000 Cr ($4.5B+) per 100 MW loaded\n"
            "- Four domestic leaders: CtrlS (GW campuses), Yotta (Shakti Cloud), Neysa (GPUaaS), Netweb (PLI Nvidia OEM servers)\n\n"
            "Full Deep-Dive Video: Watch our Indian sovereign compute breakdown pinned in comments on @stackmetric\n"
            "Weekly Brief (Newsletter): [Placeholder: stackmetric.substack.com]\n"
            "Research Stack (Affiliate): [Placeholder: partner-tool-link] (FTC Disclosure: may earn a commission at no extra cost)\n"
            "AI Disclosure: Voiceover and motion charts assisted by AI tools.\n\n"
            "Who wins bigger: server OEMs or data center landlords? Comment below!\n"
            "Follow @stackmetric for visual fintech & AI architecture breakdowns.\n"
            "#IndiaAI #DataCenters #Netweb #SovereignCloud #Shorts"
        ),
        "publish_at": slot(5),
        "category": "Tech Economics",
        "beats": [
            {
                "text": "Before you assume AI compute stays in America, why is India risking 4.5 billion dollars per 100 megawatt site?",
                "tag": "SOVEREIGN AI CAPEX",
                "headline": "Four Domestic Players Scale\nToward 7.5 GW Capacity",
                "badge": "100 MW SITE: UP TO ₹39,000 CR",
                "accent": CYAN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "7.5 GW",
                    "hero_label": "PROJECTED INDIA DATA CENTER CAPACITY BY FY30 (FROM ~2 GW)",
                    "cards": [
                        ("TODAY", "~2.0 GW", "Operational"),
                        ("100 MW COST", "$4.5B+", "GPUs + Grid"),
                        ("RACK DENSITY", "30-80 kW", "Liquid Cooled"),
                    ],
                },
            },
            {
                "text": "India's operational capacity has crossed 1.75 toward 2 gigawatts, with forecasts climbing to 7.5 gigawatts by fiscal 2030.",
                "tag": "CAPACITY TRAJECTORY",
                "headline": "Power Footprint Poised To\nMore Than Triple By FY30",
                "badge": "INDIAAI + DATA RESIDENCY",
                "accent": GREEN,
                "visual": {
                    "kind": "bar_chart",
                    "chart_title": "India Data Center Capacity Expansion (GW)",
                    "labels": ["Today (~2 GW)", "FY30 Low", "FY30 High"],
                    "values": [2.0, 7.0, 7.5],
                    "unit": " GW",
                    "highlight_idx": 2,
                },
            },
            {
                "text": "A single 100 megawatt AI facility with 30 to 80 kilowatt liquid-cooled racks can cost 39,000 crore rupees fully loaded.",
                "tag": "INFRASTRUCTURE COST",
                "headline": "Dense GPU Racks Redefine\nFacility Capital Intensity",
                "badge": "30-80 KW LIQUID-COOLED RACKS",
                "accent": AMBER,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "₹39,000 Cr",
                    "hero_label": "ESTIMATED FULLY LOADED 100 MW AI FACILITY COST ($4.5B+)",
                    "cards": [
                        ("POWER LOAD", "100 MW", "AI-Ready Site"),
                        ("DOLLAR EQUIV", "$4.5B+", "Servers + Power"),
                        ("THERMAL", "Liquid", "30-80 kW/Rack"),
                    ],
                },
            },
            {
                "text": "CtrlS and Yotta anchor gigawatt campuses and Shakti Cloud, while Neysa scales localized GPU-as-a-Service clusters.",
                "tag": "THE 4-PLAYER STACK",
                "headline": "From Real Estate Halls To\nSovereign GPU Clusters",
                "badge": "CTRLS + YOTTA + NEYSA + NETWEB",
                "accent": BLUE,
                "visual": {
                    "kind": "flow_diagram",
                    "title": "India's Four-Layer Sovereign AI Compute Stack",
                    "nodes": [
                        ("CtrlS & Yotta (Shakti Cloud)", "GW campuses, power substations & liquid cooling", BLUE),
                        ("Neysa (Velocis & Tytan)", "GPU-as-a-Service clusters on Nvidia & AMD", CYAN),
                        ("Netweb Technologies (OEM)", "PLI-backed domestic Tyrone AI rack servers", GREEN),
                    ],
                },
            },
            {
                "text": "Meanwhile, Netweb Technologies rides India's IT hardware PLI scheme as a domestic Nvidia OEM building rack-scale AI servers.",
                "tag": "LOCAL MANUFACTURING",
                "headline": "Facility Landlords Versus\nDomestic Server Makers",
                "badge": "IT HARDWARE PLI TAILWIND",
                "accent": PURPLE,
                "visual": {
                    "kind": "split_compare",
                    "left_title": "Infrastructure & Cloud",
                    "left_color": BLUE,
                    "left_points": ["CtrlS GW campuses + Yotta GPU", "Neysa localized GPUaaS cloud", "Heavy land, power & cooling capex"],
                    "right_title": "Domestic Server OEM",
                    "right_color": GREEN,
                    "right_points": ["Netweb local Nvidia OEM partner", "Tyrone rack-scale AI systems", "Backed by India IT Hardware PLI"],
                },
            },
            {
                "text": "Are India's server makers or data center landlords the smarter bet? Watch our full infrastructure breakdown pinned below.",
                "tag": "CAPEX WINNER?",
                "headline": "Every AI Model Needs\nPower, Cooling & Racks",
                "badge": "FULL BREAKDOWN PINNED BELOW",
                "accent": CYAN,
                "visual": {
                    "kind": "timeline_steps",
                    "title": "Where Sovereign AI Capex Flows Next",
                    "steps": [
                        ("01. GRID & LAND", "Substations & Tier-4 halls (CtrlS, Yotta)", BLUE),
                        ("02. LIQUID COOLING", "30-80 kW rack thermal upgrades", AMBER),
                        ("03. LOCAL SERVERS", "PLI AI racks & GPUaaS (Netweb, Neysa)", GREEN),
                        ("04. FULL VIDEO", "Deep-dive link pinned in comments below", CYAN),
                    ],
                },
            },
        ],
    },
    {
        "id": "20261221_copilot_xcode_ai_stack",
        "title": "GitHub Copilot Hits Apple Xcode 27.3: Who Wins? #Shorts",
        "tags": [
            "GitHub Copilot", "Apple Xcode 27.3", "macOS Tahoe", "AI coding",
            "iOS developer", "coding agents", "developer tools", "StackMetric"
        ],
        "description": (
            "GitHub Copilot hit GA inside Apple Xcode 27.3 (macOS Tahoe 26.6+) in Dec 2026. Full AI stack breakdown -> [Pinned Link]\n\n"
            "Key takeaways:\n"
            "- Built straight into Xcode 27.3 (Settings > Intelligence) with zero beta builds or companion apps needed\n"
            "- Supports Individual, Business, and Enterprise Copilot plans for multi-file edits, builds, and tests\n"
            "- Apple controls the OS & IDE distribution gate while GitHub monetizes recurring seat subscriptions\n\n"
            "Full Deep-Dive Video: Watch our AI developer stack economics breakdown pinned in comments on @stackmetric\n"
            "Weekly Brief (Newsletter): [Placeholder: stackmetric.substack.com]\n"
            "Research Stack (Affiliate): [Placeholder: partner-tool-link] (FTC Disclosure: may earn a commission at no extra cost)\n"
            "AI Disclosure: Voiceover and motion charts assisted by AI tools.\n\n"
            "Will native Copilot inside Xcode squeeze third-party iOS coding tools? Comment below!\n"
            "Follow @stackmetric for visual fintech & AI architecture breakdowns.\n"
            "#GitHubCopilot #Xcode #AppleDev #AICoding #Shorts"
        ),
        "publish_at": slot(6),
        "category": "Tech Economics",
        "beats": [
            {
                "text": "If you ship Apple apps, Xcode 27.3 just killed extension friction before third-party tools could stop it. What changed?",
                "tag": "DEC 2026 IDE SHIFT",
                "headline": "Native Multi-File Agents\nLand Inside macOS Tahoe",
                "badge": "ALL COPILOT TIERS SUPPORTED",
                "accent": CYAN,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "XCODE 27.3",
                    "hero_label": "GITHUB COPILOT GENERAL AVAILABILITY IN APPLE'S IDE",
                    "cards": [
                        ("ACTIVATION", "Built-In", "Settings > Intel."),
                        ("WORKFLOW", "Agentic", "Multi-File + Tests"),
                        ("PLANS", "All 3", "Indiv / Biz / Ent"),
                    ],
                },
            },
            {
                "text": "After a November preview, GitHub and Apple moved native Copilot integration to general availability on Xcode 27.3 and macOS Tahoe.",
                "tag": "FROM PREVIEW TO GA",
                "headline": "No Beta Xcode Or Side\nCompanion App Required",
                "badge": "MACOS TAHOE 26.6+ REQUIRED",
                "accent": GREEN,
                "visual": {
                    "kind": "timeline_steps",
                    "title": "GitHub Copilot Native Xcode Rollout",
                    "steps": [
                        ("NOV 2026 PREVIEW", "Initial public preview inside Apple IDE", BLUE),
                        ("DEC 2026 GA", "Ships in stable Xcode 27.3 release", GREEN),
                        ("OS REQUIREMENT", "Requires macOS Tahoe 26.6 or later", AMBER),
                        ("ONE-CLICK SETUP", "Xcode > Settings > Intelligence", CYAN),
                    ],
                },
            },
            {
                "text": "Inside Xcode's coding assistant panel, Copilot agents now edit multiple files, trigger builds, and run tests autonomously.",
                "tag": "AGENTIC LOOP",
                "headline": "Prompts Turn Into Multi-File\nEdits, Builds & Tests",
                "badge": "NATIVE XCODE TOOL ACCESS",
                "accent": BLUE,
                "visual": {
                    "kind": "flow_diagram",
                    "title": "How Native Copilot Agents Work In Xcode 27.3",
                    "nodes": [
                        ("Natural Language Prompt", "Developer describes feature or bug inside panel", CYAN),
                        ("Multi-File Codebase Edits", "Agent explores project & modifies Swift files", BLUE),
                        ("Autonomous Build & Test", "Invokes native Xcode tools to verify passes", GREEN),
                    ],
                },
            },
            {
                "text": "Teams get native coverage across Individual, Business, and Enterprise plans, while legacy extensions remain optional for custom workflows.",
                "tag": "STACK CONSOLIDATION",
                "headline": "Default IDE Distribution\nRaises The Bar For Plugins",
                "badge": "INDIVIDUAL, BUSINESS & ENTERPRISE",
                "accent": AMBER,
                "visual": {
                    "kind": "split_compare",
                    "left_title": "Before: Extension Hacks",
                    "left_color": RED,
                    "left_points": ["Extra companion app installs", "Beta Xcode build friction", "Disconnected build/test loops"],
                    "right_title": "Now: Native Xcode 27.3",
                    "right_color": GREEN,
                    "right_points": ["Zero companion app for core use", "Direct build & test execution", "All 3 Copilot tiers supported"],
                },
            },
            {
                "text": "Look at the stack economics: Apple gates OS and IDE distribution, while GitHub captures recurring seat revenue across iOS teams.",
                "tag": "PLATFORM ECONOMICS",
                "headline": "Apple Owns The IDE Gate;\nGitHub Monetizes Seats",
                "badge": "WHO CAPTURES THE MARGIN?",
                "accent": PURPLE,
                "visual": {
                    "kind": "kpi_hero",
                    "hero": "IDE + SEAT",
                    "hero_label": "DISTRIBUTION GATEKEEPER MEETS RECURRING AI SEAT REVENUE",
                    "cards": [
                        ("APPLE MOAT", "Tahoe 26.6+", "Locks Mac + IDE"),
                        ("GITHUB MOAT", "Seat Billing", "Copilot Tiers"),
                        ("LEGACY EXT", "Optional", "Next Edit Alt"),
                    ],
                },
            },
            {
                "text": "Will native Copilot inside Xcode squeeze out third-party iOS coding tools? Watch our full AI stack breakdown pinned below.",
                "tag": "DEVELOPER VERDICT",
                "headline": "Native Convenience Versus\nIndependent Coding IDEs",
                "badge": "FULL BREAKDOWN PINNED BELOW",
                "accent": CYAN,
                "visual": {
                    "kind": "bar_chart",
                    "chart_title": "Core Native Setup Steps: Legacy vs Xcode 27.3",
                    "labels": ["Beta + Side App", "Native Settings"],
                    "values": [3, 1],
                    "unit": " step",
                    "highlight_idx": 1,
                },
            },
        ],
    },
]

# Keep backward-compatible script property expected across pipeline scripts.
# When STACKMETRIC_AUTO=1 or STACKMETRIC_CONFIG is set, load daily auto-generated JSON instead.
def _load_source_reels():
    import json
    import os
    from pathlib import Path

    cfg_env = os.environ.get("STACKMETRIC_CONFIG", "").strip()
    auto_path = Path(__file__).resolve().parent / "generated_reels.json"
    src_path = Path(cfg_env) if cfg_env else (auto_path if os.environ.get("STACKMETRIC_AUTO") == "1" else None)
    if src_path is None or not src_path.is_file():
        return RAW_REELS

    loaded = json.loads(src_path.read_text(encoding="utf-8"))
    for reel in loaded:
        for b in reel.get("beats", []):
            if isinstance(b.get("accent"), list):
                b["accent"] = tuple(b["accent"])
            vis = b.get("visual") or {}
            for key in ("left_color", "right_color"):
                if isinstance(vis.get(key), list):
                    vis[key] = tuple(vis[key])
            if isinstance(vis.get("cards"), list):
                vis["cards"] = [tuple(c) for c in vis["cards"]]
            for seq_key in ("nodes", "steps"):
                if isinstance(vis.get(seq_key), list):
                    vis[seq_key] = [(x[0], x[1], tuple(x[2])) for x in vis[seq_key]]
    return loaded


REELS = []
for _r in _load_source_reels():
    r = dict(_r)
    r["script"] = " ".join(b["text"] for b in r["beats"])
    REELS.append(r)

"""
Step 0: Autonomous news fetcher + Gemini JSON planner for StackMetric YouTube Shorts.
Pulls live Tech/AI/Fintech RSS headlines, skips already-covered topics, picks the
strongest data-driven story, and builds a verified 6-beat config matching 4_prepare_assets.py.

Usage:
  py reels_pipeline/0_fetch_news.py [--dry-run] [--mark-seen] [--output reels_pipeline/generated_reels.json]
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
DEFAULT_OUT = BASE / "generated_reels.json"
SEEN_PATH = BASE / "seen_news.json"
UPLOAD_LOG_PATH = BASE / "upload_log.json"

PALETTE = {
    "CYAN": [0, 229, 255],
    "GREEN": [34, 197, 94],
    "RED": [239, 68, 68],
    "AMBER": [245, 158, 11],
    "BLUE": [59, 130, 246],
    "PURPLE": [168, 85, 247],
}
VALID_KINDS = {"kpi_hero", "bar_chart", "line_trend", "flow_diagram", "split_compare", "timeline_steps"}
GEMINI_MODELS = ("gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-flash-latest", "gemini-flash-lite-latest")

RSS_FEEDS = [
    ("TechCrunch", "https://techcrunch.com/feed/"),
    ("CNBC-Tech", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=19854910"),
    ("GoogleNews-AI", "https://news.google.com/rss/search?q=AI+infrastructure+OR+OpenAI+OR+Anthropic+OR+Nvidia+revenue&hl=en-US&gl=US&ceid=US:en"),
    ("GoogleNews-Chips-Cloud", "https://news.google.com/rss/search?q=Nvidia+OR+TSMC+OR+AMD+OR+Broadcom+data+center&hl=en-US&gl=US&ceid=US:en"),
    ("GoogleNews-Fintech-India", "https://news.google.com/rss/search?q=RBI+fintech+OR+UPI+OR+India+semiconductor+OR+data+center+investment&hl=en-IN&gl=IN&ceid=IN:en"),
    ("HackerNews", "https://hnrss.org/frontpage?count=15"),
]


def load_dotenv(env_path: Path) -> None:
    if not env_path.is_file():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def clean_html(text: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", text or "")
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt[:320]


def norm_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(w) > 2}


def load_seen() -> dict:
    if SEEN_PATH.is_file():
        try:
            data = json.loads(SEEN_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return {"hashes": data.get("hashes", []), "titles": data.get("titles", [])}
        except Exception:
            pass
    return {"hashes": [], "titles": []}


def already_covered(title: str, url: str, seen: dict, past_titles: list[str]) -> bool:
    h = hashlib.sha256((url or title).encode("utf-8")).hexdigest()[:16]
    if h in seen.get("hashes", []):
        return True
    cand = norm_words(title)
    if not cand:
        return True
    for old in list(seen.get("titles", [])) + past_titles:
        ow = norm_words(old)
        if ow and len(cand & ow) / max(1, min(len(cand), len(ow))) >= 0.60:
            return True
    return False


BAD_DOMAINS = ("shattered.io", "einpresswire.com", "accesswire.com", "globenewswire.com")
VIRAL_ENTITIES = {
    "nvidia", "nvda", "openai", "apple", "google", "alphabet", "tesla", "spacex",
    "meta", "microsoft", "amazon", "anthropic", "rbi", "upi", "india", "bitcoin", "tsmc", "amd",
}
VIRAL_TRIGGERS = (
    "$", "₹", "%", "billion", "million", "trillion", "crore", "ban", "curbs",
    "lawsuit", "settlement", "surge", "plunge", "crash", "drop", "double", "cut",
    "warn", "warning", "risk", "trap", "secret", "bill", "tariff", "tax", "audit", "delay",
)


def viral_score(item: dict) -> int:
    """Rank news candidates by VVSA / viral economics triggers (numbers + top entities + conflict)."""
    txt = f"{item.get('title', '')} {item.get('summary', '')}".lower()
    score = 0
    if re.search(r"(\$|₹|\d+%|\b\d+\s*(billion|million|trillion|crore|b|m)\b)", txt):
        score += 25
    score += 12 * sum(1 for ent in VIRAL_ENTITIES if re.search(rf"\b{re.escape(ent)}\b", txt))
    score += 8 * sum(1 for trig in VIRAL_TRIGGERS if trig in txt)
    if item.get("source") in ("HackerNews", "CNBC-Tech", "TechCrunch"):
        score += 6
    return score


def primary_entities(text: str) -> set[str]:
    low = (text or "").lower()
    return {ent for ent in VIRAL_ENTITIES if re.search(rf"\b{re.escape(ent)}\b", low)}


def fetch_candidates(seen: dict, past_titles: list[str]) -> list[dict]:
    items = []
    headers = {"User-Agent": "StackMetricNewsBot/1.0"}
    for source, url in RSS_FEEDS:
        try:
            resp = httpx.get(url, headers=headers, timeout=15, follow_redirects=True)
            resp.raise_for_status()
            root = ET.fromstring(resp.text)
            for item in root.findall(".//item")[:8]:
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                desc = clean_html(item.findtext("description") or "")
                pub = (item.findtext("pubDate") or "").strip()
                if not title or any(bd in link.lower() for bd in BAD_DOMAINS) or already_covered(title, link, seen, past_titles):
                    continue
                row = {
                    "source": source,
                    "title": title,
                    "link": link,
                    "summary": desc,
                    "pubDate": pub,
                }
                row["_score"] = viral_score(row)
                items.append(row)
        except Exception as e:
            print(f"  WARN feed {source}: {e}", flush=True)
    items.sort(key=lambda x: x["_score"], reverse=True)
    for row in items:
        row.pop("_score", None)
    return items[:28]


def next_publish_slot(extra_taken_iso: list[str] | None = None, slot_mode: str = "daily2") -> str:
    """Pick next open prime daily slot (max 2 Shorts/day, >=4h apart, starting today for latest news)."""
    now = datetime.now(timezone.utc)
    existing_dts: list[datetime] = []
    for raw_iso in (extra_taken_iso or []):
        try:
            existing_dts.append(datetime.fromisoformat(raw_iso.replace("Z", "+00:00")))
        except Exception:
            pass
    if UPLOAD_LOG_PATH.is_file():
        try:
            log = json.loads(UPLOAD_LOG_PATH.read_text(encoding="utf-8"))
            for row in log:
                pa = (row.get("publish_at") or "").strip()
                if pa:
                    try:
                        existing_dts.append(datetime.fromisoformat(pa.replace("Z", "+00:00")))
                    except Exception:
                        pass
        except Exception:
            pass

    if slot_mode == "queue-after":
        taken_dates = {dt.strftime("%Y-%m-%d") for dt in existing_dts}
        cand = datetime(now.year, now.month, now.day, 13, 30, 0, tzinfo=timezone.utc)
        if cand <= now + timedelta(minutes=30):
            cand += timedelta(days=1)
        while cand.strftime("%Y-%m-%d") in taken_dates:
            cand += timedelta(days=1)
        return cand.strftime("%Y-%m-%dT%H:%M:%SZ")

    # daily2: 07:30 UTC (13:00 IST) + 14:30 UTC (20:00 IST), fallback 19:00 UTC (00:30 IST) if 13:30 UTC exists
    daily_slots = ((7, 30), (14, 30), (19, 0))
    for day_offset in range(0, 45):
        day_base = datetime(now.year, now.month, now.day, tzinfo=timezone.utc) + timedelta(days=day_offset)
        day_events = [dt for dt in existing_dts if dt.date() == day_base.date()]
        if len(day_events) >= 2:
            continue
        for hh, mm in daily_slots:
            cand = day_base.replace(hour=hh, minute=mm, second=0, microsecond=0)
            if cand <= now + timedelta(minutes=20):
                continue
            if any(abs((cand - dt).total_seconds()) < 4 * 3600 for dt in existing_dts):
                continue
            return cand.strftime("%Y-%m-%dT%H:%M:%SZ")
    return (now + timedelta(days=1)).replace(hour=7, minute=30, second=0, microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def call_gemini(api_key: str, candidates: list[dict], publish_at: str) -> dict:
    today_ymd = datetime.now(timezone.utc).strftime("%Y%m%d")
    prompt = f"""You are the lead content producer for StackMetric (@stackmetric), a data-driven Tech Economics, AI Infrastructure, and Fintech YouTube Shorts channel.

Pick the SINGLE highest-impact, most authoritative, data-rich story from these live headlines (prefer reputable outlets like Bloomberg, CNBC, TechCrunch, Livemint, Economic Times, Yahoo Finance, TradingView; skip dubious/spam blogs or duplicate companies already well-covered):
{json.dumps(candidates, indent=2)}

Return ONE JSON object (no markdown fences) for a punchy 28-36 second high-retention YouTube Short with this exact schema:
{{
  "picked_source_title": "<exact title from candidates>",
  "picked_source_link": "<exact link from candidates>",
  "id": "{today_ymd}_<short_snake_slug_max_20_chars>",
  "title": "<mobile-safe <58 char core curiosity + concrete metric title + #Shorts, max 72 chars total>",
  "description": "<StackMetric Daily Brief — <100 char hook verdict> Subscribe for daily 30s AI & fintech breakdowns!\\n\\nKey takeaways:\\n- bullet 1\\n- bullet 2\\n- bullet 3\\n\\nDebate: <short polarizing 1-line question>?\\nAI Disclosure: Voiceover and motion charts assisted by AI tools.\\nMore Breakdowns: youtube.com/@stackmetric/shorts\\n#Tag1 #Tag2 #Tag3 #Shorts>",
  "tags": ["Tag1", "Tag2", "Tag3", "Tag4", "Tag5", "StackMetric"],
  "category": "Tech Economics",
  "beats": [
    {{
      "text": "<11-18 crisp spoken words; Beat 1 MUST name the entity + shock metric in the first 5 words — NO throat-clearing intros>",
      "tag": "<UPPERCASE 2-4 WORD PILL>",
      "headline": "<Line 1 max 24 chars>\\n<Line 2 max 24 chars>",
      "badge": "<UPPERCASE METRIC PILL max 28 chars>",
      "accent": "CYAN",
      "visual": {{ ... }}
    }}
  ]
}}

STRICT VIRAL, SUBSCRIBER & RETENTION RULES:
1. "beats" MUST contain EXACTLY 6 beats:
   - Beat 1 (0-3s VVSA Shock Hook): Drop entity + dollar/conflict figure inside the first 5 words using contrarian/loss-aversion tension (NEVER "The latest report says..."). Pair with crisp concrete hero ("$10M", "-60%", "vs $0" — NEVER generic "100%", "DATA", "INFO", "NEW", "SIGNING").
   - Beat 2-3 (Mechanism + Escalation): Concrete mechanism & real numbers from the news.
   - Beat 4 (Pattern Interrupt / Catch): Contrarian shift ("Wait—here is the hidden catch..." / margin trap) to stop mid-video swipe.
   - Beat 5 (Financial Winner/Loser): Who wins or loses money right now.
   - Beat 6 (Seamless Loop + Comment Trigger): Spoken audio MUST smoothly loop back into Beat 1's opening premise (e.g. ending on an open causal bridge like "...which explains the exact shock hit..." and NEVER "Follow StackMetric" or "Subscribe now"). Put a 2-sided polarizing debate question in Beat 6's "badge" (e.g., "OVERVALUED OR FAIR? COMMENT", "SMART BET OR TRAP? COMMENT") to drive comment replies during loop replay!
2. Packaging Lint: "title" core before "#Shorts" <= 58 chars (total <= 72 chars) so mobile Shorts shelves never truncate the hook, max 2 ALL-CAPS words in title.
3. Never repeat the same "visual.kind" twice in a row. Allowed "accent" names: "CYAN", "GREEN", "RED", "AMBER", "BLUE", "PURPLE".
4. Allowed "visual" objects (STRICT FACTUAL GROUNDING: NEVER invent numbers, fake rivals like "Rival A", generic "100%", or alter currency units! Only use "bar_chart" or "line_trend" when 2+ real numeric data points appear verbatim in the headline/summary above; otherwise use "flow_diagram", "split_compare", "timeline_steps", or text/contrast "kpi_hero" cards):
   - {{"kind":"kpi_hero","hero":"$4.5B","hero_label":"SHORT UPPERCASE LABEL","cards":[["LBL1","VAL1","Sub1"],["LBL2","VAL2","Sub2"],["LBL3","VAL3","Sub3"]]}} (exactly 3 cards)
   - {{"kind":"bar_chart","chart_title":"Short Chart Title","labels":["A","B","C"],"values":[10,25,40],"unit":"%","highlight_idx":2}} (3-4 bars, numeric values from story)
   - {{"kind":"line_trend","chart_title":"Short Trend Title","x_labels":["2024","2025","2026"],"values":[12,28,45],"unit":"$B","threshold":30,"threshold_label":"Break-Even"}} (3-5 points from story)
   - {{"kind":"flow_diagram","title":"Short Architecture Flow","nodes":[["Step 1 Title","Short subtitle","CYAN"],["Step 2 Title","Short subtitle","AMBER"],["Step 3 Title","Short subtitle","GREEN"]]}} (EXACTLY 3 nodes)
   - {{"kind":"split_compare","left_title":"OLD MODEL","left_color":"RED","left_points":["Point 1","Point 2"],"right_title":"NEW SHIFT","right_color":"GREEN","right_points":["Point 1","Point 2"]}} (2-3 short points per side, <=42 chars each)
   - {{"kind":"timeline_steps","title":"Short Rollout Timeline","steps":[["Q1","Milestone one","CYAN"],["Q2","Milestone two","BLUE"],["Q3","Milestone three","GREEN"]]}} (EXACTLY 3 steps)
4. Total spoken length across all 6 beats: 78-102 words (~28-36 seconds at +10% pace). Double-check spelling on all headlines/badges.
5. Include "#Shorts" in "title" and keep title <= 95 chars. No '<' or '>' characters anywhere.
6. Set "publish_at" to "{publish_at}" (returned verbatim or ignored since we set it).
"""
    last_err = None
    for model in GEMINI_MODELS:
        for attempt in (1, 2):
            try:
                resp = httpx.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    params={"key": api_key},
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {
                            "temperature": 0.35,
                            "responseMimeType": "application/json",
                        },
                    },
                    timeout=60,
                )
                if resp.status_code in (429, 503) and attempt == 1:
                    time.sleep(3)
                    continue
                if resp.status_code >= 400:
                    last_err = f"{model} HTTP {resp.status_code}: {resp.text[:240]}"
                    print(f"  WARN Gemini {last_err}", flush=True)
                    break
                body = resp.json()
                txt = body["candidates"][0]["content"]["parts"][0]["text"]
                data = json.loads(txt)
                print(f"  OK Gemini planned story using {model}", flush=True)
                return data
            except Exception as e:
                last_err = f"{model}: {e}"
                print(f"  WARN Gemini {last_err}", flush=True)
                break
    raise RuntimeError(f"All Gemini models failed: {last_err}")


def color_rgb(name_or_rgb, default="CYAN") -> list[int]:
    if isinstance(name_or_rgb, (list, tuple)) and len(name_or_rgb) == 3:
        return [int(c) for c in name_or_rgb]
    return PALETTE.get(str(name_or_rgb).upper(), PALETTE[default])


def normalize_visual(vis: dict, idx: int) -> dict:
    kind = vis.get("kind", "kpi_hero")
    if kind not in VALID_KINDS:
        kind = "kpi_hero"

    if kind == "kpi_hero":
        cards = []
        for c in (vis.get("cards") or [])[:3]:
            if isinstance(c, (list, tuple)) and len(c) >= 3:
                cards.append([str(c[0])[:18], str(c[1])[:16], str(c[2])[:20]])
        while len(cards) < 3:
            cards.append(["METRIC", "LIVE", "Tracked"])
        return {
            "kind": "kpi_hero",
            "hero": str(vis.get("hero") or "NEW")[:14],
            "hero_label": str(vis.get("hero_label") or "KEY MARKET METRIC")[:54].upper(),
            "cards": cards,
        }

    if kind == "bar_chart":
        labels = [str(x)[:16] for x in (vis.get("labels") or ["Prev", "Now", "Target"])[:4]]
        vals = [float(v) for v in (vis.get("values") or [10, 20, 30])[:len(labels)]]
        while len(vals) < len(labels):
            vals.append(1.0)
        if all(v == 0 for v in vals):
            vals[-1] = 1.0
        hi = int(vis.get("highlight_idx", len(vals) - 1)) % len(vals)
        return {
            "kind": "bar_chart",
            "chart_title": str(vis.get("chart_title") or "Market Breakdown")[:48],
            "labels": labels,
            "values": vals,
            "unit": str(vis.get("unit") or "")[:6],
            "highlight_idx": hi,
        }

    if kind == "line_trend":
        xl = [str(x)[:12] for x in (vis.get("x_labels") or ["T-2", "T-1", "Now"])[:5]]
        vals = [float(v) for v in (vis.get("values") or [10, 15, 22])[:len(xl)]]
        while len(vals) < len(xl):
            vals.append(vals[-1] if vals else 1.0)
        out = {
            "kind": "line_trend",
            "chart_title": str(vis.get("chart_title") or "Growth Trajectory")[:48],
            "x_labels": xl,
            "values": vals,
            "unit": str(vis.get("unit") or "")[:6],
        }
        if vis.get("threshold") is not None:
            out["threshold"] = float(vis["threshold"])
            out["threshold_label"] = str(vis.get("threshold_label") or "Benchmark")[:22]
        return out

    if kind == "flow_diagram":
        nodes = []
        for n in (vis.get("nodes") or [])[:3]:
            if isinstance(n, (list, tuple)) and len(n) >= 3:
                nodes.append([str(n[0])[:30], str(n[1])[:46], color_rgb(n[2])])
        while len(nodes) < 3:
            nodes.append(["Step", "Execution milestone", PALETTE["CYAN"]])
        return {
            "kind": "flow_diagram",
            "title": str(vis.get("title") or "System Flow")[:44],
            "nodes": nodes,
        }

    if kind == "split_compare":
        lp = [str(x)[:48] for x in (vis.get("left_points") or ["Legacy approach", "Higher friction"])[:3]]
        rp = [str(x)[:48] for x in (vis.get("right_points") or ["New architecture", "Faster rollout"])[:3]]
        return {
            "kind": "split_compare",
            "left_title": str(vis.get("left_title") or "BEFORE")[:18],
            "left_color": color_rgb(vis.get("left_color"), "RED"),
            "left_points": lp,
            "right_title": str(vis.get("right_title") or "AFTER")[:18],
            "right_color": color_rgb(vis.get("right_color"), "GREEN"),
            "right_points": rp,
        }

    steps = []
    for s in (vis.get("steps") or [])[:3]:
        if isinstance(s, (list, tuple)) and len(s) >= 3:
            steps.append([str(s[0])[:24], str(s[1])[:46], color_rgb(s[2])])
    while len(steps) < 3:
        steps.append(["NEXT", "Rollout phase", PALETTE["BLUE"]])
    return {
        "kind": "timeline_steps",
        "title": str(vis.get("title") or "Rollout Roadmap")[:44],
        "steps": steps,
    }


def validate_and_normalize(raw: dict, publish_at: str) -> tuple[dict, str, str]:
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    slug = re.sub(r"[^a-z0-9_]+", "_", str(raw.get("id") or "auto_story").lower()).strip("_")
    if not slug.startswith(today):
        slug = f"{today}_{slug}"
    slug = slug[:30].rstrip("_")

    title = re.sub(r"[<>]", "", str(raw.get("title") or "Tech & Market Breakdown #Shorts")).strip()
    if "#Shorts" not in title and "#shorts" not in title:
        title = title[:92].rstrip() + " #Shorts"
    title = title[:100]

    desc = re.sub(r"[<>]", "", str(raw.get("description") or "")).strip()
    if "@stackmetric" not in desc:
        desc += "\n\nFollow @stackmetric for visual fintech & AI architecture breakdowns."
    if "AI Disclosure:" not in desc:
        desc += "\nAI Disclosure: Voiceover and motion charts assisted by AI tools."
    if len(desc) < 130:
        desc = f"{title}\n\n{desc}\n#TechEconomics #AI #Fintech #Shorts"

    tags = [re.sub(r"[<>]", "", str(t)).strip() for t in (raw.get("tags") or []) if str(t).strip()]
    if "StackMetric" not in tags:
        tags.append("StackMetric")
    tags = tags[:9]

    raw_beats = raw.get("beats") or []
    if len(raw_beats) != 6:
        raise ValueError(f"Expected exactly 6 beats, got {len(raw_beats)}")

    beats = []
    acc_cycle = ["CYAN", "GREEN", "AMBER", "BLUE", "PURPLE", "CYAN"]
    for i, b in enumerate(raw_beats):
        txt = re.sub(r"\s+", " ", re.sub(r"[<>]", "", str(b.get("text") or ""))).strip()
        if len(txt.split()) < 6:
            raise ValueError(f"Beat {i+1} speech too short: {txt!r}")
        hl_lines = [ln.strip()[:28] for ln in str(b.get("headline") or "Key Shift").splitlines() if ln.strip()]
        headline = "\n".join(hl_lines[:2]) if hl_lines else "Key Market Shift"
        badge = str(b.get("badge") or "STACKMETRIC DATA")[:32].upper()
        if i == 5 and any(k in badge for k in ("SUBSCRIBE", "FOLLOW")):
            badge = "SMART PLAY OR TRAP? COMMENT"
        beats.append({
            "text": txt,
            "tag": str(b.get("tag") or "STACKMETRIC")[:28].upper(),
            "headline": headline,
            "badge": badge,
            "accent": color_rgb(b.get("accent"), acc_cycle[i % len(acc_cycle)]),
            "visual": normalize_visual(b.get("visual") or {}, i),
        })

    reel = {
        "id": slug,
        "title": title,
        "description": desc,
        "tags": tags,
        "publish_at": publish_at,
        "category": str(raw.get("category") or "Tech Economics"),
        "beats": beats,
    }
    return reel, str(raw.get("picked_source_title") or title), str(raw.get("picked_source_link") or "")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Do not update seen_news.json")
    parser.add_argument("--mark-seen", action="store_true", help="Persist chosen news item(s) to seen_news.json")
    parser.add_argument("--count", type=int, default=1, help="Number of Shorts to generate (1-7)")
    parser.add_argument("--slot-mode", default="daily2", choices=["daily2", "queue-after"], help="Scheduling mode: daily2 (2 prime daily slots starting today) or queue-after")
    parser.add_argument("--output", default=str(DEFAULT_OUT), help="Output JSON config path")
    args = parser.parse_args()

    count = max(1, min(7, args.count))
    load_dotenv(ROOT / ".env")
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY environment variable.")

    seen = load_seen()
    past_titles = []
    if UPLOAD_LOG_PATH.is_file():
        try:
            past_titles = [e.get("title", "") for e in json.loads(UPLOAD_LOG_PATH.read_text(encoding="utf-8"))]
        except Exception:
            pass

    candidates = fetch_candidates(seen, past_titles)
    if not candidates:
        raise RuntimeError("No fresh unseen RSS headlines fetched.")
    print(f"Fetched {len(candidates)} fresh news candidates (target batch={count}, slot_mode={args.slot_mode}).", flush=True)

    reels_out = []
    picked_records = []
    taken_isos: list[str] = []
    used_ids: set[str] = set()
    used_entities: set[str] = set()
    batch_seen = {"hashes": list(seen["hashes"]), "titles": list(seen["titles"])}

    for idx in range(count):
        avail = [c for c in candidates if not already_covered(c["title"], c["link"], batch_seen, past_titles)]
        diverse_avail = [c for c in avail if not (primary_entities(c["title"]) & used_entities)]
        pool = diverse_avail if len(diverse_avail) >= 3 else avail
        if not pool:
            if idx == 0:
                raise RuntimeError("No unseen candidates available.")
            print(f"  STOP batch at {idx}/{count}: exhausted distinct fresh candidates.", flush=True)
            break

        publish_at = next_publish_slot(extra_taken_iso=taken_isos, slot_mode=args.slot_mode)
        raw_plan = call_gemini(api_key, pool[:16], publish_at)
        reel, src_title, src_link = validate_and_normalize(raw_plan, publish_at)

        base_id = reel["id"]
        while reel["id"] in used_ids:
            reel["id"] = f"{base_id[:27]}_{idx + 1}"
        used_ids.add(reel["id"])
        taken_isos.append(publish_at)
        used_entities.update(primary_entities(src_title))
        reels_out.append(reel)
        picked_records.append((src_title, src_link))

        h = hashlib.sha256((src_link or src_title).encode("utf-8")).hexdigest()[:16]
        batch_seen["hashes"].append(h)
        batch_seen["titles"].append(src_title)
        print(f"  [{idx + 1}/{count}] {reel['id']} -> {reel['publish_at']} | {reel['title']}", flush=True)
        print(f"          Source: {src_title}", flush=True)

    out_path = Path(args.output)
    out_path.write_text(json.dumps(reels_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"OK Generated {len(reels_out)} Short config(s) -> {out_path}", flush=True)

    if args.mark_seen and not args.dry_run:
        for src_title, src_link in picked_records:
            h = hashlib.sha256((src_link or src_title).encode("utf-8")).hexdigest()[:16]
            seen["hashes"].append(h)
            seen["titles"].append(src_title)
        seen["hashes"] = seen["hashes"][-300:]
        seen["titles"] = seen["titles"][-300:]
        SEEN_PATH.write_text(json.dumps(seen, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Updated seen_news.json ({len(seen['titles'])} tracked stories).", flush=True)


if __name__ == "__main__":
    main()

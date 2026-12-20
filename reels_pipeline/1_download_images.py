# Step 1: Download topic-matched editorial images via Wikimedia Commons API (+ curated Unsplash fallbacks).
# Usage: py -u reels_pipeline/1_download_images.py [--only <reel_id>]
import argparse
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reels_pipeline.reel_configs import REELS

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reels_pipeline")
WIKI_HEADERS = {"User-Agent": "StackMetricReelBot/1.0 (https://youtube.com/@stackmetric365)"}
IMG_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# Verified working finance/tech Unsplash fallback photos (from gold_reel)
UNSPLASH_FALLBACKS = [
    "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1590283603385-17ffb3a7f29f?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1580519542036-c47de6196ba5?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1526304640581-d334cdbbf45e?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1610375461246-83df859d849d?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1589758438368-0ad531db3366?auto=format&fit=crop&w=1200&q=80",
]


def fetch_wikimedia_urls(query: str, limit: int = 8) -> list[str]:
    q = urllib.parse.quote(query)
    url = (
        f"https://commons.wikimedia.org/w/api.php?action=query&generator=search"
        f"&gsrnamespace=6&gsrsearch={q}&gsrlimit={limit}"
        f"&prop=imageinfo&iiprop=url|mime|dimensions&iiurlwidth=1200&format=json"
    )
    try:
        req = urllib.request.Request(url, headers=WIKI_HEADERS)
        data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
        urls = []
        for page in data.get("query", {}).get("pages", {}).values():
            for info in page.get("imageinfo", []):
                mime = info.get("mime", "")
                w = info.get("width", 0)
                if mime in ("image/jpeg", "image/png") and w >= 500:
                    target = info.get("thumburl") or info.get("url")
                    if target:
                        urls.append(target)
        return urls
    except Exception as e:
        print(f"    Wikimedia warn ({query}): {e}", flush=True)
        return []


def download_and_verify_jpg(url: str, dest: str) -> bool:
    try:
        hdrs = WIKI_HEADERS if "wikimedia" in url else IMG_HEADERS
        req = urllib.request.Request(url, headers=hdrs)
        with urllib.request.urlopen(req, timeout=12) as resp:
            raw = resp.read()
        if len(raw) < 6000:
            return False
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        if img.width < 350 or img.height < 250:
            return False
        img.save(dest, "JPEG", quality=92)
        return True
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="", help="Only download for one reel_id")
    args = parser.parse_args()

    for reel_idx, reel in enumerate(REELS):
        reel_id = reel["id"]
        if args.only and reel_id != args.only:
            continue
        img_dir = os.path.join(BASE, reel_id, "raw_images")
        os.makedirs(img_dir, exist_ok=True)
        used_urls = set()
        print(f"\n=== Downloading web images: {reel_id} ===", flush=True)

        for idx, query in enumerate(reel["image_queries"], 1):
            dest = os.path.join(img_dir, f"img_{idx:02d}.jpg")
            if os.path.exists(dest) and os.path.getsize(dest) > 10000:
                print(f"  [{idx:02d}] SKIP (exists)", flush=True)
                continue

            candidates = fetch_wikimedia_urls(query)
            if not candidates:
                # Try first 2-3 keywords as broader query
                short_q = " ".join(query.split()[:3])
                candidates = fetch_wikimedia_urls(short_q)
            # Add verified Unsplash finance fallback at the tail
            fb = UNSPLASH_FALLBACKS[(reel_idx + idx) % len(UNSPLASH_FALLBACKS)]
            candidates = candidates + [fb] + UNSPLASH_FALLBACKS

            saved = False
            for u in candidates:
                key = u.split("?")[0]
                if key in used_urls:
                    continue
                if download_and_verify_jpg(u, dest):
                    used_urls.add(key)
                    kb = os.path.getsize(dest) // 1024
                    print(f"  [{idx:02d}] OK ({kb} KB) <- {key[:65]}", flush=True)
                    saved = True
                    break
            if not saved:
                # Local clean finance/tech pool fallback so no folder is ever left incomplete
                import shutil
                from pathlib import Path
                local_pool = sorted([
                    *(Path(os.path.dirname(BASE)) / "gold_reel" / "raw_images").glob("*.jpg"),
                    *(Path(BASE) / "rupee_fall" / "raw_images").glob("*.jpg"),
                    *(Path(BASE) / "razorpay_ipo" / "raw_images").glob("*.jpg"),
                ])
                if local_pool:
                    src = local_pool[(reel_idx * 3 + idx) % len(local_pool)]
                    shutil.copy2(src, dest)
                    print(f"  [{idx:02d}] FALLBACK LOCAL <- {src.parent.parent.name}/{src.name}", flush=True)
                else:
                    print(f"  [{idx:02d}] FAILED for query: {query}", flush=True)
            time.sleep(0.15)

    print("\nAll topic images downloaded.", flush=True)


if __name__ == "__main__":
    main()

# Step 8: Post StackMetric Reels from reels_pipeline/output/ to the connected Instagram account in PeakCut.
# Uses a single shared local HTTP Range server + cloudflared HTTPS tunnel for reliable multi-Reel uploads
# and validates token health before uploading.
# Usage:
#   py reels_pipeline/8_post_instagram.py --dry-run --all-pending
#   py reels_pipeline/8_post_instagram.py --today
#   py reels_pipeline/8_post_instagram.py --only 20261214_broadcom_ai_boom
#   py reels_pipeline/8_post_instagram.py --all-pending
import argparse
import http.server
import json
import os
import re
import secrets
import socketserver
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

BASE = Path(__file__).resolve().parent
OUTPUT_DIR = BASE / "output"
IG_LOG_PATH = BASE / "instagram_log.json"
PEAKCUT_DIR = Path(r"C:\Users\MEET\Downloads\peakcut")

os.environ.setdefault("PEAKCUT_DATA", str(PEAKCUT_DIR / "data"))
os.environ.setdefault("PEAKCUT_ACCOUNTS", "0")
sys.path.insert(0, str(PEAKCUT_DIR))
sys.path.insert(0, str(BASE.parent))

from studio import accounts, ctx  # noqa: E402
from reels_pipeline.reel_configs import REELS  # noqa: E402


def build_caption(reel: dict) -> str:
    """Build Instagram Reels SEO caption (keyword summary, share/save CTA, max 5 niche tags)."""
    title = reel["title"].replace(" #Shorts", "").strip()
    desc = reel["description"].replace("#Shorts", "").replace("#shorts", "").strip()
    desc = desc.replace(
        "Follow @stackmetric for visual fintech & AI architecture breakdowns.",
        "Save this breakdown & send it to someone tracking tech and markets. Follow @deadpoolwolverine7282026 for daily drops.",
    ).replace(
        "Follow @stackmetric for Indian fintech & policy breakdowns.",
        "Save this breakdown & send it to someone tracking fintech. Follow @deadpoolwolverine7282026 for daily drops.",
    ).replace(
        "Follow @stackmetric365 for visual fintech & AI architecture breakdowns.",
        "Save this breakdown & send it to someone tracking tech and markets. Follow @deadpoolwolverine7282026 for daily drops.",
    ).replace(
        "Follow @stackmetric365 for Indian fintech & policy breakdowns.",
        "Save this breakdown & send it to someone tracking fintech. Follow @deadpoolwolverine7282026 for daily drops.",
    )
    lines = [ln.rstrip() for ln in desc.splitlines()]
    seen, tags, clean_lines = set(), [], []
    for ln in lines:
        words = ln.split()
        if words and all(w.startswith("#") for w in words):
            for w in words:
                k = w.lower()
                if k not in seen and k != "#shorts":
                    seen.add(k)
                    tags.append(w)
        else:
            clean_lines.append(ln)
    body = "\n".join(clean_lines).strip()
    for t in reel.get("tags", []):
        tag = "#" + "".join(ch for ch in t if ch.isalnum())
        if len(tags) < 5 and len(tag) > 1 and tag.lower() not in seen and tag.lower() != "#shorts":
            seen.add(tag.lower())
            tags.append(tag)
    tag_line = " ".join(tags[:5])
    return "\n\n".join(p for p in [title, body, tag_line] if p)[:2200]


def get_instagram_account(user_id: str = "u_local") -> dict | None:
    with ctx.as_user(user_id):
        return next((a for a in accounts._all() if a.get("platform") == "instagram"), None)


def check_token_live(acc: dict) -> tuple[bool, str]:
    tok = accounts._ig_token(acc)
    base = accounts._ig_base(acc)
    r = httpx.get(
        f"{base}/{acc['user_id']}/content_publishing_limit",
        params={"fields": "config,quota_usage"},
        headers={"Authorization": f"Bearer {tok}"},
        timeout=20,
    )
    if r.status_code == 200:
        d = (r.json().get("data") or [{}])[0]
        return True, f"quota_usage={d.get('quota_usage', '?')}/{(d.get('config') or {}).get('quota_total', '?')}"
    return False, f"HTTP {r.status_code}: {r.text[:240]}"


def upload_over_shared_tunnel(acc: dict, items: list[tuple[dict, Path]], log: list):
    """Serve staged MP4s over a single temporary cloudflared tunnel so Meta pulls directly cleanly."""
    cf_bin = accounts._cloudflared_bin()
    if not cf_bin:
        for reel, mp4 in items:
            caption = build_caption(reel)
            media_id, permalink = accounts.instagram_upload(acc, mp4, caption)
            log.append({
                "id": reel["id"], "reel_id": reel["id"], "remote_id": media_id,
                "url": permalink, "account_name": acc["name"], "title": reel["title"],
                "posted_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            })
            IG_LOG_PATH.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"  OK Instagram Reel published: {permalink or media_id}", flush=True)
        return

    route_map: dict[str, Path] = {}
    file_routes = []
    for reel, mp4 in items:
        route = f"/{secrets.token_urlsafe(24)}.mp4"
        route_map[route] = mp4
        file_routes.append((reel, mp4, route))

    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            print(f"  [http] {fmt % args}", flush=True)

        def _serve(self, head_only=False):
            p = self.path.split("?")[0]
            if p == "/healthz":
                self.send_response(200)
                self.send_header("Content-Length", "2")
                self.end_headers()
                if not head_only:
                    self.wfile.write(b"ok")
                return
            mp4 = route_map.get(p)
            if not mp4 or not mp4.is_file():
                self.send_response(404)
                self.end_headers()
                return
            size = mp4.stat().st_size
            rng = self.headers.get("Range")
            start, end, status = 0, size - 1, 200
            if rng and rng.startswith("bytes="):
                parts = rng[6:].split(",")[0].split("-")
                if parts[0]:
                    start = int(parts[0])
                if parts[1]:
                    end = min(size - 1, int(parts[1]))
                status = 206
            length = max(0, end - start + 1)
            self.send_response(status)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(length))
            self.send_header("Cache-Control", "private, no-store")
            if status == 206:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.end_headers()
            if head_only:
                return
            with mp4.open("rb") as fp:
                fp.seek(start)
                rem = length
                while rem > 0:
                    chunk = fp.read(min(262144, rem))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    rem -= len(chunk)

        def do_HEAD(self):
            self._serve(head_only=True)

        def do_GET(self):
            self._serve(head_only=False)

    class _HTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True

    srv = _HTTPServer(("127.0.0.1", 0), _Handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def _open_tunnel():
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.Popen(
            [cf_bin, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{port}"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, creationflags=flags,
        )
        turl, reg = None, False
        deadline = time.time() + 40
        while time.time() < deadline and proc.stdout:
            line = proc.stdout.readline()
            if not line:
                break
            m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
            if m:
                turl = m.group(0)
            if "Registered tunnel connection" in line:
                reg = True
            if turl and reg:
                break
        if not turl:
            proc.terminate()
            raise RuntimeError("Failed to establish shared Cloudflare HTTPS tunnel.")
        time.sleep(5)
        for _ in range(25):
            try:
                if httpx.get(f"{turl}/healthz", timeout=5).status_code == 200:
                    return proc, turl
            except Exception:
                pass
            time.sleep(2)
        proc.terminate()
        raise RuntimeError(f"Shared Cloudflare tunnel unreachable: {turl}")

    proc, tunnel_url = _open_tunnel()
    print(f"Shared HTTPS tunnel live: {tunnel_url}", flush=True)
    tok = accounts._ig_token(acc)
    base = accounts._ig_base(acc)
    uid = acc["user_id"]
    auth = {"Authorization": f"Bearer {tok}"}

    try:
        for idx, (reel, mp4, route) in enumerate(file_routes, 1):
            caption = build_caption(reel)
            print(f"\n[{idx}/{len(file_routes)}] Publishing {reel['id']} -> {acc['name']}...", flush=True)
            for attempt in (1, 2):
                try:
                    if httpx.get(f"{tunnel_url}/healthz", timeout=5).status_code != 200:
                        raise RuntimeError("Tunnel disconnected")
                except Exception:
                    proc.terminate()
                    proc, tunnel_url = _open_tunnel()

                video_url = tunnel_url + route
                box = httpx.post(
                    f"{base}/{uid}/media",
                    data={"media_type": "REELS", "video_url": video_url, "caption": caption[:2200], "share_to_feed": "true"},
                    headers=auth, timeout=60,
                )
                if box.status_code >= 400:
                    if attempt == 1:
                        time.sleep(8)
                        continue
                    box.raise_for_status()
                cid = box.json()["id"]
                finished = False
                for _ in range(90):
                    st = httpx.get(f"{base}/{cid}", params={"fields": "status_code,status"}, headers=auth, timeout=30).json()
                    sc = st.get("status_code")
                    if sc in ("FINISHED", "PUBLISHED"):
                        finished = True
                        break
                    if sc in ("ERROR", "EXPIRED"):
                        raise RuntimeError(f"Instagram rejected video {reel['id']}: {st}")
                    time.sleep(5)
                if not finished:
                    if attempt == 1:
                        continue
                    raise RuntimeError(f"Timeout processing {reel['id']}")

                pub = httpx.post(f"{base}/{uid}/media_publish", data={"creation_id": cid}, headers=auth, timeout=60)
                pub.raise_for_status()
                mid = pub.json()["id"]
                link = httpx.get(f"{base}/{mid}", params={"fields": "permalink"}, headers=auth, timeout=30).json().get("permalink", "")
                log.append({
                    "id": reel["id"], "reel_id": reel["id"], "remote_id": mid,
                    "url": link, "account_id": acc["id"], "account_name": acc["name"],
                    "title": reel["title"],
                    "posted_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                })
                IG_LOG_PATH.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
                print(f"  OK Instagram Reel published: {link or mid}", flush=True)
                break
            if idx < len(file_routes):
                time.sleep(5)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        srv.shutdown()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="", help="Only post one reel_id")
    parser.add_argument("--today", action="store_true", help="Only post reels whose publish_at date matches today (UTC)")
    parser.add_argument("--all-pending", action="store_true", help="Post all unposted MP4s in REELS")
    parser.add_argument("--dry-run", action="store_true", help="Preview caption & target account without posting")
    parser.add_argument("--user", default="u_local", help="PeakCut user id holding Instagram credentials")
    args = parser.parse_args()

    acc = get_instagram_account(args.user)
    if not acc and not args.dry_run:
        raise RuntimeError(
            "No Instagram account connected in PeakCut yet. "
            "Open http://127.0.0.1:8765 -> Settings -> Connected apps -> Instagram and paste a Meta token for your Creator/Business account."
        )

    log = json.loads(IG_LOG_PATH.read_text(encoding="utf-8")) if IG_LOG_PATH.exists() else []
    posted_ids = {e.get("reel_id") or e.get("id") for e in log if e.get("reel_id") or e.get("id")}
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    selected = []
    for reel in REELS:
        rid = reel["id"]
        if args.only and rid != args.only:
            continue
        if args.today and reel["publish_at"][:10] != today_str:
            continue
        if rid in posted_ids and not args.only:
            continue
        mp4 = OUTPUT_DIR / f"{rid}.mp4"
        if not mp4.exists():
            continue
        selected.append((reel, mp4))
        if not args.all_pending and not args.only and not args.today:
            break

    print(f"Instagram account: {acc['name'] if acc else 'NOT CONNECTED YET'} | Matched reels: {len(selected)}")
    if args.dry_run:
        for reel, mp4 in selected:
            cap = build_caption(reel)
            tags_line = cap.splitlines()[-1] if cap else ""
            print(f"  DRY-RUN [{reel['id']}] -> {mp4.name} ({mp4.stat().st_size / 1024 / 1024:.2f} MB) | len={len(cap)} | tags={tags_line}")
        return

    with ctx.as_user(args.user):
        ok, info = check_token_live(acc)
        if not ok:
            raise RuntimeError(f"Instagram access token expired or invalid ({info}). Refresh Meta token in PeakCut first.")
        print(f"Token OK ({info})", flush=True)
        upload_over_shared_tunnel(acc, selected, log)


if __name__ == "__main__":
    main()

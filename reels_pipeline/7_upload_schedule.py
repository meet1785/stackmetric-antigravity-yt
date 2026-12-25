# Step 7: Upload all assembled reels to StackMetric YouTube channel with scheduling.
# Handles expired/revoked Testing-app tokens by falling back to browser InstalledAppFlow.
# Usage: py reels_pipeline/7_upload_schedule.py [--dry-run]
import argparse
import json
import os
import sys
import time
from pathlib import Path
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reels_pipeline.reel_configs import REELS

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
BASE = Path(__file__).resolve().parent
ROOT = Path(r"C:\Users\MEET\Downloads\stackmetric-antigravity-yt\stackmetric-antigravity-yt")
TOKEN_PATH = ROOT / "token.json"
SECRETS_PATH = ROOT / "client_secrets.json"
CHANNEL_ID = "UC4mvKqaT4zpBtmlJXZLtyTA"
OUTPUT_DIR = BASE / "output"
LOG_PATH = BASE / "upload_log.json"


def _oauth_local_server(flow):
    """Run local OAuth callback ignoring browser /favicon.ico, prefetches, or stale-state requests."""
    import webbrowser
    import wsgiref.simple_server
    from urllib.parse import parse_qs, urlparse
    from google_auth_oauthlib.flow import _ExclusiveWSGIServer, _RedirectWSGIApp, _WSGIRequestHandler

    app = _RedirectWSGIApp("Authentication complete. You may close this tab.")
    srv = wsgiref.simple_server.make_server(
        "localhost", 0, app, server_class=_ExclusiveWSGIServer, handler_class=_WSGIRequestHandler
    )
    try:
        flow.redirect_uri = f"http://localhost:{srv.server_port}/"
        auth_url, expected_state = flow.authorization_url(access_type="offline", prompt="consent")
        webbrowser.open(auth_url, new=1, autoraise=True)
        print(f"Please visit this URL to authorize this application: {auth_url}", flush=True)
        srv.timeout = 600
        while True:
            app.last_request_uri = None
            srv.handle_request()
            uri = app.last_request_uri
            if not uri:
                continue
            qs = parse_qs(urlparse(uri).query)
            if qs.get("state", [None])[0] != expected_state:
                print(f"Ignored stray browser request to {urlparse(uri).path} (waiting for active OAuth approval)...", flush=True)
                continue
            if "code" in qs or "error" in qs:
                break
        flow.fetch_token(authorization_response=uri.replace("http://", "https://", 1))
        return flow.credentials
    finally:
        srv.server_close()


def _creds_from_peakcut():
    """Reuse fresh StackMetric YouTube credentials saved by PeakCut if available."""
    pc_data = Path(r"C:\Users\MEET\Downloads\peakcut\data")
    accs_p = pc_data / "users" / "u_local" / "accounts" / "accounts.json"
    apps_p = pc_data / "apps.json"
    if not accs_p.is_file() or not apps_p.is_file():
        return None
    accs = json.loads(accs_p.read_text(encoding="utf-8"))
    sm = next((a for a in accs if a.get("id") == f"yt_{CHANNEL_ID}"), None)
    google_app = json.loads(apps_p.read_text(encoding="utf-8")).get("google") or {}
    if not sm or not sm.get("refresh_token") or not google_app.get("id") or not google_app.get("secret"):
        return None
    c = Credentials(
        token=sm.get("access_token"),
        refresh_token=sm["refresh_token"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=google_app["id"],
        client_secret=google_app["secret"],
        scopes=SCOPES,
    )
    c.refresh(Request())
    return c


def get_yt(allow_browser: bool = True):
    creds = None
    env_tok = os.environ.get("YT_TOKEN_JSON", "").strip()
    if env_tok:
        creds = Credentials.from_authorized_user_info(json.loads(env_tok), SCOPES)
    elif TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds or not creds.valid:
        refreshed = False
        if creds and creds.expired and creds.refresh_token:
            try:
                print("Refreshing YouTube OAuth token...")
                creds.refresh(Request())
                refreshed = True
            except RefreshError as e:
                print(f"Saved token expired/revoked ({e}). Checking PeakCut credentials...")
        if not refreshed:
            try:
                creds = _creds_from_peakcut()
                if creds and creds.valid:
                    print("Using fresh StackMetric credentials from PeakCut.")
                    refreshed = True
            except Exception as e:
                print(f"PeakCut fallback unavailable ({e}).")
        if not refreshed:
            if not allow_browser:
                return None
            print("Launching browser re-auth...")
            flow = InstalledAppFlow.from_client_secrets_file(str(SECRETS_PATH), SCOPES)
            creds = _oauth_local_server(flow)
        if not env_tok and TOKEN_PATH.parent.is_dir():
            TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
            print(f"Saved fresh OAuth token -> {TOKEN_PATH}")
    return build("youtube", "v3", credentials=creds)


def verify(yt):
    resp = yt.channels().list(part="id,snippet,statistics", mine=True).execute()
    items = resp.get("items", [])
    if not items:
        raise RuntimeError("No YouTube channel found for this Google account.")
    ch = items[0]
    print(f"Authenticated: {ch['snippet']['title']} ({ch['id']})")
    if ch["id"] != CHANNEL_ID:
        raise RuntimeError(f"Channel mismatch: got {ch['id']}, expected {CHANNEL_ID}")
    return ch


def upload(yt, mp4_path, title, description, tags, publish_at):
    import re
    clean_title = re.sub(r"[<>]", "", title)[:100]
    clean_desc = re.sub(r"[<>]", "", description.replace("->", "to"))[:5000]
    body = {
        "snippet": {
            "title": clean_title,
            "description": clean_desc,
            "tags": tags,
            "categoryId": "28",
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": publish_at,
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(str(mp4_path), chunksize=4 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    retry = 0
    while response is None:
        try:
            status, response = req.next_chunk()
            if status:
                print(f"  Uploading {int(status.progress() * 100)}%...", end="\r")
        except Exception as e:
            retry += 1
            if retry > 5:
                raise
            print(f"  Retry {retry}/5: {e}")
            time.sleep(5)
    vid_id = response["id"]
    url = f"https://youtube.com/shorts/{vid_id}"
    print(f"\n  OK Uploaded: {url} | Scheduled: {publish_at}")
    return {"id": vid_id, "url": url, "title": title, "publish_at": publish_at}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Print payload & schedule without uploading")
    parser.add_argument("--no-browser", action="store_true", help="Exit reporting auth needed instead of opening browser OAuth")
    parser.add_argument("--strict-auth", action="store_true", help="Exit non-zero if authentication fails in headless mode")
    args = parser.parse_args()

    log = json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.exists() else []
    uploaded_ids = {e["reel_id"] for e in log}

    if args.dry_run:
        for reel in REELS:
            rid = reel["id"]
            mp4 = OUTPUT_DIR / f"{rid}.mp4"
            print(f"  DRY-RUN [{rid}] exists={mp4.exists()} -> {reel['publish_at']} | {reel['title']}")
        return

    yt = get_yt(allow_browser=not args.no_browser)
    if yt is None:
        print("AUTH_NEEDED: StackMetric YouTube OAuth token expired/unavailable via YT_TOKEN_JSON, token.json, and PeakCut.")
        if args.strict_auth:
            sys.exit(1)
        return
    verify(yt)

    results = []
    missing = []
    for reel in REELS:
        reel_id = reel["id"]
        mp4_path = OUTPUT_DIR / f"{reel_id}.mp4"
        if reel_id in uploaded_ids:
            print(f"  SKIP (already uploaded): {reel_id}")
            continue
        if not mp4_path.exists() or mp4_path.stat().st_size < 500_000:
            print(f"  SKIP (missing MP4): {reel_id} ({mp4_path})")
            missing.append(reel_id)
            continue

        print(f"\n=== Uploading: {reel['title']} ===")
        res = upload(yt, mp4_path, reel["title"], reel["description"], reel["tags"], reel["publish_at"])
        res["reel_id"] = reel_id
        results.append(res)
        log.append(res)
        LOG_PATH.write_text(json.dumps(log, indent=2), encoding="utf-8")
        time.sleep(3)

    print(f"\nDONE — {len(results)} reels scheduled on StackMetric. Log: {LOG_PATH}")
    if missing and args.strict_auth:
        raise RuntimeError(f"Expected MP4s missing for upload: {missing}")


if __name__ == "__main__":
    main()

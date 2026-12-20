# StackMetric Free Cloud Deployment Guide (GitHub Actions)

Deploy the autonomous daily news -> Gemini Short planner -> FFmpeg/Edge-TTS renderer -> scheduled YouTube upload pipeline for **$0/month** on a private GitHub repository (2,000 free Ubuntu minutes/month; each daily Short uses ~1–2 minutes).

---

## Step 1: Make Your Google OAuth Refresh Token Permanent (One-Time)

Google OAuth apps left in **Testing** expire refresh tokens every 7 days. Switch to **In Production** once so `YT_TOKEN_JSON` auto-refreshes forever:

1. Open [Google Cloud Console -> Branding](https://console.cloud.google.com/auth/branding?project=bold-crossbar-514812-u0) (just above **Audience** in the left sidebar) and fill the 4 required fields so **Publish app** becomes clickable:
   - **App name:** `PeakCut`
   - **User support email:** your Gmail address
   - **Application home page:** `https://github.com/meet1785/stackmetric-antigravity-yt`
   - **Privacy policy link:** `https://github.com/meet1785/stackmetric-antigravity-yt/blob/main/PRIVACY.md`
   - **Authorized domains:** `github.com`
   - **Developer contact email:** your Gmail address -> click **Save**.
2. Open [Google Cloud Console -> Audience](https://console.cloud.google.com/auth/audience?project=bold-crossbar-514812-u0) and click **Publish App** (Testing -> **In Production**). *(No Google App Verification is required for uploading to your own channel under the unverified cap.)*
3. On your PC, refresh your `token.json` once under Production:
   - Re-connect **StackMetric** once in PeakCut, or delete `C:\Users\MEET\Downloads\stackmetric-antigravity-yt\stackmetric-antigravity-yt\token.json` and run `py reels_pipeline/7_upload_schedule.py` (since existing reels are already in `upload_log.json`, it refreshes and saves `token.json` cleanly without re-uploading).
   - *Tip:* If Chrome shows "Google hasn't verified this app", click **Advanced -> Go to <app> (unsafe)** once for your own Google account.

---

## Step 2: Push This Workspace to a Private GitHub Repo

`.gitignore` already excludes `.env`, `token.json`, `client_secrets.json`, `reels_pipeline/output/`, and local `20*/` build folders so no secrets or heavy MP4s are pushed.

1. Create a **new Private repository** on GitHub (e.g., `stackmetric-automation`).
2. Run from `c:\Users\MEET\Downloads\ai-video-editor`:
   ```powershell
   git init -b main
   git status            # Verify .env and token.json do NOT appear!
   git add .
   git commit -m "feat: autonomous StackMetric YouTube Shorts pipeline"
   git remote add origin https://github.com/<YOUR_USER>/stackmetric-automation.git
   git push -u origin main
   ```

---

## Step 3: Add GitHub Repository Secrets

In your private GitHub repo, open **Settings -> Secrets and variables -> Actions -> New repository secret** and add:

1. **`GEMINI_API_KEY`**: Your Gemini API key (`AQ...` / `AIza...`).
2. **`YT_TOKEN_JSON`**: Paste the **entire JSON contents** of `C:\Users\MEET\Downloads\stackmetric-antigravity-yt\stackmetric-antigravity-yt\token.json` (must contain `"refresh_token"`, `"client_id"`, `"client_secret"`).

Also ensure **Settings -> Actions -> General -> Workflow permissions** is set to **Read and write permissions** so the bot can commit updated `upload_log.json` and `seen_news.json`.

---

## Step 4: Test With a Manual Dry Run First

1. In GitHub, click **Actions -> StackMetric Daily YouTube Short -> Run workflow**.
2. Set **`dry_run`** = **`true`** and click **Run workflow**.
3. Wait ~1–2 minutes, then download the **`stackmetric-short-<N>`** artifact to inspect the generated MP4 and `verify_frames/`.
4. Once happy, the workflow runs automatically every day at **`11:00 UTC` (`16:30 IST`)**, scheduling each new Short into the next open **`13:30 UTC` (`19:00 IST`)** slot after `upload_log.json` (Dec 28 onward once Dec 21–27 finishes).

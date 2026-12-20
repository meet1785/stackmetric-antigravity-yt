"""
Master runner — generates, aligns, renders, verifies, and schedules Shorts.
Run from repo root (ai-video-editor).
Usage:
  py reels_pipeline/run_all.py                 # Run configured batch locally
  py reels_pipeline/run_all.py --auto          # Run news-generated reel + headless upload
  py reels_pipeline/run_all.py --auto --skip-upload
"""
import argparse
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--auto", action="store_true", help="Load generated_reels.json & enforce headless upload")
    parser.add_argument("--skip-upload", action="store_true", help="Build and verify MP4 without calling Step 7 upload")
    parser.add_argument("--force", action="store_true", help="Force regeneration of intermediate/final files")
    args = parser.parse_args()

    env = os.environ.copy()
    if args.auto:
        env["STACKMETRIC_AUTO"] = "1"

    force_flag = ["--force"] if args.force else []
    steps = [
        ("2_generate_audio.py", "Generating voiceovers...", force_flag),
        ("3_transcribe.py", "Transcribing & solving exact beat sync...", force_flag),
        ("4_prepare_assets.py", "Rendering dark fintech vector visuals...", force_flag),
        ("5_subtitles.py", "Building karaoke phrase captions...", force_flag),
        ("6_assemble.py", "Assembling beat-synced 1080x1920 MP4s...", force_flag),
        ("verify_batch.py", "Running deterministic media & sync gate...", ["--frames"]),
    ]
    if not args.skip_upload:
        up_flags = ["--no-browser", "--strict-auth"] if args.auto else []
        steps.append(("7_upload_schedule.py", "Scheduling YouTube Shorts on StackMetric...", up_flags))

    for script, label, extra_args in steps:
        path = os.path.join(BASE, script)
        print(f"\n{'=' * 55}\n> {label}\n{'=' * 55}", flush=True)
        result = subprocess.run([sys.executable, path, *extra_args], cwd=ROOT, env=env)
        if result.returncode != 0:
            print(f"\nFAILED at step: {script}")
            sys.exit(result.returncode)

    print("\nALL DONE — synced reel(s) built and verified.")


if __name__ == "__main__":
    main()

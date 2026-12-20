# Automated verification gate for StackMetric Shorts/Reels batch:
# Validates dimensions, 48kHz stereo AAC, moov faststart, beat-boundary drift, subtitle alignment,
# non-silent loudness, and exports visual key-frame strips per Reel.
# Usage: py reels_pipeline/verify_batch.py [--only <reel_id>] [--frames]
import argparse
import json
import os
import re
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reels_pipeline.reel_configs import REELS

BASE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(BASE, "output")


def parse_ass_time(ts: str) -> float:
    h, m, s = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def check_moov_before_mdat(path: str) -> bool:
    with open(path, "rb") as f:
        pos = 0
        size = os.path.getsize(path)
        order = []
        while pos < size:
            f.seek(pos)
            hdr = f.read(8)
            if len(hdr) < 8:
                break
            sz, name = struct.unpack(">I4s", hdr)
            nm = name.decode("latin1", errors="replace")
            order.append(nm)
            if sz == 0:
                break
            if sz == 1:
                sz = struct.unpack(">Q", f.read(8))[0]
            pos += sz
    return "moov" in order and "mdat" in order and order.index("moov") < order.index("mdat")


def probe_media(path: str) -> dict:
    r = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,sample_rate,channels,duration",
            "-show_entries", "format=duration",
            "-of", "json", path,
        ],
        capture_output=True, text=True, check=True,
    )
    return json.loads(r.stdout)


def check_volume(path: str) -> tuple[float, float]:
    r = subprocess.run(
        ["ffmpeg", "-i", path, "-af", "volumedetect", "-f", "null", "NUL" if os.name == "nt" else "/dev/null"],
        capture_output=True, text=True,
    )
    m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", r.stderr)
    m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", r.stderr)
    return float(m_mean.group(1)) if m_mean else -99.0, float(m_max.group(1)) if m_max else -99.0


def verify_reel(reel: dict, export_frames: bool = False) -> list[str]:
    rid = reel["id"]
    errs = []
    mp4 = os.path.join(OUTPUT, f"{rid}.mp4")
    timing_p = os.path.join(BASE, rid, "timing.json")
    ass_p = os.path.join(BASE, rid, "subtitles.ass")

    if not os.path.exists(mp4):
        return [f"{rid}: missing output MP4"]

    meta = probe_media(mp4)
    v_streams = [s for s in meta["streams"] if s["codec_type"] == "video"]
    a_streams = [s for s in meta["streams"] if s["codec_type"] == "audio"]
    if not v_streams or not a_streams:
        return [f"{rid}: missing video or audio stream"]

    vs, as_ = v_streams[0], a_streams[0]
    fmt_dur = float(meta["format"]["duration"])
    v_dur = float(vs.get("duration") or fmt_dur)
    a_dur = float(as_.get("duration") or fmt_dur)

    if vs.get("width") != 1080 or vs.get("height") != 1920:
        errs.append(f"{rid}: bad dimensions {vs.get('width')}x{vs.get('height')}")
    if vs.get("codec_name") != "h264" or vs.get("pix_fmt") != "yuv420p":
        errs.append(f"{rid}: bad video format {vs.get('codec_name')}/{vs.get('pix_fmt')}")
    if as_.get("codec_name") != "aac" or int(as_.get("sample_rate", 0)) != 48000 or int(as_.get("channels", 0)) != 2:
        errs.append(f"{rid}: bad audio format {as_.get('codec_name')}/{as_.get('sample_rate')}/{as_.get('channels')}")
    if abs(v_dur - a_dur) > 0.15:
        errs.append(f"{rid}: A/V duration drift {abs(v_dur - a_dur):.3f}s (v={v_dur:.2f}s a={a_dur:.2f}s)")
    if not check_moov_before_mdat(mp4):
        errs.append(f"{rid}: moov atom not before mdat (missing +faststart)")

    mean_db, max_db = check_volume(mp4)
    if mean_db < -22.0 or mean_db > -8.0:
        errs.append(f"{rid}: abnormal loudness mean={mean_db}dB")

    timing = json.loads(open(timing_p, "r", encoding="utf-8").read())
    beats = timing.get("beats", [])
    if len(beats) != len(reel["beats"]):
        errs.append(f"{rid}: beat count {len(beats)} != config {len(reel['beats'])}")
    if beats and abs(beats[-1]["end"] - fmt_dur) > 0.15:
        errs.append(f"{rid}: timing duration {beats[-1]['end']:.2f}s vs MP4 {fmt_dur:.2f}s")
    for i, b in enumerate(beats):
        if b["end"] <= b["start"] + 0.8:
            errs.append(f"{rid}: beat {i+1} too short ({b['end']-b['start']:.2f}s)")
        if i > 0 and abs(b["start"] - beats[i - 1]["end"]) > 0.01:
            errs.append(f"{rid}: gap between beat {i} and {i+1}")

    # Verify subtitle timestamps
    ass_lines = [l for l in open(ass_p, "r", encoding="utf-8").read().splitlines() if l.startswith("Dialogue:")]
    if not ass_lines:
        errs.append(f"{rid}: zero ASS subtitle dialogues")
    prev_end = -0.1
    for ln in ass_lines:
        parts = ln.split(",", 9)
        s_t, e_t = parse_ass_time(parts[1]), parse_ass_time(parts[2])
        if e_t <= s_t or s_t < prev_end - 0.05 or e_t > fmt_dur + 0.1:
            errs.append(f"{rid}: bad subtitle range {s_t:.2f}->{e_t:.2f} (prev={prev_end:.2f}, dur={fmt_dur:.2f})")
            break
        prev_end = e_t

    # Verify SEO fields
    if len(reel["title"]) > 100 or "#Shorts" not in reel["title"]:
        errs.append(f"{rid}: title SEO issue ({len(reel['title'])} chars)")
    if len(reel["description"]) < 120:
        errs.append(f"{rid}: description too short")

    if export_frames and len(beats) >= 5:
        vdir = os.path.join(BASE, rid, "verify_frames")
        os.makedirs(vdir, exist_ok=True)
        pts = [
            ("hook", min(1.5, beats[0]["end"] * 0.5)),
            ("beat3", beats[2]["start"] + 0.8),
            ("beat5", beats[4]["start"] + 0.8),
        ]
        for label, ts in pts:
            out_j = os.path.join(vdir, f"{label}.jpg")
            subprocess.run(["ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", mp4, "-vframes", "1", out_j], capture_output=True, check=True)

    status = "PASS" if not errs else "FAIL"
    print(f"  [{status}] {rid:30s} | {fmt_dur:5.2f}s | {as_['sample_rate']}Hz/{as_['channels']}ch | mean={mean_db:5.1f}dB max={max_db:5.1f}dB | beats={len(beats)} | subs={len(ass_lines)}", flush=True)
    return errs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="")
    parser.add_argument("--frames", action="store_true", help="Export hook/mid/late JPG frames for visual check")
    args = parser.parse_args()

    all_errs = []
    for reel in REELS:
        if args.only and reel["id"] != args.only:
            continue
        all_errs.extend(verify_reel(reel, export_frames=args.frames))

    if all_errs:
        print("\nFAILURES:", flush=True)
        for e in all_errs:
            print(" -", e, flush=True)
        print("VERDICT: FAIL")
        sys.exit(1)

    print("\nVERDICT: PASS")


if __name__ == "__main__":
    main()

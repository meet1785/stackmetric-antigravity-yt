# Step 3: Build final timing.json preserving exact punctuation/brand spelling from script
# matched per-beat against Edge-TTS WordBoundary millisecond timestamps.
# Usage: py reels_pipeline/3_transcribe.py [--only <reel_id>] [--force]
import argparse
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reels_pipeline.reel_configs import REELS

BASE = os.path.dirname(os.path.abspath(__file__))


def norm_tok(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def align_beat_words(beat_idx: int, beat_text: str, tts_words: list[dict], speech_start: float, speech_end: float) -> list[dict]:
    """Preserve exact script capitalization/punctuation ($125B, AVGO, RBI) on TTS timestamps."""
    s_tokens = beat_text.split()
    s_norms = [norm_tok(w) for w in s_tokens]
    t_norms = [norm_tok(w["word"]) for w in tts_words]

    sm = difflib.SequenceMatcher(None, s_norms, t_norms, autojunk=False)
    n_s = len(s_tokens)
    starts = [None] * n_s
    ends = [None] * n_s

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                starts[i1 + k] = tts_words[j1 + k]["start"]
                ends[i1 + k] = tts_words[j1 + k]["end"]
        elif tag == "replace":
            span = max(1, i2 - i1)
            t0 = tts_words[j1]["start"] if j1 < len(tts_words) else speech_start
            t1 = tts_words[min(j2 - 1, len(tts_words) - 1)]["end"] if j2 > j1 else min(speech_end, t0 + 0.35 * span)
            step = max(0.05, (t1 - t0) / span)
            for k in range(i2 - i1):
                starts[i1 + k] = round(t0 + k * step, 3)
                ends[i1 + k] = round(min(speech_end, t0 + (k + 1) * step), 3)

    i = 0
    while i < n_s:
        if starts[i] is None:
            j = i
            while j < n_s and starts[j] is None:
                j += 1
            t_prev = ends[i - 1] if i > 0 else speech_start
            t_next = starts[j] if j < n_s else speech_end
            step = max(0.04, (t_next - t_prev) / max(1, j - i))
            for k in range(j - i):
                starts[i + k] = round(t_prev + k * step, 3)
                ends[i + k] = round(t_prev + (k + 1) * step, 3)
            i = j
        else:
            i += 1

    out = []
    cursor = speech_start
    for tok, s, e in zip(s_tokens, starts, ends):
        sc = round(max(cursor, float(s)), 3)
        ec = round(max(sc + 0.04, min(speech_end, float(e))), 3)
        out.append({"word": tok, "beat": beat_idx, "start": sc, "end": ec})
        cursor = ec
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="", help="Only process one reel id")
    parser.add_argument("--force", action="store_true", help="Overwrite existing timing.json")
    args = parser.parse_args()

    for reel in REELS:
        rid = reel["id"]
        if args.only and rid != args.only:
            continue
        sync_path = os.path.join(BASE, rid, "tts_sync.json")
        timing_path = os.path.join(BASE, rid, "timing.json")
        if not os.path.exists(sync_path):
            print(f"  SKIP (missing tts_sync.json): {rid}", flush=True)
            continue
        if os.path.exists(timing_path) and not args.force:
            print(f"  SKIP (exists): {rid}", flush=True)
            continue

        sync = json.loads(open(sync_path, "r", encoding="utf-8").read())
        all_words = []
        for b in sync["beats"]:
            b_idx = b["index"]
            b_tts = [w for w in sync["words"] if w["beat"] == b_idx]
            all_words.extend(align_beat_words(b_idx, b["text"], b_tts, b["speech_start"], b["speech_end"]))

        payload = {
            "duration": sync["duration"],
            "words": all_words,
            "beats": sync["beats"],
        }
        with open(timing_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        print(f"  OK {rid}: {len(all_words)} synced script words -> timing.json ({sync['duration']:.2f}s)", flush=True)

    print("\nAll beat-word timing files finalized.", flush=True)


if __name__ == "__main__":
    main()

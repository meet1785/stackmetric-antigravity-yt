# Step 5: Generate karaoke word-highlighted ASS subtitles cleanly grouped into
# prosodic phrases inside safe vertical bounds (no overlap with badge or player UI).
# Usage: py reels_pipeline/5_subtitles.py [--only <reel_id>] [--force]
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reels_pipeline.reel_configs import REELS

BASE = os.path.dirname(os.path.abspath(__file__))

# MarginV=415 puts baseline around y=1505 (strictly >=410px from bottom edge and inside y=1280..1580 safe zone:
# badge ends at y=1222, player UI sits below y=1510..1650).
# PrimaryColour = active highlighted karaoke word (Neon Yellow #FFE600 -> &H0000E6FF)
# SecondaryColour = upcoming words in phrase (Crisp White -> &H00FFFFFF)
ASS_HEADER = """[Script Info]
Title: StackMetric Shorts Subtitles
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: PhrasePop,Arial,60,&H0000E6FF,&H00FFFFFF,&H00090D16,&HD8090D16,-1,0,0,0,100,100,0.5,0,1,4,2,2,64,64,415,1
Style: HookImpact,Georgia,66,&H0000FFD4,&H00FFFFFF,&H00090D16,&HD8090D16,-1,-1,0,0,100,100,1.0,0,1,5,3,2,64,64,415,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, float(sec))
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        s += 1
        cs -= 100
        if s >= 60:
            m += 1
            s -= 60
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def escape_ass(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def group_prosodic_phrases(words: list[dict], beats: list[dict]) -> list[list[dict]]:
    """Group aligned words cleanly into fast 1-3 word phrases for high-retention reading speed."""
    phrases, cur = [], []
    n_words = len(words)
    for idx_in_all, w in enumerate(words):
        cur.append(w)
        char_len = sum(len(x["word"]) + 1 for x in cur)
        ends_clause = w["word"][-1:] in (",", ".", "?", "!", ":", ";", "—")
        hit_beat_end = idx_in_all + 1 < n_words and words[idx_in_all + 1].get("beat") != w.get("beat")

        if hit_beat_end or ends_clause or len(cur) >= 3 or (len(cur) >= 2 and char_len >= 14):
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)

    for i in range(1, len(phrases)):
        if len(phrases[i]) == 1 and len(phrases[i - 1]) >= 3 and phrases[i][0].get("beat") == phrases[i - 1][-1].get("beat"):
            phrases[i].insert(0, phrases[i - 1].pop())
    return phrases


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="", help="Only generate subtitles for one reel_id")
    parser.add_argument("--force", action="store_true", help="Overwrite existing subtitles.ass")
    args = parser.parse_args()

    for reel in REELS:
        reel_id = reel["id"]
        if args.only and reel_id != args.only:
            continue
        timing_path = os.path.join(BASE, reel_id, "timing.json")
        ass_path = os.path.join(BASE, reel_id, "subtitles.ass")

        if not os.path.exists(timing_path):
            print(f"  SKIP (no timing): {reel_id}", flush=True)
            continue
        if os.path.exists(ass_path) and not args.force:
            print(f"  SKIP (exists): {reel_id}", flush=True)
            continue

        data = json.loads(open(timing_path, "r", encoding="utf-8").read())
        words = data.get("words", [])
        beats = data.get("beats", [])
        hook_cutoff = beats[0]["end"] if beats else 4.0

        phrases = group_prosodic_phrases(words, beats)
        events = []
        for p_idx, chunk in enumerate(phrases):
            start_t = chunk[0]["start"]
            end_t = chunk[-1]["end"]
            if p_idx + 1 < len(phrases):
                nxt_start = phrases[p_idx + 1][0]["start"]
                if nxt_start > end_t and (nxt_start - end_t) < 0.25 and phrases[p_idx + 1][0].get("beat") == chunk[-1].get("beat"):
                    end_t = nxt_start

            # Build smooth active-word karaoke highlight tags {\k<cs>}word
            k_parts = []
            cur_cursor = start_t
            total_cs = max(1, int(round((end_t - start_t) * 100)))
            used_cs = 0
            for wi, w in enumerate(chunk):
                if wi == len(chunk) - 1:
                    dur_cs = max(1, total_cs - used_cs)
                else:
                    w_end = max(w["end"], cur_cursor + 0.05)
                    dur_cs = max(1, int(round((w_end - cur_cursor) * 100)))
                    used_cs += dur_cs
                    cur_cursor = w_end
                k_parts.append(f"{{\\k{dur_cs}}}{escape_ass(w['word'])}")

            line_text = "{\\fscx108\\fscy108\\t(0,85,\\fscx100\\fscy100)}" + " ".join(k_parts)
            style = "HookImpact" if start_t < hook_cutoff else "PhrasePop"
            events.append(f"Dialogue: 0,{fmt_ass_time(start_t)},{fmt_ass_time(end_t)},{style},,0,0,0,,{line_text}")

        with open(ass_path, "w", encoding="utf-8") as f:
            f.write(ASS_HEADER + "\n".join(events) + "\n")
        print(f"  OK {reel_id}: {len(events)} synced karaoke phrase events -> subtitles.ass", flush=True)

    print("\nAll subtitles generated.", flush=True)


if __name__ == "__main__":
    main()

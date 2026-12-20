# Step 2: Generate per-beat lossless 48kHz voiceover + exact Edge-TTS WordBoundary sync metadata.
# Eliminates speech-to-text alignment drift so every visual beat cut locks to exact narration onset.
# Usage: py reels_pipeline/2_generate_audio.py [--only <reel_id>] [--force]
import argparse
import asyncio
import json
import os
import subprocess
import sys
import edge_tts
import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reels_pipeline.reel_configs import REELS

BASE = os.path.dirname(os.path.abspath(__file__))
VOICE = "en-US-BrianNeural"
TARGET_SR = 48000
BEAT_GAP_SEC = 0.10


def decode_mp3_to_48k_float(mp3_path: str) -> np.ndarray:
    cmd = ["ffmpeg", "-y", "-i", mp3_path, "-f", "f32le", "-ac", "1", "-ar", str(TARGET_SR), "-"]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    return np.frombuffer(res.stdout, dtype=np.float32)


def trim_silence(samples: np.ndarray, sr: int, thresh: float = 0.004, pad_head_s: float = 0.05, pad_tail_s: float = 0.08):
    """Trim excess leading/trailing silence from TTS chunk while preserving natural breath padding."""
    active = np.where(np.abs(samples) > thresh)[0]
    if len(active) == 0:
        return samples, 0.0
    start_idx = max(0, int(active[0] - pad_head_s * sr))
    end_idx = min(len(samples), int(active[-1] + pad_tail_s * sr))
    trimmed_head_s = start_idx / sr
    return samples[start_idx:end_idx], trimmed_head_s


async def synth_beat(text: str, mp3_path: str) -> list[dict]:
    comm = edge_tts.Communicate(text, VOICE, rate="+6%", pitch="-1Hz", boundary="WordBoundary")
    wb = []
    with open(mp3_path, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                wb.append({
                    "word": chunk["text"],
                    "start": chunk["offset"] / 1e7,
                    "end": (chunk["offset"] + chunk["duration"]) / 1e7,
                })
    return wb


async def generate_reel_audio(reel: dict, force: bool = False):
    rid = reel["id"]
    out_dir = os.path.join(BASE, rid)
    os.makedirs(out_dir, exist_ok=True)
    wav_path = os.path.join(out_dir, "voiceover.wav")
    raw_sync_path = os.path.join(out_dir, "tts_sync.json")

    if os.path.exists(wav_path) and os.path.exists(raw_sync_path) and os.path.getsize(wav_path) > 100_000 and not force:
        print(f"  SKIP (exists): {rid}", flush=True)
        return

    print(f"  Generating synced per-beat TTS: {rid} ({len(reel['beats'])} beats)...", flush=True)
    gap_samples = np.zeros(int(BEAT_GAP_SEC * TARGET_SR), dtype=np.float32)
    chunks = []
    beat_records = []
    tts_words = []
    cursor_s = 0.0

    for b_idx, beat in enumerate(reel["beats"]):
        tmp_mp3 = os.path.join(out_dir, f"_beat_{b_idx:02d}.mp3")
        wb = await synth_beat(beat["text"], tmp_mp3)
        pcm = decode_mp3_to_48k_float(tmp_mp3)
        trimmed_pcm, head_cut_s = trim_silence(pcm, TARGET_SR)
        try:
            os.remove(tmp_mp3)
        except OSError:
            pass

        b_dur = len(trimmed_pcm) / TARGET_SR
        b_start = cursor_s
        b_end = cursor_s + b_dur

        for w in wb:
            ws = max(0.0, w["start"] - head_cut_s)
            we = max(ws + 0.04, w["end"] - head_cut_s)
            if ws < b_dur:
                tts_words.append({
                    "word": w["word"],
                    "beat": b_idx,
                    "start": round(b_start + ws, 3),
                    "end": round(min(b_end, b_start + we), 3),
                })

        beat_records.append({
            "index": b_idx,
            "start": round(max(0.0, b_start - (0.04 if b_idx > 0 else 0.0)), 3),
            "end": round(b_end + (BEAT_GAP_SEC if b_idx < len(reel["beats"]) - 1 else 0.25), 3),
            "speech_start": round(b_start, 3),
            "speech_end": round(b_end, 3),
            "text": beat["text"],
        })

        chunks.append(trimmed_pcm)
        cursor_s = b_end
        if b_idx < len(reel["beats"]) - 1:
            chunks.append(gap_samples)
            cursor_s += BEAT_GAP_SEC

    # Add crisp 0.25s tail pad so final syllable rings naturally before loop
    tail_pad = np.zeros(int(0.25 * TARGET_SR), dtype=np.float32)
    chunks.append(tail_pad)
    full_pcm = np.concatenate(chunks)
    total_dur = len(full_pcm) / TARGET_SR

    # Keep contiguous beat boundaries summing cleanly to total_dur
    beat_records[0]["start"] = 0.0
    for i in range(1, len(beat_records)):
        cut = beat_records[i]["start"]
        beat_records[i - 1]["end"] = cut
    beat_records[-1]["end"] = round(total_dur, 3)

    sf.write(wav_path, full_pcm, TARGET_SR, subtype="PCM_16")
    with open(raw_sync_path, "w", encoding="utf-8") as f:
        json.dump({
            "duration": round(total_dur, 3),
            "sample_rate": TARGET_SR,
            "words": tts_words,
            "beats": beat_records,
        }, f, indent=2)

    beats_str = ", ".join(f"B{b['index']+1}:{b['end']-b['start']:.2f}s" for b in beat_records)
    print(f"  OK {rid}: {total_dur:.2f}s | {len(tts_words)} TTS words | {beats_str}", flush=True)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="", help="Only generate audio for one reel_id")
    parser.add_argument("--force", action="store_true", help="Overwrite existing audio")
    args = parser.parse_args()

    for reel in REELS:
        if args.only and reel["id"] != args.only:
            continue
        await generate_reel_audio(reel, force=args.force)

    print("\nAll lossless beat-synced voiceovers generated.", flush=True)


if __name__ == "__main__":
    asyncio.run(main())

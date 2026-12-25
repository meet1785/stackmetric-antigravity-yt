# Step 6: Assemble beat-synced 1080x1920 30fps MP4s directly via FFmpeg pipe
# - Exact beat cut timestamps from Whisper alignment (timing.json["beats"])
# - Locked crisp headers + animated chart stage zoom + smooth 0.16s xfade transitions
# - Dynamic top progress bar + beat dots + karaoke ASS captions
# - 48kHz stereo broadcast loudness (-14 LUFS) + sidechain-ducked ambient synth BGM
# Usage: py reels_pipeline/6_assemble.py [--only <reel_id>] [--force]
import argparse
import json
import os
import subprocess
import sys
import cv2
import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reels_pipeline.reel_configs import REELS

BASE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(BASE, "output")
W, H = 1080, 1920
FPS = 30
STAGE_X, STAGE_Y, STAGE_W, STAGE_H = 72, 405, 936, 720
XFADE_SEC = 0.16
BGM_GAIN = 0.24

os.makedirs(OUTPUT, exist_ok=True)


def make_bgm(duration_s: float, out_path: str, beats: list[dict] | None = None, force: bool = False):
    if os.path.exists(out_path) and not force and beats is None:
        info = sf.info(out_path)
        if info.samplerate == 48000 and info.channels == 2 and info.duration >= duration_s + 1.0:
            return
    sr = 48000
    total = duration_s + 2.0
    n = int(sr * total)
    t = np.linspace(0, total, n, endpoint=False)

    # Warm minor/fifth harmonic synth pad + subtle 120 BPM editorial pulse
    pad_l = (
        0.42 * np.sin(2 * np.pi * 55.0 * t)
        + 0.24 * np.sin(2 * np.pi * 82.41 * t)
        + 0.18 * np.sin(2 * np.pi * 110.0 * t)
        + 0.08 * np.sin(2 * np.pi * 164.81 * t + 0.3)
    )
    pad_r = (
        0.42 * np.sin(2 * np.pi * 55.25 * t)
        + 0.24 * np.sin(2 * np.pi * 82.41 * t + 0.4)
        + 0.18 * np.sin(2 * np.pi * 110.30 * t)
        + 0.08 * np.sin(2 * np.pi * 164.81 * t + 0.7)
    )
    # Soft 120 BPM rhythmic low pulse every 0.5s
    beat_phase = t % 0.5
    pulse = np.exp(-beat_phase * 28.0) * np.sin(2 * np.pi * 90.0 * t) * 0.14
    rng = np.random.default_rng(42)
    hiss = rng.normal(0, 0.008, n)

    stereo = np.stack([pad_l + pulse + hiss, pad_r + pulse + hiss], axis=1)

    # Opening 0.28s riser sweeps immediately into Beat 1 to reduce 0-2s swipe-aways
    riser_len = min(n, int(sr * 0.28))
    rt = np.linspace(0, 0.28, riser_len, endpoint=False)
    r_freq = 120.0 + 360.0 * (rt / 0.28)
    riser = np.sin(2 * np.pi * np.cumsum(r_freq) / sr) * (rt / 0.28) * np.exp(-rt * 4.0) * 0.28
    stereo[:riser_len, 0] += riser
    stereo[:riser_len, 1] += riser

    # Tactile beat-synced pop cues on main beat cuts + lighter micro-ticks on ~1.8s sub-reveals
    if beats:
        pop_len = int(sr * 0.14)
        pt = np.linspace(0, 0.14, pop_len, endpoint=False)
        freq = 540.0 * np.exp(-pt * 14.0) + 140.0
        pop_wave = np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-pt * 24.0) * 0.36

        tick_len = int(sr * 0.045)
        tt = np.linspace(0, 0.045, tick_len, endpoint=False)
        tfreq = 680.0 * np.exp(-tt * 22.0) + 220.0
        tick_wave = np.sin(2 * np.pi * np.cumsum(tfreq) / sr) * np.exp(-tt * 52.0) * 0.13

        for b_i, b in enumerate(beats):
            if b_i > 0:
                idx0 = int(round(max(0.0, b["start"] - 0.02) * sr))
                idx1 = min(n, idx0 + pop_len)
                if idx1 > idx0:
                    seg = pop_wave[:idx1 - idx0]
                    stereo[idx0:idx1, 0] += seg
                    stereo[idx0:idx1, 1] += seg
            span = max(0.5, b["end"] - b["start"])
            for frac in (0.33, 0.67):
                t_idx0 = int(round((b["start"] + span * frac) * sr))
                t_idx1 = min(n, t_idx0 + tick_len)
                if t_idx1 > t_idx0:
                    tseg = tick_wave[:t_idx1 - t_idx0]
                    stereo[t_idx0:t_idx1, 0] += tseg
                    stereo[t_idx0:t_idx1, 1] += tseg

    fade = int(sr * 1.2)
    env = np.ones(n, dtype=np.float64)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)
    stereo *= env[:, None]
    peak = max(1e-6, float(np.max(np.abs(stereo))))
    stereo = (stereo / peak) * 0.48
    sf.write(out_path, stereo.astype(np.float32), sr)


def load_beat_layers(asset_dir: str, n_beats: int):
    layers = []
    for idx in range(1, n_beats + 1):
        bg_path = os.path.join(asset_dir, f"shot_{idx:02d}_bg.jpg")
        st_path = os.path.join(asset_dir, f"shot_{idx:02d}_stage.png")
        bg = cv2.imread(bg_path, cv2.IMREAD_COLOR)
        st = cv2.imread(st_path, cv2.IMREAD_UNCHANGED)
        if bg is None or st is None or st.shape[2] < 4:
            raise FileNotFoundError(f"Missing layered assets for shot_{idx:02d} in {asset_dir}")

        stages = []
        alphas = []
        for s_idx in (0, 1, 2):
            sub_p = os.path.join(asset_dir, f"shot_{idx:02d}_s{s_idx}.png")
            sub = cv2.imread(sub_p, cv2.IMREAD_UNCHANGED) if os.path.exists(sub_p) else st
            if sub is None or sub.shape[2] < 4:
                sub = st
            stages.append(sub[:, :, :3].astype(np.float32))
            alphas.append(sub[:, :, 3:4].astype(np.float32) / 255.0)

        bg_roi = bg[STAGE_Y:STAGE_Y + STAGE_H, STAGE_X:STAGE_X + STAGE_W].astype(np.float32)
        layers.append({
            "bg": bg,
            "stages": stages,
            "alphas": alphas,
            "bg_roi": bg_roi,
        })
    return layers


def compose_beat_frame(layer: dict, local_prog: float, beat_idx: int, elapsed_s: float = 1.0) -> np.ndarray:
    """Animate sub-beat card highlights every ~1.8s + 0.22s arrival snap + subtle zoom."""
    # Progressive 3-stage selection with 0.14 smooth blend across 0.33 / 0.67 boundaries
    if local_prog < 0.33:
        st_rgb, st_a = layer["stages"][0], layer["alphas"][0]
    elif local_prog < 0.47:
        w = (local_prog - 0.33) / 0.14
        st_rgb = layer["stages"][0] * (1.0 - w) + layer["stages"][1] * w
        st_a = layer["alphas"][0] * (1.0 - w) + layer["alphas"][1] * w
    elif local_prog < 0.67:
        st_rgb, st_a = layer["stages"][1], layer["alphas"][1]
    elif local_prog < 0.81:
        w = (local_prog - 0.67) / 0.14
        st_rgb = layer["stages"][1] * (1.0 - w) + layer["stages"][2] * w
        st_a = layer["alphas"][1] * (1.0 - w) + layer["alphas"][2] * w
    else:
        st_rgb, st_a = layer["stages"][2], layer["alphas"][2]

    # Punchy ease-out arrival snap in first 0.22s so every beat cut hooks the eye
    snap = 0.0
    if 0.0 <= elapsed_s < 0.22:
        u = 1.0 - (elapsed_s / 0.22)
        snap = 0.055 * (u ** 3)

    if beat_idx % 2 == 0:
        scale = 1.0 + 0.045 * local_prog + snap
    else:
        scale = 1.045 - 0.045 * local_prog + snap

    if abs(scale - 1.0) > 1e-4:
        cw = int(round(STAGE_W / scale))
        ch = int(round(STAGE_H / scale))
        x1 = (STAGE_W - cw) // 2
        y1 = (STAGE_H - ch) // 2
        st_rgb = cv2.resize(st_rgb[y1:y1 + ch, x1:x1 + cw], (STAGE_W, STAGE_H), interpolation=cv2.INTER_LINEAR)
        st_a = cv2.resize(st_a[y1:y1 + ch, x1:x1 + cw], (STAGE_W, STAGE_H), interpolation=cv2.INTER_LINEAR)[:, :, None]

    blended_roi = st_rgb * st_a + layer["bg_roi"] * (1.0 - st_a)
    if beat_idx > 0 and 0.0 <= elapsed_s < 0.09:
        flash = 10.0 * (1.0 - elapsed_s / 0.09)
        blended_roi = np.clip(blended_roi + flash, 0, 255)

    frame = layer["bg"].copy()
    frame[STAGE_Y:STAGE_Y + STAGE_H, STAGE_X:STAGE_X + STAGE_W] = blended_roi.astype(np.uint8)
    return frame


def draw_progress_bar(frame: np.ndarray, t: float, duration: float, beats: list[dict], accent: tuple[int, int, int]):
    """Draw sleek animated top progress bar & beat markers at y=112."""
    x1, x2, y1, y2 = 72, 1008, 112, 118
    cv2.rectangle(frame, (x1, y1), (x2, y2), (38, 50, 72), -1)
    prog = min(1.0, max(0.0, t / max(0.01, duration)))
    fill_x = x1 + int(round((x2 - x1) * prog))
    bgr = (accent[2], accent[1], accent[0])  # RGB -> BGR
    if fill_x > x1:
        cv2.rectangle(frame, (x1, y1), (fill_x, y2), bgr, -1)
    # Beat divider ticks
    for b in beats[1:]:
        bx = x1 + int(round((x2 - x1) * (b["start"] / max(0.01, duration))))
        cv2.circle(frame, (bx, (y1 + y2) // 2), 5, (235, 242, 255) if b["start"] <= t else (70, 85, 110), -1)


def assemble_reel(reel: dict, force: bool = False):
    reel_id = reel["id"]
    rdir = os.path.join(BASE, reel_id)
    asset_dir = os.path.join(rdir, "assets")
    timing_path = os.path.join(rdir, "timing.json")
    voice_wav = os.path.join(rdir, "voiceover.wav")
    voice_mp3 = os.path.join(rdir, "voiceover.mp3")
    voice_path = voice_wav if os.path.exists(voice_wav) else voice_mp3
    ass_path = os.path.join(rdir, "subtitles.ass")
    bgm_path = os.path.join(rdir, "bgm.wav")
    out_mp4 = os.path.join(OUTPUT, f"{reel_id}.mp4")

    if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 500_000 and not force:
        print(f"  SKIP (exists): {reel_id}", flush=True)
        return

    timing = json.loads(open(timing_path, "r", encoding="utf-8").read())
    duration = float(timing["duration"])
    beats = timing["beats"]
    n_beats = len(beats)
    assert n_beats == len(reel["beats"]), f"Beat count mismatch for {reel_id}"

    print(f"\n=== Assembling Beat-Synced Reel: {reel_id} ({n_beats} beats, {duration:.2f}s) ===", flush=True)
    make_bgm(duration, bgm_path, beats=beats, force=force)
    layers = load_beat_layers(asset_dir, n_beats)

    ass_escaped = ass_path.replace("\\", "/").replace(":", "\\:")
    total_frames = max(1, int(round(duration * FPS)))
    exact_dur = total_frames / FPS

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", voice_path,
        "-i", bgm_path,
        "-filter_complex",
        f"[0:v]ass='{ass_escaped}'[v];"
        f"[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
        f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,asplit[vo_sc][vo_pad_in];"
        f"[vo_pad_in]apad=whole_dur={exact_dur:.3f}[vo_main];"
        f"[2:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume={BGM_GAIN}[bgm_raw];"
        f"[bgm_raw][vo_sc]sidechaincompress=threshold=0.015:ratio=6:attack=15:release=250[bgm_duck];"
        f"[vo_main][bgm_duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-g", "60",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", f"{exact_dur:.3f}",
        "-movflags", "+faststart",
        out_mp4,
    ]

    ffmpeg_log = os.path.join(rdir, "ffmpeg_assemble.log")
    with open(ffmpeg_log, "wb") as logf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=logf)
        prev_last_frame = None
        last_beat_seen = 0

        try:
            for f_idx in range(total_frames):
                t = f_idx / FPS
                b_idx = n_beats - 1
                for bi, b in enumerate(beats):
                    if t < b["end"]:
                        b_idx = bi
                        break
                b_meta = beats[b_idx]
                b_span = max(0.05, b_meta["end"] - b_meta["start"])
                local_prog = min(1.0, max(0.0, (t - b_meta["start"]) / b_span))

                elapsed_in_beat = t - b_meta["start"]
                frame = compose_beat_frame(layers[b_idx], local_prog, b_idx, elapsed_s=elapsed_in_beat)

                if b_idx > 0:
                    if b_idx != last_beat_seen:
                        prev_last_frame = compose_beat_frame(layers[b_idx - 1], 1.0, b_idx - 1, elapsed_s=1.0)
                        last_beat_seen = b_idx
                    if 0.0 <= elapsed_in_beat < XFADE_SEC and prev_last_frame is not None:
                        alpha_new = elapsed_in_beat / XFADE_SEC
                        frame = cv2.addWeighted(prev_last_frame, 1.0 - alpha_new, frame, alpha_new, 0)

                draw_progress_bar(frame, t, exact_dur, beats, reel["beats"][b_idx]["accent"])
                proc.stdin.write(frame.tobytes())
            proc.stdin.close()
        except BrokenPipeError:
            pass

        rc = proc.wait()
    if rc != 0:
        err_tail = open(ffmpeg_log, "r", encoding="utf-8", errors="replace").read()[-1200:]
        raise RuntimeError(f"FFmpeg failed for {out_mp4}:\n{err_tail}")

    mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"  OK {os.path.basename(out_mp4)}: {mb:.2f} MB ({total_frames} frames @ {FPS}fps, {exact_dur:.2f}s)", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="", help="Only assemble one reel_id")
    parser.add_argument("--force", action="store_true", help="Re-render existing MP4s")
    args = parser.parse_args()

    for reel in REELS:
        if args.only and reel["id"] != args.only:
            continue
        assemble_reel(reel, force=args.force)

    print("\nAll reels assembled -> reels_pipeline/output/", flush=True)


if __name__ == "__main__":
    main()

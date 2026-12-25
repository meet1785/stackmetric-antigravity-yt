# Step 4: Render 1080x1920 dark fintech vector data charts, architecture flows,
# timelines, and clean locked headers -> assets/{shot_XX.jpg, shot_XX_bg.jpg, shot_XX_stage.png}
# Usage: py reels_pipeline/4_prepare_assets.py [--only <reel_id>] [--force]
import argparse
import io
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reels_pipeline.reel_configs import REELS

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
STAGE_X, STAGE_Y, STAGE_W, STAGE_H = 72, 405, 936, 720


def get_font(size: int, bold: bool = True, mono: bool = False):
    if mono:
        cands = [
            "C:/Windows/Fonts/consolab.ttf",
            "C:/Windows/Fonts/consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        ]
    elif bold:
        cands = [
            "C:/Windows/Fonts/bahnschrift.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    else:
        cands = [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def fit_text(draw: ImageDraw.ImageDraw, text: str, max_w: int, start_size: int, min_size: int = 24, bold: bool = True, mono: bool = False):
    sz = start_size
    while sz >= min_size:
        f = get_font(sz, bold=bold, mono=mono)
        bb = draw.textbbox((0, 0), text, font=f)
        if (bb[2] - bb[0]) <= max_w:
            return f
        sz -= 2
    return get_font(min_size, bold=bold, mono=mono)


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        bb = draw.textbbox((0, 0), cand, font=font)
        if (bb[2] - bb[0]) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def make_dark_backdrop(accent: tuple[int, int, int]) -> Image.Image:
    """Create sleek radial-glow + subtle fintech grid 1080x1920 canvas."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (W * 0.65)
    dy = (yy - 760.0) / (H * 0.42)
    dist = np.sqrt(dx * dx + dy * dy)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2

    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :, 0] = 9 + glow * accent[0] * 0.14
    base[:, :, 1] = 13 + glow * accent[1] * 0.14
    base[:, :, 2] = 22 + glow * accent[2] * 0.16
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))

    # Subtle architectural grid inside safe visual area
    draw = ImageDraw.Draw(img, "RGBA")
    for gx in range(0, W, 72):
        draw.line([(gx, 110), (gx, 1650)], fill=(255, 255, 255, 10), width=1)
    for gy in range(120, 1650, 72):
        draw.line([(0, gy), (W, gy)], fill=(255, 255, 255, 10), width=1)
    return img


def render_matplotlib_chart(spec: dict, accent: tuple[int, int, int], step: int | None = None) -> Image.Image:
    """Render high-DPI dark vector bar_chart or line_trend with optional progressive reveal."""
    fig_w, fig_h, dpi = STAGE_W / 150.0, STAGE_H / 150.0, 150
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=dpi)
    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#0F172A")

    acc_hex = "#{:02x}{:02x}{:02x}".format(*accent)
    slate_hex = "#334155"
    kind = spec["kind"]

    title_txt = spec.get("chart_title", "")
    ax.set_title(title_txt, color="#E2E8F0", fontsize=14, fontweight="bold", pad=18, loc="left")

    if kind == "bar_chart":
        labels = spec["labels"]
        vals = spec["values"]
        hi = spec.get("highlight_idx", len(vals) - 1)
        unit = spec.get("unit", "")
        max_lit = len(vals) - 1 if step is None else min(len(vals) - 1, max(0, int(round((step + 1) * len(vals) / 3.0)) - 1))
        colors = [acc_hex if i == hi else slate_hex for i in range(len(vals))]
        bars = ax.bar(labels, vals, color=colors, width=0.52, edgecolor="#1E293B", linewidth=1.2, zorder=3)
        for i, b in enumerate(bars):
            b.set_alpha(1.0 if i <= max_lit else 0.22)
        max_v = max(vals) if vals else 1
        ax.set_ylim(0, max_v * 1.24)
        for i, (b, v) in enumerate(zip(bars, vals)):
            if i > max_lit:
                continue
            lbl = f"{unit}{v:g}" if unit == "$" or unit.startswith("$") else f"{v:g}{unit}"
            if unit == "$B":
                lbl = f"${v:g}B"
            ax.text(
                b.get_x() + b.get_width() / 2,
                v + max_v * 0.03,
                lbl,
                ha="center",
                va="bottom",
                color=acc_hex if i == hi else "#F8FAFC",
                fontsize=14,
                fontweight="bold",
            )
    elif kind == "line_trend":
        xs = list(range(len(spec["x_labels"])))
        vals = spec["values"]
        unit = spec.get("unit", "")
        vmin, vmax = min(vals), max(vals)
        pad = max(1.0, (vmax - vmin) * 0.25)
        ax.set_ylim(vmin - pad * 0.8, vmax + pad * 1.1)
        ax.plot(xs, vals, color=slate_hex, linewidth=2.0, linestyle=":", alpha=0.45, zorder=1)
        k_pts = len(vals) if step is None else min(len(vals), max(2 if step == 0 else 3, int(round(len(vals) * (step + 1) / 3.0))))
        px, pv = xs[:k_pts], vals[:k_pts]
        ax.plot(px, pv, color=acc_hex, linewidth=4.0, marker="o", markersize=11,
                markerfacecolor="#FFFFFF", markeredgecolor=acc_hex, markeredgewidth=3.0, zorder=4)
        ax.fill_between(px, vmin - pad * 0.8, pv, color=acc_hex, alpha=0.16, zorder=2)
        if spec.get("threshold") is not None and (step is None or step >= 1):
            th = spec["threshold"]
            ax.axhline(th, color="#F43F5E", linestyle="--", linewidth=2.0, alpha=0.85, zorder=3)
            if spec.get("threshold_label"):
                ax.text(0.02, th + pad * 0.08, spec["threshold_label"], color="#FDA4AF", fontsize=11, fontweight="bold")
        for x, v in zip(px, pv):
            lbl = f"${v:g}B" if unit == "$B" else (f"{v:,}" if v >= 1000 and not unit else f"{v:g}{unit}")
            ax.text(
                x, v + pad * 0.22, lbl,
                ha="center", va="bottom", color="#FFFFFF", fontsize=13, fontweight="bold", zorder=6,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#0F172A", edgecolor="#334155", linewidth=0.9, alpha=0.92),
            )
        ax.set_xticks(xs)
        ax.set_xticklabels(spec["x_labels"])

    ax.grid(axis="y", color="#1E293B", linestyle="-", linewidth=1.0, zorder=0)
    ax.tick_params(axis="x", colors="#CBD5E1", labelsize=11.5, length=0, pad=10)
    ax.tick_params(axis="y", colors="#64748B", labelsize=10, length=0)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#334155")

    plt.tight_layout(pad=1.6)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor(), dpi=dpi)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGBA").resize((STAGE_W, STAGE_H), Image.Resampling.LANCZOS)


def render_stage_graphic(spec: dict, accent: tuple[int, int, int], step: int | None = None) -> Image.Image:
    """Create crisp 936x720 visual card with optional sub-beat progressive highlight stage (0/1/2)."""
    kind = spec["kind"]
    if kind in ("bar_chart", "line_trend"):
        canvas = Image.new("RGBA", (STAGE_W, STAGE_H), (15, 23, 42, 245))
        chart = render_matplotlib_chart(spec, accent, step=step)
        canvas.alpha_composite(chart, (0, 0))
    else:
        canvas = Image.new("RGBA", (STAGE_W, STAGE_H), (15, 23, 42, 242))
        d = ImageDraw.Draw(canvas, "RGBA")

        def dim(rgba: tuple[int, int, int, int], lit: bool) -> tuple[int, int, int, int]:
            return rgba if lit else (rgba[0] // 2 + 12, rgba[1] // 2 + 18, rgba[2] // 2 + 28, max(70, rgba[3] // 3))

        if kind == "kpi_hero":
            f_lbl = fit_text(d, spec["hero_label"], STAGE_W - 80, 26, 20, bold=True)
            bb_l = d.textbbox((0, 0), spec["hero_label"], font=f_lbl)
            d.text(((STAGE_W - (bb_l[2] - bb_l[0])) // 2, 56), spec["hero_label"], font=f_lbl, fill=(148, 163, 184, 255))

            f_hero = fit_text(d, spec["hero"], STAGE_W - 100, 148, 72, bold=True, mono=False)
            bb_h = d.textbbox((0, 0), spec["hero"], font=f_hero)
            hw, hh = bb_h[2] - bb_h[0], bb_h[3] - bb_h[1]
            hx, hy = (STAGE_W - hw) // 2, 130 + max(0, (240 - hh) // 2)
            d.rounded_rectangle([56, 120, STAGE_W - 56, 405], radius=24, fill=(22, 33, 56, 235), outline=(*accent, 180), width=2)
            d.text((hx, hy), spec["hero"], font=f_hero, fill=(*accent, 255))

            cards = spec.get("cards", [])
            n = max(1, len(cards))
            gap = 20
            cw = (STAGE_W - 96 - gap * (n - 1)) // n
            for i, (c_lbl, c_val, c_sub) in enumerate(cards):
                lit = step is None or i <= step
                active = step is not None and i == step
                cx = 48 + i * (cw + gap)
                cy = 445
                outline_c = (*accent, 230) if active else dim((71, 85, 105, 255), lit)
                d.rounded_rectangle([cx, cy, cx + cw, cy + 215], radius=18, fill=dim((24, 34, 54, 255), lit), outline=outline_c, width=3 if active else 2)
                d.rectangle([cx + 22, cy + 16, cx + cw - 22, cy + 22], fill=dim((*accent, 235), lit))
                f1 = fit_text(d, c_lbl, cw - 32, 24, 18, bold=True)
                f2 = fit_text(d, c_val, cw - 32, 48, 28, bold=True)
                f3 = fit_text(d, c_sub, cw - 32, 24, 18, bold=False)
                d.text((cx + 20, cy + 40), c_lbl, font=f1, fill=dim((148, 163, 184, 255), lit))
                d.text((cx + 20, cy + 88), c_val, font=f2, fill=dim((255, 255, 255, 255), lit))
                d.text((cx + 20, cy + 158), c_sub, font=f3, fill=dim((*accent, 255), lit))

        elif kind == "flow_diagram":
            ft = fit_text(d, spec["title"], STAGE_W - 80, 30, 22, bold=True)
            d.text((44, 34), spec["title"], font=ft, fill=(226, 232, 240, 255))
            nodes = spec["nodes"]
            top_y = 98
            box_h = 148
            arrow_gap = 46
            for i, (title, sub, col) in enumerate(nodes):
                lit = step is None or i <= step
                ny = top_y + i * (box_h + arrow_gap)
                d.rounded_rectangle([56, ny, STAGE_W - 56, ny + box_h], radius=20, fill=dim((22, 33, 56, 255), lit), outline=dim((*col, 220), lit), width=3)
                d.rounded_rectangle([56, ny, 76, ny + box_h], radius=6, fill=dim((*col, 255), lit))
                f_n = fit_text(d, title, STAGE_W - 180, 38, 26, bold=True)
                f_s = fit_text(d, sub, STAGE_W - 180, 27, 20, bold=False)
                d.text((104, ny + 30), title, font=f_n, fill=dim((255, 255, 255, 255), lit))
                d.text((104, ny + 84), sub, font=f_s, fill=dim((186, 198, 216, 255), lit))
                if i < len(nodes) - 1:
                    a_lit = step is None or i < step
                    ax_mid = STAGE_W // 2
                    ay1, ay2 = ny + box_h + 6, ny + box_h + arrow_gap - 6
                    a_col = dim((*col, 230), a_lit)
                    d.line([(ax_mid, ay1), (ax_mid, ay2 - 8)], fill=a_col, width=5)
                    d.polygon([(ax_mid - 12, ay2 - 12), (ax_mid + 12, ay2 - 12), (ax_mid, ay2 + 2)], fill=a_col)

        elif kind == "split_compare":
            col_w = 408
            gap = 48
            lx, rx = 36, 36 + col_w + gap
            sides = [
                (0, lx, spec["left_title"], spec["left_color"], spec["left_points"]),
                (1, rx, spec["right_title"], spec["right_color"], spec["right_points"]),
            ]
            for s_idx, x0, title, col, pts in sides:
                lit = step is None or step == 2 or step == s_idx
                d.rounded_rectangle([x0, 36, x0 + col_w, STAGE_H - 36], radius=22, fill=dim((20, 30, 48, 255), lit), outline=dim((*col, 200), lit), width=3)
                d.rounded_rectangle([x0, 36, x0 + col_w, 122], radius=22, fill=dim((*col, 230), lit))
                d.rectangle([x0, 96, x0 + col_w, 124], fill=dim((*col, 230), lit))
                fh = fit_text(d, title, col_w - 36, 32, 22, bold=True)
                bb = d.textbbox((0, 0), title, font=fh)
                d.text((x0 + (col_w - (bb[2] - bb[0])) // 2, 60), title, font=fh, fill=dim((255, 255, 255, 255), lit))

                fp = get_font(27, bold=False)
                py = 160
                for pt in pts:
                    d.rounded_rectangle([x0 + 22, py, x0 + col_w - 22, py + 148], radius=14, fill=dim((30, 41, 59, 255), lit))
                    lines = wrap_lines(d, pt, fp, col_w - 76)
                    ty = py + max(18, (148 - len(lines) * 34) // 2)
                    for ln in lines[:3]:
                        d.text((x0 + 40, ty), ln, font=fp, fill=dim((241, 245, 249, 255), lit))
                        ty += 34
                    py += 168

            vx, vy = STAGE_W // 2, STAGE_H // 2
            d.ellipse([vx - 34, vy - 34, vx + 34, vy + 34], fill=(15, 23, 42, 255), outline=(255, 255, 255, 220), width=3)
            fvs = get_font(26, bold=True)
            d.text((vx - 17, vy - 15), "VS", font=fvs, fill=(255, 255, 255, 255))

        elif kind == "timeline_steps":
            ft = fit_text(d, spec["title"], STAGE_W - 80, 30, 22, bold=True)
            d.text((44, 34), spec["title"], font=ft, fill=(226, 232, 240, 255))
            steps = spec["steps"]
            n = len(steps)
            top_y = 104
            step_h = (STAGE_H - top_y - 36) // max(1, n)
            rail_x = 92
            d.line([(rail_x, top_y + 36), (rail_x, top_y + step_h * (n - 1) + 36)], fill=(71, 85, 105, 255), width=5)
            for i, (label, desc, col) in enumerate(steps):
                lit = step is None or i <= step
                cy = top_y + i * step_h
                d.ellipse([rail_x - 20, cy + 20, rail_x + 20, cy + 60], fill=dim((*col, 255), lit), outline=(15, 23, 42, 255), width=4)
                card_h = min(132, step_h - 18)
                d.rounded_rectangle([144, cy + 4, STAGE_W - 44, cy + 4 + card_h], radius=16, fill=dim((24, 34, 54, 255), lit), outline=dim((*col, 200), lit), width=3 if (step is not None and i == step) else 2)
                fl = fit_text(d, label, STAGE_W - 220, 28, 22, bold=True)
                fd = fit_text(d, desc, STAGE_W - 220, 28, 20, bold=False)
                d.text((170, cy + 18), label, font=fl, fill=dim((*col, 255), lit))
                d.text((170, cy + 58), desc, font=fd, fill=dim((241, 245, 249, 255), lit))

    # Rounded mask & subtle crisp outer glass stroke
    mask = Image.new("L", (STAGE_W, STAGE_H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, STAGE_W, STAGE_H], radius=28, fill=255)
    out = Image.new("RGBA", (STAGE_W, STAGE_H), (0, 0, 0, 0))
    out.paste(canvas, (0, 0), mask)
    ImageDraw.Draw(out, "RGBA").rounded_rectangle([1, 1, STAGE_W - 2, STAGE_H - 2], radius=28, outline=(*accent, 175), width=3)
    return out


def render_beat_assets(reel: dict, beat: dict, idx: int, asset_dir: str):
    accent = beat["accent"]
    bg = make_dark_backdrop(accent).convert("RGBA")
    draw = ImageDraw.Draw(bg, "RGBA")

    # 1. Top tag pill (safe below y=135 progress bar)
    tag_txt = beat["tag"].upper()
    f_tag = get_font(28, bold=True)
    tb = draw.textbbox((0, 0), tag_txt, font=f_tag)
    tw = (tb[2] - tb[0]) + 44
    draw.rounded_rectangle([STAGE_X, 148, STAGE_X + tw, 204], radius=14, fill=(24, 34, 54, 240), outline=(*accent, 190), width=2)
    draw.text((STAGE_X + 22, 160), tag_txt, font=f_tag, fill=(*accent, 255))

    # 2. Brand handle top right
    f_wm = get_font(26, bold=True)
    wm = "@stackmetric"
    wb = draw.textbbox((0, 0), wm, font=f_wm)
    draw.text((W - STAGE_X - (wb[2] - wb[0]), 162), wm, font=f_wm, fill=(148, 163, 184, 235))

    # 3. Auto-fitted 2-line headline (strictly bounded inside y=224..384)
    lines = beat["headline"].splitlines()
    f_head = min(
        [fit_text(draw, ln, STAGE_W, 56, 36, bold=True) for ln in lines],
        key=lambda f: f.size,
    )
    hy = 226
    for ln in lines[:2]:
        draw.text((STAGE_X, hy), ln, font=f_head, fill=(255, 255, 255, 255))
        hy += f_head.size + 14

    # 4. Bottom Metric Pill (strictly y=1150..1224, leaving >50px gap above subtitles at y>=1280)
    badge_txt = beat["badge"].upper()
    f_badge = fit_text(draw, badge_txt, STAGE_W - 60, 34, 24, bold=True)
    bb = draw.textbbox((0, 0), badge_txt, font=f_badge)
    bw = (bb[2] - bb[0]) + 56
    by1, by2 = 1150, 1222
    draw.rounded_rectangle([STAGE_X, by1, STAGE_X + bw, by2], radius=16, fill=(*accent, 235))
    # Dark high-contrast text on bright accent pills, white on darker blue/red
    text_col = (9, 13, 22, 255) if sum(accent) > 400 else (255, 255, 255, 255)
    bh = bb[3] - bb[1]
    draw.text((STAGE_X + 28, by1 + (72 - bh) // 2 - 2), badge_txt, font=f_badge, fill=text_col)

    stage = render_stage_graphic(beat["visual"], accent)

    bg_path = os.path.join(asset_dir, f"shot_{idx:02d}_bg.jpg")
    stage_path = os.path.join(asset_dir, f"shot_{idx:02d}_stage.png")
    full_path = os.path.join(asset_dir, f"shot_{idx:02d}.jpg")

    bg.convert("RGB").save(bg_path, quality=94)
    stage.save(stage_path)

    # Save 3 progressive reveal sub-stages so every ~1.8s delivers a fresh visual focus
    for s_idx in (0, 1, 2):
        sub_st = stage if s_idx == 2 else render_stage_graphic(beat["visual"], accent, step=s_idx)
        sub_st.save(os.path.join(asset_dir, f"shot_{idx:02d}_s{s_idx}.png"))

    full = bg.copy()
    full.alpha_composite(stage, (STAGE_X, STAGE_Y))
    full.convert("RGB").save(full_path, quality=94)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="", help="Only build assets for one reel_id")
    parser.add_argument("--force", action="store_true", help="Overwrite existing assets")
    args = parser.parse_args()

    for reel in REELS:
        reel_id = reel["id"]
        if args.only and reel_id != args.only:
            continue
        asset_dir = os.path.join(BASE, reel_id, "assets")
        os.makedirs(asset_dir, exist_ok=True)
        print(f"\n  Rendering dark-fintech vector cards: {reel_id} ({len(reel['beats'])} beats)...", flush=True)
        for idx, beat in enumerate(reel["beats"], 1):
            full_path = os.path.join(asset_dir, f"shot_{idx:02d}.jpg")
            stage_path = os.path.join(asset_dir, f"shot_{idx:02d}_stage.png")
            s0_path = os.path.join(asset_dir, f"shot_{idx:02d}_s0.png")
            if os.path.exists(full_path) and os.path.exists(stage_path) and os.path.exists(s0_path) and not args.force:
                print(f"    SKIP shot_{idx:02d}", flush=True)
                continue
            render_beat_assets(reel, beat, idx, asset_dir)
            print(f"    OK shot_{idx:02d} ({beat['visual']['kind']})", flush=True)

    print("\nAll bespoke editorial assets rendered.", flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Visual QA Safe Zone Overlay Tool (9:16 TikTok / Reels / Shorts).

Extracts representative frames from a 1 fps preview MP4, draws the strict
9:16 Safe Zone grid (top=200px, bottom=380px, left=60px, right=150px +
simulated right-hand social action buttons), and builds a contact sheet.

Usage:
  python3 scripts/qa_safezone_overlay.py \
    --preview workspace/qa_frames/preview_1fps.mp4 \
    --timestamps 4.0,12.0,22.0,36.0,70.0,115.0,145.0,208.0,245.0,288.0 \
    --out-dir workspace/qa_frames
"""

import argparse
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def overlay_safe_zone(img_path: Path, out_path: Path, label: str):
    im = Image.open(img_path).convert("RGBA")
    W, H = im.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)

    danger = (239, 68, 68, 52)
    draw.rectangle([0, 0, W, 200], fill=danger)
    draw.rectangle([0, H - 380, W, H], fill=danger)
    draw.rectangle([0, 200, 60, H - 380], fill=danger)
    draw.rectangle([W - 150, 200, W, H - 380], fill=danger)
    draw.rectangle([60, 200, W - 150, H - 380], outline=(34, 197, 94, 240), width=4)

    for cy in [980, 1110, 1240, 1370]:
        draw.ellipse([W - 118, cy - 32, W - 54, cy + 32], outline=(255, 255, 255, 190), width=3)

    font = ImageFont.load_default()
    draw.text((76, 165), f"SAFE ZONE CHECK: {label} (top=200 bottom=380 left=60 right=150)", fill=(255, 255, 255, 245), font=font)
    draw.text((76, H - 365), "DANGER ZONE: TikTok / Reels / Shorts Caption & Nav (380px)", fill=(255, 220, 220, 235), font=font)

    Image.alpha_composite(im, ov).convert("RGB").save(out_path, "PNG", optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", required=True, help="Path to 1fps preview MP4")
    ap.add_argument("--timestamps", required=True, help="Comma-separated timestamps in seconds")
    ap.add_argument("--out-dir", required=True, help="Output directory for PNGs")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    times = [float(x.strip()) for x in args.timestamps.split(",") if x.strip()]

    thumbs = []
    for idx, ts in enumerate(times, 1):
        clean_png = out_dir / f"qa_{idx:02d}.png"
        grid_png = out_dir / f"qa_{idx:02d}_safezone.png"
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{ts:.2f}",
            "-i", args.preview, "-frames:v", "1", str(clean_png),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        overlay_safe_zone(clean_png, grid_png, f"frame_{idx:02d} @ t={ts:.1f}s")
        thumbs.append(Image.open(grid_png).resize((360, 640), Image.Resampling.LANCZOS))
        print(f"  [QA] qa_{idx:02d} @ t={ts:6.2f}s -> {grid_png.name}")

    cols = min(5, len(thumbs))
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (360 * cols, 640 * rows), (10, 15, 25))
    for i, th in enumerate(thumbs):
        sheet.paste(th, ((i % cols) * 360, (i // cols) * 640))
    sheet_path = out_dir / "qa_contact_sheet_safezone.png"
    sheet.save(sheet_path, "PNG", optimize=True)
    print(f"[OK] Saved Safe Zone contact sheet: {sheet_path}")


if __name__ == "__main__":
    main()

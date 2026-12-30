#!/usr/bin/env python3
"""Overlay TikTok / Reels / YouTube Shorts 9:16 Safe Zone guides onto rendered
1080x1920 PNG frames and assemble a visual QA contact sheet.

Usage:
  python3 qa_safezone_overlay.py <input_dir_with_pngs> <output_dir>
"""

import sys
from pathlib import Path
from PIL import Image, ImageDraw

SAFE_TOP = 200
SAFE_BOTTOM = 380
SAFE_LEFT = 60
SAFE_RIGHT = 150


def draw_safezone(img: Image.Image) -> Image.Image:
    w, h = img.size
    out = img.convert("RGBA")
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    red_fill = (239, 68, 68, 72)
    green_stroke = (52, 211, 153, 220)

    # Exclusion zones (top, bottom, left, right)
    d.rectangle([0, 0, w, SAFE_TOP], fill=red_fill)
    d.rectangle([0, h - SAFE_BOTTOM, w, h], fill=red_fill)
    d.rectangle([0, SAFE_TOP, SAFE_LEFT, h - SAFE_BOTTOM], fill=red_fill)
    d.rectangle([w - SAFE_RIGHT, SAFE_TOP, w, h - SAFE_BOTTOM], fill=red_fill)

    # Safe stage outline
    d.rectangle(
        [SAFE_LEFT, SAFE_TOP, w - SAFE_RIGHT, h - SAFE_BOTTOM],
        outline=green_stroke,
        width=4,
    )
    return Image.alpha_composite(out, overlay).convert("RGB")


def main():
    if len(sys.argv) < 3:
        print("Usage: python3 qa_safezone_overlay.py <input_dir> <output_dir>")
        sys.exit(1)

    in_dir = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)

    frames = sorted(in_dir.glob("*.png"))
    if not frames:
        raise SystemExit(f"No PNG frames found in {in_dir}")

    thumbs = []
    for f in frames:
        if f.name.endswith("_safezone.png") or "contact_sheet" in f.name:
            continue
        im = Image.open(f)
        marked = draw_safezone(im)
        marked.save(out_dir / f"{f.stem}_safezone.png")
        thumbs.append(marked.resize((360, 640), Image.Resampling.LANCZOS))

    cols = min(5, len(thumbs))
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 360, rows * 640), (10, 16, 28))
    for i, th in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(th, (c * 360, r * 640))
    sheet_path = out_dir / "qa_contact_sheet_safezone.png"
    sheet.save(sheet_path)
    print(f"[OK] Generated {len(thumbs)} Safe Zone QA frames + {sheet_path}")


if __name__ == "__main__":
    main()

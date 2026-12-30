#!/usr/bin/env python3
"""Render 4 optical-grade 1920x1080 (16:9) Liquid Glass background plates
using headless Chromium + real CSS backdrop-filter: blur(26px) saturate(185%)
brightness(0.84) + specular rim highlights.

ZERO text is baked into these plates — every title, KPI, chart bar, bullet,
and badge is placed on top as 100% editable native PowerPoint objects.
"""

from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
from playwright.sync_api import sync_playwright

OUT_DIR = Path("/home/antigravity/liquid_glass_pptx_demo/plates")
OUT_DIR.mkdir(parents=True, exist_ok=True)
SRC_PHOTO = Path("/home/antigravity/dbsh_video_project/web/photos/p01_hanoi_skyline.jpg")


def make_photo_assets():
    """Prepare sharp rounded-corner card photo + 1/4-res optical bokeh backdrop."""
    im = Image.open(SRC_PHOTO).convert("RGB")
    w, h = im.size
    # Cover crop to 1920x1080 for slide 4 backdrop
    target_ratio = 16 / 9
    if w / h > target_ratio:
        nw = int(h * target_ratio)
        left = (w - nw) // 2
        bg = im.crop((left, 0, left + nw, h))
    else:
        nh = int(w / target_ratio)
        top = (h - nh) // 2
        bg = im.crop((0, top, w, top + nh))
    bg = bg.resize((1920, 1080), Image.Resampling.LANCZOS)

    # Exact cinematic-blur-backdrop 1/4-res Gaussian bokeh recipe
    small = bg.resize((480, 270), Image.Resampling.LANCZOS)
    small = small.filter(ImageFilter.GaussianBlur(radius=4.5))
    small = ImageEnhance.Brightness(small).enhance(0.82)
    small = ImageEnhance.Color(small).enhance(1.18)
    bokeh = small.resize((1920, 1080), Image.Resampling.BICUBIC)
    bokeh.save(OUT_DIR / "slide4_bokeh_src.jpg", quality=94)

    # Sharp cover-cropped rounded photo for Slide 4 foreground card (920x640)
    pw, ph = 920, 640
    pratio = pw / ph
    if w / h > pratio:
        nw = int(h * pratio)
        left = (w - nw) // 2
        fg = im.crop((left, 0, left + nw, h))
    else:
        nh = int(w / pratio)
        top = (h - nh) // 2
        fg = im.crop((0, top, w, top + nh))
    fg = fg.resize((pw, ph), Image.Resampling.LANCZOS).convert("RGBA")

    # Smooth antialiased rounded-rectangle alpha mask (radius 28px at 1x -> draw 2x)
    mask = Image.new("L", (pw * 2, ph * 2), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, pw * 2 - 1, ph * 2 - 1], radius=56, fill=255)
    mask = mask.resize((pw, ph), Image.Resampling.LANCZOS)
    fg.putalpha(mask)
    fg.save(OUT_DIR / "slide4_photo_sharp.png")
    print("[OK] Prepared slide4_bokeh_src.jpg and slide4_photo_sharp.png")


GLASS_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1920px; height: 1080px; overflow: hidden;
  position: relative; background: #07111e;
}
.bg-layer { position: absolute; inset: 0; z-index: 0; }
.vignette {
  position: absolute; inset: 0; z-index: 5; pointer-events: none;
  background:
    radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 48%, rgba(4,10,22,0.46) 100%),
    linear-gradient(180deg, rgba(4,10,22,0.34) 0%, rgba(4,10,22,0) 20%, rgba(4,10,22,0) 78%, rgba(4,10,22,0.46) 100%);
}
.grid-subtle {
  position: absolute; inset: 0; z-index: 2; pointer-events: none;
  background-image:
    linear-gradient(rgba(255,255,255,0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.045) 1px, transparent 1px);
  background-size: 72px 72px;
}
.glass {
  position: absolute; z-index: 10; overflow: hidden;
  background: linear-gradient(
    148deg,
    rgba(255, 255, 255, 0.21) 0%,
    rgba(214, 232, 255, 0.11) 44%,
    rgba(10, 20, 38, 0.36) 100%
  );
  -webkit-backdrop-filter: blur(28px) saturate(185%) brightness(0.84);
  backdrop-filter: blur(28px) saturate(185%) brightness(0.84);
  border: 1.5px solid rgba(255, 255, 255, 0.44);
  box-shadow:
    0 28px 72px rgba(3, 10, 24, 0.46),
    0 8px 20px rgba(3, 10, 24, 0.25),
    inset 0 1.5px 1px rgba(255, 255, 255, 0.68),
    inset 1.5px 0 1px rgba(255, 255, 255, 0.30),
    inset 0 -1px 1px rgba(255, 255, 255, 0.14);
  border-radius: 36px;
}
.glass::before {
  content: ''; position: absolute; inset: 0; border-radius: inherit;
  background: linear-gradient(
    165deg,
    rgba(255, 255, 255, 0.22) 0%,
    rgba(255, 255, 255, 0.05) 26%,
    rgba(255, 255, 255, 0.0) 52%
  );
}
.glass-soft {
  background: linear-gradient(
    148deg,
    rgba(255, 255, 255, 0.16) 0%,
    rgba(214, 232, 255, 0.08) 48%,
    rgba(10, 20, 38, 0.30) 100%
  );
  border-radius: 28px;
}
"""


def aurora_html(base_grad, blobs, panels_html, bg_img_url=None):
    bg_media = (
        f'<img src="{bg_img_url}" style="width:100%;height:100%;object-fit:cover;transform:scale(1.04);" />'
        if bg_img_url
        else f'<div style="width:100%;height:100%;background:{base_grad};"></div>'
    )
    blob_divs = "".join(
        f'<div style="position:absolute;left:{x}px;top:{y}px;width:{r*2}px;height:{r*2}px;'
        f'margin-left:-{r}px;margin-top:-{r}px;border-radius:50%;'
        f'background:radial-gradient(circle, {col} 0%, rgba(0,0,0,0) 70%);"></div>'
        for x, y, r, col in blobs
    )
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"/><style>{GLASS_CSS}</style></head>
<body>
  <div class="bg-layer">{bg_media}{blob_divs}</div>
  <div class="grid-subtle"></div>
  <div class="vignette"></div>
  {panels_html}
</body></html>"""


SLIDES = {
    # Slide 1: Cover Hero — Left main glass hero card + Right accent glass metric column
    "plate_01_cover.png": aurora_html(
        "linear-gradient(135deg, #071324 0%, #0e2847 50%, #07111e 100%)",
        [
            (380, 320, 560, "rgba(14, 165, 233, 0.62)"),
            (1420, 740, 620, "rgba(245, 158, 11, 0.52)"),
            (1160, 220, 480, "rgba(16, 185, 129, 0.42)"),
        ],
        """
        <div class="glass" style="left:110px;top:170px;width:1180px;height:740px;"></div>
        <div class="glass glass-soft" style="left:1335px;top:170px;width:475px;height:350px;"></div>
        <div class="glass glass-soft" style="left:1335px;top:560px;width:475px;height:350px;"></div>
        """,
    ),
    # Slide 2: KPI Left + Animated-Style Bar Chart Right
    "plate_02_kpi_chart.png": aurora_html(
        "linear-gradient(135deg, #061423 0%, #102a46 48%, #0a1728 100%)",
        [
            (320, 760, 580, "rgba(56, 189, 248, 0.60)"),
            (1540, 280, 600, "rgba(251, 191, 36, 0.50)"),
            (920, 540, 460, "rgba(99, 102, 241, 0.36)"),
        ],
        """
        <div class="glass" style="left:110px;top:245px;width:620px;height:690px;"></div>
        <div class="glass" style="left:770px;top:245px;width:1040px;height:690px;"></div>
        """,
    ),
    # Slide 3: 3-Row Comparison / Strategy Stack
    "plate_03_stack.png": aurora_html(
        "linear-gradient(135deg, #071923 0%, #0d2b3e 52%, #07131e 100%)",
        [
            (460, 260, 560, "rgba(16, 185, 129, 0.56)"),
            (1520, 660, 600, "rgba(14, 165, 233, 0.54)"),
            (960, 880, 520, "rgba(245, 158, 11, 0.44)"),
        ],
        """
        <div class="glass glass-soft" style="left:110px;top:260px;width:1700px;height:200px;"></div>
        <div class="glass glass-soft" style="left:110px;top:495px;width:1700px;height:200px;"></div>
        <div class="glass glass-soft" style="left:110px;top:730px;width:1700px;height:200px;"></div>
        """,
    ),
    # Slide 4: Photo-in-Glass Documentary Slide over Real 1/4-Res Bokeh Hanoi Photo
    "plate_04_photo_bokeh.png": aurora_html(
        "#07111e",
        [
            (1420, 320, 520, "rgba(56, 189, 248, 0.16)"),
            (460, 800, 480, "rgba(251, 191, 36, 0.16)"),
        ],
        """
        <div class="glass" style="left:100px;top:175px;width:980px;height:700px;"></div>
        <div class="glass" style="left:1120px;top:175px;width:700px;height:700px;"></div>
        """,
        bg_img_url=(OUT_DIR / "slide4_bokeh_src.jpg").as_uri(),
    ),
}


def main():
    make_photo_assets()
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        for fname, html in SLIDES.items():
            tmp_html = OUT_DIR / (fname.replace(".png", ".html"))
            tmp_html.write_text(html, encoding="utf-8")
            page.goto(tmp_html.as_uri(), wait_until="load")
            page.wait_for_timeout(120)
            out_png = OUT_DIR / fname
            page.screenshot(path=str(out_png))
            print(f"[OK] Rendered {out_png} ({out_png.stat().st_size // 1024} KB)")
            tmp_html.unlink(missing_ok=True)
        browser.close()


if __name__ == "__main__":
    main()

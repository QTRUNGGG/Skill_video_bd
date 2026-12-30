---
name: liquid-glass-pptx
description: Build editable 16:9 PowerPoint (.pptx) presentations combining optical-grade translucent Liquid Glass backgrounds and 1/4-res Gaussian Bokeh plates (rendered via headless Chromium CSS backdrop-filter) with 100% native, editable PowerPoint textboxes, KPIs, rounded horizontal bar charts, badges, and photo cards via python-pptx. Topic-agnostic and decoupled from map or video-editing workflows.
---

# Liquid Glass Hybrid PowerPoint (`.pptx`) System

Create Apple Keynote-caliber **`.pptx` slide decks** where **all glass refraction, specular rim highlights, and Gaussian bokeh** are rendered optically via headless Chromium CSS `backdrop-filter`, while **every single title, body line, KPI number, bar chart, pill badge, and caption** remains a **100% native, editable PowerPoint object** (`python-pptx`).

> **Why Hybrid beats pure-PowerPoint glass:** PowerPoint has no live CSS `backdrop-filter: blur()` engine. By baking only the zero-text glass backdrop plates (`1920×1080` PNG) and layering native editable PowerPoint elements on top, you get real optical glass optics **and** full drag/edit compatibility in PowerPoint, Keynote, and Google Slides.

---

## Bundled Templates, Scripts & Visual References

Fetch these ready-to-use files via `get_skill_resources`:
- `templates/liquid_glass_template_16x9.pptx` — Verified 4-slide 16:9 editable PowerPoint template (Cover Hero, KPI + Bar Chart, 3-Row Stack, Photo-in-Glass Bokeh) ready to duplicate/edit directly without rebuilding from scratch.
- `templates/preview/slide-1.png` .. `slide-4.png` — Ground-truth rendered previews for visual QA comparison.
- `scripts/render_glass_plates.py` — Generates `1920×1080` Chromium-rendered Liquid Glass backdrop plates (`plate_01_cover.png`, `plate_02_kpi_chart.png`, `plate_03_stack.png`, `plate_04_photo_bokeh.png`) plus optional 1/4-res optical bokeh & rounded-corner foreground PNG from any input photo.
- `scripts/build_hybrid_pptx.py` — Generates a 16:9 (`13.333" × 7.5"`) editable `.pptx` deck with precise `px → inches` coordinate mapping, XML alpha transparency shapes, anti-glare text shadows, **smooth auto-playing OOXML `<p:timing>` entrance animations** (`fade`, `float_up`, `zoom_in`, `wipe_right` bar fills with `decel="100000"`), and Fade slide transitions (ready for 1-click **Morph**).

---

## 1. Prerequisites

```bash
pip install python-pptx pillow lxml playwright
# Use preinstalled Google Chrome/Chromium (/usr/bin/google-chrome) or:
# playwright install chromium
# Optional (for mandatory visual QA PDF->PNG previews):
sudo apt-get install -y libreoffice-impress poppler-utils
```

Install **`Be Vietnam Pro`** (or **`Inter`**) locally into `~/.local/share/fonts/` and run `fc-cache -f ~/.local/share/fonts/` so LibreOffice matches your desktop PowerPoint metrics cleanly.

---

## 2. Critical Typography Scale Rule (`1920×1080` → `13.333" × 7.5"`)

This is the #1 pitfall when converting web/CSS designs into PowerPoint:
- A `16:9` widescreen PowerPoint slide (`13.333" × 7.5"`) is **`960 × 540 pt`**.
- Therefore **`1 pt` in PowerPoint = `2 px` on a `1920×1080` CSS canvas**!
- Always scale CSS pixel font sizes down to calibrated PowerPoint `Pt` sizes:

| Role | `1920×1080` CSS Feel | Calibrated PowerPoint `Pt` | Rules |
| :--- | :--- | :--- | :--- |
| Slide Kicker | `21px` | `10 – 10.5 pt` | Uppercase, tracked (`spc=140`), bold |
| Cover Hero Title | `72px` | `34 – 36 pt` | Max 2 lines, bold |
| Slide Header Title | `50px` | `22.5 – 25 pt` | Max 1 line |
| Big KPI Number | `104px` | `48 – 52 pt` | Bold, accent color (`Cyan` / `Gold`) |
| Card Title / Row Label | `28–36px` | `14 – 17.5 pt` | Bold, single line whenever possible |
| Body Copy | `25–29px` | `12 – 14 pt` | `line_spacing=1.35–1.45`, max 2–3 lines |
| Pill Tag / Source Footer | `19–21px` | `9.5 – 10.5 pt` | Crisp white or muted slate |

---

## 3. Core Visual & Editing Rules

1. **Zero baked text in plate PNGs:** Plates contain **only** background aurora/photo bokeh, subtle `72px` architectural grid, vignette, and `.glass` panels (`blur(28px) saturate(185%) brightness(0.84)`, `1.5px` white `44%` specular border, soft inner highlight).
2. **XML Alpha Transparency for Native Shapes:** Always use XML `<a:alpha val="..."/>` on rounded pills, bar tracks, and soft stat sub-boxes so translucent layering matches the glass aesthetic natively.
3. **Subtle Text Shadow for Contrast:** Apply `<a:outerShdw>` (`#040A16`, `52%` opacity, `blur=5pt`, `dist=1.5pt`) on white text runs so headings stay razor-sharp even over bright gold or cyan glass refraction.
4. **Photo-in-Glass Bokeh Formula (Slide Layout C):**
   - Crop photo to `16:9` → downscale to **`480×270`** (`1/4 res`) → `GaussianBlur(4.5)` → `Brightness(0.82)` → `Color(1.18)` → bicubic upscale to `1920×1080`.
   - Crop the **same photo** sharply to foreground card aspect ratio (`920×640`) with an antialiased `2×` rounded-corner alpha mask (`radius=28px`).
5. **1-Click Morph Transitions:** The script attaches clean `fade` transitions automatically. In PowerPoint or Keynote, select all slides → **Transitions → Morph** for fluid Keynote-style glass motion.

---

## 4. Mandatory Visual QA Loop

Always convert the generated `.pptx` to PNGs before delivering:

```bash
libreoffice --headless --convert-to pdf --outdir qa output.pptx
pdftoppm -png -r 150 qa/output.pdf qa/slide
```

Visually inspect every `qa/slide-*.png` and verify:
- Zero text overflow, awkward single-word orphan wraps, or overlapping shapes.
- Balanced padding inside every glass card (`>= 50px` left/right inner margin on `1920×1080` grid).
- Clean single-line chart labels and right-aligned values.

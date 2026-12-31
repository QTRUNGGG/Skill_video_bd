---
name: news-press-highlight
description: Capture clean 2x Retina screenshots of real Vietnamese (VnExpress, Tuoi Tre, Thanh Nien, CafeF, VietNamNet, VTV, VnEconomy) and reputable International (AP News, Reuters, BBC, CNBC, The Guardian, Al Jazeera, Nikkei Asia, Bloomberg, FT) news articles via Playwright, automatically strip ads/cookie banners/popups, locate pixel-exact ZERO-BLEED multi-line DOM bounding boxes (mathematically enforcing crisp white inter-line clearance with zero vertical smearing/overlap and pure bright white paper), and animate razor-sharp cool-tone Ice Cyan / Mint highlighter marker sweeps (CapCut / Vox / Johnny Harris editorial style) in 3 cinematic modes for 9:16/16:9 60fps videos or high-res PPTX/Web inserts.
---

# News & Press Screenshot Highlighter (`news-press-highlight` · v2 Zero-Bleed Precision)

Automate the iconic **Vietnamese CapCut / Vox / Johnny Harris** newspaper-clipping & headline-highlighting workflow using **real captured articles** (both Vietnamese and authoritative International outlets), **100% pure crisp white editorial paper**, **mathematically zero-bleed highlight strokes**, and **strict cool highlighter tones (zero warm colors)**.

> **Standalone Scope:** This skill handles capturing authentic press articles, stripping ad/cookie clutter, and animating surgical cool-tone highlighter sweeps for Video (`9:16` / `16:9`) or crisp static PNGs for `cool-deck-pptx` / Web.

---

## Bundled Files

- `tokens/design_tokens.json` & `tokens/tokens.css` — Synchronized Dual-Mode Cool palette (`light` Academic Light & `dark` True Obsidian Luxury Dark `#06080B`) and unified `Inter` typography.
- `tokens/sfx_catalog.json` — Verified real royalty-free Mixkit Foley clips (`marker_line`, `pencil_short`, `paper_slide`, `paper_flip`, `paper_quick`, `camera_shutter`, `air_whoosh`).
- `scripts/capture_article.py` — Playwright live-URL capture engine with ad/cookie/sticky-header/sidebar stripping, **glyph-tight zero-bleed multi-line bounding-box math** (preserving Vietnamese stacked diacritics while guaranteeing a strictly positive white gap between consecutive wrapped lines), anti-bot challenge detection, and `--reconstruct` fallback for hard-paywalled outlets.
- `templates/press_highlight_stage.html` — Deterministic `window.seek(t)` HTML5 stage featuring authentic integrated publication masthead headers, subtle newsprint paper fiber grain, crisp `isolation: isolate` + `mix-blend-mode: multiply` marker layers (keeping original black ink 100% razor-sharp), and `clip-path` left-to-right chisel-tip marker sweeps.
- `scripts/mix_press_sfx.py` — Zero-dependency pure-FFmpeg Foley SFX mixer: automatically reads highlighted line counts from `*_meta.json`, syncs paper slide/flip + alternating felt-marker strokes (`marker_line` / `pencil_short` with subtle organic pitch shift) + zoom whoosh to exact milliseconds, and masters to `-16.0 LUFS / -1.5 dBTP`.
- `scripts/render_press_highlight.py` — Exports crisp PNG frames (for PPTX/Web) or deterministic 60fps H.264 MP4 clips with **auto-synced Foley SFX audio** (pass `--no-sfx` only if a silent track is desired).

---

## 1. Zero-Bleed Highlight Engineering ("Không bị lem")

Why naive article highlighters look smeared — and how v2 eliminates it completely:
1. **Strict Inter-Line Clearance Math (`cleanAndTightenLines`):** Instead of using raw CSS line-box heights with vertical padding (which causes wrapped lines to overlap and double-darken), `capture_article.py` measures each element's exact computed `fontSize`, fits bar height cleanly around Vietnamese diacritics (`min(r.h * 0.94, fontSize * 1.24)`), and enforces a **minimum crisp white gap (`>= max(3.5px, fontSize * 0.12)`)** between every pair of consecutive lines.
2. **True Pure-White Paper + Isolated `multiply` Layer:** Never overlay a muddy grey scrim on top of the highlighted article. `.clip-stage` uses `isolation: isolate`, `.press-img` stays pure crisp `#FFFFFF` with subtle paper fiber grain (`opacity: 0.025`), and `.hl-layer` applies `mix-blend-mode: multiply` directly over `.press-img` so black article ink stays **100% jet-black** while white paper tints cleanly to luminous **Ice Cyan (`#8BE8FF`)** (headlines) or **Glacial Mint (`#8DF3D7`)** (body quotes).
3. **`clip-path` Chisel-Tip Sweep (Zero Corner Distortion):** Sweeps left-to-right using `clip-path: inset(0 X% 0 0)` with crisp `3px` corners and zero blurred inset shadows.
4. **Integrated Editorial Masthead:** Publication name, domain, and date sit cleanly in an integrated top editorial bar on the white page so no floating badge ever covers the headline or article image.

---

## 2. Source Selection Rule (Vietnam + International)

- **Vietnam domestic policy, economy, tech, society:** **VnExpress**, **Tuổi Trẻ**, **Thanh Niên**, **CafeF**, **VnEconomy**, **VietNamNet**, **VTV News**, **Tia Sáng**.
- **Global macro, semiconductors, AI, geopolitics, international trade:** **The Guardian**, **Reuters**, **BBC News**, **CNBC**, **Al Jazeera**, **Nikkei Asia**, **AP News** (note: use open accessible outlets or `--reconstruct` if an outlet serves a bot challenge/paywall).
- **Never fabricate fake quotes or fake dates.**

---

## 3. Three Cinematic Presentation Modes

| Mode | Flag | Best Used For |
| :--- | :--- | :--- |
| **1. Clean 2.5D Editorial Tilt** | `--mode tilt_25d` | Primary citation: crisp pure-white article sheet entering with ColorOS spring physics, subtle 2.5D perspective float, and surgical line-by-line cool marker sweep. |
| **2. Spotlight Camera Zoom-In** | `--mode spotlight_zoom` | Vox / Johnny Harris emphasis: camera pushes smoothly into the highlighted quote while a radial peripheral vignette leaves the center headline 100% bright white. |
| **3. Multi-Press Proof Stack** | `--mode multi_stack` | Proving a cross-border trend: cascades 2–3 real clippings (e.g., **VnExpress** + **The Guardian**) in clean Z-depth, each sweeping its own highlight sequentially. |

---

## 4. End-to-End Usage

```bash
# Step 1: Capture real Vietnamese + International articles with zero-bleed line math
python3 scripts/capture_article.py \
  --url "https://vnexpress.net/8-dau-an-khoa-hoc-cong-nghe-viet-nam-2026-5158208.html" \
  --out-dir work/press --slug vne_2026 \
  --highlight-headline \
  --highlight "đưa tốc độ Internet vào top 10 thế giới" \
  --date "23/12/2026"

python3 scripts/capture_article.py \
  --url "https://www.theguardian.com/business/2026/dec/28/vietjet-australia-qantas-virgin-on-notice-domestic-flights" \
  --out-dir work/press --slug guardian_2026 \
  --highlight-headline \
  --date "28 Dec 2026"

# Step 2a: Export crisp PNG (ready to drop into cool-deck-pptx or Web)
python3 scripts/render_press_highlight.py \
  --meta work/press/vne_2026_meta.json \
  --out output/press_16x9.png --output-type png \
  --mode tilt_25d --theme light --width 1920 --height 1080

# Step 2b: Export 60fps 9:16 MP4 multi-press stack clip
python3 scripts/render_press_highlight.py \
  --meta work/press/vne_2026_meta.json \
  --meta work/press/guardian_2026_meta.json \
  --out output/press_stack_9x16_60fps.mp4 --output-type mp4 \
  --mode multi_stack --theme dark --width 1080 --height 1920 --duration 4.5 --fps 60
```

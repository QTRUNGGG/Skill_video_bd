---
name: cool-deck-pptx
description: Build 100% native, editable 16:9 PowerPoint (.pptx) presentations in Dual-Mode Cool palettes (Academic Light & True Obsidian Luxury Dark — zero warm colors) using unified Inter typography, ZERO card-spam (pure open-canvas editorial layouts with faint architectural watermark display typography, subtle geometric corner facets, and generous breathing space), zero horizontal divider lines, modern open-canvas native vector data visuals (Full-Bleed Dot-Matrix Spline Area with Laser Crosshair, Floating Concentric Radial Arc Rings, Open Dumbbell Trajectories, Monumental Open-Canvas Stats, and Ascending Editorial Roadmaps — never old boxy KPI squares or card-wrapped info), auto-playing smooth OOXML animations, Fade/Morph transitions, and mandatory LibreOffice PDF-to-PNG visual QA.
---

# Cool Native PowerPoint (`.pptx`) System (`16:9` · v2 Cardless Open-Canvas Editorial)

Build keynote-caliber, **100% native editable `.pptx` slide decks** via `python-pptx` using **pure open-canvas editorial architecture** (ZERO card spam around slide info, lists, charts, or insights!). Every title, faint watermark, geometric corner facet, dot-matrix grid, luminous spline curve, laser crosshair, radial arc ring, dumbbell track, and ascending roadmap is a **100% native editable PowerPoint vector object** (zero raster charts, zero baked text).

> **Standalone Scope:** This skill governs `.pptx` slide decks only.
> - Need 60fps 9:16/16:9 video motion graphics in the exact same design language? Pair with **`cool-motion-video`**.
> - Need authentic zero-bleed highlighted newspaper/article clippings to insert into slides? Pair with **`news-press-highlight`**.

---

## Bundled Files

- `tokens/design_tokens.json` & `tokens/tokens.py` — Unified Dual-Mode Cool palette (`light` Academic Light `#F9FBFD` & `dark` True Obsidian Luxury Dark `#06080B` + Luminous Mint-Cyan `#5EEAD4` / Ice Cyan `#38BDF8`) and calibrated `Inter` scale.
- `scripts/build_cool_deck.py` — Complete 5-slide cardless native vector `.pptx` builder (`--theme light|dark --out deck.pptx`).
- `templates/cool_deck_light_16x9.pptx` & `templates/cool_deck_dark_16x9.pptx` — Verified ready-to-edit 5-slide decks + `templates/preview/` QA renders.

---

## 1. Non-Negotiable Rules (v2 Cardless Editorial Discipline)

1. **ZERO Card Spam ("Không dùng thẻ làm nền cho thông tin"):**
   - NEVER wrap charts, bullet lists, takeaways, roadmap steps, or big stats inside rounded rectangular cards/boxes!
   - Place typography, giant architectural watermarks (`ASEAN`, `78`, `01`–`03`), data visuals, and thin `4–5px` vertical color accent ticks **directly on the open slide canvas** with generous whitespace.
   - Only ONE tiny minimal tooltip chip (`border-radius`, obsidian glass or white) is permitted next to a chart's active laser-crosshair data point.
2. **Single Unified Font (`Inter`):** Install `Inter` static TTF weights (`Light`, `Regular`, `Medium`, `SemiBold`, `Bold`) into `~/.local/share/fonts/` and run `fc-cache -f ~/.local/share/fonts/`. Never mix serif or monospace fonts.
3. **Strict Zero-Warm-Colors Rule:** NEVER use orange, yellow, gold, amber, warm cream, pink, or terracotta.
   - **Academic Light (`--theme light`):** Pure gallery canvas `#F9FBFD`, subtle cool geometric corner facets, Cobalt Sapphire `#1D4ED8`, Cerulean `#0284C7`, Cool Teal `#0D9488`, Indigo `#4F46E5`.
   - **True Obsidian Luxury Dark (`--theme dark`):** Deep obsidian `#06080B` canvas (NEVER muddy navy cards or blinding white slabs!), subtle cool radial spotlight, Luminous Mint-Cyan `#5EEAD4`, Ice Cyan `#38BDF8`, Frost Indigo `#818CF8`.
4. **Zero Horizontal Divider Lines & Zero Boxy KPI Squares:** Select the right open-canvas native vector visual per slide:
   - *Hero / Cover* → Oversized single-line faint watermark behind open headline + monumental open-canvas figure (`64pt` + `28pt` unit) + full-width lower spline wave.
   - *Trend over time* → Full-bleed open-canvas spline area over subtle dot-matrix grid + vertical laser crosshair beam + single minimal tooltip chip (`add_vector_spline_area` + `add_dot_matrix`).
   - *Share / Composition* → Floating concentric radial arc rings (`add_vector_arc_ring`) + cardless typographic tiers anchored by crisp `5px` vertical color bars.
   - *Before vs. After / Gap* → Open-canvas horizontal dumbbell trajectories + monumental `108pt` hero delta directly on the right canvas.
   - *Process / Strategy* → Ascending open trajectory curve with glowing milestone nodes and giant single-line faint `01` / `02` / `03` watermarks (zero step cards!).

---

## 2. Generate & Mandatory Visual QA Loop

```bash
# Build Academic Light and True Obsidian Dark decks
python3 scripts/build_cool_deck.py --theme light --out output/deck_light.pptx
python3 scripts/build_cool_deck.py --theme dark  --out output/deck_dark.pptx

# Mandatory Visual QA via LibreOffice Impress -> PDF -> PNG
libreoffice --headless --convert-to pdf --outdir qa output/deck_dark.pptx
pdftoppm -png -r 150 qa/deck_dark.pdf qa/dark_slide
```

Visually inspect every rendered slide PNG to confirm:
- Zero card-spam containers around slide information.
- Zero text overflow, line wrapping collisions, or overlapping labels.
- Crisp contrast, smooth vector splines/arcs, and clean single-line watermarks.

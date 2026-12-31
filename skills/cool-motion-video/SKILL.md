---
name: cool-motion-video
description: Create modern 9:16 (Reels/TikTok/Shorts) and 16:9 (YouTube/Explainer) motion graphics videos using a unified Inter typography system, strict Dual-Mode Cool palette (Academic Light & True Obsidian Luxury Dark #06080B — zero warm colors), open-canvas editorial layouts without card-spam, dot-matrix luminous spline charts with vertical laser crosshairs, floating concentric radial arcs, open dumbbell trajectories, architectural watermark depth, and OS-grade spring & optical blur-scale physics (inspired by ColorOS 16, Samsung One UI 8, and macOS). Standalone and deterministic at 60fps for seek2mp4 / Playwright+FFmpeg.
---

# Cool Motion Video System (`9:16` & `16:9` · v2 Open-Canvas Obsidian & Editorial Light)

Build broadcast-grade motion graphics videos with **zero warm colors**, **one unified font (`Inter`)**, **zero horizontal divider lines**, **true deep obsidian dark mode (`#06080B`)**, **open-canvas luminous data storytelling (zero card spam)**, and **deterministic 60fps OS-grade motion physics**.

> **Standalone Scope:** This skill handles foreground/full-canvas video UI, modern data visualizations, and 60fps deterministic animation (`window.seek(t)`).
> - Need authentic zero-bleed newspaper / online article screenshots with animated headline highlights? Pair optionally with **`news-press-highlight`**.
> - Need matching cardless editable PowerPoint decks? Pair optionally with **`cool-deck-pptx`**.

---

## Bundled Files

- `tokens/design_tokens.json` & `tokens/tokens.css` — Single source of truth for Dual-Mode Cool palette (`academic_light` & `luxury_dark`), dot-matrix grid, watermark tones, and `Inter` scale.
- `tokens/sfx_catalog.json` — Curated library of **15 verified royalty-free Mixkit SFX** (`air_whoosh`, `fast_whoosh`, `explainer_pop`, `ui_select`, `ui_click`, `tech_select`, `ui_start`, `dry_pop`, `page_chime`) + 2 subtle documentary BGM beds (`discover`, `echoes`).
- `templates/motion_physics.js` — Deterministic 60fps physics engine (`spring`, `applyOpticalReveal`, `applySpringSlide`, `applyMaskWipe`, `drawSvgPath`, `formatCount`, `sceneEnvelope`).
- `templates/video_9x16_starter.html` — 4-scene open-canvas `1080×1920` starter strictly inside TikTok/Reels/Shorts Safe Zone (`?theme=light|dark&safezone=1&t=...`).
- `templates/video_16x9_starter.html` — Widescreen `1920×1080` open-canvas YouTube/explainer starter.
- `scripts/mix_motion_sfx.py` — Zero-dependency pure-FFmpeg 32-bit float audio engine: downloads/caches Mixkit SFX, pitch-shifts/trims/filters each micro-sound cleanly, syncs to exact `window.seek(t)` milliseconds, and masters to `-15.5 LUFS / -1.5 dBTP`.
- `scripts/render_video.py` — Deterministic 60fps MP4 encoder (Playwright → FFmpeg H.264 `+faststart`) with **auto-synced SFX muxing** (`--sfx-preset default_4scene|single_16x9|none`, `--sfx-cues`, `--bgm`) and 4-scene QA contact sheet generator.

---

## 1. Non-Negotiable Visual Rules

1. **Single Unified Font (`Inter`):** Use ONLY `Inter` (`300 Light`, `400 Regular`, `500 Medium`, `600 SemiBold`, `700 Bold`) with `font-variant-numeric: tabular-nums` on every number.
2. **Strict Zero-Warm-Colors Rule:** NEVER use orange, yellow, amber, gold, warm beige, terracotta, pink, or red-orange anywhere.
   - **Academic Light (`data-theme="light"`):** Pure gallery canvas `#F9FBFD`, subtle cool dot matrix, Cobalt Sapphire `#1D4ED8`, Cerulean `#0284C7`, Cool Teal `#0D9488`, Indigo `#4F46E5`.
   - **True Obsidian Luxury Dark (`data-theme="dark"`):** Deep obsidian `#06080B` canvas (NO muddy navy cards, NO blinding white slabs!), subtle dot-matrix grid, Luminous Mint-Cyan `#5EEAD4`, Ice Cyan `#38BDF8`, Frost Indigo `#818CF8`, and translucent obsidian glass (`rgba(16,22,32,0.78)`) for minimal chart tooltips ONLY.
3. **Open-Canvas Editorial Hierarchy (Zero Card Spam & Zero Horizontal Lines):** Never draw `<hr>`, gridlines, boxy KPI squares, or unnecessary card containers behind text/charts. Separate hierarchy with generous negative space, subtle faint architectural watermarks (`2026`, `ASEAN`, `78`), and thin `4px` vertical accent bars (`.editorial-callout`).
4. **No Meta Chrome:** Never render debug headers, "DIRECTION A", or permanent top chapter bars over the video frame.

---

## 2. Context-Adaptive Data Visual Selector (Choose Per Story!)

| Data Story / Narrative Intent | Modern Visual Archetype | Key Motion Technique |
| :--- | :--- | :--- |
| **Single turning-point stat / hook** | **Open-Canvas Kinetic Stat** (`118–142px` Inter Light floating directly on open stage + faint architectural watermark + live glowing spline curve) | `applyMaskWipe` + `formatCount` + live `drawSvgPath` |
| **Trend over time / inflection point** | **Luminous Open Spline Area + Laser Crosshair** (glowing SVG Bezier stroke over dot-matrix canvas + translucent vertical gradient + laser beam + minimal obsidian-glass tooltip) | `drawSvgPath` + laser reveal + `applyOpticalReveal` on tooltip |
| **Share / composition / progress** | **Floating Concentric Radial Arc Rings** (rounded-cap glowing SVG arcs + open tabular legend anchored by `4px` vertical bars) | Staggered radial `stroke-dashoffset` + `applySpringSlide` |
| **Before vs. After / Gap / Shift** | **Open Dumbbell Trajectory + Monumental Hero Delta** (clean tracks, hollow origin → luminous destination nodes + open `+54` stat) | Animated `x2` trajectory sweep + staggered optical blur-in |

---

## 3. Anti-Monotony Motion Choreography + Synced UI SFX

1. **ColorOS 16 Parallel Spring (`applySpringSlide`):** Damped harmonic oscillator (`stiffness: 200–220, damping: 23–24`).
2. **One UI 8 Optical Blur-Scale (`applyOpticalReveal`):** Simultaneous `blur(12px → 0px)`, `scale(0.94 → 1.0)`, and gentle upward settle.
3. **Editorial Mask Wipe (`applyMaskWipe`):** Crisp `clip-path: inset(...)` reveal for display titles.
4. **Synced UI & Motion Foley (`mix_motion_sfx.py`):** Real Mixkit air whooshes (`air_whoosh` / `fast_whoosh`) on scene transitions & spline sweeps, crisp tactile `ui_click` / `explainer_pop` on staggered arcs & dumbbell bars, minimal `dry_pop` on floating tooltips, and `tech_select` / `page_chime` on hero figure locks (`-15.5 LUFS` stereo AAC).

---

## 4. Strict Safe Zone Geometry (`9:16` & `16:9`)

- **`9:16` (`1080×1920`):** Lock ALL content inside `#safeStage` (`top: 200px; bottom: 380px; left: 60px; right: 150px;` → `870×1340px`). Verify with `?safezone=1`.
- **`16:9` (`1920×1080`):** Margins `84px` top/bottom, `112px` left/right.

---

## 5. Render & Visual QA Commands

```bash
# 1. Generate 4-scene QA contact sheet (with Safe Zone red overlay on scene 2)
python3 scripts/render_video.py \
  --html templates/video_9x16_starter.html \
  --out qa/video_9x16_dark_sheet.png \
  --mode sheet --theme dark --safezone-idx 1

# 2. Render broadcast 60fps MP4 with synced Mixkit UI SFX (+ optional subtle ambient BGM bed)
python3 scripts/render_video.py \
  --html templates/video_9x16_starter.html \
  --out output/demo_9x16_60fps.mp4 \
  --mode mp4 --theme dark --duration 12.0 --fps 60 \
  --sfx-preset default_4scene --bgm discover
```

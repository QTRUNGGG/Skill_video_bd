---
name: satellite-map-video
description: >-
  Create broadcast-grade 9:16 or 16:9 satellite zoom-in and animated map
  documentary/explainer videos (Vietnamese geography, geo-economics, history,
  real estate, administrative mergers) using multi-zoom Google Satellite tile
  atlases, dual-source GADM 4.1 (pre-2025) + OpenStreetMap (post-2025) polygons,
  Apple-style translucent Liquid Glass cards with real CSS backdrop-filter blur,
  clean non-glowing editorial cartography, Vbee Vietnamese TTS (Thanh Long /
  Anh Khoi), real royalty-free Mixkit BGM + SFX with sidechain ducking, and
  fast resumable 60 fps HTML-to-MP4 rendering via seek2mp4. Use when the user
  asks to make a satellite zoom video, Liquid Glass map explainer, map outline
  animation, regional economy/history video, or narrated 9:16 map reel.
---

# Satellite Map Documentary & Liquid Glass Explainer (`satellite-map-video`) — v3

Build broadcast-grade satellite map documentaries and mobile-first **9:16 Liquid Glass explainers** synced to Vietnamese voiceover (Vbee TTS), real Mixkit BGM & SFX, and rendered deterministically to 60 fps MP4 using **seek2mp4**.

---

## Choose Visual Mode (v3 Mobile-First Liquid Glass vs. v2 Cinema Atmospheric)

### Mode A (Default for 9:16 Explainers / Geo-Economics / Data Stories): **Liquid Glass v3**
Use [templates/liquid_glass_9x16.html](./templates/liquid_glass_9x16.html) + [templates/liquid_glass.css](./templates/liquid_glass.css) + [references/liquid-glass-and-storytelling.md](./references/liquid-glass-and-storytelling.md):
- **Strict 9:16 Safe Zone (`870×1340`)**: `top >= 200px`, `bottom >= 380px`, `left >= 60px`, `right >= 150px` (never blocked by TikTok/Reels/Shorts UI buttons or captions).
- **Zero Chapter Bars**: No persistent top `CHƯƠNG 01` pill bar and no bottom burned-in subtitle box (export clean external `.srt`).
- **True Translucent Liquid Glass (`.glass-liquid`)**: Real `backdrop-filter: blur(26px) saturate(185%) brightness(0.84)` with subtle specular sheen and translucent ice-to-smoked tint so blurred satellite terrain shines visibly through the glass while crisp white `Be Vietnam Pro` typography stays effortless to read.
- **3 Alternating Vertical Layouts**:
  - *Layout A*: Full-bleed satellite map + clean non-glowing province fills/borders + non-glowing vector routes + translucent smoked-glass coordinate pins.
  - *Layout B*: Upper satellite map window + lower translucent Liquid Glass KPI count-up / animated horizontal bar chart / comparison stack card.
  - *Layout C*: Fast 1/4-res offscreen Gaussian-blurred map backdrop + centered translucent Liquid Glass HD photo frame (`object-fit: cover` + smooth Ken Burns zoom; vector overlay faded cleanly to `0`).
- **Clean Editorial Cartography (ZERO Light Streaks / ZERO Glow)**:
  - 1-pass Chaikin polygon smoothing, smooth matte fill reveal, crisp dark contrast casing + crisp solid border (**zero `shadowBlur`**, **zero comet spark tips**, **zero glowing convergence beams**).
  - Smooth dual-era 2025 merger crossfade from dashed pre-2025 borders into cleanly tinted post-2025 merged territories.

### Mode B (For Historical / War / Heritage Documentaries): **Cinema v2 Atmospheric**
Use [templates/scene_template.html](./templates/scene_template.html):
- Unobstructed full-bleed map frame with free-floating editorial titles (`NotoSerif-Bold` / `NotoSans`), map-pinned callouts, parallax mist, and atmospheric era overlays.

---

## End-to-End Workflow

### 1. Environment Setup (once per machine)

Run [setup_seek2mp4.sh](./scripts/setup_seek2mp4.sh) to install `ffmpeg`, Vietnamese fonts, Python imaging/audio libraries (`PIL`, `scipy`, `numpy`, `shapely`, `requests`), and `seek2mp4` (`TongDucThanhNam/seek2mp4`) with its Electron runtime:

```bash
bash scripts/setup_seek2mp4.sh
```

For Liquid Glass v3, also place local `BeVietnamPro-{Regular,Medium,SemiBold,Bold,ExtraBold}.ttf` inside `workspace/web/fonts/`.

### 2. Mandatory Fact-Check & "Explain WHY" Storytelling Script

Before synthesizing audio, follow [historical-fact-check.md](./references/historical-fact-check.md) and [liquid-glass-and-storytelling.md](./references/liquid-glass-and-storytelling.md):
- Verify every statistic, date, resolution/decree number, and landmark `(lat, lon)` against official Vietnamese sources (`nso.gov.vn`, `baochinhphu.vn`, `xaydungchinhsach.chinhphu.vn`, `phapluat.gov.vn`, provincial `*.gov.vn`). Never fabricate numbers.
- **Write engaging, accessible storytelling that explains *WHY*** for general audiences — avoid dry bureaucratic report style and avoid flowery clichés (*"cánh tay nối dài"*, *"đại bàng"*, *"cỗ máy nén chặt"*).
- Ensure smooth causal bridges between chapters and verify every photo/caption matches its exact city/province without ambiguity.

### 3. Fetch Dual-Source Boundaries (Pre-2025 vs. Post-2025)

**CRITICAL**: Never use a post-01/07/2025 OSM polygon to represent an old pre-2025 province/ward/commune!
1. **Pre-2025 historical units (GADM 4.1)**:
   ```bash
   python3 scripts/fetch_boundary.py \
     --source gadm41 --level 3 \
     --province "Ninh Bình" --district "Tam Điệp" \
     --export-dir workspace/old_units
   ```
2. **Current / Post-2025 units (OSM Nominatim or dissolved GADM 4.1)**:
   ```bash
   python3 scripts/fetch_boundary.py \
     --source osm \
     --query "Phường Trung Sơn, Ninh Bình, Vietnam" \
     --out workspace/trung_son_new.geojson
   ```

### 4. Generate Vbee Narration & Mix Real Mixkit BGM + SFX (Audio-First)

- Required env vars: `TTS_API_KEY` (Bearer token) and `VBEE_APP_ID_RAW` (raw JSON body App ID — see [vbee-and-seek2mp4-notes.md](./references/vbee-and-seek2mp4-notes.md)).
- Recommended Vbee 48 kHz Northern voices:
  - **`hn_male_thanhlong_talk_48k-fhg`** (**HN - Thanh Long** — default for modern explainers & geo-economics storytelling)
  - `hn_male_phuthang_stor80dt_48k-fhg` (HN - Anh Khôi — warm classic documentary tone)
- Synthesize segments (3 parallel workers recommended), trim edge silence, measure exact ms durations with `ffprobe`, build `timeline.json` + `.srt`, then mix real royalty-free Mixkit BGM & SFX with sidechain ducking (`-21dB` under speech) and `-15.5 LUFS` mastering:

```bash
python3 scripts/generate_vbee_voiceover.py \
  --script workspace/script.json \
  --out-dir workspace/audio

python3 scripts/mix_mixkit_audio.py \
  --timeline workspace/timeline.json \
  --vo-wav workspace/audio/voiceover_master.wav \
  --out-dir workspace/audio \
  --out-m4a workspace/audio/master_mix.m4a
```

### 5. Download & Stitch Compact Satellite Tile Atlases + Verify HD Photos

1. Stitch multi-zoom Google Satellite (`lyrs=s`) regional atlases (`z5–z14` + optional `z15–z20` close-up patches) with automatic parent-tile fallback for ocean 404 tiles:
   ```bash
   python3 scripts/build_tile_atlases.py \
     --config workspace/atlas_config.json \
     --out-dir workspace/web
   ```
2. For Layout C photo cards, download verified HD open-license photos (`>= 1080px`, PIL-verified, zero watermarks, visually inspected via `view_file`) into `workspace/web/photos/` and log credits in `research_sources.md`.

### 6. Mandatory 1 fps Visual & Safe Zone QA Before 60 fps Render

**Never** render 60 fps before visually inspecting representative keyframes:

```bash
node ~/seek2mp4/dist/cli.js render workspace/web/index.html \
  -o workspace/qa_frames/preview_1fps.mp4 \
  --width 1080 --height 1920 --fps 1 --duration <TOTAL_SEC> --crf 24 --workers 4 --segment-seconds auto

python3 scripts/qa_safezone_overlay.py \
  --preview workspace/qa_frames/preview_1fps.mp4 \
  --timestamps 4,12,22,36,70,115,145,208,245,288 \
  --out-dir workspace/qa_frames
```

Visually inspect the contact sheet and individual PNGs to confirm:
- Zero chapter bars; 100% Safe Zone compliance (`top=200`, `bottom=380`, `left=60`, `right=150`).
- Truly translucent Liquid Glass blur with crisp readable typography.
- Clean Chaikin-smoothed province boundaries with zero glow/light streaks and zero stray vector lines behind Layout C blurred photos.
- Delete `preview_1fps.mp4` once QA passes.

### 7. Resumable Chunked 60 fps Final Render + Verification

For videos over 60 seconds (especially 3–5 minute 60 fps renders on CPU), use [render_chunked_60fps.sh](./scripts/render_chunked_60fps.sh) so each 27 s chunk completes safely in 2–3 minutes via `?offset=<sec>` and concatenates losslessly with `+faststart`:

```bash
bash scripts/render_chunked_60fps.sh \
  workspace/web/index.html \
  workspace/audio/master_mix.m4a \
  workspace/output/final_9x16.mp4 \
  <TOTAL_SEC> 27 4
```

Verify final output with `ffprobe` (`1080x1920`, `60fps`, `h264`, `yuv420p`, `aac`, `48000Hz`, exact audio/video duration match), `ffmpeg -af volumedetect` (`mean_volume` `-19` to `-15 dB`, `max_volume < -1.0 dB`), and visually inspect 1–2 frames extracted directly from the final MP4.

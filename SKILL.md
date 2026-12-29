---
name: satellite-map-video
description: >-
  Create cinematic 9:16 or 16:9 satellite zoom-in and animated boundary-outline
  documentary videos (Vietnamese history, geography, real estate, administrative
  mergers) using multi-zoom Google Satellite tile atlases, OpenStreetMap
  polygons, Vbee Vietnamese TTS narration, and fast multi-worker HTML-to-MP4
  rendering via seek2mp4. Use when the user asks to make a satellite zoom video,
  map outline animation, historical region explainer video, or narrated map reel.
---

# Satellite Map Documentary Video (`satellite-map-video`)

Build broadcast-grade satellite zoom-in + self-drawing boundary outline videos
synced to Vietnamese voiceover (Vbee TTS) and rendered deterministically to
60 fps MP4 using **seek2mp4**.

## Visual Defaults (Clean Documentary Style)

Unless the user explicitly requests otherwise, follow these verified defaults:
- **Aspect Ratio**: `1080x1920` (9:16 vertical for TikTok / Reels / Shorts), `60 fps`, `H.264 (yuv420p)`.
- **Clean Typography**: Vietnamese-safe local `NotoSerif-Bold`, `NotoSans-Bold`, `NotoSans-Regular` loaded via `@font-face`.
  - **No horizontal divider lines or ornaments** between main title and subtitle.
  - **No coordinate/altitude telemetry HUD** or bottom GPS pills.
  - **No diagonal light sheen sweep** across filled polygons.
- **Self-Drawing Outlines**: Uniform arc-length resampled polygon with dark outer casing, luminous glow, crisp primary stroke, inner gold core, leading comet spark while tracing, and clean semi-transparent interior fill + subtle outside spotlight dim.
- **Safe Zones & Clamping**: Keep hero titles in the upper safe zone (`top ~ 190px`), milestone cards above the TikTok caption zone (`bottom ~ 245px`), and clamp all floating map chips horizontally within `[215, W - 215]` so labels never clip at screen edges.

## End-to-End Workflow

### 1. Environment Setup (once per machine)

Run [setup_seek2mp4.sh](./scripts/setup_seek2mp4.sh) to install `ffmpeg`, Vietnamese Noto fonts, Python imaging libraries, and `seek2mp4` (`TongDucThanhNam/seek2mp4`) with its Electron runtime:

```bash
bash scripts/setup_seek2mp4.sh
```

Verify `seek2mp4` passes its 1 s self-test before proceeding.

### 2. Locate Landmarks & Fetch Boundaries

1. **Administrative polygons (wards, districts, provinces)**: run [fetch_boundary.py](./scripts/fetch_boundary.py) to query Nominatim OpenStreetMap GeoJSON polygons and automatically strip straight-line 12 nm offshore maritime sea boxes for coastal provinces.
   ```bash
   python3 scripts/fetch_boundary.py \
     --query "Phường Trung Sơn, Ninh Bình, Vietnam" \
     --out workspace/trung_son.geojson
   ```
2. **Point landmarks (temples, stations, museums, parcels)**:
   - Fetch a gridded `z19` or `z20` satellite preview tile (and optionally `lyrs=y&hl=vi` hybrid tile) and **visually inspect** the roofs/footprint before tracing the polygon coordinates. Never guess building footprints blindly.
3. **Historical / administrative facts**: verify dates, mergers, and place names before writing the script.

### 3. Generate Vbee Narration & Exact Audio Timeline

Generate one MP3 per chapter with [generate_vbee_voiceover.py](./scripts/generate_vbee_voiceover.py) so every visual cue locks to exact spoken timestamps:

- Required environment variables:
  - `TTS_API_KEY`: Vbee Bearer token (`Authorization: Bearer $TTS_API_KEY`).
  - `VBEE_APP_ID_RAW`: Vbee App ID (must be a raw value when calling `https://vbee.vn/api/v1/tts`, because `app_id` is sent inside the JSON request body; see [vbee-and-seek2mp4-notes.md](./references/vbee-and-seek2mp4-notes.md)).
- Default documentary narrator voice: `hn_male_phuthang_stor80dt_48k-fhg` (HN - Anh Khôi, deep Northern storytelling voice).
- The script trims edge silence, builds a single `-16 LUFS` loudness-normalized `voiceover_master.m4a`, and outputs `audio_timeline.json` with exact `{start, end, duration}` per chapter.

```bash
python3 scripts/generate_vbee_voiceover.py \
  --script workspace/script.json \
  --out-dir workspace/audio
```

### 4. Download & Stitch Compact Satellite Tile Atlases

Use [build_tile_atlases.py](./scripts/build_tile_atlases.py) to fetch Google Satellite (`lyrs=s`, clean clutter-free imagery) tiles in parallel and stitch **compact regional atlases** (`g_z5..g_z14` globally, `m_z15..m_z16` for arc-flight bridges, and small `~2048x3072` local patches at `z17..z20` per close-up landmark) with automatic parent-tile fallback for any missing 404 ocean tiles.

```bash
python3 scripts/build_tile_atlases.py \
  --config workspace/atlas_config.json \
  --out-dir workspace/web
```

### 5. Build Deterministic `seek2mp4` Animation Page

Copy [scene_template.html](./templates/scene_template.html) into `workspace/web/index.html` and wire in `data.js` (generated from `atlas_config.json` + `audio_timeline.json`):
- `window.ready`: awaits `document.fonts.ready` and decodes every atlas `<img>` locally before frame 0.
- `window.seek(t)`: pure deterministic function of `t` (no `Date.now()`, no `Math.random()`, no `requestAnimationFrame` mutations) so `seek2mp4` splits segments cleanly across parallel workers.
- Use **scale-aware pan-zoom** for dives/zoom-outs and **parabolic arc flights** between landmarks (equations in [camera-math.md](./references/camera-math.md)).

### 6. Mandatory 1 fps Visual Audit Before Full Render

**Never** spend minutes rendering a full 60 fps clip before inspecting keyframes:

```bash
node ~/seek2mp4/dist/cli.js render workspace/web/index.html \
  -o workspace/preview_1fps.mp4 \
  --width 1080 --height 1920 --fps 1 --duration <TOTAL_SECONDS> --qp 24
```

Extract 1 frame per chapter with `ffmpeg -ss <t> -i workspace/preview_1fps.mp4 -frames:v 1` and visually inspect every frame for:
- Exact polygon alignment on roofs/borders
- Single-line balanced titles and orphan-free milestone cards
- Zero clipped map chips or overlapping beacon dots
- Zero black corners during arc transitions

Fix any layout issues in `index.html`, then delete `preview_1fps.mp4`.

### 7. Render Final 60 fps MP4 + Social-Ready Copy & Verify

1. **Master 60 fps render with synced audio**:
   ```bash
   node ~/seek2mp4/dist/cli.js render workspace/web/index.html \
     -o workspace/output_master_9x16.mp4 \
     --width 1080 --height 1920 --fps 60 --duration <TOTAL_SECONDS> --qp 21 \
     --audio workspace/audio/voiceover_master.m4a --stats
   ```
2. **Compact social-upload copy** (for TikTok / Reels / CapCut / mobile sharing):
   ```bash
   ffmpeg -y -i workspace/output_master_9x16.mp4 \
     -c:v libx264 -preset fast -crf 22 -pix_fmt yuv420p -maxrate 10M -bufsize 20M \
     -c:a copy -movflags +faststart \
     workspace/output_social_9x16.mp4
   ```
3. **Final audit**: verify with `ffprobe` that video (`1080x1920`, `60fps`, `h264`, `yuv420p`) and audio (`aac`, `48000Hz`, `stereo`) have matching durations, check `volumedetect` (`mean_volume` near `-18` to `-15 dB`, `max_volume < 0 dB`), and visually verify final keyframes.

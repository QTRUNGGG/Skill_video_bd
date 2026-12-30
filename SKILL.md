---
name: satellite-map-video
description: >-
  Create cinematic 9:16 or 16:9 satellite zoom-in and animated boundary-outline
  documentary videos (Vietnamese history, geography, real estate, administrative
  mergers) using multi-zoom Google Satellite tile atlases, dual-source GADM 4.1
  (pre-2025) + OpenStreetMap (post-2025) polygons, map-pinned labels, free-floating
  editorial titles, Vbee Vietnamese TTS narration, orchestral BGM + synced SFX,
  and fast multi-worker HTML-to-MP4 rendering via seek2mp4. Use when the user asks
  to make a satellite zoom video, map outline animation, historical region
  explainer video, or narrated map reel.
---

# Satellite Map Documentary Video (`satellite-map-video`) — Cinema v2

Build broadcast-grade, atmospheric satellite zoom-in + self-drawing boundary outline
documentaries synced to Vietnamese voiceover (Vbee TTS), multi-act BGM & SFX, and
rendered deterministically to 60 fps MP4 using **seek2mp4**.

## Visual Defaults (Cinema v2 — Clean Atmospheric Documentary)

Unless the user explicitly requests otherwise, follow these verified defaults:
- **Aspect Ratio**: `1080x1920` (9:16 vertical for TikTok / Reels / Shorts) or `1920x1080` (16:9), `60 fps`, `H.264 (yuv420p)`.
- **Unobstructed Full-Bleed Map Frame**:
  - **No timeline bar** (neither top nor bottom).
  - **No bottom subtitle box or opaque milestone card** blocking the satellite terrain.
  - **No horizontal divider lines or ornaments** between title and subtitle.
  - **No coordinate/altitude telemetry HUD** or bottom GPS pills.
  - **No diagonal light sheen sweep** across filled polygons.
- **Free-Floating Editorial Titles (`setFreeTitle`)**:
  - Place chapter titles **asymmetrically in open/dark terrain corners** (`top-left`, `top-right`, `bottom-left`, `bottom-right`, `mid-left`, `mid-right`) rather than locking every title to the dead center.
  - Use Vietnamese-safe local `NotoSerif-Bold`, `NotoSans-Bold`, `NotoSans-Regular` via `@font-face`, subtle year stamps, and soft drop shadows without heavy boxes.
- **Map-Pinned Callouts (`drawMapPinnedCallouts`)**:
  - Attach place names directly to their real `(lat, lon)` coordinates with a soft luminous anchor dot + crisp 1–1.5px hairline leader line so labels travel organically with the camera.
  - Run deterministic vertical anti-overlap relaxation when displaying multiple wards/communes simultaneously.
  - Use `subtle: true` (thin dashed border + muted label) for neighboring-district communes added in 2025 mergers so focus stays on the core story area.
- **Atmospheric Motion & Storytelling**:
  - Layer deterministic parallax mountain mist (`drawAtmosphere`), warm directional relief lighting, subtle battlefield embers (`drawBattleEmbers`), convergence light beams (`drawConvergenceBeam`), and era-specific motion graphics synced to SFX.
- **Self-Drawing Outlines**: Uniform arc-length resampled polygon with dark outer casing, luminous glow, crisp primary stroke, inner core, leading comet spark while tracing, and clean semi-transparent interior fill + subtle outside spotlight dim.

## End-to-End Workflow

### 1. Environment Setup (once per machine)

Run [setup_seek2mp4.sh](./scripts/setup_seek2mp4.sh) to install `ffmpeg`, Vietnamese Noto fonts, Python imaging libraries, and `seek2mp4` (`TongDucThanhNam/seek2mp4`) with its Electron runtime:

```bash
bash scripts/setup_seek2mp4.sh
```

Verify `seek2mp4` passes its 1 s self-test before proceeding.

### 2. Mandatory Historical & Administrative Fact-Check

**Before writing narration or synthesizing TTS**, complete every item in [historical-fact-check.md](./references/historical-fact-check.md):
- Verify every date, decree/resolution number, place name, archaeological site, and landmark `(lat, lon)` against authoritative Vietnamese sources (`xaydungchinhsach.chinhphu.vn`, `phapluat.gov.vn`, provincial `*.gov.vn`, `nhandan.vn`, `qdnd.vn`, `vietnamplus.vn`, `baotanglichsu.vn`).
- Never invent or approximate archaeological sites or historical road alignments (e.g., separate ancient *Đường Thiên Lý* mountain passes from modern *Quốc lộ 1A* realignments; separate poem composition year from stele erection year; use accurate verbs such as *"tách ra"* when a province splits).
- Prefix all folklore/deity legends with *"tương truyền"* or *"theo truyền thuyết dân gian"*.
- Enumerate **100% of all constituent wards/communes** when covering a town, city, or district — never omit half the administrative map.

### 3. Locate Landmarks & Fetch Dual-Source Boundaries (Pre-2025 vs. Post-2025)

**CRITICAL**: After Vietnam's July 2025 administrative merger, OpenStreetMap replaced old ward/commune boundaries with merged polygons. Never use a post-2025 OSM polygon to represent an old pre-2025 commune!

1. **Pre-2025 historical communes/wards (full district/city batch export from GADM 4.1)**:
   ```bash
   python3 scripts/fetch_boundary.py \
     --source gadm41 --level 3 \
     --province "Ninh Bình" --district "Tam Điệp" \
     --export-dir workspace/old_units
   ```
   Or fetch a single historical unit and cross-check it against a merged post-2025 ward so they cannot be confused:
   ```bash
   python3 scripts/fetch_boundary.py \
     --source gadm41 --level 3 \
     --province "Ninh Bình" --district "Tam Điệp" --name "Đông Sơn" \
     --out workspace/dong_son_old.geojson \
     --compare-with workspace/trung_son_new.geojson
   ```
2. **Current / Post-2025 administrative polygons (OpenStreetMap Nominatim)**:
   ```bash
   python3 scripts/fetch_boundary.py \
     --source osm \
     --query "Phường Trung Sơn, Ninh Bình, Vietnam" \
     --out workspace/trung_son_new.geojson
   ```
   Automatically reports vertices, area (`km^2`), centroid, suggested 9:16 zoom, and flags long straight-line 12 nm offshore maritime boxes for coastal provinces.
3. **Point landmarks (temples, stations, factories, lakes, parcels)**:
   - Fetch a gridded `z19` or `z20` satellite preview tile (and optionally `lyrs=y&hl=vi` hybrid tile) and **visually inspect** roofs/footprints before finalizing coordinates. Never guess building footprints blindly.

### 4. Generate Vbee Narration & Exact Audio Timeline

Generate one MP3 per chapter with [generate_vbee_voiceover.py](./scripts/generate_vbee_voiceover.py) so every visual cue locks to exact spoken timestamps:

- Required environment variables:
  - `TTS_API_KEY`: Vbee Bearer token (`Authorization: Bearer $TTS_API_KEY`).
  - `VBEE_APP_ID_RAW`: Vbee App ID (raw value sent inside the JSON request body to `https://vbee.vn/api/v1/tts`; see [vbee-and-seek2mp4-notes.md](./references/vbee-and-seek2mp4-notes.md)).
- Default documentary narrator voice: `hn_male_phuthang_stor80dt_48k-fhg` (HN - Anh Khôi, `speed_rate: "1.04"`).
- The script trims edge silence, builds a single `-16 LUFS` loudness-normalized `voiceover_master.m4a`, and outputs `audio_timeline.json` with exact `{start, end, duration}` per chapter.

```bash
python3 scripts/generate_vbee_voiceover.py \
  --script workspace/script.json \
  --out-dir workspace/audio
```

### 5. Download & Stitch Compact Satellite Tile Atlases

Use [build_tile_atlases.py](./scripts/build_tile_atlases.py) to fetch Google Satellite (`lyrs=s`, clean clutter-free imagery) tiles in parallel and stitch **compact regional atlases** (`g_z5..g_z14` globally, `m_z15..m_z16` for arc-flight bridges, and small `~2048x3072` local patches at `z17..z20` per close-up landmark) with automatic parent-tile fallback for any missing 404 ocean tiles.

```bash
python3 scripts/build_tile_atlases.py \
  --config workspace/atlas_config.json \
  --out-dir workspace/web
```

### 6. Build Deterministic Cinema v2 `seek2mp4` Page & Audio Mix

1. Copy [scene_template.html](./templates/scene_template.html) into `workspace/web/index.html` and wire in `data.js` (generated from `atlas_config.json` + `audio_timeline.json`):
   - `window.ready`: awaits `document.fonts.ready` and decodes every atlas `<img>` locally before frame 0.
   - `window.seek(t)`: pure deterministic function of `t` (no `Date.now()`, no `Math.random()`, no `requestAnimationFrame` mutations) so `seek2mp4` splits segments cleanly across parallel workers.
   - Use **scale-aware pan-zoom** for dives/zoom-outs and **parabolic arc flights** between landmarks (equations in [camera-math.md](./references/camera-math.md)).
2. **Orchestral BGM + Animation-Synced SFX Mix**:
   - Pair multi-act royalty-free orchestral BGM with **voice-activity sidechain ducking** (`ffmpeg sidechaincompress` / smooth gain envelope) and place distinct SFX at every camera swoop, boundary split/merge pulse, tactical battle clash, train pass, or modern infrastructure reveal.
   - Loudness-normalize the final master mix (`-16 LUFS`, true peak `<= -1.0 dB`).

### 7. Mandatory 1 fps Visual Audit Before Full Render

**Never** spend minutes rendering a full 60 fps clip before inspecting keyframes:

```bash
node ~/seek2mp4/dist/cli.js render workspace/web/index.html \
  -o workspace/preview_1fps.mp4 \
  --width 1080 --height 1920 --fps 1 --duration <TOTAL_SECONDS> --qp 24
```

Extract 1–2 frames per chapter with `ffmpeg -ss <t> -i workspace/preview_1fps.mp4 -frames:v 1` and visually inspect every frame for:
- Exact pre-2025 vs. post-2025 polygon accuracy (no merged polygon mistakenly labeled as an old commune!)
- Zero timeline bars and zero bottom subtitle boxes (clean full-bleed map frame)
- Well-balanced free-floating titles in open terrain corners (no clipping, no center clutter)
- Map-pinned callout labels cleanly separated with zero collisions
- Zero black corners during arc transitions

Fix any layout issues in `index.html`, then delete `preview_1fps.mp4`.

### 8. Render Final 60 fps MP4 + Verify

1. **Master 60 fps render with synced audio**:
   ```bash
   node ~/seek2mp4/dist/cli.js render workspace/web/index.html \
     -o workspace/output_master_9x16.mp4 \
     --width 1080 --height 1920 --fps 60 --duration <TOTAL_SECONDS> --qp 21 \
     --audio workspace/audio/master_mix.m4a --stats
   ```
2. **Optional compact social-upload copy** (for TikTok / Reels / CapCut / mobile sharing):
   ```bash
   ffmpeg -y -i workspace/output_master_9x16.mp4 \
     -c:v libx264 -preset fast -crf 22 -pix_fmt yuv420p -maxrate 10M -bufsize 20M \
     -c:a copy -movflags +faststart \
     workspace/output_social_9x16.mp4
   ```
3. **Final audit**: verify with `ffprobe` that video (`1080x1920`, `60fps`, `h264`, `yuv420p`) and audio (`aac`, `48000Hz`, `stereo`) have matching durations, check `volumedetect` (`mean_volume` near `-19` to `-15 dB`, `max_volume < 0 dB`), and visually verify final keyframes.

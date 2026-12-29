# Production Notes: Vbee TTS, OSM Boundaries, Tile Atlases & `seek2mp4`

Battle-tested engineering notes and gotchas from producing 3+ minute 60 fps Vietnamese historical satellite documentaries.

---

## 1. Vbee TTS API (`https://vbee.vn/api/v1/tts`)

- **Endpoint**: Use `https://vbee.vn/api/v1/tts` (POST to enqueue, GET `https://vbee.vn/api/v1/tts/{request_id}` to poll until `status == "SUCCESS"`).
- **Critical Auth Gotcha (`app_id` in JSON body)**:
  - `Authorization: Bearer $TTS_API_KEY` goes in an HTTP header (can be a proxy-swapped HTTP secret).
  - `"app_id"` goes inside the **JSON request body**. In environments that swap HTTP secrets only in headers, passing a placeholder `http_secret` inside JSON causes Vbee to fail with `error_code: 2001 ("App is not found")`.
  - **Fix**: Store the Vbee App ID as a raw environment variable (`VBEE_APP_ID_RAW`).
- **`callback_url` is required by Vbee's schema** even if you poll via `GET`; passing a placeholder URL like `"https://example.com/callback"` works reliably when polling.
- **Recommended Vietnamese documentary voice**: `hn_male_phuthang_stor80dt_48k-fhg` (HN - Anh Khôi, natural 48 kHz Northern storytelling tone). Set `speed_rate: 1.0` for clear pacing.
- **Audio mastering**:
  - Trim leading/trailing dead air per chapter using `silenceremove` before concatenating with controlled chapter pauses (`0.45s–0.65s`).
  - Master the final track to `-16 LUFS` (`loudnorm=I=-16:TP=-1.5:LRA=11`) at `48 kHz` stereo AAC (`192k`) so mobile playback is loud and crisp without clipping (`max_volume < 0 dB`).
  - Record exact `{start, end, duration}` timestamps into `audio_timeline.json` and drive all HTML camera keyframes directly from those timestamps.

---

## 2. OpenStreetMap / Nominatim Boundaries

- **Overpass vs Nominatim**: In restricted environments where `overpass-api.de` may be unreachable, `https://nominatim.openstreetmap.org/search?format=jsonv2&polygon_geojson=1&limit=5` works reliably (respect Nominatim's 1 req/s rate limit and custom `User-Agent`).
- **Coastal Province Maritime Boxes (Critical Gotcha)**:
  - Coastal Vietnamese provinces (e.g., Ninh Bình, Nam Định) in OSM `admin_level=4` include 12-nautical-mile territorial sea polygons with huge straight offshore edges (`> 0.03°` single-segment jumps).
  - `scripts/fetch_boundary.py` detects large offshore jumps automatically, or you can pass `--strip-maritime` and visually verify the rendered polygon on a `z8–z10` preview image before final rendering.
- **Point Landmarks (Temples, Stations, Museums)**:
  - OSM often stores temples or stations as a single node rather than a building polygon.
  - Always fetch a gridded `z19`/`z20` satellite image (plus `lyrs=y&hl=vi` hybrid reference to confirm labels) and inspect it visually before plotting the polygon vertices around the real roofs/compound.

---

## 3. Compact Regional Tile Atlases

- **Never stitch one giant global `z19` or `z20` canvas** spanning multiple landmarks kilometers apart—it consumes gigabytes of RAM and crashes Chromium/Electron workers.
- Instead, partition atlases into three tiers:
  1. **Global/Province backbone (`g_z5 .. g_z14`)**: covers the full dive path and regional overview.
  2. **Arc-flight bridge (`m_z15 .. m_z16`)**: covers the corridor between nearby landmarks during parabolic arc hops.
  3. **Local landmark patches (`lm_z17 .. lm_z20`)**: tight `~2048×3072 px` crops centered on each close-up target (`mf = 1.25–1.35`).
- **Missing Ocean Tiles (`HTTP 404`)**: Google Satellite occasionally omits pure-ocean tiles at `z >= 11`. `scripts/build_tile_atlases.py` automatically crops the matching quadrant from the parent `z - 1` atlas (`BICUBIC` upscale) so there are zero dark checkerboard holes.

---

## 4. `seek2mp4` Rendering & QA Checklist

- **Determinism**: `window.seek(t)` must depend *only* on `t`. `seek2mp4` launches multiple parallel Electron workers and seeks non-sequentially across segments. Never rely on incremental state from previous frames, CSS transitions/animations, `Date.now()`, or `Math.random()`.
- **Preload everything in `window.ready`**: Wait for `document.fonts.ready` and all `atlasImages` `onload` callbacks so frame `0` is never blank or using fallback system fonts.
- **Fast 1 fps Visual Audit First**:
  - Render a 1 fps draft (`--fps 1 --qp 24`) — takes only a few seconds even for a 3-minute video.
  - Extract 1 PNG per chapter with `ffmpeg` and inspect every frame:
    - Confirm titles sit on balanced lines without awkward orphan words.
    - Confirm floating chips stay inside `[215, W - 215]` and never touch beacon dots or frame corners.
    - Confirm polygon outlines hug the actual building roofs/borders.
    - Confirm no black edges appear mid-transition.
- **Final Master & Social Delivery**:
  - Render master at `--fps 60 --qp 21 --audio voiceover_master.m4a`.
  - Transcode a compact social-ready copy (`-c:v libx264 -preset fast -crf 22 -pix_fmt yuv420p -maxrate 10M -bufsize 20M -c:a copy -movflags +faststart`) for fast mobile/TikTok/Reels upload (~50–70% smaller with virtually identical visual sharpness).
  - Verify final MP4 with `ffprobe` and `ffmpeg -af volumedetect`.

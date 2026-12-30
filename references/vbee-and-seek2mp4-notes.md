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
- **Recommended Vietnamese voices (48 kHz Northern)**:
  - `hn_male_thanhlong_talk_48k-fhg` (**HN - Thanh Long** — crisp, modern storytelling tone for geo-economics & explainer videos; `speed_rate: "1.05"`).
  - `hn_male_phuthang_stor80dt_48k-fhg` (**HN - Anh Khôi** — warm classic documentary tone; `speed_rate: "1.04"`).
- **Concurrency & auto-tempo**: Synthesize segments with `ThreadPoolExecutor(max_workers=3)` to finish 36 segments in ~2–3 minutes cleanly without hitting timeouts, and apply gentle `atempo` (`1.00–1.06`) only if needed to land inside a target duration window.
- **Audio mastering**:
  - Trim leading/trailing dead air per chapter using `silenceremove` before concatenating with controlled pauses (`0.25s` intra-chapter, `0.45s–0.65s` inter-chapter).
  - Mix with real royalty-free Mixkit BGM + SFX via `scripts/mix_mixkit_audio.py` (`sidechaincompress` ducking `-21 dB` under speech) and master to `-15.5 LUFS` (`TP=-1.2 dB`) at `48 kHz` stereo AAC (`192k`).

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

## 4. `seek2mp4` Performance, Chunked 60 fps Rendering & QA Checklist

- **Determinism**: `window.seek(t)` must depend *only* on `t`. `seek2mp4` launches multiple parallel Electron workers and seeks non-sequentially across segments. Never rely on incremental state from previous frames, CSS transitions/animations, `Date.now()`, or `Math.random()`.
- **Preload everything in `window.ready`**: Wait for `document.fonts.ready` plus all `atlasImages` and `photoImages` `onload` callbacks so frame `0` is never blank or using fallback fonts.
- **Fast 1/4-Res Offscreen Blur & DOM Caching (2.5× CPU Speedup)**:
  - For blurred satellite backdrops behind Layout C photo cards, blur onto a `270×480` offscreen canvas and upscale smoothly onto `1080×1920` rather than applying a full-resolution CSS blur filter on `mapCanvas`.
  - Cache Layout B/C DOM nodes by `scene.id` and mutate only dynamic values (`textContent`, `style.width`, `style.transform`) per frame to avoid DOM thrashing.
- **Resumable Chunked 60 fps Rendering (`?offset=<sec>`)**:
  - Long 3–5 minute 60 fps renders (`10,800–18,000` frames) on CPU-only VMs can exceed 10-minute shell timeouts if run as a single command.
  - `templates/liquid_glass_9x16.html` reads `const TIME_OFFSET = parseFloat(new URLSearchParams(window.location.search).get('offset') || '0') || 0;` so `scripts/render_chunked_60fps.sh` renders 27 s chunks (~2–3 min each) and concatenates them losslessly (`-c:v copy -c:a copy -movflags +faststart`).
- **Fast 1 fps Safe Zone Visual Audit First**:
  - Render a 1 fps preview (`--fps 1 --crf 24 --workers 4`) and run `scripts/qa_safezone_overlay.py` to generate a Safe Zone contact sheet before committing to 60 fps.
  - Verify final MP4 with `ffprobe` and `ffmpeg -af volumedetect`.

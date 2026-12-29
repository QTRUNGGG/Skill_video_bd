# Camera Math & Web Mercator Projection Reference

Exact formulas used by `templates/scene_template.html` and `scripts/build_tile_atlases.py` to keep satellite tile atlases and animated vector polygons aligned to sub-pixel precision across zooms `z = 5..20`.

---

## 1. Web Mercator Normalized Coordinates `[0, 1]`

Both `build_tile_atlases.py` and `scene_template.html` store polygon vertices in normalized Web Mercator space `(nx, ny) ∈ [0, 1] × [0, 1]`:

```js
nx = (lon + 180) / 360
ny = (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2
```

At continuous zoom level `z`, the total world pixel size is:

```js
worldSize = 256 * Math.pow(2, z)
```

Screen projection for a canvas of dimensions `(W, H)` centered at `(camNormX, camNormY)`:

```js
screenX = W / 2 + (nx - camNormX) * worldSize
screenY = H / 2 + (ny - camNormY) * worldSize
```

---

## 2. Atlas Blit Transform (`drawAtlas`)

An atlas built at integer zoom `a.z` covering tile columns `[a.x0 .. a.x1]` and tile rows `[a.y0 .. a.y1]` has top-left world pixel `(a.x0 * 256, a.y0 * 256)` at zoom `a.z`.

To draw the camera viewport `(W, H)` at continuous zoom `cam.z`:

```js
scale     = Math.pow(2, a.z - cam.z)
worldSize = 256 * Math.pow(2, a.z)
cx        = cam.camNormX * worldSize
cy        = cam.camNormY * worldSize
sx        = cx - a.x0 * 256 - (W / 2) * scale
sy        = cy - a.y0 * 256 - (H / 2) * scale
ctx.drawImage(img, sx, sy, W * scale, H * scale, 0, 0, W, H)
```

Cross-fading between `zLo = Math.floor(cam.z)` and `zHi = zLo + 1` with `wHi = smoothstep(0.15, 0.85, cam.z - zLo)` avoids sudden mipmap pops while preserving crispness during holds.

---

## 3. Scale-Aware Pan + Zoom (`interpScaleAware`)

Linearly interpolating `(nx, ny)` alongside `z` causes the target landmark to drift wildly off-screen during a deep dive (e.g. `z = 5 → 19.7`), because one unit of `nx` grows exponentially as `2^z`.

Instead, tie horizontal/vertical travel to inverse scale `s(z) = 2^(-z)`:

```js
z    = zA + (zB - zA) * u
sA   = Math.pow(2, -zA)
sB   = Math.pow(2, -zB)
sC   = Math.pow(2, -z)
panU = Math.pow(clamp01((sA - sC) / (sA - sB)), 0.88)
```

- When zooming **in** (`zB > zA`), the camera centers on the target early while still zoomed out, then dives straight down cleanly.
- When zooming **out** (`zB < zA`), the camera pulls up smoothly first before gliding toward the broader overview center.
- The `0.88` exponent adds a subtle cinematic ease so the target glides naturally into center rather than snapping rigidly.

---

## 4. Parabolic Arc Flights (`interpArcFlight`)

To fly between two high-zoom landmarks (`zA ≈ 19`, `zB ≈ 18.8`) separated by 1–8 km without streaking across blurry high-zoom tiles:

1. Pull out smoothly to an intermediate bridge altitude `zMid` (typically `14.5–15.5`) during the first half of the transition (`u ∈ [0, 0.5]`).
2. Glide across `(nx, ny)` smoothly over `smootherstep(0.10, 0.90, smootherstep(0, 1, u))`.
3. Dive back down to `zB` during `u ∈ [0.5, 1.0]`.
4. Always keep a regional `z = 14` atlas drawn underneath when `cam.z >= 14.5` so no black corner ever appears if a local `z17–z20` patch ends mid-transition.

---

## 5. Sizing a Polygon to Fit 9:16 Safe Zones

Given a polygon's normalized bounding box `(Δnx, Δny)` and target safe area `(safeW ≈ 0.78 * W, safeH ≈ 0.44 * H)` (leaving headroom for the top hero title and bottom milestone card):

```python
z_fit_x = math.log2(safeW / (256.0 * max(dx, 1e-9)))
z_fit_y = math.log2(safeH / (256.0 * max(dy, 1e-9)))
z_fit   = min(z_fit_x, z_fit_y)
```

Shift the camera center slightly **north** (`lat + Δlat_north`) so the polygon sits visually centered in the middle third of the 9:16 frame, well below `top: 190px` hero titles and well above `bottom: 245px` milestone cards.

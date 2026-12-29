#!/usr/bin/env python3
"""Download multi-zoom Google Satellite tiles in parallel and stitch compact
regional JPEG atlases (z5-z20) with automatic parent-tile fallback for 404 ocean tiles.

Config JSON schema:
{
  "width": 1080,
  "height": 1920,
  "tile_cache_dir": "workspace/tiles",
  "atlases": [
    {"id": "g_z5", "z": 5, "points": [[16.4, 106.8, 1.3], [20.13, 105.91, 1.3]]},
    {"id": "qt_z20", "z": 20, "points": [[20.1269, 105.9185, 1.3]]}
  ],
  "polygons": {
    "ward": {"file": "workspace/trung_son.geojson", "samples": 480, "ref_z": 14},
    "temple": {"coords_latlon": [[20.127, 105.918], ...], "samples": 220, "ref_z": 20}
  }
}
"""

import argparse
import json
import math
import os
import shutil
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image


def latlon_to_world_px(lat: float, lon: float, z: int):
    scale = 256.0 * (2.0 ** z)
    x = (lon + 180.0) / 360.0 * scale
    y = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * scale
    return x, y


def extract_ring_latlon(gj: dict):
    gtype = gj["type"]
    ring = gj["coordinates"][0] if gtype == "Polygon" else max((p[0] for p in gj["coordinates"]), key=len)
    return [(c[1], c[0]) for c in ring]


def resample_polygon_norm(ll_list, n_samples: int, ref_z: int):
    """Uniformly resample a polygon by Web Mercator arc length starting from its northernmost vertex."""
    pts = [latlon_to_world_px(lat, lon, ref_z) for lat, lon in ll_list]
    if pts[0] != pts[-1]:
        pts.append(pts[0])
    min_y_idx = min(range(len(pts) - 1), key=lambda i: pts[i][1])
    pts = pts[min_y_idx:-1] + pts[:min_y_idx] + [pts[min_y_idx]]

    dists = [0.0]
    for i in range(1, len(pts)):
        dists.append(dists[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    total_len = dists[-1]
    scale_ref = 256.0 * (2.0 ** ref_z)

    out = []
    seg_idx = 0
    for k in range(n_samples + 1):
        td = (k / n_samples) * total_len
        while seg_idx < len(dists) - 2 and dists[seg_idx + 1] < td:
            seg_idx += 1
        d0, d1 = dists[seg_idx], dists[seg_idx + 1]
        frac = 0.0 if d1 == d0 else (td - d0) / (d1 - d0)
        x = pts[seg_idx][0] + (pts[seg_idx + 1][0] - pts[seg_idx][0]) * frac
        y = pts[seg_idx][1] + (pts[seg_idx + 1][1] - pts[seg_idx][1]) * frac
        out.append([round(x / scale_ref, 9), round(y / scale_ref, 9)])
    return out


def main():
    parser = argparse.ArgumentParser(description="Build compact regional satellite atlases for seek2mp4")
    parser.add_argument("--config", required=True, help="Atlas config JSON path")
    parser.add_argument("--out-dir", required=True, help="Web output directory (creates layers/ and fonts/)")
    parser.add_argument("--workers", type=int, default=24, help="Parallel tile download threads")
    parser.add_argument("--quality", type=int, default=90, help="JPEG quality for stitched atlases")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    W = int(cfg.get("width", 1080))
    H = int(cfg.get("height", 1920))
    tile_dir = cfg.get("tile_cache_dir", os.path.join(args.out_dir, "_tiles"))
    layer_dir = os.path.join(args.out_dir, "layers")
    font_dir = os.path.join(args.out_dir, "fonts")
    os.makedirs(tile_dir, exist_ok=True)
    os.makedirs(layer_dir, exist_ok=True)
    os.makedirs(font_dir, exist_ok=True)

    atlas_specs = sorted(cfg["atlases"], key=lambda a: a["z"])
    atlas_bounds = {}
    all_tiles = set()
    for spec in atlas_specs:
        aid = spec["id"]
        tz = int(spec["z"])
        n = 2 ** tz
        x0, x1, y0, y1 = n - 1, 0, n - 1, 0
        for lat, lon, mf in spec["points"]:
            cx, cy = latlon_to_world_px(lat, lon, tz)
            hw = (W * mf) / 2.0 + 128
            hh = (H * mf) / 2.0 + 128
            x0 = min(x0, max(0, int(math.floor((cx - hw) / 256.0))))
            x1 = max(x1, min(n - 1, int(math.floor((cx + hw) / 256.0))))
            y0 = min(y0, max(0, int(math.floor((cy - hh) / 256.0))))
            y1 = max(y1, min(n - 1, int(math.floor((cy + hh) / 256.0))))
        atlas_bounds[aid] = (tz, x0, x1, y0, y1)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                all_tiles.add((tz, x, y))

    missing = [
        t for t in all_tiles
        if not (os.path.exists(os.path.join(tile_dir, f"{t[0]}_{t[1]}_{t[2]}.jpg"))
                and os.path.getsize(os.path.join(tile_dir, f"{t[0]}_{t[1]}_{t[2]}.jpg")) > 300)
    ]
    if missing:
        print(f"Downloading {len(missing)} tiles...")
        def fetch(t):
            z, x, y = t
            p = os.path.join(tile_dir, f"{z}_{x}_{y}.jpg")
            url = f"https://mt{(x + y) % 4}.google.com/vt/lyrs=s&x={x}&y={y}&z={z}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            for _ in range(3):
                try:
                    with urllib.request.urlopen(req, timeout=15) as r:
                        data = r.read()
                        if len(data) > 200:
                            with open(p, "wb") as f:
                                f.write(data)
                            return True
                except Exception:
                    pass
            return False
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            ok = sum(1 for res in ex.map(fetch, missing) if res)
        print(f"Downloaded {ok}/{len(missing)} tiles.")

    atlases_meta = []
    canvases_by_z = {}
    for spec in atlas_specs:
        aid = spec["id"]
        tz, x0, x1, y0, y1 = atlas_bounds[aid]
        cw = (x1 - x0 + 1) * 256
        ch = (y1 - y0 + 1) * 256
        canvas = Image.new("RGB", (cw, ch), (10, 22, 34))
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                p = os.path.join(tile_dir, f"{tz}_{x}_{y}.jpg")
                px, py = (x - x0) * 256, (y - y0) * 256
                if os.path.exists(p) and os.path.getsize(p) > 300:
                    try:
                        with Image.open(p) as im:
                            canvas.paste(im.convert("RGB"), (px, py))
                        continue
                    except Exception:
                        pass
                for p_img, px0, py0 in canvases_by_z.get(tz - 1, []):
                    sx = (x // 2 - px0) * 256 + (x % 2) * 128
                    sy = (y // 2 - py0) * 256 + (y % 2) * 128
                    if 0 <= sx and sy >= 0 and sx + 128 <= p_img.width and sy + 128 <= p_img.height:
                        crop = p_img.crop((sx, sy, sx + 128, sy + 128)).resize((256, 256), Image.Resampling.BICUBIC)
                        canvas.paste(crop, (px, py))
                        break
        canvases_by_z.setdefault(tz, []).append((canvas, x0, y0))
        out_jpg = os.path.join(layer_dir, f"{aid}.jpg")
        canvas.save(out_jpg, quality=args.quality, optimize=True)
        atlases_meta.append({
            "id": aid, "z": tz, "src": f"layers/{aid}.jpg",
            "x0": x0, "y0": y0, "x1": x1, "y1": y1, "w": cw, "h": ch,
        })
        print(f"  {aid:10s} (z={tz:2d}): {cw}x{ch} ({os.path.getsize(out_jpg)//1024} KB)")

    # Copy local Vietnamese Noto fonts if present
    for fname in ["NotoSerif-Bold.ttf", "NotoSans-Bold.ttf", "NotoSans-Regular.ttf"]:
        src = f"/usr/share/fonts/truetype/noto/{fname}"
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(font_dir, fname))

    polys = {}
    for pname, pspec in cfg.get("polygons", {}).items():
        if "file" in pspec:
            with open(pspec["file"], "r", encoding="utf-8") as f:
                ll = extract_ring_latlon(json.load(f))
        else:
            ll = pspec["coords_latlon"]
        polys[pname] = resample_polygon_norm(ll, int(pspec.get("samples", 360)), int(pspec.get("ref_z", 14)))

    out_meta = os.path.join(args.out_dir, "atlases_manifest.json")
    with open(out_meta, "w", encoding="utf-8") as f:
        json.dump({"atlases": atlases_meta, "polys": polys}, f, separators=(",", ":"))
    print(f"Saved manifest: {out_meta}")


if __name__ == "__main__":
    main()

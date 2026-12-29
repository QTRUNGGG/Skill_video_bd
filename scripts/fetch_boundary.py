#!/usr/bin/env python3
"""Fetch an OpenStreetMap administrative/landmark GeoJSON boundary via Nominatim
and optionally inspect or save a gridded satellite verification image.
"""

import argparse
import json
import math
import os
import urllib.parse
import urllib.request
from io import BytesIO


def latlon_to_world_px(lat: float, lon: float, z: int):
    scale = 256.0 * (2.0 ** z)
    x = (lon + 180.0) / 360.0 * scale
    y = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * scale
    return x, y


def extract_outer_ring(geojson: dict):
    gtype = geojson.get("type")
    if gtype == "Polygon":
        return geojson["coordinates"][0]
    if gtype == "MultiPolygon":
        return max((poly[0] for poly in geojson["coordinates"]), key=len)
    return None


def detect_maritime_jumps(ring, threshold_deg: float = 0.03):
    """Return indices of long straight-line segments typical of OSM 12nm maritime borders."""
    jumps = []
    for i in range(len(ring) - 1):
        d = math.hypot(ring[i + 1][0] - ring[i][0], ring[i + 1][1] - ring[i][1])
        if d > threshold_deg:
            jumps.append((i, ring[i], ring[i + 1], round(d, 4)))
    return jumps


def main():
    parser = argparse.ArgumentParser(description="Fetch OSM GeoJSON polygon from Nominatim")
    parser.add_argument("--query", required=True, help='Search query, e.g. "Phường Trung Sơn, Ninh Bình, Vietnam"')
    parser.add_argument("--out", required=True, help="Output .geojson file path")
    parser.add_argument("--preview", default="", help="Optional preview JPG path overlaying boundary on satellite")
    parser.add_argument("--preview-zoom", type=int, default=13, help="Zoom level for optional satellite preview")
    args = parser.parse_args()

    url = (
        "https://nominatim.openstreetmap.org/search?format=jsonv2"
        f"&q={urllib.parse.quote(args.query)}&polygon_geojson=1&addressdetails=1&limit=3"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "SatelliteMapVideoSkill/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        items = json.loads(resp.read())

    if not items:
        raise SystemExit(f"No Nominatim result found for: {args.query}")

    chosen = items[0]
    gj = chosen.get("geojson", {})
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(gj, f, ensure_ascii=False)

    print(f"Saved: {args.out}")
    print(f"Match: {chosen.get('display_name')} ({chosen.get('osm_type')}/{chosen.get('osm_id')})")
    print(f"Center: {chosen.get('lat')}, {chosen.get('lon')} | Type: {gj.get('type')}")

    ring = extract_outer_ring(gj)
    if ring:
        lats = [c[1] for c in ring]
        lons = [c[0] for c in ring]
        c_lat = (min(lats) + max(lats)) / 2.0
        c_lon = (min(lons) + max(lons)) / 2.0
        dlon = max(lons) - min(lons)
        z_fit = math.log2(840.0 / (max(dlon, 1e-6) / 360.0 * 256.0))
        print(f"Vertices: {len(ring)} | BBox center: {c_lat:.6f}, {c_lon:.6f} | Suggested 9:16 zoom: {z_fit:.2f}")

        jumps = detect_maritime_jumps(ring)
        if jumps:
            print(f"WARNING: Detected {len(jumps)} long straight segments (>0.03 deg) — likely maritime sea border:")
            for j in jumps[:8]:
                print(" ", j)

        if args.preview:
            from PIL import Image, ImageDraw

            z = args.preview_zoom
            cx, cy = [int(v // 256) for v in latlon_to_world_px(c_lat, c_lon, z)]
            im = Image.new("RGB", (768, 768))
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    tile_url = f"https://mt{(cx+dx+cy+dy)%4}.google.com/vt/lyrs=s&x={cx+dx}&y={cy+dy}&z={z}"
                    treq = urllib.request.Request(tile_url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(treq, timeout=15) as r:
                        im.paste(Image.open(BytesIO(r.read())).convert("RGB"), ((dx + 1) * 256, (dy + 1) * 256))
            draw = ImageDraw.Draw(im)
            pts = [
                (
                    latlon_to_world_px(c[1], c[0], z)[0] - (cx - 1) * 256,
                    latlon_to_world_px(c[1], c[0], z)[1] - (cy - 1) * 256,
                )
                for c in ring
            ]
            draw.line(pts, fill=(255, 70, 50), width=3)
            im.save(args.preview, quality=92)
            print(f"Saved preview: {args.preview}")


if __name__ == "__main__":
    main()

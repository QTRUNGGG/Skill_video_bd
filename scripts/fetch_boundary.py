#!/usr/bin/env python3
"""Fetch administrative/landmark GeoJSON boundaries from either:
  - OpenStreetMap Nominatim (--source osm, current / post-2025 boundaries)
  - GADM 4.1 (--source gadm41, pre-2025 historical province/district/commune boundaries)

Includes spherical area (km^2), centroid, maritime-jump detection, batch district
export (to avoid omitting any old ward/commune), and old-vs-new boundary sanity checks.
"""

import argparse
import json
import math
import os
import re
import unicodedata
import urllib.parse
import urllib.request
import zipfile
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
    if gtype == "Feature":
        return extract_outer_ring(geojson.get("geometry", {}))
    return None


def ring_area_km2(ring) -> float:
    """Approximate planar/spherical area in km^2 for a lon/lat ring."""
    if not ring or len(ring) < 3:
        return 0.0
    mean_lat = sum(c[1] for c in ring) / len(ring)
    kx = 111.320 * math.cos(math.radians(mean_lat))
    ky = 110.574
    acc = 0.0
    for i in range(len(ring)):
        x1, y1 = ring[i][0] * kx, ring[i][1] * ky
        x2, y2 = ring[(i + 1) % len(ring)][0] * kx, ring[(i + 1) % len(ring)][1] * ky
        acc += x1 * y2 - x2 * y1
    return abs(acc) * 0.5


def detect_maritime_jumps(ring, threshold_deg: float = 0.03):
    """Return indices of long straight-line segments typical of OSM 12nm maritime borders."""
    jumps = []
    for i in range(len(ring) - 1):
        d = math.hypot(ring[i + 1][0] - ring[i][0], ring[i + 1][1] - ring[i][1])
        if d > threshold_deg:
            jumps.append((i, ring[i], ring[i + 1], round(d, 4)))
    return jumps


def normalize_key(text: str) -> str:
    """Normalize Vietnamese/Latin place names for fuzzy matching against GADM CamelCase keys."""
    if not text:
        return ""
    s = text.strip().lower()
    s = s.replace("đ", "d")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^a-z0-9]+", "", s)
    return s


def summarize_and_verify(gj: dict, label: str, preview_path: str = "", preview_zoom: int = 13, compare_with: str = ""):
    ring = extract_outer_ring(gj)
    if not ring:
        print(f"[WARN] {label}: geometry has no outer ring (type={gj.get('type')})")
        return
    lats = [c[1] for c in ring]
    lons = [c[0] for c in ring]
    c_lat = (min(lats) + max(lats)) / 2.0
    c_lon = (min(lons) + max(lons)) / 2.0
    dlon = max(lons) - min(lons)
    z_fit = math.log2(840.0 / (max(dlon, 1e-6) / 360.0 * 256.0))
    area = ring_area_km2(ring)
    print(
        f"  Vertices: {len(ring)} | Area: ~{area:.2f} km^2 | "
        f"Center: {c_lat:.6f}, {c_lon:.6f} | Suggested 9:16 zoom: {z_fit:.2f}"
    )

    jumps = detect_maritime_jumps(ring)
    if jumps:
        print(f"  WARNING: Detected {len(jumps)} long straight segments (>0.03 deg) — likely maritime sea border:")
        for j in jumps[:6]:
            print("   ", j)

    if compare_with and os.path.exists(compare_with):
        with open(compare_with, "r", encoding="utf-8") as cf:
            other_gj = json.load(cf)
        other_ring = extract_outer_ring(other_gj)
        if other_ring:
            other_area = ring_area_km2(other_ring)
            o_lat = (min(c[1] for c in other_ring) + max(c[1] for c in other_ring)) / 2.0
            o_lon = (min(c[0] for c in other_ring) + max(c[0] for c in other_ring)) / 2.0
            dist_km = math.hypot((c_lat - o_lat) * 110.574, (c_lon - o_lon) * 111.320 * math.cos(math.radians(c_lat)))
            ratio = area / max(other_area, 1e-6)
            print(f"  Compare vs {os.path.basename(compare_with)}: area ratio={ratio:.2f}x | centroid shift={dist_km:.2f} km")
            if 0.92 <= ratio <= 1.08 and dist_km < 0.35:
                print("  WARNING: Polygons appear nearly identical — verify you did not mix up an old commune with a post-merger ward!")

    if preview_path:
        from PIL import Image, ImageDraw

        z = preview_zoom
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
        os.makedirs(os.path.dirname(os.path.abspath(preview_path)), exist_ok=True)
        im.save(preview_path, quality=92)
        print(f"  Saved preview: {preview_path}")


def fetch_osm(args):
    if not args.query or not args.out:
        raise SystemExit("--source osm requires --query and --out")
    url = (
        "https://nominatim.openstreetmap.org/search?format=jsonv2"
        f"&q={urllib.parse.quote(args.query)}&polygon_geojson=1&addressdetails=1&limit=3"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "SatelliteMapVideoSkill/2.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        items = json.loads(resp.read())

    if not items:
        raise SystemExit(f"No Nominatim result found for: {args.query}")

    chosen = items[0]
    gj = chosen.get("geojson", {})
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(gj, f, ensure_ascii=False)

    print(f"Saved (OSM): {args.out}")
    print(f"  Match: {chosen.get('display_name')} ({chosen.get('osm_type')}/{chosen.get('osm_id')})")
    summarize_and_verify(gj, args.query, args.preview, args.preview_zoom, args.compare_with)


def load_gadm41(country: str, level: int, cache_dir: str) -> dict:
    os.makedirs(cache_dir, exist_ok=True)
    zip_path = os.path.join(cache_dir, f"gadm41_{country}_{level}.json.zip")
    if not os.path.exists(zip_path) or os.path.getsize(zip_path) < 10000:
        url = f"https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_{country}_{level}.json.zip"
        print(f"Downloading GADM 4.1 archive: {url}")
        req = urllib.request.Request(url, headers={"User-Agent": "SatelliteMapVideoSkill/2.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
        with open(zip_path, "wb") as f:
            f.write(raw)
    with zipfile.ZipFile(zip_path, "r") as zf:
        json_name = next(n for n in zf.namelist() if n.endswith(".json"))
        return json.loads(zf.read(json_name))


def fetch_gadm41(args):
    data = load_gadm41(args.country.upper(), args.level, args.cache_dir)
    want_p = normalize_key(args.province)
    want_d = normalize_key(args.district)
    want_n = normalize_key(args.name)

    matches = []
    for feat in data.get("features", []):
        props = feat.get("properties", {})
        n1 = normalize_key(props.get("NAME_1", ""))
        n2 = normalize_key(props.get("NAME_2", ""))
        n3 = normalize_key(props.get("NAME_3", ""))

        if want_p and want_p not in n1:
            continue
        if want_d and want_d not in n2:
            continue
        if want_n:
            target_field = n3 if args.level == 3 else (n2 if args.level == 2 else n1)
            if want_n != target_field and want_n not in target_field:
                continue
        matches.append(feat)

    if not matches:
        raise SystemExit(
            f"No GADM 4.1 match (country={args.country}, level={args.level}, "
            f"province={args.province!r}, district={args.district!r}, name={args.name!r})"
        )

    if args.export_dir:
        os.makedirs(args.export_dir, exist_ok=True)
        print(f"Exporting {len(matches)} GADM 4.1 boundaries to {args.export_dir}:")
        manifest = []
        for feat in sorted(matches, key=lambda f: f["properties"].get(f"NAME_{args.level}", "")):
            props = feat["properties"]
            unit_name = props.get(f"NAME_{args.level}", "unit")
            slug = normalize_key(unit_name)
            out_path = os.path.join(args.export_dir, f"{slug}.geojson")
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(feat["geometry"], f, ensure_ascii=False)
            print(f"- {props.get('NAME_1')} / {props.get('NAME_2')} / {unit_name} -> {out_path}")
            summarize_and_verify(feat["geometry"], unit_name)
            manifest.append({
                "slug": slug,
                "name_1": props.get("NAME_1"),
                "name_2": props.get("NAME_2"),
                "name_3": props.get("NAME_3"),
                "file": out_path,
            })
        manifest_path = os.path.join(args.export_dir, "gadm_manifest.json")
        with open(manifest_path, "w", encoding="utf-8") as mf:
            json.dump(manifest, mf, ensure_ascii=False, indent=2)
        print(f"Saved manifest: {manifest_path}")
        return

    if not args.out:
        print(f"Found {len(matches)} GADM 4.1 features (pass --out or --export-dir to save):")
        for feat in matches:
            p = feat["properties"]
            print(" ", p.get("NAME_1"), "/", p.get("NAME_2"), "/", p.get("NAME_3"))
        return

    chosen = matches[0]
    p = chosen["properties"]
    gj = chosen["geometry"]
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(gj, f, ensure_ascii=False)

    print(f"Saved (GADM 4.1 L{args.level}): {args.out}")
    print(f"  Match: {p.get('NAME_1')} / {p.get('NAME_2')} / {p.get('NAME_3')}")
    summarize_and_verify(gj, str(p.get(f"NAME_{args.level}")), args.preview, args.preview_zoom, args.compare_with)


def main():
    parser = argparse.ArgumentParser(
        description="Fetch OSM (current) or GADM 4.1 (pre-2025 historical) GeoJSON boundaries"
    )
    parser.add_argument("--source", choices=["osm", "gadm41"], default="osm", help="Boundary source (default: osm)")
    parser.add_argument("--query", default="", help='OSM Nominatim query, e.g. "Phường Trung Sơn, Ninh Bình, Vietnam"')
    parser.add_argument("--country", default="VNM", help="ISO3 country code for GADM 4.1 (default: VNM)")
    parser.add_argument("--level", type=int, default=3, choices=[1, 2, 3], help="GADM level (1=province, 2=district, 3=commune/ward)")
    parser.add_argument("--province", default="", help='GADM province filter, e.g. "Ninh Bình"')
    parser.add_argument("--district", default="", help='GADM district/city filter, e.g. "Tam Điệp"')
    parser.add_argument("--name", default="", help='GADM unit name filter, e.g. "Đông Sơn"')
    parser.add_argument("--cache-dir", default="/tmp/gadm_cache", help="Local cache dir for GADM zip archives")
    parser.add_argument("--out", default="", help="Output single .geojson file path")
    parser.add_argument("--export-dir", default="", help="Batch-export all matching GADM units into a folder")
    parser.add_argument("--compare-with", default="", help="Optional second .geojson to guard against old/new boundary mix-ups")
    parser.add_argument("--preview", default="", help="Optional preview JPG path overlaying boundary on satellite")
    parser.add_argument("--preview-zoom", type=int, default=13, help="Zoom level for optional satellite preview")
    args = parser.parse_args()

    if args.source == "osm":
        fetch_osm(args)
    else:
        fetch_gadm41(args)


if __name__ == "__main__":
    main()

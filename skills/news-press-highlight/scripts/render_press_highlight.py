#!/usr/bin/env python3
"""Render static 2x PNG (for PPTX/Web) or deterministic 60fps MP4 (for Reels/YouTube)
with auto-synced real Mixkit Foley SFX (paper slide/flip, felt marker sweeps, zoom whoosh)
from captured news article metadata JSON(s) using press_highlight_stage.html."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
STAGE_HTML = SCRIPT_DIR.parent / "templates" / "press_highlight_stage.html"
sys.path.insert(0, str(SCRIPT_DIR))
from mix_press_sfx import mix_press_sfx  # noqa: E402


def load_articles(meta_paths: list[str]) -> list[dict]:
    items = []
    for mp in meta_paths:
        data = json.loads(Path(mp).read_text(encoding="utf-8"))
        data["clip_url"] = f"file://{Path(data['clip_png']).resolve()}"
        items.append(data)
    return items


def render_png(meta_paths: list[str], out_png: Path, mode: str, theme: str, width: int, height: int, time_sec: float, context_label: str):
    articles = load_articles(meta_paths)
    cfg = {
        "mode": mode,
        "theme": theme,
        "width": width,
        "height": height,
        "contextLabel": context_label,
        "articles": articles,
    }
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(f"file://{STAGE_HTML.resolve()}", wait_until="load")
        page.evaluate("(cfg) => window.initStage(cfg)", cfg)
        page.wait_for_timeout(350)
        page.evaluate(f"window.seek({time_sec:.4f})")
        page.wait_for_timeout(120)
        page.screenshot(path=str(out_png))
        browser.close()
    print(f"Rendered press highlight PNG ({mode}, {theme}) -> {out_png}")


def render_mp4(meta_paths: list[str], out_mp4: Path, mode: str, theme: str, width: int, height: int, duration: float, fps: int, context_label: str, with_sfx: bool = True):
    articles = load_articles(meta_paths)
    cfg = {
        "mode": mode,
        "theme": theme,
        "width": width,
        "height": height,
        "contextLabel": context_label,
        "articles": articles,
    }
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    video_target = out_mp4.with_suffix(".video_only.mp4") if with_sfx else out_mp4
    total_frames = int(round(duration * fps))
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe",
        "-vcodec", "png",
        "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(video_target),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(f"file://{STAGE_HTML.resolve()}", wait_until="load")
        page.evaluate("(cfg) => window.initStage(cfg)", cfg)
        page.wait_for_timeout(350)
        for f in range(total_frames):
            t = f / fps
            page.evaluate(f"window.seek({t:.5f})")
            proc.stdin.write(page.screenshot(type="png"))
        browser.close()
    proc.stdin.close()
    err = proc.stderr.read()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {err.decode('utf-8', errors='ignore')[-400:]}")

    if with_sfx:
        sfx_m4a = out_mp4.with_suffix(".sfx.m4a")
        mix_press_sfx(meta_paths, mode, duration, sfx_m4a)
        subprocess.run([
            "ffmpeg", "-y",
            "-i", str(video_target),
            "-i", str(sfx_m4a),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "copy",
            "-shortest", "-movflags", "+faststart",
            str(out_mp4),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        video_target.unlink(missing_ok=True)
        sfx_m4a.unlink(missing_ok=True)
        print(f"Rendered press highlight MP4 + Foley SFX ({total_frames} frames @ {fps}fps) -> {out_mp4}")
    else:
        print(f"Rendered silent press highlight MP4 ({total_frames} frames @ {fps}fps) -> {out_mp4}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", action="append", required=True, help="Path to *_meta.json from capture_article.py (repeatable for multi_stack)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--output-type", choices=["png", "mp4"], default="png")
    ap.add_argument("--mode", choices=["tilt_25d", "spotlight_zoom", "multi_stack"], default="tilt_25d")
    ap.add_argument("--theme", choices=["light", "dark"], default="dark")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--time", type=float, default=2.6)
    ap.add_argument("--duration", type=float, default=4.0)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--label", default="TRÍCH DẪN BÁO CHÍ")
    ap.add_argument("--no-sfx", action="store_true", help="Disable auto-synced Mixkit Foley SFX audio track")
    args = ap.parse_args()

    if args.output_type == "png":
        render_png(args.meta, Path(args.out), args.mode, args.theme, args.width, args.height, args.time, args.label)
    else:
        render_mp4(args.meta, Path(args.out), args.mode, args.theme, args.width, args.height, args.duration, args.fps, args.label, with_sfx=not args.no_sfx)


if __name__ == "__main__":
    main()

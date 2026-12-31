#!/usr/bin/env python3
"""Render deterministic 60fps MP4 (with optional synced real Mixkit UI/Motion SFX & ambient bed)
or 4-scene QA contact sheet from any window.seek(t) HTML template."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from mix_motion_sfx import PRESET_DEFAULT_4SCENE, PRESET_16X9_SINGLE, mix_motion_sfx  # noqa: E402


def render_contact_sheet(html_path: Path, out_png: Path, times: list[float], width: int, height: int, theme: str, safezone_indices: set[int]):
    imgs = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        for idx, t in enumerate(times):
            sz = 1 if idx in safezone_indices else 0
            url = f"file://{html_path.resolve()}?theme={theme}&safezone={sz}&t={t}"
            page.goto(url, wait_until="load")
            page.wait_for_timeout(120)
            tmp = out_png.parent / f"_tmp_cs_{idx}.png"
            page.screenshot(path=str(tmp))
            imgs.append(Image.open(tmp).convert("RGB"))
            tmp.unlink(missing_ok=True)
        browser.close()

    scale = 0.45 if height > width else 0.5
    tw, th = int(width * scale), int(height * scale)
    pad = 36
    bg = (232, 238, 247) if theme == "light" else (6, 8, 11)
    cols = len(imgs) if height > width else min(2, len(imgs))
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), bg)
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        resized = im.resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(resized, (pad + c * (tw + pad), pad + r * (th + pad)))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    print(f"Saved contact sheet -> {out_png} ({sheet.size})")


def render_mp4(html_path: Path, out_mp4: Path, duration: float, fps: int, width: int, height: int, theme: str, sfx_preset: str = "default_4scene", sfx_cues_json: str = "", bgm_key: str = ""):
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    want_audio = bool(sfx_cues_json) or sfx_preset != "none" or bool(bgm_key)
    video_target = out_mp4.with_suffix(".video_only.mp4") if want_audio else out_mp4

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
        page.goto(f"file://{html_path.resolve()}?theme={theme}&t=0", wait_until="load")
        page.wait_for_timeout(150)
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

    if want_audio:
        if sfx_cues_json:
            cues = json.loads(Path(sfx_cues_json).read_text(encoding="utf-8"))
        elif sfx_preset == "default_4scene":
            cues = PRESET_DEFAULT_4SCENE
        elif sfx_preset == "single_16x9":
            cues = PRESET_16X9_SINGLE
        else:
            cues = []
        sfx_m4a = out_mp4.with_suffix(".sfx.m4a")
        mix_motion_sfx(cues, duration, sfx_m4a, bgm_key=bgm_key)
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
        print(f"Rendered {total_frames} frames @ {fps}fps + Synced SFX -> {out_mp4}")
    else:
        print(f"Rendered {total_frames} frames @ {fps}fps (silent) -> {out_mp4}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["mp4", "sheet"], default="sheet")
    ap.add_argument("--theme", choices=["light", "dark"], default="dark")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--duration", type=float, default=12.0)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--times", default="1.8,4.9,7.9,11.1")
    ap.add_argument("--safezone-idx", default="1")
    ap.add_argument("--sfx-preset", choices=["default_4scene", "single_16x9", "none"], default="default_4scene")
    ap.add_argument("--sfx-cues", default="", help="Optional custom JSON cue sheet overriding --sfx-preset")
    ap.add_argument("--bgm", default="", help="Optional subtle ambient bed key (discover, echoes)")
    args = ap.parse_args()

    if args.mode == "sheet":
        times = [float(x) for x in args.times.split(",") if x.strip()]
        sz_set = {int(x) for x in args.safezone_idx.split(",") if x.strip()}
        render_contact_sheet(Path(args.html), Path(args.out), times, args.width, args.height, args.theme, sz_set)
    else:
        render_mp4(Path(args.html), Path(args.out), args.duration, args.fps, args.width, args.height, args.theme, args.sfx_preset, args.sfx_cues, args.bgm)


if __name__ == "__main__":
    main()

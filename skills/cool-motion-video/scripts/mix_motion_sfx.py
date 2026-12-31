#!/usr/bin/env python3
"""Zero-dependency, frame-accurate UI & Data Motion SFX engine for cool-motion-video (Apple / ColorOS / One UI / Linear style).

Uses pure Python stdlib + FFmpeg 32-bit float filter_complex:
- Downloads & caches verified real Mixkit SFX clips (air whoosh, fast whoosh, crisp UI clicks,
  minimal glass pops, technology chimes, optional low-level cool ambient BGM bed).
- Syncs every SFX cue down to exact milliseconds matching window.seek(t).
- Masters cleanly to broadcast loudness (-15.5 LUFS, -1.5 dBTP) as 48kHz stereo M4A.
"""
import argparse
import json
import subprocess
import urllib.request
from pathlib import Path

SR = 48000
CATALOG_PATH = Path(__file__).resolve().parent.parent / "tokens" / "sfx_catalog.json"
DEFAULT_CACHE = Path.home() / ".cache" / "cool_skills_sfx"

PRESET_DEFAULT_4SCENE = [
    # Scene 1 (0.0 -> 3.0s): Open-canvas kinetic hook + ambient spline
    {"t": 0.04, "sfx": "ui_start", "dur": 0.65, "gain": 0.42, "pitch": 1.04, "hp": 140, "lp": 9500},
    {"t": 0.42, "sfx": "fast_whoosh", "dur": 0.52, "gain": 0.34, "pitch": 1.08, "hp": 160, "lp": 4800},
    {"t": 1.22, "sfx": "tech_select", "dur": 0.48, "gain": 0.56, "pitch": 1.00, "hp": 140, "lp": 14000},

    # Scene 2 (3.0 -> 6.0s): Open-canvas luminous spline + laser crosshair + tooltip
    {"t": 2.94, "sfx": "air_whoosh", "dur": 0.62, "gain": 0.48, "pitch": 1.02, "hp": 110, "lp": 4400},
    {"t": 3.28, "sfx": "fast_whoosh", "dur": 0.58, "gain": 0.30, "pitch": 0.96, "hp": 150, "lp": 4200},
    {"t": 3.96, "sfx": "ui_click", "dur": 0.22, "gain": 0.52, "pitch": 1.05, "hp": 220, "lp": 14000},
    {"t": 4.08, "sfx": "dry_pop", "dur": 0.26, "gain": 0.58, "pitch": 1.00, "hp": 180, "lp": 14000},

    # Scene 3 (6.0 -> 9.0s): Floating concentric radial arcs + typographic tiers
    {"t": 5.94, "sfx": "air_whoosh", "dur": 0.60, "gain": 0.46, "pitch": 1.06, "hp": 110, "lp": 4400},
    {"t": 6.24, "sfx": "ui_click", "dur": 0.20, "gain": 0.48, "pitch": 0.96, "hp": 200, "lp": 14000},
    {"t": 6.38, "sfx": "ui_click", "dur": 0.20, "gain": 0.50, "pitch": 1.04, "hp": 200, "lp": 14000},
    {"t": 6.52, "sfx": "explainer_pop", "dur": 0.20, "gain": 0.56, "pitch": 1.06, "hp": 180, "lp": 14000},
    {"t": 6.72, "sfx": "ui_select", "dur": 0.34, "gain": 0.40, "pitch": 1.00, "hp": 160, "lp": 12000},

    # Scene 4 (9.0 -> 12.0s): Monumental +54 + Open Dumbbell Trajectories + Open Question
    {"t": 8.94, "sfx": "air_whoosh", "dur": 0.60, "gain": 0.48, "pitch": 0.98, "hp": 110, "lp": 4400},
    {"t": 9.16, "sfx": "tech_select", "dur": 0.45, "gain": 0.56, "pitch": 1.04, "hp": 150, "lp": 14000},
    {"t": 9.34, "sfx": "explainer_pop", "dur": 0.19, "gain": 0.50, "pitch": 0.96, "hp": 180, "lp": 14000},
    {"t": 9.48, "sfx": "explainer_pop", "dur": 0.19, "gain": 0.52, "pitch": 1.03, "hp": 180, "lp": 14000},
    {"t": 9.62, "sfx": "explainer_pop", "dur": 0.19, "gain": 0.56, "pitch": 1.10, "hp": 180, "lp": 14000},
    {"t": 9.90, "sfx": "page_chime", "dur": 0.78, "gain": 0.44, "pitch": 1.00, "hp": 140, "lp": 12000},
]

PRESET_16X9_SINGLE = [
    {"t": 0.04, "sfx": "ui_start", "dur": 0.65, "gain": 0.42, "pitch": 1.02, "hp": 140, "lp": 9500},
    {"t": 0.45, "sfx": "fast_whoosh", "dur": 0.56, "gain": 0.36, "pitch": 1.04, "hp": 150, "lp": 4600},
    {"t": 1.20, "sfx": "dry_pop", "dur": 0.26, "gain": 0.56, "pitch": 1.00, "hp": 180, "lp": 14000},
    {"t": 1.38, "sfx": "tech_select", "dur": 0.48, "gain": 0.52, "pitch": 1.02, "hp": 140, "lp": 14000},
]


def load_catalog() -> dict:
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    flat = {}
    for group in ("press_foley", "motion_ui", "ambient_bgm"):
        for k, v in data.get(group, {}).items():
            flat[k] = v["url"]
    return flat


def fetch_clip(key: str, url: str, cache_dir: Path) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    p = cache_dir / f"{key}.mp3"
    if p.exists() and p.stat().st_size > 1500:
        return p
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    p.write_bytes(urllib.request.urlopen(req, timeout=25).read())
    return p


def mix_motion_sfx(cues: list[dict], duration: float, out_m4a: Path, bgm_key: str = "", cache_dir: Path = DEFAULT_CACHE) -> Path:
    catalog = load_catalog()
    out_m4a.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-t", f"{duration:.3f}", "-i", f"anullsrc=r={SR}:cl=stereo",
    ]
    filter_parts = []
    mix_labels = ["[0:a]"]
    in_idx = 1

    if bgm_key and bgm_key in catalog:
        bgm_mp3 = fetch_clip(bgm_key, catalog[bgm_key], cache_dir)
        cmd += ["-i", str(bgm_mp3)]
        fade_out_st = max(0.0, duration - 1.2)
        filter_parts.append(
            f"[{in_idx}:a]aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},aresample={SR},"
            f"afade=t=in:st=0:d=0.65,afade=t=out:st={fade_out_st:.3f}:d=1.2,"
            f"volume=-17dB[bgm]"
        )
        mix_labels.append("[bgm]")
        in_idx += 1

    for c in cues:
        key = c["sfx"]
        mp3 = fetch_clip(key, catalog[key], cache_dir)
        cmd += ["-i", str(mp3)]

        dur = c.get("dur", 0.38)
        pitch = c.get("pitch", 1.0)
        hp = c.get("hp", 120)
        lp = c.get("lp", 14000)
        gain = c.get("gain", 0.50)
        delay_ms = max(0, int(round(c["t"] * 1000)))
        fade_out = min(0.09, dur * 0.28)

        chain = [
            "aformat=sample_fmts=fltp:channel_layouts=stereo",
            "silenceremove=start_periods=1:start_silence=0.015:start_threshold=-42dB",
            f"highpass=f={hp}",
            f"lowpass=f={lp}",
        ]
        if abs(pitch - 1.0) > 0.005:
            chain.append(f"asetrate={int(SR * pitch)},aresample={SR}")
        else:
            chain.append(f"aresample={SR}")
        chain += [
            f"atrim=0:{dur:.3f}",
            "afade=t=in:st=0:d=0.010",
            f"afade=t=out:st={max(0.0, dur - fade_out):.3f}:d={fade_out:.3f}",
            f"volume={gain:.3f}",
            f"adelay={delay_ms}|{delay_ms}",
        ]
        lbl = f"[c{in_idx}]"
        filter_parts.append(f"[{in_idx}:a]" + ",".join(chain) + lbl)
        mix_labels.append(lbl)
        in_idx += 1

    tail_fade = max(0.0, duration - 0.14)
    filter_parts.append(
        "".join(mix_labels)
        + f"amix=inputs={len(mix_labels)}:duration=first:dropout_transition=0:normalize=0,"
        + "alimiter=limit=0.88:attack=5:release=60,"
        + f"afade=t=out:st={tail_fade:.3f}:d=0.14,"
        + "loudnorm=I=-15.5:TP=-1.5:LRA=11[mix]"
    )

    cmd += [
        "-filter_complex", ";".join(filter_parts),
        "-map", "[mix]",
        "-t", f"{duration:.3f}",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        str(out_m4a),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    print(f"Mixed Motion UI SFX ({len(cues)} synced cues, bgm={bgm_key or 'none'}) -> {out_m4a}")
    return out_m4a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", choices=["default_4scene", "single_16x9"], default="default_4scene")
    ap.add_argument("--cues-json", help="Optional custom JSON cue list overriding --preset")
    ap.add_argument("--duration", type=float, default=12.0)
    ap.add_argument("--bgm", default="", help="Optional ambient bed key from sfx_catalog.json (e.g. discover, echoes)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.cues_json:
        cues = json.loads(Path(args.cues_json).read_text(encoding="utf-8"))
    else:
        cues = PRESET_DEFAULT_4SCENE if args.preset == "default_4scene" else PRESET_16X9_SINGLE

    mix_motion_sfx(cues, args.duration, Path(args.out), bgm_key=args.bgm)


if __name__ == "__main__":
    main()

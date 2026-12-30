#!/usr/bin/env python3
"""Mix studio-grade documentary audio using REAL royalty-free Mixkit BGM & SFX:
  - Downloads verified Mixkit MP3 tracks (3 documentary/ambient BGM tracks +
    4 clean UI/map SFX clips) if not already cached locally.
  - RMS-normalizes each BGM track and builds smooth equal-power crossfades
    across story acts (e.g., Act 1-3 -> Act 4-5 -> Act 6).
  - Syncs SFX cues to exact layout transitions from timeline.json.
  - Mixes with voiceover_master.wav using FFmpeg sidechaincompress ducking
    (-21dB under speech) and -15.5 LUFS mastering -> master_mix.m4a.

Usage:
  python3 scripts/mix_mixkit_audio.py \
    --timeline workspace/timeline.json \
    --vo-wav workspace/audio/voiceover_master.wav \
    --out-dir workspace/audio \
    --out-m4a workspace/audio/master_mix.m4a
"""

import argparse
import json
import math
import subprocess
import urllib.request
from pathlib import Path
import numpy as np
from scipy.io import wavfile

SR = 48000

DEFAULT_MIXKIT_ASSETS = {
    "bgm_part1.mp3": "https://assets.mixkit.co/music/587/587.mp3",   # Discover (Documentary, 144s)
    "bgm_part2.mp3": "https://assets.mixkit.co/music/188/188.mp3",   # Echoes (Documentary, 226s)
    "bgm_part3.mp3": "https://assets.mixkit.co/music/52/52.mp3",     # The Long Road (Serious, 97s)
    "sfx_whoosh.mp3": "https://assets.mixkit.co/active_storage/sfx/166/166-preview.mp3",      # Fast small sweep
    "sfx_glass_pop.mp3": "https://assets.mixkit.co/active_storage/sfx/3005/3005-preview.mp3", # Explainer light pop
    "sfx_data_tick.mp3": "https://assets.mixkit.co/active_storage/sfx/2568/2568-preview.mp3", # Cool interface click
    "sfx_section.mp3": "https://assets.mixkit.co/active_storage/sfx/1489/1489-preview.mp3",   # Air woosh
}


def ensure_assets(cache_dir: Path):
    cache_dir.mkdir(parents=True, exist_ok=True)
    for fname, url in DEFAULT_MIXKIT_ASSETS.items():
        p = cache_dir / fname
        if p.exists() and p.stat().st_size > 2000:
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            p.write_bytes(r.read())
        print(f"[DL] {fname} ({p.stat().st_size // 1024} KB)")


def load_mp3_stereo(path: Path, max_sec: float = None, trim_silence: bool = False) -> np.ndarray:
    tmp_wav = path.parent / (path.stem + "_48k.wav")
    af = []
    if trim_silence:
        af.append("silenceremove=start_periods=1:start_silence=0.02:start_threshold=-42dB")
    if max_sec is not None:
        af.append(f"atrim=0:{max_sec:.3f},afade=t=out:st={max(0.0, max_sec - 0.30):.3f}:d=0.30")
    af.append("aresample=48000")
    subprocess.run([
        "ffmpeg", "-y", "-i", str(path),
        "-af", ",".join(af), "-ac", "2", "-ar", str(SR), str(tmp_wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sr, data = wavfile.read(str(tmp_wav))
    assert sr == SR
    arr = data.astype(np.float64) / 32768.0
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    return arr


def write_wav(path: Path, stereo: np.ndarray):
    stereo = np.clip(stereo, -0.98, 0.98)
    wavfile.write(str(path), SR, (stereo * 32767.0).astype(np.int16))


def normalize_rms(arr: np.ndarray, target_db: float = -18.0) -> np.ndarray:
    rms = np.sqrt(np.mean(arr ** 2) + 1e-12)
    scaled = arr * ((10.0 ** (target_db / 20.0)) / rms)
    peak = np.max(np.abs(scaled)) + 1e-9
    if peak > 0.92:
        scaled *= (0.92 / peak)
    return scaled


def loop_or_slice(arr: np.ndarray, target_len: int) -> np.ndarray:
    if len(arr) >= target_len:
        return arr[:target_len].copy()
    xf = min(int(2.5 * SR), len(arr) // 4)
    out = np.zeros((target_len, 2), dtype=np.float64)
    pos = 0
    first = True
    while pos < target_len:
        if first:
            take = min(len(arr), target_len - pos)
            out[pos:pos + take] = arr[:take]
            if pos + take >= target_len:
                break
            pos += max(1, take - xf)
            first = False
        else:
            avail = min(len(arr), target_len - pos)
            if avail <= 0:
                break
            chunk = arr[:avail].copy()
            c_xf = min(xf, avail)
            w = np.linspace(0.0, 1.0, c_xf)[:, None]
            out[pos:pos + c_xf] = out[pos:pos + c_xf] * (1.0 - w) + chunk[:c_xf] * w
            if avail > c_xf:
                out[pos + c_xf:pos + avail] = chunk[c_xf:avail]
            if pos + avail >= target_len:
                break
            pos += max(1, avail - xf)
    return out


def build_bgm(cache_dir: Path, out_wav: Path, total_dur: float, split1: float, split2: float) -> Path:
    n = int(math.ceil(total_dur * SR))
    t = np.linspace(0, n / SR, n, endpoint=False)

    tr1 = normalize_rms(load_mp3_stereo(cache_dir / "bgm_part1.mp3"), -18.5)
    tr2 = normalize_rms(load_mp3_stereo(cache_dir / "bgm_part2.mp3"), -18.5)
    tr3 = normalize_rms(load_mp3_stereo(cache_dir / "bgm_part3.mp3"), -18.5)

    xf = 3.2
    bgm = np.zeros((n, 2), dtype=np.float64)

    s1_end = min(n, int((split1 + xf * 0.5) * SR))
    seg1 = loop_or_slice(tr1, max(1, s1_end))

    s2_start = max(0, int((split1 - xf * 0.5) * SR))
    s2_end = min(n, int((split2 + xf * 0.5) * SR))
    seg2 = loop_or_slice(tr2, max(1, s2_end - s2_start))

    s3_start = max(0, int((split2 - xf * 0.5) * SR))
    seg3 = loop_or_slice(tr3, max(1, n - s3_start))

    w12 = np.clip((t - (split1 - xf * 0.5)) / xf, 0.0, 1.0)
    w23 = np.clip((t - (split2 - xf * 0.5)) / xf, 0.0, 1.0)

    g1 = np.cos(w12 * math.pi * 0.5)
    g2 = np.sin(w12 * math.pi * 0.5) * np.cos(w23 * math.pi * 0.5)
    g3 = np.sin(w23 * math.pi * 0.5)

    bgm[:s1_end] += seg1 * g1[:s1_end, None]
    bgm[s2_start:s2_end] += seg2[:s2_end - s2_start] * g2[s2_start:s2_end, None]
    bgm[s3_start:n] += seg3[:n - s3_start] * g3[s3_start:n, None]

    fade_in = np.clip(t / 1.4, 0.0, 1.0)
    fade_out = np.clip((total_dur - t) / 2.4, 0.0, 1.0)
    bgm *= (fade_in * fade_out)[:, None]

    write_wav(out_wav, bgm)
    return out_wav


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeline", required=True, help="Path to timeline.json")
    ap.add_argument("--vo-wav", required=True, help="Path to voiceover_master.wav")
    ap.add_argument("--out-dir", required=True, help="Directory for audio cache and stems")
    ap.add_argument("--out-m4a", required=True, help="Output master_mix.m4a path")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    cache_dir = out_dir / "mixkit_cache"
    ensure_assets(cache_dir)

    tl = json.loads(Path(args.timeline).read_text(encoding="utf-8"))
    total_dur = float(tl["total_duration"])
    chapters = tl.get("chapters", [])
    split1 = float(chapters[len(chapters) // 2]["start_time"]) if len(chapters) >= 3 else total_dur * 0.45
    split2 = float(chapters[-1]["start_time"]) if len(chapters) >= 2 else total_dur * 0.80

    bgm_wav = build_bgm(cache_dir, out_dir / "bgm_online_master.wav", total_dur, split1, split2)

    sfx_clips = {
        "whoosh": normalize_rms(load_mp3_stereo(cache_dir / "sfx_whoosh.mp3", 0.80, True), -16.0),
        "glass_pop": normalize_rms(load_mp3_stereo(cache_dir / "sfx_glass_pop.mp3", 0.22, True), -17.0),
        "data_tick": normalize_rms(load_mp3_stereo(cache_dir / "sfx_data_tick.mp3", 0.24, True), -19.0),
        "section": normalize_rms(load_mp3_stereo(cache_dir / "sfx_section.mp3", 1.20, True), -16.0),
    }

    sfx_events = []
    for ch in chapters[1:]:
        sfx_events.append((max(0.0, float(ch["start_time"]) - 0.25), "section", 0.36))

    for i, seg in enumerate(tl.get("segments", [])):
        st = float(seg["start_time"])
        lay = seg.get("layout", "A")
        if i == 0:
            sfx_events.append((0.12, "whoosh", 0.38))
        elif lay == "A":
            sfx_events.append((max(0.0, st - 0.10), "whoosh", 0.30))
        elif lay == "B":
            sfx_events.append((st + 0.06, "glass_pop", 0.34))
            sfx_events.append((st + 0.50, "data_tick", 0.26))
        elif lay == "C":
            sfx_events.append((st + 0.05, "glass_pop", 0.30))

    n = int(math.ceil(total_dur * SR))
    sfx_bus = np.zeros((n, 2), dtype=np.float64)
    for ev_t, key, gain in sfx_events:
        clip = sfx_clips[key]
        idx = int(round(ev_t * SR))
        if idx < n:
            end = min(n, idx + len(clip))
            sfx_bus[idx:end] += clip[:end - idx] * gain

    sfx_stem = out_dir / "sfx_stem.wav"
    write_wav(sfx_stem, np.clip(sfx_bus, -0.95, 0.95))

    fc = (
        "[0:a]asplit=2[vo_main][vo_sc];"
        "[1:a]volume=-14dB[bgm_base];"
        "[bgm_base][vo_sc]sidechaincompress=threshold=0.024:ratio=6.5:attack=30:release=380:makeup=1[bgm_duck];"
        "[2:a]volume=-6dB[sfx_lvl];"
        "[vo_main][bgm_duck][sfx_lvl]amix=inputs=3:duration=first:normalize=0,"
        "loudnorm=I=-15.5:TP=-1.2:LRA=9[mix]"
    )
    subprocess.run([
        "ffmpeg", "-y",
        "-i", str(args.vo_wav),
        "-i", str(bgm_wav),
        "-i", str(sfx_stem),
        "-filter_complex", fc, "-map", "[mix]",
        "-t", f"{total_dur:.3f}",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(args.out_m4a),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    out = subprocess.check_output([
        "ffmpeg", "-i", str(args.out_m4a), "-af", "volumedetect", "-f", "null", "-"
    ], stderr=subprocess.STDOUT).decode("utf-8", errors="ignore")
    for line in out.splitlines():
        if "mean_volume" in line or "max_volume" in line:
            print(" ", line.strip())
    print(f"[DONE] Master audio mix ready ({len(sfx_events)} SFX cues): {args.out_m4a}")


if __name__ == "__main__":
    main()

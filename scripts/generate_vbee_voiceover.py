#!/usr/bin/env python3
"""Generate per-chapter Vietnamese narration via Vbee TTS API, trim edge silence,
loudness-normalize to -16 LUFS, mix into voiceover_master.m4a, and export
audio_timeline.json for exact frame-accurate video sync in seek2mp4.

Required environment variables:
  TTS_API_KEY       Vbee Bearer access token
  VBEE_APP_ID_RAW   Vbee App ID (raw UUID sent in JSON body of https://vbee.vn/api/v1/tts)

Input script JSON format:
{
  "voice_code": "hn_male_phuthang_stor80dt_48k-fhg",
  "speed_rate": "1.02",
  "tail_pad": 1.6,
  "segments": [
    {"id": "01_intro", "lead_pause": 0.55, "text": "Lời bình chặng 1..."},
    {"id": "02_detail", "lead_pause": 0.70, "text": "Lời bình chặng 2..."}
  ]
}
"""

import argparse
import json
import os
import subprocess
import time
import urllib.request


def probe_duration(path: str) -> float:
    return float(
        subprocess.check_output([
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            path,
        ]).decode().strip()
    )


def synthesize_vbee(text: str, out_mp3: str, token: str, app_id: str, voice_code: str, speed_rate: str):
    if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 4000:
        print(f"[CACHE] {os.path.basename(out_mp3)}")
        return

    body = {
        "app_id": app_id,
        "input_text": text,
        "voice_code": voice_code,
        "audio_type": "mp3",
        "bitrate": 128,
        "speed_rate": str(speed_rate),
        "response_type": "indirect",
        "callback_url": "https://example.com/vbee-callback",
    }
    req = urllib.request.Request(
        "https://vbee.vn/api/v1/tts",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        resp = json.loads(r.read())
    if resp.get("status") != 1:
        raise RuntimeError(f"Vbee POST error: {resp}")
    req_id = resp["result"]["request_id"]

    audio_link = None
    for _ in range(45):
        time.sleep(1.5)
        poll_req = urllib.request.Request(
            f"https://vbee.vn/api/v1/tts/{req_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        with urllib.request.urlopen(poll_req, timeout=20) as r2:
            d2 = json.loads(r2.read())
        st = d2.get("result", {}).get("status")
        if st == "SUCCESS":
            audio_link = d2["result"]["audio_link"]
            break
        if st == "FAILURE":
            raise RuntimeError(f"Vbee synthesis failed: {d2}")

    if not audio_link:
        raise RuntimeError(f"Vbee synthesis timed out for request {req_id}")

    with urllib.request.urlopen(urllib.request.Request(audio_link, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r3:
        data = r3.read()
    with open(out_mp3, "wb") as f:
        f.write(data)
    print(f"[OK] {os.path.basename(out_mp3)} ({len(data)//1024} KB)")


def main():
    parser = argparse.ArgumentParser(description="Generate synced Vbee voiceover master track")
    parser.add_argument("--script", required=True, help="Input script JSON file")
    parser.add_argument("--out-dir", required=True, help="Output directory for MP3s, master M4A, and timeline JSON")
    args = parser.parse_args()

    token = os.environ.get("TTS_API_KEY", "").strip()
    app_id = os.environ.get("VBEE_APP_ID_RAW", "").strip()
    if not token or not app_id:
        raise SystemExit("Missing TTS_API_KEY or VBEE_APP_ID_RAW environment variables.")

    with open(args.script, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    voice_code = cfg.get("voice_code", "hn_male_phuthang_stor80dt_48k-fhg")
    speed_rate = str(cfg.get("speed_rate", "1.02"))
    tail_pad = float(cfg.get("tail_pad", 1.6))

    os.makedirs(args.out_dir, exist_ok=True)
    timeline = []
    cur_t = 0.0

    for seg in cfg["segments"]:
        mp3_path = os.path.join(args.out_dir, f"{seg['id']}.mp3")
        synthesize_vbee(seg["text"], mp3_path, token, app_id, voice_code, speed_rate)

        wav_path = os.path.join(args.out_dir, f"{seg['id']}_clean.wav")
        subprocess.run([
            "ffmpeg", "-y", "-i", mp3_path,
            "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,"
                   "areverse,silenceremove=start_periods=1:start_silence=0.08:start_threshold=-45dB,"
                   "areverse,aresample=48000",
            "-ac", "2", "-ar", "48000",
            wav_path,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        dur = probe_duration(wav_path)
        start_t = cur_t + float(seg.get("lead_pause", 0.65))
        end_t = start_t + dur
        timeline.append({
            "id": seg["id"],
            "start": round(start_t, 3),
            "end": round(end_t, 3),
            "duration": round(dur, 3),
            "text": seg["text"],
            "wav": wav_path,
        })
        print(f"  {seg['id']:22s}: {start_t:6.2f}s -> {end_t:6.2f}s ({dur:.2f}s)")
        cur_t = end_t

    total_duration = round(cur_t + tail_pad, 2)
    master_m4a = os.path.join(args.out_dir, "voiceover_master.m4a")

    cmd = ["ffmpeg", "-y"]
    chains, labels = [], []
    for i, item in enumerate(timeline):
        cmd += ["-i", item["wav"]]
        delay_ms = int(round(item["start"] * 1000))
        chains.append(f"[{i}:a]adelay={delay_ms}|{delay_ms},apad=whole_dur={total_duration:.3f}[a{i}]")
        labels.append(f"[a{i}]")

    fc = ";".join(chains) + f";{''.join(labels)}amix=inputs={len(timeline)}:duration=longest:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
    cmd += ["-filter_complex", fc, "-map", "[aout]", "-t", f"{total_duration:.3f}", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", master_m4a]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    tl_path = os.path.join(args.out_dir, "audio_timeline.json")
    with open(tl_path, "w", encoding="utf-8") as f:
        json.dump({"total_duration": total_duration, "voice_code": voice_code, "segments": timeline}, f, ensure_ascii=False, indent=2)

    print(f"\nMaster audio: {master_m4a} ({probe_duration(master_m4a):.2f}s)")
    print(f"Timeline JSON: {tl_path}")


if __name__ == "__main__":
    main()

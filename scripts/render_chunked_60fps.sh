#!/usr/bin/env bash
set -euo pipefail

# Resumable chunked 60fps 9:16 renderer for long (3-5 min) seek2mp4 videos.
# Uses ?offset=<sec> in templates/liquid_glass_9x16.html so each chunk completes
# in ~2-3 minutes (avoiding 10-minute command timeouts) and concatenates losslessly.
#
# Usage:
#   bash scripts/render_chunked_60fps.sh \
#     <index.html> <master_mix.m4a> <output.mp4> <total_duration_sec> [chunk_sec=27] [workers=4]

HTML_PATH="${1:?Missing index.html path}"
AUDIO_PATH="${2:?Missing master_mix.m4a path}"
OUT_MP4="${3:?Missing output MP4 path}"
TOTAL_DUR="${4:?Missing total duration in seconds}"
CHUNK_SEC="${5:-27}"
WORKERS="${6:-4}"
SEEK2MP4="${SEEK2MP4:-$HOME/seek2mp4/dist/cli.js}"

OUT_DIR="$(dirname "${OUT_MP4}")"
CHUNKS_DIR="${OUT_DIR}/chunks_tmp"
mkdir -p "${CHUNKS_DIR}"

python3 - << EOF > "${CHUNKS_DIR}/plan.txt"
total = float("${TOTAL_DUR}")
step = float("${CHUNK_SEC}")
off = 0.0
idx = 0
while off < total - 0.01:
    dur = min(step, round(total - off, 3))
    print(f"{idx:02d} {off:.3f} {dur:.3f}")
    off = round(off + dur, 3)
    idx += 1
EOF

> "${CHUNKS_DIR}/concat.txt"
while read -r idx off dur; do
  chunk_mp4="${CHUNKS_DIR}/chunk_${idx}.mp4"
  if [[ -f "${chunk_mp4}" && -s "${chunk_mp4}" ]]; then
    echo "[SKIP] chunk_${idx}.mp4 already exists"
  else
    echo "[Render] chunk_${idx} (offset=${off}s, duration=${dur}s)..."
    node "${SEEK2MP4}" render "${HTML_PATH}" \
      -o "${chunk_mp4}" \
      --width 1080 --height 1920 --fps 60 --duration "${dur}" --crf 21 \
      --workers "${WORKERS}" --segment-seconds auto --query "offset=${off}"
  fi
  echo "file '${chunk_mp4}'" >> "${CHUNKS_DIR}/concat.txt"
done < "${CHUNKS_DIR}/plan.txt"

ffmpeg -y -f concat -safe 0 -i "${CHUNKS_DIR}/concat.txt" \
  -i "${AUDIO_PATH}" \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a copy -movflags +faststart -shortest \
  "${OUT_MP4}"

rm -rf "${CHUNKS_DIR}"
echo "[DONE] Rendered 60fps MP4: ${OUT_MP4}"

#!/usr/bin/env bash
set -euo pipefail

# One-command setup for satellite-map-video on Ubuntu 24.04 / Debian Linux
# Installs ffmpeg, Vietnamese Noto fonts, Chromium shared libs, Python imaging deps, and seek2mp4.

SEEK2MP4_DIR="${SEEK2MP4_DIR:-$HOME/seek2mp4}"

echo "[1/4] Installing system dependencies (ffmpeg, Noto fonts, Chromium libs)..."
sudo apt-get update -qq
sudo apt-get install -y -qq \
  ffmpeg \
  fonts-noto-core \
  fonts-dejavu-core \
  libnss3 \
  libgtk-3-0t64 \
  libgbm1 \
  libasound2t64 \
  libxkbcommon0 \
  libdrm2

echo "[2/4] Installing Python imaging libraries..."
pip install -q pillow numpy

echo "[3/4] Installing seek2mp4 into ${SEEK2MP4_DIR}..."
if [ ! -d "${SEEK2MP4_DIR}/.git" ]; then
  git clone https://github.com/TongDucThanhNam/seek2mp4.git "${SEEK2MP4_DIR}"
fi
cd "${SEEK2MP4_DIR}"
npm install

echo "[4/4] Running seek2mp4 setup & self-test..."
node dist/cli.js setup

echo "Setup complete! Render command: node ${SEEK2MP4_DIR}/dist/cli.js render <page.html> -o <out.mp4> --width 1080 --height 1920 --fps 60 --duration <sec>"

#!/usr/bin/env bash
set -euo pipefail
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null || ! test -f /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf; then
  sudo apt-get -qq update
  sudo apt-get install -y --no-install-recommends ffmpeg fonts-dejavu-core
fi
ffmpeg -version | sed -n '1p'

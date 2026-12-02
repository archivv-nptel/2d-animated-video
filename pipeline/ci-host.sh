#!/usr/bin/env bash
set -euo pipefail
shopt -s nullglob

cache=$(realpath -m "${MIDNIGHT_TOOLS:-.render}/host-packages")
mkdir -p "$cache"

host_ready() {
  command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null &&
    test -f /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
}

install_host() {
  local packages=("$cache"/*.deb)
  if ((${#packages[@]})) && sudo apt-get -qq -y --no-download --no-install-recommends install "${packages[@]}" && host_ready; then
    return
  fi

  # Download once in prepare. The render and assembly jobs receive these same packages.
  local staging
  staging=$(mktemp -d)
  chmod 755 "$staging"
  local options=(-o "Dir::Cache::archives=$staging" -y --no-install-recommends)
  sudo apt-get -qq update
  sudo apt-get "${options[@]}" --download-only install ffmpeg fonts-dejavu-core
  local downloads=("$staging"/*.deb)
  if ((${#downloads[@]})); then
    cp "${downloads[@]}" "$cache/"
  fi
  sudo apt-get "${options[@]}" --no-download install ffmpeg fonts-dejavu-core
}

if ! host_ready; then
  install_host
fi
ffmpeg -version | sed -n '1p'

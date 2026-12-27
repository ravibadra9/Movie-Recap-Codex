#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
check=0
[[ ${1:-} != --check-only ]] || check=1
find_python() {
  for py in "$root/.venv/bin/python" python3.11 python3.12 python3; do
    if "$py" -c 'import sys, venv, ensurepip; assert sys.version_info[:2] in ((3,11),(3,12))' 2>/dev/null; then
      return 0
    fi
  done
  return 1
}
if [[ $check == 0 ]]; then
  packages=()
  command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || packages+=(ffmpeg)
  [[ -f /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf ]] || packages+=(fonts-dejavu-core)
  find_python || packages+=(python3 python3-venv)
  if (( ${#packages[@]} )); then
    admin=()
    if (( EUID != 0 )); then admin=(sudo -n); fi
    if ! command -v apt-get >/dev/null || ! "${admin[@]}" apt-get update || ! "${admin[@]}" apt-get install -y --no-install-recommends "${packages[@]}"; then
      echo "Install missing system packages via the VM administrator: ${packages[*]}" >&2
      exit 1
    fi
  fi
fi
if ! find_python; then
  echo "Need Python 3.11 or 3.12 with venv. With uv installed use: uv venv --seed --python 3.11 .venv" >&2
  exit 1
fi
exec "$py" "$root/setup.py" "$@"

#!/usr/bin/env bash
# One recording run: virtual display, then record_live.js. The stack must already be running (stack.sh all).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
export DISPLAY="${DISPLAY:-:99}"
if ! xdpyinfo -display "$DISPLAY" >/dev/null 2>&1; then
  Xvfb "$DISPLAY" -screen 0 3840x1080x24 -nolisten tcp >/dev/null 2>&1 &
  sleep 2
fi
command -v xsetroot >/dev/null && xsetroot -solid '#0c171e' || true
node "$HERE/record_live.js"

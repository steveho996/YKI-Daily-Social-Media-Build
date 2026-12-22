#!/usr/bin/env bash
# Prepare a Linux machine or Claude Code cloud session for rendering YKI videos.
#   bash 02_Production/tools/setup_cloud.sh
set -euo pipefail
cd "$(dirname "$0")"
SUDO=""; [ "$(id -u)" -eq 0 ] || SUDO="sudo"
if ! command -v ffmpeg >/dev/null || [ ! -f /usr/share/fonts/truetype/noto/NotoColorEmoji.ttf ]; then
  $SUDO apt-get update -qq || echo "apt update had errors, trying to install anyway"
  $SUDO apt-get install -y -qq ffmpeg fonts-noto-color-emoji
fi
python3 -m pip install -q -r requirements.txt || python3 -m pip install -q --break-system-packages -r requirements.txt
ffmpeg -version | head -1
python3 -c "import yki_engine, yki_emoji; print('emoji font:', yki_emoji.PATH, 'strike', yki_emoji.strike()); print('renderer ready')"
if curl -sS -o /dev/null --max-time 10 https://speech.platform.bing.com/; then echo "voice service: reachable"
else echo "voice service: BLOCKED - allow speech.platform.bing.com in the cloud environment's network settings to voice new scripts (YKI-001 to 005 use saved clips)"; fi

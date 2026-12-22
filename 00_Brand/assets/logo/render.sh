#!/bin/sh
# Renders PNGs from the SVGs with headless Chrome (SVG inlined so Montserrat loads from Google Fonts).
cd "$(dirname "$0")"
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
W=$(cygpath -w "$PWD")
r() { # svg w h out
  { printf '<html><head><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@800&display=block"></head><body style="margin:0;background:transparent">'
    sed -e "s/width=\"[0-9]*\" height=\"[0-9]*\" viewBox/width=\"$2\" height=\"$3\" viewBox/" "$1"
    printf '</body></html>'; } > _tmp.html
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --default-background-color=00000000 \
    --virtual-time-budget=10000 --window-size=$2,$3 --screenshot="$W\\$4" "file:///$W/_tmp.html" 2>/dev/null
}
r yki-logo-avatar.svg 800 800 yki-logo-avatar-800.png
r yki-logo-mark.svg 720 470 yki-logo-mark-720.png
r yki-logo-horizontal.svg 2000 560 yki-logo-horizontal-2000.png
r yki-facebook-cover.svg 1640 720 yki-facebook-cover-1640x720.png
rm -f _tmp.html

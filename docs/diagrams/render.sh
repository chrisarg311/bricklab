#!/bin/sh
# Renders fig1..fig4.html to PNG at 2x scale with headless Chrome (macOS path; set CHROME to override).
cd "$(dirname "$0")" || exit 1
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
render() {
  "$CHROME" --headless=new --disable-gpu --no-first-run --user-data-dir="$PWD/.chrome" \
    --hide-scrollbars --force-device-scale-factor=2 --window-size="$2,$3" \
    --screenshot="$PWD/$1.png" "file://$PWD/$1.html" >/dev/null 2>&1 && echo "$1.png"
}
render fig1 1110 280
render fig2 1140 460
render fig3 1160 789
render fig4 1010 600
rm -rf .chrome

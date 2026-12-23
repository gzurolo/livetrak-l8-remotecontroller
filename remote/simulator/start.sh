#!/bin/bash
# Opens the website with a made-up mixer, only on this computer. No L-8 needed. Usage: ./start.sh [port]
cd "$(dirname "$0")" || exit 1
D="$(mktemp -d)"; trap 'rm -rf "$D"' EXIT
echo 000000 > "$D/code"
export L8_NUR_MAC=1 L8_PORT="${1:-8099}" L8_CODEDATEI="$D/code" L8_SZENEN="$D/scenes.json" L8_ANSICHT="$D/view.json" L8_BYPASS="$D/bypass.json"
export L8_HELFER="node fake-l8.mjs" L8_TON="node fake-spectrum.mjs"
echo "Open http://localhost:$L8_PORT/#000000"
node ../server.mjs
